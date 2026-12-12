"""A string's size in characters by default, bytes when asked (71.1d, D.312-D.314).

    string name = "" { maxLength = 10 }                          // 10 characters - the bytes grow as needed
    string code = "" { maxLength = 10, unit = SizeUnit.Bytes }   // 10 bytes - for strict sizes
    name.maxChars, name.maxBytes                                 // the limit in both units (read only)

The most bytes a character takes (D.313): ASCII 1, UTF-8 / UTF-16 / UTF-32 4. files/Strings.md "Size unit".
"""

import os
import subprocess
import tempfile

import pytest

from tests.test_structs import errors_of, main, parse
from tests.test_string_limits import catching, run

E3 = '\\u00e9\\u00e9\\u00e9'            # three e-acutes: 3 characters, 6 bytes (UTF-8)


def run_project(source: str, size_unit: str = 'characters', max_length=None, encoding: str = 'utf-8') -> list:
    """Compile with [strings] sizeUnit / maxLength / encoding under the leak check, run, give the lines printed."""
    from src.codegen import CCodeGenerator
    from src.config import StringsConfig
    from src.semantic import SemanticAnalyzer
    config = StringsConfig(size_unit=size_unit, max_length=max_length, encoding=encoding)
    ast = parse(source)
    analyzer = SemanticAnalyzer(strings_config=config)
    assert analyzer.analyze(ast), analyzer.get_errors()
    generator = CCodeGenerator(max_length=max_length, encoding=encoding)
    generator.size_unit = size_unit
    c_code = generator.generate(ast)
    with tempfile.TemporaryDirectory() as tmp:
        c_file, exe = os.path.join(tmp, 'unit.c'), os.path.join(tmp, 'unit.exe')
        with open(c_file, 'w', encoding='utf-8') as f:
            f.write(c_code)
        build = subprocess.run(['gcc', '-DFUSION_LEAK_CHECK', '-Wall', '-Wextra', c_file, '-o', exe, '-lm'],
                               capture_output=True, text=True)
        assert build.returncode == 0, build.stderr
        result = subprocess.run([exe], capture_output=True, text=True, encoding='utf-8')
        assert result.returncode == 0, result.stdout + result.stderr
        return [line for line in result.stdout.strip().splitlines() if not line.startswith('[freed')]


def project_errors(source: str, **settings) -> str:
    from src.config import StringsConfig
    from src.semantic import SemanticAnalyzer
    analyzer = SemanticAnalyzer(strings_config=StringsConfig(**settings))
    analyzer.analyze(parse(source))
    return '\n'.join(str(e) for e in analyzer.get_errors())


# ---- characters by default ----

def test_characters_by_default():
    out = run(f'string s = "" {{ maxLength = 3 }}\nstring t = "{E3}"\ns = t\n'
              'print("{s.maxLength} {s.unit} {@1} {@2}", len(s), lenb(s))')
    assert out == ['3 Characters 3 6']


def test_past_the_limit_in_characters():
    out = run(f'string s = "" {{ maxLength = 2 }}\nstring t = "{E3}"\n' + catching('s = t'))
    assert out == ['the text takes 3 characters - this string holds at most 2 characters (maxLength)']


def test_written_past_the_limit_in_characters():
    assert f'"{E3}" takes 3 characters' in errors_of(main(f'string s = "{E3}" {{ maxLength = 2 }}')).replace(
        '\u00e9', '\\u00e9')


def test_written_within_the_limit_in_characters():          # 6 bytes, but only 3 characters
    assert run(f'string s = "{E3}" {{ maxLength = 3 }}\nprint(s)') == ['\u00e9\u00e9\u00e9']


# ---- bytes when asked ----

def test_bytes_when_asked():
    out = run(f'string s = "" {{ maxLength = 6, unit = SizeUnit.Bytes }}\nstring t = "{E3}"\ns = t\n'
              'print("{s.maxLength} {s.unit}")\n' + catching('s = t + "x"'))
    assert out == ['6 Bytes', 'the text takes 7 bytes - this string holds at most 6 bytes (maxLength)']


def test_written_past_the_limit_in_bytes():                # the unit written beside it - known while compiling
    assert 'takes 6 bytes' in errors_of(main(f'string s = "{E3}" {{ maxLength = 5, unit = SizeUnit.Bytes }}'))


def test_the_unit_written_after_the_limit():                # unit first, whatever the order written
    assert 'takes 6 bytes' in errors_of(main(f'string s = "{E3}" {{ unit = SizeUnit.Bytes, maxLength = 5 }}'))


def test_the_unit_set_later():
    out = run(f'string s = "{E3}" {{ maxLength = 5 }}\n' + catching('s.unit = SizeUnit.Bytes', 'print("{s.unit}")'))
    assert out == ['the text takes 6 bytes - more than the maxLength of 5 bytes', 'Characters']


def test_the_unit_set_later_within_the_limit():
    assert run(f'string s = "{E3}" {{ maxLength = 6 }}\ns.unit = SizeUnit.Bytes\nprint("{{s.unit}}")') == ['Bytes']


# ---- the limit in both units (D.313, D.314) ----

