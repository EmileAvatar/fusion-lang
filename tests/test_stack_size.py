"""[build] stackSize - the main thread's stack, the same on every system (Task 35.16a, D.405).

A recursion about 3 MB deep: it runs with the default (8 MB - Windows' own is 1 MB, so the link flag must be there),
and with stackSize = "1MB" it is a StackOverflowError, never a crash. [OS] tested here on the system the tests run
on - windows (the link flag), linux (the limit set at start, in Docker - tools/linux/linux_check.py); macos not
run yet.
"""
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from main import stack_flags                                    # noqa: E402
from src.config.project_config import ProjectConfigError, load_project_config   # noqa: E402
from tools.system_names import built_program                    # noqa: E402

DEEP = '''int function down(int n) {
    int[256] room
    room[0] = n
    if n == 0 {
        return 0
    }
    return down(n - 1) + room[0] - n + 1
}

void function main() {
    print("{@1}", down(3000))
}
'''


def build_and_run(folder: Path, settings: str = None):
    folder.mkdir(parents=True, exist_ok=True)
    source = folder / 'deep.fusion'
    source.write_text(DEEP, encoding='utf-8', newline='\n')
    if settings is not None:
        (folder / 'settings.toml').write_text(settings, encoding='utf-8', newline='\n')
    built = subprocess.run([sys.executable, str(ROOT / 'main.py'), str(source)], capture_output=True, text=True,
                           timeout=120)
    assert built.returncode == 0, built.stdout + built.stderr
    return subprocess.run([str(built_program(source))], capture_output=True, text=True, timeout=60)


def test_a_deep_recursion_runs_with_the_default(tmp_path):
    ran = build_and_run(tmp_path)
    assert ran.returncode == 0, ran.stdout + ran.stderr
    assert ran.stdout.strip() == '3000'


def test_past_the_setting_is_a_stack_overflow_error(tmp_path):
    ran = build_and_run(tmp_path, '[build]\nstackSize = "1MB"\n')
    assert ran.returncode != 0
    assert 'went too deep - the stack is full' in ran.stderr and 'at main' in ran.stderr, ran.stderr


def test_a_larger_setting_runs(tmp_path):
    ran = build_and_run(tmp_path, '[build]\nstackSize = "16MB"\n')
    assert ran.returncode == 0 and ran.stdout.strip() == '3000', ran.stdout + ran.stderr


@pytest.mark.parametrize('value', ['"10KB"', '"lots"', '0'])
def test_a_bad_size_is_an_error(tmp_path, value):
    (tmp_path / 'settings.toml').write_text(f'[build]\nstackSize = {value}\n', encoding='utf-8')
    with pytest.raises(ProjectConfigError, match='stackSize'):
        load_project_config(str(tmp_path / 'main.fusion'))


def test_the_flag_on_each_system():
    # [OS] windows: --stack; macos: -stack_size (a multiple of 16 KB); linux / other: none (set at start)
    assert stack_flags(8 * 1024 * 1024, 'win32') == ['-Wl,--stack,8388608']
    assert stack_flags(8 * 1024 * 1024, 'darwin') == ['-Wl,-stack_size,0x800000']
    assert stack_flags(100000, 'darwin') == ['-Wl,-stack_size,0x1c000']
    assert stack_flags(8 * 1024 * 1024, 'linux') == []
