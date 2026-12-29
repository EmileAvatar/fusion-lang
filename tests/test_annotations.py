"""Task 69.1 - annotations (SYN.035, D.280): built-in ones only - `@deprecated("why")` a warning at each use,
naming why; `@todo("what")` listed by --todo (69.3). Written right before a declaration; an unknown one, or
one before a statement, an error. files/spec/130-Comments.md "Annotations" (truth table)."""
import subprocess
import sys
from pathlib import Path

import pytest

from src.lexer.lexer import Lexer
from src.parser.parser import Parser, ParserError
from src.semantic import SemanticAnalyzer
from tools.system_names import built_program

ROOT = Path(__file__).resolve().parent.parent

TYPES = '''@deprecated("use area() instead")
int function oldArea(int w, int h)
    return w * h

@deprecated("use Square")
class Box
    public int side = 2
    public int function twice()
        return side * 2

struct Point
    @deprecated("use y")
    int x
    int y

enum Old
    A
    B

class Ship
    @deprecated("use crewCount")
    public int crew = 3
    @deprecated
    public string Name { get; set; }
    @todo("make it faster")
    @deprecated("use walk()")
    public void function drift()
        print("drifting")
    public void function walk()
        drift()
    @deprecated("use MAX")
    public const int OLD_MAX = 5
    @deprecated("use the other one")
    constructor(int crew)
        this.crew = crew
    constructor()
        crew = 1

@deprecated("use LIMIT")
const int OLD_LIMIT = 9
'''


def analyze(body: str, types: str = TYPES):
    program = Parser(Lexer(types + '\nvoid function main()\n' + body).tokenize()).parse_program()
    analyzer = SemanticAnalyzer()
    analyzer.analyze(program)
    return [str(e) for e in analyzer.errors], [str(w) for w in analyzer.warnings]


def warnings(body: str, types: str = TYPES):
    errors, found = analyze(body, types)
    assert not errors, errors
    return [w for w in found if 'deprecated' in w]


def parse_error(source: str) -> str:
    with pytest.raises(ParserError) as error:
        Parser(Lexer(source).tokenize()).parse_program()
    return str(error.value)


# --- a use of each kind of declaration (spec 130 table, rows 1-9) ---

def test_1_a_function():
    assert warnings('    int a = oldArea(2, 3)\n    print("{a}")\n') == \
        ["<stdin>:43:13: 'oldArea' is deprecated: use area() instead"]


def test_2_a_class_used_and_made_one_warning_a_line():
    found = warnings('    Box b = Box()\n    int t = b.twice()\n    print("{t}")\n')
    assert found == ["<stdin>:43:5: 'Box' is deprecated: use Square"]


def test_3_a_field_of_a_class_and_a_struct():
    found = warnings('    Ship s = Ship()\n    print("{s.crew}")\n    Point p = Point(1, 2)\n    print("{p.x}")\n'
                     '    print("{p.y}")\n')
    assert found == ["<stdin>:44:11: 'Ship.crew' is deprecated: use crewCount",
                     "<stdin>:46:11: 'Point.x' is deprecated: use y"]


def test_4_a_property_set_and_read_no_text():
    found = warnings('    Ship s = Ship()\n    s.Name = "Ada"\n    print(s.Name)\n')
    assert found == ["<stdin>:44:5: 'Ship.Name' is deprecated", "<stdin>:45:11: 'Ship.Name' is deprecated"]


def test_5_a_method_but_not_inside_its_own_class():
    found = warnings('    Ship s = Ship()\n    s.drift()\n    s.walk()\n')
    assert found == ["<stdin>:44:5: 'Ship.drift' is deprecated: use walk()"]


def test_6_a_class_const_and_a_module_const():
    found = warnings('    print("{Ship.OLD_MAX}")\n    print("{OLD_LIMIT}")\n')
    assert found == ["<stdin>:43:11: 'Ship.OLD_MAX' is deprecated: use MAX",
                     "<stdin>:44:11: 'OLD_LIMIT' is deprecated: use LIMIT"]


def test_7_one_constructor_of_two():
    found = warnings('    Ship a = Ship()\n    Ship b = Ship(4)\n    print("{b.crew}")\n')
    assert "<stdin>:44:14: 'Ship's constructor' is deprecated: use the other one" in found
    assert not any(':43:' in w for w in found)


def test_8_a_type_written_in_a_parameter():
    types = TYPES + '\nvoid function show(Box b)\n    print("{b.side}")\n'
    found = warnings('    print("a")\n', types)
    assert found == ["<stdin>:42:20: 'Box' is deprecated: use Square"]


def test_9_todo_alone_warns_nothing():
    assert warnings('    Ship s = Ship()\n    s.walk()\n') == []


# --- errors (rows 10-16) ---

def test_10_an_unknown_annotation():
    message = parse_error('@pure\nvoid function main()\n    print("a")\n')
    assert "'@pure' is not an annotation Fusion knows - the known ones: @deprecated" in message


def test_11_todo_needs_its_text():
    assert "'@todo' needs its text" in parse_error('@todo\nvoid function main()\n    print("a")\n')


def test_12_no_interpolation_in_the_text():
    assert "no {...} in it" in parse_error('@deprecated("a {x}")\nvoid function main()\n    print("a")\n')


def test_13_written_twice():
    assert "written twice" in parse_error('@deprecated\n@deprecated\nvoid function main()\n    print("a")\n')


def test_14_before_a_statement():
    message = parse_error('void function main()\n    @deprecated\n    int x = 1\n')
    assert "not a statement inside a function" in message


def test_15_at_the_end_of_the_file_or_class():
    assert "not a statement or the end of the file" in parse_error('void function main()\n    print("a")\n'
                                                                    '@deprecated\n')
    assert "the end of the class" in parse_error('class C\n    int x = 1\n    @deprecated\n'
                                                 'void function main()\n    print("a")\n')


def test_16_before_a_static_block():
    message = parse_error('class C\n    @deprecated\n    static\n        print("s")\n')
    assert "not a static block" in message


def test_17_built_and_run_with_its_warnings(tmp_path):
    source = TYPES + ('\nvoid function main()\n    int a = oldArea(2, 3)\n    print("{a}")\n'
                      '    Ship s = Ship()\n    s.drift()\n    print("{OLD_LIMIT}")\n')
    (tmp_path / 'prog.fusion').write_text(source, encoding='utf-8')
    built = subprocess.run([sys.executable, str(ROOT / 'main.py'), str(tmp_path / 'prog.fusion')],
                           capture_output=True, text=True, cwd=tmp_path)
    assert built.returncode == 0, built.stdout + built.stderr
    assert "'oldArea' is deprecated: use area() instead" in built.stdout + built.stderr
    ran = subprocess.run([str(built_program(tmp_path / 'prog'))], capture_output=True, text=True)
    assert ran.stdout.splitlines() == ['6', 'drifting', '9']
