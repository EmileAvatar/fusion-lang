"""Tests for Task 72.3 - sugar declarations and `import dsl` (D.328, D.332; files/taskSummary2.md truth table).

A module declares `sugar pattern : replacement`; a file that imports it with `import dsl <package>` writes the short
form as if it were Fusion's own - only that file. A hole takes one simple value; the match becomes the replacement,
checked as ordinary Fusion. Two patterns matching the same text, or a pattern's word that is also a name declared in
the file: a compile error naming both - never a silent pick. With and without null checks (Rule 4b). Every program
runs under the leak check.
"""

import os
import subprocess

import pytest

from src.modules.loader import load_program, make_file_parser
from src.parser.parser import ParserError
from src.semantic import SemanticAnalyzer
from src.codegen import CCodeGenerator

PRICING = {
    'com/myshop/Pricing/Pricing.fusion': (
        'public struct Discount\n'
        '    int percent\n'
        '    money over\n\n'
        'public string function show(Discount d) : "{d.percent}% over {d.over}"\n\n'
        'sugar {percent}% over {over} : Discount(percent, over)\n'),
}

ACCOUNTS = {
    'Accounts/Journal.fusion': (
        'public class Journal\n'
        '    public money balance = 0m\n'
        '    public void function debit(string account, money amount)\n'
        '        balance = balance + amount\n'
        '        print("debit {account} {amount}")\n\n'
        'public class Rate\n'
        '    public int value = 0\n\n'
        'public Rate function rateFor(string code)\n'
        '    if code == "VAT"\n'
        '        Rate r = Rate()\n'
        '        r.value = 15\n'
        '        return r\n'
        '    return null\n\n'
        'sugar debit {account} {amount} : debit(account, amount)\n'
        'sugar rate of {code} : rateFor(code)\n'),
}


def main(body: str, imports: str = 'import dsl com.myshop.Pricing\n') -> str:
    lines = ''.join(f'    {line}\n' if line else '\n' for line in body.split('\n'))
    return f'{imports}\nvoid function main()\n{lines}'


def write(root, files: dict) -> str:
    for name, text in files.items():
        path = os.path.join(root, *name.split('/'))
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, 'w', encoding='utf-8') as f:
            f.write(text)
    return os.path.join(root, 'main.fusion')


def build(root, files: dict):
    """(program, errors) - parsed, loaded and checked the way main.py does it."""
    main_file = write(root, files)
    parse = make_file_parser(None, main_file)
    with open(main_file, encoding='utf-8') as f:
        program = parse(f.read(), main_file)
    program, import_errors = load_program(main_file, program, parse)
    if import_errors:
        return program, [str(e) for e in import_errors]
    analyzer = SemanticAnalyzer()
    analyzer.analyze(program)
    return program, [str(e) for e in analyzer.get_errors()]


def run(root, files: dict) -> list:
    program, errors = build(root, files)
    assert not errors, errors
    c_file, exe = os.path.join(root, 'out.c'), os.path.join(root, 'out.exe')
    with open(c_file, 'w', encoding='utf-8') as f:
        f.write(CCodeGenerator().generate(program))
    built = subprocess.run(['gcc', '-DFUSION_LEAK_CHECK', c_file, '-o', exe], capture_output=True, text=True)
    assert built.returncode == 0, built.stderr
    result = subprocess.run([exe], capture_output=True, text=True, encoding='utf-8')
    assert result.returncode == 0, result.stdout + result.stderr
    return [line for line in result.stdout.splitlines() if not line.startswith('[freed')]


def parse_error(root, files: dict) -> str:
    with pytest.raises(ParserError) as info:
        build(root, files)
    return info.value.message


def test_rows_1_2_3_4_a_value_an_argument_elements_and_brackets_in_a_hole(tmp_path):
    assert run(tmp_path, {**PRICING, 'main.fusion': main(
        'Discount d = 10% over 100m\n'                       # 1 a variable's value
        'print(show(d))\n'
        'print(show(15% over 250m))\n'                       # 2 an argument
        'List<Discount> all = [5% over 50m, 20% over 500m]\n'   # 3 elements
        'int n = all.length()\n'
        'Discount second = all[1]\n'
        'print("{n} {second.percent}")\n'
        'int a = 5\n'
        'money limit = 300m\n'
        'Discount e = (a + 5)% over limit\n'                 # 4 brackets in a hole
        'print(show(e))\n'
        'd = 25% over 1000m\n'                               # an assignment
        'print(show(d))\n'
        'int rest = 10 % 4\n'
        'print("{rest}")')}) == \
        ['10% over 100', '15% over 250', '2 20', '10% over 300', '25% over 1000', '2']   # % stays the remainder


