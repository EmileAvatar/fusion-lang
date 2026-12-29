"""Task 70.1 - copy(x) and copyDeep(x) (MEM.008, D.033):

    copyDeep(x)     always deep - as byVal x: the objects, Lists and Maps inside copied too
    copy(x)         [memory] copy = "deep" (default) - as copyDeep; "shallow" - a new object / List / Map / struct
                    whose Lists, Maps and objects inside are the original's, shared (counted)

Each program is built with the leak check (exit 3 / 4 / 5: a string or object never freed or freed twice).
"""
import os
import subprocess
import sys
from pathlib import Path
from tools.system_names import built_program

ROOT = Path(__file__).resolve().parent.parent

TYPES = '''class Engine
    public int power = 100

class Car
    public string name = "car"
    public Engine engine = Engine()
    public List<int> parts = [1, 2]

struct Order
    int id
    List<int> items

'''


def run(tmp_path, body: str, settings: str = ''):
    """Build through main.py (the settings apply), then again with the leak check; the output lines."""
    (tmp_path / 'prog.fusion').write_text(TYPES + 'void function main()\n' + body, encoding='utf-8')
    (tmp_path / 'settings.toml').write_text(settings, encoding='utf-8')
    built = subprocess.run([sys.executable, str(ROOT / 'main.py'), 'prog.fusion'], cwd=tmp_path,
                           capture_output=True, text=True, env=dict(os.environ, FUSION_NO_LOG='1'))
    assert built.returncode == 0, built.stdout + built.stderr
    exe = str(tmp_path / 'leak.exe')
    gcc = subprocess.run(['gcc', '-Wall', '-DFUSION_LEAK_CHECK', str(tmp_path / 'prog.c'), '-o', exe, '-lm'],
                         capture_output=True, text=True)
    assert gcc.returncode == 0 and 'warning' not in gcc.stderr, gcc.stderr
    ran = subprocess.run([exe, '--headless'], capture_output=True, text=True)
    assert ran.returncode == 0, ran.stdout + ran.stderr
    return ran.stdout.splitlines()


def errors(tmp_path, body: str, settings: str = '') -> str:
    (tmp_path / 'prog.fusion').write_text(TYPES + 'void function main()\n' + body, encoding='utf-8')
    (tmp_path / 'settings.toml').write_text(settings, encoding='utf-8')
    built = subprocess.run([sys.executable, str(ROOT / 'main.py'), 'prog.fusion'], cwd=tmp_path,
                           capture_output=True, text=True, env=dict(os.environ, FUSION_NO_LOG='1'))
    assert built.returncode == 1
    return built.stderr


SHALLOW = '[memory]\ncopy = "shallow"\n'

CAR = '''    Car a = Car()
    Car b = {how}(a)
    b.name = "copy"
    b.engine.power = 200
    b.parts.add(3)
    print("{{@1}} {{@2}} {{@3}}", a.name, a.engine.power, a.parts.len())
    print("{{@1}} {{@2}} {{@3}}", b.name, b.engine.power, b.parts.len())
'''


def test_copy_deep_by_default(tmp_path):
    assert run(tmp_path, CAR.format(how='copy')) == ['car 100 2', 'copy 200 3']


def test_copy_deep_always_deep(tmp_path):
    assert run(tmp_path, CAR.format(how='copyDeep'), SHALLOW) == ['car 100 2', 'copy 200 3']


def test_copy_shallow_shares_what_is_inside(tmp_path):
    # the name is the copy's own; the engine and the List are the original's - a change shows through
    assert run(tmp_path, CAR.format(how='copy'), SHALLOW) == ['car 200 3', 'copy 200 3']


def test_the_original_can_be_used_after_a_copy(tmp_path):
    # a copy never moves the original (ownership: the copy is new and owned)
    assert run(tmp_path, '''    Car a = Car()
    Car b = copy(a)
    Car c = copyDeep(a)
    a.name = "first"
    print("{@1} {@2} {@3}", a.name, b.name, c.name)
''', SHALLOW) == ['first car car']


LIST_OF_CARS = '''    List<Car> cars = [Car(), Car()]
    List<Car> other = {how}(cars)
    other.add(Car())
    other[0].name = "changed"
    print("{{@1}} {{@2}} {{@3}}", cars.len(), other.len(), cars[0].name)
'''


def test_a_list_of_objects_deep(tmp_path):
    assert run(tmp_path, LIST_OF_CARS.format(how='copy')) == ['2 3 car']


