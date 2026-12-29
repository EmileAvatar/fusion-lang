"""The commands and the runs (35.18b - files/spec/171-DevAdmin.md sections 4, 8, 9).

Every command is a named entry in one fixed table, its arguments fixed (Rule 0): a front asks for a name and the
options that entry takes - there is no way to send a shell command, a path to run, or code. A test name is taken
only in pytest's own form and checked against tests/; an example only by a name tools/example_files finds.

A run is a child process; its output goes to a bounded buffer (the oldest lines dropped and counted, D.412) and to
its log file; a finished run's record is kept in the data folder (runs/<YYYY-MM>/<id>.json, its log beside it) and
more than `keep_runs` are moved to runs/old/ - never deleted.
"""
import collections
import datetime
import itertools
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PY = sys.executable
LINUX = 'tools/linux/linux_check.py'
MAX_LINES = 5000          # lines of a run kept in memory; the log file holds them all
STOP_GRACE = 20           # seconds between the stop asked for and the run ended


def test_names(names) -> list:
    """Test names as pytest writes them (tests/x.py::name[param]) whose file is in tests/ - anything else refused."""
    names = list(names or [])
    if not names or len(names) > 200:
        raise ValueError('give 1 to 200 test names')
    for name in names:
        if not isinstance(name, str) or not re.fullmatch(r'tests/[\w/-]+\.py(::[\w\[\]().,=-]+)*', name):
            raise ValueError(f'not a test name: {name!r}')
        file = ROOT / name.split('::')[0]
        if '..' in name or not file.is_file():
            raise ValueError(f'no such test file: {name.split("::")[0]}')
    return names


def example_name(name) -> str:
    """An example program by its name only - one tools/example_files can find."""
    from tools.example_files import example_path
    if not isinstance(name, str) or not re.fullmatch(r'\w+', name):
        raise ValueError(f'not an example name: {name!r}')
    try:
        if not Path(example_path(name)).is_file():
            raise ValueError
    except Exception:
        raise ValueError(f'no example named {name!r}') from None
    return name


def _on_windows():
    return sys.platform == 'win32'


# name: (label, group, where, arguments - a list, or a function of the checked options, stop - 'self' or 'linux')
# [OS] WSL's entries only on windows; on linux / macos the checks run directly ("This PC") and Docker as here
COMMANDS = {
    'check':         ('Run all checks', 'pc', 'This PC', [PY, 'check.py'], 'self'),
    'check-quick':   ('Quick (tests)', 'pc', 'This PC', [PY, 'check.py', '--quick'], 'self'),
    'check-docs':    ('Docs checks', 'pc', 'This PC', [PY, 'check.py', '--docs'], 'self'),
    'selfhost':      ('Selfhost', 'pc', 'This PC', [PY, 'check.py', '--selfhost'], 'self'),
    'failures':      ('Failures report', 'pc', 'This PC', [PY, 'check.py', '--failures'], 'self'),
    'example':       ('Run the example', 'pc', 'This PC',
                      lambda o: [PY, 'check.py', '--example', example_name(o.get('example'))], 'self'),
    'retest':        ('Re-run the failed tests', 'pc', 'This PC',
                      lambda o: [PY, '-m', 'pytest', '-q', '-p', 'no:cacheprovider'] + test_names(o.get('tests')), 'self'),
    'docker':        ('All checks', 'docker', 'Docker', [PY, LINUX], 'linux'),
    'docker-quick':  ('Quick', 'docker', 'Docker', [PY, LINUX, '--quick'], 'linux'),
    'docker-retest': ('Re-run the failed tests', 'docker', 'Docker',
                      lambda o: [PY, LINUX, '--cmd', 'python -m pytest -q ' + ' '.join(test_names(o.get('tests')))],
                      'linux'),
    'docker-rebuild': ('Rebuild image', 'docker', 'Docker', [PY, LINUX, '--rebuild', '--cmd', 'python --version'],
                       'linux'),
    'wsl':           ('All checks', 'wsl', 'WSL', [PY, LINUX, '--wsl'], 'linux'),
    'wsl-quick':     ('Quick', 'wsl', 'WSL', [PY, LINUX, '--wsl', '--quick'], 'linux'),
    'wsl-setup':     ('Set up WSL (once)', 'wsl', 'WSL', [PY, LINUX, '--setup-wsl'], 'self'),
}
OPTIONS = {'example': ['example'], 'retest': ['tests'], 'docker-retest': ['tests']}


def commands(table=None) -> list:
    """The fixed list a front may ask for, with the options each takes."""
    table = COMMANDS if table is None else table
    out = []
    for name, (label, group, at, _, _) in table.items():
        if group == 'wsl' and not _on_windows():
            continue
        out.append({'name': name, 'label': label, 'group': group, 'where': at, 'options': OPTIONS.get(name, [])})
    return out


