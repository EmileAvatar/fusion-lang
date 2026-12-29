"""[memory] boxLargerThan - a large enum value kept on the heap (Task 35.16c, D.405).

A value whose fields take more than the setting's bytes (128 by default) gets a struct of its own, and the enum holds
one box of it - so every value of the enum stays small. Made, read in a match, copied, compared and freed as before:
the output is the same either way, and the leak check finds nothing. The self-hosted compiler does the same
(tests/test_selfhost.py, test_selfhost_large_value_on_the_heap).
"""
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src.config.project_config import ProjectConfigError, load_project_config   # noqa: E402
from tools.system_names import built_program                    # noqa: E402

LARGE = '''enum Shape {
    Dot
    Circle(double radius)
    Label(string a, string b, string c, string d, string e, string f)
    Grid(double a, double b, double c, double d, double e, double f, double g, double h, double i, double j, double k, double l, double m, double n, double o, double p, double q)
    Pair(Shape left, string a, string b, string c, string d, string e, string f)
}

string function describe(Shape s) {
    match s {
        case Dot: return "dot"
        case Circle(r): return "circle {r}"
        case Label(a, b, c, d, e, f): return a + b + c + d + e + f
        case Grid(a, b, c, d, e, f, g, h, i, j, k, l, m, n, o, p, q): return "grid {a} {q}"
        case Pair(x, a, b, c, d, e, f): return "pair " + describe(x) + " " + f
    }
}

void function main() {
    List<Shape> shapes = [Shape.Dot, Shape.Circle(2.5), Shape.Label("a", "b", "c", "d", "e", "f"), Shape.Grid(1.5, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0, 11.0, 12.0, 13.0, 14.0, 15.0, 16.0, 17.5)]
    for s in shapes {
        print(describe(s))
    }
    Shape copy = shapes[2]
    copy = Shape.Label("g", "h", "i", "j", "k", "l")
    print(describe(copy) + " " + describe(shapes[2]))
    Shape p = Shape.Pair(Shape.Circle(1.5), "a", "b", "c", "d", "e", "z")
    Shape q = p
    print(describe(q))
    bool same = shapes[2] == Shape.Label("a", "b", "c", "d", "e", "f")
    bool diff = shapes[2] == copy
    bool grid = shapes[3] == Shape.Grid(1.5, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0, 11.0, 12.0, 13.0, 14.0, 15.0, 16.0, 17.5)
    bool pairs = q == Shape.Pair(Shape.Circle(1.5), "a", "b", "c", "d", "e", "z")
    print("{same} {diff} {grid} {pairs}")
}
'''

EXPECTED = ['dot', 'circle 2.500000', 'abcdef', 'grid 1.500000 17.500000', 'ghijkl abcdef', 'pair circle 1.500000 z',
            'true false true true']


def build(folder: Path, settings: str = None) -> str:
    """Compile LARGE; its C, after running it built with the leak check."""
    folder.mkdir(parents=True, exist_ok=True)
    source = folder / 'shapes.fusion'
    source.write_text(LARGE, encoding='utf-8', newline='\n')
    if settings is not None:
        (folder / 'settings.toml').write_text(settings, encoding='utf-8', newline='\n')
    built = subprocess.run([sys.executable, str(ROOT / 'main.py'), str(source)], capture_output=True, text=True,
                           timeout=120)
    assert built.returncode == 0, built.stdout + built.stderr
    exe = built_program(folder / 'leak')
    gcc = subprocess.run(['gcc', '-w', '-DFUSION_LEAK_CHECK', str(source.with_suffix('.c')), '-o', str(exe), '-lm'],
                         capture_output=True, text=True, timeout=120)
    assert gcc.returncode == 0, gcc.stderr
    ran = subprocess.run([str(exe)], capture_output=True, text=True, timeout=60)
    assert ran.returncode == 0, ran.stdout + ran.stderr          # 3 a string never freed, 4 freed twice
    assert ran.stdout.split('\n')[:len(EXPECTED)] == EXPECTED, ran.stdout
    return source.with_suffix('.c').read_text(encoding='utf-8')


def test_large_values_are_boxed_by_default(tmp_path):
    c = build(tmp_path)
    for value in ('Label', 'Grid', 'Pair'):          # 144, 136 and 152 bytes
        assert f'struct fu_Shape__{value}* {value}__;' in c
    assert 'Circle__radius;' in c                    # a small value stays in the union


def test_a_larger_setting_keeps_them_in_the_value(tmp_path):
    c = build(tmp_path, '[memory]\nboxLargerThan = "1KB"\n')
    assert 'fu_Shape__Label' not in c and 'Label__a;' in c


def test_a_smaller_setting_boxes_more(tmp_path):
    c = build(tmp_path, '[memory]\nboxLargerThan = 16\n')
    assert 'Circle__radius;' in c                    # 8 bytes - still in the value
    assert 'struct fu_Shape__Label* Label__;' in c


@pytest.mark.parametrize('value', ['8', '"lots"', '0'])
def test_a_bad_size_is_an_error(tmp_path, value):
    (tmp_path / 'settings.toml').write_text(f'[memory]\nboxLargerThan = {value}\n', encoding='utf-8')
    with pytest.raises(ProjectConfigError, match='boxLargerThan'):
        load_project_config(str(tmp_path / 'main.fusion'))
