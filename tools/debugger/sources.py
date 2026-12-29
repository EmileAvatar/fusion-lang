"""What the Dev Admin reads (35.18b): the logs, the failures, check.py's stage, the Linux runner, Docker and WSL.

Each source is a function returning plain values (dicts, lists, strings) - no window code here. A tool that is
missing (no Docker, no WSL) is "not installed", never a crash; every outside command has a short timeout.
"""
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
LOGS = ROOT / 'logs' / 'last'
FAILURES = ROOT / 'logs' / 'failures'
TASK_STATUS = ROOT / 'tools' / 'local' / 'task_status.json'
LINUX_LOCAL = ROOT / 'tools' / 'local' / 'linux.toml'
TIMEOUT = 8   # seconds for docker / wsl to answer


def _quiet(cmd, timeout=TIMEOUT):
    """An outside command's output, or None when it is missing, fails or takes too long.
    [OS] windows: no console window flashes up for it (CREATE_NO_WINDOW); other systems: no flag needed"""
    flags = getattr(subprocess, 'CREATE_NO_WINDOW', 0) if os.name == 'nt' else 0
    try:
        done = subprocess.run(cmd, capture_output=True, timeout=timeout, stdin=subprocess.DEVNULL, creationflags=flags)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return done if done.returncode == 0 else None


def tail(path: Path, lines: int = 400) -> list:
    """The last `lines` lines of a text file ([] when it isn't there) - read from the end, so a large log is cheap."""
    try:
        with open(path, 'rb') as f:
            f.seek(0, os.SEEK_END)
            size = f.tell()
            f.seek(max(0, size - 256 * 1024))
            text = f.read().decode('utf-8', 'replace')
    except OSError:
        return []
    # [OS] a log written on windows may end its lines with \r\r\n (CRLF written in text mode) - one line each
    text = text.replace('\r', '').rstrip('\n')
    return text.split('\n')[-lines:] if text else []


def logs() -> list:
    """logs/last/*.log - each with its size and when it last changed."""
    if not LOGS.is_dir():
        return []
    return [{'name': p.stem, 'size': p.stat().st_size, 'modified': p.stat().st_mtime}
            for p in sorted(LOGS.glob('*.log'))]


def log_lines(name: str, lines: int = 400) -> list:
    """One of logs/last's logs by its name only (check, compile, linux ...) - never a path from outside."""
    if not re.fullmatch(r'[A-Za-z0-9_-]+', name or ''):
        raise ValueError(f'no log named {name!r}')
    return tail(LOGS / f'{name}.log', lines)


def failures() -> list:
    """logs/failures/: each failure's note (stage, kind, when, status, note), newest first."""
    from tools.debug_log import read_header
    if not FAILURES.is_dir():
        return []
    out = []
    for path in sorted(FAILURES.glob('*.log'), reverse=True):
        head = read_header(path)
        status = head.get('status', 'open')
        out.append({'name': path.name, 'stage': head.get('stage', ''), 'kind': head.get('kind', ''),
                    'when': head.get('when', ''), 'status': status, 'open': status.startswith('open'),
                    'note': head.get('note', '')})
    return out


FAILED = re.compile(r'^(?:FAILED|ERROR) (tests/[\w/.-]+\.py::[^\s]+)(?: - (.*))?$')


def failed_tests(lines) -> list:
    """The failed tests in pytest's summary lines - `FAILED tests/x.py::name - why` - each name with its reason."""
    out, seen = [], set()
    for line in lines:
        match = FAILED.match(line.strip())
        if match and match.group(1) not in seen:
            seen.add(match.group(1))
            out.append({'test': match.group(1), 'why': (match.group(2) or '').strip()})
    return out


