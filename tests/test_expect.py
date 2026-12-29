"""Tests for Task 72.16e - tests for a DSL's author (D.388): `python main.py app.fusion --expand --expect file`
compares the expansion with a file kept beside the tests (spaces between columns don't count); `// expect error: text`
at the end of a line checks that line's error; every error must be expected. Nothing is built - a test never reaches
the program shipped. With and without null checks (Rule 4b).
"""

import os
import subprocess
import sys

from tests.test_notation_errors import SHOP
from tests.test_sugar_dsl import PRICING, main, write
from tools.system_names import built_program

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def fusion(tmp_path, files: dict, *args) -> tuple:
    """(exit code, stdout lines) of main.py on the program - run in its folder."""
    main_file = write(tmp_path, files)
    done = subprocess.run([sys.executable, os.path.join(ROOT, 'main.py'), main_file, *args],
                          capture_output=True, text=True, encoding='utf-8', cwd=tmp_path)
    return done.returncode, [line for line in done.stdout.splitlines() if line.strip()], done.stderr


def pricing(body: str) -> dict:
    return {**PRICING, 'main.fusion': main(body)}


def shop(body: str) -> dict:
    return {**SHOP, 'main.fusion': main(body, 'import dsl Shop\n')}


def expected(tmp_path, text: str) -> str:
    path = os.path.join(tmp_path, 'expected.txt')
    with open(path, 'w', encoding='utf-8') as f:
        f.write(text)
    return path


def test_the_expansion_matches_the_file(tmp_path):
    files = pricing('Discount d = 10% over 100m')
    code, listed, _ = fusion(tmp_path, files, '--expand')
    assert code == 0, listed
    path = expected(tmp_path, '\n'.join(listed) + '\n')
    code, out, err = fusion(tmp_path, files, '--expand', '--expect', path)
    assert code == 0, out + [err]
    assert out[-1] == "[OK] main.fusion: the expansion matches expected.txt, 0 expected error(s) found", out
    assert not os.path.exists(built_program(os.path.join(tmp_path, 'main')))         # nothing built


def test_spaces_between_the_columns_do_not_count(tmp_path):
    path = expected(tmp_path, 'main.fusion:4 10% over 100m -> Discount(10, 100m)\n')
    code, out, _ = fusion(tmp_path, pricing('Discount d = 10% over 100m'), '--expand', '--expect', path)
    assert code == 0, out


def test_a_changed_expansion_is_a_difference(tmp_path):
    path = expected(tmp_path, 'main.fusion:4 10% over 100m -> Discount(10, 99m)\n')
    code, out, _ = fusion(tmp_path, pricing('Discount d = 10% over 100m'), '--expand', '--expect', path)
    assert code == 1, out
    assert '-main.fusion:4 10% over 100m -> Discount(10, 99m)' in out, out
    assert '+main.fusion:4 10% over 100m -> Discount(10, 100m)' in out, out
    assert out[-1].startswith('[FAIL] main.fusion:'), out


def test_an_expected_error_found(tmp_path):
    code, out, _ = fusion(tmp_path, pricing('Discount d = "ten"% over 100m   // expect error: {percent} takes an int'),
                          '--expand', '--expect')
    assert code == 0, out
    assert out[-1] == "[OK] main.fusion: 1 expected error(s) found", out


def test_an_expected_error_missing_says_what_was_there(tmp_path):
    code, out, _ = fusion(tmp_path, pricing('Discount d = 10% over 100m   // expect error: takes an int'),
                          '--expand', '--expect')
    assert code == 1, out
    assert "main.fusion:4: expected an error with 'takes an int' - no error there" in out, out


def test_an_error_with_other_words_names_it(tmp_path):
    code, out, _ = fusion(tmp_path, pricing('Discount d = "ten"% over 100m   // expect error: takes money'),
                          '--expand', '--expect')
    assert code == 1, out
    assert any(line.startswith("main.fusion:4: expected an error with 'takes money' - its error: ") and
               'takes an int - got string' in line for line in out), out


def test_an_error_not_expected_is_a_difference(tmp_path):
    code, out, _ = fusion(tmp_path, pricing('Discount d = "ten"% over 100m'), '--expand', '--expect')
    assert code == 1, out
    assert any(line.startswith('not expected: ') and 'takes an int' in line for line in out), out


def test_a_parse_error_can_be_expected(tmp_path):
    code, out, _ = fusion(tmp_path, pricing('int x = 1 +   // expect error: expected expression'), '--expand', '--expect')
    assert code == 0, out
    code, out, _ = fusion(tmp_path, pricing('int x = 1 +'), '--expand', '--expect')
    assert code == 1 and any(line.startswith('not expected: ') for line in out), out


def test_a_missing_expected_file_says_how_to_write_it(tmp_path):
    code, _, err = fusion(tmp_path, pricing('Discount d = 10% over 100m'), '--expand', '--expect', 'none.txt')
    assert code == 1
    assert "--expand > none.txt" in err, err


def test_without_a_null_check_the_known_null_is_an_expected_error(tmp_path):
    files = shop('Box nothing = null\nship nothing to "home"   // expect error: (D.117)')
    code, out, _ = fusion(tmp_path, files, '--expand', '--expect')
    assert code == 0, out


def test_the_example_projects_own_tests_pass():
    """examples/13_projects/dsl_tests - the Parcels DSL's tests.fusion against its expected.txt (the lesson's)."""
    folder = os.path.join(ROOT, 'examples', '13_projects', 'dsl_tests')
    done = subprocess.run([sys.executable, os.path.join(ROOT, 'main.py'), 'tests.fusion', '--expand', '--expect',
                           'expected.txt'], capture_output=True, text=True, encoding='utf-8', cwd=folder)
    assert done.returncode == 0, done.stdout + done.stderr
    assert done.stdout.strip() == "[OK] tests.fusion: the expansion matches expected.txt, 1 expected error(s) found"


def test_with_a_null_check_the_expansion_shows_it(tmp_path):
    files = shop('Box nothing = null\nship nothing ?? Box() to "home"')
    _, listed, _ = fusion(tmp_path, files, '--expand')
    assert listed[0].endswith('->  send(nothing ?? Box(), "home")'), listed
    path = expected(tmp_path, '\n'.join(listed) + '\n')
    assert fusion(tmp_path, files, '--expand', '--expect', path)[0] == 0
