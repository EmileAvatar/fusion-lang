"""Tests for Task 42.52b - `go f(...)` and the waits the compiler places (D.396, D.397).

files/taskSummary2.md truth tables C (what a thread is given) and D (where the parent waits, errors). Every run is
under the leak check (compile_and_run), so the values copied for each thread are freed by it.
"""

import pytest

from src.lexer import Lexer
from src.parser.parser import Parser
from src.semantic import SemanticAnalyzer
from tests.test_end_to_end import compile_and_run

WORK = '''
void function work(int n, string name)
    print("{name} {n}")

void function bad(int n)
    if n > 1
        throw Error("bad {n}")
'''


def run(main: str) -> tuple:
    code, out, err = compile_and_run(WORK + main)
    return code, out.replace('\r\n', '\n'), err


def errors(source: str) -> list:
    analyzer = SemanticAnalyzer()
    assert not analyzer.analyze(Parser(Lexer(WORK + source, 't.fusion').tokenize()).parse_program())
    return [str(e) for e in analyzer.errors]


# ---------------------------------------------------------------- table D: where the parent waits

def test_the_parent_waits_before_it_reads_a_value_a_thread_was_given():
    code, out, _ = run('''
void function main()
    int hits = 3
    go work(hits, "thread")
    print("{hits}")
''')
    assert (code, out) == (0, 'thread 3\n3\n')


def test_a_change_to_a_value_given_waits_too():
    code, out, _ = run('''
void function main()
    int hits = 3
    go work(hits, "thread")
    hits += 1
    print("main {hits}")
''')
    assert (code, out) == (0, 'thread 3\nmain 4\n')


def test_giving_the_same_value_to_another_thread_is_not_a_use():
    # both start before either is waited for: the second go is not a use of `hits`
    code, out, _ = run('''
void function main()
    int hits = 3
    go work(hits, "one")
    go work(hits, "two")
    print("main {hits}")
''')
    lines = out.splitlines()
    assert code == 0 and lines[-1] == 'main 3' and sorted(lines[:2]) == ['one 3', 'two 3']


def test_threads_started_in_a_loop_are_waited_for_after_the_loop():
    code, out, _ = run('''
void function main()
    for i in range(0, 4)
        go work(i, "t")
    print("after")
''')
    lines = out.splitlines()
    assert code == 0 and lines[-1] == 'after' and sorted(lines[:4]) == ['t 0', 't 1', 't 2', 't 3']


def test_a_return_waits_for_the_threads_first():
    code, out, _ = run('''
int function twice(int n)
    go work(n, "r")
    return n * 2

void function main()
    int x = twice(5)
    print("{x}")
''')
    assert (code, out) == (0, 'r 5\n10\n')


def test_threads_of_an_if_are_waited_for_at_its_end():
    code, out, _ = run('''
void function main()
    int n = 7
    if n > 0
        go work(1, "inside")
    print("after if")
''')
    assert (code, out) == (0, 'inside 1\nafter if\n')


def test_main_ends_only_after_every_thread():
    code, out, _ = run('''
void function main()
    go work(1, "last")
''')
    assert (code, out) == (0, 'last 1\n')


# ---------------------------------------------------------------- table D: errors (D.396)

def test_one_thread_failing_is_thrown_where_the_parent_waits():
    code, out, _ = run('''
void function main()
    int a = 1
    int b = 2
    try
        go bad(a)
        go bad(b)
        int sum = a + b
        print("{sum}")
    catch Error err
        print("caught: {err.message}")
''')
    assert (code, out) == (0, 'caught: bad 2\n')


def test_several_failing_are_one_error_a_line_each_in_the_order_started():
    code, out, _ = run('''
void function main()
    try
        for i in range(0, 4)
            go bad(i)
        print("not reached")
    catch Error err
        print(err.message)
''')
    assert (code, out) == (0, '2 threads failed:\n  - bad 2\n  - bad 3\n')


def test_a_failure_nobody_catches_stops_the_program():
    code, out, err = run('''
void function main()
    go bad(5)
''')
    assert code != 0 and 'bad 5' in err


def test_a_failure_passes_to_the_caller():
    code, out, _ = run('''
void function start(int n)
    go bad(n)

void function main()
    try
        start(3)
    catch Error err
        print("caller caught: {err.message}")
''')
    assert (code, out) == (0, 'caller caught: bad 3\n')


def test_an_error_in_the_parent_joins_its_threads_first():
    code, out, _ = run('''
void function main()
    int zero = 0
    try
        go work(1, "still runs")
        int never = 5 / zero
    catch DivideByZeroError e
        print("caught")
''')
    assert code == 0 and sorted(out.splitlines()) == ['caught', 'still runs 1']


# ---------------------------------------------------------------- table C: what a thread is given

def test_a_struct_with_a_string_is_copied_for_the_thread():
    code, out, _ = run('''
struct Job
    string name
    int size

void function doJob(Job job)
    print("{job.name} {job.size}")

void function main()
    Job job = Job("pack", 3)
    go doJob(job)
    print("main {job.name}")
''')
    assert (code, out) == (0, 'pack 3\nmain pack\n')


@pytest.mark.parametrize('source, expected', [
    ('int function one(int n)\n    return n\n\nvoid function main()\n    go one(1)\n', 'gives a value'),
    ('void function takes(List<int> xs)\n    print(xs.length())\n\nvoid function main()\n'
     '    List<int> xs = [1]\n    go takes(xs)\n', '42.52d'),
    ('void function main()\n    int n = 1\n    go work(byVal n, "x")\n', '42.52d'),
    ('void function main()\n    go print("x")\n', "isn't one"),
])
def test_what_a_thread_cannot_be_given_yet(source, expected):
    assert any(expected in e for e in errors(source)), errors(source)


def test_go_runs_a_call():
    with pytest.raises(Exception, match="'go' runs a call"):
        Parser(Lexer('void function main()\n    go 5\n', 't.fusion').tokenize()).parse_program()