def test_a_returned_value_and_the_prefix_still_works(tmp_path):
    assert run(tmp_path, {**PRICING, 'main.fusion': main('print(show(make()))').replace(
        'void function main()',
        'Pricing.Discount function make()\n    return 30% over 90m\n\nvoid function main()')}) == ['30% over 90']


def test_row_5_a_statement_in_a_builder_block(tmp_path):
    assert run(tmp_path, {**ACCOUNTS, 'main.fusion': main(
        'Journal j = Journal() {\n'
        '    debit "cash" 100m\n'                            # 5 j.debit("cash", 100m)
        '    debit "bank" 50m\n'
        '}\n'
        'print("{j.balance}")', imports='import dsl Accounts\n')}) == ['debit cash 100', 'debit bank 50', '150']


def test_row_6_without_the_import_the_text_is_an_error_as_before(tmp_path):
    message = parse_error(tmp_path, {**PRICING, 'main.fusion': main('Pricing.Discount d = 10% over 100m',
                                                                    imports='import com.myshop.Pricing\n')})
    assert message == "Expected the end of the line after this statement, found '100m' - one statement per line"


def test_row_7_two_packages_matching_the_same_text(tmp_path):
    other = {'com/other/Deals/Deals.fusion': PRICING['com/myshop/Pricing/Pricing.fusion']}
    message = parse_error(tmp_path, {**PRICING, **other, 'main.fusion': main(
        'Discount d = 10% over 100m', imports='import dsl com.myshop.Pricing\nimport dsl com.other.Deals\n')})
    assert message == ("This matches two patterns: the sugar '{percent} % over {over}' from com.myshop.Pricing and "
                       "the sugar '{percent} % over {over}' from com.other.Deals - import only one of them here, or "
                       "write what you mean in full")


def test_row_8_a_word_of_the_pattern_declared_as_a_name(tmp_path):
    message = parse_error(tmp_path, {**PRICING, 'main.fusion': main('int over = 3\nprint("{over}")')})
    assert message == ("'over' is a word of the sugar '{percent} % over {over}' from com.myshop.Pricing and also a "
                       "name declared here - rename it, so the sugar can't be misread")


@pytest.mark.parametrize('sugar, message', [
    ('sugar {a} {b} : add(a, b)',                                             # 9 holes only
     "The sugar pattern '{a} {b}' is holes only - it needs at least one word or symbol to be recognised by"),
    ('sugar {a} plus {b} : add(a, a)',                                        # 10 a hole never used
     "The hole {b} of the sugar '{a} plus {b}' is never used in its replacement - use it, or take it out of the "
     "pattern"),
    ('sugar {a} plus {a} : add(a, a)',
     "The hole {a} is named twice in this pattern - give each hole its own name"),
    ('sugar {a} plus {b} : add(a, b',
     "The replacement of the sugar '{a} plus {b}' is not an expression Fusion can read (Expected ')' after "
     "function arguments)"),
    ('sugar {a} plus {b} :',
     "The sugar '{a} plus {b}' needs what it stands for after ':' - an expression using its holes"),
])
def test_rows_9_10_a_pattern_or_replacement_that_cant_be_one(tmp_path, sugar, message):
    files = {'Calc/Calc.fusion': f'public int function add(int a, int b) : a + b\n\n{sugar}\n',
             'main.fusion': main('int s = add(1, 2)\nprint("{s}")', imports='import dsl Calc\n')}
    assert parse_error(tmp_path, files).startswith(message)


def test_row_11_null_without_and_with_a_check(tmp_path):
    assert run(tmp_path, {**ACCOUNTS, 'main.fusion': main(
        'Rate vat = rate of "VAT"\n'
        'print("{vat.value}")\n'
        'Rate none = rate of "XYZ"\n'
        'try\n'
        '    print("{none.value}")\n'                        # 11 a NullError, caught
        'catch err\n'
        '    print("caught: {err.message}")\n'
        'if none is not null\n'                              # checked first - skipped
        '    print("never")\n'
        'int v = none?.value ?? -1\n'
        'print("{v}")\n'
        'print("ran on")', imports='import dsl Accounts\n')}) == \
        ['15', "caught: used '.' on a null Accounts.Rate", '-1', 'ran on']


