"""Run Fusion's checks on Linux (CLAUDE.md Rule 0b): in Docker (default) or in WSL.

Our own test bench only (user, 2026-12-29): it shows Fusion works on Linux for those who use it there. Compiling
never depends on it - main.py, the compiler and check.py never call Docker or WSL, and nobody needs either.

    python tools/linux/linux_check.py                  # python check.py, in the Docker image
    python tools/linux/linux_check.py --quick          # any check.py arguments are passed on
    python tools/linux/linux_check.py --setup-wsl      # once: GCC 14 and Python in WSL's Ubuntu (setup_wsl.sh)
    python tools/linux/linux_check.py --wsl --quick    # in WSL's Ubuntu instead
    python tools/linux/linux_check.py --rebuild        # build the Docker image again (after requirements change)
    python tools/linux/linux_check.py --shell          # a bash prompt in the image, the repo copied in
    python tools/linux/linux_check.py --every 10       # a progress line after 10 quiet seconds (default 30)
    python tools/linux/linux_check.py --timeout 90     # stop the run after 90 minutes (default 60; 0 = never)
    python tools/linux/linux_check.py --cmd "python -m pytest tests/test_files.py -x"   # any command instead
    python tools/linux/linux_check.py --stop           # stop the run in progress (from another terminal)
    python tools/linux/linux_check.py --stop --force   # end it at once, when the interrupt was not enough

While it runs, each line is shown and written to logs/last/linux.log at once; after EVERY quiet seconds a progress
line gives the time so far and the busiest processes inside Linux (their command lines) - so a stuck run shows
where it is stuck.

Stopping: the run is stopped, not the container - check.py inside gets an interrupt (as Ctrl+C), its tests end, and
the container ends by itself (it was started with --rm); a check.py still running STOP_GRACE seconds later is
ended (last_resort). Ctrl+C in this window, --stop from another, and --timeout all do the same. The run in progress is
noted in WORK/run/current.txt for --stop.

The checks run on a copy of the repo - the files git sees (tracked, and new ones not ignored) - never on the
Windows folder itself, so Linux builds (executables without .exe, which git would not ignore) never land in the
repo or Dropbox. The output is shown and kept in logs/last/linux.log (git-ignored).

[OS] windows: drives Docker Desktop (on WSL 2) or wsl.exe; linux: runs check.py directly is simpler, but Docker
     works the same; macos: Docker Desktop works (--wsl does not exist there) - a native macOS run is a gap (35.17).
No keys, tokens or passwords are read or passed in (Rule 0).
"""
import os
import shlex
import shutil
import subprocess
import sys
import tarfile
import threading
import time

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HERE = os.path.join(ROOT, 'tools', 'linux')
IMAGE = 'fusion-linux'
# This PC's own choices live in tools/local/linux.toml (git-ignored), never in the code - so the runner works on any
# PC, any user (user, 2026-12-29):  work_dir = "E:/Fusion/docker"   distro = "Ubuntu"
LOCAL = os.path.join(ROOT, 'tools', 'local', 'linux.toml')


def local_settings():
    try:
        import tomllib
        with open(LOCAL, 'rb') as f:
            return tomllib.load(f)
    except (OSError, ValueError):
        return {}


def wsl_distros():
    """[OS] windows: WSL's distros, Docker Desktop's own left out (wsl -l -q prints UTF-16); other systems: none."""
    if os.name != 'nt' or shutil.which('wsl') is None:
        return []
    raw = subprocess.run(['wsl', '-l', '-q'], capture_output=True).stdout
    text = raw.decode('utf-16-le', 'replace') if b'\0' in raw else raw.decode('utf-8', 'replace')
    return [d.strip() for d in text.splitlines() if d.strip() and not d.strip().startswith('docker-desktop')]


