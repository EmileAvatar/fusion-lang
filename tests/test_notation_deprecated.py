"""Tests for Task 72.16d - `@deprecated("use ...")` on a notation (69.1's annotation, D.280).

A warning at each use, naming the notation, its package and the reason; one per notation per line; never inside the
notation's own module; the program still builds and runs. Only @deprecated goes on a notation. With and without null
checks (Rule 4b).
"""

import os

from src.modules.loader import load_program
from src.parser.parser import ParserError
from src.semantic.semantic_analyzer import SemanticAnalyzer
from tests.test_sugar_dsl import main, run, write, make_file_parser

import pytest

SHOP = {
    'Shop/Shop.fusion': (
        '@deprecated("use ship ... to ... instead")\n'
        'notation send {box...} to {place} as a statement : send(box, place)\n'
        'sugar ship {box...} to {place} as a statement : send(box, place)\n'
        '@deprecated\n'
        'notation old route {stop} : Route(stop)\n\n'
        'public class Box\n'
        '    public int weight = 2\n\n'
        'public class Route\n'
        '    public string stop = ""\n'
        '    public Route(string s)\n'
        '        stop = s\n\n'
        'public void function send(Box box, string place)\n'
        '    print("ship {@1} to {place}", box.weight)\n\n'
        'public void function sendHome(Box box)\n'
        '    send box to "home"\n'),
}


def warnings_of(tmp_path, body: str) -> list:
    """The warnings of a program using the Shop package - built the way main.py does it."""
    main_file = write(tmp_path, {**SHOP, 'main.fusion': main(body, 'import dsl Shop\n')})
    parse = make_file_parser(None, main_file)
    with open(main_file, encoding='utf-8') as f:
        program = parse(f.read(), main_file)
    program, import_errors = load_program(main_file, program, parse)
    assert not import_errors, import_errors
    analyzer = SemanticAnalyzer()
    analyzer.analyze(program)
    assert not analyzer.get_errors(), analyzer.get_errors()
    return [str(w) for w in analyzer.warnings]


def deprecations(tmp_path, body: str) -> list:
    return [w for w in warnings_of(tmp_path, body) if 'deprecated' in w]


def test_a_use_is_a_warning_naming_the_notation_and_why(tmp_path):
    found = deprecations(tmp_path, 'Box b = Box()\nsend b to "Paris"')
    assert len(found) == 1, found
    assert "main.fusion:5:" in found[0], found
    assert found[0].endswith("the notation 'send {box} to {place}' from Shop is deprecated: "
                             "use ship ... to ... instead"), found


def test_without_a_reason_the_warning_ends_there(tmp_path):
    found = deprecations(tmp_path, 'Route r = old route "Worcester"')
    assert len(found) == 1, found
    assert found[0].endswith("the notation 'old route {stop}' from Shop is deprecated"), found


def test_the_one_it_points_to_is_no_warning(tmp_path):
    assert deprecations(tmp_path, 'Box b = Box()\nship b to "Paris"') == []


def test_one_warning_per_line_one_per_use_on_other_lines(tmp_path):
    found = deprecations(tmp_path, 'Box b = Box()\nsend b to "Paris"\nsend b to "Rome"')
    assert len(found) == 2, found
    assert ":5:" in found[0] and ":6:" in found[1], found


def test_never_inside_its_own_module(tmp_path):
    assert deprecations(tmp_path, 'sendHome(Box())') == []      # Shop's sendHome uses it - no warning


def test_it_still_builds_and_runs(tmp_path):
    out = run(tmp_path, {**SHOP, 'main.fusion': main('Box b = Box()\nsend b to "Paris"\nship b to "Rome"',
                                                     'import dsl Shop\n')})
    assert out == ['ship 2 to Paris', 'ship 2 to Rome']


def test_only_deprecated_goes_on_a_notation(tmp_path):
    files = {'main.fusion': '@todo("later")\nnotation twice {n} : n * 2\n\nvoid function main()\n'
                            '    print("{@1}", twice 4)\n'}
    main_file = write(tmp_path, files)
    with pytest.raises(ParserError) as info:
        make_file_parser(None, main_file)(files['main.fusion'], main_file)
    assert "'@todo' doesn't go on a notation - only @deprecated" in info.value.message


def test_a_programs_own_deprecated_notation_is_its_own_module(tmp_path):
    files = {'main.fusion': '@deprecated("use 2 * n")\nnotation twice {n} : n * 2\n\nvoid function main()\n'
                            '    print("{@1}", twice 4)\n'}
    assert run(tmp_path, files) == ['8']


def test_without_a_null_check_a_null_value_is_a_null_error(tmp_path):
    out = run(tmp_path, {**SHOP, 'main.fusion': main(
        'Box nothing = null\ntry\n    send nothing to "home"\ncatch NullError e\n    print("null caught")',
        'import dsl Shop\n')})
    assert out == ['null caught']


def test_with_a_null_check_it_runs_and_still_warns(tmp_path):
    body = 'Box nothing = null\nsend nothing ?? Box() to "home"'
    assert len(deprecations(tmp_path, body)) == 1
    assert run(tmp_path, {**SHOP, 'main.fusion': main(body, 'import dsl Shop\n')}) == ['ship 2 to home']
