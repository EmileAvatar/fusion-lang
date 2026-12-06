"""Task 66.1, 66.2 - compound assignment and `++` / `--` (D.247).

    count += 5          // the same as count = count + 5 - overflow and division by 0 checked the same way
    name += "!"         // a string appends
    i++                 // whole numbers only; a statement only, never inside an expression

The target is read twice, so one that calls a function (`a[next()] += 1`) is an error - written in full.
Every program runs under the leak check.
"""
import pytest

from src.parser.parser import ParserError
from tests.test_end_to_end import compile_and_run
from tests.test_structs import errors_of, main, parse


def run(body: str, top: str = '') -> list:
    code, out, err = compile_and_run(top + main(body))
    assert code == 0, out + err
    return [line for line in out.strip().splitlines() if not line.startswith('[freed')]


@pytest.mark.parametrize('kind, start, operation, expected', [
    ('int', '10', '+= 5', '15'),
    ('int', '10', '-= 15', '-5'),
    ('int', '10', '*= 3', '30'),
    ('int', '17', '/= 5', '3'),
    ('int', '17', '%= 5', '2'),
    ('long', '5000000000', '+= 1', '5000000001'),
    ('short', '7', '*= 2', '14'),
    ('double', '7.5', '%= 2.0', '1.500000'),
    ('double', '1.5', '*= 2.0', '3.000000'),
])
def test_each_operator(kind, start, operation, expected):
    assert run(f'{kind} c = {start}\nc {operation}\nprint("{{c}}")') == [expected]


def test_a_whole_number_result():
    assert run('int c = 17\nc /= 5\nprint("{c}")') == ['3']


def test_plus_plus_and_minus_minus():
    assert run('int i = 5\ni++\ni++\ni--\nprint("{i}")') == ['6']


def test_a_long_counts_up():
    assert run('long n = 1\nn++\nprint("{n}")') == ['2']


def test_a_string_appends():
    assert run('string s = "hi"\ns += "!"\ns += " there"\nprint(s)') == ['hi! there']


def test_an_array_element_a_field_and_a_map_entry():
    top = 'struct P\n    int x\n\n'
    assert run('int[3] a = [1, 2, 3]\nint i = 1\na[i] += 10\na[i + 1]++\nP p = P(4)\np.x *= 3\n'
               'Map<string, int> m = Map<string, int>()\nm["a"] = 1\nm["a"] += 41\n'
               'print(a[1].toString())\nprint(a[2].toString())\nprint("{p.x}")\nprint(m["a"].toString())',
               top) == ['12', '4', '12', '42']


def test_inside_a_loop():
    assert run('int total = 0\nfor i in 1...4\n    total += i\nprint("{total}")') == ['10']


def test_overflow_is_an_overflow_error():
    assert run('int big = 2147483647\ntry\n    big += 1\ncatch OverflowError e\n    print("{e}")') == [
        "2147483647 + 1 doesn't fit in an int"]


def test_plus_plus_overflows_the_same_way():
    assert run('int big = 2147483647\ntry\n    big++\ncatch OverflowError e\n    print("{e}")') == [
        "2147483647 + 1 doesn't fit in an int"]


def test_a_short_and_a_byte_stay_in_range():
    assert run('short s = 30000\nbyte b = 3\nb++\nprint("{b}")\ntry\n    s *= 2\ncatch OverflowError e\n'
               '    print("{e}")') == ['4', "60000 doesn't fit in a short (-32768 to 32767)"]


@pytest.mark.parametrize('operation', ['/=', '%='])
def test_by_zero_is_a_divide_by_zero_error(operation):
    assert run(f'int a = 17\nint zero = 0\ntry\n    a {operation} zero\ncatch DivideByZeroError e\n'
               f'    print("{{e}}")') == [f'17 {operation[0]} 0: division by zero']


def test_a_const_cannot_change():
    assert errors_of(main('const int c = 1\nc += 1'))


def test_the_wrong_type_is_an_error():
    assert errors_of(main('int c = 1\nc += "x"'))


def test_plus_plus_on_a_double_is_an_error():
    assert "'++' works on whole numbers only - this is a double" in \
        errors_of(main('double d = 1.0\nd++'))


def test_plus_plus_on_a_string_is_an_error():
    assert "'--' works on whole numbers only - this is a string" in \
        errors_of(main('string s = "a"\ns--'))


def test_plus_plus_inside_an_expression_is_an_error():
    with pytest.raises(ParserError, match="'\\+\\+' is a statement only"):
        parse(main('int i = 1\nint x = 0\nx = i++'))


def test_a_target_that_calls_a_function_is_an_error():
    top = 'int function next()\n    return 0\n\n'
    with pytest.raises(ParserError, match="'\\+=' needs a plain target"):
        parse(top + main('int[2] a = [1, 2]\na[next()] += 1'))
