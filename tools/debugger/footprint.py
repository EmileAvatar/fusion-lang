"""The footprint (35.18b2): CPU and memory - the PC's, a run's processes, the Dev Admin's own - and the memory trail.

psutil reads the processes (a dev tool's package - tools/debugger/requirements.txt); without it the page says so and
everything else still works. `run_measured` and the trail need no package: check.py uses them only when the Dev
Admin asks (FUSION_MEMORY_TRAIL), so check.py never needs psutil.
"""
import collections
import datetime
import json
import os
import platform
import shutil
import subprocess
import sys
import threading
import time
from pathlib import Path

try:
    import psutil
except ImportError:          # the page shows "psutil not installed"
    psutil = None

HISTORY = 300                # samples kept - 5 minutes at one a second (bounded, D.412)
TRAIL_ENV = 'FUSION_MEMORY_TRAIL'


def where() -> str:
    """[OS] the system a measurement was made on - windows / linux / macos / the platform's own name"""
    return {'win32': 'windows', 'darwin': 'macos'}.get(sys.platform, 'linux' if sys.platform.startswith('linux')
                                                       else sys.platform)


# ---------------------------------------------------------------- a finished child's peak memory

def _windows_peak(handle) -> int:
    """[OS] windows: the process's peak working set, read from its handle after it ended (GetProcessMemoryInfo)"""
    import ctypes
    from ctypes import wintypes

    class Counters(ctypes.Structure):
        _fields_ = [('cb', wintypes.DWORD), ('PageFaultCount', wintypes.DWORD),
                    ('PeakWorkingSetSize', ctypes.c_size_t), ('WorkingSetSize', ctypes.c_size_t),
                    ('QuotaPeakPagedPoolUsage', ctypes.c_size_t), ('QuotaPagedPoolUsage', ctypes.c_size_t),
                    ('QuotaPeakNonPagedPoolUsage', ctypes.c_size_t), ('QuotaNonPagedPoolUsage', ctypes.c_size_t),
                    ('PagefileUsage', ctypes.c_size_t), ('PeakPagefileUsage', ctypes.c_size_t)]
    counters = Counters()
    counters.cb = ctypes.sizeof(Counters)
    psapi = ctypes.WinDLL('psapi')
    psapi.GetProcessMemoryInfo.argtypes = [wintypes.HANDLE, ctypes.POINTER(Counters), wintypes.DWORD]
    if not psapi.GetProcessMemoryInfo(wintypes.HANDLE(int(handle)), ctypes.byref(counters), counters.cb):
        return 0
    return int(counters.PeakWorkingSetSize)


def run_measured(cmd, timeout=None, input=None, cwd=None, env=None, stdin=None, encoding='utf-8', errors='replace'):
    """subprocess.run with captured text output, and the child's peak memory in bytes (0 when it can't be read):
    -> (CompletedProcess, peak). The peak is the child's own, not its children's (GCC under the compiler is apart).
    [OS] windows: the peak working set from its handle; linux / other Unix: ru_maxrss from wait4 (KB); macos: the
    same, in bytes"""
    stdin = subprocess.PIPE if input is not None else stdin
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, stdin=stdin, cwd=cwd, env=env)
    chunks = {'out': [], 'err': []}

    def reader(stream, key):
        chunks[key].append(stream.read())

    threads = [threading.Thread(target=reader, args=(proc.stdout, 'out'), daemon=True),
               threading.Thread(target=reader, args=(proc.stderr, 'err'), daemon=True)]
    for t in threads:
        t.start()
    if input is not None:
        try:
            proc.stdin.write(input.encode(encoding, errors) if isinstance(input, str) else input)
            proc.stdin.close()
        except OSError:
            pass
    peak = 0
    deadline = None if timeout is None else time.monotonic() + timeout
    if os.name == 'nt':
        try:
            proc.wait(timeout=timeout)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait()
            raise
        peak = _windows_peak(proc._handle)
    else:
        while True:
            pid, status, usage = os.wait4(proc.pid, os.WNOHANG)
            if pid:
                proc.returncode = os.waitstatus_to_exitcode(status)
                peak = usage.ru_maxrss * (1 if sys.platform == 'darwin' else 1024)
                break
            if deadline is not None and time.monotonic() > deadline:
                proc.kill()
                os.wait4(proc.pid, 0)
                raise subprocess.TimeoutExpired(cmd, timeout)
            time.sleep(0.005)
    for t in threads:
        t.join()
    out = b''.join(chunks['out']).decode(encoding, errors)
    err = b''.join(chunks['err']).decode(encoding, errors)
    return subprocess.CompletedProcess(cmd, proc.returncode, out, err), peak


