"""Task 67.2 - errors for people, tools and AI agents (SET.009): every error and warning in one form,

    shop.fusion:2:9: error: Cannot assign string to variable of type int
        fix: convert the value - toInt(x) - or declare the variable as string

and `--errors json`: the same as JSON Lines on stdout. A fix from the error itself (an unknown name's closest match)
or from the table of common messages; a message that already says how to fix it gets no second hint. Only the first
error at a place is shown (two passes finding the same one, or a follow-on), in line order.
"""
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

from src.lexer.token import SourceLocation
from src.semantic.errors import SemanticError
from src.utils.diagnostics import Diagnostic, Reporter, fix_for, from_error, spelling_fix
from src.utils.errors import LexerError

ROOT = Path(__file__).resolve().parent.parent


def at(line, column=1, file='shop.fusion'):
    return SourceLocation(file, line, column)


# ---------------------------------------------------------------- the hints

@pytest.mark.parametrize('message, fix', [
    ("Cannot assign string to variable of type int", "convert the value - toInt(x) - or declare the variable as string"),
    ("Undefined variable: 'total'", "declare 'total' before it is used - e.g. int total = 0 - or check the spelling"),
    ("Undefined function: 'sum'", "write the function, import the module that has it, or check the spelling"),
    ("Function 'area' must return int on all code paths", "add a return at the end of 'area', or in every branch"),
    ("Cannot assign to constant: 'MAX'",
     "a const never changes - declare 'MAX' with its type instead of const, or use a new name"),
    ("Argument 1 to 'print': expected string, got int",
     "pass a string - convert the value, or check which argument goes where"),
    ("Something nobody has a hint for", None),
])
def test_the_common_hints(message, fix):
    assert fix_for(message) == fix


def test_did_you_mean():
    assert spelling_fix('cout', ['count', 'total', 'main']) == "did you mean 'count'?"
    assert spelling_fix('totl', ['total', 'totals']) == "did you mean 'total' or 'totals'?"
    assert spelling_fix('zzz', ['count', 'total']) is None


def test_a_message_with_its_own_fix_gets_no_second():
    error = SemanticError("'cart' was moved to save on line 4 - use byVal cart to pass a copy", at(6))
    assert from_error(error, 'semantic').fix is None


def test_a_check_s_own_fix_comes_first():
    error = SemanticError("Undefined variable: 'cout'", at(3, 12), fix="did you mean 'count'?")
    assert from_error(error, 'semantic').fix == "did you mean 'count'?"


# ---------------------------------------------------------------- the form

def test_the_text_form():
    d = Diagnostic('error', "Cannot assign string to variable of type int", 'shop.fusion', 2, 9, 'semantic',
                   "convert the value")
    assert d.text() == ("shop.fusion:2:9: error: Cannot assign string to variable of type int\n"
                        "    fix: convert the value")
    assert Diagnostic('warning', 'unused', 'a.fusion', 1, 1).text() == 'a.fusion:1:1: warning: unused'
    assert Diagnostic('error', 'GCC not found', 'a.c').text() == 'a.c: error: GCC not found'


def test_the_json_form():
    d = Diagnostic('error', 'bad', 'shop.fusion', 2, 9, 'parser', 'fix it')
    assert json.loads(d.json()) == {'severity': 'error', 'message': 'bad', 'file': 'shop.fusion', 'line': 2,
                                    'column': 9, 'stage': 'parser', 'fix': 'fix it'}


def test_from_each_kind_of_error():
    lexer = from_error(LexerError('Unterminated string literal', at(4, 5)), 'lexer')
    assert (lexer.file, lexer.line, lexer.column, lexer.message) == ('shop.fusion', 4, 5, 'Unterminated string literal')
    settings = from_error(ValueError('settings.toml: errors.stackTraces must be true or false, got "yes"'), 'settings')
    assert settings.file == 'settings.toml' and settings.message.startswith('errors.stackTraces')
    plain = from_error('a warning without a place', 'settings', 'warning')
    assert plain.text() == 'warning: a warning without a place'


