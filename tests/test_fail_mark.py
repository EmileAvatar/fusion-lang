"""Task 67.3 - `?` after a call (FUN.010, D.269).

    string n = loadName(key)?            // a mark: the error may leave here - it changes nothing (D.062)
    string a = loadName(key) ? "guest"   // a default: the error dropped, the default used - [errors] fallback

The mark is optional; `[errors] markFailing = true` makes it required - a call of the program's own that can fail,
unmarked, not captured, not in a try, is a warning (an error in strict mode). A mark on a call that can't fail is a
warning. The default is off by default (a compile error) - for a value that must always be there. `c ? a : b` (the
conditional) and `?.` are unchanged. Every program runs under the leak check.
"""
import os
import subprocess
import sys
from pathlib import Path

from src.config.project_config import ErrorsConfig
from tests.test_end_to_end import compile_and_run

ROOT = Path(__file__).resolve().parent.parent

LOAD = '''string, Error function loadName(string key)
    if key == ""
        return Error("no key")
    return "name-" + key

int, Error function parsePort(string text)
    if text == ""
        return Error("no port")
    return 8000 + len(text)

'''

FALLBACK_ON = {'errors_config': ErrorsConfig(fallback=True)}


def lines(text: str) -> list:
    return [line for line in text.strip().splitlines() if line.strip() and not line.startswith('[freed')]


def compile_source(tmp_path, source: str, settings: str = None):
    (tmp_path / 'prog.fusion').write_text(source, encoding='utf-8')
    if settings is not None:
        (tmp_path / 'settings.toml').write_text(settings, encoding='utf-8')
    return subprocess.run([sys.executable, str(ROOT / 'main.py'), 'prog.fusion'], cwd=tmp_path,
                          capture_output=True, text=True, env=dict(os.environ, FUSION_NO_LOG='1'))


# ---------------------------------------------------------------- the mark

def test_the_mark_passes_the_value_on():
    code, out, err = compile_and_run(LOAD + '''string, Error function greet(string key)
    string n = loadName(key)?
    return "hello " + n

void function main()
    print(greet("a")?)
    int p = parsePort("abc")?
    print("{p}")
''')
    assert code == 0, err
    assert lines(out) == ['hello name-a', '8003']


def test_the_mark_lets_the_error_go_on():
    code, out, err = compile_and_run(LOAD + '''string, Error function greet(string key)
    string n = loadName(key)?
    return "hello " + n

void function main()
    string g, Error e = greet("")
    print("captured: {e}")
    print(greet(""))
''')
    assert code == 1
    assert lines(out) == ['captured: no key']
    assert lines(err) == ['Error at test.fusion:3: no key', '  at loadName (test.fusion:3)',
                          '  at greet (test.fusion:12)', '  at main (test.fusion:18)']


def test_a_mark_on_a_call_that_cannot_fail_is_a_warning(tmp_path):
    result = compile_source(tmp_path, '''bool function yes(int x)
    return x > 0

void function main()
    bool t = yes(3)?
    print("{t}")
''')
    assert result.returncode == 0, result.stderr
    assert "prog.fusion:5:14: warning: '?' after a call that can't fail" in result.stderr
    assert "fix: remove the '?'" in result.stderr


def test_mark_failing_wants_every_unmarked_call_marked(tmp_path):
    result = compile_source(tmp_path, LOAD + '''string, Error function greet(string key)
    string n = loadName(key)
    return "hello " + n

void function main()
    print(greet("a")?)
    try
        print(greet("b"))
    catch Error e
        print("{e}")
    string g, Error e2 = greet("")
    print(greet("c"))
''', settings='[errors]\nmarkFailing = true\n')
    assert result.returncode == 0, result.stderr
    warnings = [line for line in result.stderr.splitlines() if ': warning: ' in line]
    assert warnings == [
        "prog.fusion:12:16: warning: 'loadName' can fail and its error leaves here unmarked ([errors] markFailing)",
        "prog.fusion:22:11: warning: 'greet' can fail and its error leaves here unmarked ([errors] markFailing)"]


def test_mark_failing_in_strict_mode_is_an_error(tmp_path):
    result = compile_source(tmp_path, LOAD + '''void function main()
    print(loadName("a"))
''', settings='[errors]\nmarkFailing = true\n\n[safety]\nmode = "strict"\n')
    assert result.returncode == 1
    assert 'errors in strict mode' in result.stderr