# ---------------------------------------------------------------- the memory trail

def trail_folder():
    """The trail's folder when the Dev Admin asked for one (FUSION_MEMORY_TRAIL), else None - nothing is written."""
    folder = os.environ.get(TRAIL_ENV)
    return Path(folder) if folder else None


def write_trail(folder: Path, program: str, peak: int, seconds: float, what: str = '', project: str = 'fusion'):
    """One line in <folder>/<YYYY-MM>.jsonl: one program's peak memory in one run."""
    if not peak:
        return
    folder.mkdir(parents=True, exist_ok=True)
    now = datetime.datetime.now()
    line = {'when': now.isoformat(timespec='seconds'), 'project': project, 'program': program, 'what': what,
            'where': where(), 'peak': peak, 'seconds': round(seconds, 3)}
    with open(folder / f'{now:%Y-%m}.jsonl', 'a', encoding='utf-8') as f:
        f.write(json.dumps(line) + '\n')


def measured(cmd, program: str, what: str = '', **kwargs):
    """check.py's and verify_examples' way to run a program: with the trail asked for, its peak is written;
    without it, a plain subprocess.run (text, utf-8)."""
    folder = trail_folder()
    if folder is None:
        return subprocess.run(cmd, capture_output=True, text=True, encoding=kwargs.pop('encoding', 'utf-8'),
                              errors=kwargs.pop('errors', 'replace'), **kwargs)
    started = time.perf_counter()
    done, peak = run_measured(cmd, **kwargs)
    write_trail(folder, program, peak, time.perf_counter() - started, what)
    return done


def read_trail(folder: Path, program: str = None) -> list:
    """Every line of the trail (oldest first), or one program's."""
    out = []
    for path in sorted(folder.glob('*.jsonl')) if folder.is_dir() else []:
        for line in path.read_text(encoding='utf-8', errors='replace').splitlines():
            try:
                item = json.loads(line)
            except ValueError:
                continue
            if program is None or item.get('program') == program:
                out.append(item)
    return out


def trail_summary(items: list) -> list:
    """Per program and system: the last peak, the one before, the change, how many kept - a growth shows."""
    groups = collections.OrderedDict()
    for item in items:
        groups.setdefault((item.get('program', ''), item.get('where', '')), []).append(item)
    out = []
    for (program, at), runs in groups.items():
        last = runs[-1]['peak']
        before = runs[-2]['peak'] if len(runs) > 1 else None
        change = round((last - before) * 100 / before, 1) if before else None
        out.append({'program': program, 'where': at, 'last': last, 'before': before, 'change': change,
                    'runs': len(runs), 'what': runs[-1].get('what', '')})
    return out


# ---------------------------------------------------------------- now: the PC, a run's processes, our own

def machine(data_folder: Path = None) -> dict:
    """The PC: system, cores, memory, CPU now, and the data folder's free space."""
    info = {'system': f'{platform.system()} {platform.release()} ({platform.machine()})',
            'cpu_name': platform.processor() or platform.machine(), 'psutil': psutil is not None,
            'cores': os.cpu_count()}
    if data_folder is not None:
        try:
            info['data_free'] = shutil.disk_usage(data_folder).free
        except OSError:
            pass
    if psutil is not None:
        memory = psutil.virtual_memory()
        info.update(cpu=psutil.cpu_percent(None), memory_total=memory.total, memory_used=memory.total - memory.available,
                    physical_cores=psutil.cpu_count(logical=False))
    return info


