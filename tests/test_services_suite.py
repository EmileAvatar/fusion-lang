"""Task 42.52i - the full service test suite: every facet of `go`, waits, services and stopping (files/taskSummary2.md
42.52i, the facet table - each row here as a section with its number).

tests/test_go.py and tests/test_services.py hold the first tests of each part (42.52b-h); this file goes through
every facet that can be tested, so a gap like 42.52h's shows up. Every run is under the leak check
(compile_and_run), with a 30-second timeout - a deadlock fails the test instead of hanging it. Shared-state tests run
5 times (facet 12).
"""

import pytest

from src.config.project_config import MemoryConfig
from src.lexer import Lexer
from src.parser.parser import Parser
from src.semantic import SemanticAnalyzer
from tests.test_end_to_end import compile_and_run

COMMON = '''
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
    public int function current()
        return balance
    public string function label()
        return "acct {balance}"

void function work(int n, string name)
    print("{name} {n}")

void function bad(int n)
    if n > 1
        throw Error("bad {n}")

void function bump(service int hits, int times)
    for i in range(0, times)
        hits += 1

void function drain(Account account, int times)
    for i in range(0, times)
        account.withdraw(1)

void function spend(service Account account, int times)
    for i in range(0, times)
        account.withdraw(1)

void function spin(int n)
    while true
        n += 0

void function busy()
    int total = 0
    for i in range(0, 30000000)
        total += 1
'''

REPEAT = pytest.mark.parametrize('attempt', range(5))
SHARE = {'memory_config': MemoryConfig(assignment='share')}


def run(main: str, options: dict = None) -> tuple:
    code, out, err = compile_and_run(COMMON + main, analyzer_options=options)
    return code, out.replace('\r\n', '\n'), err


def lines(main: str) -> list:
    code, out, err = run(main)
    assert code == 0, err
    return out.splitlines()


def errors(main: str, options: dict = None) -> list:
    analyzer = SemanticAnalyzer(**(options or {}))
    analyzer.analyze(Parser(Lexer(COMMON + main, 't.fusion').tokenize()).parse_program())
    return [str(e) for e in analyzer.errors]


# ---------------------------------------------------------------- 1. where `go` stands

def test_1_go_in_a_method():
    assert lines('''
class Boss
    public int id = 0
    public void function start(int n)
        go work(n, "boss")

void function main()
    Boss b = Boss()
    b.start(4)
    print("after")
''') == ['boss 4', 'after']


def test_1_go_in_a_while_loop_with_break_and_continue():
    out = lines('''
void function main()
    int i = 0
    while i < 10
        i += 1
        if i == 2
            continue
        if i == 5
            break
        go work(i, "w")
    print("after {i}")
''')
    assert out[-1] == 'after 5' and sorted(out[:-1]) == ['w 1', 'w 3', 'w 4']


def test_1_go_in_an_else_and_a_match():
    assert lines('''
void function main()
    int n = 2
    if n > 5
        print("big")
    else
        go work(n, "else")
    match n
        case 1
            print("one")
        case 2
            go work(20, "match")
        else
            print("other")
    print("end")
''') == ['else 2', 'match 20', 'end']


def test_1_go_in_a_try_and_its_finally():
    assert lines('''
void function main()
    try
        go work(1, "try")
    catch Error e
        print("never")
    finally
        go work(3, "finally")
    print("end")
''') == ['try 1', 'finally 3', 'end']


def test_1_go_in_a_catch():
    assert lines('''
void function main()
    int zero = 0
    try
        int x = 5 / zero
    catch DivideByZeroError e
        go work(2, "catch")
    print("end")
''') == ['catch 2', 'end']


def test_1_go_in_a_recursive_function():
    out = lines('''
void function fan(int depth)
    if depth > 0
        go work(depth, "level")
        fan(depth - 1)

void function main()
    fan(3)
    print("end")
''')
    assert out[-1] == 'end' and sorted(out[:-1]) == ['level 1', 'level 2', 'level 3']


def test_1_a_thread_starting_threads():
    out = lines('''
void function middle(int n)
    for i in range(0, n)
        go work(i, "grandchild")
    print("child done")

void function main()
    int n = 3
    go middle(n)
    print("main {n}")
''')
    assert out[3:] == ['child done', 'main 3'] and sorted(out[:3]) == ['grandchild 0', 'grandchild 1', 'grandchild 2']


def test_1_go_in_a_labelled_loop():
    out = lines('''
void function main()
    outer: for row in 1...3
        for col in 1...3
            if col == 2
                continue outer
            go work(row * 10 + col, "cell")
    print("end")
''')
    assert out[-1] == 'end' and sorted(out[:-1]) == ['cell 11', 'cell 21', 'cell 31']


