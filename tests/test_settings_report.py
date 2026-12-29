"""Task 31.7 - `--settings` and `--diff` (D.322, SET.030): every setting in force and where it came from, or only
those changed from their default - no build. The truth table is files/taskSummary2.md's 31.7 plan (archived in
task/taskSummaryArchive.md), one test a row."""
import json
import subprocess
import sys
from pathlib import Path
from tools.system_names import built_program

ROOT = Path(__file__).resolve().parent.parent

PROGRAM = 'void function main()\n    print("hi")\n'


def report(tmp_path, *options, files=None, program=PROGRAM, name='prog.fusion'):
    for file, text in (files or {}).items():
        (tmp_path / file).write_text(text, encoding='utf-8')
    args = [sys.executable, str(ROOT / 'main.py')]
    if name:
        (tmp_path / name).write_text(program, encoding='utf-8')
        args.append(str(tmp_path / name))
    ran = subprocess.run(args + list(options), capture_output=True, text=True, cwd=tmp_path)
    return ran


def line_of(out: str, setting: str) -> str:
    return next(line for line in out.splitlines() if line.strip().startswith(setting + ' = '))


def test_1_no_settings_file(tmp_path):
    ran = report(tmp_path, '--settings')
    assert ran.returncode == 0, ran.stderr
    assert 'no settings file, every default' in ran.stdout
    assert line_of(ran.stdout, 'mode').split()[-1] == 'default'
    assert '[libraries]' not in ran.stdout
    assert not built_program(tmp_path / 'prog').exists() and not list(tmp_path.glob('*.c'))   # no build
    diff = report(tmp_path, '--diff')
    assert diff.stdout.splitlines()[1] == 'every setting is at its default'


def test_2_settings_toml_sets_one(tmp_path):
    files = {'settings.toml': '[safety]\nmode = "strict"\n'}
    ran = report(tmp_path, '--settings', files=files)
    assert 'from settings.toml' in ran.stdout.splitlines()[0]
    assert line_of(ran.stdout, 'mode').split()[-1] == 'settings.toml'
    assert line_of(ran.stdout, 'loopLimit').split()[-1] == 'default'
    diff = report(tmp_path, '--diff', files=files)
    assert diff.stdout.splitlines() == [
        'Settings changed from their default for prog.fusion - from settings.toml',
        '[safety]', '  mode = "strict"    (default "safe")']


def test_3_a_settings_block(tmp_path):
    program = 'Fusion.Settings {\n    maxIterations = 50\n}\n\n' + PROGRAM
    ran = report(tmp_path, '--settings', program=program)
    assert 'from Fusion.Settings in prog.fusion' in ran.stdout.splitlines()[0]
    assert line_of(ran.stdout, 'maxIterations').endswith('Fusion.Settings in prog.fusion')
    diff = report(tmp_path, '--diff', program=program)
    assert '(default 0)' in line_of(diff.stdout, 'maxIterations')


def test_4_written_equal_to_its_default(tmp_path):
    files = {'settings.toml': '[safety]\nmode = "safe"\nloopLimit = 5\n'}
    ran = report(tmp_path, '--settings', files=files)
    assert line_of(ran.stdout, 'mode').split()[-1] == 'settings.toml'    # named where it was written
    diff = report(tmp_path, '--diff', files=files)
    assert 'mode =' not in diff.stdout and 'loopLimit = 5' in diff.stdout


def test_5_other_formats(tmp_path):
    for folder, file, text in (('json', 'settings.json', json.dumps({'safety': {'mode': 'strict'}})),
                               ('yaml', 'settings.yaml', 'safety:\n  mode: strict\n')):
        (tmp_path / folder).mkdir()
        ran = report(tmp_path / folder, '--settings', files={file: text})
        assert ran.returncode == 0, ran.stderr
        assert line_of(ran.stdout, 'mode').split()[-1] == file
        diff = report(tmp_path / folder, '--diff', files={file: text})
        assert '(default "safe")' in line_of(diff.stdout, 'mode')


def test_6_libraries(tmp_path):
    (tmp_path / 'vendor').mkdir()
    files = {'settings.toml': '[libraries]\nAcme = "vendor"\n'}
    ran = report(tmp_path, '--settings', files=files)
    assert line_of(ran.stdout, 'Acme').split()[-1] == 'settings.toml'
    diff = report(tmp_path, '--diff', files=files)
    assert '[libraries]' in diff.stdout and '(no default)' in line_of(diff.stdout, 'Acme')


def test_7_an_old_name(tmp_path):
    files = {'settings.toml': '[indentation]\ntab_width = 8\n'}
    diff = report(tmp_path, '--diff', files=files)
    assert '  tabWidth = 8' in diff.stdout and 'tab_width' not in diff.stdout


def test_8_a_bad_value(tmp_path):
    files = {'settings.toml': '[safety]\nmode = "fastest"\n'}
    for option in ('--settings', '--diff'):
        ran = report(tmp_path, option, files=files)
        assert ran.returncode == 1 and 'safety.mode must be one of' in ran.stderr


def test_9_a_choice_in_another_case(tmp_path):
    files = {'settings.toml': '[safety]\nmode = "Safe"\n'}
    diff = report(tmp_path, '--diff', files=files)
    assert diff.stdout.splitlines()[1] == 'every setting is at its default'


def test_10_project_main(tmp_path):
    (tmp_path / 'app.fusion').write_text(PROGRAM, encoding='utf-8')
    files = {'settings.toml': '[project]\nmain = "app.fusion"\n'}
    ran = report(tmp_path, '--diff', files=files, name=None)
    assert ran.returncode == 0, ran.stderr
    assert ran.stdout.splitlines()[0] == 'Settings changed from their default for app.fusion - from settings.toml'
    assert 'main = "app.fusion"' in ran.stdout
