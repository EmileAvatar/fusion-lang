"""Debug logs for check.py and the compiler (Task 67.4, user 2026-12-07) - for debugging, not production.

logs/ (git-ignored):
    last/<name>.log         the last run's full output and timings - overwritten each run, so a failure is read,
                            not run again
    failures/<when>_<stage>.log
                            every failure, kept until resolved: a short note first (stage, kind, when, how long,
                            status), then the output. Resolved by `check.py --resolve <file> "how"`; listed by kind
                            with `check.py --failures`, to see which kinds of errors keep happening

    ignored/<program>.log   a program listed in logs/debug_log.toml (a test program broken on purpose, an example
                            being worked on): its failures are not kept as failures - only its newest log, for
                            reference (user, 2026-12-08)

FUSION_NO_LOG=1 in the environment (the test suite, check.py's own runs of the compiler) writes nothing - those
runs fail on purpose, and check.py logs their output itself.
"""

import datetime
import fnmatch
import os
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LOGS = ROOT / 'logs'
LAST = LOGS / 'last'
FAILURES = LOGS / 'failures'
IGNORED = LOGS / 'ignored'
CONFIG = LOGS / 'debug_log.toml'           # git-ignored with the rest of logs/; written with this template if missing

CONFIG_TEMPLATE = '''# The debug logs' settings (Task 67.4, tools/debug_log.py) - git-ignored, this machine's only.
#
# [ignore] programs: a program whose compile or run fails here is not kept as a failure in logs/failures/ -
# only its newest log, in logs/ignored/<program>.log, for reference. A name ("bad2.fusion") or a pattern matched
# against the file name or its path ("scratch*.fusion", "*/scratchpad/*").

[ignore]
programs = []
'''


def ignored_patterns() -> list:
    """The programs in logs/debug_log.toml [ignore] programs; the file written from the template when missing."""
    try:
        if not CONFIG.exists():
            _write(CONFIG, CONFIG_TEMPLATE)
            return []
        import tomllib
        with open(CONFIG, 'rb') as f:
            data = tomllib.load(f)
    except (OSError, ValueError):
        return []                      # a broken settings file never stops the logging
    programs = data.get('ignore', {}).get('programs', [])
    return [str(p) for p in programs] if isinstance(programs, list) else []


def is_ignored(program) -> bool:
    if not program:
        return False
    path = str(program).replace('\\', '/')
    name = os.path.basename(path)
    return any(fnmatch.fnmatch(name, p) or fnmatch.fnmatch(path, p) for p in ignored_patterns())

HEADER_KEYS = ('stage', 'kind', 'when', 'seconds', 'status', 'note')


def enabled() -> bool:
    return not os.environ.get('FUSION_NO_LOG')


def _write(path: Path, text: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding='utf-8', errors='replace')
    return path


def write_last(name: str, text: str) -> Path:
    """logs/last/<name>.log - the newest run only."""
    return _write(LAST / f'{name}.log', text)


def kind_of(stage: str, output: str) -> str:
    """A rough kind for a failure, so `--failures` can count them: what failed, in a word."""
    text = output.lower()
    if 'no log written' in text:
        return 'no-log'
    if 'leak' in stage or re.search(r'exit (code )?[34]\b', text):
        return 'leak'
    if 'gcc' in text or 'compiling c -> executable' in text or re.search(r'\.c:\d+:\d+: error', text):
        return 'gcc'
    if 'timed out' in text or 'timeout' in text:
        return 'timeout'
    if 'mismatch' in text or 'expected but missing' in text:
        return 'output'
    if stage == 'tests':
        return 'test'
    if stage in ('compile', 'build'):
        return 'compile'
    return stage


