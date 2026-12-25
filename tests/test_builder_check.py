"""Tests for Task 72.10 - a builder checks itself when its block ends (D.342-D.345).

A class that `implements Built` gives `Error function validate()`; at the end of each builder block that builds it -
a declaration's set-up block, a nested `call(...) { }` block, a `with obj { }` block (D.344) - the compiler adds
`Error e = obj.validate(); if e { throw e }`. A failed check is thrown (D.343): try / catch handles it; uncaught, the
program stops with its text. A class that does not implement Built is never checked, even with a `validate`.
The truth table is spec 150's "A builder that checks itself"; null both ways (Rule 4b); every program runs under
the leak check.
"""

import os
import subprocess

from src.codegen.c_generator import CCodeGenerator
from tests.test_sugar_dsl import build, main, run

JOURNAL = ('class Journal implements Built\n'
           '    public int debits = 0\n'
           '    public int credits = 0\n'
           '    public void function debit(int n)\n'
           '        debits = debits + n\n'
           '    public void function credit(int n)\n'
           '        credits = credits + n\n'
           '    public Error function validate()\n'
           '        if debits != credits\n'
           '            return Error("the journal does not balance: {debits} against {credits}")\n')

REPORT = ('class Section implements Built\n'
          '    public string title = ""\n'
          '    public int paras = 0\n'
          '    public void function para(string t)\n'
          '        paras = paras + 1\n'
          '    public Error function validate()\n'
          '        print("checked " + title)\n'
          '        if paras == 0\n'
          '            return Error("section \'" + title + "\' is empty")\n\n'
          'class Report implements Built\n'
          '    public List<Section> parts = []\n'
          '    public Section function section(string t)\n'
          '        Section s = Section()\n'
          '        s.title = t\n'
          '        parts.add(s)\n'
          '        return parts[parts.length() - 1]\n'      # the builder convention (D.345)
          '    public Error function validate()\n'
          '        print("checked the report")\n'
          '        if parts.length() == 0\n'
          '            return Error("the report has no sections")\n')


def program(header: str, body: str) -> dict:
    return {'main.fusion': main(body, header)}


def run_failing(root, files: dict):
    """(exit code, output) - for a program that stops with an Error nobody catches."""
    prog, errors = build(root, files)
    assert not errors, errors
    c_file, exe = os.path.join(root, 'out.c'), os.path.join(root, 'out.exe')
    with open(c_file, 'w', encoding='utf-8') as f:
        f.write(CCodeGenerator().generate(prog))
    built = subprocess.run(['gcc', c_file, '-o', exe], capture_output=True, text=True)
    assert built.returncode == 0, built.stderr
    result = subprocess.run([exe], capture_output=True, text=True, encoding='utf-8')
    return result.returncode, result.stdout + result.stderr


def test_row_1_a_declaration_that_passes_runs_on(tmp_path):
    out = run(tmp_path, program(JOURNAL, 'Journal j = Journal() {\n'
                                         '    debit(100)\n'
                                         '    credit(100)\n'
                                         '}\n'
                                         'print("{j.debits}")'))
    assert out == ['100']


def test_row_2_a_declaration_that_fails_is_caught(tmp_path):
    out = run(tmp_path, program(JOURNAL, 'try\n'
                                         '    Journal j = Journal() {\n'
                                         '        debit(100)\n'
                                         '    }\n'
                                         '    print("not reached")\n'
                                         'catch Error e\n'
                                         '    print("{e}")\n'
                                         'print("on")'))
    assert out == ['the journal does not balance: 100 against 0', 'on']


def test_row_3_uncaught_the_program_stops_with_its_text(tmp_path):
    code, text = run_failing(tmp_path, program(JOURNAL, 'Journal j = Journal() {\n'
                                                        '    credit(7)\n'
                                                        '}\n'
                                                        'print("not reached")'))
    assert code != 0 and 'the journal does not balance: 0 against 7' in text and 'not reached' not in text


def test_row_4_nested_blocks_each_checked_inner_first(tmp_path):
    out = run(tmp_path, program(REPORT, 'Report r = Report() {\n'
                                        '    section("A") {\n'
                                        '        para("x")\n'
                                        '    }\n'
                                        '}\n'
                                        'try\n'
                                        '    Report s = Report() {\n'
                                        '        section("B") {\n'
                                        '        }\n'
                                        '        print("not reached")\n'
                                        '    }\n'
                                        'catch Error e\n'
                                        '    print("{e}")'))
    assert out == ['checked A', 'checked the report', 'checked B', "section 'B' is empty"]