# ---------------------------------------------------------------- 2. where the parent waits (table D)

def test_2_a_return_inside_the_loop_waits_for_every_thread():
    out = lines('''
void function some()
    for i in range(0, 10)
        go work(i, "w")
        if i == 2
            return

void function main()
    some()
    print("after")
''')
    assert out[-1] == 'after' and sorted(out[:-1]) == ['w 0', 'w 1', 'w 2']


def test_2_a_call_reading_a_value_given_waits():
    assert lines('''
void function show(int n)
    print("show {n}")

void function main()
    int hits = 3
    go work(hits, "thread")
    show(hits)
''') == ['thread 3', 'show 3']


def test_2_a_service_given_and_read_waits_only_for_the_read():
    # the read of a service is one locked read; the waits put the total at the end
    assert lines('''
void function main()
    service int hits = 0
    go bump(hits, 1000)
    go bump(hits, 1000)
    int h = hits
    print("{h}")
''') == ['2000']


# ---------------------------------------------------------------- 3. what a thread is given (table C)

def test_3_every_copied_kind():
    assert lines('''
enum Color: RED GREEN

void function many(int i, long l, double d, bool b, char c, Color k, string s)
    print("{i} {l} {d} {b} {c} {k} {s}")

void function main()
    go many(1, 2, 1.5, true, 'x', Color.GREEN, "s")
''') == ['1 2 1.500000 true x GREEN s']


def test_3_a_string_changed_after_the_go_is_the_threads_own_copy():
    assert lines('''
void function main()
    string s = "first"
    go work(1, s)
    s = "second"
    print(s)
''') == ['first 1', 'second']


def test_3_a_function_value_is_not_in_the_prototype():
    found = errors('''
void function apply((int) : int f, int v)
    int r = f(v)
    print("{r}")

int function triple(int x) : x * 3

void function main()
    go apply(triple, 5)
''')
    assert any("can't be given 'f', a Function" in e for e in found), found


def test_3_byval_object_is_the_threads_own():
    assert lines('''
void function main()
    Account a = Account(10)
    go drain(byVal a, 5)
    int b = a.balance
    print("{b}")
''') == ['10']


def test_3_a_null_object_without_a_check_is_a_null_error_at_the_wait():
    # Rule 4b, without a check: the thread's NullError comes back where the parent waits
    assert lines('''
void function name(Account a)
    print(a.owner.name)

void function main()
    Account a = Account(1)
    try
        go name(a)
        int b = a.balance
        print("not reached {b}")
    catch NullError e
        print("null caught")
''') == ['null caught']


def test_3_a_null_object_with_a_check_runs_on():
    # Rule 4b, with ?. : the code runs on as intended
    assert lines('''
void function name(Account a)
    string n = a.owner?.name ?? "nobody"
    print(n)

void function main()
    Account a = Account(1)
    go name(a)
    int b = a.balance
    print("{b}")
''') == ['nobody', '1']


# ---------------------------------------------------------------- 4. service int / long (table A)

@REPEAT
def test_4_every_change_operator_is_one_step(attempt):
    assert lines('''
void function mixed(service int v, int times)
    for i in range(0, times)
        v += 3
        v -= 1
        v = v + 1
        v -= 3

void function main()
    service int v = 0
    for t in range(0, 4)
        go mixed(v, 5000)
    int r = v
    print("{r}")
''') == ['0']


def test_4_a_multiply_is_one_step():
    assert lines('''
void function doubleIt(service long v)
    v *= 2

void function main()
    service long v = 1
    for t in range(0, 10)
        go doubleIt(v)
    long r = v
    print("{r}")
''') == ['1024']


def test_4_reads_in_a_while_a_for_and_a_match():
    assert lines('''
void function reads(service int hits)
    while hits < 3
        hits += 1
    for i in range(0, hits)
        print("i{i}")
    match hits
        case 3
            print("three")
        else
            print("other")

void function main()
    service int hits = 0
    reads(hits)
    go bump(hits, 1)
''') == ['i0', 'i1', 'i2', 'three']


@REPEAT
def test_4_a_service_passed_through_two_functions(attempt):
    assert lines('''
void function outer(service int hits)
    inner(hits)

void function inner(service int hits)
    bump(hits, 1000)

void function main()
    service int hits = 0
    for t in range(0, 4)
        go outer(hits)
    int h = hits
    print("{h}")
''') == ['4000']


