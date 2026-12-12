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


def test_on_a_parameter_in_the_body():
    source = 'void function f(string p)\n    p.encoding = Encoding.ASCII\nEnd function\n' + main('f("a")')
    assert "A parameter's encoding is written in its signature" in errors_of(source)     # 71.1c, D.311


def test_an_ascii_project_keeps_strings_ascii():
    from src.semantic import SemanticAnalyzer
    from src.config import StringsConfig
    analyzer = SemanticAnalyzer(strings_config=StringsConfig(encoding='ascii'))
    assert not analyzer.analyze(parse(main('string s = "" { encoding = Encoding.UTF8 }')))
    assert any("The project's [strings] encoding is ascii - a string can't be UTF8" in str(e)
               for e in analyzer.get_errors())


# ---- 71.2b: byteSize, toBytes(encoding), toText (D.299) ----

@pytest.mark.parametrize('expression, size', [
    ("'a'.byteSize(Encoding.ASCII)", '1'),
    ("'\\u00e9'.byteSize(Encoding.UTF8)", '2'),
    ("'\\u00e9'.byteSize(Encoding.UTF16)", '2'),
    ("'\\u20ac'.byteSize(Encoding.UTF8)", '3'),
    ("fromCharCode(0x1F600).byteSize(Encoding.UTF8)", '4'),
    ("fromCharCode(0x1F600).byteSize(Encoding.UTF16)", '4'),
    ("'\\u00e9'.byteSize()", '2'),
    ('"h\\u00e9llo".byteSize()', '6'),
    ('"h\\u00e9llo".byteSize(Encoding.UTF16)', '10'),
    ('byteSize("abc", Encoding.ASCII)', '3'),
    ('String.byteSize("abc")', '3'),
])
def test_byte_size(expression, size):
    assert run(f'print("{{@1}}", {expression})') == [size]


def test_byte_size_a_character_ascii_cant_hold():
    assert run(catching("int n = '\\u00e9'.byteSize(Encoding.ASCII)")) == ['character 233 has no ASCII form']


def test_byte_size_uncaught_goes_up():
    code, out, err = compile_and_run(main('string s = "Zo\\u00eb"\nint n = s.byteSize(Encoding.ASCII)\nprint("never")'))
    assert code != 0 and 'never' not in out
    assert "ASCII can't hold" in out + err


def test_byte_size_of_a_string_with_its_own_encoding():
    assert run('string s = "abc" { encoding = Encoding.ASCII }\nprint("{@1}", s.byteSize())') == ['3']


def test_room_for_whole_characters():
    assert run("string s = \"\" { maxLength = 20 * fromCharCode(0x1F600).byteSize() }\nprint(\"{s.maxLength}\")") == ['80']


def test_to_bytes_and_back_in_utf16():
    assert run('string word = "h\\u00e9llo"\nbytes raw = word.toBytes(Encoding.UTF16)\n'
               'string back = Bytes.toText(raw, Encoding.UTF16)\n'
               'print("{@1} {@2} {@3}", raw.len(), raw.rawToHex(), back == word)') == [
        '10 6800e9006c006c006f00 true']


def test_an_emoji_in_utf16_is_a_pair():
    assert run('string s = toString(fromCharCode(0x1F600))\nbytes raw = s.toBytes(Encoding.UTF16)\n'
               'print("{@1} {@2}", raw.rawToHex(), raw.toText(Encoding.UTF16) == s)') == ['3dd800de true']


def test_a_char_to_bytes():
    assert run("bytes raw = '\\u00e9'.toBytes(Encoding.UTF8)\nprint(raw.rawToHex())") == ['c3a9']


def test_to_bytes_still_takes_big_endian():
    assert run('bytes raw = toBytes(258, true)\nprint(raw.rawToHex())') == ['00000102']


@pytest.mark.parametrize('make, encoding, message', [
    ('newBytes(3)', 'UTF16', '3 bytes - UTF-16 takes 2 bytes a unit'),
    ('hexToRaw("41c3")', 'UTF8', 'these 2 bytes are not valid UTF-8'),
    ('hexToRaw("41e9")', 'ASCII', 'byte 1 (0xe9) is not ASCII'),
    ('hexToRaw("00d8")', 'UTF16', 'bytes 0-1 are half a UTF-16 pair'),
])
def test_bytes_that_are_not_text(make, encoding, message):
    assert run(f'bytes raw = {make}\n' + catching(f'string s = raw.toText(Encoding.{encoding})',
                                                  error='TextEncodingError')) == [message]


def test_to_text_in_the_projects_encoding():
    assert run('bytes raw = "ok".toBytes()\nprint(toText(raw))') == ['ok']


