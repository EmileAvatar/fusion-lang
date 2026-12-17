"""Tests for Task 72.12 - values in a DSL (Q.209-Q.212).

The compiler checks a value is of the right type, in a DSL as anywhere: widening is allowed (int -> long, int ->
money - nothing lost), narrowing and a wrong type are compile errors. `exact` on a field, parameter or variable takes
only its own type - nothing widened in; a number as written still goes in (Q.212 A). Whether the value itself is right
is the developer's own code - a property's setter, their own functions, an interface of their own: a builder block
sets and calls through them, never around them; Fusion forces no check of its own. A notation's typed hole is checked
by tests/test_notation_variations.py (row 8). The truth table is spec 030's "Values in a DSL"; null both ways
(Rule 4b); every program runs under the leak check.
"""

from tests.test_builder_check import program
from tests.test_sugar_dsl import build, run

ACCOUNT = ('class Account\n'
           '    public long count = 0\n'
           '    public money total = 0.00\n'
           '    public int small = 0\n'
           '    public exact long id = 0\n'
           '    public exact money balance = 0.00\n')

DNA = ('interface Valid\n'                               # the developer's own - not Fusion's
       '    bool function validate(string value)\n\n'
       'class BasesCheck implements Valid\n'
       '    public bool function validate(string value)\n'
       '        for i in range(0, value.length())\n'
       '            char c = value[i]\n'
       '            if c != \'A\' and c != \'C\' and c != \'G\' and c != \'T\'\n'
       '                return false\n'
       '        return value != ""\n\n'
       'class Dna\n'
       '    private string bases = ""\n'
       '    public int labels = 0\n'
       '    property Bases: string\n'
       '        get\n'
       '            return bases\n'
       '        set\n'
       '            if bases != ""\n'
       '                throw Error("a strand\'s bases are never changed")\n'
       '            BasesCheck rule = BasesCheck()\n'
       '            if not rule.validate(value)\n'
       '                throw Error("\'{value}\' is not a strand - only A, C, G and T")\n'
       '            bases = value\n'
       '    public void function label(string text)\n'
       '        labels = labels + 1\n\n'
       'Dna function find(string name)\n'
       '    if name == "sample"\n'
       '        return Dna()\n'
       '    return null\n')


def errors_of(tmp_path, header: str, body: str) -> list:
    _, errors = build(tmp_path, program(header, body))
    return errors


def test_row_1_widening_in_a_builder_block(tmp_path):
    out = run(tmp_path, program(ACCOUNT, 'int n = 7\n'
                                         'Account a = Account() {\n'
                                         '    count = n\n'
                                         '    total = n\n'
                                         '}\n'
                                         'print("{a.count} {a.total}")'))
    assert out == ['7 7']


def test_row_2_narrowing_and_a_wrong_type_are_compile_errors(tmp_path):
    errors = errors_of(tmp_path, ACCOUNT, 'long big = 9\n'
                                          'Account a = Account() {\n'
                                          '    small = big\n'
                                          '    total = "12"\n'
                                          '    small = 2.5\n'
                                          '}')
    assert any("Cannot assign long to field 'small' of type int" in e for e in errors), errors
    assert any("Cannot assign string to field 'total' of type money" in e for e in errors), errors
    assert any("Cannot assign float to field 'small' of type int" in e for e in errors), errors


def test_row_3_exact_takes_its_own_type_and_a_written_number(tmp_path):
    out = run(tmp_path, program(ACCOUNT, 'long big = 9\n'
                                         'Account a = Account() {\n'
                                         '    id = 5\n'
                                         '    balance = 12.50\n'
                                         '}\n'
                                         'a.id = big\n'
                                         'exact long b = -5\n'
                                         'print("{a.id} {a.balance} {b}")'))
    assert out == ['9 12.50 -5']


def test_row_4_exact_refuses_a_widened_value(tmp_path):
    errors = errors_of(tmp_path, ACCOUNT, 'int n = 7\n'
                                          'Account a = Account() {\n'
                                          '    id = n\n'
                                          '    balance = n\n'
                                          '}\n'
                                          'a.id = n\n'
                                          'exact long c = n')
    assert any("Cannot assign int to field 'id' of type exact long" in e for e in errors), errors
    assert any("Cannot assign int to field 'balance' of type exact money" in e for e in errors), errors
    assert any("Cannot assign int to variable of type exact long" in e for e in errors), errors
    assert sum("of type exact long" in e for e in errors) == 3, errors


