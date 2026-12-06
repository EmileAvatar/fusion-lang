"""Task 66.5 - guards in match cases (D.246).

    match n
        case 0: print("zero")
        case x if x < 0: print("negative {x}")     // a name that isn't an enum value takes the value
        case 1...9 if bonus: print("small")         // a guard after any case
        default: print("big")                       // a guarded case never covers its values

Every program runs under the leak check.
"""
import pytest

from src.parser.parser import ParserError
from tests.test_end_to_end import compile_and_run
from tests.test_structs import errors_of, main, parse

TOKEN = 'enum Token\n    Number(int value)\n    Word(string text)\n    Stop\n\n'


def run(body: str, top: str = '') -> list:
    code, out, err = compile_and_run(top + main(body))
    assert code == 0, out + err
    return [line for line in out.strip().splitlines() if not line.startswith('[freed')]


def test_a_name_takes_the_value():
    assert run('for n in [-5, 0, 7]\n    match n\n        case 0: print("zero")\n'
               '        case x if x < 0: print("negative {x}")\n        default: print("other {n}")') == [
        'negative -5', 'zero', 'other 7']


def test_a_guard_after_a_constant_and_a_range():
    assert run('bool bonus = true\nfor n in [3, 5, 12]\n    match n\n        case 3 if bonus: print("three")\n'
               '        case 1...9 if n > 4: print("small {n}")\n        default: print("rest {n}")') == [
        'three', 'small 5', 'rest 12']


def test_the_first_guard_that_holds_wins():
    assert run('int n = 50\nmatch n\n    case a if a > 10: print("over 10")\n    case b if b > 40: print("over 40")\n'
               '    default: print("small")') == ['over 10']


def test_a_failed_guard_goes_on_to_the_next_case():
    assert run('int n = 5\nmatch n\n    case 5 if n > 9: print("no")\n    case 5: print("five")\n'
               '    default: print("other")') == ['five']


def test_a_string():
    assert run('for s in ["hi", "hello"]\n    match s\n        case w if w.length() > 3: print("long {w}")\n'
               '        default: print("short {s}")') == ['short hi', 'long hello']


def test_an_enum_value_with_data():
    assert run('for t in [Token.Number(12), Token.Number(3), Token.Word("go"), Token.Stop]\n    match t\n'
               '        case Number(v) if v > 9: print("big {v}")\n        case Number(v): print("number {v}")\n'
               '        case Word(w) if w.length() > 1: print("word {w}")\n        case Word(w): print("letter {w}")\n'
               '        case Stop: print("stop")', TOKEN) == ['big 12', 'number 3', 'word go', 'stop']


def test_an_enum_value_name_is_not_a_new_name():
    top = 'enum Light\n    Red\n    Green\n\n'
    assert run('bool night = true\nLight l = Light.Red\nmatch l\n    case Red if night: print("red at night")\n'
               '    case Red: print("red")\n    case Green: print("green")', top) == ['red at night']


def test_a_guarded_case_does_not_cover_its_value():
    top = 'enum Light\n    Red\n    Green\n\n'
    assert "doesn't handle Red" in errors_of(top + main(
        'bool night = true\nLight l = Light.Red\nmatch l\n    case Red if night: print("x")\n    case Green: print("g")'))


def test_a_guarded_constant_still_needs_a_default():
    assert 'needs an else' in errors_of(main('int n = 1\nmatch n\n    case x if x > 0: print("x")'))


def test_the_same_value_guarded_then_plain_is_allowed():
    assert run('int n = 1\nmatch n\n    case 1 if n > 5: print("big one")\n    case 1: print("one")\n'
               '    default: print("other")') == ['one']


def test_a_guard_must_be_bool():
    assert "A case's guard (case x if ...) must be bool" in errors_of(main(
        'string s = "a"\nmatch s\n    case w if w: print("x")\n    default: print("y")'))


def test_the_name_is_only_in_its_case():
    assert errors_of(main('int n = 1\nmatch n\n    case x if x > 0: print("x")\n    default: print("{x}")'))


def test_a_match_value_with_a_guard_comes_later():
    with pytest.raises(ParserError, match='in a match that gives a value it comes later'):
        parse(main('int n = 1\nstring s = match n { x if x > 0 : "pos", default : "other" }'))


def test_a_null_enum_with_case_null():
    assert run('Token t = null\nmatch t\n    case null: print("nothing")\n    case Number(v) if v > 9: print("big")\n'
               '    default: print("other")', TOKEN) == ['nothing']


def test_a_null_enum_without_case_null_is_a_null_error():
    assert run('Token t = null\ntry\n    match t\n        case Number(v) if v > 9: print("big")\n'
               '        case Number(v): print("n")\n        case Word(w): print("w")\n        case Stop: print("s")\n'
               'catch NullError e\n    print("null caught")', TOKEN) == ['null caught']