SETTINGS = local_settings()
DISTRO = SETTINGS.get('distro') or (wsl_distros() or ['Ubuntu'])[0]
EVERY = 30         # seconds without output before a progress line (--every N)
TIMEOUT = 60       # minutes before the run is stopped (--timeout N; 0 = never) - an endless loop ends by itself
STOP_GRACE = 20    # seconds between the interrupt and TERM
TOP = 4            # processes shown in a progress line
PS = ['ps', '-eo', 'etimes,pcpu,args', '--sort=-pcpu']
WSL_PID = '$HOME/.fusion-linux/run.pid'   # the WSL run's process group, for stopping it
# The work folder - the build folder and the repo copy - kept out of the repo (and out of a Dropbox copy of it):
# FUSION_LINUX_DIR, else work_dir in tools/local/linux.toml, else ~/.fusion-linux/work in the user's own home.
# Docker Desktop's own images live in its disk image (Settings > Resources > Advanced moves it).
# [OS] windows / linux / macos / other: the same rule - the home folder is the running user's, never written here
WORK = os.path.expanduser(os.environ.get('FUSION_LINUX_DIR') or SETTINGS.get('work_dir')
                          or os.path.join('~', '.fusion-linux', 'work'))
CURRENT = os.path.join(WORK, 'run', 'current.txt')   # "docker <name>" or "wsl" while a run is in progress


def repo_files():
    """The files git sees: tracked plus new ones not ignored (deleted ones left out)."""
    out = subprocess.run(['git', 'ls-files', '-z', '--cached', '--others', '--exclude-standard'],
                         cwd=ROOT, capture_output=True, check=True).stdout
    names = [n for n in out.decode('utf-8', 'replace').split('\0') if n]
    return [n for n in names if os.path.isfile(os.path.join(ROOT, n))]


def pack(folder):
    """The repo as one tar in `folder` - the copy the checks run on."""
    path = os.path.join(folder, 'src.tar')
    with tarfile.open(path, 'w') as tar:
        for name in repo_files():
            tar.add(os.path.join(ROOT, name), arcname=name)
    return path


def wsl_path(path):
    """[OS] windows C:\\a\\b -> WSL /mnt/c/a/b; other systems have no WSL."""
    drive, rest = os.path.splitdrive(os.path.abspath(path))
    return '/mnt/' + drive.rstrip(':').lower() + rest.replace('\\', '/')


def have_image():
    return subprocess.run(['docker', 'image', 'inspect', IMAGE], capture_output=True).returncode == 0


def build_image():
    """The image from tools/linux/Dockerfile; the build folder (WORK/build) holds only it and requirements.txt."""
    folder = os.path.join(WORK, 'build')
    os.makedirs(folder, exist_ok=True)
    shutil.copy(os.path.join(HERE, 'Dockerfile'), folder)
    shutil.copy(os.path.join(ROOT, 'files', 'requirements.txt'), folder)
    return subprocess.run(['docker', 'build', '-t', IMAGE, folder]).returncode


def busiest(probe):
    """The busiest processes inside Linux now - what it is doing, or where it is stuck."""
    try:
        text = subprocess.run(probe, capture_output=True, timeout=20).stdout.decode('utf-8', 'replace')
    except (OSError, subprocess.TimeoutExpired):
        return ['    (could not look inside)']
    rows = [r for r in text.splitlines()[1:] if r.strip() and ' ps -eo ' not in r]
    return ['    ' + r.strip()[:200] for r in rows[:TOP]]


def signal_run(current, sig):
    """Sends `sig` (INT or TERM) to check.py of the run noted in `current` - never stops the container itself."""
    kind, _, name = current.partition(' ')
    if kind == 'docker':
        # check.py is the container's first process (started with exec), so the signal goes to it; the container
        # ends by itself once check.py has
        command = ['docker', 'kill', '--signal=' + sig, name]
    else:
        # the whole process group of the WSL run - check.py and the tests it started
        command = ['wsl', '-d', DISTRO, '--', 'bash', '-c', 'kill -%s -- -"$(cat %s)"' % (sig, WSL_PID)]
    return subprocess.run(command, capture_output=True).returncode == 0


def stop_run(current, finished, say):
    """An interrupt to check.py, then the last resort if it is still running STOP_GRACE seconds later."""
    say('[..] stopping the run (an interrupt to check.py, as Ctrl+C)\n')
    signal_run(current, 'INT')
    if not finished.wait(STOP_GRACE):
        last = last_resort(current)
        say('[..] check.py still running after %ds - ended (%s)\n' % (STOP_GRACE, last))
        signal_run(current, last)


