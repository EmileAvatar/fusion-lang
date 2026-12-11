"""Task 69.2 - documentation comments and regions (SYN.032, D.281, D.282): `/** ... */` just above a declaration,
with @param / @return / @example, read by `--interface` and `--docs`; `[docs] checkParams`; `#Region` / `#End Region`
in any case, a comment line - one not closed a warning. files/spec/130-Comments.md (truth tables)."""
import subprocess
import sys
from pathlib import Path

from src.lexer.lexer import Lexer
from src.parser.parser import Parser
from src.semantic import SemanticAnalyzer

ROOT = Path(__file__).resolve().parent.parent

DOCUMENTED = '''/**
 * Adds two numbers.
 * @param a the first
 * @param b the second
 * @return the sum
 * @example
 *   int s = add(1, 2)
 *   print("{s}")
 */
int function add(int a, int b) : a + b

/** A ship at sea. */
class Ship
    /** How many on board. */
    public int crew = 3
    /** Its name, set once. */
    public string Name { get; private set; }
    /**
     * Sails.
     * @param knots how fast
     */
    @todo("make it faster")
    public void function sail(int knots)
        print("sailing at {knots}")
'''


def parse(source: str):
    return Parser(Lexer(source).tokenize()).parse_program()


def by_name(program, name):
    return next(d for d in program.declarations if getattr(d, 'name', None) == name)


def lexer_warnings(source: str):
    lexer = Lexer(source)
    lexer.tokenize()
    return [w.message for w in lexer.diagnostics.warnings]


def analyzer_warnings(source: str, **config):
    analyzer = SemanticAnalyzer(**config)
    analyzer.analyze(parse(source))
    assert not analyzer.errors, [str(e) for e in analyzer.errors]
    return [str(w) for w in analyzer.warnings]


# --- documentation comments (spec 130 table 2, rows 1-8) ---

def test_1_a_functions_text_params_return_and_example():
    doc = by_name(parse(DOCUMENTED), 'add').doc
    assert doc.summary == 'Adds two numbers.'
    assert doc.params == {'a': 'the first', 'b': 'the second'}
    assert doc.returns == 'the sum'
    assert doc.example == 'int s = add(1, 2)\nprint("{s}")'


def test_2_a_class_a_field_a_property_and_a_method_with_an_annotation():
    program = parse(DOCUMENTED)
    ship = by_name(program, 'Ship')
    assert ship.doc.summary == 'A ship at sea.'
    assert next(f for f in ship.fields if f.name == 'crew').doc.summary == 'How many on board.'
    assert by_name(program, 'Ship.get_Name').doc.summary == 'Its name, set once.'
    sail = by_name(program, 'Ship.sail')
    assert sail.doc.params == {'knots': 'how fast'} and sail.annotations[0].name == 'todo'


def test_3_only_right_above_a_blank_line_between_parts_them():
    program = parse('/** Lost. */\n\nint function f() : 1\n')
    assert getattr(by_name(program, 'f'), 'doc', None) is None


def test_4_a_plain_block_comment_is_no_doc():
    assert getattr(by_name(parse('/* plain */\nint function f() : 1\n'), 'f'), 'doc', None) is None


def test_5_a_param_naming_no_parameter_a_warning():
    source = '/**\n * @param c no such\n */\nint function f(int a, int b) : a + b\nvoid function main()\n' \
             '    int x = f(1, 2)\n    print("{x}")\n'
    assert "<stdin>:1:1: '@param c' names no parameter of 'f' - its parameters: a, b" in analyzer_warnings(source)


def test_6_check_params_off():
    from src.config.project_config import DocsConfig
    source = '/**\n * @param c no such\n */\nint function f(int a) : a\nvoid function main()\n' \
             '    int x = f(1)\n    print("{x}")\n'
    assert not any('@param' in w for w in analyzer_warnings(source, docs_config=DocsConfig(check_params=False)))


def test_7_a_parameter_left_out_is_fine():
    source = '/**\n * @param a the first\n */\nint function f(int a, int b) : a + b\nvoid function main()\n' \
             '    int x = f(1, 2)\n    print("{x}")\n'
    assert not any('@param' in w for w in analyzer_warnings(source))


