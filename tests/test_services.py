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


# ---------------------------------------------------------------- 42.52d: an object as a service, service(x).run

BANK = '''
class Person
    public string name = ""
    constructor(string name)
        this.name = name

class Account
    public int balance = 0
    public Person owner
    constructor(int balance)
        this.balance = balance
    public void function withdraw(int amount)
        if balance >= amount
            balance -= amount

void function withdrawChecked(service Account account, int amount)
    service(account).run
        if account.balance >= amount
            account.balance -= amount
'''


@pytest.mark.parametrize('attempt', range(3))
def test_concurrent_withdrawals_never_break_the_balance(attempt):
    code, out, _ = run(BANK + '''
void function many(service Account account, int times)
    for i in range(0, times)
        account.withdraw(1)
        account.balance += 1
        withdrawChecked(account, 1)

void function main()
    service Account account = Account(100000)
    go many(account, 10000)
    go many(account, 10000)
    go withdrawChecked(account, 100)
    int b = account.balance
    print("{b}")
''')
    assert (code, out) == (0, '79900\n')


def test_only_one_of_two_withdrawals_passes_the_check():
    code, out, _ = run(BANK + '''
void function main()
    service Account account = Account(1000)
    go withdrawChecked(account, 800)
    go withdrawChecked(account, 800)
    int b = account.balance
    print("{b}")
''')
    assert (code, out) == (0, '200\n')


def test_a_return_inside_run_gives_the_service_back():
    code, out, _ = run(BANK + '''
int function takeAll(service Account account)
    service(account).run
        int all = account.balance
        account.balance = 0
        return all

void function main()
    service Account account = Account(70)
    int got = takeAll(account)
    account.balance += 5
    int b = account.balance
    print("{got} {b}")
''')
    assert (code, out) == (0, '70 5\n')


def test_a_null_inside_run_is_a_null_error_and_the_service_is_given_back():
    # Rule 4b: without a check the null is a NullError a catch handles; with ?. the code runs on
    code, out, _ = run(BANK + '''
void function main()
    service Account account = Account(5)
    try
        service(account).run
            string who = account.owner.name
            print(who)
    catch NullError e
        print("null caught")
    service(account).run
        string who = account.owner?.name ?? "nobody"
        print(who)
    withdrawChecked(account, 1)
    int b = account.balance
    print("{b}")
''')
    assert (code, out) == (0, 'null caught\nnobody\n4\n')


def test_byval_copies_out_of_a_service():
    code, out, _ = run(BANK + '''
void function main()
    service Account account = Account(5)
    withdrawChecked(account, 1)
    Account copy = byVal account
    copy.balance = 99
    int b = account.balance
    print("{b} {copy.balance}")
''')
    assert (code, out) == (0, '4 99\n')


@pytest.mark.parametrize('body, expected', [
    ('    Account other = account\n', 'Nothing escapes'),
    ('    Person p = account.owner\n', 'Nothing escapes'),
    ('    if account.balance > 1\n        print("x")\n', 'read it into a variable'),
    ('    account = Account(2)\n', 'never the object itself'),
    ('    int n = 1\n    service(n).run\n        print("x")\n', "isn't a service"),
    ('    service(account).run\n        go withdrawChecked(account, 1)\n', "'go' inside"),
    ('    service int hits = 0\n    service(account).run\n        hits += 1\n', 'A second service'),
])
def test_what_an_object_service_cannot_do(body, expected):
    found = errors(BANK + 'void function main()\n    service Account account = Account(5)\n'
                          '    withdrawChecked(account, 1)\n' + body)
    assert any(expected in e for e in found), found
