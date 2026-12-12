"""Task 71.2 - `default enum` (D.295) and a string's own encoding, `name.encoding` (D.291, D.298).

    default enum Speed { SLOW, default NORMAL, FAST }     // never null - NORMAL when not given
    string code = "ABC" { encoding = Encoding.ASCII }      // the built-in default enum Encoding
    code = name                                            // text ASCII can't hold: an EncodingError

Every program runs under the leak check.
"""
import pytest

from src.parser.parser import ParserError
from tests.test_end_to_end import compile_and_run
from tests.test_structs import errors_of, main, parse, warnings_of

SPEED = 'default enum Speed { SLOW, default NORMAL, FAST }\n'


def run(body: str, top: str = '') -> list:
    code, out, err = compile_and_run(top + main(body))
    assert code == 0, out + err
    return [line for line in out.strip().splitlines() if not line.startswith('[freed')]


def catching(statement: str, then: str = '', error: str = 'EncodingError') -> str:
    return f'try\n    {statement}\ncatch {error} e\n    print("{{e}}")' + (f'\n{then}' if then else '')


# ---- a default enum: never null (D.295) ----

def test_given_nothing_it_is_its_default():
    top = SPEED + 'class Car\n    public Speed speed\n'
    assert run('Speed s\nCar c = new Car()\nSpeed[2] both\nprint("{s} {c.speed} {@1}", both[1])', top) == [
        'NORMAL NORMAL NORMAL']


def test_it_takes_its_values():
    assert run('Speed s = Speed.FAST\ns = Speed.SLOW\nprint("{s}")', SPEED) == ['SLOW']


@pytest.mark.parametrize('body', [
    'Speed s = null',
    'Speed s\ns = null',
    'show(null)',
])
def test_null_written_is_an_error(body):
    top = SPEED + 'void function show(Speed s)\n    print("{s}")\nEnd function\n'
    assert "'Speed' is a default enum - never null; given nothing it is Speed.NORMAL (D.295)" in errors_of(
        top + main(body))


def test_null_returned_is_an_error():
    source = SPEED + 'Speed function pick()\n    return null\nEnd function\n' + main('Speed s = pick()')
    assert "'Speed' is a default enum - never null" in errors_of(source)


def test_null_in_an_array_is_an_error():
    assert "array slot can't be null" in errors_of(SPEED + main('Speed[2] both = [null, null]'))


def test_a_null_test_is_always_false():
    assert 'A Speed is never null - this test is always false' in warnings_of(
        SPEED + main('Speed s\nbool b = s == null\nprint("{b}")'))


def test_an_ordinary_enum_still_holds_null():
    assert run('Color c\nprint("{c}")', 'enum Color { RED, GREEN }\n') == ['null']


@pytest.mark.parametrize('source, message', [
    ('enum Speed { SLOW, default NORMAL }\n', 'A value marked default needs a default enum'),
    ('default enum Speed { SLOW, NORMAL }\n', 'A default enum marks the value it is when none is given'),
    ('default enum Speed { default SLOW, default NORMAL }\n', "Enum 'Speed' has one default value"),
])
def test_bad_default_enums(source, message):
    with pytest.raises(ParserError, match=message):
        parse(source + main('print("x")'))


# ---- Encoding (D.295) ----

def test_encoding_is_a_default_enum():
    assert run('Encoding e\nprint("{e} {@1}", Encoding.ASCII)') == ['UTF8 ASCII']


def test_a_programs_own_encoding_stays_its_own():
    assert run('Encoding e = Encoding.EBCDIC\nprint("{e}")', 'enum Encoding { EBCDIC, LATIN1 }\n') == ['EBCDIC']


# ---- a string's encoding ----

def test_read_back_and_the_projects():
    assert run('string code = "ABC" { encoding = Encoding.ASCII }\nstring name = "x"\n'
               'print("{code.encoding} {name.encoding}")') == ['ASCII UTF8']


