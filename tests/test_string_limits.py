"""Task 71.1b - a string's own limit: `name.maxLength` in bytes (D.285-D.294).

    string name = "" { maxLength = 50 }     // in its set-up block (a list: ',' or a new line)
    name.maxLength = 8KB                    // or later - a size with its unit (D.286)
    name = readLine()                       // past the limit: a CapacityError, the old text stays (D.288)
    string copy = name                      // the limit is the variable's - copy has none (D.292)

A written text past a limit known while compiling is a compile error; settings.toml's [strings] maxLength is the
ceiling - code never goes past it (D.294). Every program runs under the leak check.
"""
import pytest

from src.parser.parser import ParserError
from tests.test_end_to_end import compile_and_run
from tests.test_structs import errors_of, main, parse
from tests.test_strings import run_with_limit


def run(body: str, top: str = '') -> list:
    code, out, err = compile_and_run(top + main(body))
    assert code == 0, out + err
    return [line for line in out.strip().splitlines() if not line.startswith('[freed')]


def catching(statement: str, then: str = '') -> str:
    return f'try\n    {statement}\ncatch CapacityError e\n    print("{{e}}")' + (f'\n{then}' if then else '')


# ---- the limit, set and read ----

def test_set_in_its_setup_block_and_read_back():
    assert run('string name = "Ann" { maxLength = 5 }\nprint("{name} {name.maxLength}")') == ['Ann 5']


def test_a_list_of_settings_on_lines():
    assert run('string name = "Ann" {\n    maxLength = 5\n}\nprint("{name.maxLength}")') == ['5']


def test_set_later_with_a_unit():
    assert run('string s = "x"\ns.maxLength = 1KB\nprint("{s.maxLength}")') == ['1024']


def test_set_in_an_indented_setup_block():
    assert run('string s = "x"\n    s.maxLength = 3\nprint("{s.maxLength}")') == ['3']


def test_no_limit_of_its_own_reads_0():
    assert run('string s = "x"\nprint("{s.maxLength}")') == ['0']


def test_0_takes_the_limit_away():
    assert run('string s = "ab" { maxLength = 2 }\ns.maxLength = 0\ns = "longer now"\nprint("{s} {s.maxLength}")') \
        == ['longer now 0']


def test_a_value_set_from_a_variable():
    assert run('int size = 4\nstring s = ""\ns.maxLength = size\ns = "abcd"\nprint(s)') == ['abcd']


# ---- checked where the text lands (D.288) ----

def test_within_the_limit():
    assert run('string name = "Ann" { maxLength = 5 }\nname = "Bobby"\nprint(name)') == ['Bobby']


def test_past_the_limit_while_running_keeps_the_old_text():
    assert run('string name = "Ann" { maxLength = 5 }\nstring longer = "Annabel"\n' + catching('name = longer') +
               '\nprint(name)') == ['the text takes 7 characters - this string holds at most 5 characters (maxLength)', 'Ann']


def test_a_string_made_by_joining_is_freed():
    assert run('string s = "abc" { maxLength = 4 }\nstring t = "de"\n' + catching('s = s + t', 'print(s)')) == [
        'the text takes 5 characters - this string holds at most 4 characters (maxLength)', 'abc']


def test_counts_characters_by_default():
    # D.312: three e-acutes are 3 characters (6 bytes) - they fit a limit of 3 characters
    assert run('string s = "" { maxLength = 3 }\nstring t = "\\u00e9\\u00e9\\u00e9"\ns = t\nprint(s)') == [
        '\u00e9\u00e9\u00e9']


def test_counts_bytes_when_its_unit_is_bytes():
    # D.312: in bytes, three e-acutes take 6 - past a limit of 5
    assert run('string s = "" { maxLength = 5, unit = SizeUnit.Bytes }\nstring t = "\\u00e9\\u00e9\\u00e9"\n'
               + catching('s = t')) == ['the text takes 6 bytes - this string holds at most 5 bytes (maxLength)']


def test_a_new_limit_below_the_text():
    assert run('string s = "Hello"\n' + catching('s.maxLength = 3', 'print("{s.maxLength}")')) == [
        'the text takes 5 characters - more than the new maxLength of 3 characters', '0']


def test_a_negative_limit_from_a_value():
    assert run('int size = -1\nstring s = ""\ntry\n    s.maxLength = size\ncatch RangeError e\n    print("{e}")') \
        == ['maxLength -1 - a size is 0 (no limit of its own) or more']


def test_uncaught_the_program_stops():
    code, out, err = compile_and_run(main('string s = "" { maxLength = 2 }\nstring t = "abc"\ns = t\nprint("never")'))
    assert code != 0 and 'never' not in out
    assert 'this string holds at most 2 characters' in out + err


