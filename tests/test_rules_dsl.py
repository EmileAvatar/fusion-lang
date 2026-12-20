"""Tests for Task 72.8 - Fusion's first domain DSL packages: Fusion.StateMachine and Fusion.Rules (D.338-D.341).

`import dsl Fusion.X` loads a module of Fusion's own library (src/stdlib/Fusion/X/) - 72.8a. A state machine's
states and events are strings (D.338); `fire` returns an Error when the state has no move (D.339). A decision
table's first matching row wins, `otherwise` required (D.340). The truth table: files/taskSummary2.md 72.8 (archived
in task/taskSummaryArchive.md). Null both ways (Rule 4b); every program runs under the leak check.
"""

from tests.test_sugar_dsl import build, main, parse_error, run

MACHINE = 'import dsl Fusion.StateMachine\n\nbool key = false\nbool function hasKey() : key\n'

DOOR = ('StateMachine door = machine "Door" start "Closed" {\n'
        '    state "Closed" {\n'
        '        on "open" go "Open"\n'
        '        on "lock" go "Locked" when hasKey\n'
        '    }\n'
        '    state "Open" {\n'
        '        on "close" go "Closed"\n'
        '    }\n'
        '    state "Locked" {\n'
        '        on "unlock" go "Closed"\n'
        '    }\n'
        '}\n')


def machine(tmp_path, body: str) -> list:
    return run(tmp_path, {'main.fusion': main(DOOR + body, MACHINE)})


def test_row_1_a_move_and_the_history(tmp_path):
    out = machine(tmp_path, 'Error e = door.fire("open")\n'
                            'if not e\n'
                            '    print(door.current)\n'
                            'door.fire("close")\n'
                            'for h in door.history\n'
                            '    print(h)')
    assert out == ['Open', 'Closed', 'Open', 'Closed']


def test_row_2_no_move_from_here_is_an_error_and_the_state_stays(tmp_path):
    out = machine(tmp_path, 'door.fire("open")\n'
                            'Error e = door.fire("unlock")\n'
                            'if e\n'
                            '    print("{e}")\n'
                            'print(door.current)\n'
                            'bool can = door.canFire("close")\n'
                            'print("{can}")')
    assert out == ["Door: no move on 'unlock' from 'Open'", 'Open', 'true']


def test_row_3_a_guard(tmp_path):
    out = machine(tmp_path, 'Error e = door.fire("lock")\n'
                            'if e\n'
                            '    print("{e}")\n'
                            'key = true\n'
                            'door.fire("lock")\n'
                            'print(door.current)')
    assert out == ["Door: no move on 'lock' from 'Closed'", 'Locked']


def test_rows_4_5_a_move_to_no_state_and_a_start_naming_none(tmp_path):
    """Thrown as the machine's block ends (72.10, D.343) - not at its first fire."""
    out = run(tmp_path, {'main.fusion': main(
        'try\n'
        '    StateMachine m = machine "M" start "A" {\n'
        '        state "A" {\n'
        '            on "go" go "Opne"\n'
        '        }\n'
        '    }\n'
        '    print("not reached")\n'
        'catch Error e\n'
        '    print("{e}")\n'
        'try\n'
        '    StateMachine n = machine "N" start "Z" {\n'
        '        state "A" {\n'
        '            on "go" go "A"\n'
        '        }\n'
        '    }\n'
        '    print("not reached")\n'
        'catch Error f\n'
        '    print("{f}")', MACHINE)})
    assert out == ["M: 'A' moves on 'go' to 'Opne' - no such state", "N: the start 'Z' names no state"]


def test_a_state_named_twice(tmp_path):
    out = run(tmp_path, {'main.fusion': main(
        'try\n'
        '    StateMachine m = machine "M" start "A" {\n'
        '        state "A" {\n'
        '            on "go" go "A"\n'
        '        }\n'
        '        state "A" {\n'
        '            on "stop" go "A"\n'
        '        }\n'
        '    }\n'
        'catch Error e\n'
        '    print("{e}")', MACHINE)})
    assert out == ["M: state 'A' is named twice"]


TABLE = ('import dsl Fusion.Rules\n\n'
         'struct Order\n    int weight\n    string country\n\n'
         'class Customer\n    public string name = ""\n\n'
         'Customer function find(string n)\n'
         '    if n == "Ann"\n'
         '        Customer c = Customer()\n'
         '        c.name = n\n'
         '        return c\n'
         '    return null\n')

