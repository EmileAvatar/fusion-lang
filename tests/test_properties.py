"""Task 68.1 - properties (CLS.011, D.273, D.274): files/Classes.md section 8b, one test per row of its table.

    public string Name { get; private set; }        implicit - written as a field
    property Speed: int { get; set; } = 10          explicit
    property Items[int index]: string { ... }       indexed

Each program is built with the leak check (exit 3 / 4 / 5: a string or object never freed or freed twice).
"""
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

TYPES = '''interface Named
    property Name: string { get; }

class Engine
    public int power = 100

class Ship implements Named
    public string Name { get; private set; }
    property Speed: int { get; set; } = 10
    property Id: int { get; }
    protected int Level { get; protected set; }
    private int fuel = 50
    property Fuel: int
        get
            return fuel
        set
            fuel = (value < 0) ? 0 : value
    property IsReady: bool { get: fuel > 0 }
    property Motor: Engine { get; set; }

    constructor(string name)
        Name = name
        Id = 7

    public void function rename(string name)
        Name = name

    public string function describe() : format("{@1} {@2}", Name, Speed)

class Warship extends Ship
    constructor(string name)
        super(name)

    public void function promote()
        Level = Level + 1

    public int function rank() : Level

class Animal
    property Sound: string { get: "..." }

class Bird extends Animal
    override property Sound: string { get: "tweet" }

class Inventory
    private List<string> items = ["a", "b"]
    property Items: List<string> { get: items }
    property Items[int index]: string { get { return items[index] } set { items[index] = value } }

class Grid
    private int[16] cells
    property Cell[int x, int y]: int { get { return cells[x * 4 + y] } set { cells[x * 4 + y] = value } }

string function shout(string text) : text.toUpper()

'''

STRICT = '[safety]\nmode = "strict"\n\n[source]\nminNameLength = 0\n'


def build(tmp_path, body: str, settings: str = '', types: str = TYPES):
    (tmp_path / 'prog.fusion').write_text(types + 'void function main()\n' + body, encoding='utf-8')
    (tmp_path / 'settings.toml').write_text(settings, encoding='utf-8')
    return subprocess.run([sys.executable, str(ROOT / 'main.py'), 'prog.fusion'], cwd=tmp_path,
                          capture_output=True, text=True, env=dict(os.environ, FUSION_NO_LOG='1'))


def run(tmp_path, body: str, settings: str = '', types: str = TYPES):
    built = build(tmp_path, body, settings, types)
    assert built.returncode == 0, built.stdout + built.stderr
    exe = str(tmp_path / 'leak.exe')
    gcc = subprocess.run(['gcc', '-Wall', '-DFUSION_LEAK_CHECK', str(tmp_path / 'prog.c'), '-o', exe, '-lm'],
                         capture_output=True, text=True)
    assert gcc.returncode == 0 and 'warning' not in gcc.stderr, gcc.stderr
    ran = subprocess.run([exe, '--headless'], capture_output=True, text=True)
    assert ran.returncode == 0, ran.stdout + ran.stderr
    return ran.stdout.splitlines()


def errors(tmp_path, body: str, settings: str = '', types: str = TYPES) -> str:
    built = build(tmp_path, body, settings, types)
    assert built.returncode == 1, built.stdout
    return built.stderr


SHIP = '    Ship s = Ship("Ada")\n'


def test_1_2_read_and_write(tmp_path):
    assert run(tmp_path, SHIP + '    s.Speed = 5\n    print("{@1}", s.Speed)\n') == ['5']


def test_3_compound_and_step(tmp_path):
    assert run(tmp_path, SHIP + '    s.Speed += 5\n    s.Speed++\n    print("{@1}", s.Speed)\n') == ['16']


def test_4_a_value_to_start(tmp_path):
    assert run(tmp_path, SHIP + '    print("{@1}", s.Speed)\n') == ['10']


def test_5_private_set_inside(tmp_path):
    assert run(tmp_path, SHIP + '    s.rename("Bea")\n    print(s.describe())\n') == ['Bea 10']


