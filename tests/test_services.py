"""Tests for Task 42.52c - `service int` / `service long` and service parameters (files/taskSummary2.md truth
table A; Concurrency.md 3.11 "first test" 1).

Every run is under the leak check (compile_and_run): a service's block is freed with its last handle.
"""

import pytest

from src.lexer import Lexer
from src.parser.parser import Parser
from src.semantic import SemanticAnalyzer
from tests.test_end_to_end import compile_and_run

COUNT = '''
void function count(service int hits, int times)
    for i in range(0, times)
        hits += 1
'''


def run(source: str) -> tuple:
    code, out, err = compile_and_run(source)
    return code, out.replace('\r\n', '\n'), err


def analyze(source: str) -> SemanticAnalyzer:
    analyzer = SemanticAnalyzer()
    analyzer.analyze(Parser(Lexer(source, 't.fusion').tokenize()).parse_program())
    return analyzer


def errors(source: str) -> list:
    return [str(e) for e in analyze(source).errors]


@pytest.mark.parametrize('attempt', range(3))
def test_four_threads_ten_thousand_each_never_lose_an_update(attempt):
    code, out, _ = run(COUNT + '''
void function main()
    service int hits = 0
    for t in range(0, 4)
        go count(hits, 10000)
    print("{hits}")
''')
    assert (code, out) == (0, '40000\n')


def test_a_service_long_and_a_change_reading_itself_is_one_step():
    code, out, _ = run('''
void function grow(service long total, int times)
    for i in range(0, times)
        total = total + 2

void function main()
    service long total = 0
    go grow(total, 5000)
    go grow(total, 5000)
    print("{total}")
''')
    assert (code, out) == (0, '20000\n')


def test_a_read_in_an_if_a_return_and_to_a_plain_parameter():
    code, out, _ = run(COUNT + '''
int function now(service int hits)
    return hits

void function show(int value)
    print("plain {value}")

void function main()
    service int hits = 0
    go count(hits, 100)
    if hits == 100
        print("if read")
    int seen = now(hits)
    print("{seen}")
    show(hits)
''')
    assert (code, out) == (0, 'if read\n100\nplain 100\n')


def test_a_failure_inside_a_locked_statement_gives_the_lock_back():
    code, out, _ = run(COUNT + '''
void function main()
    service int big = 2147483646
    try
        go count(big, 5)
        print("{big}")
    catch OverflowError e
        print("caught")
    print("still {big}")
''')
    assert (code, out) == (0, 'caught\nstill 2147483647\n')


def test_a_service_used_by_main_alone_is_a_warning():
    analyzer = analyze('void function main()\n    service int alone = 1\n    alone += 1\n')
    assert not analyzer.errors
    assert any('never given to a thread' in str(w) for w in analyzer.warnings)


@pytest.mark.parametrize('source, expected', [
    ('void function main()\n    service int x\n', 'needs a value'),
    ('void function main()\n    service double x = 1.0\n', '42.1'),
    (COUNT + 'void function main()\n    service int a = 0\n    service int b = 0\n    go count(a, 1)\n'
             '    go count(b, 1)\n    a = b\n', 'two services'),
    (COUNT + 'void function main()\n    int plain = 0\n    count(plain, 1)\n', 'give it a service'),
    (COUNT + 'int function f(service int h)\n    return 1\n\nvoid function main()\n    service int a = 0\n'
             '    a = f(a)\n', 'split it'),
    (COUNT + 'void function main()\n    service int a = 0\n    go count(a, 1)\n'
             '    var f = func(int x) : x + a\n', 'lambda'),
])
def test_what_a_service_cannot_do(source, expected):
    found = errors(source)
    assert any(expected in e for e in found), found
