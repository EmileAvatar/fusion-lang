"""Task 69.3 - comment levels (SYN.036, D.284): `--todo` lists level 4 (`// TODO`, a `/* */` line starting TODO,
`@todo`) and level 5 (`@deprecated`) with file and line, from the program and each module it imports; level 3 - a
doc comment starting `WHY:` - is the Why part of `--docs` (tests/test_doc_comments.py row 14). files/spec/130-Comments.md
"Comment levels" (truth table)."""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

PROGRAM = '''// TODO: add rate limiting
@deprecated("use area() instead")
int function oldArea(int w, int h)
    return w * h      // TODO check overflow

/*
 * TODO: split into two classes
 */
class Ship
    @deprecated("use crewCount")
    public int crew = 3
    @deprecated
    public string Name { get; set; }
    @todo("make it faster")
    public void function sail()
        print("// TODO not this one")

void function main()
    print("a")
'''


def todo(tmp_path, source: str):
    (tmp_path / 'prog.fusion').write_text(source, encoding='utf-8')
    ran = subprocess.run([sys.executable, str(ROOT / 'main.py'), str(tmp_path / 'prog.fusion'), '--todo'],
                         capture_output=True, text=True, cwd=tmp_path)
    return ran


def test_1_to_5_each_kind_with_its_line(tmp_path):
    ran = todo(tmp_path, PROGRAM)
    assert ran.returncode == 0, ran.stderr
    assert ran.stdout.splitlines() == [
        'To do (level 4):',
        '  prog.fusion:1: TODO add rate limiting',                  # 1 a // TODO line
        '  prog.fusion:4: TODO check overflow',                     # 2 at the end of a line of code
        '  prog.fusion:7: TODO split into two classes',             # 3 in a /* */ comment
        '  prog.fusion:14: @todo Ship.sail - make it faster',       # 4 @todo
        '',
        'Deprecated - to remove (level 5):',
        '  prog.fusion:2: @deprecated oldArea - use area() instead',  # 5 @deprecated, a property once
        '  prog.fusion:10: @deprecated Ship.crew - use crewCount',
        '  prog.fusion:12: @deprecated Ship.Name',
    ]


def test_6_a_todo_in_a_string_is_not_one(tmp_path):
    assert 'not this one' not in todo(tmp_path, PROGRAM).stdout


def test_7_a_modules_too(tmp_path):
    (tmp_path / 'maths').mkdir()
    (tmp_path / 'maths' / 'ops.fusion').write_text(
        '// TODO: a faster way\npublic int function twice(int n) : n * 2\n', encoding='utf-8')
    ran = todo(tmp_path, 'import maths\nvoid function main()\n    int x = twice(2)\n    print("{x}")\n')
    assert ran.returncode == 0, ran.stderr
    assert f'  {Path("maths/ops.fusion")}:1: TODO a faster way' in ran.stdout.splitlines()


def test_8_nothing_to_do(tmp_path):
    ran = todo(tmp_path, 'void function main()\n    print("a")\n')
    assert ran.stdout.strip() == 'Nothing to do: no TODO comment, @todo or @deprecated'


def test_9_a_program_that_doesnt_parse(tmp_path):
    ran = todo(tmp_path, 'void function main(\n')
    assert ran.returncode == 1 and ran.stderr.startswith('Error:')