SHIPPING = ('DecisionTable<Order, money> shipping = table "Shipping" {\n'
            '    when func(Order o) : o.weight < 1 and o.country == "ZA" give 50m\n'
            '    when func(Order o) : o.weight < 1 give 120m\n'
            '    otherwise give 300m\n'
            '}\n')


def test_rows_6_7_the_first_matching_row_wins_and_otherwise(tmp_path):
    out = run(tmp_path, {'main.fusion': main(
        SHIPPING +
        'money a = shipping.decide(Order(0, "ZA"))\n'      # rows 1 and 2 both match - the first
        'money b = shipping.decide(Order(0, "UK"))\n'
        'money c = shipping.decide(Order(5, "ZA"))\n'      # none - otherwise
        'int r = shipping.rowFor(Order(5, "ZA"))\n'
        'print("{a} {b} {c} {r}")', TABLE)})
    assert out == ['50 120 300 -1']


def test_row_8_a_table_without_otherwise_throws_as_its_block_ends(tmp_path):
    out = run(tmp_path, {'main.fusion': main(
        'try\n'
        '    DecisionTable<Order, int> t = table "Days" {\n'
        '        when func(Order o) : o.country == "ZA" give 2\n'
        '    }\n'
        '    print("not reached")\n'
        'catch Error e\n'
        '    print("{e}")\n'
        'DecisionTable<Order, int> u = DecisionTable("Plain")\n'     # made without a block - at its first decide
        'bool done = u.complete()\n'
        'print("{done}")\n'
        'try\n'
        '    int d = u.decide(Order(1, "ZA"))\n'
        'catch Error f\n'
        '    print("{f}")', TABLE)})
    assert out == ["Days: the table has no 'otherwise' value", 'false', "Plain: the table has no 'otherwise' value"]


def test_row_9_null_both_ways(tmp_path):
    """Rule 4b: an input that may be null - a NullError a catch handles; a test written with `?.` runs on."""
    out = run(tmp_path, {'main.fusion': main(
        'DecisionTable<Customer, string> greet = table "Greet" {\n'
        '    when func(Customer c) : c.name == "Ann" give "Hi Ann"\n'
        '    otherwise give "Hello"\n'
        '}\n'
        'DecisionTable<Customer, string> safe = table "Safe" {\n'
        '    when func(Customer c) : (c?.name ?? "") == "Ann" give "Hi Ann"\n'
        '    otherwise give "Hello"\n'
        '}\n'
        'Customer nobody = find("Bob")\n'
        'try\n'
        '    string s = greet.decide(nobody)\n'
        '    print(s)\n'
        'catch NullError e\n'
        '    print("caught")\n'
        'string t = safe.decide(nobody)\n'
        'print(t)', TABLE)})
    assert out == ['caught', 'Hello']


def test_row_10_without_import_dsl(tmp_path):
    files = {'main.fusion': main('StateMachine door = machine "Door" start "Closed" {\n}', '')}
    message, errors = None, None
    try:
        _, errors = build(tmp_path, files)
    except Exception as e:                      # the parser stops at the unknown words
        message = str(e)
    assert message is not None or errors


def test_a_guard_from_another_module_in_a_nested_block(tmp_path):
    """A name written inside a nested builder block (`state "A" { ... }`) is renamed by the loader too."""
    out = run(tmp_path, {
        'Stock/Stock.fusion': 'public int count = 0\npublic bool function some() : count > 0\n',
        'main.fusion': main('StateMachine m = machine "M" start "A" {\n'
                            '    state "A" {\n'
                            '        on "go" go "B" when Stock.some\n'
                            '    }\n'
                            '    state "B" {\n'
                            '    }\n'
                            '}\n'
                            'bool before = m.canFire("go")\n'
                            'Stock.count = 1\n'
                            'm.fire("go")\n'
                            'print("{before} {m.current}")', 'import dsl Fusion.StateMachine\nimport Stock\n')})
    assert out == ['false B']