def test_4_a_service_declared_in_an_inner_block_and_in_a_loop():
    assert lines('''
void function main()
    int n = 1
    if n > 0
        service int inside = 0
        go bump(inside, 100)
        go bump(inside, 100)
        int a = inside
        print("block {a}")
    for r in range(0, 3)
        service int each = 0
        go bump(each, 10)
        go bump(each, 10)
        int b = each
        print("pass {b}")
''') == ['block 200', 'pass 20', 'pass 20', 'pass 20']


def test_4_an_overflow_in_a_thread_is_an_error_at_the_wait():
    code, out, err = run('''
void function grow(service int v)
    v += 2147483647

void function main()
    service int v = 1
    try
        go grow(v)
        int r = v
        print("not reached {r}")
    catch Error e
        print("caught")
''')
    assert (code, out) == (0, 'caught\n'), err


# ---------------------------------------------------------------- 5. an object's service (tables A, B)

def test_5_methods_giving_a_number_and_a_string():
    assert lines('''
void function main()
    service Account account = Account(9)
    go spend(account, 4)
    int c = account.current()
    string l = account.label()
    print("{c} {l}")
''') == ['5 acct 5']


def test_5_a_nested_object_set_changed_and_read():
    assert lines('''
void function rename(service Account account, string to)
    account.owner.name = to

void function main()
    service Account account = Account(1)
    account.owner = Person("ann")
    go rename(account, "bob")
    string n = account.owner.name
    print(n)
''') == ['bob']


def test_5_run_with_break_continue_and_a_finally_inside():
    assert lines('''
void function main()
    service Account account = Account(10)
    service(account).run
        for i in range(0, 10)
            if i == 1
                continue
            if i == 4
                break
            account.balance -= 1
        try
            account.balance += 100
        finally
            print("inner finally")
    go spend(account, 0)
    int b = account.balance
    print("{b}")
''') == ['inner finally', '107']


def test_5_a_throw_inside_run_gives_the_service_back_and_is_caught():
    assert lines('''
void function fails(service Account account)
    service(account).run
        account.balance -= 1
        throw Error("in run")

void function main()
    service Account account = Account(10)
    try
        fails(account)
    catch Error e
        print(e.message)
    go spend(account, 2)
    int b = account.balance
    print("{b}")
''') == ['in run', '7']


@REPEAT
def test_5_run_in_a_loop_from_many_threads(attempt):
    assert lines('''
void function moveOne(service Account account, int times)
    for i in range(0, times)
        service(account).run
            int b = account.balance
            account.balance = b + 1

void function main()
    service Account account = Account(0)
    for t in range(0, 4)
        go moveOne(account, 5000)
    int b = account.balance
    print("{b}")
''') == ['20000']


def test_5_a_service_passed_on_inside_its_own_run_block_is_an_error():
    # the deadlock found while planning 42.52i: the function would take the lock the block already holds
    found = errors('''
void function main()
    service Account account = Account(5)
    service(account).run
        spend(account, 1)
''')
    assert any('passed on inside service(account).run' in e for e in found), found


def test_5_a_run_inside_a_run_is_an_error():
    found = errors('''
void function main()
    service Account account = Account(5)
    go spend(account, 1)
    service(account).run
        service(account).run
            account.balance += 1
''')
    assert any('inside service(account).run' in e for e in found), found


@pytest.mark.parametrize('inside', [False, True])
def test_5_a_service_given_to_a_plain_function_is_refused_except_by_go(inside):
    # the object would be shared with a function that doesn't lock it; go look(account) is the way (table C row 2)
    body = '    service(account).run\n        look(account)\n' if inside else '    look(account)\n'
    found = errors('''
void function look(Account a)
    print("sees {a.balance}")

void function main()
    service Account account = Account(5)
    go spend(account, 1)
''' + body)
    assert any('Nothing escapes' in e for e in found), found


def test_5_putting_a_variable_into_a_service_field_under_share_is_refused():
    found = errors('''
void function main()
    service Account account = Account(5)
    go spend(account, 1)
    Person p = Person("ann")
    account.owner = p
''', SHARE)
    assert any('second name' in e for e in found), found


# ---------------------------------------------------------------- 6. a plain object promoted for the time (D.398)

@REPEAT
def test_6_a_map_promoted(attempt):
    assert lines('''
void function count(Map<string, int> m, string key, int times)
    for i in range(0, times)
        m[key] = m.get(key, 0) + 1

void function main()
    Map<string, int> m = Map<string, int>()
    go count(m, "a", 2000)
    go count(m, "a", 2000)
    go count(m, "b", 2000)
    int a = m.get("a", 0)
    int b = m.get("b", 0)
    print("{a} {b}")
''') == ['4000 2000']


