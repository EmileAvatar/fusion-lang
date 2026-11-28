"""Task 61.1b - `loopCounter`: every loop's pass count, made by the compiler (D.235).

    for row in rows                     // loopCounter[0] - the outermost loop in this function
        for cell in row                 // loopCounter[1]
            long r = loopCounter[0]     // loopCounter alone is [0]; 1 in the first pass
        with
            check >= 1000               // a check's `>= N` counts its own loop

Read only, a name kept by the compiler; each function call (stack frame) has its own. Replaces `loop.count`.
Every program runs under the leak check.
"""
import pytest

from src.parser.parser import ParserError
from tests.test_end_to_end import compile_and_run
from tests.test_structs import errors_of, main, parse


def run(body: str, top: str = '') -> list:
    code, out, err = compile_and_run(top + main(body))
    assert code == 0, out + err
    return [line for line in out.strip().splitlines() if not line.startswith('[freed')]


# ---- the truth table (spec 070): loops nested x read alone / by index x in the body / a check ----

def test_one_loop_alone_in_the_body_and_a_check():
    assert run('for x in 5...9\n    print("{loopCounter}: {x}")\nwith\n    check loopCounter >= 3\n'
               '        print("stop at {loopCounter}")') == ['1: 5', '2: 6', '3: 7', 'stop at 3']


def test_a_while_loop():
    assert run('int k = 0\nwhile k < 9\n    k = k + 2\nwith\n    check loopCounter >= 2\n'
               '        print("k {k} after {loopCounter}")') == ['k 4 after 2']


def test_two_nested_loops_by_index_and_alone():
    assert run('for row in 0...1\n    for cell in 0...1\n        long o = loopCounter[0]\n'
               '        long i = loopCounter[1]\n        print("{o}.{i} {loopCounter}")') == [
        '1.1 1', '1.2 1', '2.1 2', '2.2 2']


def test_three_nested_loops():
    assert run('for a in 0...1\n    for b in 0...0\n        for c in 0...1\n            long x = loopCounter[0]\n'
               '            long z = loopCounter[2]\n            print("{x} {z}")') == ['1 1', '1 2', '2 1', '2 2']


def test_an_inner_check_counts_its_own_loop():
    assert run('for row in 0...2\n    for cell in 0...9\n        int y = cell\n    with\n        check >= 2\n'
               '            long r = loopCounter[0]\n            long c = loopCounter[1]\n'
               '            print("row {r} stopped at {c}")') == [
        'row 1 stopped at 2', 'row 2 stopped at 2', 'row 3 stopped at 2']


def test_loops_one_after_another_each_count_from_one():
    assert run('for a in 0...1\n    print("a {loopCounter}")\nfor b in 0...1\n    print("b {loopCounter}")') == [
        'a 1', 'a 2', 'b 1', 'b 2']


def test_a_function_called_in_a_loop_has_its_own():
    top = 'long function inner()\n    long last = 0\n    for i in 0...2\n        last = loopCounter\n    return last\n\n'
    assert run('for x in 0...1\n    long got = inner()\n    print("{loopCounter} {got}")', top) == ['1 3', '2 3']


def test_recursion_each_call_its_own():
    top = ('long function depth(int n)\n    long total = 0\n    for i in 0...2\n        if n > 0 and i == 0\n'
           '            total = total + depth(n - 1)\n        long c = loopCounter\n        total = total + c\n'
           '    return total\n\n')
    assert run('long d = depth(2)\nprint("{d}")', top) == ['18']


def test_a_lambda_in_a_loop_is_a_frame_of_its_own():
    assert "'loopCounter' is the pass count of a loop - use it inside one" in errors_of(main(
        'for x in 0...1\n    List<int> xs = [1, 2]\n    List<long> ys = xs.map(func(int n) : n + loopCounter)'))


# ---- errors ----

@pytest.mark.parametrize('body, message', [
    ('int loopCounter = 5', "'loopCounter' is kept by the compiler - every loop's pass count, read only"),
    ('for loopCounter in 0...2\n    print("x")', "'loopCounter' is kept by the compiler"),
    ('for i in 0...2\n    loopCounter = 1', "'loopCounter' is read only - the compiler counts the passes (D.235)"),
    ('long x = loopCounter', "'loopCounter' is the pass count of a loop - use it inside one (D.235)"),
    ('for i in 0...2\n    long x = loopCounter[1]', "loopCounter[1] - 1 loop around here: [0] (D.235)"),
    ('int j = 0\nfor i in 0...2\n    long x = loopCounter[j]', "loopCounter[...] takes a written number"),
])
def test_errors(body, message):
    assert message in errors_of(main(body))


@pytest.mark.parametrize('top', ['void function loopCounter()\n    print("x")\n\n',
                                 'struct S\n    int loopCounter\n\n',
                                 'void function f(int loopCounter)\n    print("x")\n\n'])
def test_kept_in_every_declaration(top):
    assert "'loopCounter' is kept by the compiler" in errors_of(top + main('print("x")'))


def test_loop_count_is_now_loop_counter():
    with pytest.raises(ParserError, match="'loop.count' is now 'loopCounter'"):
        parse(main('for x in 0...2\n    long n = loop.count'))
