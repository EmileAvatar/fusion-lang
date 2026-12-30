"""The self-hosted compiler (selfhost/), built by the Python compiler once per version of the sources (35.1a).

Used by tests/test_selfhost.py (its `selfhost` fixture) and tools/selfhost_compare.py: the first caller builds it into a
shared folder under a lock, the others wait for it. FUSION_SELFHOST_STAGE=2 (35.14e): the compiler the self-hosted one
builds from its own source instead.
"""
import hashlib
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from tools.system_names import built_program  # noqa: E402

BUILD_DIR = Path(tempfile.gettempdir()) / 'fusion_selfhost_build'
STAGE = os.environ.get('FUSION_SELFHOST_STAGE', '1')
COPY_IGNORE = shutil.ignore_patterns('*.exe', '*.c', 'prototype', 'main', 'stage2')


def fingerprint() -> str:
    """What the built compiler depends on: the self-hosted sources, the Python compiler, the run-time."""
    digest = hashlib.sha256()
    for folder, pattern in ((ROOT / 'selfhost', '*.fusion'), (ROOT / 'selfhost', 'settings.toml'),
                            (ROOT / 'src', '*.py'), (ROOT / 'runtime', '*.h')):
        for path in sorted(folder.rglob(pattern)):
            stat = path.stat()
            digest.update(f'{path.relative_to(ROOT)}:{stat.st_size}:{stat.st_mtime_ns}\n'.encode())
    digest.update(str((ROOT / 'main.py').stat().st_mtime_ns).encode())
    digest.update(STAGE.encode())
    return digest.hexdigest()


def build_folder(print_: str) -> Path:
    """A folder of its own for each version of the sources - so a file moved out of selfhost/ is never left in the copy"""
    return BUILD_DIR / f'selfhost-{print_[:16]}'


def _build(print_: str) -> None:
    """Copy selfhost/ into its build folder and build it there (the caller holds the lock)."""
    folder = build_folder(print_)
    shutil.copytree(ROOT / 'selfhost', folder, dirs_exist_ok=True, ignore=COPY_IGNORE)
    result = subprocess.run([sys.executable, str(ROOT / 'main.py'), str(folder / 'main.fusion')],
                            capture_output=True, text=True, timeout=300)
    if result.returncode != 0:
        raise RuntimeError('building selfhost/main.fusion failed:\n' + result.stdout + result.stderr)
    if STAGE == '2':
        stage2 = folder / 'stage2'
        shutil.copytree(ROOT / 'selfhost', stage2, dirs_exist_ok=True, ignore=COPY_IGNORE)
        result = subprocess.run([str(built_program(folder / 'main')), str(stage2 / 'main.fusion'),
                                 '--runtime', str(ROOT / 'runtime')], capture_output=True, timeout=300)
        if result.returncode != 0:
            raise RuntimeError('building stage 2 failed:\n' + result.stdout.decode('utf-8', 'replace'))
    (BUILD_DIR / 'fingerprint').write_text(print_, encoding='utf-8')


def selfhost_exe() -> Path:
    """The built compiler - built now if the sources changed, or waited for while another process builds it."""
    print_ = fingerprint()
    exe = built_program(build_folder(print_) / ('stage2/main' if STAGE == '2' else 'main'))
    done = BUILD_DIR / 'fingerprint'
    lock = Path(str(BUILD_DIR) + '.lock')
    BUILD_DIR.mkdir(exist_ok=True)
    waited = 0.0
    while not (done.exists() and done.read_text(encoding='utf-8') == print_ and exe.exists()):
        try:
            os.mkdir(lock)                         # this process builds it
        except FileExistsError:
            if time.time() - lock.stat().st_mtime > 600:
                os.rmdir(lock)                     # left by a run that stopped - take it over
            time.sleep(0.5)
            waited += 0.5
            if waited >= 600:
                raise RuntimeError('waited 10 minutes for another process to build the self-hosted compiler')
            continue
        try:
            if not (done.exists() and done.read_text(encoding='utf-8') == print_ and exe.exists()):
                _build(print_)
        finally:
            os.rmdir(lock)
    return exe


if __name__ == '__main__':
    print(selfhost_exe())