def test_first_error_at_a_place_and_line_order(capsys):
    report = Reporter()
    report.errors([SemanticError("Undefined variable: 'x'", at(3, 12)),
                   SemanticError("Cannot assign string to variable of type int", at(2, 9)),
                   SemanticError("Undefined variable: 'x'", at(3, 12)),                 # the second pass
                   SemanticError("Left operand of '+' must be numeric, got void", at(3, 12))], 'semantic')
    report.summary()
    err = capsys.readouterr().err
    assert err.index(':2:9:') < err.index(':3:12:')
    assert err.count(':3:12:') == 1
    assert '2 error(s) found' in err


# ---------------------------------------------------------------- main.py, every stage

def compile_source(tmp_path, source: str, *options, settings: str = None):
    path = tmp_path / 'prog.fusion'
    path.write_text(source, encoding='utf-8')
    if settings is not None:
        (tmp_path / 'settings.toml').write_text(settings, encoding='utf-8')
    return subprocess.run([sys.executable, str(ROOT / 'main.py'), 'prog.fusion', *options], cwd=tmp_path,
                          capture_output=True, text=True, env=dict(os.environ, FUSION_NO_LOG='1'))


TWO_ERRORS = 'int function total(int count) {\n    int x = "a"\n    return cout + 1\n}\n\nvoid function main() {\n}\n'


def test_semantic_errors_in_one_form(tmp_path):
    result = compile_source(tmp_path, TWO_ERRORS)
    assert result.returncode == 1
    assert ("prog.fusion:2:9: error: Cannot assign string to variable of type int\n"
            "    fix: convert the value - toInt(x) - or declare the variable as string\n"
            "prog.fusion:3:12: error: Undefined variable: 'cout'\n"
            "    fix: did you mean 'count'?\n") in result.stderr
    assert 'got void' not in result.stderr                    # the follow-on error left out
    assert '2 error(s) found' in result.stderr


def test_json_lines_on_stdout(tmp_path):
    result = compile_source(tmp_path, TWO_ERRORS, '--errors', 'json')
    assert result.returncode == 1
    found = [json.loads(line) for line in result.stdout.splitlines()]
    assert [(d['line'], d['column'], d['severity'], d['stage']) for d in found] == [
        (2, 9, 'error', 'semantic'), (3, 12, 'error', 'semantic')]
    assert found[1]['fix'] == "did you mean 'count'?"
    assert 'error(s) found' not in result.stderr              # JSON readers count the lines


def test_a_parser_error(tmp_path):
    result = compile_source(tmp_path, 'void function main() {\n    int a = 1, b = 2\n}\n', '--errors', 'json')
    (d,) = [json.loads(line) for line in result.stdout.splitlines()]
    assert (d['line'], d['stage']) == (2, 'parser') and d['message'].startswith('Expected the end of the line')


def test_a_lexer_error(tmp_path):
    result = compile_source(tmp_path, 'void function main() {\n    print("{x")\n}\n')
    assert result.returncode == 1
    assert 'prog.fusion:2:' in result.stderr and ': error: ' in result.stderr


def test_a_settings_error(tmp_path):
    result = compile_source(tmp_path, 'void function main() {\n}\n', '--errors', 'json',
                            settings='[errors]\nstackTraces = "yes"\n')
    (d,) = [json.loads(line) for line in result.stdout.splitlines()]
    assert d['stage'] == 'settings' and d['file'].endswith('settings.toml')
    assert 'stackTraces must be true or false' in d['message']


def test_a_warning_in_json(tmp_path):
    result = compile_source(tmp_path, 'void function main()\n  \tprint("hi")\nEnd function\n', '--errors', 'json')
    assert result.returncode == 0
    (d,) = [json.loads(line) for line in result.stdout.splitlines()]
    assert (d['severity'], d['stage'], d['line']) == ('warning', 'lexer', 2)


def test_nothing_on_stdout_when_it_compiles(tmp_path):
    result = compile_source(tmp_path, 'void function main() {\n    print("hi")\n}\n', '--errors', 'json')
    assert result.returncode == 0 and result.stdout == ''
    assert 'Compilation successful' in result.stderr


def test_an_unknown_errors_mode(tmp_path):
    result = compile_source(tmp_path, 'void function main() {\n}\n', '--errors', 'xml')
    assert result.returncode == 1 and 'Usage: --errors json' in result.stderr
