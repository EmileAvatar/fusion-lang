"""Tests for Task 72.11 - units of measure, the scaffolding with a toy Units.Distance (D.347-D.356).

`double<Units.Distance> a` - any Distance unit, the value keeps its unit (D.350); `double<Units.Distance<m>> b` - the
unit part of the type; another unit into a fixed one - a compile error under [units] convert = "error" (the
default), converted under "auto" (D.355); another kind - always an error; a name in two kinds - decided by where it
goes, else an error (D.353); a library adds units with `enum X extends Units.Distance` (D.356); an int never loses a
part (D.350). The truth table: files/spec/030-Types.md "Units of measure". Null both ways (Rule 4b).
Why: files/Research/Units/Why_explicit_units.md.
"""

import os
import subprocess

from src.codegen.c_generator import CCodeGenerator
from src.config.project_config import UnitsConfig
from src.modules import load_program, make_file_parser
from src.semantic import SemanticAnalyzer
from tests.test_sugar_dsl import write

TIME = 'enum Time extends Units\n    s(1.0)\n    min(60.0)\n\n'
MASS = 'enum Mass extends Units\n    mg(0.000001)\n    g(0.001)\n    kg(1.0)\n\n'
ACCEL = 'enum Acceleration extends Units\n    mps2(1.0)\n    g(9.80665)\n\n'
IMPERIAL = 'enum Imperial extends Units.Distance\n    ft(0.3048)\n    mi(1609.344)\n\n'


def source(body: str, header: str = '') -> str:
    lines = ''.join(f'    {line}\n' if line else '\n' for line in body.split('\n'))
    return f'{header}void function main()\n{lines}'


def build(root, text: str, convert: str = 'error'):
    main_file = write(root, {'main.fusion': text})
    parse = make_file_parser(None, main_file)
    program = parse(text, main_file)
    program, import_errors = load_program(main_file, program, parse)
    assert not import_errors, import_errors
    analyzer = SemanticAnalyzer(units_config=UnitsConfig(convert=convert))
    analyzer.analyze(program)
    return program, [str(e) for e in analyzer.get_errors()], [str(w) for w in analyzer.warnings]


def run(root, text: str, convert: str = 'error', ok: bool = True):
    program, errors, _ = build(root, text, convert)
    assert not errors, errors
    c_file, exe = os.path.join(root, 'out.c'), os.path.join(root, 'out.exe')
    with open(c_file, 'w', encoding='utf-8') as f:
        f.write(CCodeGenerator().generate(program))
    built = subprocess.run(['gcc', '-DFUSION_LEAK_CHECK', c_file, '-o', exe], capture_output=True, text=True)
    assert built.returncode == 0, built.stderr
    result = subprocess.run([exe], capture_output=True, text=True, encoding='utf-8')
    if ok:
        assert result.returncode == 0, result.stdout + result.stderr
    return [line for line in result.stdout.splitlines() if not line.startswith('[freed')]


def errors_of(root, text: str, convert: str = 'error') -> str:
    _, errors, _ = build(root, text, convert)
    return ' | '.join(errors)


def test_row_1_any_unit_keeps_the_unit_written(tmp_path):
    assert run(tmp_path, source('double<Units.Distance> a = 12.5<m>\n'
                                'print(a)\n'
                                'a = 1.0<km>\n'
                                'a = a + 30.0<cm>\n'                      # the right in the left's unit (D.350)
                                'print(a)\n'
                                'print(a.unit)\n'
                                'double v = a.value\n'
                                'print(toString(v))')) == ['12.5 m', '1.0003 km', 'km', '1.0003']


def test_row_2_a_fixed_unit_and_to(tmp_path):
    assert run(tmp_path, source('double<Units.Distance> a = 3.2<km>\n'
                                'double<Units.Distance<m>> b = 12.5<m>\n'
                                'b = a.to(m)\n'                           # converted by hand
                                'print(b)\n'
                                'double<Units.Distance<cm>> c = a.to(cm)\n'
                                'print("{b.unit} {c}")')) == ['3200 m', 'm 320000 cm']


def test_row_3_another_unit_into_a_fixed_one_is_an_error_by_default(tmp_path):
    text = errors_of(tmp_path, source('double<Units.Distance<m>> b = 3.2<km>'))
    assert 'convert it by hand: .to(m)' in text, text


def test_row_4_auto_converts(tmp_path):
    assert run(tmp_path, source('double<Units.Distance<m>> b = 3.2<km>\n'
                                'double<Units.Distance> a = 1.5<km>\n'
                                'double<Units.Distance<m>> c = a\n'       # known only while running
                                'print(b)\n'
                                'print(c)'), convert='auto') == ['3200 m', '1500 m']


def test_row_5_a_unit_known_only_while_running_into_a_fixed_one(tmp_path):
    text = errors_of(tmp_path, source('double<Units.Distance> a = 1.5<km>\n'
                                      'double<Units.Distance<m>> c = a'))
    assert 'a unit known only while running' in text and '.to(m)' in text, text


