"""Replacement pairs held in a variable or a List (71.2d2, D.315).

    CharacterReplace grave = '\\u00e8':'e'
    List<CharacterReplace> french = ['\\u00e8':'e', '\\u00e9':'e']
    dish.toEncoding(Encoding.ASCII, french)       // checked while running - an EncodingError
    asciiOnly(dish, '_', grave, '\\u00e9':'e')

Written pairs are checked while compiling (71.2d); held ones as the call runs: a replacement the target can't hold,
or a character listed twice, is an EncodingError. A List of pairs goes alone.
"""

import pytest

from tests.test_structs import errors_of, main
from tests.test_string_limits import run

DISH = 'string dish = "Cr\\u00e8me br\\u00fbl\\u00e9e"\n'
FRENCH = "List<CharacterReplace> french = ['\\u00e8':'e', '\\u00fb':'u', '\\u00e9':'e']\n"


def encoding_catch(statement: str) -> str:
    return f'try\n    {statement}\ncatch EncodingError err\n    print("{{err}}")'


# ---- held and run ----

def test_a_pair_in_a_variable():
    out = run(DISH + "CharacterReplace grave = '\\u00e8':'e'\nprint(asciiOnly(dish, grave))")
    assert out == ['Creme br?l?e']


def test_a_pair_made_by_its_struct():
    out = run(DISH + "CharacterReplace grave = CharacterReplace('\\u00e8', \"e\")\nprint(asciiOnly(dish, grave))")
    assert out == ['Creme br?l?e']


def test_a_list_of_pairs_to_encoding():
    assert run(DISH + FRENCH + 'print(dish.toEncoding(Encoding.ASCII, french))') == ['Creme brulee']


def test_a_list_given_to_ascii_only():
    assert run(DISH + FRENCH + 'print(asciiOnly(dish, french))') == ['Creme brulee']


def test_held_and_written_together_with_the_rest_character():
    out = run(DISH + "CharacterReplace grave = '\\u00e8':'e'\nprint(asciiOnly(dish, '_', grave, '\\u00e9':'e'))")
    assert out == ['Creme br_lee']


def test_a_list_changed_later_is_read_as_it_is():
    out = run(FRENCH + "french.add('\\u00e6':\"ae\")\nprint(asciiOnly(\"\\u00e6on\", french))")
    assert out == ['aeon']


def test_an_empty_list_changes_nothing_listed():
    out = run(DISH + 'List<CharacterReplace> none = []\nprint(asciiOnly(dish, none))')
    assert out == ['Cr?me br?l?e']


def test_a_pair_held_in_a_field():
    top = "struct Rules\n    CharacterReplace one\n\n"
    out = run(DISH + "Rules r = Rules('\\u00e8':'e')\nprint(asciiOnly(dish, r.one))", top)
    assert out == ['Creme br?l?e']


def test_a_list_element():
    out = run(DISH + FRENCH + 'print(asciiOnly(dish, french[0]))')
    assert out == ['Creme br?l?e']


def test_a_list_passed_to_a_function():
    top = ("string function plain(string s, List<CharacterReplace> rules)\n"
           "    return s.toEncoding(Encoding.ASCII, rules)\n\n")
    assert run(DISH + FRENCH + 'print(plain(dish, french))', top) == ['Creme brulee']


# ---- checked while running ----

def test_a_replacement_ascii_cant_hold_is_an_encoding_error():
    out = run(DISH + "List<CharacterReplace> bad = ['\\u00e8':\"\\u00e9\"]\n"
              + encoding_catch('string s = dish.toEncoding(Encoding.ASCII, bad)'))
    assert out == ["U+00E8 is replaced with text ASCII can't hold - the replacement must be ASCII"]


def test_a_character_listed_twice_is_an_encoding_error():
    out = run(DISH + "List<CharacterReplace> twice = ['\\u00e8':'e', '\\u00e8':'x']\n"
              + encoding_catch('string s = asciiOnly(dish, twice)'))
    assert out == ['U+00E8 is listed twice - one replacement for each character']


def test_a_held_pair_and_a_written_one_for_the_same_character():
    out = run(DISH + "CharacterReplace grave = '\\u00e8':'e'\n"
              + encoding_catch("string s = asciiOnly(dish, grave, '\\u00e8':'x')"))
    assert out == ['U+00E8 is listed twice - one replacement for each character']


def test_utf8_takes_any_replacement():
    out = run("List<CharacterReplace> rules = ['\\u00e8':\"\\u00e9\"]\n"
              'print("{@1}", isAscii("Cr\\u00e8me".toEncoding(Encoding.UTF8, rules)))')
    assert out == ['false']


def test_a_character_ascii_cant_hold_without_a_pair():
    out = run(DISH + "List<CharacterReplace> some = ['\\u00e8':'e']\n"
              + encoding_catch('string s = dish.toEncoding(Encoding.ASCII, some)'))
    assert out == ["character U+00FB has no ASCII form - give it a replacement ('x':'y')"]


def test_the_error_goes_up_from_a_function():
    top = ("string function plain(string s, List<CharacterReplace> rules)\n"
           "    return s.toEncoding(Encoding.ASCII, rules)\n\n")
    out = run(DISH + "List<CharacterReplace> some = ['\\u00e8':'e']\n"
              + encoding_catch('string s = plain(dish, some)') + '\nprint("on")', top)
    assert out == ["character U+00FB has no ASCII form - give it a replacement ('x':'y')", 'on']


# ---- null (Rule 4b) ----

RULES = "class Rules\n    public List<CharacterReplace> pairs = ['\\u00e8':'e']\n\n"


def test_null_without_a_check_is_a_null_error():
    out = run(DISH + 'Rules none = null\ntry\n    print(asciiOnly(dish, none.pairs))\ncatch NullError e\n'
              '    print("caught")\nprint("on")', RULES)
    assert out == ['caught', 'on']


def test_null_with_a_check():
    body = DISH + ('Rules none = null\nRules some = Rules()\nfor r in [none, some]\n    if r is not null\n'
                   '        print(asciiOnly(dish, r.pairs))\n    else\n        print(dish.toEncoding(Encoding.UTF8))')
    assert run(body, RULES) == ['Cr\u00e8me br\u00fbl\u00e9e', 'Creme br?l?e']


# ---- compile errors ----

@pytest.mark.parametrize('body, message', [
    (FRENCH + "string s = asciiOnly(\"x\", french, '\\u00e8':'e')", 'A List of pairs goes alone'),
    (FRENCH + "string s = \"x\".toEncoding(Encoding.ASCII, french, french)", 'A List of pairs goes alone'),
])
def test_compile_errors(body, message):
    assert message in errors_of(main(body))


def test_a_pair_from_a_call_is_held_first():
    top = "CharacterReplace function grave()\n    return CharacterReplace('\\u00e8', \"e\")\n\n"
    source = top + main("string s = asciiOnly(\"x\", grave())")
    assert 'Hold the pair in a variable first' in errors_of(source)


def test_a_written_pair_is_still_checked_while_compiling():
    source = main("string s = \"x\".toEncoding(Encoding.ASCII, '\\u00e8':\"\\u00e9\")")
    assert "ASCII can't hold it" in errors_of(source)


def test_a_condition_with_characters_is_not_a_pair():
    out = run("bool b = true\nchar c = b ? 'a' : 'b'\nprint(\"{c}\")")
    assert out == ['a']