def test_a_pattern_that_is_also_ordinary_fusion(tmp_path):
    files = {'Calc/Calc.fusion': 'public int function add(int a, int b) : a + b\n\nsugar {a} + {b} : add(b, a)\n',
             'main.fusion': main('int s = 1 + 2\nprint("{s}")', imports='import dsl Calc\n')}
    assert parse_error(tmp_path, files) == (
        "'1 + 2' matches the sugar '{a} + {b}' from Calc and is also ordinary Fusion - a sugar can't change what "
        "Fusion's own syntax means; give the pattern a word of its own (D.332)")


def test_a_package_uses_its_own_sugar_in_all_its_files(tmp_path):
    files = {**PRICING,
             'com/myshop/Pricing/Offers.fusion': 'public Discount function summer() : 40% over 400m\n',
             'main.fusion': main('print(show(summer()))')}
    assert run(tmp_path, files) == ['40% over 400']


def test_the_sugar_is_only_the_importing_files(tmp_path):
    files = {**PRICING,
             'Shop/Shop.fusion': ('import com.myshop.Pricing\n\n'
                                  'public Pricing.Discount function sale() : 50% over 10m\n'),
             'main.fusion': main('print("x")', imports='import dsl com.myshop.Pricing\nimport Shop\n')}
    _, errors = build(tmp_path, files)                # Shop didn't import dsl - its text is an error there
    assert len(errors) == 1 and "In module 'Shop': Expected the end of the line after this statement, " \
        "found '10m'" in errors[0]


def test_a_missing_dsl_package(tmp_path):
    message = parse_error(tmp_path, {'main.fusion': main('print("x")', imports='import dsl com.none.Here\n')})
    assert message == ("No DSL package 'com.none.Here' - expected a folder com/none/Here/ with .fusion files next "
                       "to the main file, or in a library listed in [libraries]")


def test_import_dsl_takes_a_whole_package(tmp_path):
    assert parse_error(tmp_path, {**PRICING, 'main.fusion': main('print("x")',
                                                                 imports='import dsl com.myshop.Pricing.*\n')}) \
        == "'import dsl' takes a package, whole - import dsl com.myshop.Pricing"


def test_sugar_and_dsl_stay_ordinary_names_elsewhere(tmp_path):
    assert run(tmp_path, {'dsl/tools.fusion': 'public int function twice(int x) : x * 2\n',
                          'main.fusion': main('int sugar = 3\nint t = dsl.twice(sugar)\nprint("{t}")',
                                              imports='import dsl\n')}) == ['6']


# Q.185 -> D.334: `notation` (formal - libraries, professional code) and `sugar` (quick) are the same declaration

NOTATIONS = {
    'Units/Units.fusion': (
        'public struct Length\n'
        '    int metres\n\n'
        'notation {km} km : Length(km * 1000)\n'
        'sugar {m} metres : Length(m)\n'),
}


def test_notation_and_sugar_are_interchangeable(tmp_path):
    assert run(tmp_path, {**NOTATIONS, 'main.fusion': main(
        'Length road = 3 km\n'                              # notation
        'Length walk = 250 metres\n'                        # sugar - the same kind of declaration
        'print("{road.metres} {walk.metres}")', imports='import dsl Units\n')}) == ['3000 250']


def test_a_files_own_notation_works_wherever_it_is_written(tmp_path):
    source = ('int function twice(int x) : x * 2\n\n'
              'void function main()\n'
              '    int n = double 21\n'                       # used before its line
              '    print("{n}")\n\n'
              'notation double {x} : twice(x)\n')
    assert run(tmp_path, {'main.fusion': source}) == ['42']


def test_messages_use_the_word_written(tmp_path):
    files = {'Calc/Calc.fusion': 'public int function add(int a, int b) : a + b\n\nnotation {a} {b} : add(a, b)\n',
             'main.fusion': main('print("x")', imports='import dsl Calc\n')}
    assert parse_error(tmp_path, files) == ("The notation pattern '{a} {b}' is holes only - it needs at least one word "
                                            "or symbol to be recognised by")


def test_notation_stays_an_ordinary_name_elsewhere(tmp_path):
    assert run(tmp_path, {'main.fusion': main('string notation = "kept"\nprint(notation)', imports='')}) == ['kept']