def test_8_the_setting_read_from_settings_toml(tmp_path):
    from src.config.project_config import ProjectConfigError, load_project_config
    (tmp_path / 'settings.toml').write_text('[docs]\ncheckParams = false\n', encoding='utf-8')
    (tmp_path / 'p.fusion').write_text('', encoding='utf-8')
    assert load_project_config(str(tmp_path / 'p.fusion')).docs.check_params is False
    (tmp_path / 'settings.toml').write_text('[docs]\ncheckParam = false\n', encoding='utf-8')
    try:
        load_project_config(str(tmp_path / 'p.fusion'))
        assert False, 'an unknown setting is an error'
    except ProjectConfigError as e:
        assert "unknown setting docs.checkParam (known: ['checkParams'])" in str(e)


# --- regions (spec 130 table 3, rows 9-13) ---

def test_9_any_case_and_no_effect_on_the_program():
    plain = parse('int function f() : 1\nclass C\n    int x = 1\n')
    marked = parse('#Region Maths\nint function f() : 1\n#END REGION\n#region classes\nclass C\n'
                   '    #REGION fields\n    int x = 1\n    #endregion\n#End Region\n')
    assert [d.name for d in marked.declarations] == [d.name for d in plain.declarations]


def test_10_nested_and_closed_no_warning():
    assert lexer_warnings('#Region a\n#Region b\nint function f() : 1\n#End Region\n#End Region\n') == []


def test_11_never_closed_a_warning_naming_it():
    assert lexer_warnings('#Region Helpers\nint function f() : 1\n') == \
        ["'#Region Helpers' is never closed - write '#End Region' where it ends"]


def test_12_an_end_with_nothing_open_a_warning():
    assert lexer_warnings('int function f() : 1\n#End Region\n') == \
        ["'#End Region' with no '#Region' open - nothing to close"]


def test_13_line_numbers_kept():
    program = parse('#Region a\n\nint function f() : 1\n#End Region\nint function g() : 2\n')
    assert by_name(program, 'g').location.line == 5


# --- --interface and --docs (rows 14-16) ---

def run_main(tmp_path, source: str, *args):
    (tmp_path / 'prog.fusion').write_text(source, encoding='utf-8')
    return subprocess.run([sys.executable, str(ROOT / 'main.py'), str(tmp_path / 'prog.fusion'), *args],
                          capture_output=True, text=True, cwd=tmp_path)


def test_14_docs_written(tmp_path):
    source = DOCUMENTED + '\n/** WHY: one place for the rule. */\nint function total(int n) : n\n' \
                          '\nvoid function main()\n    int s = add(1, 2)\n    print("{s}")\n'
    ran = run_main(tmp_path, source, '--docs')
    assert ran.returncode == 0, ran.stdout + ran.stderr
    text = (tmp_path / 'prog.docs.md').read_text(encoding='utf-8')
    for part in ('### int function add(int a, int b)', 'Adds two numbers.', '- `a` (int) - the first',
                 'Returns: int - the sum', '```fusion\nint s = add(1, 2)', '### class Ship', 'A ship at sea.',
                 '- `int crew` - How many on board.', '#### property Name: string { get; private set; }',
                 '#### void function sail(int knots)', '- `knots` (int) - how fast', 'Why:\n\none place for the rule.'):
        assert part in text, part
    assert 'function main' not in text and 'get_Name' not in text


def test_15_docs_a_program_that_doesnt_lex(tmp_path):
    ran = run_main(tmp_path, 'void function main()\n    print("{x")\n', '--docs')
    assert ran.returncode == 1 and 'Expected } to close interpolation' in ran.stderr


def test_16_interface_shows_a_modules_doc_comments(tmp_path):
    (tmp_path / 'maths').mkdir()
    (tmp_path / 'maths' / 'ops.fusion').write_text(
        '/**\n * Twice the value.\n * @param n the value\n * @return n times 2\n */\npublic int function twice(int n)'
        ' : n * 2\n', encoding='utf-8')
    ran = run_main(tmp_path, 'import maths\nvoid function main()\n    int x = twice(2)\n    print("{x}")\n',
                   '--interface')
    assert ran.returncode == 0, ran.stdout + ran.stderr
    assert '    // Twice the value.\n    // @param n the value\n    // @return n times 2\n' \
           '    public int function twice(int n)' in ran.stdout