# ---- the limit is the variable's (D.292) ----

def test_a_copy_has_no_limit():
    assert run('string name = "Ann" { maxLength = 5 }\nstring copy = name\ncopy = copy + " and more"\n'
               'print("{copy} {copy.maxLength}")') == ['Ann and more 0']


def test_a_limited_string_takes_a_limited_one_only_its_own_limit():
    assert run('string a = "abc" { maxLength = 3 }\nstring b = "" { maxLength = 10 }\nb = a\nb = b + "defg"\n'
               'print("{b} {b.maxLength} {a.maxLength}")') == ['abcdefg 10 3']


# ---- settings.toml's maxLength is the ceiling (D.294) ----

def test_the_ceiling_while_running():
    body = 'int size = 50\nstring s = ""\n' + catching('s.maxLength = size', 'print("{s.maxLength}")')
    code, out, _ = run_with_limit(main(body), 20)
    assert code == 0
    assert out[:2] == ["maxLength 50 characters is more than the project's maxLength of 20 characters ([strings] in "
                       "settings.toml)", '0']


def test_the_ceiling_written():
    from src.semantic import SemanticAnalyzer
    from src.config import StringsConfig
    analyzer = SemanticAnalyzer(strings_config=StringsConfig(max_length=20))
    assert not analyzer.analyze(parse(main('string s = "" { maxLength = 50 }')))
    assert any("maxLength 50 characters is more than the project's maxLength of 20 characters" in str(e)
               for e in analyzer.get_errors())


def test_under_the_ceiling():
    code, out, _ = run_with_limit(main('string s = "" { maxLength = 10 }\ns = "abc"\nprint(s)'), 20)
    assert (code, out[:1]) == (0, ['abc'])


# ---- compile errors ----

@pytest.mark.parametrize('body, message', [
    ('string s = "Hello" { maxLength = 3 }', '"Hello" takes 5 characters - \'s\' holds at most 3 characters (maxLength)'),
    ('string s = "" { maxLength = 3 }\ns = "Hello"', '"Hello" takes 5 characters - \'s\' holds at most 3 characters'),
    ('string s = "" { maxLength = -1 }', 'maxLength -1 - a size is 0 (no limit of its own) or more'),
    ('string s = "" { maxLength = "big" }', 'maxLength is a size - a whole number (50, 8KB), not a string'),
    ('string s = "" { maxLength = 4GB }', 'may take more bytes than a string holds (2,147,483,647)'),
    ('string s = ""\ns.maxLength += 2', "maxLength is set with '='"),
])
def test_bad_limits(body, message):
    assert message in errors_of(main(body))


def test_on_a_parameter_in_the_body():           # written in its signature (71.1c, D.311)
    source = 'void function f(string p)\n    p.maxLength = 5\nEnd function\n' + main('f("a")')
    assert "A parameter's maxLength is written in its signature" in errors_of(source)


def test_on_a_struct_field():                   # a class's field has its own (71.1c); a struct's not
    source = 'struct Box\n    string label\n' + main('Box b = Box("a")\nb.label.maxLength = 5')
    assert 'not on b.label' in errors_of(source)


def test_an_unknown_setting_in_the_list():
    with pytest.raises(ParserError, match="'size' isn't a string setting"):
        parse(main('string s = "" { maxLength = 5, size = 3 }'))


# ---- sizes with units (D.286) ----

def test_units():
    assert run('int a = 8KB\nint b = 2MB\nint c = 1GB\nprint("{a} {b} {c}")') == ['8192 2097152 1073741824']


def test_a_unit_after_a_space_is_a_name():
    with pytest.raises(ParserError):
        parse(main('int a = 8 KB'))


# ---- a character changed in place (s[i] = c) can change the text's bytes ----

def test_a_character_of_another_size_past_the_limit():         # in bytes: a wider character can pass it
    assert run('string s = "abc" { maxLength = 3, unit = SizeUnit.Bytes }\n'
               + catching("s[0] = '\\u00e9'", 'print(s)')) == [
        'the text would take 4 bytes - this string holds at most 3 bytes', 'abc']


def test_a_character_of_another_size_in_characters():          # one character for one keeps the count
    assert run('string s = "abc" { maxLength = 3 }\ns[0] = \'\\u00e9\'\nprint("{@1}", lenb(s))') == ['4']


def test_a_character_within_the_limit():
    assert run('string s = "abc" { maxLength = 4 }\ns[0] = \'\\u00e9\'\nprint("{@1}", lenb(s))') == ['4']


def test_a_character_in_fixed():                                # fixed(n) counts characters by default (D.312)
    assert run('fixed(3) string s = "abc"\ns[0] = \'\\u00e9\'\nprint("{@1}", lenb(s))') == ['4']
