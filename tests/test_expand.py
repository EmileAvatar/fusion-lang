"""Tests for Task 72.16b - `python main.py app.fusion --expand` (D.386): each notation and builder block used, and the
Fusion it became, one line each by file and line; Fusion's own library left out; nothing built. (No value of its own
can be null here - Rule 4b's null cases are the notations' own, tests/test_notation_errors.py.)
"""

import os
import subprocess
import sys

from src.modules.expand import expansion_lines
from tests.test_notation_errors import shop
from tests.test_sugar_dsl import PRICING, build, main, write

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def lines_of(tmp_path, files: dict) -> list:
    program, errors = build(tmp_path, files)
    assert not errors, errors
    return expansion_lines(program, os.path.join(tmp_path, 'main.fusion'))


def test_a_notation_its_place_and_what_it_became(tmp_path):
    lines = lines_of(tmp_path, {**PRICING, 'main.fusion': main('Discount d = 10% over 100m')})
    assert len(lines) == 1, lines
    assert lines[0].startswith('main.fusion:4 ') and '10% over 100m' in lines[0], lines
    assert lines[0].endswith('->  Discount(10, 100m)'), lines


def test_each_list_element_once_in_line_order(tmp_path):
    lines = lines_of(tmp_path, {**PRICING, 'main.fusion': main(
        'List<Discount> all = [5% over 50m, 20% over 500m]\nDiscount one = 1% over 1m')})
    assert [line.split('->')[1].strip() for line in lines] == \
        ['Discount(5, 50m)', 'Discount(20, 500m)', 'Discount(1, 1m)'], lines


def test_a_builder_block_and_the_names_it_bound(tmp_path):
    lines = lines_of(tmp_path, shop('Store s = Store() {\n    stock 12 of "chairs" at "front"\n    stock 2 of "lamps"\n}'))
    assert any('block building s (Shop.Store)' in line and line.endswith('->  s.add') for line in lines), lines
    assert any(line.endswith('->  add("chairs", 12, shelf = "front")') for line in lines), lines
    assert any(line.endswith('->  add("lamps", 2)') for line in lines), lines     # the optional part left out


def test_a_whole_expression_as_written(tmp_path):
    lines = lines_of(tmp_path, shop('money price = 10m\nint qty = 3\ncharge price * qty to "sales"'))
    assert lines == [lines[0]] and 'charge price * qty to "sales"' in lines[0], lines
    assert lines[0].endswith('->  charge("sales", price * qty)'), lines


def test_no_notations(tmp_path):
    assert lines_of(tmp_path, {'main.fusion': main('print("hi")', '')}) == ['No notations or builder blocks']


def _main_py(tmp_path, files):
    write(tmp_path, files)
    return subprocess.run([sys.executable, os.path.join(ROOT, 'main.py'), os.path.join(tmp_path, 'main.fusion'),
                           '--expand'], capture_output=True, text=True, encoding='utf-8')


def test_main_py_prints_the_list_and_builds_nothing(tmp_path):
    result = _main_py(tmp_path, {**PRICING, 'main.fusion': main('Discount d = 10% over 100m')})
    assert result.returncode == 0, result.stderr
    assert result.stdout.strip().endswith('->  Discount(10, 100m)'), result.stdout
    assert not os.path.exists(os.path.join(tmp_path, 'main.c'))


def test_main_py_with_an_error_still_lists_then_fails(tmp_path):
    result = _main_py(tmp_path, {**PRICING, 'main.fusion': main('Discount d = "ten"% over 100m')})
    assert result.returncode == 1
    assert 'Discount("ten", 100m)' in result.stdout and '{percent} takes an int' in result.stderr
