"""A string's own settings on a class field, a module variable and a parameter (71.1c, D.310, D.311).

    class Customer
        public string name = "" { maxLength = 10 }     // every new object starts with it
    string code = "" { maxLength = 8 }                  // a module variable - applied as main starts
    void function save(string tag { maxLength = 4 })    // checked as the argument arrives

files/Strings.md truth table rows 11-11c.
"""

import pytest

from tests.test_end_to_end import compile_and_run
from tests.test_structs import errors_of, main
from tests.test_string_limits import catching

CUSTOMER = ('class Customer\n'
            '    public string name = "" { maxLength = 10 }\n'
            '    public string note = ""\n'
            'End class\n')


def run(body: str, top: str = '') -> list:
    code, out, err = compile_and_run(top + main(body))
    assert code == 0, out + err
    return [line for line in out.strip().splitlines() if not line.startswith('[freed')]


def function(signature: str, body: str = 'print(tag)') -> str:
    lines = '\n'.join('    ' + line for line in body.splitlines())
    return f'void function {signature}\n{lines}\nEnd function\n'


# ---- a class field ----

def test_a_field_starts_with_its_limit():
    assert run('Customer c = Customer()\nc.name = "Ann"\nprint("{c.name} {c.name.maxLength} {c.note.maxLength}")',
               CUSTOMER) == ['Ann 10 0']


def test_a_field_past_its_limit():
    out = run('Customer c = Customer()\nc.name = "Ann"\n' + catching('c.name = "Annabelle Smith"', 'print(c.name)'),
              CUSTOMER)
    assert out == ['the text takes 15 characters - this string holds at most 10 characters (maxLength)', 'Ann']


def test_one_objects_limit_changed():
    out = run('Customer a = Customer()\nCustomer b = Customer()\nb.name.maxLength = 20\n'
              'b.name = "Annabelle Smith"\nprint("{a.name.maxLength} {b.name.maxLength} {b.name}")', CUSTOMER)
    assert out == ['10 20 Annabelle Smith']


def test_a_field_set_in_a_method():
    top = ('class Tag\n    public string text = "" { maxLength = 3 }\n'
           '    public void function put(string t)\n        text = t\n    End function\nEnd class\n')
    out = run('Tag t = Tag()\nt.put("abc")\n' + catching('t.put("abcd")', 'print(t.text)'), top)
    assert out == ['the text takes 4 characters - this string holds at most 3 characters (maxLength)', 'abc']


def test_a_field_set_later_without_a_setup_block():
    top = 'class Note\n    public string text = ""\nEnd class\n'
    out = run('Note n = Note()\nn.text.maxLength = 2\n' + catching('n.text = "abc"'), top)
    assert out == ['the text takes 3 characters - this string holds at most 2 characters (maxLength)']


def test_a_field_with_its_encoding():
    top = 'class Code\n    public string text = "" { encoding = Encoding.ASCII }\nEnd class\n'
    out = run('Code c = Code()\nc.text = "abc"\nprint("{c.text.encoding}")\n'
              'try\n    c.text = "caf\\u00e9"\ncatch EncodingError e\n    print("{e}")', top)
    assert out == ['ASCII', "the text has a character ASCII can't hold - this string's encoding is ASCII"]


def test_a_copied_object_keeps_its_fields_limit():
    out = run('Customer a = Customer()\nCustomer b = copy(a)\nprint("{b.name.maxLength}")', CUSTOMER)
    assert out == ['10']


def test_a_null_object_without_a_check():          # Rule 4b - a NullError, caught
    out = run('Customer c = null\ntry\n    c.name = "Ann"\ncatch NullError e\n    print("null")', CUSTOMER)
    assert out == ['null']


def test_a_null_object_with_a_check():             # Rule 4b - runs on
    out = run('Customer c = null\nif c is not null\n    c.name = "Ann"\nprint("on")', CUSTOMER)
    assert out == ['on']


# ---- a module variable ----

def test_a_module_variable_in_its_setup_block():
    out = run('code = "AB12"\nprint("{code} {code.maxLength}")\nstring t = "ABCDEFGHIJ"\n'
              + catching('code = t', 'print(code)'),
              'string code = "" { maxLength = 8 }\n')
    assert out == ['AB12 8', 'the text takes 10 characters - this string holds at most 8 characters (maxLength)', 'AB12']


