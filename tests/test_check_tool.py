"""Tests for check.py's own tools (Task 22.8+)."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import check  # noqa: E402

E_ACUTE = chr(0xE9)
EMOJI = chr(0x1F600)


def fix(tmp_path, name, text):
    path = tmp_path / name
    path.write_text(text, encoding='utf-8', newline='')
    fixed, manual = check.fix_ascii_files([path])
    return path.read_text(encoding='utf-8'), fixed, manual


# ---------------------------------------------------------------- 22.8 --fix-ascii

def test_python_string_and_comment_are_escaped(tmp_path):
    text = f"# caf{E_ACUTE}\nname = 'caf{E_ACUTE}'\n"
    new, fixed, manual = fix(tmp_path, 'a.py', text)
    assert new == "# caf\\u00e9\nname = 'caf\\u00e9'\n"
    assert new.isascii() and fixed and not manual


def test_python_character_above_ffff_uses_long_escape(tmp_path):
    new, fixed, _ = fix(tmp_path, 'a.py', f"face = '{EMOJI}'\n")
    assert new == "face = '\\U0001f600'\n" and fixed


def test_python_raw_string_is_left_for_a_manual_fix(tmp_path):
    text = f"name = r'caf{E_ACUTE}'\n"
    new, fixed, manual = fix(tmp_path, 'a.py', text)
    assert new == text and not fixed
    assert 'line(s) 1' in manual[0]


def test_python_identifier_is_left_for_a_manual_fix(tmp_path):
    text = f"caf{E_ACUTE} = 1\n"
    new, _, manual = fix(tmp_path, 'a.py', text)
    assert new == text and manual


def test_fusion_string_char_and_comment_are_escaped(tmp_path):
    text = (f'// caf{E_ACUTE}\nvoid function main()\n'
            f'    print("caf{E_ACUTE}")\n    char c = \'{E_ACUTE}\'\n')
    new, fixed, manual = fix(tmp_path, 'a.fusion', text)
    assert new.isascii() and fixed and not manual
    assert 'print("caf\\u00e9")' in new and "'\\u00e9'" in new


def test_fusion_character_above_ffff_is_left_for_a_manual_fix(tmp_path):
    # Fusion's \u takes exactly four hex digits
    text = f'void function main()\n    print("{EMOJI}")\n'
    new, fixed, manual = fix(tmp_path, 'a.fusion', text)
    assert new == text and not fixed and 'line(s) 2' in manual[0]


def test_ascii_file_is_untouched(tmp_path):
    new, fixed, manual = fix(tmp_path, 'a.py', "x = 1\n")
    assert new == "x = 1\n" and not fixed and not manual


# ---------------------------------------------------------------- 22.9 --ship, 22.10 --example

def test_ship_without_a_message_shows_usage_and_runs_nothing(capsys):
    assert check.main(['--ship']) == 2
    assert check.main(['--ship', '--claude']) == 2
    assert 'usage' in capsys.readouterr().out


def test_find_example_finds_files_and_projects():
    assert check.find_example('hello_world').name == 'hello_world.fusion'
    assert check.find_example('wordcount').parts[-2:] == ('wordcount', 'main.fusion')
    assert check.find_example('no_such_example') is None


def test_unknown_example_lists_the_examples(capsys):
    assert check.main(['--example', 'no_such_example']) == 1
    assert 'wordcount' in capsys.readouterr().out


# ---------------------------------------------------------------- 22.11 tools/patch.py

sys.path.insert(0, str(ROOT / 'tools'))
import patch  # noqa: E402


def test_patch_applies_edits_in_order(tmp_path):
    a = tmp_path / 'a.txt'
    a.write_text('one two\n', encoding='utf-8')
    assert patch.apply_edits([(str(a), 'one', '1'), (str(a), '1 two', '1 2'),
                              (str(a), '', 'three\n')]) == []
    assert a.read_text(encoding='utf-8') == '1 2\nthree\n'


def test_patch_writes_nothing_when_one_edit_fails(tmp_path):
    a, b = tmp_path / 'a.txt', tmp_path / 'b.txt'
    a.write_text('x\n', encoding='utf-8')
    b.write_text('y y\n', encoding='utf-8')
    problems = patch.apply_edits([(str(a), 'x', 'X'), (str(b), 'y', 'Y'),
                                  (str(b), 'zzz', 'Z'), (str(tmp_path / 'c'), 'q', 'Q')])
    assert len(problems) == 3
    assert 'found 2 times' in problems[0] and 'found 0 times' in problems[1]
    assert 'no such file' in problems[2]
    assert a.read_text(encoding='utf-8') == 'x\n'


def test_patch_command_reads_an_edits_file(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    (tmp_path / 'a.txt').write_text('old\n', encoding='utf-8')
    (tmp_path / 'edits.py').write_text("EDITS = [('a.txt', 'old', 'new')]\n", encoding='utf-8')
    assert patch.main(['edits.py']) == 0
    assert (tmp_path / 'a.txt').read_text(encoding='utf-8') == 'new\n'
    assert '1 edit(s) applied' in capsys.readouterr().out


# ---- files/Builtins.md (Task 28.1.4)

def test_builtins_doc_lists_every_function_once():
    from tools.builtins_doc import render
    from src.semantic import SemanticAnalyzer
    text, problems = render()
    assert problems == []
    names = [n for n, s in SemanticAnalyzer().symbol_table.current_scope.symbols.items()
             if s.symbol_type == 'function']
    for name in names:
        assert text.count(f'| `{name}(') == 1, name
    assert '| Other' not in text and '#### Other' not in text   # every function has a topic


def test_builtins_doc_escapes_bars_inside_table_cells():
    from tools.builtins_doc import render
    text, _ = render()
    assert '`toHex(int \\| string, int = 0)`' in text


def test_builtins_check_passes_on_the_committed_file():
    ok, _, detail = check.check_builtins()
    assert ok, detail


# ---------------------------------------------------------------- the ebnf check (2026-11-25)

def test_the_ebnf_names_every_keyword_and_reserved_word():
    assert check.ebnf_problems((ROOT / 'files' / 'fusion.ebnf').read_text(encoding='utf-8')) == []


def test_the_ebnf_check_finds_a_missing_word_and_non_ascii():
    text = (ROOT / 'files' / 'fusion.ebnf').read_text(encoding='utf-8')
    problems = check.ebnf_problems(text.replace('"while"', '"loop_word"').replace(' while ', ' ').replace('while', 'w')
                                   + '\n' + EMOJI)
    assert "'while' (a keyword) is not in files/fusion.ebnf" in problems
    assert any('non-ASCII' in p for p in problems)


# ---------------------------------------------------------------- the grammar's page (2026-11-25)

def _ebnf_html():
    import importlib.util
    spec = importlib.util.spec_from_file_location('ebnf_html', ROOT / 'tools' / 'ebnf_html.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_the_grammar_page_is_up_to_date_and_ascii():
    module = _ebnf_html()
    page = module.build_page(module.EBNF.read_text(encoding='utf-8'))
    assert module.PAGE.read_text(encoding='utf-8') == page
    assert all(ord(c) < 128 for c in page)


def test_the_grammar_page_statuses_and_links():
    module = _ebnf_html()
    text = ('(* ========== Types ========== *)\n\n(* Task 47.1: long *)\nprimitive_type = "long" ;\n\n'
            '(* ===================================================================== *)\n'
            '(* PLANNED - designed, not built *)\n'
            '(* ===================================================================== *)\n\n'
            '(* Task 47.7 (D.179): wide numbers *)\nwide = "int128" ;\n\n'
            '(* Task 48.5, POSTPONED (D.106): shared *)\nshared = "shared" ;\n\n'
            '(* An endless loop *)\nloop_statement = "loop" ;\n')
    page = module.build_page(text)
    assert '<a class="task" href="../../../task/featuresArchive.md">47.1</a>\n<span class="status built">built</span>' in page
    assert '47.7</a>\n<span class="status planned">planned</span>' in page
    assert '<span class="status planned">postponed</span>' in page
    assert '<span class="task">-</span>\n<span class="status notbuilt">not built</span>' in page
    assert '<span class="rule">loop_statement</span>' in page and 'href="#top">top</a>' in page