def test_row_6_another_kind_is_always_an_error(tmp_path):
    for convert in ('error', 'auto'):
        text = errors_of(tmp_path, source('double<Units.Distance> d = 5.0<s>', TIME), convert)
        assert 'another kind is never converted' in text, text
        text = errors_of(tmp_path, source('double<Units.Distance> d = 5.0<m>\n'
                                          'double<Units.Time> t = 2.0<s>\n'
                                          'print(d + t)', TIME), convert)
        assert 'another kind is never converted' in text, text


def test_row_7_an_unknown_unit_and_a_kind_that_does_not_exist(tmp_path):
    text = errors_of(tmp_path, source('double<Units.Distance> d = 5.0<parsec>\n'
                                      'double<Units.Volume> s = 1.0<m>'))
    assert "'parsec' is not a unit of any kind" in text and 'Units.Volume is not a kind' in text, text


def test_row_8_a_name_in_two_kinds(tmp_path):
    header = MASS + ACCEL
    _, errors, warnings = build(tmp_path, source('double<Units.Mass> w = 5.0<g>\n'          # the place decides
                                                 'double<Units.Acceleration> a = 2.0<g>\n'
                                                 'print(5.0<Mass.g>)', header))
    assert not errors, errors
    assert any('discouraged' in w for w in warnings), warnings
    text = errors_of(tmp_path, source('print(5.0<g>)', header))
    assert 'write the kind: <Mass.g>' in text, text


def test_row_9_a_library_adds_units(tmp_path):
    assert run(tmp_path, source('double<Units.Distance> road = 3.0<mi>\n'
                                'print(road)\n'
                                'print(road.to(km))\n'
                                'double<Units.Distance<ft>> mast = 30.0<ft>\n'
                                'print(mast)', IMPERIAL)) == ['3 mi', '4.82803 km', '30 ft']
    text = errors_of(tmp_path, source('print(1.0<m>)', 'enum Mine extends Units.Distance\n    m(2.0)\n\n'))
    assert "is already a unit of Units.Distance" in text, text


def test_row_10_an_int_never_loses_a_part(tmp_path):
    assert run(tmp_path, source('int<Units.Distance> n = 2<m>\n'
                                'n = n + 300<cm>\n'
                                'print(n)\n'
                                'int<Units.Distance<mm>> fine = 15<cm>\n'
                                'print(fine)\n'
                                'try\n'
                                '    n = n + 7<mm>\n'
                                'catch Error e\n'
                                '    print("caught")'), convert='auto') == ['5 m', '150 mm', 'caught']
    text = errors_of(tmp_path, source('int<Units.Distance<m>> x = 50<cm>'), 'auto')
    assert 'not a whole number of m' in text, text


def test_row_11_a_number_without_its_unit_and_a_unit_into_a_plain_number(tmp_path):
    text = errors_of(tmp_path, source('double<Units.Distance> d = 5.0\n'
                                      'double plain = 5.0<m>\n'
                                      'double<Units.Distance> e = 1.0<m>\n'
                                      'print(e + 2.0)'))
    assert 'without its unit' in text and 'with none' in text and 'give the number its unit' in text, text


def test_row_12_units_times_units_no_kind_names_is_an_error(tmp_path):
    text = errors_of(tmp_path, source('double<Units.Time> t = 5.0<s>\n'          # Time * Time - no kind (D.369)
                                      'print(t * t)', TIME + 'enum Speed extends Units\n    per(Distance, Time)\n\n'))
    assert 'no kind of unit is made of them' in text and 'Units.Speed = Distance / Time' in text, text


def test_row_13_fields_parameters_and_results(tmp_path):
    header = ('class Trip\n'
              '    public double<Units.Distance> length = 0.0<m>\n\n'
              'double<Units.Distance<km>> function total(double<Units.Distance<km>> a, double<Units.Distance<km>> b)\n'
              '    return a + b\n\n')
    assert run(tmp_path, source('Trip t = Trip()\n'
                                't.length = 5.0<km>\n'
                                'print(t.length)\n'
                                'print(total(1.5<km>, t.length.to(km)))\n'
                                'double<Units.Distance> half = t.length / 2.0\n'
                                'print(half * 3.0)', header)) == ['5 km', '6.5 km', '7.5 km']


def test_row_14_null_both_ways(tmp_path):
    """Rule 4b: a class that may be null holding a unit field - a NullError a catch handles; with a check, runs on."""
    header = ('class Trip\n'
              '    public double<Units.Distance> length = 0.0<m>\n\n'
              'Trip function find(string n)\n'
              '    if n == "home"\n'
              '        Trip t = Trip()\n'
              '        t.length = 12.0<km>\n'
              '        return t\n'
              '    return null\n\n')
    assert run(tmp_path, source('Trip nothing = find("moon")\n'
                                'try\n'
                                '    print(nothing.length)\n'
                                'catch NullError e\n'
                                '    print("caught the null")\n'
                                'Trip home = find("home")\n'
                                'if home is not null\n'
                                '    print(home.length)\n'
                                'if nothing is not null\n'
                                '    print(nothing.length)\n'
                                'print("on")', header)) == ['caught the null', '12 km', 'on']
