"""The arithmetic operators + - * / % (user, 2026-12-01 - Task 65): what each gives, with whole numbers, negatives,
long and double, the order they are worked out in, and the errors - dividing by 0, a result that doesn't fit.

    17 / 5 is 3, 17 % 5 is 2           // two whole numbers give a whole number; % is what is left over
    -17 / 5 is -3, -17 % 5 is -2       // toward zero; the remainder has the sign of the left side (as C, Java, C#)
    7.5 % 2.0 is 1.5                   // % on a double (C's fmod)
    a / 0, a % 0                       // a DivideByZeroError a catch handles

Every program runs under the leak check.
"""
import pytest

from tests.test_end_to_end import compile_and_run
from tests.test_structs import main


def run(body: str) -> list:
    code, out, err = compile_and_run(main(body))
    assert code == 0, out + err
    return [line for line in out.strip().splitlines() if not line.startswith('[freed')]


def value(expression: str, kind: str = 'int') -> str:
    return run(f'{kind} x = {expression}\nprint("{{x}}")')[0]


@pytest.mark.parametrize('expression, expected', [
    ('17 + 5', '22'), ('17 - 5', '12'), ('17 * 5', '85'),
    ('17 / 5', '3'), ('17 % 5', '2'), ('20 / 5', '4'), ('20 % 5', '0'),
    ('-17 / 5', '-3'), ('-17 % 5', '-2'), ('17 / -5', '-3'), ('17 % -5', '2'), ('-17 / -5', '3'), ('-17 % -5', '-2'),
    ('4 / 7', '0'), ('4 % 7', '4'),
    ('2 + 3 * 4 - 8 / 2', '10'), ('(2 + 3) * 4', '20'), ('20 / 2 / 5', '2'), ('20 - 5 - 3', '12'), ('17 % 5 * 3', '6'),
    ('-(3 + 4)', '-7'),
])
def test_whole_numbers(expression, expected):
    assert value(expression) == expected


def test_written_with_variables():
    assert run('int a = 17\nint b = 5\nint q = a / b\nint r = a % b\nint back = q * b + r\n'
               'print("{q} {r} {back}")') == ['3 2 17']      # q * b + r is always a again


def test_long_division_and_remainder():
    assert run('long big = 3000000000\nlong q = big / 7\nlong r = big % 7\nprint("{q} {r}")') == ['428571428 4']


@pytest.mark.parametrize('expression, expected', [
    ('17.0 / 5.0', '3.400000'), ('7.5 % 2.0', '1.500000'), ('-7.5 % 2.0', '-1.500000'), ('1.0 / 4.0', '0.250000'),
    ('2.5 * 4.0 - 1.0', '9.000000'),
])
def test_doubles(expression, expected):
    assert value(expression, 'double') == expected


def test_a_float_remainder():
    assert value('5.5f % 2.0f', 'float') == '1.500000'


def test_a_double_divided_by_zero_is_infinity():
    assert run('double zero = 0.0\ndouble d = 1.0 / zero\nprint("{d}")') == ['inf']


@pytest.mark.parametrize('operation', ['a / zero', 'a % zero'])
def test_a_whole_number_by_zero_is_a_divide_by_zero_error(operation):
    op = operation.split()[1]
    assert run(f'int a = 17\nint zero = 0\ntry\n    int x = {operation}\n    print("{{x}}")\n'
               f'catch DivideByZeroError e\n    print("{{e}}")') == [f'17 {op} 0: division by zero']


@pytest.mark.parametrize('body, expected', [
    ('int big = 2147483647\nint x = big + 1', "2147483647 + 1 doesn't fit in an int"),
    ('int big = 2147483647\nint x = big * 2', "2147483647 * 2 doesn't fit in an int"),
    ('int low = -2147483648\nint x = low - 1', "-2147483648 - 1 doesn't fit in an int"),
    ('int low = -2147483648\nint x = low / -1', "-2147483648 / -1 doesn't fit in an int"),
])
def test_a_result_too_big_is_an_overflow_error(body, expected):
    assert run(f'try\n' + ''.join(f'    {line}\n' for line in body.split('\n')) +
               f'catch OverflowError e\n    print("{{e}}")') == [expected]
