"""Task 70.3 - [project] name, version, main (SET.019):

    name = "greeter"        the program's file: greeter.exe (else the source file's name)
    version = "1.2.0"       read in the code as Fusion.Settings.version; the program answers --version
    main = "src/app.fusion" `python main.py` with no file builds it
"""
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EXE = '.exe' if sys.platform == 'win32' else ''

APP = '''void function main(string... args)
    print("version {@1}, {@2} argument(s)", Fusion.Settings.version, args.len())
'''


def compile_in(folder, *args):
    return subprocess.run([sys.executable, str(ROOT / 'main.py'), *args], cwd=folder,
                          capture_output=True, text=True, env=dict(os.environ, FUSION_NO_LOG='1'))


def project(tmp_path, settings: str, file: str = 'app.fusion'):
    (tmp_path / file).parent.mkdir(parents=True, exist_ok=True)
    (tmp_path / file).write_text(APP, encoding='utf-8')
    (tmp_path / 'settings.toml').write_text(settings, encoding='utf-8')
    return tmp_path


def run(exe, *args):
    return subprocess.run([str(exe), *args, '--headless'], capture_output=True, text=True)


def test_no_project_settings_keeps_the_file_name_and_no_version(tmp_path):
    folder = project(tmp_path, '')
    assert compile_in(folder, 'app.fusion').returncode == 0
    ran = run(folder / f'app{EXE}', '--version')
    assert ran.stdout.splitlines() == ['version , 1 argument(s)']     # --version is just an argument


def test_name_names_the_program(tmp_path):
    folder = project(tmp_path, '[project]\nname = "greeter"\n')
    result = compile_in(folder, 'app.fusion')
    assert result.returncode == 0, result.stderr
    assert (folder / f'greeter{EXE}').is_file() and not (folder / f'app{EXE}').exists()


def test_version_read_in_code_and_answered(tmp_path):
    folder = project(tmp_path, '[project]\nname = "greeter"\nversion = "1.2.0"\n')
    assert compile_in(folder, 'app.fusion').returncode == 0
    exe = folder / f'greeter{EXE}'
    assert subprocess.run([str(exe), '--version'], capture_output=True, text=True).stdout == 'greeter 1.2.0\n'
    assert run(exe, 'x').stdout.splitlines() == ['version 1.2.0, 1 argument(s)']


def test_version_without_a_name_uses_the_file_name(tmp_path):
    folder = project(tmp_path, '[project]\nversion = "0.9.0"\n')
    assert compile_in(folder, 'app.fusion').returncode == 0
    out = subprocess.run([str(folder / f'app{EXE}'), '--version'], capture_output=True, text=True).stdout
    assert out == 'app 0.9.0\n'


def test_no_file_builds_main(tmp_path):
    folder = project(tmp_path, '[project]\nmain = "src/app.fusion"\nversion = "2.0.0"\n', 'src/app.fusion')
    result = compile_in(folder)
    assert result.returncode == 0, result.stderr
    assert (folder / 'src' / f'app{EXE}').is_file()


def test_no_file_with_flags_still_builds_main(tmp_path):
    folder = project(tmp_path, '[project]\nmain = "app.fusion"\n')
    result = compile_in(folder, '--errors', 'text')
    assert result.returncode == 0, result.stderr


def test_a_missing_main_file_is_an_error(tmp_path):
    folder = project(tmp_path, '[project]\nmain = "src/nothere.fusion"\n')
    result = compile_in(folder)
    assert result.returncode == 1
    assert "settings.toml: error: project.main names 'src/nothere.fusion' - no such file" in result.stderr


def test_no_file_and_no_main_shows_the_usage(tmp_path):
    folder = project(tmp_path, '')
    result = compile_in(folder)
    assert result.returncode == 1 and 'Usage:' in result.stderr


def test_bad_values_are_errors(tmp_path):
    folder = project(tmp_path, '[project]\nname = "my/app"\n')
    assert 'names the program\'s file' in compile_in(folder, 'app.fusion').stderr
    folder = project(tmp_path, '[project]\nversion = 3\n')
    assert 'project.version must be text' in compile_in(folder, 'app.fusion').stderr


def test_the_version_has_a_library_s_form(tmp_path):
    # 72.13h (Q.222 A, D.363): at least major.minor.patch, as a library's
    folder = project(tmp_path, '[project]\nversion = "1.0"\n')
    err = compile_in(folder, 'app.fusion').stderr
    assert "project.version '1.0' - at least major.minor.patch" in err and 'fix: version = "1.0.0"' in err
    folder = project(tmp_path, '[project]\nversion = "beta"\n')
    err = compile_in(folder, 'app.fusion').stderr
    assert 'at least major.minor.patch' in err and 'fix:' not in err
    folder = project(tmp_path, '[project]\nversion = "2.0.1.0-beta"\n')
    assert compile_in(folder, 'app.fusion').returncode == 0