def check_stage() -> dict:
    """What check.py is doing now - the stage it writes for the status bar (tools/local/task_status.json)."""
    try:
        return json.loads(TASK_STATUS.read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return {}


def linux_work() -> Path:
    """The Linux runner's work folder, found as tools/linux/linux_check.py finds it (FUSION_LINUX_DIR, else
    work_dir in tools/local/linux.toml, else ~/.fusion-linux/work) - read here without importing the runner."""
    settings = {}
    try:
        import tomllib
        with open(LINUX_LOCAL, 'rb') as f:
            settings = tomllib.load(f)
    except (OSError, ValueError):
        pass
    return Path(os.path.expanduser(os.environ.get('FUSION_LINUX_DIR') or settings.get('work_dir')
                                   or os.path.join('~', '.fusion-linux', 'work')))


def linux_current() -> str:
    """The Linux run in progress - "docker <name>" or "wsl" - or '' (the runner notes it in its work folder)."""
    try:
        return (linux_work() / 'run' / 'current.txt').read_text(encoding='utf-8').strip()
    except OSError:
        return ''


def parse_json_lines(text: str) -> list:
    out = []
    for line in text.splitlines():
        line = line.strip()
        if line:
            try:
                out.append(json.loads(line))
            except ValueError:
                pass
    return out


def docker() -> dict:
    """Docker: installed, running, its containers (with CPU and memory from `docker stats`) and the image's size."""
    if shutil.which('docker') is None:
        return {'installed': False, 'running': False, 'containers': [], 'note': 'not installed'}
    ps = _quiet(['docker', 'ps', '--format', '{{json .}}'])
    if ps is None:
        return {'installed': True, 'running': False, 'containers': [], 'note': 'not running (start Docker Desktop)'}
    containers = [{'name': c.get('Names', ''), 'image': c.get('Image', ''), 'status': c.get('Status', ''),
                   'started': c.get('RunningFor', '')} for c in parse_json_lines(ps.stdout.decode('utf-8', 'replace'))]
    stats = _quiet(['docker', 'stats', '--no-stream', '--format', '{{json .}}'], timeout=15) if containers else None
    by_name = {s.get('Name'): s for s in parse_json_lines(stats.stdout.decode('utf-8', 'replace'))} if stats else {}
    for c in containers:
        s = by_name.get(c['name'], {})
        c['cpu'], c['memory'] = s.get('CPUPerc', ''), s.get('MemUsage', '')
    image = _quiet(['docker', 'image', 'ls', 'fusion-linux', '--format', '{{json .}}'])
    images = parse_json_lines(image.stdout.decode('utf-8', 'replace')) if image else []
    return {'installed': True, 'running': True, 'containers': containers,
            'image': images[0].get('Size', '') if images else '', 'note': ''}


def docker_busiest(name: str, top: int = 5) -> list:
    """The busiest processes in one of Fusion's Linux containers (fusion-linux-<n>) - where a run is, or stuck."""
    if not re.fullmatch(r'fusion-linux-\d+', name or ''):
        raise ValueError(f'not a Fusion Linux container: {name!r}')
    done = _quiet(['docker', 'exec', name, 'ps', '-eo', 'etimes,pcpu,args', '--sort=-pcpu'], timeout=15)
    if done is None:
        return []
    rows = [r.strip() for r in done.stdout.decode('utf-8', 'replace').splitlines()[1:] if r.strip()]
    return [r for r in rows if ' ps -eo ' not in r][:top]


def parse_wsl(text: str) -> list:
    """`wsl -l -v`: each distro's name, state and version; Docker Desktop's own kept, marked."""
    out = []
    for line in text.splitlines()[1:]:
        parts = line.replace('*', ' ').split()
        if len(parts) >= 3:
            out.append({'name': parts[0], 'state': parts[1], 'version': parts[2],
                        'docker': parts[0].startswith('docker-desktop')})
    return out


def wsl() -> dict:
    """[OS] windows: WSL's distros (`wsl -l -v` prints UTF-16); linux / macos / other Unix: no WSL - Docker, or the
    checks run directly on the system"""
    if sys.platform != 'win32':
        return {'installed': False, 'distros': [], 'note': 'not on this system - run the checks directly'}
    if shutil.which('wsl') is None:
        return {'installed': False, 'distros': [], 'note': 'not installed (wsl --install -d Ubuntu)'}
    done = _quiet(['wsl', '-l', '-v'])
    if done is None:
        return {'installed': True, 'distros': [], 'note': 'no distro yet'}
    raw = done.stdout
    text = raw.decode('utf-16-le', 'replace') if b'\0' in raw else raw.decode('utf-8', 'replace')
    distros = parse_wsl(text.replace('\0', ''))
    own = [d for d in distros if not d['docker']]
    return {'installed': True, 'distros': distros,
            'note': '' if own else 'no distro of its own - open Ubuntu once from the Start menu, then "Set up WSL"'}


def examples() -> list:
    """The example programs by the name check.py --example takes: a file's name, or a project's folder."""
    from tools.example_files import single_file_examples, project_examples
    return sorted({p.stem for p in single_file_examples()} | {p.parent.name for p in project_examples()})


def tools() -> dict:
    """The versions of the tools a build needs - GCC and Python."""
    gcc = _quiet(['gcc', '-dumpfullversion'])
    return {'gcc': gcc.stdout.decode().strip() if gcc else 'not found',
            'python': '%d.%d.%d' % sys.version_info[:3]}
