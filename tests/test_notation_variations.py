"""Tests for Task 72.15 - notation variations (D.335-D.337) and 72.7 - Fusion's own 'x':'y' pairs as a notation.

Places (D.335): `in arguments`, `in a List`, `as a statement`, `as a value`, `in <Type>`; none - anywhere. Variations
(D.336): typed holes (`literal` too), optional parts, repeated parts, a block, a whole-expression hole. A quoted symbol
in a pattern (D.337). The truth table: files/taskSummary2.md 72.15 (archived in task/taskSummaryArchive.md).
With and without null checks (Rule 4b); every program runs under the leak check.
"""

import pytest

from tests.test_sugar_dsl import build, main, parse_error, run

LEDGER = {
    'Ledger/Ledger.fusion': (
        'public class Journal\n'
        '    public money total = 0m\n'
        '    public int units = 0\n'
        '    public void function debit(string account, money amount, string memo = "")\n'
        '        total = total + amount\n'
        '        print("debit {account} {amount} {memo}")\n'
        '    public void function debitStock(string account, int count, string item)\n'
        '        units = units + count\n'
        '        print("stock {account} {count} {item}")\n\n'
        'public class Bank\n'
        '    public void function debit(string account, money amount, string memo = "")\n'
        '        print("bank {account} {amount}")\n\n'
        'notation debit {account: string} {amount: money} [memo {note}] in Journal : debit(account, amount, memo = note)\n'
        'notation debit {account: string} {count: int} of {item: string} in Journal : debitStock(account, count, item)\n'
        'notation pay {account} {amount} in Bank : debit(account, amount)\n'),
}


def ledger(body: str) -> dict:
    return {**LEDGER, 'main.fusion': main(body, 'import dsl Ledger\n')}


def test_rows_2_4_8_typed_holes_optional_part_in_a_type(tmp_path):
    out = run(tmp_path, ledger(
        'Journal sale = Journal() {\n'
        '    debit "cash" 1350m\n'                       # row 8: money - the first notation
        '    debit "cash" 20m memo "invoice 42"\n'       # an optional part given
        '    debit "stock" 12 of "chairs"\n'             # an int and `of` - the second
        '}\n'
        'print("{sale.total} {sale.units}")'))
    assert out == ['debit cash 1350 ', 'debit cash 20 invoice 42', 'stock stock 12 chairs', '1370 12']


def test_row_8_an_int_where_money_is_named(tmp_path):
    message = parse_error(tmp_path, ledger('Journal sale = Journal() {\n    debit "cash" 12\n}'))
    assert "no notation fits these values" in message and "{amount: money}, not int" in message


def test_row_8_a_typed_hole_checked_after_the_parser(tmp_path):
    files = {**LEDGER, 'Ledger/More.fusion': 'public int function count() : 3\n',
             'main.fusion': main('Journal sale = Journal() {\n    debit "cash" count()\n}', 'import dsl Ledger\n')}
    _, errors = build(tmp_path, files)
    assert any("takes {amount: money} - here it is int" in e for e in errors), errors


def test_row_5_in_a_type_outside_its_block(tmp_path):
    _, errors = build(tmp_path, ledger('Bank b = Bank() {\n    debit "cash" 5m\n}'))
    assert errors and any('debit' in e for e in errors), errors


def test_in_a_type_picks_the_blocks_own(tmp_path):
    out = run(tmp_path, ledger('Bank b = Bank() {\n    pay "cash" 5m\n}\nwith b {\n    pay "fees" 1m\n}'))
    assert out == ['bank cash 5', 'bank fees 1']


def test_row_6_an_unknown_place(tmp_path):
    files = {'P/P.fusion': 'public int function twice(int n) : n * 2\nnotation twice {n} in argument : twice(n)\n',
             'main.fusion': main('print(twice 4)', 'import dsl P\n')}
    assert 'Not a place' in parse_error(tmp_path, files)


ROUTES = {
    'Travel/Travel.fusion': (
        'public class Route\n'
        '    public List<string> stops = []\n'
        '    public Route(List<string> s)\n'
        '        stops = s\n'
        '    public string function text()\n'
        '        string all = ""\n'
        '        for s in stops\n'
        '            all = all + s + ";"\n'
        '        return all\n\n'
        'notation route {stop} (then {stop})... : Route(stop)\n'),
}


def test_repeated_parts(tmp_path):
    out = run(tmp_path, {**ROUTES, 'main.fusion': main(
        'Route r = route "Cape Town" then "Worcester" then "Beaufort West"\n'
        'print(r.text())\n'
        'Route one = route "Durban"\n'
        'print(one.text())', 'import dsl Travel\n')})
    assert out == ['Cape Town;Worcester;Beaufort West;', 'Durban;']