def test_6_private_set_outside_is_an_error(tmp_path):
    assert "Property 'Name' of class 'Ship' can be set only inside Ship (private set)" in errors(
        tmp_path, SHIP + '    s.Name = "x"\n')


def test_7_private_set_read_outside(tmp_path):
    assert run(tmp_path, SHIP + '    print(s.Name)\n') == ['Ada']


def test_8_protected_set_in_a_child(tmp_path):
    assert run(tmp_path, '    Warship w = Warship("War")\n    w.promote()\n    print("{@1}", w.rank())\n') == ['1']
    assert "can be read only in Ship and the classes that inherit it (protected)" in errors(
        tmp_path, SHIP + '    print("{@1}", s.Level)\n')


def test_9_get_only_set_in_the_constructor(tmp_path):
    body = SHIP + '    Warship w = Warship("War")\n    print("{@1} {@2}", s.Id, w.Id)\n'
    assert run(tmp_path, body) == ['7 7']


def test_10_get_only_outside_is_an_error(tmp_path):
    assert "Property 'Id' of class 'Ship' has no set - it is read only (set in its constructor)" in errors(
        tmp_path, SHIP + '    s.Id = 3\n')


def test_11_set_body_runs(tmp_path):
    assert run(tmp_path, SHIP + '    s.Fuel = -3\n    print("{@1}", s.Fuel)\n    s.Fuel = 20\n'
                                '    print("{@1}", s.Fuel)\n') == ['0', '20']


def test_12_computed(tmp_path):
    assert run(tmp_path, SHIP + '    print("{@1}", s.IsReady)\n    s.Fuel = 0\n    print("{@1}", s.IsReady)\n') \
        == ['true', 'false']
    assert "Property 'IsReady' of class 'Ship' has no set - it is read only" in errors(
        tmp_path, SHIP + '    s.IsReady = true\n')


def test_13_indexed(tmp_path):
    body = '    Inventory inv = Inventory()\n    inv.Items[1] = "z"\n    print(inv.Items[0] + inv.Items[1])\n'
    assert run(tmp_path, body) == ['az']


def test_13b_two_indexes(tmp_path):
    body = '    Grid g = Grid()\n    g.Cell[1, 2] = 42\n    g.Cell[1, 2] += 1\n    print("{@1} {@2}", g.Cell[1, 2], g.Cell[2, 1])\n'
    assert run(tmp_path, body) == ['43 0']


def test_13c_a_plain_and_an_indexed_property_of_one_name(tmp_path):
    body = '    Inventory inv = Inventory()\n    inv.Items[0] = "z"\n    List<string> all = inv.Items\n' \
           '    print("{@1} {@2}", all.len(), inv.Items[0])\n'
    assert run(tmp_path, body) == ['2 z']


def test_14_indexed_without_an_index_is_an_error(tmp_path):
    assert "Property 'Cell' of class 'Grid' takes an index" in errors(
        tmp_path, '    Grid g = Grid()\n    print("{@1}", g.Cell)\n')
    assert "Property 'Cell' of class 'Grid' takes 2 indexes - found 1" in errors(
        tmp_path, '    Grid g = Grid()\n    print("{@1}", g.Cell[1])\n')
    assert "Several indexes in one [ ] are for an indexed property" in errors(
        tmp_path, '    int[3] a\n    print("{@1}", a[1, 2])\n')


def test_15_through_an_interface(tmp_path):
    assert run(tmp_path, SHIP + '    Named n = s\n    print(n.Name)\n') == ['Ada']


def test_16_override(tmp_path):
    assert run(tmp_path, '    Animal a = Bird()\n    Animal b = Animal()\n    print(a.Sound + " " + b.Sound)\n') \
        == ['tweet ...']


def test_17_bare_name_inside(tmp_path):
    assert run(tmp_path, SHIP + '    s.Speed = 3\n    print(s.describe())\n') == ['Ada 3']


