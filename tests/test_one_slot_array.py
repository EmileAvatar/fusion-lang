"""Task 61.1a - a one-slot array read as a value (D.236).

    int[1] best = [7]
    int next = best + 1         // best[0] - read where a single value is expected
    best[0] = 9                 // a write names the slot - `best = 9` is an error

Only an array of one dimension written `int[1]`; reading only. Every program runs under the leak check.
"""
from tests.test_end_to_end import compile_and_run
from tests.test_structs import errors_of, main


def run(body: str, top: str = '') -> list:
    code, out, err = compile_and_run(top + main(body))
    assert code == 0, out + err
    return [line for line in out.strip().splitlines() if not line.startswith('[freed')]


def test_read_in_an_expression_a_declaration_and_an_assignment():
    assert run('int[1] best = [7]\nint a = best + 1\nint m = -best\nint n = 0\nn = best\n'
               'bool same = best == 7\nprint("{a} {m} {n} {same}")') == ['8 -7 7 true']


def test_read_in_an_interpolation():
    assert run('int[1] best = [7]\nprint("best {best}")') == ['best 7']


def test_passed_to_a_value_parameter_and_an_array_parameter():
    top = 'int function twice(int n) : n * 2\n\nint function count(int[] a) : a.length\n\n'
    assert run('int[1] best = [7]\nint t = twice(best)\nint c = count(best)\nprint("{t} {c}")', top) == ['14 1']


def test_returned_and_put_into_another_array():
    top = 'int function give()\n    int[1] k = [41]\n    return k\n\n'
    assert run('int[1] best = [7]\nint[3] xs = [1, 2, 3]\nxs[2] = best\nint x = xs[2]\nint g = give()\n'
               'print("{x} {g}")', top) == ['7 41']


def test_a_condition_and_a_write_through_the_slot():
    assert run('bool[1] ok = [true]\nif ok\n    print("yes")\nint[1] best = [7]\nbest[0] = 10\n'
               'print("{best}")') == ['yes', '10']


def test_a_one_slot_array_of_objects_null_without_and_with_a_check():
    top = 'class Box\n    public int size = 3\n\n'
    body = ('Box[1] one = [null]\ntry\n    int s = one.size\n    print("{s}")\ncatch NullError e\n'
            '    print("null caught")\nint none = one?.size ?? 0\none[0] = Box()\nint s2 = one?.size ?? 0\n'
            'print("{none} {s2}")')
    assert run(body, top) == ['null caught', '0 3']


# ---- what stays an error ----

def test_a_write_without_the_slot():
    assert "'best' is a one-slot array - it is read as its slot, but a write names the slot: best[0] = ... " \
           "(D.236)" in errors_of(main('int[1] best = [7]\nbest = 9'))


def test_an_array_whose_size_is_not_written():
    assert 'Cannot assign int[1] to variable of type int' in errors_of(main('int[] g = [7]\nint v = g'))


def test_a_growable_array():
    assert 'Cannot assign int:[] to variable of type int' in errors_of(main('int:[1] h = [7]\nint v = h'))


def test_an_array_of_two_dimensions():
    assert 'Cannot assign int[1][1] to variable of type int' in errors_of(main('int[1][1] m = [[7]]\nint v = m'))
