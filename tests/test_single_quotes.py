"""Task 71.2f - a string in either quotes (D.305).

    string name = 'Ada'                 // '...' holds text, as "..." does
    string a = 'wouldn\'t'              // each escapes its own quote
    char c = 'x'                        // one character in '...' is a char
    string one = 'x'                    // where a string is expected, 'x' is a string
    char bad = 'ab'                     // two characters given to a char: an error

Every program runs under the leak check.
"""
import pytest

from tests.test_lexer_integration import lex      # first: it loads the lexer before src.utils.errors
from src.utils.errors import LexerError
from tests.test_string_encoding import run
from tests.test_structs import errors_of, main


@pytest.mark.parametrize('source, kind', [
    ("'x'", 'CHAR_LIT'),
    ("'\\n'", 'CHAR_LIT'),
    ("'\\u00e9'", 'CHAR_LIT'),
    ("'\U0001F600'", 'CHAR_LIT'),        # an emoji: one character
    ("'ab'", 'STRING_LIT'),
    ("''", 'STRING_LIT'),
    ("'a {b}'", 'STRING_LIT'),
])
def test_one_character_a_char_more_a_string(source, kind):
    assert lex(source)[0].type.name == kind


def test_text_in_single_quotes():
    assert run("string name = 'Ada'\nstring a = 'wouldn\\'t'\nstring b = 'say \"hi\" {name}'\nstring e = ''\n"
               "print(a)\nprint(b)\nprint(\"[{e}]\")") == ["wouldn't", 'say "hi" Ada', '[]']


def test_a_double_quoted_string_escapes_its_own_quote():
    assert run('string a = "a \\"quoted\\" word, it\'s"\nprint(a)') == ['a "quoted" word, it\'s']


@pytest.mark.parametrize('body, out', [
    ("string one = 'x'\nprint(one)", 'x'),
    ("print('x')", 'x'),
    ("string s = 'a' + 'bc'\nprint(s)", 'abc'),
    ("List<string> names = ['b', 'cd']\nprint(names[0] + names[1])", 'bcd'),
    ("string s = \"a\"\nbool same = s == 'a'\nprint(\"{same}\")", 'true'),
    ("print('{@1} and {@2}', 1, 2)", '1 and 2'),
])
def test_x_where_a_string_is_expected(body, out):
    assert run(body) == [out]


def test_x_as_an_argument_and_a_result():
    top = "string function wrap(string s)\n    return '[' + s + ']'\n\nstring function one()\n    return 'z'\n\n"
    assert run("print(wrap('y') + one())", top) == ['[y]z']


def test_a_char_stays_a_char():
    assert run("char c = 'x'\nint n = charCode(c)\nprint(\"{n}\")") == ['120']


@pytest.mark.parametrize('body, message', [
    ("char c = 'ab'", "'ab' is 2 characters - a char holds one"),
    ('char c = "ab"', "'ab' is 2 characters - a char holds one"),
])
def test_text_given_to_a_char_is_an_error(body, message):
    assert message in errors_of(main(body))


def test_an_unclosed_single_quote():
    with pytest.raises(LexerError, match="close it with '"):
        lex("string s = 'abc")
