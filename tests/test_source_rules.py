"""Task 70.6-70.8 - how the source is written ([source] settings):

    strictTypes = true      let / var an error, the fix naming the type (D.249)
    maxChainOnLine = 3      a warning for more chained calls on one line (D.250); 0 - off, the default
    minNameLength = 3       in strict mode a shorter variable or parameter name an error (SYN.038)
"""
import os
import subprocess
import sys
from pathlib import Path
from tools.system_names import built_program

ROOT = Path(__file__).resolve().parent.parent


def build(tmp_path, source: str, settings: str = ''):
    (tmp_path / 'prog.fusion').write_text(source, encoding='utf-8')
    (tmp_path / 'settings.toml').write_text(settings, encoding='utf-8')
    return subprocess.run([sys.executable, str(ROOT / 'main.py'), 'prog.fusion'], cwd=tmp_path,
                          capture_output=True, text=True, env=dict(os.environ, FUSION_NO_LOG='1'))


def shown(result, severity: str) -> list:
    return [line for line in result.stderr.splitlines() if f': {severity}: ' in line]


# ---------------------------------------------------------------- 70.7 strictTypes

LET_VAR = '''void function main()
    let name = "Ann"
    var count = 0
    count = count + 1
    print("{name} {count}")
'''


def test_strict_types_off_by_default(tmp_path):
    assert build(tmp_path, LET_VAR).returncode == 0


def test_strict_types_makes_let_and_var_errors(tmp_path):
    result = build(tmp_path, LET_VAR, '[source]\nstrictTypes = true\n')
    assert result.returncode == 1
    assert shown(result, 'error') == [
        "prog.fusion:2:9: error: 'let name' - every type is written in this project ([source] strictTypes)",
        "prog.fusion:3:9: error: 'var count' - every type is written in this project ([source] strictTypes)"]
    assert 'fix: write the type: string name = ...' in result.stderr
    assert 'fix: write the type: int count = ...' in result.stderr


def test_strict_types_leaves_written_types_and_loops_alone(tmp_path):
    result = build(tmp_path, '''int function grow(let int start, var int step)
    step = step * 2
    return start + step

void function main()
    int total = 0
    for item in [1, 2, 3]
        total = total + grow(item, 1)
    print("{total}")
''', '[source]\nstrictTypes = true\n')
    assert result.returncode == 0, result.stderr


# ---------------------------------------------------------------- 70.8 maxChainOnLine

CHAINS = '''void function main()
    string text = "  Ann Lee  "
    string one = text.trim().toUpper().toLower().trim()
    string two = (text.trim().toUpper()
        .toLower().trim())
    print("{one} {two}")
'''


def test_chains_never_warned_by_default(tmp_path):
    result = build(tmp_path, CHAINS)
    assert result.returncode == 0 and shown(result, 'warning') == []


def test_a_long_chain_on_one_line_is_a_warning(tmp_path):
    result = build(tmp_path, CHAINS, '[source]\nmaxChainOnLine = 3\n')
    assert result.returncode == 0, result.stderr
    assert shown(result, 'warning') == [
        'prog.fusion:3:18: warning: 4 calls chained on one line - more than [source] maxChainOnLine (3)']


def test_a_chain_over_lines_counts_each_line(tmp_path):
    result = build(tmp_path, CHAINS, '[source]\nmaxChainOnLine = 2\n')
    assert [w.split(': warning: ')[0] for w in shown(result, 'warning')] == ['prog.fusion:3:18']


def test_a_long_chain_in_strict_mode_is_an_error(tmp_path):
    result = build(tmp_path, CHAINS, '[source]\nmaxChainOnLine = 3\n\n[safety]\nmode = "strict"\n')
    assert result.returncode == 1
    assert 'errors in strict mode' in result.stderr


# ---------------------------------------------------------------- Q.138 A - a line starting with '.'

LEADING_DOTS = '''class Box
    public string label = "box"

    public Box function wrap()
        Box outer = Box()
        outer.label = "[" + this.label + "]"
        return outer

void function main()
    string text = "  ann lee  "
    string name = text.trim()
        .toUpper()
        .replace("ANN", "Ann")
    Box box = Box().wrap()
    string label = box
        ?.label ?? "none"
    print(name)
    print(label)
'''


def test_a_line_starting_with_a_dot_continues_the_chain(tmp_path):
    result = build(tmp_path, LEADING_DOTS)
    assert result.returncode == 0, result.stdout + result.stderr
    ran = subprocess.run([str(built_program(tmp_path / 'prog'))], capture_output=True, text=True)
    assert ran.stdout.splitlines() == ['Ann LEE', '[box]']


def test_each_continued_line_counts_apart(tmp_path):
    result = build(tmp_path, LEADING_DOTS, '[source]\nmaxChainOnLine = 1\n')
    assert result.returncode == 0, result.stderr
    assert shown(result, 'warning') == []


def test_only_a_name_after_the_dot_continues(tmp_path):
    from src.lexer.lexer import Lexer
    lexer = Lexer('x\n  .name\ny\n...z\n')
    assert lexer.continues_chain(2) and not lexer.continues_chain(12)
    assert not Lexer('x\n..y\n').continues_chain(2)


# ---------------------------------------------------------------- 70.6 minNameLength

NAMES = '''const int KB = 1024

int function add(int a, int count)
    return a + count

void function main()
    int n = 2
    int total = add(n, KB)
    for i in [1, 2]
        total = total + i
    List<int> numbers = [1, 2]
    List<int> doubled = numbers.filter((int x) : x > 1)
    int _ = 0
    print("{total} {@1}", doubled.len())
'''


def test_short_names_allowed_outside_strict_mode(tmp_path):
    assert build(tmp_path, NAMES).returncode == 0


def test_short_names_are_errors_in_strict_mode(tmp_path):
    result = build(tmp_path, NAMES, '[safety]\nmode = "strict"\n')
    assert result.returncode == 1
    assert shown(result, 'error') == [
        "prog.fusion:3:18: error: The parameter name 'a' is shorter than 3 characters ([source] minNameLength, strict mode)",
        "prog.fusion:7:9: error: The variable name 'n' is shorter than 3 characters ([source] minNameLength, strict mode)"]


def test_min_name_length_set_or_off(tmp_path):
    longer = build(tmp_path, NAMES.replace('int total', 'int total'), '[safety]\nmode = "strict"\n\n[source]\nminNameLength = 6\n')
    assert "'total' is shorter than 6" in longer.stderr
    off = build(tmp_path, NAMES, '[safety]\nmode = "strict"\n\n[source]\nminNameLength = 0\n')
    assert off.returncode == 0, off.stderr


def test_the_settings_must_be_whole_numbers(tmp_path):
    result = build(tmp_path, NAMES, '[source]\nmaxChainOnLine = -1\n')
    assert result.returncode != 0
    assert 'source.maxChainOnLine must be a whole number - 0 for off' in result.stdout + result.stderr