SALES = {
    'Sales/Sales.fusion': (
        'public void function charge(string account, money amount)\n'
        '    print("charge {account} {amount}")\n\n'
        'sugar charge {amount...} to {account} as a statement : charge(account, amount)\n'),
}


def test_a_whole_expression_hole(tmp_path):
    out = run(tmp_path, {**SALES, 'main.fusion': main(
        'money price = 10m\n'
        'int qty = 3\n'
        'money delivery = 5m\n'
        'charge price * qty + delivery to "sales"\n'
        'charge 100m to "sales"', 'import dsl Sales\n')})
    assert out == ['charge sales 35', 'charge sales 100']


MACHINES = {
    'Machines/Machines.fusion': (
        'public class State\n'
        '    public string name = ""\n'
        '    public List<string> moves = []\n'
        '    public void function on(string event, string target)\n'
        '        moves.add(event + "->" + target)\n\n'
        'public class StateMachine\n'
        '    public string name = ""\n'
        '    public List<State> states = []\n'
        '    public StateMachine(string n)\n'
        '        name = n\n'
        '    public State function state(string n)\n'
        '        State s = State()\n'
        '        s.name = n\n'
        '        states.add(s)\n'
        '        return states[states.length() - 1]\n\n'
        'notation machine {name} {block} : StateMachine(name) {block}\n'
        'notation state {name} {block} in StateMachine : state(name) {block}\n'
        'notation on {event} go {target} in State : on(event, target)\n'),
}


def test_row_11_a_block(tmp_path):
    out = run(tmp_path, {**MACHINES, 'main.fusion': main(
        'StateMachine door = machine "Door" {\n'
        '    state "Closed" {\n'
        '        on "open" go "Open"\n'
        '        on "lock" go "Locked"\n'
        '    }\n'
        '    state "Open" {\n'
        '        on "close" go "Closed"\n'
        '    }\n'
        '}\n'
        'for s in door.states\n'
        '    int n = s.moves.length()\n'
        '    print("{s.name}: {n}")', 'import dsl Machines\n')})
    assert out == ['Closed: 2', 'Open: 1']


def test_row_10_the_pairs_leave_the_conditional_alone(tmp_path):
    out = run(tmp_path, {'main.fusion': main(
        'bool ok = true\n'
        'char c = ok ? \'x\' : \'y\'\n'
        'string s = "caf\\u00e9".toEncoding(Encoding.ASCII, \'\\u00e9\':\'e\')\n'
        'print("{c} {s}")', '')})
    assert out == ['x cafe']


def test_row_7_a_pair_given_a_variable(tmp_path):
    message = parse_error(tmp_path, {'main.fusion': main(
        'string x = "a"\nstring s = "abc".toEncoding(Encoding.ASCII, x:\'b\')', '')})
    assert message  # a variable is not a pair - ordinary Fusion's error for `x:`


def test_quoted_symbol_and_a_place_in_a_list(tmp_path):
    files = {'Ratio/Ratio.fusion': ('public struct Ratio\n    int a\n    int b\n\n'
                                    'notation {a} \'::\' {b} in a List : Ratio(a, b)\n'),
             'main.fusion': main('List<Ratio> r = [1 :: 2, 3 :: 4]\nint n = r.length()\nint b = r[1].b\nprint("{n} {b}")', 'import dsl Ratio\n')}
    assert run(tmp_path, files) == ['2 4']


TYPED_ROUTES = {'Travel/Travel.fusion': ROUTES['Travel/Travel.fusion'].replace(
    'notation route {stop} (then {stop})...', 'notation route {stop: string} (then {stop})...')}


def test_a_typed_hole_that_repeats(tmp_path):
    # 72.15g: the repeat shares the first's type - every stop is a string
    out = run(tmp_path, {**TYPED_ROUTES, 'main.fusion': main(
        'Route r = route "Cape Town" then "Worcester" then "Beaufort West"\n'
        'print(r.text())', 'import dsl Travel\n')})
    assert out == ['Cape Town;Worcester;Beaufort West;']


def test_a_typed_hole_that_repeats_checks_every_value(tmp_path):
    files = {**TYPED_ROUTES, 'main.fusion': main('Route r = route "Cape Town" then 42\nprint(r.text())',
                                                   'import dsl Travel\n')}
    _, errors = build(tmp_path, files)
    err = ' '.join(errors)
    assert 'string' in err and 'int' in err, errors


COMMA_ROUTES = {'Travel/Travel.fusion': ROUTES['Travel/Travel.fusion'].replace(
    'notation route {stop} (then {stop})... : Route(stop)',
    'notation route {stop} (, {stop})... : Route(stop)\n'
    'notation trip {stop: string} (\',\' {stop})... : Route(stop)\n'
    'public string function show(Route r) : r.text()\n'
    'public string function plan(Route r, int days) : r.text() + " {days} days"\n')}


