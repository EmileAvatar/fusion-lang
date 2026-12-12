"""Replacement pairs reworked (71.2d3, D.315 - Q.170, Q.171).

    "a--b".toEncoding(Encoding.ASCII, "--":"-")            // any text replaced, not only one character
    asciiOnly(s, "ae":"E", "a":"A")                         // the first listed wins - always predictable
    string function clean(string s, CharacterReplace... rules)   // the variadic rule: one by one, or one List

The struct is `CharacterReplace { string textToReplace, string textReplacing }`. files/Strings.md truth table.
"""

import pytest

from src.parser.parser import ParserError
from tests.test_structs import errors_of, main, parse, warnings_of
from tests.test_string_limits import run

DISH = 'string dish = "Cr\\u00e8me br\\u00fbl\\u00e9e"\n'
CLEAN = ("string function clean(string s, CharacterReplace... rules)\n"
         "    return asciiOnly(s, rules)\n\n")


def encoding_catch(statement: str) -> str:
    return f'try\n    {statement}\ncatch EncodingError err\n    print("{{err}}")'


# ---- any text ----

def test_text_replaced_by_text():
    assert run('print("a--b---c".toEncoding(Encoding.ASCII, "--":"-"))') == ['a-b--c']


def test_a_text_removed():
    assert run('print(asciiOnly("one (TM) two", " (TM)":""))') == ['one two']


def test_characters_and_texts_together():
    assert run(DISH + "print(asciiOnly(dish, \"br\\u00fb\":\"BRU\", '\\u00e8':'e'))") == ['Creme BRUl?e']


# ---- the first listed wins ----

def test_the_longer_text_first():
    assert run('print(asciiOnly("aeon ae", "ae":"E", "a":"A"))') == ['Eon E']


def test_the_shorter_text_first_hides_the_longer():
    assert run('print(asciiOnly("aeon ae", "a":"A", "ae":"E"))') == ['Aeon Ae']


def test_a_hidden_pair_is_a_warning():
    source = main('string s = asciiOnly("aeon", "a":"A", "ae":"E")')
    assert "'ae' is never replaced - 'a' comes first and wins" in warnings_of(source)


def test_the_longer_first_is_no_warning():
    source = main('string s = asciiOnly("aeon", "ae":"E", "a":"A")')
    assert 'never replaced' not in warnings_of(source)


def test_held_pairs_in_their_order():
    body = 'List<CharacterReplace> rules = ["a":"A", "ae":"E"]\nprint(asciiOnly("aeon", rules))'
    assert run(body) == ['Aeon']


# ---- checked ----

def test_an_empty_text_to_replace_written():
    assert "first text is empty" in errors_of(main('string s = asciiOnly("x", "":"y")'))


def test_an_empty_text_to_replace_held():
    out = run('CharacterReplace none = "":"y"\n' + encoding_catch('string s = asciiOnly("x", none)'))
    assert out == ["a replacement pair's first text is empty - nothing to replace"]


def test_a_text_listed_twice_written():
    assert "'ab' is listed twice" in errors_of(main('string s = asciiOnly("x", "ab":"y", "ab":"z")'))


def test_a_text_listed_twice_held():
    out = run('List<CharacterReplace> rules = ["ab":"y", "ab":"z"]\n'
              + encoding_catch('string s = asciiOnly("x", rules)'))
    assert out == ['"ab" is listed twice - one replacement for each text']


def test_a_held_text_ascii_cant_hold():
    out = run('List<CharacterReplace> rules = ["ae":"\\u00e6"]\n'
              + encoding_catch('string s = "ae".toEncoding(Encoding.ASCII, rules)'))
    assert out == ['"ae" is replaced with text ASCII can\'t hold - the replacement must be ASCII']


def test_interpolation_in_the_text_to_replace():
    with pytest.raises(ParserError, match='plain text'):
        parse(main('string n = "a"\nstring s = asciiOnly("x", "{n}":"y")'))


# ---- CharacterReplace... pairs - the variadic rule ----

def test_a_pair_from_a_call():
    top = "CharacterReplace function grave()\n    return '\\u00e8':'e'\n\n"
    assert run(DISH + 'print(asciiOnly(dish, grave()))', top) == ['Creme br?l?e']


def test_a_list_from_a_call():
    top = ("List<CharacterReplace> function french()\n"
           "    return ['\\u00e8':'e', '\\u00fb':'u', '\\u00e9':'e']\n\n")
    assert run(DISH + 'print(dish.toEncoding(Encoding.ASCII, french()))', top) == ['Creme brulee']


def test_an_array_of_pairs():
    body = DISH + "CharacterReplace[] rules = ['\\u00e8':'e', '\\u00fb':'u', '\\u00e9':'e']\n" \
                  "print(dish.toEncoding(Encoding.ASCII, rules))"
    assert run(body) == ['Creme brulee']


def test_a_pair_made_of_values():
    body = 'string from = "--"\nstring to = "-"\nprint(asciiOnly("a--b", CharacterReplace(from, to)))'
    assert run(body) == ['a-b']


def test_own_function_one_by_one():
    assert run(DISH + "print(clean(dish, '\\u00e8':'e', \"\\u00fb\":\"u\"))", CLEAN) == ['Creme brul?e']


def test_own_function_given_a_list():
    body = DISH + "List<CharacterReplace> rules = ['\\u00e8':'e', '\\u00e9':'e']\nprint(clean(dish, rules))"
    assert run(body, CLEAN) == ['Creme br?lee']


def test_own_function_given_none():
    assert run(DISH + 'print(clean(dish))', CLEAN) == ['Cr?me br?l?e']


def test_a_pair_returned_and_set():
    top = "CharacterReplace function dash()\n    return \"--\":\"-\"\n\n"
    body = 'CharacterReplace p = dash()\nprint("{p.textToReplace} {p.textReplacing}")\np = "ab":"c"\n' \
           'print(asciiOnly("xab", p))'
    assert run(body, top) == ['-- -', 'xc']


def test_a_list_mixed_with_single_pairs():
    body = "List<CharacterReplace> rules = ['a':'b']\nstring s = asciiOnly(\"x\", rules, 'c':'d')"
    assert 'A List of pairs goes alone' in errors_of(main(body))


# ---- null (Rule 4b) ----

RULES = "class Rules\n    public List<CharacterReplace> pairs = [\"--\":\"-\"]\n\n"


def test_null_without_a_check():
    body = 'Rules none = null\ntry\n    print(asciiOnly("a--b", none.pairs))\ncatch NullError e\n    print("caught")'
    assert run(body, RULES) == ['caught']


def test_null_with_a_check():
    body = 'Rules some = Rules()\nif some is not null\n    print(asciiOnly("a--b", some.pairs))'
    assert run(body, RULES) == ['a-b']