@pytest.mark.parametrize('body, message', [
    ('int n = byteSize(5)', "Argument 1 to 'byteSize': expected char or string, got int"),
    ('int n = "a".byteSize(3)', "Argument 2 to 'byteSize': an Encoding"),
    ('string s = toText("abc")', "Argument 1 to 'toText': expected bytes, got string"),
])
def test_bad_encoding_calls(body, message):
    assert message in errors_of(main(body))


# ---- whole characters only: leftBytes / charsThatFit (71.2c, D.300) ----

CAFE = 'string s = "caf\\u00e9 au lait"\n'      # the e-acute takes 2 bytes, 13 bytes in all


@pytest.mark.parametrize('n, text, count', [
    (0, '', 0),
    (3, 'caf', 3),
    (4, 'caf', 3),          # half the e-acute would fit - never a stray byte
    (5, 'caf\u00e9', 4),
    (13, 'caf\u00e9 au lait', 12),
    (100, 'caf\u00e9 au lait', 12),
])
def test_left_bytes_and_chars_that_fit(n, text, count):
    assert run(CAFE + f'string part = s.leftBytes({n})\nint c = s.charsThatFit({n})\nprint("[{{part}}] {{c}}")') == [
        f'[{text}] {count}']


def test_an_empty_text_fits_anywhere():
    assert run('string s = ""\nstring part = s.leftBytes(4)\nint c = s.charsThatFit(4)\nprint("[{part}] {c}")') == [
        '[] 0']


def test_a_four_byte_character_is_never_split():
    assert run('string s = "a\U0001F600b"\nstring part = s.leftBytes(4)\nint c = s.charsThatFit(5)\n'
               'print("[{part}] {c}")') == ['[a] 2']


@pytest.mark.parametrize('call', ['string part = s.leftBytes(-1)', 'int c = s.charsThatFit(-2)'])
def test_a_negative_size_is_a_range_error(call):
    out = run(CAFE + catching(call, error='RangeError'))
    assert len(out) == 1 and "can't be negative" in out[0]


@pytest.mark.parametrize('body, message', [
    ('string s = "a".leftBytes("2")', "Argument 2 to 'leftBytes': expected int, got string"),
    ('int n = charsThatFit(5, 2)', "Argument 1 to 'charsThatFit': expected string, got int"),
])
def test_bad_whole_character_calls(body, message):
    assert message in errors_of(main(body))


# ---- toEncoding and replacement pairs (71.2d, D.301, D.303, D.304) ----

CREME = 'string s = "Cr\\u00e8me br\\u00fbl\\u00e9e \\u00e6on\\u2122"\n'
ALL_PAIRS = "'\\u00e8':'e', '\\u00fb':'u', '\\u00e9':'e', '\\u00e6':\"ae\", '\\u2122':\"\""


def test_to_encoding_with_every_pair():
    assert run(CREME + f'string a = s.toEncoding(Encoding.ASCII, {ALL_PAIRS})\nprint(a)') == ['Creme brulee aeon']


def test_a_pair_written_as_the_struct():
    assert run('string s = "\\u00e6"\nstring a = s.toEncoding(Encoding.ASCII, CharacterReplace(\'\\u00e6\', "ae"))\n'
               'print(a)') == ['ae']


def test_a_character_left_without_a_pair_is_an_encoding_error():
    out = run(CREME + catching("string a = s.toEncoding(Encoding.ASCII, '\\u00e6':\"ae\")"))
    assert out == ["character U+00E8 has no ASCII form - give it a replacement ('x':'y')"]


def test_to_encoding_without_pairs():
    assert run('string s = "plain"\nstring a = s.toEncoding(Encoding.ASCII)\nprint(a)') == ['plain']
    assert run(CREME + catching('string a = s.toEncoding(Encoding.ASCII)'))[0].startswith('character U+00E8')


def test_to_utf8_keeps_the_text_and_still_applies_pairs():
    assert run(CREME + "string a = s.toEncoding(Encoding.UTF8)\nstring b = s.toEncoding(Encoding.UTF8, "
               "'\\u2122':\"(tm)\")\nprint(\"{@1} {@2}\", a == s, b.endsWith(\"(tm)\"))") == ['true true']


def test_the_encoding_from_a_variable():
    assert run('string s = "\\u00e6"\nEncoding e = Encoding.ASCII\nstring a = s.toEncoding(e, \'\\u00e6\':"ae")\n'
               'print(a)') == ['ae']


@pytest.mark.parametrize('call, out', [
    ("asciiOnly(s, '\\u00e6':\"ae\")", 'Cr?me br?l?e aeon?'),
    ("asciiOnly(s, '_', '\\u00e6':\"ae\")", 'Cr_me br_l_e aeon_'),
    ("asciiOnly(s, '?')", 'Cr?me br?l?e ?on?'),            # without pairs, as before
    (f"asciiOnly(s, {ALL_PAIRS})", 'Creme brulee aeon'),
])
def test_ascii_only_takes_the_pairs(call, out):
    assert run(CREME + f'string a = {call}\nprint(a)') == [out]


