"""Tests for Task 72.13 - versions (D.361-D.365).

A library states its version on its module line (`module Tax version "1.4.2"`) and / or in a package.toml beside
its code - both written must agree; the form is at least major.minor.patch, then anything after (D.363). The build
may name the version it uses in settings.toml's `[libraries]` - another one is a compile error. The built-in
`interface Version { string function getVersion() }`: `Tax.Version` is a library's, `Version` alone the program's own
(`[project] version`), "" when none is stated; Fusion adds no ordering - the developer's own code checks. `--version`
prints the program's version, and each library's with `[project] versionLibraries = true` (D.365). The truth table is
spec 150's "Versions"; null both ways (Rule 4b).
"""

import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EXE = '.exe' if sys.platform == 'win32' else ''

MAIN = ('import Tax\n\n'
        'void function main()\n'
        '    string v = Tax.Version.getVersion()\n'
        '    string own = Version.getVersion()\n'
        '    print("[{v}] [{own}]")\n')
TAX = 'public int function rate(int income)\n    return income / 5\n'


def project(tmp_path, *, line=None, package=None, settings='', main=MAIN, tax_extra=''):
    """A program and a library Tax in libs/Tax (found through [libraries])."""
    lib = tmp_path / 'libs' / 'Tax'
    lib.mkdir(parents=True, exist_ok=True)
    head = f'module Tax version "{line}"\n\n' if line is not None else ''
    (lib / 'Tax.fusion').write_text(head + TAX + tax_extra, encoding='utf-8')
    if package is not None:
        (lib / 'package.toml').write_text(package, encoding='utf-8')
    if '[libraries]' not in settings:
        settings += '\n[libraries]\nTax = "libs/Tax"\n'
    (tmp_path / 'settings.toml').write_text(settings, encoding='utf-8')
    (tmp_path / 'main.fusion').write_text(main, encoding='utf-8')
    return tmp_path


def build(folder):
    return subprocess.run([sys.executable, str(ROOT / 'main.py'), 'main.fusion'], cwd=folder, capture_output=True,
                          text=True, env=dict(os.environ, FUSION_NO_LOG='1'))


def built_name(folder):
    names = [p for p in folder.iterdir() if p.suffix == EXE and EXE] or \
        [p for p in folder.iterdir() if p.is_file() and os.access(p, os.X_OK) and not p.suffix]
    return names[0]


def run(folder, *args):
    result = build(folder)
    assert result.returncode == 0, result.stderr
    ran = subprocess.run([str(built_name(folder)), *args, '--headless'], capture_output=True, text=True)
    return ran.stdout.splitlines()


def errors(folder) -> str:
    result = build(folder)
    assert result.returncode != 0, result.stdout
    return result.stderr


def package(version: str) -> str:
    return f'[package]\nname = "Tax"\nversion = "{version}"\n'


def test_row_1_the_module_line(tmp_path):
    assert run(project(tmp_path, line='1.4.2')) == ['[1.4.2] []']


def test_row_2_package_toml(tmp_path):
    assert run(project(tmp_path, package=package('1.4.2.0'))) == ['[1.4.2.0] []']


def test_row_3_both_written_agree_or_not(tmp_path):
    assert run(project(tmp_path, line='2.0.0', package=package('2.0.0'))) == ['[2.0.0] []']
    message = errors(project(tmp_path, line='2.0.0', package=package('2.1.0')))
    assert "Module 'Tax' states two versions" in message and 'libs/Tax/package.toml' in message, message


def test_row_4_none_stated_is_empty_never_null(tmp_path):
    assert run(project(tmp_path)) == ['[] []']


def test_row_5_the_form(tmp_path):
    for good in ('1.4.2', '1.4.2.0', '1.4.2.0-beta', '1.4.2.alpha', '1.4.2+145', '10.20.30'):
        assert run(project(tmp_path, line=good)) == [f'[{good}] []'], good
    for bad in ('1.4', '2', 'abc', '1.4.x', '1.4.2-', 'v1.4.2'):
        assert 'a version is at least three numbers' in errors(project(tmp_path, line=bad)), bad


def test_row_6_the_build_names_the_version(tmp_path):
    pinned = '[libraries]\nTax = { folder = "libs/Tax", version = "1.4.2" }\n'
    assert run(project(tmp_path, line='1.4.2', settings=pinned)) == ['[1.4.2] []']
    message = errors(project(tmp_path, line='1.5.0', settings=pinned))
    assert 'is "1.5.0"' in message and 'builds with "1.4.2"' in message, message
    message = errors(project(tmp_path / 'none', settings=pinned))
    assert 'states no version' in message, message