def save_failure(stage: str, note: str, output: str, seconds: float = 0.0, kind: str = None,
                 program=None) -> Path:
    """logs/failures/<when>_<stage>.log - kept until resolved; for a program listed in logs/debug_log.toml, only
    its newest log, in logs/ignored/<program>.log."""
    now = datetime.datetime.now()
    if is_ignored(program):
        head = [f'stage:   {stage}', f'when:    {now:%Y-%m-%d %H:%M:%S}', f'seconds: {seconds:.1f}',
                'status:  ignored (logs/debug_log.toml) - the newest log only', f'note:    {note}', '', '-' * 70, '']
        # [OS] a Windows path's \ read as / everywhere - on linux / macos basename would keep C:\a\b whole
        return _write(IGNORED / f'{os.path.basename(str(program).replace(chr(92), "/"))}.log', '\n'.join(head) + output.rstrip() + '\n')
    base = f'{now:%Y-%m-%d_%H-%M-%S}_{re.sub(r"[^A-Za-z0-9_-]", "_", stage)}'
    name, number = f'{base}.log', 2
    while (FAILURES / name).exists():          # two failures of one stage in the same second: both kept
        name, number = f'{base}_{number}.log', number + 1
    head = [f'stage:   {stage}',
            f'kind:    {kind or kind_of(stage, note + chr(10) + output)}',
            f'when:    {now:%Y-%m-%d %H:%M:%S}',
            f'seconds: {seconds:.1f}',
            'status:  open',
            f'note:    {note}',
            '',
            '-' * 70,
            '']
    return _write(FAILURES / name, '\n'.join(head) + output.rstrip() + '\n')


def read_header(path: Path) -> dict:
    header = {}
    try:
        lines = path.read_text(encoding='utf-8', errors='replace').splitlines()
    except OSError:
        return header
    for line in lines:
        if not line.strip() or line.startswith('-'):
            break
        key, _, value = line.partition(':')
        if key.strip() in HEADER_KEYS:
            header[key.strip()] = value.strip()
    return header


def failure_files() -> list:
    return sorted(FAILURES.glob('*.log')) if FAILURES.is_dir() else []


def failures_report() -> str:
    """`check.py --failures`: each failure in one line, then the count per kind - open and resolved."""
    files = failure_files()
    ignored = sorted(IGNORED.glob('*.log')) if IGNORED.is_dir() else []
    tail = (f'\nIgnored programs (logs/debug_log.toml) - the newest log of each in logs/ignored/: '
            f'{", ".join(p.stem for p in ignored)}') if ignored else ''
    if not files:
        return 'No failures logged (logs/failures/ is empty).' + tail
    lines = ['Failures (logs/failures/):']
    counts = {}
    for path in files:
        h = read_header(path)
        kind, status = h.get('kind', '?'), h.get('status', 'open')
        resolved = not status.startswith('open')
        counts.setdefault(kind, [0, 0])[1 if resolved else 0] += 1
        lines.append(f'  {"[done]" if resolved else "[open]"} {path.name:45} {kind:8} {h.get("note", "")[:70]}')
        if resolved:
            lines.append(f'         {status}')
    lines += ['', 'By kind (open / resolved):']
    for kind, (open_count, done_count) in sorted(counts.items(), key=lambda item: -sum(item[1])):
        lines.append(f'  {kind:10} {open_count} / {done_count}')
    return '\n'.join(lines) + tail


def resolve(name: str, how: str) -> str:
    """Mark a failure log resolved - how it was fixed, or the task that will."""
    matches = [p for p in failure_files() if p.name == name or p.name.startswith(name)]
    if len(matches) != 1:
        return f'[FAIL] {len(matches)} failure logs match {name!r} - give the file name'
    path = matches[0]
    text = path.read_text(encoding='utf-8', errors='replace')
    stamp = f'{datetime.datetime.now():%Y-%m-%d}'
    text = re.sub(r'^status:.*$', lambda _: f'status:  resolved {stamp} - {how}', text, count=1, flags=re.M)  # a note may hold a backslash
    path.write_text(text, encoding='utf-8')
    return f'[OK] {path.name} resolved - {how}'