def comma_routes(body: str) -> dict:
    return {**COMMA_ROUTES, 'main.fusion': main(body, 'import dsl Travel\n')}


def test_a_list_by_commas(tmp_path):
    # 72.16g (D.389): a comma list - as a value, in a call, one stop, a quoted ','
    out = run(tmp_path, comma_routes(
        'Route r = route "Cape Town", "Worcester", "Beaufort West"\n'
        'print(r.text())\n'
        'print(show(route "A", "B"))\n'
        'print(show(route "Durban"))\n'
        'Route t = trip "X", "Y"\n'
        'print(t.text())'))
    assert out == ['Cape Town;Worcester;Beaufort West;', 'A;B;', 'Durban;', 'X;Y;']


def test_a_comma_list_stops_before_another_notation(tmp_path):
    # in a List: the comma before `route` is the List's own
    out = run(tmp_path, comma_routes(
        'List<Route> rs = [route "A", "B", route "C"]\n'
        'int n = rs.length()\n'
        'print("{n}")\n'
        'print(rs[0].text())\n'
        'print(rs[1].text())'))
    assert out == ['2', 'A;B;', 'C;']


def test_a_comma_list_stops_before_a_value_that_does_not_fit(tmp_path):
    # {stop: string} stops before 5 - the call's own second argument
    out = run(tmp_path, comma_routes('print(plan(trip "A", "B", 5))'))
    assert out == ['A;B; 5 days']


def test_an_untyped_comma_list_takes_every_comma(tmp_path):
    # untyped: 5 is read as a stop (as Q.240 B says) - brackets end it early
    _, errors = build(tmp_path, comma_routes('print(plan(route "A", "B", 5))'))
    assert errors
    out = run(tmp_path, comma_routes('print(plan((route "A", "B"), 5))'))
    assert out == ['A;B; 5 days']


def test_then_still_works_with_a_wrong_value_named(tmp_path):
    # a word of its own (then 42) - the value is the notation's, an error naming the hole, not a stop
    files = {**TYPED_ROUTES, 'main.fusion': main('Route r = route "A" then 42', 'import dsl Travel\n')}
    _, errors = build(tmp_path, files)
    assert any('{stop' in e for e in errors), errors


def test_a_comma_list_null_both_ways(tmp_path):
    """Rule 4b: a Route held as null - a NullError a catch handles; `?.` runs on."""
    out = run(tmp_path, comma_routes(
        'Route r = null\n'
        'try\n'
        '    print(r.text())\n'
        'catch NullError e\n'
        '    print("caught")\n'
        'Route s = null\n'
        'string t = s?.text() ?? (route "A", "B").text()\n'
        'print(t)'))
    assert out == ['caught', 'A;B;']


def test_a_repeated_hole_given_two_types_is_an_error(tmp_path):
    files = {'P/P.fusion': 'public int function g(List<int> x) : 0\n'
                           'notation f {x: int} (and {x: string})... : g(x)\n',
             'main.fusion': main('print(1)', 'import dsl P\n')}
    assert 'is given two types - int and string' in parse_error(tmp_path, files)


@pytest.mark.parametrize('pattern, message', [
    ('notation {x} [ : f(x)', "without its closing one"),
    ('notation f {block} {x} : f(x) {block}', "{block} comes last"),
    ('notation f {block} : f()', "its replacement ends with it too"),
    ('notation f {x...} {y} : g(x, y)', "needs a word or symbol after it"),
    ('notation f {x} [y {z}] : g(x, z + 1)', "passed straight to a call"),
    ('notation f {x} (g {x}) : h(x)', "a part that repeats"),
])
def test_pattern_errors(tmp_path, pattern, message):
    files = {'P/P.fusion': 'public int function g(int a, int b) : a + b\npublic int function h(int a) : a\n' + pattern + '\n',
             'main.fusion': main('print(1)', 'import dsl P\n')}
    assert message in parse_error(tmp_path, files)


def test_null_both_ways(tmp_path):
    """Rule 4b: a typed hole given null - a NullError a catch handles; `?.` runs on."""
    files = {'Acc/Acc.fusion': (
        'public class Rate\n    public int value = 15\n\n'
        'public Rate function rateFor(string code)\n'
        '    if code == "VAT"\n'
        '        return Rate()\n'
        '    return null\n\n'
        'notation rate of {code: string} : rateFor(code)\n'),
        'main.fusion': main(
            'Rate r = rate of "none"\n'
            'try\n'
            '    int x = r.value\n'
            '    print("{x}")\n'
            'catch NullError e\n'
            '    print("caught")\n'
            'Rate v = rate of "VAT"\n'
            'int y = v?.value ?? 0\n'
            'print("{y}")', 'import dsl Acc\n')}
    assert run(tmp_path, files) == ['caught', '15']