def test_without_mark_failing_nothing_is_asked(tmp_path):
    result = compile_source(tmp_path, LOAD + '''void function main()
    print(loadName("a"))
''')
    assert result.returncode == 0, result.stderr
    assert ': warning: ' not in result.stderr


# ---------------------------------------------------------------- the default

def test_the_default_when_the_call_failed():
    code, out, err = compile_and_run(LOAD + '''void function main()
    string a = loadName("x") ? "guest"
    string b = loadName("") ? "guest"
    print("{a} {b}")
    int p = parsePort("") ? 80
    int q = parsePort("abc") ? 80
    print("{p} {q}")
    print(loadName("") ? "inline")
''', analyzer_options=FALLBACK_ON)
    assert code == 0, err
    assert lines(out) == ['name-x guest', '80 8003', 'inline']


def test_a_default_nested_and_in_an_expression():
    code, out, err = compile_and_run(LOAD + '''void function main()
    string c = loadName(loadName("") ? "") ? "nested"
    print(c)
    bool big = (parsePort("ab") ? 0) > 8000
    print(big ? "big" : "small")
    for key in ["a", "", "b"]
        print(loadName(key) ? "none")
''', analyzer_options=FALLBACK_ON)
    assert code == 0, err
    assert lines(out) == ['nested', 'big', 'name-a', 'none', 'name-b']


def test_a_failing_default_goes_on_as_any_error():
    code, out, err = compile_and_run(LOAD + '''void function main()
    try
        string a = loadName("") ? loadName("")
        print(a)
    catch Error e
        print("caught: {e}")
''', analyzer_options=FALLBACK_ON)
    assert code == 0, err
    assert lines(out) == ['caught: no key']


def test_a_default_with_null_and_without_a_check():
    # Rule 4b: the call may give null without failing - a `.` on it is a NullError that catch handles; with ?. and
    # ?? the code runs on
    source = '''class Car
    public string name = "Dawn"

Car, Error function findCar(string key)
    if key == ""
        return Error("no key")
    if key == "none"
        return null
    return Car()

void function main()
    Car a = findCar("none") ? Car()
    print(a?.name ?? "no car")
    Car b = findCar("") ? Car()
    print(b?.name ?? "no car")
    try
        print(a.name)
    catch NullError e
        print("null")
'''
    code, out, err = compile_and_run(source, analyzer_options=FALLBACK_ON)
    assert code == 0, err
    assert lines(out) == ['no car', 'Dawn', 'null']


def test_the_default_is_off_unless_set(tmp_path):
    result = compile_source(tmp_path, LOAD + '''void function main()
    string a = loadName("x") ? "guest"
    print(a)
''')
    assert result.returncode == 1
    assert "error: A default after a call ('f() ? value') is off for this project" in result.stderr
    assert 'set [errors] fallback = true' in result.stderr


def test_the_default_turned_on_in_settings(tmp_path):
    result = compile_source(tmp_path, LOAD + '''void function main()
    string a = loadName("") ? "guest"
    print(a)
''', settings='[errors]\nfallback = true\n')
    assert result.returncode == 0, result.stderr


def test_the_default_must_have_the_call_s_type(tmp_path):
    result = compile_source(tmp_path, LOAD + '''void function main()
    string a = loadName("x") ? 5
    print(a)
''', settings='[errors]\nfallback = true\n')
    assert result.returncode == 1
    assert "The default after '?' must be a string" in result.stderr


def test_no_default_after_a_call_that_gives_nothing(tmp_path):
    result = compile_source(tmp_path, '''Error function save(string s)
    if s == ""
        return Error("empty")

void function main()
    save("x") ? 1
''', settings='[errors]\nfallback = true\n')
    assert result.returncode == 1
    assert "'? value' after a call that gives nothing" in result.stderr


# ---------------------------------------------------------------- `? :` unchanged

def test_the_conditional_still_works_after_a_call():
    code, out, err = compile_and_run('''bool function ready(int x)
    return x > 1

void function main()
    int n = ready(3) ? 1 : 2
    string s = ready(0) ? "yes" : "no"
    print("{n} {s}")
''')
    assert code == 0, err
    assert lines(out) == ['1 no']