def test_an_unknown_fusion_module(tmp_path):
    files = {'main.fusion': main('print(1)', 'import dsl Fusion.Machines\n')}
    try:
        _, errors = build(tmp_path, files)
        text = ' '.join(errors)
    except Exception as e:
        text = str(e)
    assert 'Fusion.StateMachine' in text and 'Fusion.Rules' in text, text


# 72.8g (D.367): the other hit rules - unique and collect; decideAll on any table
FEES = ('DecisionTable<Order, money> fees = table "Fees" {\n'
        '    hit = Hit.Collect\n'
        '    when func(Order o) : o.weight > 10 give 50m\n'
        '    when func(Order o) : o.country != "ZA" give 120m\n'
        '    otherwise give 0m\n'
        '}\n')


def test_72_8g_a_collect_table_gives_every_match(tmp_path):
    out = run(tmp_path, {'main.fusion': main(
        FEES +
        'List<money> both = fees.decideAll(Order(20, "UK"))\n'
        'List<money> one = fees.decideAll(Order(20, "ZA"))\n'
        'List<money> none = fees.decideAll(Order(1, "ZA"))\n'
        'int nb = both.length()\n'
        'int no = one.length()\n'
        'int nn = none.length()\n'
        'print("{nb} {no} {nn}")\n'
        'for m in both\n'
        '    print("{m}")\n'
        'try\n'
        '    money x = fees.decide(Order(20, "UK"))\n'
        'catch Error e\n'
        '    print("{e}")', TABLE)})
    assert out == ['2 1 1', '50', '120', 'Fees: a collect table gives every match - read it with decideAll']


def test_72_8g_a_unique_table(tmp_path):
    out = run(tmp_path, {'main.fusion': main(
        SHIPPING.replace('table "Shipping" {\n', 'table "Shipping" {\n    hit = Hit.Unique\n') +
        'money b = shipping.decide(Order(0, "UK"))\n'       # one row true - its value
        'money c = shipping.decide(Order(5, "ZA"))\n'       # none - otherwise
        'print("{b} {c}")\n'
        'try\n'
        '    money a = shipping.decide(Order(0, "ZA"))\n'   # rows 1 and 2 both true
        'catch Error e\n'
        '    print("{e}")', TABLE)})
    assert out == ['120 300', 'Shipping: rows 1 and 2 are both true - a unique table allows one']


def test_72_8g_decide_all_on_a_first_table_and_the_default(tmp_path):
    out = run(tmp_path, {'main.fusion': main(
        SHIPPING +
        'List<money> all = shipping.decideAll(Order(0, "ZA"))\n'
        'Hit h = shipping.hit\n'
        'int n = all.length()\n'
        'print("{n} {h}")', TABLE)})
    assert out == ['2 First']


def test_72_8g_null_both_ways(tmp_path):
    """Rule 4b on a collect table: a test reading a null input - a NullError a catch handles; `?.` runs on."""
    out = run(tmp_path, {'main.fusion': main(
        'DecisionTable<Customer, string> tags = table "Tags" {\n'
        '    hit = Hit.Collect\n'
        '    when func(Customer c) : c.name == "Ann" give "friend"\n'
        '    otherwise give "guest"\n'
        '}\n'
        'DecisionTable<Customer, string> safe = table "Safe" {\n'
        '    hit = Hit.Collect\n'
        '    when func(Customer c) : (c?.name ?? "") == "Ann" give "friend"\n'
        '    otherwise give "guest"\n'
        '}\n'
        'Customer nobody = find("Bob")\n'
        'try\n'
        '    List<string> s = tags.decideAll(nobody)\n'
        'catch NullError e\n'
        '    print("caught")\n'
        'List<string> t = safe.decideAll(nobody)\n'
        'print(t[0])', TABLE)})
    assert out == ['caught', 'guest']


# ---- 72.8f states and events as enums (D.368), one class with default type arguments (D.372) --------------------

ENUMS = ('import dsl Fusion.StateMachine\n\n'
         'enum DoorState\n    Closed\n    Open\n    Locked\n\n'
         'enum DoorEvent\n    Open\n    Close\n    Lock\n    Unlock\n\n'
         'bool key = true\nbool function hasKey() : key\n')

