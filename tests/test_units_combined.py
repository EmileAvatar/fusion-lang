"""Tests for 72.11g / 72.11h - combined units and temperatures (D.369, D.370).

Combined kinds are named in Units.fusion: `enum Speed  per(Distance, Time)`, `enum Area  times(Distance, Distance)` -
their units made from the parts (km/h, m/s, m2, km2), a library's own units counted too (mi gives mi/h). Distance /
Time is a Speed, Speed * Time a Distance, Distance / Speed a Time, Distance * Distance an Area, Area / Distance a
Distance; a result no kind names is a compile error. A Temperature is a point (an offset: degC, degF), a
TemperatureChange the difference of two - point + change = point, point - point = change, point + point an error.
The truth table: files/spec/030-Types.md "Units of measure". Null both ways (Rule 4b).
"""

from tests.test_units import IMPERIAL, errors_of, run as run_units, source

# The toy kinds - declared by the code that uses them, not built in (D.373)
KINDS = ('enum Time extends Units\n    s(1.0)\n    min(60.0)\n    h(3600.0)\n\n'
         'enum Speed extends Units\n    per(Distance, Time)\n\n'
         'enum Area extends Units\n    times(Distance, Distance)\n\n'
         'enum Temperature extends Units\n    K(1.0)\n    degC(1.0, 273.15)\n'
         '    degF(0.5555555555555556, 255.3722222222222)\n\n'
         'enum TemperatureChange extends Units\n    changeOf(Temperature)\n\n')


def run(root, text: str, convert: str = 'error'):
    return run_units(root, KINDS + text, convert)


def errors_of_kinds(root, text: str) -> str:
    return errors_of(root, KINDS + text)


def test_without_the_kinds_declared_there_is_no_speed(tmp_path):
    """D.373: Fusion holds only Distance - a Speed needs the code to declare it."""
    text = errors_of(tmp_path, source('double<Units.Speed> v = 1.0<m>'))
    assert 'Units.Speed is not a kind' in text, text


# ---- combined units (72.11g, D.369) -----------------------------------------------------------------------------

def test_a_metre_and_a_kilometre_add_up(tmp_path):
    out = run(tmp_path, source('double<Units.Distance<m>> a = 1.0<km> + 250.0<m>\n'
                               'print(a.to(km))'), convert='auto')
    assert out == ['1.25 km'], out


def test_a_speed_written_and_converted(tmp_path):
    out = run(tmp_path, source('double<Units.Speed<km/h>> v = 90.0<km/h>\n'
                               'double<Units.Speed> w = v\n'
                               'print(w.to(m/s))\n'
                               'double<Units.Speed> fast = 10.0<m/s>\n'
                               'print(fast.to(km/h))'))
    assert out == ['25 m/s', '36 km/h'], out


def test_distance_over_time_is_a_speed(tmp_path):
    out = run(tmp_path, source('double<Units.Distance<km>> d = 150.0<km>\n'
                               'double<Units.Time<h>> t = 2.0<h>\n'
                               'double<Units.Speed<km/h>> v = d / t\n'
                               'print(v)\n'
                               'double<Units.Speed> any = d / t\n'
                               'print(any.to(m/s))'))
    assert out == ['75 km/h', '20.8333 m/s'], out


def test_the_inverses_speed_times_time_and_distance_over_speed(tmp_path):
    out = run(tmp_path, source('double<Units.Speed<km/h>> v = 60.0<km/h>\n'
                               'double<Units.Time<min>> t = 30.0<min>\n'
                               'double<Units.Distance> d = v * t\n'
                               'print(d.to(km))\n'
                               'double<Units.Time> back = d / v\n'
                               'print(back.to(min))'))
    assert out == ['30 km', '30 min'], out


def test_distance_times_distance_is_an_area(tmp_path):
    out = run(tmp_path, source('double<Units.Distance<m>> w = 20.0<m>\n'
                               'double<Units.Distance<m>> l = 50.0<m>\n'
                               'double<Units.Area<m2>> a = w * l\n'
                               'print(a)\n'
                               'double<Units.Area> big = 2.0<km2>\n'
                               'print(big.to(m2))\n'
                               'double<Units.Distance> side = a / w\n'
                               'print(side.to(m))'))
    assert out == ['1000 m2', '2e+06 m2', '50 m'], out