def test_row_7_bad_library_settings(tmp_path):
    message = errors(project(tmp_path, settings='[libraries]\nTax = { folder = "libs/Tax", version = "1.4" }\n'))
    assert 'libraries.Tax.version' in message, message
    message = errors(project(tmp_path, settings='[libraries]\nTax = { folder = "libs/Tax", ver = "1.4.2" }\n'))
    assert 'not ver' in message, message
    message = errors(project(tmp_path, package='[package]\nversion = "1.4.2"\nauthor = "x"\n'))
    assert 'not author' in message, message


def test_row_8_the_programs_own_version(tmp_path):
    settings = '[project]\nname = "payroll"\nversion = "2.0.1"\n'
    assert run(project(tmp_path, line='1.4.2', settings=settings)) == ['[1.4.2] [2.0.1]']


def test_row_9_a_librarys_own_version_inside_it(tmp_path):
    extra = '\npublic string function own()\n    return Version.getVersion()\n'
    main = 'import Tax\n\nvoid function main()\n    string v = Tax.own()\n    print(v)\n'
    assert run(project(tmp_path, line='3.0.0', main=main, tax_extra=extra)) == ['3.0.0']


def test_row_10_version_answers_the_program_and_its_libraries(tmp_path):
    settings = '[project]\nname = "payroll"\nversion = "2.0.1"\n'
    folder = project(tmp_path, line='1.4.2', settings=settings)
    build(folder)
    out = subprocess.run([str(built_name(folder)), '--version'], capture_output=True, text=True).stdout
    assert out.splitlines() == ['payroll 2.0.1'], out                  # the program's only - the default
    listed = '[project]\nname = "payroll"\nversion = "2.0.1"\nversionLibraries = true\n'
    folder = project(tmp_path / 'listed', line='1.4.2', settings=listed)
    build(folder)
    out = subprocess.run([str(built_name(folder)), '--version'], capture_output=True, text=True).stdout
    assert out.splitlines() == ['payroll 2.0.1', '  Tax  1.4.2'], out


def test_row_11_a_version_held_and_null_both_ways(tmp_path):
    """Rule 4b: a Version that may be null - a NullError a catch handles; with a check it runs on."""
    main = ('import Tax\n\n'
            'Version function pick(string name)\n'
            '    if name == "Tax"\n'
            '        return Tax.Version\n'
            '    return null\n\n'
            'void function main()\n'
            '    Version none = pick("Other")\n'
            '    try\n'
            '        string v = none.getVersion()\n'
            '        print(v)\n'
            '    catch NullError e\n'
            '        print("caught the null")\n'
            '    if none is not null\n'
            '        print("not reached")\n'
            '    else\n'
            '        print("no library")\n'
            '    Version tax = pick("Tax")\n'
            '    if tax is not null\n'
            '        string t = tax.getVersion()\n'
            '        print(t)\n')
    assert run(project(tmp_path, line='1.4.2', main=main)) == ['caught the null', 'no library', '1.4.2']


def test_row_12_the_developers_own_check(tmp_path):
    main = ('import Tax\n\n'
            'void function main()\n'
            '    if Tax.Version.getVersion() != "1.4.2"\n'
            '        print("built for Tax 1.4.2")\n'
            '    else\n'
            '        print("ok")\n')
    assert run(project(tmp_path, line='1.4.2', main=main)) == ['ok']
    assert run(project(tmp_path / 'other', line='1.5.0', main=main)) == ['built for Tax 1.4.2']


def test_row_13_a_programs_own_version_name_stays_its_own(tmp_path):
    main = ('class Version\n'
            '    public string function getVersion()\n'
            '        return "mine"\n\n'
            'void function main()\n'
            '    Version v = Version()\n'
            '    string s = v.getVersion()\n'
            '    print(s)\n')
    assert run(project(tmp_path, main=main)) == ['mine']


def test_row_14_nothing_added_when_no_version_is_read(tmp_path):
    main = 'import Tax\n\nvoid function main()\n    int r = Tax.rate(100)\n    print("{r}")\n'
    folder = project(tmp_path, line='1.4.2', main=main)
    assert run(folder) == ['20']
    assert 'FusionVersionText' not in (folder / 'main.c').read_text(encoding='utf-8')
