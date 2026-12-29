"""Task 61.2 - the `loop` statement and how a loop ends (D.230, D.233, D.234).

    loop                        // no condition of its own
        line = next()
        if line == "quit"
            break               // a break or return only: [safety] loopLimit is added (default 1,000,000)
    with
        check >= 1000           // a sure end - nothing added

A `loop` with no way out is an error; a check on another value is a warning (the limit stays); a check on
local variables the loop never changes is an error (any loop). The truth table: files/spec/070-ControlFlow.md.
"""
import os
import subprocess
import sys

import pytest

from src.config import ProjectConfigError, load_project_config
from tests.test_end_to_end import compile_and_run
from tests.test_structs import errors_of, main
from tests.test_loop_checks import run_with_limit
from tools.system_names import built_program


def run(body: str, top: str = '') -> list:
    code, out, err = compile_and_run(top + main(body))
    assert code == 0, out + err
    return [line for line in out.strip().splitlines() if not line.startswith('[freed')]


def build(tmp_path, body: str, settings: str = '') -> tuple:
    """Build through main.py (settings.toml when given); (exit code, output, warnings, the C)."""
    if settings:
        (tmp_path / 'settings.toml').write_text(settings, encoding='utf-8')
    (tmp_path / 'main.fusion').write_text(main(body), encoding='utf-8')
    repo = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    built = subprocess.run([sys.executable, os.path.join(repo, 'main.py'), str(tmp_path / 'main.fusion')],
                           capture_output=True, text=True, encoding='utf-8')
    assert built.returncode == 0, built.stdout + built.stderr
    ran = subprocess.run([str(built_program(tmp_path / 'main'))], capture_output=True, text=True, encoding='utf-8')
    return ran.returncode, ran.stdout + ran.stderr, built.stdout + built.stderr, (tmp_path / 'main.c').read_text(encoding='utf-8')


# ---- the truth table: how it ends x a check x the limit ----

def test_no_way_out_is_an_error():
    assert 'This loop has no way out - add a break, return, exit loop or a check that ends it (D.233)' in \
        errors_of(main('loop\n    print("x")'))


def test_a_break_inside_a_nested_loop_is_not_a_way_out():
    assert 'This loop has no way out' in errors_of(main('loop\n    for i in 0...2\n        break'))


def test_a_break_inside_a_match_is_not_a_way_out():
    assert 'This loop has no way out' in errors_of(main(
        'int n = 0\nloop\n    match n\n        case 0\n            break\n        else\n            n = 1'))


def test_a_break_ends_it(tmp_path):
    code, out, _, c = build(tmp_path, 'int t = 0\nloop\n    t = t + 3\n    if t > 10\n        break\nprint("{t}")')
    assert (code, out) == (0, '12\n')
    assert 'the loop passed [safety] loopLimit - 1000000 passes' in c          # the limit, just in case


def test_a_return_ends_it_and_counts_as_returning():
    top = 'int function find(int target)\n    int n = 0\n    loop\n        n = n + 1\n        if n == target\n' \
          '            return n\n\n'
    assert run('int f = find(4)\nprint("{f}")', top) == ['4']


def test_a_labelled_break_from_an_inner_loop():
    assert run('int t = 0\nouter: loop\n    loop\n        t = t + 1\n        if t > 5\n            break outer\n'
               'print("{t}")') == ['6']


def test_exit_ends_it():
    assert run('print("once")\nloop\n    exit(0)') == ['once']


def test_a_sure_end_adds_nothing(tmp_path):
    code, out, warnings, c = build(tmp_path, 'int k = 0\nloop\n    k = k + 1\nwith\n    check >= 5\n'
                                             '        print("own end at {loopCounter}")')
    assert (code, out) == (0, 'own end at 5\n')
    assert 'loopLimit' not in c and 'may never be true' not in warnings


def test_a_check_on_loop_counter_is_a_sure_end(tmp_path):
    code, out, warnings, c = build(tmp_path, 'int k = 0\nloop\n    k = k + 2\nwith\n    check loopCounter >= 4\n'
                                             '        print("k {k}")')
    assert (code, out) == (0, 'k 8\n')
    assert 'loopLimit' not in c and 'may never be true' not in warnings


def test_a_check_on_another_value_warns_and_keeps_the_limit(tmp_path):
    code, out, warnings, c = build(tmp_path, 'int k = 0\nloop\n    k = k + 1\nwith\n    check k >= 100\n'
                                             '        print("k {k}")')
    assert (code, out) == (0, 'k 100\n')
    assert 'This check may never be true - [safety] loopLimit is added to the loop' in warnings
    assert 'the loop passed [safety] loopLimit' in c


def test_past_the_limit_a_loop_limit_error_a_catch_handles():
    assert run('int k = 0\ntry\n    loop\n        k = k - 1\n    with\n        check k > 5\n'
               'catch LoopLimitError e\n    print("{e}")\n    print("{k}")') == [
        'the loop passed [safety] loopLimit - 1000000 passes', '-1000000']


def test_a_smaller_loop_limit_from_the_settings(tmp_path):
    code, out, _, _ = build(tmp_path, 'int k = 0\ntry\n    loop\n        k = k + 1\n        if k < 0\n'
                                      '            break\ncatch LoopLimitError e\n    print("{e}")',
                            '[safety]\nloopLimit = 50\n')
    assert (code, out) == (0, 'the loop passed [safety] loopLimit - 50 passes\n')


def test_zero_turns_the_limit_off(tmp_path):
    _, out, _, c = build(tmp_path, 'int t = 0\nloop\n    t = t + 1\n    if t > 3\n        break\nprint("{t}")',
                         '[safety]\nloopLimit = 0\n')
    assert out == '4\n' and '_pass' not in c


def test_max_iterations_smaller_wins(tmp_path):
    body = 'int k = 0\nloop\n    k = k + 1\n    if k < 0\n        break'
    code, output = run_with_limit(tmp_path, body, 30)
    assert code != 0 and 'the loop passed [safety] maxIterations - 30 passes' in output


@pytest.mark.parametrize('value', ['-1', '"lots"', 'true'])
def test_bad_loop_limits(tmp_path, value):
    (tmp_path / 'settings.toml').write_text(f'[safety]\nloopLimit = {value}\n', encoding='utf-8')
    (tmp_path / 'main.fusion').write_text(main('print("x")'), encoding='utf-8')
    with pytest.raises(ProjectConfigError, match='safety.loopLimit must be a whole number'):
        load_project_config(str(tmp_path / 'main.fusion'))


def test_braces_and_end_style():
    assert run('int t = 0\nloop {\n    t = t + 1\n    if t > 2 { break }\n}\nprint("{t}")') == ['3']
    assert run('int t = 0\nloop\n    t = t + 1\n    if t > 1\n        break\nend loop\nprint("{t}")') == ['2']


# ---- a check that never changes (any loop - D.234) ----

def test_a_check_on_a_variable_the_loop_never_changes():
    assert "This check reads 'limit', which the loop never changes - it is true at the first pass or never" in \
        errors_of(main('int limit = 5\nint n = 0\nwhile n < 9\n    n = n + 1\nwith\n    check limit < 3'))


def test_a_variable_changed_in_a_call_is_not_an_error():
    top = 'void function bump(int[] xs)\n    xs[0] = 9\n\n'
    assert run('int[1] xs = [0]\nint n = 0\nwhile n < 3\n    n = n + 1\n    bump(xs)\n'
               'with\n    check xs[0] == 9\n        print("changed after {n}")', top) == ['changed after 1']