@pytest.mark.parametrize('body, message', [
    ("string a = \"x\".toEncoding(Encoding.ASCII, '\\u00e6':\"\\u00e6\")",
     "'\\u00e6' is replaced with \"\\u00e6\" - ASCII can't hold it"),
    ("string a = \"x\".toEncoding(Encoding.ASCII, 'a':\"b\", 'a':\"c\")", "'a' is listed twice"),
    ('string a = "x".toEncoding(Encoding.UTF16)', 'UTF16 is reserved'),
    ("string a = asciiOnly(\"x\", '\\u00e9', 'a':\"b\")", "asciiOnly's character for the rest must be ASCII"),
    ("string t = \"q\"\nstring a = \"x\".toEncoding(Encoding.ASCII, CharacterReplace('a', t))",
     'A replacement pair is written in the call'),
    ("string a = \"x\".toEncoding('a':\"b\")", 'toEncoding takes the Encoding first'),
    ('string a = "x".toEncoding(5)', "Argument 2 to 'toEncoding': an Encoding"),
])
def test_bad_pairs(body, message):
    assert message in errors_of(main(body))


@pytest.mark.parametrize('body', ["string a = \"x\".toEncoding(Encoding.ASCII, 'a':5)",
                                  "string a = \"x\".toEncoding(Encoding.ASCII, 'a':\"{s}\")"])
def test_a_pair_that_does_not_parse(body):
    with pytest.raises(ParserError):
        parse(main(body))


def test_character_replace_is_a_struct_like_any_other():
    assert run('CharacterReplace p = CharacterReplace(\'\\u00e6\', "ae")\nprint("{p.charReplacing}")') == ['ae']


# ---- checking: fitsIn / isText(encoding) (71.2e, D.302) ----

@pytest.mark.parametrize('value, ascii, utf8', [
    ("'a'", 'true', 'true'),
    ("'\\u00e9'", 'false', 'true'),
    ('"plain"', 'true', 'true'),
    ('"caf\\u00e9"', 'false', 'true'),
    ('""', 'true', 'true'),
])
def test_fits_in(value, ascii, utf8):
    assert run(f'bool a = {value}.fitsIn(Encoding.ASCII)\nbool b = {value}.fitsIn(Encoding.UTF8)\n'
               'bool c = ' + value + '.fitsIn(Encoding.UTF16)\nprint("{a} {b} {c}")') == [f'{ascii} {utf8} true']


@pytest.mark.parametrize('make, ascii, utf8, utf16', [
    ('hexToRaw("414243")', 'true', 'true', 'false'),        # 3 bytes: not UTF-16
    ('hexToRaw("41c3a9")', 'false', 'true', 'false'),
    ('hexToRaw("41c3")', 'false', 'false', 'true'),         # half a UTF-8 character; as UTF-16 one unit
    ('hexToRaw("3dd800de")', 'false', 'false', 'true'),     # a UTF-16 pair: an emoji
    ('hexToRaw("00d8")', 'false', 'false', 'false'),        # half a UTF-16 pair
    ('hexToRaw("00dc4100")', 'false', 'false', 'false'),    # a low half first
])
def test_is_text_in_an_encoding(make, ascii, utf8, utf16):
    assert run(f'bytes raw = {make}\nbool a = raw.isText(Encoding.ASCII)\nbool b = raw.isText(Encoding.UTF8)\n'
               'bool c = raw.isText(Encoding.UTF16)\nprint("{a} {b} {c}")') == [f'{ascii} {utf8} {utf16}']


def test_is_text_alone_is_still_utf8():
    assert run('bytes raw = hexToRaw("41c3")\nbool a = raw.isText()\nprint("{a}")') == ['false']


def test_fits_in_before_a_conversion():
    assert run('string s = "caf\\u00e9"\nif s.fitsIn(Encoding.ASCII)\n    print("as it is")\nelse\n'
               '    print(s.toEncoding(Encoding.ASCII, \'\\u00e9\':\'e\'))') == ['cafe']


@pytest.mark.parametrize('body, message', [
    ('bool a = "x".fitsIn()', 'fitsIn takes char or string and an Encoding, got 1 argument(s)'),
    ('bool a = fitsIn(5, Encoding.ASCII)', "Argument 1 to 'fitsIn': expected char or string, got int"),
    ('bool a = "x".fitsIn(3)', "Argument 2 to 'fitsIn': an Encoding"),
])
def test_bad_checks(body, message):
    assert message in errors_of(main(body))