def test_a_list_of_objects_shallow(tmp_path):
    # a new List (its own length), the same Car objects
    assert run(tmp_path, LIST_OF_CARS.format(how='copy'), SHALLOW) == ['2 3 changed']


STRUCT = '''    Order a = Order(1, [10, 20])
    Order b = {how}(a)
    b.id = 2
    b.items.add(30)
    print("{{@1}} {{@2}} {{@3}} {{@4}}", a.id, a.items.len(), b.id, b.items.len())
'''


def test_a_struct_deep(tmp_path):
    assert run(tmp_path, STRUCT.format(how='copy')) == ['1 2 2 3']


def test_a_struct_shallow_shares_its_list(tmp_path):
    assert run(tmp_path, STRUCT.format(how='copy'), SHALLOW) == ['1 3 2 3']


def test_a_map_shallow_and_deep(tmp_path):
    body = '''    Map<string, Car> garage
    garage["a"] = Car()
    Map<string, Car> deep = copyDeep(garage)
    Map<string, Car> flat = copy(garage)
    flat["a"].name = "flat"
    deep["a"].name = "deep"
    flat["b"] = Car()
    print("{@1} {@2} {@3}", garage["a"].name, garage.len(), flat.len())
'''
    assert run(tmp_path, body, SHALLOW) == ['flat 1 2']


def test_numbers_strings_and_null(tmp_path):
    # Rule 4b: a null inside is copied as null - no check needed, no error
    body = '''    int n = copy(5)
    string s = copyDeep("text")
    Car empty = Car()
    empty.engine = null
    Car flat = copy(empty)
    Car deep = copyDeep(empty)
    Car none = null
    Car alsoNone = copy(none)
    print("{n} {s} {@1} {@2} {@3}", flat.engine is null, deep.engine is null, alsoNone is null)
'''
    assert run(tmp_path, body) == ['5 text true true true']
    assert run(tmp_path, body, SHALLOW) == ['5 text true true true']


def test_null_without_a_check_is_a_null_error(tmp_path):
    body = '''    Car none = null
    try
        Car c = copy(none)
        print(c.name)
    catch NullError e
        print("caught")
'''
    assert run(tmp_path, body) == ['caught']


def test_a_child_class_copied_through_its_parent(tmp_path):
    body = '''    Vehicle v = Truck()
    Vehicle w = copy(v)
    w.load.add(9)
    print("{@1} {@2}", v.load.len(), w is Truck)
'''
    extra = 'class Vehicle\n    public List<int> load = []\n\nclass Truck extends Vehicle\n    public int axles = 3\n\n'
    global TYPES
    saved = TYPES
    TYPES = saved + extra
    try:
        assert run(tmp_path, body, SHALLOW) == ['1 true']
        assert run(tmp_path, body) == ['0 true']
    finally:
        TYPES = saved


def test_one_value_only(tmp_path):
    assert 'copy(x) takes one value' in errors(tmp_path, '    Car a = Car()\n    Car b = copy(a, a)\n')


def test_a_function_of_your_own_named_copy_keeps_its_name(tmp_path):
    (tmp_path / 'prog.fusion').write_text('int function copy(int x) : x * 2\n\nvoid function main()\n'
                                          '    print("{@1}", copy(4))\n', encoding='utf-8')
    (tmp_path / 'settings.toml').write_text('', encoding='utf-8')
    built = subprocess.run([sys.executable, str(ROOT / 'main.py'), 'prog.fusion'], cwd=tmp_path,
                           capture_output=True, text=True, env=dict(os.environ, FUSION_NO_LOG='1'))
    assert built.returncode == 0, built.stderr
    ran = subprocess.run([str(built_program(tmp_path / 'prog')), '--headless'], capture_output=True, text=True)
    assert ran.stdout.strip() == '8'


def test_the_setting_must_be_deep_or_shallow(tmp_path):
    (tmp_path / 'prog.fusion').write_text(TYPES + 'void function main()\n    print("x")\n', encoding='utf-8')
    (tmp_path / 'settings.toml').write_text('[memory]\ncopy = "half"\n', encoding='utf-8')
    built = subprocess.run([sys.executable, str(ROOT / 'main.py'), 'prog.fusion'], cwd=tmp_path,
                           capture_output=True, text=True, env=dict(os.environ, FUSION_NO_LOG='1'))
    assert 'memory.copy must be "deep" or "shallow"' in built.stdout + built.stderr