def test_row_5_exact_converted_by_hand(tmp_path):
    out = run(tmp_path, program(ACCOUNT, 'int n = 7\n'
                                         'Account a = Account() {\n'
                                         '    id = toLong(n)\n'
                                         '    balance = money(n)\n'
                                         '}\n'
                                         'print("{a.id} {a.balance}")'))
    assert out == ['7 7']


def test_row_6_an_exact_parameter(tmp_path):
    header = 'long function twice(exact long n)\n    return n * 2\n'
    errors = errors_of(tmp_path, header, 'int n = 7\nlong t = twice(n)')
    assert any("expected exact long, got int" in e for e in errors), errors
    out = run(tmp_path, program(header, 'int n = 7\nlong a = twice(toLong(n))\nlong b = twice(4)\nprint("{a} {b}")'))
    assert out == ['14 8']


def test_row_7_an_exact_struct_field(tmp_path):
    header = 'struct Reading\n    exact long at\n    double value\n'
    out = run(tmp_path, program(header, 'long now = 99\nReading r = Reading(now, 1.5)\nprint("{r.at}")'))
    assert out == ['99']
    errors = errors_of(tmp_path, header, 'int n = 7\nReading r = Reading(n, 1.5)')
    assert errors and any('exact long' in e for e in errors), errors


def test_row_8_a_builder_block_sets_through_the_property_and_calls_the_developers_functions(tmp_path):
    out = run(tmp_path, program(DNA, 'Dna d = Dna() {\n'
                                     '    Bases = "TCCG"\n'
                                     '    label("sample 1")\n'
                                     '}\n'
                                     'string b = d.Bases\n'
                                     'print("{b} {d.labels}")'))
    assert out == ['TCCG 1']


def test_row_9_the_developers_check_throws_in_a_builder_block_and_after(tmp_path):
    out = run(tmp_path, program(DNA, 'try\n'
                                     '    Dna bad = Dna() {\n'
                                     '        Bases = "TXCG"\n'
                                     '    }\n'
                                     'catch Error e\n'
                                     '    print(e.message)\n'
                                     'Dna d = Dna() {\n'
                                     '    Bases = "TCCG"\n'
                                     '}\n'
                                     'try\n'
                                     '    d.Bases = "AAAA"\n'
                                     'catch Error e\n'
                                     '    print(e.message)\n'
                                     'string b = d.Bases\n'
                                     'print(b)'))
    assert out == ["'TXCG' is not a strand - only A, C, G and T", "a strand's bases are never changed", 'TCCG']


def test_row_10_null_both_ways(tmp_path):
    """Rule 4b: setting through a property on a null object - a NullError a catch handles; with a check it runs on."""
    out = run(tmp_path, program(DNA, 'Dna d = find("other")\n'
                                     'try\n'
                                     '    d.Bases = "AC"\n'
                                     'catch NullError e\n'
                                     '    print("caught the null")\n'
                                     'if d is not null\n'
                                     '    d.Bases = "AC"\n'
                                     'else\n'
                                     '    print("no strand")\n'
                                     'Dna s = find("sample")\n'
                                     'if s is not null\n'
                                     '    s.Bases = "GATTACA"\n'
                                     '    string b = s.Bases\n'
                                     '    print(b)'))
    assert out == ['caught the null', 'no strand', 'GATTACA']


def test_row_12_a_written_number_as_a_money_fields_default(tmp_path):
    """`public money total = 0.00` - the default made money as an assignment is (it was refused as a float)."""
    out = run(tmp_path, program(ACCOUNT, 'Account a = Account()\nprint("{a.total} {a.balance} {a.id}")'))
    assert out == ['0.00 0.00 0']


def test_row_11_exact_is_still_a_name(tmp_path):
    header = 'int function exact(int n)\n    return n + 1\n'
    out = run(tmp_path, program(header, 'int exactly = exact(2)\nprint("{exactly}")'))
    assert out == ['3']