@pytest.mark.parametrize('settings, expected', [
    ('maxLength = 10', '10 40'),                                        # 10 characters in UTF-8: up to 40 bytes
    ('maxLength = 10, unit = SizeUnit.Bytes', '2 10'),                  # 10 bytes surely hold 2 characters
    ('maxLength = 10, encoding = Encoding.ASCII', '10 10'),             # ASCII: 1 byte a character
    ('maxLength = 10, unit = SizeUnit.Bytes, encoding = Encoding.ASCII', '10 10'),
    ('encoding = Encoding.ASCII', '0 0'),                               # no limit of its own
])
def test_max_chars_and_max_bytes(settings, expected):
    assert run(f'string s = "" {{ {settings} }}\nprint("{{s.maxChars}} {{s.maxBytes}}")') == [expected]


def test_a_string_without_settings():
    assert run('string s = "x"\nprint("{s.maxLength} {s.unit} {s.maxChars} {s.maxBytes}")') == ['0 Characters 0 0']


@pytest.mark.parametrize('body, message', [
    ('string s = "" { maxLength = 5 }\ns.maxChars = 3', 'maxChars is read only'),
    ('string s = "" { maxLength = 5 }\ns.maxBytes = 3', 'maxBytes is read only'),
    ('string s = "" { unit = null }', "A string's unit is never null"),
    ('string s = "" { unit = 1 }', 'unit is a SizeUnit - SizeUnit.Characters or SizeUnit.Bytes, not an int'),
    ('string s = "" { maxLength = 600MB }', 'may take more bytes than a string holds'),     # x 4 bytes a character
])
def test_bad_unit_settings(body, message):
    assert message in errors_of(main(body))


# ---- on a parameter, a field (71.1c) ----

def test_a_parameter_in_bytes():
    top = 'void function save(string tag { maxLength = 4, unit = SizeUnit.Bytes })\n    print(tag)\nEnd function\n'
    assert run('save("\\u00e9\\u00e9")', top) == ['\u00e9\u00e9']
    assert "takes 6 bytes - parameter 'tag' holds at most 4 bytes" in errors_of(top + main(f'save("{E3}")'))


def test_a_field_in_bytes():
    top = ('class Tag\n    public string text = "" { maxLength = 4, unit = SizeUnit.Bytes }\nEnd class\n')
    out = run(f'Tag t = Tag()\nstring v = "{E3}"\n' + catching('t.text = v', 'print("{t.text.unit}")'), top)
    assert out == ['the text takes 6 bytes - this string holds at most 4 bytes (maxLength)', 'Bytes']


# ---- the project's [strings] sizeUnit and maxLength ----

def test_a_project_in_bytes():
    source = main(f'string s = "" {{ maxLength = 5 }}\nstring t = "{E3}"\nprint("{{s.unit}}")\n' + catching('s = t'))
    assert run_project(source, size_unit='bytes') == [
        'Bytes', 'the text takes 6 bytes - this string holds at most 5 bytes (maxLength)']


def test_a_string_in_characters_in_a_project_in_bytes():
    source = main(f'string s = "" {{ maxLength = 3, unit = SizeUnit.Characters }}\nstring t = "{E3}"\ns = t\n'
                  'print("{s.unit}")')
    assert run_project(source, size_unit='bytes') == ['Characters']


def test_fixed_in_a_project_in_bytes():
    source = main(f'fixed(5) string s = ""\nstring t = "{E3}"\n' + catching('s = t'))
    assert run_project(source, size_unit='bytes') == ['the text takes 6 bytes - it holds at most 5 bytes (fixed(5))']


def test_fixed_in_characters():
    assert run(f'fixed(3) string s = ""\nstring t = "{E3}"\ns = t\nprint(s)') == ['\u00e9\u00e9\u00e9']


def test_the_ceiling_compared_as_bytes():
    # the project's maxLength 10 characters (UTF-8: up to 40 bytes) - a string's own 41 bytes is past it, 40 is not
    assert "maxLength 41 bytes is more than the project's maxLength of 10 characters" in project_errors(
        main('string s = "" { maxLength = 41, unit = SizeUnit.Bytes }'), max_length=10)
    assert project_errors(main('string s = "" { maxLength = 40, unit = SizeUnit.Bytes }'), max_length=10) == ''


def test_the_ceiling_in_an_ascii_project():                 # ASCII: 1 byte a character
    assert "maxLength 11 bytes is more than the project's maxLength of 10 characters" in project_errors(
        main('string s = "" { maxLength = 11, unit = SizeUnit.Bytes }'), max_length=10, encoding='ascii')


def test_a_bad_size_unit_setting():
    from src.config.project_config import ProjectConfigError, load_project_config
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, 'settings.toml')
        with open(path, 'w', encoding='utf-8') as f:
            f.write('[strings]\nsizeUnit = "words"\n')
        with pytest.raises(ProjectConfigError, match='sizeUnit must be "characters" or "bytes"'):
            load_project_config(path)


# ---- UTF32 reserved (D.313) ----

@pytest.mark.parametrize('body, message', [
    ('string s = "" { encoding = Encoding.UTF32 }', 'UTF32 is reserved'),
    ('int n = "abc".byteSize(Encoding.UTF32)', 'UTF32 is reserved'),
])
def test_utf32_reserved_written(body, message):
    assert message in errors_of(main(body))


def test_utf32_reserved_while_running():
    body = ('Encoding e = Encoding.UTF32\ntry\n    int n = "abc".byteSize(e)\n    print("{n}")\n'
            'catch EncodingError err\n    print("{err}")')
    assert run(body) == ['UTF32 is reserved - text is ASCII, UTF8 or UTF16 for now']
