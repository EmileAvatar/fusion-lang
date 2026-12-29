"""Task 62 - comptime levels 1 and 2 (D.237, D.238).

    const int KB = 1024
    const int BUFFER = 4 * KB               // worked out while compiling - 4096 in the C
    int[BUFFER] data                        // an array's size may name a const
    assert BUFFER <= 65536, "fits a page"   // all constants: checked while compiling
    assert total > 0, "no total"            // else while running - an AssertionError; left out of a release build

Every program runs under the leak check.
"""
import os
import subprocess
import sys

import pytest

from src.config import ProjectConfigError, load_project_config
from tests.test_end_to_end import compile_and_run
from tests.test_structs import errors_of, main
from tools.system_names import built_program


def run(source: str) -> list:
    code, out, err = compile_and_run(source)
    assert code == 0, out + err
    return [line for line in out.strip().splitlines() if not line.startswith('[freed')]


def build(tmp_path, source: str, settings: str = '') -> tuple:
    """Build through main.py; (exit code, output, the C)."""
    if settings:
        (tmp_path / 'settings.toml').write_text(settings, encoding='utf-8')
    (tmp_path / 'main.fusion').write_text(source, encoding='utf-8')
    repo = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    built = subprocess.run([sys.executable, os.path.join(repo, 'main.py'), str(tmp_path / 'main.fusion')],
                           capture_output=True, text=True, encoding='utf-8')
    assert built.returncode == 0, built.stdout + built.stderr
    ran = subprocess.run([str(built_program(tmp_path / 'main'))], capture_output=True, text=True, encoding='utf-8')
    return ran.returncode, ran.stdout + ran.stderr, (tmp_path / 'main.c').read_text(encoding='utf-8')


# ---- 62.1 constants worked out while compiling ----

def test_a_chain_of_constants_is_worked_out(tmp_path):
    code, out, c = build(tmp_path, 'const int KB = 1024\nconst int BUFFER = 4 * KB\nconst bool ON = not false\n\n'
                                   + main('print("{BUFFER} {ON}")'))
    assert (code, out) == (0, '4096 true\n')
    assert 'fusion_g_BUFFER = 4096;' in c                      # no multiplication left to run


def test_an_array_size_names_a_const():
    assert run('const int SIZE = 3\nconst int ROWS = 2\nconst int COLS = ROWS + 1\n\n' + main(
        'int[SIZE] xs\nint[ROWS][COLS] grid\nxs[2] = 7\ngrid[1][2] = 5\nint a = xs[2]\nint b = grid[1][2]\n'
        'int n = xs.length\nprint("{a} {b} {n}")')) == ['7 5 3']


@pytest.mark.parametrize('const, message', [
    ('const byte SMALL = 200 + 100', "const SMALL = 300 - past byte's range (0 to 255)"),
    ('const short S = 32767 + 1', "const S = 32768 - past short's range (-32768 to 32767)"),
    ('const int B = 2147483647 + 1', "const B = 2147483648 - past int's range"),
    ('const int Z = 5 / 0', "const Z: divided by 0 - worked out while compiling"),
])
def test_a_constant_past_its_type(const, message):
    assert message in errors_of(const + '\n\n' + main('print("x")'))


def test_a_value_that_fits_its_type():
    assert run('const byte A = 100 + 50\nconst long L = 3000000000 * 2\n\n' + main('print("{A} {L}")')) == [
        '150 6000000000']


@pytest.mark.parametrize('top, name, message', [
    ('const int N = 0\n', 'N', "An array's size 'N' is 0 - a whole number of 1 or more"),
    ('int n = 3\n', 'n', "An array's size 'n' must be a const whole number"),
    ('', 'MISSING', "An array's size 'MISSING' must be a const whole number"),
])
def test_bad_array_sizes(top, name, message):
    assert message in errors_of(top + '\n' + main(f'int[{name}] xs\nprint("x")'))


