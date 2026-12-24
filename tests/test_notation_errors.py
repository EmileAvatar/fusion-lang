"""Tests for Task 72.16a - a notation's errors in the words the user wrote (D.385).

A type error in a hole's value names the notation, its package and the hole, at the value's own place, with the
Fusion it became as a second line. Other errors - a name not found, an error in the notation's own code - are left as
they are. With and without null checks (Rule 4b).
"""

from tests.test_sugar_dsl import PRICING, build, main, run

SHOP = {
    'Shop/Shop.fusion': (
        'notation route {stop} (then {stop})... : Route(stop)\n'
        'notation stock {count} of {item} [at {shelf}] in Store : add(item, count, shelf = shelf)\n'
        'sugar charge {amount...} to {account} as a statement : charge(account, amount)\n'
        'sugar ship {box...} to {place} as a statement : send(box, place)\n\n'
        'public class Box\n'
        '    public int weight = 2\n\n'
        'public void function send(Box box, string place)\n'
        '    print("ship {@1} to {place}", box.weight)\n\n'
        'public class Route\n'
        '    public List<string> stops = []\n'
        '    public Route(List<string> s)\n'
        '        stops = s\n\n'
        'public void function charge(string account, money amount)\n'
        '    print("charge {account} {amount}")\n\n'
        'public class Store\n'
        '    public int items = 0\n'
        '    public void function add(string item, int count, string shelf = "back")\n'
        '        items = items + count\n'),
}


def errors_of(tmp_path, files: dict) -> list:
    _, errors = build(tmp_path, files)
    return errors


def shop(body: str) -> dict:
    return {**SHOP, 'main.fusion': main(body, 'import dsl Shop\n')}


def test_an_argument_names_the_notation_and_its_hole(tmp_path):
    errors = errors_of(tmp_path, {**PRICING, 'main.fusion': main('Discount d = "ten"% over 100m')})
    assert len(errors) == 1, errors
    first, became = errors[0].split('\n')
    assert first.endswith(":4:18: the sugar '{percent} % over {over}' (com.myshop.Pricing): "
                          "{percent} takes an int - got string"), first
    assert became.strip() == 'it became: Discount("ten", 100m)'


def test_a_repeated_hole_each_value_at_its_own_place(tmp_path):
    errors = errors_of(tmp_path, shop('Route r = route "a" then 6 then "c"'))
    assert len(errors) == 1, errors
    assert ":4:30:" in errors[0] and "{stop} takes a string - got int" in errors[0], errors
    assert 'it became: Route(["a", 6, "c"])' in errors[0]


def test_a_named_argument_in_a_builder_block(tmp_path):
    errors = errors_of(tmp_path, shop('Store s = Store() {\n    stock 12 of "chairs" at 7\n}'))
    assert len(errors) == 1, errors
    assert "the notation 'stock {count} of {item} [at {shelf}]' (Shop): {shelf} takes a string - got int" \
        in errors[0], errors
    assert 'it became: add("chairs", 12, shelf = 7)' in errors[0]


def test_a_whole_expression_hole_as_written(tmp_path):
    errors = errors_of(tmp_path, shop('string a = "x"\ncharge a + "y" to "sales"'))
    assert len(errors) == 1, errors
    assert "{amount} takes money - got string" in errors[0], errors
    assert 'it became: charge("sales", a + "y")' in errors[0]


def test_a_name_not_found_in_a_hole_is_left_as_it_is(tmp_path):
    errors = errors_of(tmp_path, {**PRICING, 'main.fusion': main('Discount d = missing% over 100m')})
    assert errors and all('notation' not in e for e in errors), errors
    assert any("missing" in e for e in errors), errors


def test_a_value_that_fits_compiles_and_runs(tmp_path):
    out = run(tmp_path, shop('Route r = route "a" then "b"\nprint("{@1}", r.stops.length())\ncharge 5m to "sales"'))
    assert out == ['2', 'charge sales 5']


def test_without_a_null_check_a_null_hole_value_is_a_null_error(tmp_path):
    out = run(tmp_path, shop('Box nothing = null\ntry\n    ship nothing to "home"\ncatch NullError e\n    print("null caught")'))
    assert out == ['null caught']


def test_with_a_null_check_the_notation_runs(tmp_path):
    out = run(tmp_path, shop('Box nothing = null\nship nothing ?? Box() to "home"'))
    assert out == ['ship 2 to home']