def arguments(name, options=None, table=None) -> list:
    """The command line of a named command - only from the table; every option checked."""
    table = COMMANDS if table is None else table
    if name not in table:
        raise ValueError(f'no command named {name!r}')
    options = options or {}
    allowed = OPTIONS.get(name, [])
    if not isinstance(options, dict) or any(k not in allowed for k in options):
        raise ValueError(f'{name} takes only {allowed or "no options"}')
    args = table[name][3]
    return list(args(options) if callable(args) else args)


class Run:
    """One command running, or finished: its output (bounded), its state, its record."""

    def __init__(self, run_id, name, label, at, args, log_path, stop_kind):
        self.id, self.name, self.label, self.where, self.args = run_id, name, label, at, args
        self.log_path, self.stop_kind = log_path, stop_kind
        self.started, self.ended = time.time(), None
        self.state, self.returncode, self.peak = 'running', None, 0
        self.lines = collections.deque(maxlen=MAX_LINES)
        self.total = 0                         # lines seen; total - len(lines) were dropped from memory
        self.proc = None
        self.stop_asked = False
        self.lock = threading.Lock()

    def add(self, line):
        with self.lock:
            self.lines.append(line)
            self.total += 1

    def lines_from(self, start: int):
        """The lines numbered start.. (0 = the first ever) still held, and the next number to ask for."""
        with self.lock:
            first = self.total - len(self.lines)
            start = max(start, first)
            return list(self.lines)[start - first:], self.total, first

    def summary(self) -> dict:
        end = self.ended or time.time()
        return {'id': self.id, 'name': self.name, 'label': self.label, 'where': self.where,
                'started': self.started, 'ended': self.ended, 'seconds': round(end - self.started, 1),
                'state': self.state, 'returncode': self.returncode, 'lines': self.total,
                'dropped': max(0, self.total - len(self.lines)), 'peak': self.peak,
                'pid': self.proc.pid if self.proc else None}