def test_a_module_variable_set_later():
    out = run('code.maxLength = 3\n' + catching('code = "ABCD"'), 'string code = ""\n')
    assert out == ['the text takes 4 characters - this string holds at most 3 characters (maxLength)']


def test_a_module_variable_written_too_long():
    assert '"TOOLONGTEXT" takes 11 characters' in errors_of('string code = "TOOLONGTEXT" { maxLength = 8 }\n' + main('print(code)'))


def test_a_module_variable_written_later_too_long():
    assert '"ABCDEFGHIJ" takes 10 characters' in errors_of('string code = "" { maxLength = 8 }\n' + main('code = "ABCDEFGHIJ"'))


# ---- a parameter ----

def test_a_parameter_within_its_limit():
    assert run('save("AB")', function('save(string tag { maxLength = 4 })', 'print("{tag} {tag.maxLength}")')) \
        == ['AB 4']


def test_a_parameter_past_its_limit_while_running():
    out = run('string t = "ABCDEFG"\n' + catching('save(t)', 'print("on")'), function('save(string tag { maxLength = 4 })'))
    assert out == ["the text takes 7 characters - parameter 'tag' holds at most 4 characters (maxLength)", 'on']


def test_a_parameter_written_too_long():
    assert "\"ABCDEFGHIJ\" takes 10 characters - parameter 'tag' holds at most 4 characters" in errors_of(
        function('save(string tag { maxLength = 4 })') + main('save("ABCDEFGHIJ")'))


def test_a_parameter_given_a_new_value_in_the_function():
    body = 'string t = "ABCDEFG"\ntry\n    tag = t\ncatch CapacityError e\n    print("{e}")'
    out = run('save("AB")', function('save(string tag { maxLength = 4 })', body))
    assert out == ['the text takes 7 characters - this string holds at most 4 characters (maxLength)']


def test_a_parameter_with_a_default_value():
    out = run('save()', function('save(string tag = "AB" { maxLength = 4 })', 'print("{tag} {tag.maxLength}")'))
    assert out == ['AB 4']


def test_an_ascii_parameter():
    assert "parameter 's' is ASCII" in errors_of(
        function('put(string s { encoding = Encoding.ASCII })', 'print(s)') + main('put("caf\\u00e9")'))


def test_a_method_parameter_written_too_long():
    top = ('class Box\n    public string label = ""\n'
           '    public void function rename(string to { maxLength = 3 })\n        label = to\n    End function\n'
           'End class\n')
    assert "\"ABCD\" takes 4 characters - parameter 'to' holds at most 3 characters" in errors_of(top + main('Box b = Box()\nb.rename("ABCD")'))


def test_the_caller_sees_no_limit():               # the text moves freely (D.292)
    out = run('string mine = "AB"\nsave(mine)\nprint("{mine.maxLength}")',
              function('save(string tag { maxLength = 4 })', 'print("{tag.maxLength}")'))
    assert out == ['4', '0']


@pytest.mark.parametrize('top, body, message', [
    (function('save(string tag { maxLength = 4 })', 'tag.maxLength = 9'), 'save("a")',
     "A parameter's maxLength is written in its signature"),
    (function('count(int n { maxLength = 4 })', 'print(n)'), 'count(1)', "Only a string parameter has settings"),
    (function('save(string tag { maxLength = size })', 'print(tag)') + 'int size = 3\n', 'save("a")',
     "A parameter's maxLength is part of its signature - written as a number"),
    (function('save(string tag { maxLength = -1 })', 'print(tag)'), 'save("a")', "maxLength -1"),
])
def test_bad_parameter_settings(top, body, message):
    assert message in errors_of(top + main(body))


def test_a_readonly_and_a_let_parameter_with_settings():    # the setting is the signature's, not a change
    top = function('a(readonly string tag { maxLength = 4 })') + function('b(let string tag { maxLength = 4 })')
    assert run('a("ab")\nb("cd")', top) == ['ab', 'cd']
