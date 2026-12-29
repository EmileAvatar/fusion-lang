"""Task 70.5 - strict mode: null checks forced (SET.022 - A, user 2026-12-10).

In strict mode `.` on an object that may be null, with no check before it, is a compile error; outside strict mode
the same program builds and a null is a NullError a catch handles (Rule 4b - both ways).
"""
import os
import subprocess
import sys
from pathlib import Path

import pytest
from tools.system_names import built_program

ROOT = Path(__file__).resolve().parent.parent
STRICT = '[safety]\nmode = "strict"\n\n[source]\nminNameLength = 0\n'

TYPES = '''class Engine
    public int power = 100

    public void function boost()
        power = power + 1

class Car
    public string name = "car"
    public Engine engine

    public void function repair()
        name = "repaired"

'''


def build(tmp_path, body: str, settings: str = '', extra: str = ''):
    (tmp_path / 'prog.fusion').write_text(TYPES + extra + 'void function main()\n' + body, encoding='utf-8')
    (tmp_path / 'settings.toml').write_text(settings, encoding='utf-8')
    return subprocess.run([sys.executable, str(ROOT / 'main.py'), 'prog.fusion'], cwd=tmp_path,
                          capture_output=True, text=True, env=dict(os.environ, FUSION_NO_LOG='1'))


def errors(result) -> list:
    return [line.split(': error: ', 1)[1] for line in result.stderr.splitlines() if ': error: ' in line]


def ran(tmp_path) -> list:
    return subprocess.run([str(built_program(tmp_path / 'prog')), '--headless'], capture_output=True,
                          text=True).stdout.splitlines()


# (name, body, the error's path - None: allowed in strict mode)
CASES = [
    ('a new object', '    Car car = Car()\n    print(car.name)\n', None),
    ('a field not checked', '    Car car = Car()\n    car.repair()\n    Engine e = car.engine\n'
     '    print("{@1}", e.power)\n', 'e'),
    ('a field checked', '    Car car = Car()\n    car.engine = Engine()\n    Engine e = car.engine\n'
     '    if e is not null\n        print("{@1}", e.power)\n', None),
    ('a field path checked', '    Car car = Car()\n    car.engine = Engine()\n    if car.engine is not null\n'
     '        print("{@1}", car.engine.power)\n', None),
    ('a field given a new object, then read', '    Car car = Car()\n    car.engine = Engine()\n    Engine e = car.engine\n    print("{@1}", e.power)\n', None),
    ('a field path given a new object', '    Car car = Car()\n    car.engine = Engine()\n'
     '    print("{@1}", car.engine.power)\n', None),
    ('checked with and', '    Car car = Car()\n    car.engine = Engine()\n'
     '    if car.engine is not null and car.engine.power > 50\n        print("big")\n', None),
    ('is null then leave', '    Car car = Car()\n    car.engine = Engine()\n    Engine e = car.engine\n'
     '    if e is null\n        return\n    print("{@1}", e.power)\n', None),
    ('a call on the object forgets its fields', '    Car car = Car()\n    car.engine = Engine()\n'
     '    if car.engine is not null\n        car.repair()\n        print("{@1}", car.engine.power)\n',
     'car.engine'),
    ('a conditional', '    Car car = Car()\n    car.engine = Engine()\n    Engine e = car.engine\n'
     '    int power = (e is not null) ? e.power : 0\n    print("{@1}", power)\n', None),
    ('the null guard', '    Car car = Car()\n    car.engine = Engine()\n    Engine e = car.engine\n'
     '    int power = e?.power ?? 0\n    print("{@1}", power)\n', None),
    ('a loop value', '    List<Car> cars = [Car()]\n    for c in cars\n        print(c.name)\n', 'c'),
    ('a loop value checked', '    List<Car> cars = [Car()]\n    for c in cars\n        if c is not null\n'
     '            print(c.name)\n', None),
    ('null given', '    Car car = Car()\n    car = null\n    print(car.name)\n', 'car'),
]


@pytest.mark.parametrize('name, body, path', CASES, ids=[c[0].replace(' ', '_') for c in CASES])
def test_strict(tmp_path, name, body, path):
    result = build(tmp_path, body, STRICT)
    if path is None:
        assert result.returncode == 0, result.stderr
    else:
        assert result.returncode == 1
        assert any(e.startswith(f"'{path}' may be null here") for e in errors(result)), result.stderr


@pytest.mark.parametrize('name, body, path', CASES, ids=[c[0].replace(' ', '_') for c in CASES])
def test_not_strict_builds_every_case(tmp_path, name, body, path):
    assert build(tmp_path, body).returncode == 0


def test_the_fix_line(tmp_path):
    result = build(tmp_path, '    Car car = Car()\n    Engine e = car.engine\n    print("{@1}", e.power)\n', STRICT)
    assert 'fix: if e is not null ..., e?.power, or case null' in result.stderr


def test_a_parameter_may_be_null(tmp_path):
    extra = 'int function power(Engine e)\n    return e.power\n\n'
    result = build(tmp_path, '    print("{@1}", power(Engine()))\n', STRICT, extra)
    assert any(e.startswith("'e' may be null here") for e in errors(result))
    checked = 'int function power(Engine e)\n    if e is null\n        return 0\n    return e.power\n\n'
    assert build(tmp_path, '    print("{@1}", power(Engine()))\n', STRICT, checked).returncode == 0


def test_this_is_never_null(tmp_path):
    extra = 'class Box\n    public int size = 1\n\n    public int function twice()\n        return this.size * 2\n\n'
    assert build(tmp_path, '    Box b = Box()\n    print("{@1}", b.twice())\n', STRICT, extra).returncode == 0


def test_without_strict_mode_a_null_is_a_null_error(tmp_path):
    # Rule 4b: no check - the NullError is caught; with a check - runs on
    body = '''    Car car = Car()
    try
        print("{@1}", car.engine.power)
    catch NullError e
        print("caught")
    if car.engine is not null
        print("never")
    print("done")
'''
    assert build(tmp_path, body).returncode == 0
    assert ran(tmp_path) == ['caught', 'done']
