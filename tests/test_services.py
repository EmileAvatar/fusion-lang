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


# ---------------------------------------------------------------- 42.52d2: a plain object promoted for the time

PLAIN = '''
class Account
    public int balance = 0
    constructor(int balance)
        this.balance = balance
    public void function withdraw(int amount)
        if balance >= amount
            balance -= amount

void function drain(Account account, int times)
    for i in range(0, times)
        account.withdraw(1)

void function addMany(List<int> xs, int n)
    for i in range(0, n)
        xs.add(i)
'''


@pytest.mark.parametrize('attempt', range(3))
def test_a_plain_object_given_to_threads_is_one_service_for_all_of_them(attempt):
    # D.398: go x.method() and go f(x) on the same plain object - one service; main alone - a normal call
    code, out, _ = run(PLAIN + '''
void function main()
    Account account = Account(1000)
    account.withdraw(10)
    go account.withdraw(800)
    go account.withdraw(800)
    go drain(account, 50)
    int b = account.balance
    print("{b}")
    account.withdraw(40)
    int after = account.balance
    print("{after}")
''')
    assert (code, out) == (0, '140\n100\n')


def test_a_list_promoted_for_the_time():
    code, out, _ = run(PLAIN + '''
void function main()
    List<int> xs = [1]
    for t in range(0, 4)
        go addMany(xs, 1000)
    int n = xs.length()
    print("{n}")
''')
    assert (code, out) == (0, '4001\n')


def test_byval_gives_the_thread_its_own_copy():
    code, out, _ = run(PLAIN + '''
void function main()
    Account account = Account(5)
    go drain(byVal account, 3)
    int b = account.balance
    print("{b}")
''')
    assert (code, out) == (0, '5\n')


def test_an_object_service_given_to_a_plain_parameter():
    code, out, _ = run(PLAIN + '''
void function main()
    service Account account = Account(100)
    go drain(account, 30)
    go account.withdraw(10)
    int b = account.balance
    print("{b}")
''')
    assert (code, out) == (0, '60\n')


def test_an_error_in_the_parent_joins_the_threads_before_the_object_is_freed():
    code, out, _ = run(PLAIN + '''
void function main()
    int zero = 0
    try
        Account inner = Account(50)
        go drain(inner, 20)
        int never = 5 / zero
    catch DivideByZeroError e
        print("caught")
''')
    assert (code, out) == (0, 'caught\n')


@pytest.mark.parametrize('body, expected', [
    ('    for i in range(0, 2)\n        Account a = Account(1)\n        go drain(a, 1)\n', 'inside the loop'),
    ('    go drain(Account(1), 1)\n', 'by its variable'),
    ('    Account a = Account(5)\n    while a.balance > 0\n        go drain(a, 1)\n', 'reads'),
    ('    Account a = Account(1)\n    service int hits = 0\n    go both(a, hits)\n', 'two services or shared'),
    ('    List<int> xs = [1]\n    List<int> ys = [2]\n    go pair(xs, ys)\n', 'two services or shared'),
])
def test_what_a_thread_cannot_be_given(body, expected):
    found = errors(PLAIN + '''
void function both(Account a, service int hits)
    hits += 1

void function pair(List<int> a, List<int> b)
    a.add(b.length())

void function main()
''' + body)
    assert any(expected in e for e in found), found


def test_a_function_that_keeps_its_object_cannot_be_given_one():
    found = errors(PLAIN + '''
List<Account> kept = []

void function keepIt(Account a)
    kept.add(a)

void function main()
    Account a = Account(1)
    go keepIt(a)
''')
    assert any('keeps its' in e for e in found), found


# ---------------------------------------------------------------- 42.52h: the real test - classes holding Lists,
# strings, arrays and a Map (HP.9: an int can be an atomic, so it proves little)

LEDGER = '''
class Entry
    public string who = ""
    public int amount = 0
    constructor(string who, int amount)
        this.who = who
        this.amount = amount

class Ledger
    public List<string> names = []
    public Map<string, int> totals = Map<string, int>()
    public List<Entry> entries = []
    public int[4] slots
    public string last = ""
    public void function add(string who, int amount)
        names.add(who)
        totals[who] = totals.get(who, 0) + amount
        entries.add(Entry(who, amount))
        slots[amount % 4] += 1
        last = who + "!"

void function worker(service Ledger ledger, string who, int times)
    for i in range(0, times)
        ledger.add(who, i)

void function plainWorker(Ledger ledger, string who, int times)
    for i in range(0, times)
        ledger.add(who, i)

void function show(List<string> xs)
    print("x")
'''


@pytest.mark.parametrize('attempt', range(3))
def test_four_threads_fill_a_service_holding_lists_a_map_an_array_and_strings(attempt):
    code, out, _ = run(LEDGER + '''
void function main()
    service Ledger ledger = Ledger()
    for t in range(0, 4)
        go worker(ledger, "w{t}", 1000)
    service(ledger).run
        int n = ledger.names.length()
        int e = ledger.entries.length()
        int w0 = ledger.totals.get("w0", 0)
        int s = ledger.slots[0] + ledger.slots[1] + ledger.slots[2] + ledger.slots[3]
        int sum = 0
        for entry in ledger.entries
            sum += entry.amount
        int chars = 0
        for name in ledger.names
            chars += name.length()
        print("{n} {e} {w0} {s} {sum} {chars}")
''')
    assert (code, out) == (0, '4000 4000 499500 4000 1998000 8000\n')


@pytest.mark.parametrize('attempt', range(3))
def test_a_plain_object_holding_collections_shared_by_threads(attempt):
    code, out, _ = run(LEDGER + '''
void function main()
    Ledger plain = Ledger()
    go plainWorker(plain, "x", 500)
    go plain.add("y", 7)
    go plainWorker(plain, "z", 500)
    int n = plain.names.length()
    int x = plain.totals.get("x", 0)
    int y = plain.totals.get("y", 0)
    int l = plain.last.length()
    print("{n} {x} {y} {l}")
''')
    assert (code, out) == (0, '1001 124750 7 2\n')


@pytest.mark.parametrize('body, expected', [
    ('    List<string> ns = ledger.names\n', 'Nothing escapes'),
    ('    Entry first = ledger.entries[0]\n', 'Nothing escapes'),
    ('    Entry last = ledger.entries.removeLast()\n', 'Nothing escapes'),
    ('    show(ledger.names)\n', 'Nothing escapes'),
    ('    List<Entry> keep = []\n    service(ledger).run\n        for e in ledger.entries\n            keep.add(e)\n',
     'borrow'),
])
def test_nothing_held_inside_a_service_escapes(body, expected):
    found = errors(LEDGER + 'void function main()\n    service Ledger ledger = Ledger()\n'
                            '    go worker(ledger, "a", 1)\n' + body)
    assert any(expected in e for e in found), found


@pytest.mark.parametrize('body', [
    '    string l = ledger.last\n',
    '    int a = ledger.entries[0].amount\n',
    '    Entry c = byVal ledger.entries[0]\n',
    '    List<string> copy = byVal ledger.names\n',
    '    ledger.names.add("q")\n',
])
def test_what_may_be_read_or_copied_out_of_a_service(body):
    assert errors(LEDGER + 'void function main()\n    service Ledger ledger = Ledger()\n'
                           '    go worker(ledger, "a", 1)\n' + body) == []