def last_resort(current):
    """[OS] linux: a container's first process ignores TERM it has no handler for, so a Docker run gets KILL (it
    ends check.py, and with it the container); a WSL run's process group gets TERM."""
    return 'KILL' if current.startswith('docker') else 'TERM'


def run(command, log, probe, current):
    """Runs it, each line shown and written to the log as it comes (flushed, so the log can be read while it runs).
    When nothing is printed for EVERY seconds, a progress line: the time so far and the busiest processes inside
    Linux with their command lines - so a long stage shows where it is, and an endless loop shows where it is stuck.
    Ctrl+C or TIMEOUT stops the run (stop_run); --stop from another window too."""
    start = time.time()
    last = [start]
    lock = threading.Lock()
    finished = threading.Event()
    stopping = threading.Event()
    with open(log, 'w', encoding='utf-8', errors='replace', buffering=1) as out:

        def emit(text):
            with lock:
                sys.stdout.write(text)
                sys.stdout.flush()
                out.write(text)
                out.flush()

        def stop(reason):
            if not stopping.is_set():
                stopping.set()
                emit('[..] %s\n' % reason)
                threading.Thread(target=stop_run, args=(current, finished, emit), daemon=True).start()

        def watch():
            while not finished.wait(5):
                gone = int(time.time() - start)
                if TIMEOUT and gone >= TIMEOUT * 60:
                    stop('the run passed its time limit of %d minutes (--timeout)' % TIMEOUT)
                if time.time() - last[0] >= EVERY:
                    emit('[..] %dm %02ds - still running; busiest (seconds, %%cpu, command):\n' % (gone // 60, gone % 60)
                         + '\n'.join(busiest(probe)) + '\n')
                    last[0] = time.time()

        os.makedirs(os.path.dirname(CURRENT), exist_ok=True)
        with open(CURRENT, 'w', encoding='utf-8') as f:
            f.write(current)
        proc = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        threading.Thread(target=watch, daemon=True).start()
        while True:
            try:
                raw = proc.stdout.readline()
            except KeyboardInterrupt:
                stop('Ctrl+C')
                continue
            if not raw:
                break
            last[0] = time.time()
            emit(raw.decode('utf-8', 'replace'))
        while True:
            try:
                code = proc.wait()
                break
            except KeyboardInterrupt:
                stop('Ctrl+C')
        finished.set()
        with open(CURRENT, 'w', encoding='utf-8') as f:
            f.write('')
        gone = int(time.time() - start)
        word = 'STOPPED' if stopping.is_set() else ('OK' if code == 0 else 'FAIL')
        emit('[%s] finished in %dm %02ds (exit %d)\n' % (word, gone // 60, gone % 60, code))
        return code


def stop_from_outside():
    """--stop: the run noted in CURRENT stopped, from another window."""
    current = open(CURRENT, encoding='utf-8').read().strip() if os.path.exists(CURRENT) else ''
    if not current:
        print('[OK] no Linux run in progress')
        return 0
    if '--force' in sys.argv:
        print('[..] ending ' + current + ' now (' + last_resort(current) + ')')
        return 0 if signal_run(current, last_resort(current)) else 1
    print('[..] stopping ' + current + ' (an interrupt to check.py, as Ctrl+C)')
    if not signal_run(current, 'INT'):
        print('[FAIL] could not reach it - it may have just finished')
        return 1
    print('[OK] interrupt sent - the run ends on its own and its window says so; '
          'if it does not, --stop --force ends it')
    return 0


def setup_wsl():
    """setup_wsl.sh fed to bash with its CRs stripped ([OS] git's autocrlf may give it CRLF line ends on windows)."""
    if shutil.which('wsl') is None:
        print('[FAIL] WSL is not installed (windows: wsl --install -d Ubuntu, then restart)')
        return 1
    with open(os.path.join(HERE, 'setup_wsl.sh'), 'rb') as f:
        script = f.read().replace(b'\r', b'')
    requirements = wsl_path(os.path.join(ROOT, 'files', 'requirements.txt'))
    return subprocess.run(['wsl', '-d', DISTRO, '--', 'bash', '-s', '--', requirements], input=script).returncode


def take_number(args, flag, default):
    if flag in args:
        at = args.index(flag)
        value = int(args[at + 1])
        del args[at:at + 2]
        return value
    return default


def main(argv):
    global EVERY, TIMEOUT
    if '--setup-wsl' in argv:
        return setup_wsl()
    if '--stop' in argv:
        return stop_from_outside()
    use_wsl = '--wsl' in argv
    rebuild = '--rebuild' in argv
    shell = '--shell' in argv
    args = [a for a in argv if a not in ('--wsl', '--rebuild', '--shell')]
    EVERY = take_number(args, '--every', EVERY)
    TIMEOUT = take_number(args, '--timeout', TIMEOUT)
    # The copy is unpacked into a fresh folder: Docker's container is new each run; in WSL the old copy is moved
    # aside (fusion-linux-copy.old, replacing the one before) - nothing deleted with rm (user rule)
    unpack = 'mkdir -p "$W" && tar -xf "$T" -C "$W" && cd "$W" && '
    check = 'exec python check.py ' + shlex.join(args)   # exec: check.py is the process a stop reaches
    if '--cmd' in args:   # any command in check.py's place - e.g. pytest on the failing tests, with their detail
        at = args.index('--cmd')
        check = 'exec ' + args[at + 1]
    log_dir = os.path.join(ROOT, 'logs', 'last')
    os.makedirs(log_dir, exist_ok=True)
    log = os.path.join(log_dir, 'linux.log')
    folder = os.path.join(WORK, 'run')   # src.tar written over each run
    os.makedirs(folder, exist_ok=True)
    tar = pack(folder)
    if use_wsl:
        if shutil.which('wsl') is None:
            print('[FAIL] WSL is not installed (windows: wsl --install -d Ubuntu, then restart)')
            return 1
        env = ('export PYTHONUNBUFFERED=1 PATH="$HOME/.fusion-linux/bin:$HOME/.fusion-linux/venv/bin:$PATH"; '
               'W="$HOME/fusion-linux-copy"; T=' + shlex.quote(wsl_path(tar)) + '; '
               'if [ -d "$W" ]; then mv -T "$W" "$W.old" 2>/dev/null || { mv "$W.old" "$W.older.$$" && mv -T "$W" "$W.old"; }; fi; ')
        if shell:
            return subprocess.run(['wsl', '-d', DISTRO, '--', 'bash', '-c', env + unpack + 'exec bash']).returncode
        # setsid: the run its own process group, noted for a stop
        inner = env + 'mkdir -p "$HOME/.fusion-linux"; echo $$ > ' + WSL_PID + '; ' + unpack + check
        return run(['wsl', '-d', DISTRO, '--', 'setsid', '--wait', 'bash', '-c', inner], log,
                   ['wsl', '-d', DISTRO, '--'] + PS, 'wsl')
    if shutil.which('docker') is None:
        print('[FAIL] Docker is not installed (windows / macos: Docker Desktop; linux: docker.io)')
        return 1
    if rebuild or not have_image():
        code = build_image()
        if code != 0:
            print('[FAIL] the Docker image did not build')
            return code
    env = 'W=/work/fusion; T=/in/src.tar; '
    name = 'fusion-linux-%d' % os.getpid()   # named, so a progress line can look inside it and a stop reach it
    # PYTHONUNBUFFERED: Python in the container prints each line as it comes, not in blocks
    base = ['docker', 'run', '--rm', '--name', name, '-e', 'PYTHONUNBUFFERED=1', '-v', folder + ':/in:ro']
    if shell:
        return subprocess.run(base + ['-it', IMAGE, 'bash', '-c', env + unpack + 'exec bash']).returncode
    return run(base + [IMAGE, 'bash', '-c', env + unpack + check], log, ['docker', 'exec', name] + PS,
               'docker ' + name)


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