def test_row_5_a_with_block_is_checked_too(tmp_path):
    out = run(tmp_path, program(JOURNAL, 'Journal j = Journal() {\n'
                                         '    debit(5)\n'
                                         '    credit(5)\n'
                                         '}\n'
                                         'with j {\n'
                                         '    debit(1)\n'
                                         '    credit(1)\n'
                                         '}\n'
                                         'print("balanced")\n'
                                         'try\n'
                                         '    with j {\n'
                                         '        debit(2)\n'
                                         '    }\n'
                                         'catch Error e\n'
                                         '    print("{e}")'))
    assert out == ['balanced', 'the journal does not balance: 8 against 6']


def test_row_6_without_built_validate_is_never_called(tmp_path):
    out = run(tmp_path, program('class Plain\n'
                                '    public int n = 0\n'
                                '    public Error function validate()\n'
                                '        print("called")\n'
                                '        return Error("wrong")\n',
                                'Plain p = Plain() {\n'
                                '    n = 3\n'
                                '}\n'
                                'print("{p.n}")'))
    assert out == ['3']


def test_row_7_through_a_parent_class(tmp_path):
    out = run(tmp_path, program(JOURNAL + '\nclass Ledger inherits Journal\n    public string owner = ""\n',
                                'try\n'
                                '    Ledger l = Ledger() {\n'
                                '        owner = "Ann"\n'
                                '        debit(3)\n'
                                '    }\n'
                                'catch Error e\n'
                                '    print("{e}")'))
    assert out == ['the journal does not balance: 3 against 0']


def test_row_8_through_an_interface_that_builds_on_built(tmp_path):
    out = run(tmp_path, program('interface Document implements Built\n'
                                '    string function title()\n\n'
                                'class Memo implements Document\n'
                                '    public string text = ""\n'
                                '    public string function title() : "memo"\n'
                                '    public Error function validate()\n'
                                '        if text == ""\n'
                                '            return Error("a memo needs its text")\n',
                                'try\n'
                                '    Memo m = Memo() {\n'
                                '    }\n'
                                'catch Error e\n'
                                '    print("{e}")'))
    assert out == ['a memo needs its text']


def test_row_9_built_without_validate_is_a_compile_error(tmp_path):
    _, errors = build(tmp_path, program('class Bare implements Built\n    public int n = 0\n',
                                        'Bare b = Bare() {\n    n = 1\n}'))
    assert any('validate' in e for e in errors), errors


def test_row_10_validate_with_the_wrong_signature_is_a_compile_error(tmp_path):
    _, errors = build(tmp_path, program('class Odd implements Built\n'
                                        '    public bool function validate() : true\n',
                                        'Odd o = Odd() {\n}'))
    assert any('validate' in e for e in errors), errors


ORDER = ('class Order implements Built\n'
         '    public string customer = ""\n'
         '    public int lines = 0\n'
         '    public money total = 0m\n'
         '    public void function line(money price)\n'
         '        lines = lines + 1\n'
         '        total = total + price\n'
         '    public List<Error> function problems()\n'
         '        List<Error> found = []\n'
         '        if customer == ""\n'
         '            found.add(Error("an order needs its customer"))\n'
         '        if lines == 0\n'
         '            found.add(Error("an order needs a line"))\n'
         '        if total > 1000m\n'
         '            found.add(Error("over the limit of 1000"))\n'
         '        return found\n'
         '    public Error function validate()\n'
         '        List<Error> all = problems()\n'
         '        if all.length() > 0\n'
         '            return all[0]\n')


def test_problems_every_one_in_one_error_in_order(tmp_path):
    # 72.16c (D.387): problems() given - every problem reported at once, in the order given
    out = run(tmp_path, program(ORDER, 'try\n'
                                       '    Order o = Order() {\n'
                                       '    }\n'
                                       'catch Error e\n'
                                       '    print("{e}")'))
    assert out == ['2 problems:', '  - an order needs its customer', '  - an order needs a line']


def test_problems_one_is_thrown_as_it_is(tmp_path):
    out = run(tmp_path, program(ORDER, 'try\n'
                                       '    Order o = Order() {\n'
                                       '        customer = "Ann"\n'
                                       '    }\n'
                                       'catch Error e\n'
                                       '    print("{e}")'))
    assert out == ['an order needs a line']


def test_problems_an_empty_list_is_valid(tmp_path):
    out = run(tmp_path, program(ORDER, 'Order o = Order() {\n'
                                       '    customer = "Ann"\n'
                                       '    line(20m)\n'
                                       '}\n'
                                       'Order p = Order() {\n'      # two checks in one scope - names never clash
                                       '    customer = "Bob"\n'
                                       '    line(5m)\n'
                                       '}\n'
                                       'print("{o.lines} {p.total}")'))
    assert out == ['1 5']


def test_problems_with_a_with_block_and_uncaught(tmp_path):
    code, text = run_failing(tmp_path, program(ORDER, 'Order o = Order() {\n'
                                                      '    customer = "Ann"\n'
                                                      '    line(600m)\n'
                                                      '}\n'
                                                      'with o {\n'
                                                      '    customer = ""\n'
                                                      '    line(600m)\n'
                                                      '}\n'
                                                      'print("not reached")'))
    assert code != 0 and '2 problems:' in text and 'over the limit of 1000' in text and 'not reached' not in text


