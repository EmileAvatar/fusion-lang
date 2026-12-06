"""Task 66.4 - `switch`, `default` and `elif` (D.248).

    switch day                  // another word for match - every form the same
        case 6, 7: print("weekend")
        default: print("weekday")   // default, else or _ - one of them, once; case and default preferred

    if n < 5 ... elif n < 10 ... else ...      // elif is else if, in every block style

Every program runs under the leak check.
"""
import pytest

from src.parser.parser import ParserError
from tests.test_end_to_end import compile_and_run
from tests.test_structs import main, parse


def run(body: str, top: str = '') -> list:
    code, out, err = compile_and_run(top + main(body))
    assert code == 0, out + err
    return [line for line in out.strip().splitlines() if not line.startswith('[freed')]


def test_switch_with_default():
    assert run('for d in [1, 6]\n    switch d\n        case 6, 7: print("weekend")\n        default: print("weekday")') == [
        'weekday', 'weekend']


def test_switch_in_braces_and_end_switch():
    assert run('int n = 2\nswitch n {\n    case 2: print("two")\n    default: print("other")\n}\n'
               'switch n\n    case 1: print("one")\n    default: print("not one")\nEnd switch') == ['two', 'not one']


def test_match_with_default():
    assert run('int n = 9\nmatch n\n    case 1: print("one")\n    default: print("other")') == ['other']


def test_a_switch_that_gives_a_value():
    assert run('int n = 7\nstring s = switch n { 7 : "lucky", default : "plain" }\nprint(s)') == ['lucky']


def test_a_match_value_with_default_indented():
    assert run('int n = 1\nstring s = match n\n    1 : "one"\n    default : "many"\nprint(s)') == ['one']


def test_switch_on_an_enum():
    top = 'enum Light\n    Red\n    Green\n\n'
    assert run('Light l = Light.Green\nswitch l\n    case Red: print("stop")\n    case Green: print("go")', top) == ['go']


def test_else_and_default_together_are_an_error():
    with pytest.raises(ParserError, match="'default' \\(or else\\) must be the last part of a match - one of them"):
        parse(main('int n = 1\nswitch n\n    case 1: print("a")\n    default: print("b")\n    else: print("c")'))


def test_default_twice_is_an_error():
    with pytest.raises(ParserError, match='one of them, once'):
        parse(main('int n = 1\nswitch n\n    case 1: print("a")\n    default: print("b")\n    default: print("c")'))


def test_elif_indented():
    assert run('for n in [1, 7, 20]\n    if n < 5\n        print("small")\n    elif n < 10\n        print("middle")\n'
               '    else\n        print("big")') == ['small', 'middle', 'big']


def test_elif_in_braces():
    assert run('int n = 7\nif n == 1 {\n    print("a")\n} elif n == 7 {\n    print("b")\n} else {\n    print("c")\n}') == ['b']


def test_elif_with_end_if():
    assert run('int n = 3\nif n == 1\n    print("one")\nelif n == 3\n    print("three")\nEnd if') == ['three']


def test_several_elifs():
    assert run('int n = 3\nif n == 1\n    print("1")\nelif n == 2\n    print("2")\nelif n == 3\n    print("3")\n'
               'elif n == 4\n    print("4")') == ['3']


@pytest.mark.parametrize('word', ['switch', 'default', 'elif'])
def test_a_keyword_is_not_a_name(word):
    with pytest.raises(ParserError):
        parse(main(f'int {word} = 1'))

