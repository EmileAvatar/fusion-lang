"""Task 71.3 - extending an enum (D.296; the details D.309).

    enum Shade extends Color { DARK, LIGHT }     // Color's values, then its own
    sealed enum Light { ON, OFF }                // can't be extended
    Color c = Shade.DARK                         // a child's value where the parent's is expected
    Shade.ownValues()                            // only its own: DARK, LIGHT

Every program runs under the leak check.
"""
import pytest

from src.parser.parser import ParserError
from tests.test_string_encoding import catching, run
from tests.test_structs import errors_of, main, parse

FAMILY = ('enum Color { RED, GREEN }\nenum Shade extends Color { DARK, LIGHT }\nenum Tint extends Color { PALE }\n'
          'enum DeepShade extends Shade { DEEPEST }\n')


def test_a_child_has_its_parents_values_then_its_own():
    assert run('foreach v in Shade.values()\n    print("{v}")', FAMILY) == ['RED', 'GREEN', 'DARK', 'LIGHT']


def test_own_values():
    assert run('foreach v in Shade.ownValues()\n    print("s {v}")\nforeach v in Color.ownValues()\n'
               '    print("c {v}")', FAMILY) == ['s DARK', 's LIGHT', 'c RED', 'c GREEN']


def test_a_child_with_no_values_of_its_own():
    assert run('List<Same> own = Same.ownValues()\nint n = own.length()\nint all = Same.values().length()\n'
               'print("{n} {all}")', 'enum Color { RED, GREEN }\nenum Same extends Color { }\n') == ['0 2']


def test_a_childs_value_where_the_parents_is_expected():
    top = FAMILY + 'void function show(Color c)\n    print("{c}")\n\n'
    assert run('Color c = Shade.DARK\nshow(c)\nshow(Tint.PALE)\nshow(DeepShade.DEEPEST)', top) == [
        'DARK', 'PALE', 'DEEPEST']


def test_siblings_never_share_a_number():
    out = run('int a = Shade.DARK.toInt()\nint b = Shade.LIGHT.toInt()\nint c = Tint.PALE.toInt()\n'
              'int d = DeepShade.DEEPEST.toInt()\nprint("{a} {b} {c} {d}")', FAMILY)
    assert len(set(out[0].split())) == 4


def test_a_parent_and_its_child_compare():
    assert run('Shade s = Shade.RED\nColor c = Shade.DARK\nprint("{@1} {@2}", s == Color.RED, c == Shade.DARK)',
               FAMILY) == ['true true']


def test_the_code_checks_the_parents_own_values():
    assert run('Color c = Shade.DARK\nbool own = Color.ownValues().contains(c)\nprint("{own}")', FAMILY) == ['false']


def test_a_match_on_an_extended_enum_with_an_else():
    body = 'Color c = Shade.DARK\nmatch c\n    case RED\n        print("red")\n    else\n        print("other {c}")'
    assert run(body, FAMILY) == ['other DARK']


def test_a_child_of_a_default_enum_is_never_null():
    top = 'default enum Size { SMALL, default MEDIUM }\nenum MoreSize extends Size { HUGE }\n'
    assert run('MoreSize m\nprint("{m}")', top) == ['MEDIUM']
    assert "is a default enum - never null" in errors_of(top + main('MoreSize m = null'))


def test_sealed_with_public_and_default():
    assert run('Light l = Light.ON\nprint("{l}")', 'sealed enum Light { ON, OFF }\n') == ['ON']
    assert run('Light l\nprint("{l}")', 'sealed default enum Light { ON, default OFF }\n') == ['OFF']


@pytest.mark.parametrize('top, message', [
    ('sealed enum Light { ON, OFF }\nenum Dim extends Light { LOW }\n', "Enum 'Light' is sealed"),
    ('enum Bad extends Nothing { X }\n', "extends 'Nothing', which doesn't exist"),
    ('struct Point { int x }\nenum Bad extends Point { X }\n', "'Point' is not an enum"),
    ('enum Color { RED }\nenum Bad extends Color { RED }\n', "'RED' is a value of 'Color' already"),
    ('enum Color { RED }\nenum Bad extends Color { BLUE = 7 }\n', 'numbered after its parent'),
    ('enum A extends B { X }\nenum B extends A { Y }\n', 'extends itself'),
    ('enum Token { Number(int value), Plus }\nenum More extends Token { Minus }\n', "can't be extended yet"),
    ('default enum Size { SMALL, default MEDIUM }\ndefault enum More extends Size { HUGE, default BIG }\n',
     'its default comes from the parent'),
])
def test_bad_extensions(top, message):
    assert message in errors_of(top + main('print("x")'))


@pytest.mark.parametrize('body, message', [
    ('match Color.RED\n    case RED\n        print("r")\n    case GREEN\n        print("g")', 'needs an else'),
    ('Shade s = Color.RED', 'Cannot assign Color to variable of type Shade'),
])
def test_type_rules(body, message):
    assert message in errors_of(FAMILY + main(body))


# ---- a child of Encoding (D.309) ----

MINE = 'enum MyEncoding extends Encoding { LATIN1 }\n'


def test_a_child_of_encoding():
    assert run('MyEncoding e\nEncoding plain = MyEncoding.LATIN1\nprint("{e} {plain}")', MINE) == ['UTF8 LATIN1']


def test_its_own_value_given_to_a_string_helper_is_an_encoding_error():
    assert run('Encoding plain = MyEncoding.LATIN1\n' + catching('int n = "ab".byteSize(plain)'), MINE) == [
        "encoding value 4 is not one of Fusion's (ASCII, UTF8, UTF16, UTF32) - it comes from an enum extending Encoding"]


def test_its_parents_values_still_work():
    assert run('Encoding e = MyEncoding.ASCII\nint n = "ab".byteSize(e)\nprint("{n}")', MINE) == ['2']


def test_a_string_held_in_it():
    assert "MyEncoding.LATIN1 is not one of Fusion's encodings" in errors_of(
        MINE + main('string a = "" { encoding = MyEncoding.LATIN1 }'))
    assert run('MyEncoding mine = MyEncoding.LATIN1\nstring c = "x"\n' + catching('c.encoding = mine'), MINE)[0].startswith(
        'encoding value 4')


def test_sealed_needs_enum_after_it():
    with pytest.raises(ParserError):
        parse('sealed struct P { int x }\n')
