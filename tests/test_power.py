"""Task 66.3 - `**` power (D.245).

    int a = 2 ** 10             // 1024 - whole numbers give a whole number, checked for overflow
    double r = 2.0 ** 0.5       // a double on either side gives a double
    int b = 2 ** 3 ** 2         // right to left: 2 ** 9 = 512
    int c = -2 ** 2             // above unary minus: -(2 ** 2) = -4
    int d = 2 ** -1             // a compile error - a fraction; while running an ArithmeticError

Every program runs under the leak check.
"""
import pytest

from tests.test_end_to_end import compile_and_run
from tests.test_structs import errors_of, main


def run(body: str, top: str = '') -> list:
    code, out, err = compile_and_run(top + main(body))
    assert code == 0, out + err
    return [line for line in out.strip().splitlines() if not line.startswith('[freed')]


@pytest.mark.parametrize('expression, expected', [
    ('2 ** 10', '1024'),
    ('2 ** 3 ** 2', '512'),
    ('(2 ** 3) ** 2', '64'),
    ('-2 ** 2', '-4'),
    ('(-2) ** 3', '-8'),
    ('2 * 3 ** 2', '18'),
    ('5 ** 0', '1'),
    ('0 ** 0', '1'),
])
def test_written_numbers(expression, expected):
    assert run(f'int x = {expression}\nprint("{{x}}")') == [expected]


def test_variables():
    assert run('int n = 10\nint e = 3\nint p = n ** e\nprint("{p}")') == ['1000']


def test_a_long():
    assert run('long l = 3\nl = l ** 39\nprint("{l}")') == ['4052555153018976267']


def test_a_double():
    assert run('double d = 2.0 ** 0.5\nprint("{d}")') == ['1.414214']


def test_an_int_with_a_double_is_a_double():
    assert run('int n = 9\ndouble d = n ** 0.5\nprint("{d}")') == ['3.000000']


def test_power_assign():
    assert run('int t = 3\nt **= 2\nprint("{t}")') == ['9']


def test_a_constant_worked_out_while_compiling():
    assert run('int[SIZE] a\nprint(a.length.toString())', 'const int SIZE = 2 ** 3\n\n') == ['8']


def test_too_big_is_an_overflow_error():
    assert run('int n = 10\ntry\n    int q = n ** 20\ncatch OverflowError e\n    print("{e}")') == [
        "10 ** 20 doesn't fit in an int"]


def test_a_negative_power_while_running_is_an_arithmetic_error():
    assert run('int n = 10\nint m = -1\ntry\n    int q = n ** m\ncatch ArithmeticError e\n    print("{e}")') == [
        '10 ** -1: a negative power is a fraction - use a double']


def test_a_written_negative_power_is_a_compile_error():
    assert 'A whole number to a negative power is a fraction' in errors_of(main('int x = 2 ** -1'))


def test_a_negative_power_of_a_double():
    assert run('double d = 2.0 ** -1\nprint("{d}")') == ['0.500000']


def test_a_string_is_an_error():
    assert "'**' works on numbers" in errors_of(main('string s = "a"\nint x = s ** 2'))


def test_a_decimal_comes_later():
    assert "'**' on a decimal comes later" in errors_of(main('decimal d = 1.5dec\ndecimal e = d ** 2'))