def test_a_library_unit_combines_too(tmp_path):
    out = run(tmp_path, source('double<Units.Speed> v = 60.0<mi/h>\n'
                               'print(v.to(km/h))', IMPERIAL))
    assert out[0].startswith('96.56'), out


def test_a_product_no_kind_names_is_an_error(tmp_path):
    text = errors_of_kinds(tmp_path, source('double<Units.Speed> v = 1.0<m/s>\n'
                                      'print(v * v)'))
    assert 'no kind of unit is made of them' in text, text


def test_a_speed_is_not_a_distance(tmp_path):
    text = errors_of_kinds(tmp_path, source('double<Units.Distance> d = 5.0<km/h>'))
    assert 'another kind is never converted' in text, text


def test_combined_units_take_double(tmp_path):
    text = errors_of_kinds(tmp_path, source('int<Units.Distance<m>> d = 100<m>\n'
                                      'int<Units.Time<s>> t = 10<s>\n'
                                      'print(d / t)'))
    assert 'combined units take double values' in text, text


# ---- temperatures (72.11h, D.370) -------------------------------------------------------------------------------

def test_a_temperature_converted_with_its_offset(tmp_path):
    out = run(tmp_path, source('double<Units.Temperature> t = 100.0<degC>\n'
                               'print(t.to(degF))\n'
                               'print(t.to(K))\n'
                               'double<Units.Temperature<degC>> c = 32.0<degF>\n'
                               'print(c)'), convert='auto')
    assert out == ['212 degF', '373.15 K', '0 degC'], out


def test_a_point_plus_a_change_is_a_point(tmp_path):
    out = run(tmp_path, source('double<Units.Temperature<degC>> today = 20.0<degC>\n'
                               'double<Units.TemperatureChange<degC>> rise = 5.0<degC>\n'
                               'double<Units.Temperature<degC>> later = today + rise\n'
                               'print(later)\n'
                               'double<Units.Temperature<degC>> warmer = today + 3.0<degC>\n'
                               'print(warmer)'))
    assert out == ['25 degC', '23 degC'], out


def test_two_points_make_a_change(tmp_path):
    out = run(tmp_path, source('double<Units.Temperature<degC>> a = 25.0<degC>\n'
                               'double<Units.Temperature<degC>> b = 20.0<degC>\n'
                               'double<Units.TemperatureChange<degC>> d = a - b\n'
                               'print(d)\n'
                               'double<Units.TemperatureChange> f = d\n'
                               'print(f.to(degF))'))
    assert out == ['5 degC', '9 degF'], out


def test_a_point_plus_a_point_is_an_error(tmp_path):
    text = errors_of_kinds(tmp_path, source('double<Units.Temperature<degC>> a = 20.0<degC>\n'
                                      'double<Units.Temperature<degC>> b = 20.0<degC>\n'
                                      'print(a + b)'))
    assert 'a point plus a point means nothing' in text, text


def test_a_change_is_not_a_point(tmp_path):
    text = errors_of_kinds(tmp_path, source('double<Units.Temperature<degC>> a = 20.0<degC>\n'
                                      'double<Units.TemperatureChange<degC>> d = a'))
    assert 'another kind is never converted' in text, text


# ---- null both ways (Rule 4b) -----------------------------------------------------------------------------------

class_header = ('class Trip\n'
                '    public double<Units.Speed> speed = 0.0<km/h>\n'
                '    public Trip()\n'
                '        speed = 0.0<km/h>\n\n')


def test_null_both_ways(tmp_path):
    out = run(tmp_path, source('Trip trip = null\n'
                               'try\n'
                               '    print(trip.speed.to(m/s))\n'
                               'catch NullError e\n'
                               '    print("caught")\n'
                               'Trip safe = null\n'
                               'if safe is not null\n'
                               '    print(safe.speed.to(m/s))\n'
                               'else\n'
                               '    print("none")', class_header))
    assert out == ['caught', 'none'], out


def test_a_kind_without_a_base_unit_is_an_error_not_a_crash(tmp_path):
    text = errors_of(tmp_path, source('double<Units.Speed<km/h>> v = 60.0<km/h>\n'
                                      'double<Units.Distance> d = v * 30.0<min>',
                                      'enum Time extends Units\n    min(60.0)\n    h(3600.0)\n\n'
                                      'enum Speed extends Units\n    per(Distance, Time)\n\n'))
    assert 'Units.Time has no unit of factor 1.0' in text, text