LIFT = ('StateMachine<DoorState, DoorEvent> door = machine "Door" start Closed {\n'
        '    state Closed {\n'
        '        on DoorEvent.Open go DoorState.Open\n'          # Open is in both enums - written in full
        '        on Lock go Locked when hasKey\n'
        '    }\n'
        '    state DoorState.Open {\n'
        '        on Close go Closed\n'
        '    }\n'
        '    state Locked {\n'
        '        on Unlock go Closed\n'
        '    }\n'
        '}\n')


def test_72_8f_an_enum_machine_with_short_names(tmp_path):
    out = run(tmp_path, {'main.fusion': main(LIFT +
                                             'door.fire(DoorEvent.Open)\n'
                                             'print("{door.current}")\n'
                                             'Error e = door.fire(DoorEvent.Lock)\n'
                                             'if e\n'
                                             '    print("{e}")\n'
                                             'door.fire(DoorEvent.Close)\n'
                                             'door.fire(DoorEvent.Lock)\n'
                                             'if door.current == DoorState.Locked\n'
                                             '    print("locked")\n'
                                             'for h in door.history\n'
                                             '    print("{h}")', ENUMS)})
    assert out == ['Open', "Door: no move on 'Lock' from 'Open'", 'locked', 'Closed', 'Open', 'Closed', 'Locked']


def test_72_8f_a_name_in_both_enums_must_be_written_in_full(tmp_path):
    _, errors = build(tmp_path, {'main.fusion': main(LIFT.replace('on DoorEvent.Open go', 'on Open go'), ENUMS)})
    assert any("'Open' is a DoorState and a DoorEvent - write which: DoorState.Open or DoorEvent.Open" in str(e)
               for e in errors), errors


def test_72_8f_a_typo_and_the_wrong_enum_are_compile_errors(tmp_path):
    _, errors = build(tmp_path, {'main.fusion': main(LIFT.replace('on Close go Closed', 'on Clos go Closed'),
                                                     ENUMS)})
    assert any('Clos' in str(e) for e in errors), errors
    _, errors = build(tmp_path, {'main.fusion': main(LIFT.replace('on Unlock go Closed', 'on Unlock go Lock'),
                                                     ENUMS)})
    assert errors, 'an event where a state goes must not compile'


def test_72_8f_full_names_outside_the_block(tmp_path):
    _, errors = build(tmp_path, {'main.fusion': main(LIFT + 'door.fire(Lock)', ENUMS)})
    assert errors, 'a short name outside the machine block must not compile'


def test_72_8f_the_string_machine_is_the_default(tmp_path):
    """StateMachine alone is StateMachine<string, string> (D.372) - today's code unchanged."""
    out = machine(tmp_path, 'StateMachine<string, string> same = door\n'
                            'same.fire("open")\n'
                            'print(same.current)')
    assert out == ['Open']


def test_72_8f_default_type_arguments_on_a_class_of_your_own(tmp_path):
    out = run(tmp_path, {'main.fusion': (
        'class Box<T = string, U = int>\n'
        '    public T first\n'
        '    public U count\n'
        '    public Box(T f, U c)\n'
        '        first = f\n'
        '        count = c\n\n'
        'void function main()\n'
        '    Box b = Box("a", 2)\n'
        '    print(b.first)\n'
        '    Box<bool> c = Box<bool>(true, 3)\n'
        '    print("{c.first} {c.count}")\n')})
    assert out == ['a', 'true 3']


def test_72_8f_a_default_before_a_parameter_without_one_is_an_error(tmp_path):
    message = parse_error(tmp_path, {'main.fusion': 'class Pair<A = int, B>\n    public A a\n\n'
                                                    'void function main()\n    print("x")\n'})
    assert 'has no default after one with a default' in message


def test_72_8f_null_both_ways(tmp_path):
    """Rule 4b: a machine that may be null - a NullError a catch handles; with a check it runs on."""
    out = run(tmp_path, {'main.fusion': (
        ENUMS + '\nStateMachine<DoorState, DoorEvent> function none()\n    return null\n\n'
        'void function main()\n'
        '    StateMachine<DoorState, DoorEvent> door = none()\n'
        '    try\n'
        '        door.fire(DoorEvent.Lock)\n'
        '    catch NullError e\n'
        '        print("caught")\n'
        '    if door is not null\n'
        '        door.fire(DoorEvent.Lock)\n'
        '    else\n'
        '        print("none")\n')})
    assert out == ['caught', 'none']
