"""Task 67.1 - every error carries a stack trace (FUN.013).

    int function divide(int a, int b) : a / b
    ...
    catch Error e
        print(e.trace)            // at divide (shop.fusion:2) / at average (shop.fusion:6) / at report (...)

Each function the error passes adds its line - the statement it was at - innermost first; an error nobody catches
prints it under its message. A rethrown error keeps its first trace and adds the new lines. At most 64 lines, then
"... N more". `[errors] stackTraces = false`: none kept, no cost. Every program runs under the leak check.
"""
import os
import subprocess
import sys
import tempfile
from pathlib import Path

from tests.test_end_to_end import compile_and_run

ROOT = Path(__file__).resolve().parent.parent

CHAIN = '''int function divide(int a, int b) {
    return a / b
}

int function average(int total, int count) {
    return divide(total, count)
}
'''


def lines(text: str) -> list:
    return [line for line in text.strip().splitlines() if line.strip() and not line.startswith('[freed')]


def test_an_uncaught_error_prints_its_trace():
    code, out, err = compile_and_run('''void function fail() {
    throw Error("stop here")
}

void function outer() {
    fail()
}

void function main() {
    outer()
}
''')
    assert code == 1
    assert lines(err) == ['Error at test.fusion:2: stop here',
                          '  at fail (test.fusion:2)',
                          '  at outer (test.fusion:6)',
                          '  at main (test.fusion:10)']


def test_a_caught_run_time_error_has_its_trace():
    code, out, err = compile_and_run(CHAIN + '''
void function main() {
    try {
        int x = average(10, 0)
        print("{x}")
    } catch Error e {
        print(e.message)
        print(e.trace)
    }
}
''')
    assert code == 0, err
    assert lines(out) == ['10 / 0: division by zero',
                          'at divide (test.fusion:2)',
                          'at average (test.fusion:6)',
                          'at main (test.fusion:11)']


def test_stack_trace_is_the_long_name():
    code, out, err = compile_and_run(CHAIN + '''
void function main() {
    try {
        int x = average(1, 0)
        print("{x}")
    } catch Error e {
        bool same = e.stackTrace == e.trace
        print("{same}")
    }
}
''')
    assert code == 0, err
    assert lines(out) == ['true']


def test_a_rethrown_error_keeps_its_first_trace():
    code, out, err = compile_and_run(CHAIN + '''
int function safe(int t) {
    try {
        return average(t, 0)
    } catch Error e {
        throw e
    }
}

void function main() {
    try {
        int x = safe(3)
        print("{x}")
    } catch Error e {
        print(e.trace)
    }
}
''')
    assert code == 0, err
    assert lines(out) == ['at divide (test.fusion:2)',
                          'at average (test.fusion:6)',
                          'at safe (test.fusion:11)',
                          'at safe (test.fusion:13)',
                          'at main (test.fusion:19)']


def test_a_lambda_is_named_in_the_trace():
    code, out, err = compile_and_run(CHAIN + '''
void function main() {
    (int) : int half = func(int x) : divide(x, 0)
    try {
        int y = half(4)
        print("{y}")
    } catch Error e {
        print(e.trace)
    }
}
''')
    assert code == 0, err
    trace = lines(out)
    assert trace[0] == 'at divide (test.fusion:2)'
    assert trace[1].startswith('at main (a lambda) (test.fusion:10)')
    assert trace[-1] == 'at main (test.fusion:12)'


def test_a_deep_trace_is_capped():
    code, out, err = compile_and_run('''int function down(int n) {
    if n == 0 {
        throw Error("bottom")
    }
    return down(n - 1)
}

void function main() {
    try {
        int x = down(100)
        print("{x}")
    } catch Error e {
        print(e.trace)
    }
}
''')
    assert code == 0, err
    trace = lines(out)
    assert len(trace) == 65                       # 64 lines, then how many more
    assert trace[0] == 'at down (test.fusion:3)'
    assert trace[1] == 'at down (test.fusion:5)'
    assert trace[-1] == '... 38 more'             # 102 in all: down 101 times, then main


def test_an_error_returned_has_its_trace():
    """`return Error(...)`: its first line the return, then where it was captured."""
    code, out, err = compile_and_run('''int, Error function parse(string s) {
    if s == "" {
        return Error("empty")
    }
    return 1
}

void function main() {
    int n, Error e = parse("")
    print("[{e.message}] [{e.trace}]")
}
''')
    assert code == 0, err
    assert lines(out) == ['[empty] [at parse (test.fusion:3)', 'at main (test.fusion:9)]']


def test_a_null_error_has_a_trace_and_a_null_check_none():
    """Rule 4b: without a check the null is a NullError with its trace; with ?. the code runs on."""
    code, out, err = compile_and_run('''class Car {
    public string name = "Mini"
}

string function nameOf(Car c) {
    return c.name
}

void function main() {
    Car c = null
    try {
        print(nameOf(c))
    } catch NullError e {
        print(e.trace)
    }
    print(c?.name ?? "no car")
}
''')
    assert code == 0, err
    out_lines = lines(out)
    assert out_lines[0] == 'at nameOf (test.fusion:6)'
    assert out_lines[1] == 'at main (test.fusion:12)'
    assert out_lines[2] == 'no car'


def _run_project(settings: str, source: str) -> tuple:
    """Through main.py, with a settings.toml - the setting read as a project would."""
    with tempfile.TemporaryDirectory() as tmp:
        Path(tmp, 'settings.toml').write_text(settings, encoding='utf-8')
        Path(tmp, 'prog.fusion').write_text(source, encoding='utf-8')
        env = dict(os.environ, FUSION_NO_LOG='1')
        built = subprocess.run([sys.executable, str(ROOT / 'main.py'), 'prog.fusion'], cwd=tmp,
                               capture_output=True, text=True, env=env)
        if built.returncode != 0:
            return built.returncode, built.stdout, built.stderr
        ran = subprocess.run([str(Path(tmp, 'prog.exe')), '--headless'], cwd=tmp, capture_output=True, text=True,
                             stdin=subprocess.DEVNULL)
        return ran.returncode, ran.stdout, ran.stderr


PROGRAM = CHAIN + '''
void function main() {
    try {
        int x = average(1, 0)
        print("{x}")
    } catch Error e {
        print("[{e.trace}]")
    }
    int y = average(2, 0)
}
'''


def test_the_setting_off_keeps_no_trace():
    code, out, err = _run_project('[errors]\nstackTraces = false\n', PROGRAM)
    assert code == 1
    assert lines(out) == ['[]']
    assert lines(err) == ['Runtime error at prog.fusion:2: 2 / 0: division by zero']


def test_the_setting_on_by_default():
    code, out, err = _run_project('[errors]\nstackTraces = true\n', PROGRAM)
    assert code == 1
    assert lines(out)[0].startswith('[at divide (prog.fusion:2)')
    assert lines(err)[1:] == ['  at divide (prog.fusion:2)', '  at average (prog.fusion:6)',
                              '  at main (prog.fusion:16)']


def test_the_setting_must_be_true_or_false():
    code, out, err = _run_project('[errors]\nstackTraces = "yes"\n', PROGRAM)
    assert code != 0
    assert 'errors.stackTraces must be true or false' in out + err
