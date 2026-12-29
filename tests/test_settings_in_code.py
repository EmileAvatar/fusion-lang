"""Task 61.4 - settings read in the code: `Fusion.Settings.name` (D.232).

    int limit = Fusion.Settings.maxIterations          // the name alone when one section has it
    if Fusion.Settings.safety.mode == "fast"           // section.name - decided while compiling
        print("built for speed")                        // the other branch is not built

The compiler's settings - the settings file, a `Fusion.Settings { }` block or the default - fixed when the
program is built (inside the exe), read only. An app's own settings are its own code's job.
"""
import os
import subprocess
import sys

import pytest

import src.semantic.settings_in_code as settings_in_code
from src.config.settings_files import TemplateSetting
from tests.test_end_to_end import compile_and_run
from tests.test_structs import errors_of, main
from tools.system_names import built_program


def run(body: str, data: dict = None) -> list:
    code, out, err = compile_and_run(main(body), analyzer_options={'settings_data': data or {}})
    assert code == 0, out + err
    return [line for line in out.strip().splitlines() if not line.startswith('[freed')]


def build(tmp_path, source: str, settings: str = '') -> tuple:
    """Build through main.py; (output, the C)."""
    if settings:
        (tmp_path / 'settings.toml').write_text(settings, encoding='utf-8')
    (tmp_path / 'main.fusion').write_text(source, encoding='utf-8')
    repo = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    built = subprocess.run([sys.executable, os.path.join(repo, 'main.py'), str(tmp_path / 'main.fusion')],
                           capture_output=True, text=True, encoding='utf-8')
    assert built.returncode == 0, built.stdout + built.stderr
    ran = subprocess.run([str(built_program(tmp_path / 'main'))], capture_output=True, text=True, encoding='utf-8')
    return ran.stdout, (tmp_path / 'main.c').read_text(encoding='utf-8')


# ---- each type, from the default, the file and the block ----

def test_the_defaults_of_each_type():
    assert run('int limit = Fusion.Settings.maxIterations\nlong loops = Fusion.Settings.loopLimit\n'
               'string mode = Fusion.Settings.safety.mode\nbool wait = Fusion.Settings.waitAtExit\n'
               'print("{limit} {loops} {mode} {wait}")') == ['0 1000000 safe false']


def test_a_value_from_the_settings():
    assert run('int limit = Fusion.Settings.maxIterations\nprint("{limit}")', {'safety': {'maxIterations': 70}}) \
        == ['70']


def test_from_the_settings_file(tmp_path):
    out, _ = build(tmp_path, main('int t = Fusion.Settings.tabWidth\nprint("{t}")'), '[indentation]\ntabWidth = 8\n')
    assert out == '8\n'


def test_from_a_settings_block(tmp_path):
    source = 'Fusion.Settings {\n    maxIterations = 500\n}\n\n' + main(
        'int limit = Fusion.Settings.maxIterations\nprint("{limit}")')
    out, _ = build(tmp_path, source)
    assert out == '500\n'


def test_an_if_on_a_setting_builds_only_its_branch(tmp_path):
    out, c = build(tmp_path, main('if Fusion.Settings.safety.mode == "fast"\n    print("fast build")\n'
                                  'else\n    print("not fast")'), '[safety]\nmode = "strict"\n')
    assert out == 'not fast\n'
    assert 'fast build' not in c


def test_and_or_not_of_settings():
    assert run('if not Fusion.Settings.waitAtExit and Fusion.Settings.maxIterations == 0\n    print("yes")\n'
               'else\n    print("no")') == ['yes']


# ---- errors ----

@pytest.mark.parametrize('body, message', [
    ('int x = Fusion.Settings.nothingLikeThis', "Fusion.Settings.nothingLikeThis: no such setting"),
    ('int x = Fusion.Settings.nowhere.maxIterations', "Fusion.Settings.nowhere.maxIterations: no settings section "
                                                       "'nowhere'"),
    ('Fusion.Settings.maxIterations = 5', "Fusion.Settings is read only - it says how the app is built"),
    ('string x = Fusion.Settings.maxIterations', "Cannot assign int to variable of type string"),
])
def test_errors(body, message):
    assert message in errors_of(main(body))


def test_a_name_in_two_sections_needs_its_section(monkeypatch):
    sections = {'a': '', 'b': ''}
    settings = [TemplateSetting(section=s, name='size', type='int', default=1, description='', values=[],
                                reserved=[], minimum=None) for s in ('a', 'b')]
    monkeypatch.setattr(settings_in_code, '_TEMPLATE', (sections, settings))
    assert "'size' is in [a] and [b] - write Fusion.Settings.a.size or Fusion.Settings.b.size" in errors_of(
        main('int x = Fusion.Settings.size'))