def test_6_reassigned_and_used_after_the_wait():
    assert lines('''
void function main()
    Account a = Account(10)
    go drain(a, 3)
    go a.withdraw(2)
    a = Account(50)
    a.withdraw(1)
    int b = a.balance
    print("{b}")
''') == ['49']


def test_6_a_return_while_promoted_waits_then_frees():
    assert lines('''
int function left(int start)
    Account a = Account(start)
    go drain(a, 4)
    go drain(a, 4)
    return a.balance

void function main()
    int l = left(20)
    print("{l}")
''') == ['12']


# ---------------------------------------------------------------- 7. classes holding collections (HP.9)

LEDGER = '''
class Ledger
    public List<string> names = []
    public Map<string, int> totals = Map<string, int>()
    public List<Person> people = []
    public void function add(string who, int amount)
        names.add(who)
        totals[who] = totals.get(who, 0) + amount
        people.add(Person(who))

void function fill(service Ledger ledger, string who, int times)
    for i in range(0, times)
        ledger.add(who, 1)

void function look(List<string> xs)
    print("x")
'''


@REPEAT
def test_7_a_ledger_filled_by_threads_and_read_inside_run(attempt):
    assert lines(LEDGER + '''
void function main()
    service Ledger ledger = Ledger()
    go fill(ledger, "a", 500)
    go fill(ledger, "b", 500)
    int count = 0
    service(ledger).run
        for p in ledger.people
            if p.name == "a"
                count += 1
    int n = ledger.names.length()
    int b = ledger.totals.get("b", 0)
    print("{count} {n} {b}")
''') == ['500 1000 500']


@pytest.mark.parametrize('body', [
    '    look(ledger.names)\n',
    '    Person p = ledger.people[0]\n',
    '    Person p = ledger.people.removeLast()\n',
    '    List<Person> ps = ledger.people\n',
])
def test_7_nothing_held_escapes(body):
    found = errors(LEDGER + 'void function main()\n    service Ledger ledger = Ledger()\n'
                            '    go fill(ledger, "a", 1)\n' + body)
    assert any('Nothing escapes' in e for e in found), found


# ---------------------------------------------------------------- 8. a child fails (D.396)

def test_8_a_failing_method_thread():
    assert lines('''
class Checker
    public int limit = 1
    public void function verify(int n)
        if n > limit
            throw Error("over {n}")

void function main()
    Checker c = Checker()
    try
        go c.verify(5)
        int l = c.limit
        print("not reached {l}")
    catch Error e
        print(e.message)
''') == ['over 5']


def test_8_an_uncaught_failure_gives_a_non_zero_exit_and_the_message():
    code, out, err = run('''
void function main()
    for i in range(0, 3)
        go bad(i)
''')
    assert code != 0 and 'bad 2' in err


# ---------------------------------------------------------------- 9. a parent fails (D.399, D.400)

def test_9_a_grandchild_is_stopped_through_its_parent():
    code, out, err = run('''
void function middle(int n)
    go spin(n)
    while true
        n += 0

void function main()
    int zero = 0
    go middle(1)
    busy()
    int never = 5 / zero
''')
    assert code != 0 and 'division by zero' in err
    assert 'while stopping 1 thread:' in err and 'middle (' in err and 'stopped safely' in err


def test_9_a_child_stopped_while_it_waits_for_a_service():
    code, out, err = run('''
void function hold(service Account account)
    service(account).run
        while true
            account.balance += 0

void function start(service Account account)
    int zero = 0
    go hold(account)
    busy()
    go spend(account, 1)
    int never = 5 / zero

void function main()
    service Account account = Account(3)
    try
        start(account)
    catch DivideByZeroError e
        print("stopped")
    int b = account.balance
    print("{b}")
''')
    assert code == 0 and out.splitlines()[0] == 'stopped', err


# ---------------------------------------------------------------- 11. settings: [memory] assignment = "share"


def test_11_share_mode_a_promoted_object_whose_field_is_kept_is_an_error():
    # 42.52h1: in "share" a field of a plain object given to a thread could be stored where the thread outlives it
    found = errors('''
List<List<string>> archive = []

class Book
    public List<string> names = []

void function keepNames(Book book)
    archive.add(book.names)

void function main()
    Book plain = Book()
    go keepNames(plain)
''', SHARE)
    assert any('keeps' in e for e in found), found


def test_11_share_mode_a_service_still_works():
    code, out, err = run('''
void function main()
    service Account account = Account(100)
    for t in range(0, 4)
        go spend(account, 10)
    int b = account.balance
    print("{b}")
''', SHARE)
    assert (code, out) == (0, '60\n'), err


