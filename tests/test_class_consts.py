"""Task 68.2 - a constant in a class is static (CLS.012, D.275):

    const int MAX_CREW = 100            the same as `static const` - one value for the class; `static` optional
    Ship.MAX_CREW                       outside the class
    MAX_CREW                            inside it, in an object method or a static one
    ship.MAX_CREW                       through an object - its class's (or a parent's) static, as any static
    int[Ship.MAX_CREW]                  folded while compiling, like a module const (62.1, D.237)
    changing it                         an error, by any of the three names

Each program is built with the leak check (exit 3 / 4 / 5: a string or object never freed or freed twice).
"""
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

SHIP = '''class Ship
    public const int MAX_CREW = 100
    public static const int MAX_DECKS = 4
    public const int DOUBLE = MAX_CREW * 2
    public const string KIND = "ship"
    const string SECRET = "hidden"
    public int crew = 5

    public int function room()
        return MAX_CREW - crew

    public static int function limit()
        return MAX_CREW + 1

    public string function secret()
        return SECRET

class Tanker extends Ship
    public int load = 1

'''


def build(tmp_path, body: str):
    (tmp_path / 'prog.fusion').write_text(SHIP + 'void function main()\n' + body, encoding='utf-8')
    return subprocess.run([sys.executable, str(ROOT / 'main.py'), 'prog.fusion'], cwd=tmp_path,
                          capture_output=True, text=True, env=dict(os.environ, FUSION_NO_LOG='1'))


def run(tmp_path, body: str):
    built = build(tmp_path, body)
    assert built.returncode == 0, built.stdout + built.stderr
    exe = str(tmp_path / 'leak.exe')
    gcc = subprocess.run(['gcc', '-Wall', '-DFUSION_LEAK_CHECK', str(tmp_path / 'prog.c'), '-o', exe, '-lm'],
                         capture_output=True, text=True)
    assert gcc.returncode == 0 and 'warning' not in gcc.stderr, gcc.stderr
    ran = subprocess.run([exe, '--headless'], capture_output=True, text=True)
    assert ran.returncode == 0, ran.stdout + ran.stderr
    return ran.stdout.splitlines()


def errors(tmp_path, body: str) -> str:
    built = build(tmp_path, body)
    assert built.returncode == 1
    return built.stderr


def test_read_through_the_class(tmp_path):
    assert run(tmp_path, '    print("{@1} {@2} {@3}", Ship.MAX_CREW, Ship.MAX_DECKS, Ship.KIND)\n') == ['100 4 ship']


def test_read_inside_an_object_method_and_a_static_one(tmp_path):
    body = '    Ship s = Ship()\n    print("{@1} {@2} {@3}", s.room(), Ship.limit(), s.secret())\n'
    assert run(tmp_path, body) == ['95 101 hidden']


def test_read_through_an_object(tmp_path):
    body = '    Ship s = Ship()\n    print("{@1} {@2}", s.MAX_CREW, s.KIND)\n'
    assert run(tmp_path, body) == ['100 ship']


def test_read_through_a_child_object(tmp_path):
    body = '    Tanker t = Tanker()\n    print("{@1} {@2}", t.MAX_CREW, t.room())\n'
    assert run(tmp_path, body) == ['100 95']


def test_a_plain_static_through_an_object_too(tmp_path):
    body = '    Ship s = Ship()\n    print("{@1}", s.MAX_DECKS)\n'
    assert run(tmp_path, body) == ['4']


def test_folded_while_compiling(tmp_path):
    body = ('    int[Ship.MAX_DECKS] decks\n    decks[3] = 7\n'
            '    print("{@1} {@2} {@3}", decks.length, decks[3], Ship.DOUBLE)\n')
    assert run(tmp_path, body) == ['4 7 200']
    assert 'fusion_g_Ship__DOUBLE = 200;' in (tmp_path / 'prog.c').read_text(encoding='utf-8')


def test_a_null_object_reads_the_class_const(tmp_path):
    # Rule 4b: the const belongs to the class - reading it through a null variable needs no object
    body = '    Ship s = null\n    print("{@1}", s.MAX_CREW)\n'
    assert run(tmp_path, body) == ['100']


def test_change_through_the_class_is_an_error(tmp_path):
    assert "'Ship.MAX_CREW' is const static" in errors(tmp_path, '    Ship.MAX_CREW = 5\n')


def test_change_through_an_object_is_an_error(tmp_path):
    assert "'Ship.MAX_CREW' is const - it can't be changed" in errors(
        tmp_path, '    Ship s = Ship()\n    s.MAX_CREW = 5\n')


def test_change_inside_the_class_is_an_error(tmp_path):
    (tmp_path / 'prog.fusion').write_text(
        'class Box\n    public const int MAX = 1\n\n    public void function grow()\n        MAX = 2\n\n'
        'void function main()\n    Box b = Box()\n    b.grow()\n', encoding='utf-8')
    built = subprocess.run([sys.executable, str(ROOT / 'main.py'), 'prog.fusion'], cwd=tmp_path,
                           capture_output=True, text=True, env=dict(os.environ, FUSION_NO_LOG='1'))
    assert built.returncode == 1 and "'Box.MAX' is const static" in built.stderr


def test_a_private_const_stays_inside(tmp_path):
    assert "Static 'Ship.SECRET' is private" in errors(tmp_path, '    print(Ship.SECRET)\n')