class Runs:
    """Starts, watches and stops the runs; keeps their records in the data folder."""

    def __init__(self, data_folder: Path, keep_runs: int = 200, table=None, peak_of=None, env=None):
        self.folder = Path(data_folder) / 'runs'
        self.keep = max(1, int(keep_runs))
        self.table = COMMANDS if table is None else table
        self.peak_of = peak_of or (lambda run_id: 0)      # the footprint watcher's largest process of a run
        self.env = dict(env or {})
        self.runs = collections.OrderedDict()
        self.counter = itertools.count(1)
        self.lock = threading.Lock()

    # ---- starting
    def start(self, name, options=None) -> Run:
        args = arguments(name, options, self.table)
        label, _, at, _, stop_kind = self.table[name]
        with self.lock:
            if any(r.name == name and r.state == 'running' for r in self.runs.values()):
                raise RuntimeError(f'{label} ({at}) is running already')
            now = datetime.datetime.now()
            run_id = f'{now:%Y%m%d-%H%M%S}-{next(self.counter)}'
            month = self.folder / f'{now:%Y-%m}'
            month.mkdir(parents=True, exist_ok=True)
            run = Run(run_id, name, label, at, args, month / f'{run_id}.log', stop_kind)
            self.runs[run_id] = run
            while len(self.runs) > 50:                      # the list in memory bounded too; records stay on disk
                oldest = next(iter(self.runs))
                if self.runs[oldest].state == 'running':
                    break
                self.runs.pop(oldest)
        env = dict(os.environ, PYTHONUNBUFFERED='1', **self.env)
        # [OS] windows: its own process group, so a stop reaches the run and its children (Ctrl+Break);
        # linux / macos / other Unix: its own session - SIGINT to the whole group, as Ctrl+C does
        extra = {'creationflags': subprocess.CREATE_NEW_PROCESS_GROUP} if os.name == 'nt' else {'start_new_session': True}
        run.proc = subprocess.Popen(args, cwd=ROOT, env=env, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                    stderr=subprocess.STDOUT, **extra)
        threading.Thread(target=self._follow, args=(run,), daemon=True, name=f'run-{run_id}').start()
        return run

    def _follow(self, run: Run):
        with open(run.log_path, 'w', encoding='utf-8', errors='replace') as log:
            for raw in iter(run.proc.stdout.readline, b''):
                line = raw.decode('utf-8', 'replace').rstrip('\r\n')
                log.write(line + '\n')
                log.flush()
                run.add(line)
            run.proc.wait()
        run.peak = max(run.peak, self.peak_of(run.id))
        run.returncode = run.proc.returncode
        run.ended = time.time()
        run.state = 'stopped' if run.stop_asked else ('passed' if run.returncode == 0 else 'failed')
        self._keep(run)

    # ---- stopping: the run, never its container or machine
    def stop(self, run_id) -> str:
        run = self.runs.get(run_id)
        if run is None:
            raise KeyError(run_id)
        if run.state != 'running':
            return f'{run.label} has already finished'
        run.stop_asked = True
        if run.stop_kind == 'linux':
            # the Linux runner's own stop: an interrupt to check.py inside Linux - never the container
            subprocess.run([PY, LINUX, '--stop'], cwd=ROOT, capture_output=True, stdin=subprocess.DEVNULL, timeout=60)
        else:
            self._interrupt(run)
        threading.Thread(target=self._end_after_grace, args=(run,), daemon=True).start()
        return f'stopping {run.label} - it ends within {STOP_GRACE} s'

    @staticmethod
    def _interrupt(run: Run):
        """[OS] windows: Ctrl+Break to its process group (Ctrl+C can't reach a new group);
        linux / macos / other Unix: SIGINT to its session's group"""
        try:
            if os.name == 'nt':
                os.kill(run.proc.pid, signal.CTRL_BREAK_EVENT)
            else:
                os.killpg(run.proc.pid, signal.SIGINT)
        except (OSError, ProcessLookupError):
            pass

    def _end_after_grace(self, run: Run):
        try:
            run.proc.wait(timeout=STOP_GRACE)
            return
        except subprocess.TimeoutExpired:
            pass
        end_tree(run.proc)

    # ---- the records
    def _keep(self, run: Run):
        record = dict(run.summary(), args=[a if a != PY else 'python' for a in run.args],
                      log=run.log_path.name, failed=_failed(run))
        run.log_path.with_suffix('.json').write_text(json.dumps(record, indent=1), encoding='utf-8')
        records = sorted(self.folder.glob('2*/*.json'), key=lambda p: p.name)
        if len(records) > self.keep:
            old = self.folder / 'old'
            old.mkdir(exist_ok=True)
            for path in records[:len(records) - self.keep]:
                for part in (path, path.with_suffix('.log')):
                    if part.exists():
                        shutil.move(str(part), str(old / part.name))

    def records(self, limit: int = 100) -> list:
        """The kept runs, newest first."""
        out = []
        for path in sorted(self.folder.glob('2*/*.json'), key=lambda p: p.name, reverse=True)[:limit]:
            try:
                out.append(json.loads(path.read_text(encoding='utf-8')))
            except (OSError, ValueError):
                continue
        return out

    def record(self, run_id) -> dict:
        """One kept run, with its log's last lines."""
        if not re.fullmatch(r'\d{8}-\d{6}-\d+', run_id or ''):
            raise KeyError(run_id)
        path = self.folder / f'{run_id[:4]}-{run_id[4:6]}' / f'{run_id}.json'
        if not path.exists():
            raise KeyError(run_id)
        from tools.debugger.sources import tail
        return dict(json.loads(path.read_text(encoding='utf-8')), tail=tail(path.with_suffix('.log'), 400))

    def compare(self, a, b) -> dict:
        """Two kept runs side by side: the time, the peak, the tests failing in one and not the other."""
        ra, rb = self.record(a), self.record(b)
        fa, fb = {f['test'] for f in ra.get('failed', [])}, {f['test'] for f in rb.get('failed', [])}
        return {'a': {k: ra.get(k) for k in ('id', 'label', 'where', 'state', 'seconds', 'peak')},
                'b': {k: rb.get(k) for k in ('id', 'label', 'where', 'state', 'seconds', 'peak')},
                'seconds': round((rb.get('seconds') or 0) - (ra.get('seconds') or 0), 1),
                'peak': (rb.get('peak') or 0) - (ra.get('peak') or 0),
                'now_failing': sorted(fb - fa), 'now_passing': sorted(fa - fb)}

    def list(self) -> list:
        for r in self.runs.values():
            if r.state == 'running':
                r.peak = max(r.peak, self.peak_of(r.id))
        return [r.summary() for r in reversed(self.runs.values())]

    def get(self, run_id) -> Run:
        run = self.runs.get(run_id)
        if run is None:
            raise KeyError(run_id)
        return run

    def roots(self) -> dict:
        """{run id: pid} of the runs going now - what the footprint watcher reads."""
        return {r.id: r.proc.pid for r in self.runs.values() if r.state == 'running' and r.proc}

    def stop_all(self):
        for run in list(self.runs.values()):
            if run.state == 'running':
                self.stop(run.id)


def _failed(run: Run) -> list:
    from tools.debugger.sources import failed_tests
    return failed_tests(run.lines)


def end_tree(proc):
    """The last resort after the grace: the run and every child of it ended.
    [OS] windows: each process of the tree ended (psutil, else taskkill /T /F); linux / macos / other Unix: SIGTERM
    to the group, then SIGKILL"""
    if proc.poll() is not None:
        return
    if os.name == 'nt':
        try:
            import psutil
            parent = psutil.Process(proc.pid)
            for p in parent.children(recursive=True) + [parent]:
                try:
                    p.kill()
                except psutil.Error:
                    pass
        except Exception:
            subprocess.run(['taskkill', '/T', '/F', '/PID', str(proc.pid)], capture_output=True)
    else:
        for sig in (signal.SIGTERM, signal.SIGKILL):
            try:
                os.killpg(proc.pid, sig)
                proc.wait(timeout=5)
                return
            except (OSError, ProcessLookupError):
                return
            except subprocess.TimeoutExpired:
                continue
