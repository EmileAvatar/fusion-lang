"""Task 61.3 - do-while (D.231).

    do
        guess = ask()
    while guess != secret
    with
        check >= 10             // the `with` part after the condition - its checks run before it

The body runs once before the condition is tested; `continue` goes to the condition; `break`, labels and
`loopCounter` as in any loop. Every program runs under the leak check.
"""
import pytest

from src.parser.parser import ParserError
from tests.test_end_to_end import compile_and_run
from tests.test_structs import main, parse


def run(body: str, top: str = '') -> list:
    code, out, err = compile_and_run(top + main(body))
    assert code == 0, out + err
    return [line for line in out.strip().splitlines() if not line.startswith('[freed')]


def test_runs_once_when_the_condition_is_false_at_the_start():
    assert run('int n = 10\ndo\n    print("once {n}")\nwhile n < 5\nprint("after")') == ['once 10', 'after']


def test_runs_until_the_condition_is_false():
    assert run('int n = 0\ndo\n    n = n + 1\nwhile n < 3\nprint("{n}")') == ['3']


def test_braces():
    assert run('int b = 0\ndo {\n    b = b + 1\n} while b < 3\nprint("b {b}")') == ['b 3']


def test_continue_goes_to_the_condition():
    assert run('int k = 0\ndo\n    k = k + 1\n    if k == 2\n        continue\n    print("k {k}")\nwhile k < 3') == [
        'k 1', 'k 3']


def test_break():
    assert run('int k = 0\ndo\n    k = k + 1\n    if k == 2\n        break\nwhile k < 9\nprint("{k}")') == ['2']


def test_the_with_part_runs_before_the_condition():
    assert run('int k = 0\ndo\n    k = k + 1\nwhile k < 4\nwith\n    check 2\n        print("hook {loopCounter}")\n'
               '    check >= 3\n        print("own end at {k}")') == ['hook 2', 'own end at 3']


def test_nested_with_a_label_and_loop_counter():
    assert run('int i = 0\nouter: do\n    i = i + 1\n    int j = 0\n    do\n        j = j + 1\n'
               '        long o = loopCounter[0]\n        long n = loopCounter[1]\n        print("{o}.{n}")\n'
               '        if i == 2\n            break outer\n    while j < 2\nwhile i < 9') == ['1.1', '1.2', '2.1']


def test_a_string_freed_on_each_pass():
    assert run('int n = 0\ndo\n    string s = "pass {n}"\n    print(s)\n    n = n + 1\nwhile n < 2') == [
        'pass 0', 'pass 1']


def test_without_the_while():
    with pytest.raises(ParserError, match="Expected 'while' and the condition after a do block"):
        parse(main('do\n    print("x")\nprint("y")'))