def test_problems_nested_inner_first(tmp_path):
    header = ('class Part implements Built\n'
              '    public string name = ""\n'
              '    public List<Error> function problems()\n'
              '        List<Error> found = []\n'
              '        print("checked part")\n'
              '        if name == ""\n'
              '            found.add(Error("a part needs its name"))\n'
              '        return found\n'
              '    public Error function validate()\n'
              '        return\n\n'
              'class Kit implements Built\n'
              '    public List<Part> parts = []\n'
              '    public Part function part()\n'
              '        parts.add(Part())\n'
              '        return parts[parts.length() - 1]\n'
              '    public List<Error> function problems()\n'
              '        print("checked kit")\n'
              '        return []\n'
              '    public Error function validate()\n        return\n')
    out = run(tmp_path, program(header, 'try\n'
                                        '    Kit k = Kit() {\n'
                                        '        part() {\n'
                                        '        }\n'
                                        '    }\n'
                                        'catch Error e\n'
                                        '    print("{e}")'))
    assert out == ['checked part', 'a part needs its name']


def test_problems_a_field_of_that_name_is_not_called(tmp_path):
    # a List field named problems (Fusion.StateMachine has one) - validate() as before
    out = run(tmp_path, program('class Box implements Built\n'
                                '    public List<string> problems = []\n'
                                '    public Error function validate()\n'
                                '        return Error("from validate")\n',
                                'try\n'
                                '    Box b = Box() {\n'
                                '    }\n'
                                'catch Error e\n'
                                '    print("{e}")'))
    assert out == ['from validate']


def test_problems_with_the_wrong_result_is_a_compile_error(tmp_path):
    _, errors = build(tmp_path, program('class Odd implements Built\n'
                                        '    public int function problems() : 0\n'
                                        '    public Error function validate()\n'
                                        '        return\n',
                                        'Odd o = Odd() {\n}'))
    assert any('problems()' in e and 'List<Error>' in e for e in errors), errors


def test_problems_null_both_ways(tmp_path):
    """Rule 4b: problems() reading an owner that may be null - a NullError a catch handles; with `?.` it runs on."""
    header = ('class Owner\n    public string name = ""\n\n'
              'class Shop implements Built\n'
              '    public Owner owner\n'
              '    public bool safe = false\n'
              '    public List<Error> function problems()\n'
              '        List<Error> found = []\n'
              '        if safe\n'
              '            if (owner?.name ?? "") == ""\n'
              '                found.add(Error("a shop needs its owner"))\n'
              '        else if owner.name == ""\n'
              '            found.add(Error("a shop needs its owner"))\n'
              '        return found\n'
              '    public Error function validate()\n        return\n')
    out = run(tmp_path, program(header, 'try\n'
                                        '    Shop a = Shop() {\n'
                                        '    }\n'
                                        'catch NullError e\n'
                                        '    print("caught the null")\n'
                                        'try\n'
                                        '    Shop b = Shop() {\n'
                                        '        safe = true\n'
                                        '    }\n'
                                        'catch Error e\n'
                                        '    print("{e}")'))
    assert out == ['caught the null', 'a shop needs its owner']


def test_row_11_null_both_ways(tmp_path):
    """Rule 4b: a check that reads a field that may be null - a NullError a catch handles; with `?.` it runs on."""
    header = ('class Owner\n    public string name = ""\n\n'
              'Owner function find(string n)\n'
              '    if n == "Ann"\n'
              '        Owner o = Owner()\n'
              '        o.name = n\n'
              '        return o\n'
              '    return null\n\n'
              'class Account implements Built\n'
              '    public Owner owner\n'
              '    public bool safe = false\n'
              '    public Error function validate()\n'
              '        if safe\n'
              '            if (owner?.name ?? "") == ""\n'
              '                return Error("an account needs its owner")\n'
              '            return\n'
              '        if owner.name == ""\n'
              '            return Error("an account needs its owner")\n')
    out = run(tmp_path, program(header, 'try\n'
                                        '    Account a = Account() {\n'
                                        '        owner = find("Bob")\n'
                                        '    }\n'
                                        'catch NullError e\n'
                                        '    print("caught the null")\n'
                                        'try\n'
                                        '    Account b = Account() {\n'
                                        '        safe = true\n'
                                        '        owner = find("Bob")\n'
                                        '    }\n'
                                        'catch Error e\n'
                                        '    print("{e}")\n'
                                        'Account c = Account() {\n'
                                        '    safe = true\n'
                                        '    owner = find("Ann")\n'
                                        '}\n'
                                        'print(c.owner.name)'))
    assert out == ['caught the null', 'an account needs its owner', 'Ann']