def test_with_maxlength_in_one_setup_block():
    assert run('string code = "ABC" { maxLength = 8, encoding = Encoding.ASCII }\n'
               'print("{code.encoding} {code.maxLength}")') == ['ASCII 8']


def test_set_later():
    assert run('string s = "plain"\ns.encoding = Encoding.ASCII\nprint("{s.encoding}")') == ['ASCII']


def test_text_ascii_cant_hold_while_running_keeps_the_old_text():
    assert run('string code = "ABC" { encoding = Encoding.ASCII }\nstring name = "Zo\\u00eb"\n' +
               catching('code = name', 'print(code)')) == [
        "the text has a character ASCII can't hold - this string's encoding is ASCII", 'ABC']


def test_caught_as_a_text_encoding_error():
    assert run('string code = "ABC" { encoding = Encoding.ASCII }\nstring name = "Zo\\u00eb"\n' +
               catching('code = name', error='TextEncodingError')) == [
        "the text has a character ASCII can't hold - this string's encoding is ASCII"]


def test_a_character_ascii_cant_hold():
    assert run('string code = "ABC" { encoding = Encoding.ASCII }\n' + catching("code[0] = '\\u00e9'", 'print(code)')) \
        == ["a character ASCII can't hold - this string's encoding is ASCII", 'ABC']


def test_set_on_text_ascii_cant_hold():
    assert run('string s = "Zo\\u00eb"\n' + catching('s.encoding = Encoding.ASCII', 'print("{s.encoding}")')) == [
        "the text has a character ASCII can't hold - it can't be ASCII", 'UTF8']


def test_set_from_a_value():
    assert run('Encoding e = Encoding.ASCII\nstring s = "ok"\ns.encoding = e\nprint("{s.encoding}")') == ['ASCII']


def test_utf16_from_a_value_while_running():
    assert run('Encoding wanted = Encoding.UTF16\nstring s = "ok"\n' + catching('s.encoding = wanted')) == [
        'UTF16 is reserved - a string is UTF8 or ASCII for now']


def test_a_copy_has_the_projects_encoding():
    assert run('string code = "ABC" { encoding = Encoding.ASCII }\nstring copy = code\ncopy = copy + "\\u00e9"\n'
               'print("{copy.encoding}")') == ['UTF8']


def test_utf8_again():
    assert run('string s = "ok" { encoding = Encoding.ASCII }\ns.encoding = Encoding.UTF8\ns = "\\u00e9"\n'
               'print("{s.encoding}")') == ['UTF8']


@pytest.mark.parametrize('body, message', [
    ('string s = "Zo\\u00eb" { encoding = Encoding.ASCII }', "has a character ASCII can't hold - 's' is ASCII"),
    ('string s = "" { encoding = Encoding.ASCII }\ns = "Zo\\u00eb"', "has a character ASCII can't hold"),
    ('string s = "" { encoding = Encoding.UTF16 }', 'UTF16 is reserved'),
    ('string s = "" { encoding = null }', "A string's encoding is never null"),
    ('string s = "" { encoding = 1 }', 'encoding is an Encoding - Encoding.ASCII or Encoding.UTF8, not an int'),
    ('string s = ""\ns.encoding += 1', "encoding is set with '='"),
])
def test_bad_encodings(body, message):
    assert message in errors_of(main(body))


def test_on_a_parameter_comes_later():
    source = 'void function f(string p)\n    p.encoding = Encoding.ASCII\nEnd function\n' + main('f("a")')
    assert 'encoding is set on a local string variable for now' in errors_of(source)


def test_an_ascii_project_keeps_strings_ascii():
    from src.semantic import SemanticAnalyzer
    from src.config import StringsConfig
    analyzer = SemanticAnalyzer(strings_config=StringsConfig(encoding='ascii'))
    assert not analyzer.analyze(parse(main('string s = "" { encoding = Encoding.UTF8 }')))
    assert any("The project's [strings] encoding is ascii - a string can't be UTF8" in str(e)
               for e in analyzer.get_errors())