def test_18_passed_to_a_function(tmp_path):
    assert run(tmp_path, SHIP + '    print(shout(s.Name))\n') == ['ADA']


def test_19_readonly_parameter(tmp_path):
    types = TYPES + 'void function look(readonly Ship s)\n    print(s.Name)\n\n' \
                    'void function change(readonly Ship s)\n    s.Speed = 1\n\n'
    assert "'s' is readonly - change sets property Speed of s" in errors(tmp_path, SHIP + '    change(s)\n',
                                                                         types=types)
    types = TYPES + 'void function look(readonly Ship s)\n    print(s.Name)\n\n'
    assert run(tmp_path, SHIP + '    look(s)\n', types=types) == ['Ada']


def test_20_a_null_object(tmp_path):
    body = ('    Ship s = null\n    print(s?.Name ?? "none")\n    try\n        print(s.Name)\n'
            '    catch NullError e\n        print("caught")\n')
    assert run(tmp_path, body) == ['none', 'caught']


def test_21_strict_mode(tmp_path):
    message = errors(tmp_path, SHIP + '    print("{@1}", s.Motor.power)\n', STRICT)
    assert "'s.Motor' may be null here" in message
    body = SHIP + '    s.Motor = Engine()\n    Engine e = s.Motor\n    if e is not null\n        print("{@1}", e.power)\n'
    assert run(tmp_path, body, STRICT) == ['100']


STATIC = '''abstract class Shape
    abstract property Area: int { get; }
    public string function describe() : format("area {@1}", Area)

class Square extends Shape
    public int side = 3
    override property Area: int { get: side * side }

class Fleet
    private static int made = 0
    public static int Made { get { return made } }
    public static int Limit { get; set; } = 10
    public static int Count { get; private set; }
    public static string Name { get; }
    static
        Name = "Blue"

    constructor()
        made = made + 1
        Count = Count + 1

    public int function left() : Limit - Made

'''


def test_22_static_properties(tmp_path):
    body = ('    Fleet a = Fleet()\n    Fleet b = Fleet()\n    Fleet.Limit += 5\n'
            '    print("{@1} {@2} {@3} {@4} {@5}", Fleet.Made, Fleet.Limit, a.left(), Fleet.Name, b.Count)\n')
    assert run(tmp_path, body, types=STATIC) == ['2 15 13 Blue 2']
    assert "Property 'Fleet.Count' can be set only inside Fleet (private set)" in errors(
        tmp_path, '    Fleet.Count = 3\n', types=STATIC)
    assert "Property 'Fleet.Name' has no set - it is read only (set in the static set-up)" in errors(
        tmp_path, '    Fleet.Name = "x"\n', types=STATIC)


def test_22b_abstract_properties(tmp_path):
    body = '    Shape s = Square()\n    print("{@1} {@2}", s.Area, s.describe())\n'
    assert run(tmp_path, body, types=STATIC) == ['9 area 9']
    types = STATIC + 'class Circle extends Shape\n    public int r = 1\n\n'
    assert "Class 'Circle' must give property 'Area' its get - it is abstract in Shape" in errors(
        tmp_path, '    print("a")\n', types=types)
    types = 'class A\n    abstract property X: int { get: 1 }\n\n'
    assert "An abstract property 'X' has no bodies" in errors(tmp_path, '    print("a")\n', types=types)


def test_23_accessors_that_dont_fit(tmp_path):
    types = 'class A\n    property X: int { set; }\n\n'
    assert "Property 'X' needs a `get`" in errors(tmp_path, '    print("a")\n', types=types)
    types = 'class A\n    property X: int { get { return 1 } set; }\n\n'
    assert "give `get` and `set` both a body, or neither" in errors(tmp_path, '    print("a")\n', types=types)


def test_24_a_semicolon_elsewhere_is_an_error(tmp_path):
    assert "one statement per line" in errors(tmp_path, '    int a = 1; int b = 2\n')