def short_command(args) -> str:
    """A process's command line with its program shown by name only (no folder of this PC's), at most 160 chars."""
    if not args:
        return ''
    first = os.path.basename(str(args[0]).replace(chr(92), '/'))
    return ' '.join([first] + [str(a) for a in args[1:]])[:160]


class Watcher:
    """Reads the processes of each run (the run and its children) and our own, once a second, in a thread; keeps
    the last 5 minutes (bounded) and each process's peak while it was watched.
    [OS] the peak - windows: the process's own peak working set; linux / macos / other Unix: the largest seen"""

    def __init__(self, roots=lambda: {}):
        self.roots = roots                       # () -> {run id: pid} of the runs going now
        self.history = collections.deque(maxlen=HISTORY)
        self.peaks = {}                          # pid -> the largest memory seen
        self.run_peaks = {}                      # run id -> its largest process seen, kept after it ends
        self.processes = {}                      # run id -> [{pid, name, cmd, cpu, memory, peak}]
        self._known = {}                         # pid -> psutil.Process (cpu_percent needs the same object)
        self._stop = threading.Event()
        self._primed = False                     # the first CPU figures are meaningless - not kept
        self.lock = threading.Lock()

    def _proc(self, pid):
        p = self._known.get(pid)
        if p is None:
            p = self._known[pid] = psutil.Process(pid)
            p.cpu_percent(None)
        return p

    def sample(self):
        if psutil is None:
            return
        cores = os.cpu_count() or 1
        processes, run_cpu, run_mem = {}, 0.0, 0
        for run_id, pid in list(self.roots().items()):
            rows = []
            try:
                tree = [self._proc(pid)] + [self._proc(c.pid) for c in psutil.Process(pid).children(recursive=True)]
            except psutil.Error:
                continue
            for p in tree:
                try:
                    with p.oneshot():
                        info = p.memory_info()
                        cpu = p.cpu_percent(None) / cores
                        peak = getattr(info, 'peak_wset', 0) or info.rss
                        self.peaks[p.pid] = max(self.peaks.get(p.pid, 0), peak)
                        rows.append({'pid': p.pid, 'name': p.name(), 'cmd': short_command(p.cmdline()),
                                     'cpu': round(cpu, 1), 'memory': info.rss, 'peak': self.peaks[p.pid]})
                        run_cpu += cpu
                        run_mem += info.rss
                except psutil.Error:
                    continue
            processes[run_id] = rows
            self.run_peaks[run_id] = max([self.run_peaks.get(run_id, 0)] + [r['peak'] for r in rows])
        me = self._proc(os.getpid())
        memory = psutil.virtual_memory()
        point = {'t': time.time(), 'cpu': psutil.cpu_percent(None), 'memory': memory.total - memory.available,
                 'run_cpu': round(run_cpu, 1), 'run_memory': run_mem,
                 'own_cpu': round(me.cpu_percent(None) / cores, 1), 'own_memory': me.memory_info().rss}
        with self.lock:
            self.processes = processes
            if self._primed:
                self.history.append(point)
            self._primed = True
            alive = {r['pid'] for rows in processes.values() for r in rows} | {os.getpid()}
            self._known = {pid: p for pid, p in self._known.items() if pid in alive}

    def run_peak(self, run_id) -> int:
        """The largest single process of a run seen so far (its record keeps it)."""
        with self.lock:
            return self.run_peaks.get(run_id, 0)

    def snapshot(self) -> dict:
        with self.lock:
            return {'history': list(self.history), 'processes': dict(self.processes),
                    'own': self.history[-1] if self.history else {}}

    def start(self, every: float = 1.0):
        def loop():
            while not self._stop.wait(every):
                try:
                    self.sample()
                except Exception:        # a process gone between two reads - the next sample goes on
                    pass
        threading.Thread(target=loop, daemon=True, name='footprint').start()

    def stop(self):
        self._stop.set()
