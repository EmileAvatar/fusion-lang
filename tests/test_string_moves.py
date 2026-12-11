"""Task 70.2 - [strings] assignment = "copy" (default) | "move" (D.244): files/Ownership.md truth table 1b.

Each row is built twice: with "copy" it compiles and runs (leak check); with "move" it is the error the table names,
or runs the same. "move" needs [memory] ownership = "strict" (the default).
"""
import os
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
MOVE = '[strings]\nassignment = "move"\n'

TYPES = '''class Car
    public string name = "car"
    public List<string> notes = []

struct Tag
    string label

void function show(string text)
    print(text)

void function keep(Car car, string text)
    car.notes.add(text)

string function made()
    string local = "made"
    return local

'''


def build(tmp_path, body: str, settings: str = ''):
    (tmp_path / 'prog.fusion').write_text(TYPES + 'void function main()\n' + body, encoding='utf-8')
    (tmp_path / 'settings.toml').write_text(settings, encoding='utf-8')
    return subprocess.run([sys.executable, str(ROOT / 'main.py'), 'prog.fusion'], cwd=tmp_path,
                          capture_output=True, text=True, env=dict(os.environ, FUSION_NO_LOG='1'))


def runs(tmp_path, body: str, settings: str = '') -> list:
    built = build(tmp_path, body, settings)
    assert built.returncode == 0, built.stdout + built.stderr
    exe = str(tmp_path / 'leak.exe')
    gcc = subprocess.run(['gcc', '-Wall', '-DFUSION_LEAK_CHECK', str(tmp_path / 'prog.c'), '-o', exe, '-lm'],
                         capture_output=True, text=True)
    assert gcc.returncode == 0 and 'warning' not in gcc.stderr, gcc.stderr
    ran = subprocess.run([exe, '--headless'], capture_output=True, text=True)
    assert ran.returncode == 0, ran.stdout + ran.stderr     # 3 / 4: a string never freed / freed twice
    return ran.stdout.splitlines()


def fails(tmp_path, body: str) -> str:
    built = build(tmp_path, body, MOVE)
    assert built.returncode == 1, built.stdout + built.stderr
    return built.stderr


# (row, body, what "copy" prints, the "move" error - None when it runs the same)
ROWS = [
    (1, '    string a = "Ann" + "!"\n    string b = a\n    print(a)\n', ['Ann!'], "'a' was moved to 'b'"),
    (2, '    string a = "Ann" + "!"\n    string b = a\n    a = "new"\n    print("{a} {b}")\n', ['new Ann!'], None),
    (3, '    string a = "Ann" + "!"\n    string b = byVal a\n    print("{a} {b}")\n', ['Ann! Ann!'], None),
    (4, '    string a = "Ann" + "!"\n    show(a)\n    print(a)\n', ['Ann!', 'Ann!'], None),
    (5, '    Car car = Car()\n    string a = "note" + "!"\n    keep(car, a)\n    print(a)\n', ['note!'], "'a' was moved"),
    (6, '    print(made())\n', ['made'], None),
    (7, '    Car car = Car()\n    string a = "Bo" + "b"\n    car.name = a\n    print(a)\n', ['Bob'], "'a' was moved"),
    (8, '    List<string> names = ["a", "b"]\n    string b = names[0]\n    names.add("x")\n    print(b)\n',
     ['a'], "'names' can't change while 'b' borrows from it"),
    (9, '    List<string> names = ["a", "b"]\n    string b = names[0]\n    names.add(b)\n    print("{@1}", names.len())\n',
     ['3'], 'byVal'),
    (10, '    List<string> all = []\n    string a = "x" + "y"\n    int n = 0\n    while n < 2\n        all.add(a)\n'
         '        n = n + 1\n    print("{@1}", all.len())\n', ['2'], 'earlier pass'),
    (11, '    Car car = Car()\n    string a = "x" + "y"\n    if car.name == "car"\n        car.name = a\n'
         '    print(a)\n', ['xy'], 'may have been moved'),
    (13, '    Tag t = Tag("red" + "!")\n    Tag b = t\n    print(t.label)\n', ['red!'], "'t' was moved to 'b'"),
]


@pytest.mark.parametrize('row, body, printed, error', ROWS, ids=[f'row{r[0]}' for r in ROWS])
def test_copy_runs(tmp_path, row, body, printed, error):
    assert runs(tmp_path, body) == printed


@pytest.mark.parametrize('row, body, printed, error', ROWS, ids=[f'row{r[0]}' for r in ROWS])
def test_move(tmp_path, row, body, printed, error):
    if error is None:
        assert runs(tmp_path, body, MOVE) == printed
    else:
        assert error in fails(tmp_path, body)


def test_row14_a_local_handed_over_is_not_copied(tmp_path):
    body = '    string a = "Ann" + "!"\n    string b = a\n    print(b)\n'
    assert runs(tmp_path, body, MOVE) == ['Ann!']
    c = (tmp_path / 'prog.c').read_text(encoding='utf-8')
    assert 'fusion_str_hand_over(&' in c
    assert runs(tmp_path, body) == ['Ann!']
    assert 'fusion_str_hand_over(&' not in (tmp_path / 'prog.c').read_text(encoding='utf-8')


def test_move_needs_strict_ownership(tmp_path):
    built = build(tmp_path, '    print("x")\n', MOVE + '\n[memory]\nownership = "relaxed"\n')
    assert built.returncode == 1
    assert 'strings.assignment = "move" needs memory.ownership = "strict"' in built.stdout + built.stderr


def test_the_setting_must_be_copy_or_move(tmp_path):
    built = build(tmp_path, '    print("x")\n', '[strings]\nassignment = "share"\n')
    assert 'strings.assignment must be "copy" or "move"' in built.stdout + built.stderr
