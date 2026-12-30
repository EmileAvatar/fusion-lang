"""The scoreboard (35.1a, D.418): every example built by both compilers, both programs run, compared.

    python tools/selfhost_compare.py               every example - a line each, then the counts and what stops the rest
    python tools/selfhost_compare.py NAME ...      only these (`hello_world`, `08_classes/syntax_classes`, a project name)
    python tools/selfhost_compare.py --update      also adds every program that now matches to the scoreboard
    python tools/selfhost_compare.py --jobs N      side by side (default: the cores, at most 8)

The Python compiler's program is the reference: the self-hosted compiler's must print the same (stdout and stderr) and
exit the same, under its leak check (exit 3 / 4 would be a leak). A program that matches goes on the scoreboard -
tests/selfhost_scoreboard.txt - and tests/test_selfhost.py holds every one there; --update only ever adds, a program
leaves it only by hand (and a test failing first says why).
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools.example_files import PROJECTS, example_label, example_sources  # noqa: E402
from tools.system_names import built_program  # noqa: E402

SCOREBOARD = ROOT / 'tests' / 'selfhost_scoreboard.txt'
BUILD_TIMEOUT = 300
RUN_TIMEOUT = 60
SAME, DIFFERENT, SELFHOST_FAILS, PYTHON_FAILS = 'same', 'different', 'selfhost fails', 'python fails'


@dataclass
class Result:
    label: str
    state: str
    detail: str = ''
    seconds: float = 0.0


def scoreboard() -> list:
    """The programs that match today - one label a line, `#` a comment."""
    if not SCOREBOARD.exists():
        return []
    return [line.strip() for line in SCOREBOARD.read_text(encoding='utf-8').splitlines()
            if line.strip() and not line.startswith('#')]


def source_of(label: str) -> Path:
    """`01_basics/hello_world` or `13_projects/bank/main` (example_label) back to its file."""
    for path in example_sources():
        if example_label(path) == label or path.stem == label or \
                (path.parent.parent == PROJECTS and path.parent.name == label):
            return path
    raise ValueError(f'no example named {label}')


def _copy(source: Path, folder: Path) -> Path:
    """The program into a folder of its own - a project's whole folder; a single file with its topic's settings."""
    if source.parent.parent == PROJECTS:
        shutil.copytree(source.parent, folder, ignore=shutil.ignore_patterns('*.exe', '*.c'))
    else:
        folder.mkdir(parents=True)
        shutil.copy(source, folder)
        for settings in source.parent.glob('settings.*'):
            shutil.copy(settings, folder)
    return folder / source.name


def _run(exe: Path, folder: Path) -> tuple:
    """(exit code, stdout, stderr) - in its own folder, no input; the folder's path written as <dir>, so two
    copies compare"""
    result = subprocess.run([str(exe), '--headless'], capture_output=True, timeout=RUN_TIMEOUT,
                            stdin=subprocess.DEVNULL, cwd=str(folder))

    def text(data: bytes) -> str:
        text = data.decode('utf-8', 'replace').replace('\r\n', '\n')
        for spelling in {str(folder), str(folder).replace('\\', '/')}:
            text = text.replace(spelling, '<dir>')
        return text
    return result.returncode, text(result.stdout), text(result.stderr)


def _first_line(text: str) -> str:
    lines = [line for line in text.strip().splitlines() if line.strip()]
    return lines[0][:160] if lines else ''


def compare(selfhost: Path, source: Path) -> Result:
    """One program through both compilers; both run; compared."""
    label = example_label(source)
    started = time.perf_counter()
    with tempfile.TemporaryDirectory() as tmp:
        python_src = _copy(source, Path(tmp) / 'python')
        selfhost_src = _copy(source, Path(tmp) / 'selfhost')
        env = dict(os.environ, FUSION_NO_LOG='1')          # the scoreboard's builds are not failures to keep
        try:
            built = subprocess.run([sys.executable, str(ROOT / 'main.py'), str(python_src)], capture_output=True,
                                   text=True, timeout=BUILD_TIMEOUT, env=env, encoding='utf-8', errors='replace')
            if built.returncode != 0:
                return Result(label, PYTHON_FAILS, _first_line(built.stdout + built.stderr))
            built = subprocess.run([str(selfhost), str(selfhost_src), '--leak-check', '--runtime', str(ROOT / 'runtime')],
                                   capture_output=True, timeout=BUILD_TIMEOUT)
            if built.returncode != 0:
                message = (built.stdout + built.stderr).decode('utf-8', 'replace')
                for spelling in {str(selfhost_src.parent), selfhost_src.parent.as_posix()}:
                    message = message.replace(spelling, '<dir>')
                return Result(label, SELFHOST_FAILS, _first_line(message))
            expected = _run(built_program(python_src.with_suffix('')), python_src.parent)
            actual = _run(built_program(selfhost_src.with_suffix('')), selfhost_src.parent)
        except subprocess.TimeoutExpired as e:
            return Result(label, DIFFERENT, f'timed out: {" ".join(map(str, e.cmd))[:120]}')
    seconds = time.perf_counter() - started
    if actual == expected:
        return Result(label, SAME, '', seconds)
    parts = [name for name, a, b in zip(('exit code', 'stdout', 'stderr'), expected, actual) if a != b]
    detail = ', '.join(parts) + ' differ'
    if expected[0] != actual[0]:
        detail += f' (exit {expected[0]} / {actual[0]})'
    return Result(label, DIFFERENT, detail, seconds)


def kind_of(detail: str) -> str:
    """A failure without its place and names - so the same gap in many programs counts once."""
    kind = re.sub(r'^.*?:\d+:\d+:\s*', '', detail)
    return re.sub(r"'[^']*'", "'X'", kind)[:100]


def main(argv) -> int:
    from tools.selfhost_build import selfhost_exe
    jobs = int(argv[argv.index('--jobs') + 1]) if '--jobs' in argv else min(8, os.cpu_count() or 2)
    names = [a for i, a in enumerate(argv) if not a.startswith('--') and (i == 0 or argv[i - 1] != '--jobs')]
    sources = [source_of(n) for n in names] if names else example_sources()
    print('building the self-hosted compiler ...', flush=True)
    selfhost = selfhost_exe()
    started = time.perf_counter()
    with ThreadPoolExecutor(max_workers=jobs) as pool:
        results = list(pool.map(lambda s: compare(selfhost, s), sources))
    for r in sorted(results, key=lambda r: (r.state != SAME, r.state, r.label)):
        print(f'{r.label:52} {r.state:15} {r.detail}')
    counts = Counter(r.state for r in results)
    print(f'\n{counts[SAME]} of {len(results)} the same; {counts[DIFFERENT]} different, '
          f'{counts[SELFHOST_FAILS]} the self-hosted compiler can\'t build, {counts[PYTHON_FAILS]} the Python '
          f'compiler can\'t build ({time.perf_counter() - started:.0f} s)')
    stops = Counter(kind_of(r.detail) for r in results if r.state == SELFHOST_FAILS)
    if stops:
        print('\nwhat stops the self-hosted compiler first:')
        for kind, n in stops.most_common(25):
            print(f'{n:5}  {kind}')
    if '--update' in argv:
        board = scoreboard()
        new = sorted({r.label for r in results if r.state == SAME} - set(board))
        if new:
            header = [line for line in SCOREBOARD.read_text(encoding='utf-8').splitlines() if line.startswith('#')] \
                if SCOREBOARD.exists() else []
            SCOREBOARD.write_text('\n'.join(header + sorted(board + new)) + '\n', encoding='utf-8')
        print(f'\nscoreboard: {len(board) + len(new)} programs ({len(new)} new) - {SCOREBOARD.relative_to(ROOT)}')
        dropped = sorted(set(board) & {r.label for r in results if r.state != SAME})
        if dropped:
            print('[FAIL] on the scoreboard but no longer the same: ' + ', '.join(dropped))
            return 1
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