def test_a_const_made_by_a_call_still_works_when_the_program_starts():
    top = 'int function seven() : 7\n\nconst int S = seven()\n\n'
    assert run(top + main('print("{S}")')) == ['7']


# ---- 62.2 assert ----

def test_an_assert_of_constants_true_adds_nothing(tmp_path):
    code, out, c = build(tmp_path, 'const int BUFFER = 4096\n\n' + main(
        'assert BUFFER <= 65536, "fits a page"\nassert Fusion.Settings.maxIterations == 0\nprint("ok")'))
    assert (code, out) == (0, 'ok\n')
    assert 'AssertionError, "main.fusion' not in c


def test_an_assert_of_constants_false_is_a_compile_error():
    assert 'This assert is false while compiling - the buffer must fit a page (D.238)' in errors_of(
        'const int BUFFER = 70000\n\n' + main('assert BUFFER <= 65536, "the buffer must fit a page"'))


def test_an_assert_on_a_setting_false():
    assert 'This assert is false while compiling (D.238)' in errors_of(main('assert Fusion.Settings.maxIterations > 0'))


def test_a_running_assert_true_and_false_caught():
    assert run(main('int total = 0\nassert total == 0, "starts empty"\ntry\n    assert total > 0, "no total"\n'
                    'catch AssertionError e\n    print("caught: {e}")\nprint("done")')) == ['caught: no total', 'done']


def test_a_running_assert_in_a_function_passes_to_its_caller():
    top = 'int function half(int n)\n    assert n % 2 == 0, "an even number"\n    return n / 2\n\n'
    assert run(top + main('try\n    int h = half(3)\n    print("{h}")\ncatch AssertionError e\n'
                          '    print("{e}")')) == ['an even number']


def test_uncaught_it_stops_the_program(tmp_path):
    code, out, _ = build(tmp_path, main('int t = 0\nassert t > 0, "no total"\nprint("after")'))
    assert code != 0 and 'Runtime error at main.fusion:3: no total' in out and 'after' not in out


def test_without_a_message(tmp_path):
    code, out, _ = build(tmp_path, main('int t = 0\nassert t > 0'))
    assert code != 0 and 'the assert is false' in out


@pytest.mark.parametrize('body, message', [
    ('assert "yes"', "An assert's condition must be bool, got string"),
    ('string s = "x"\nassert true, s', "An assert's message is written text"),
])
def test_assert_errors(body, message):
    assert message in errors_of(main(body))


# ---- 62.3 [build] mode ----

def test_a_release_build_leaves_running_asserts_out(tmp_path):
    code, out, c = build(tmp_path, main('int t = 0\nassert t > 0, "no total"\nprint("after")'),
                         '[build]\nmode = "release"\n')
    assert (code, out) == (0, 'after\n')
    assert 'no total' not in c


def test_a_release_build_still_checks_constants(tmp_path):
    (tmp_path / 'settings.toml').write_text('[build]\nmode = "release"\n', encoding='utf-8')
    (tmp_path / 'main.fusion').write_text(main('assert 1 > 2, "never"'), encoding='utf-8')
    repo = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    built = subprocess.run([sys.executable, os.path.join(repo, 'main.py'), str(tmp_path / 'main.fusion')],
                           capture_output=True, text=True, encoding='utf-8')
    assert built.returncode != 0 and 'This assert is false while compiling - never' in built.stdout + built.stderr


def test_the_mode_read_in_code():
    assert run(main('string m = Fusion.Settings.build.mode\nprint(m)')) == ['debug']


def test_a_bad_mode(tmp_path):
    (tmp_path / 'settings.toml').write_text('[build]\nmode = "fast"\n', encoding='utf-8')
    (tmp_path / 'main.fusion').write_text(main('print("x")'), encoding='utf-8')
    with pytest.raises(ProjectConfigError, match='build.mode must be "debug" or "release"'):
        load_project_config(str(tmp_path / 'main.fusion'))