# ---------------------------------------------------------------- 12. repeats and load

@REPEAT
def test_12_sixty_four_threads(attempt):
    assert lines('''
void function main()
    service int hits = 0
    for t in range(0, 64)
        go bump(hits, 1000)
    int h = hits
    print("{h}")
''') == ['64000']


@REPEAT
def test_12_a_hundred_thousand_changes_to_an_object(attempt):
    assert lines('''
void function main()
    service Account account = Account(100000)
    for t in range(0, 4)
        go spend(account, 25000)
    int b = account.balance
    print("{b}")
''') == ['0']


# ---------------------------------------------------------------- every compile error (go_rules.py, services.py)

@pytest.mark.parametrize('body, expected', [
    ('    (int) : int f = func(int x) : x\n    go f(1)\n', "by its name"),
    ('    service int s\n    go bump(s, 1)\n', 'needs a value'),
    ('    service string s = "x"\n', 'is not built yet'),
    ('    service int hits = 0\n    go bump(hits, 1)\n    int hits = 2\n', 'is a service in this function'),
    ('    int plain = 0\n    bump(plain, 1)\n', 'give it a service'),
    ('    service int a = 0\n    service int b = 0\n    go bump(a, 1)\n    go bump(b, 1)\n    a += b\n',
     'two services'),
    ('    service int a = 0\n    service int b = 0\n    go bump(b, 1)\n    a += 1\n    bump(b, a)\n',
     'passes a service on'),
    ('    service int a = 0\n    bump(a, 1)\n    (int) : int f = func(int x) : x + a\n', 'lambda'),
    ('    Account a = Account(1)\n    go drain(byRef a, 1)\n', '42.22'),
    ('    service int s = 0\n', 'never given'),
])
def test_each_error_message(body, expected):
    analyzer = SemanticAnalyzer()
    analyzer.analyze(Parser(Lexer(COMMON + 'void function main()\n' + body, 't.fusion').tokenize()).parse_program())
    found = [str(e) for e in analyzer.errors + analyzer.warnings]
    assert any(expected in e for e in found), found


# ---------------------------------------------------------------- 13. atomic or lock - the compiler's choice (42.52e)

def chosen(main: str) -> bool:
    from src.codegen.c_generator import CCodeGenerator
    ast = Parser(Lexer(COMMON + main, 't.fusion').tokenize()).parse_program()
    analyzer = SemanticAnalyzer()
    assert analyzer.analyze(ast), analyzer.get_errors()
    generator = CCodeGenerator()
    generator.generate(ast)
    return generator.services_atomic


@pytest.mark.parametrize('body, atomic', [
    ('    service int hits = 0\n    go bump(hits, 1)\n    hits = 5\n    int h = hits\n', True),
    ('    service long t = 1\n    go bump2(t)\n    t = t * 3 + 1\n', True),
    ('    service int hits = 0\n    go bump(hits, 1)\n    hits += hits\n', False),
    ('    service int hits = 0\n    go bump(hits, 1)\n    hits = next(hits)\n', False),
    ('    service int hits = 0\n    go bump(hits, 1)\n    int two = hits + hits\n', False),
])
def test_13_atomic_only_when_every_use_is_one_step(body, atomic):
    assert chosen('''
void function bump2(service long t)
    t += 1

int function next(int n) : n + 1

void function main()
''' + body) is atomic


@REPEAT
def test_13_one_statement_that_does_not_fit_keeps_every_number_service_locked(attempt):
    # hits += hits anywhere in the program: every service int takes its lock - and still loses nothing
    assert lines('''
void function twice(service int hits)
    hits += hits

void function main()
    service int hits = 0
    for t in range(0, 4)
        go bump(hits, 5000)
    int h = hits
    print("{h}")
    service int other = 1
    go twice(other)
    int o = other
    print("{o}")
''') == ['20000', '2']


# ---------------------------------------------------------------- 14. README Feature 5 runs as shown (HP.3, 42.52f)

@REPEAT
def test_14_readme_feature_5_runs_as_shown(attempt):
    from pathlib import Path
    text = Path(__file__).resolve().parent.parent.joinpath('README.md').read_text(encoding='utf-8')
    section = text[text.index('### Feature 5'):text.index('### Feature 6')]
    start = section.index('```fusion\n') + len('```fusion\n')
    program = section[start:section.index('```', start)]
    code, out, err = compile_and_run(program)
    assert code == 0, err
    assert out.replace('\r\n', '\n').splitlines() == ['balance: 200', 'requests: 2']
