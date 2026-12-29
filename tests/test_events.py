"""Task 68.4 - events (MOD.007, D.277): files/Classes.md section 8c, one test per row of its table.

    public event (Button) : void clicked     a list of handlers - (Button) -> void too
    ok.clicked += f / -= f                    add / take off a handler
    clicked(this)                             the class fires it: each handler, in the order added

Each program is built with the leak check (exit 3 / 4 / 5: a string or object never freed or freed twice).
"""
import os
import subprocess
import sys
from pathlib import Path
from tools.system_names import built_program

ROOT = Path(__file__).resolve().parent.parent

TYPES = '''class Button
    public string label = "OK"
    public event (Button) : void clicked
    private event (int) -> void hidden
    protected event (int) -> void inner

    public void function press()
        clicked(this)

void function sayHello(Button b)
    print("hello {b.label}")

void function logPress(Button b)
    print("log {b.label}")

void function once(Button b)
    print("once")
    b.clicked -= once

void function count(int n)
    print("{n}")

'''


def build(tmp_path, body: str, types: str = TYPES):
    (tmp_path / 'prog.fusion').write_text(types + 'void function main()\n' + body, encoding='utf-8')
    return subprocess.run([sys.executable, str(ROOT / 'main.py'), 'prog.fusion'], cwd=tmp_path,
                          capture_output=True, text=True, env=dict(os.environ, FUSION_NO_LOG='1'))


def run(tmp_path, body: str, types: str = TYPES):
    built = build(tmp_path, body, types)
    assert built.returncode == 0, built.stdout + built.stderr
    exe = str(tmp_path / 'leak.exe')
    gcc = subprocess.run(['gcc', '-Wall', '-DFUSION_LEAK_CHECK', str(tmp_path / 'prog.c'), '-o', exe, '-lm'],
                         capture_output=True, text=True)
    assert gcc.returncode == 0 and 'warning' not in gcc.stderr, gcc.stderr
    ran = subprocess.run([exe, '--headless'], capture_output=True, text=True)
    assert ran.returncode == 0, ran.stdout + ran.stderr
    return ran.stdout.splitlines()


def errors(tmp_path, body: str, types: str = TYPES) -> str:
    built = build(tmp_path, body, types)
    assert built.returncode == 1, built.stdout
    return built.stderr


OK = '    Button ok = Button()\n'


def test_1_add_a_function_and_a_lambda(tmp_path):
    body = OK + '    ok.clicked += sayHello\n    ok.clicked += func(Button b) : print("lambda {b.label}")\n    ok.press()\n'
    assert run(tmp_path, body) == ['hello OK', 'lambda OK']


def test_2_no_handlers_nothing_happens(tmp_path):
    assert run(tmp_path, OK + '    ok.press()\n    print("done")\n') == ['done']


def test_3_in_the_order_added(tmp_path):
    body = OK + '    ok.clicked += logPress\n    ok.clicked += sayHello\n    ok.press()\n'
    assert run(tmp_path, body) == ['log OK', 'hello OK']


def test_4_take_off(tmp_path):
    body = OK + ('    ok.clicked += sayHello\n    ok.clicked += logPress\n    ok.clicked -= sayHello\n'
                 '    ok.clicked -= sayHello\n    ok.press()\n')
    assert run(tmp_path, body) == ['log OK']


def test_5_added_twice(tmp_path):
    body = OK + ('    ok.clicked += sayHello\n    ok.clicked += sayHello\n    ok.press()\n'
                 '    ok.clicked -= sayHello\n    ok.press()\n')
    assert run(tmp_path, body) == ['hello OK', 'hello OK', 'hello OK']


def test_6_taken_off_while_it_runs(tmp_path):
    body = OK + '    ok.clicked += once\n    ok.clicked += logPress\n    ok.press()\n    ok.press()\n'
    assert run(tmp_path, body) == ['once', 'log OK', 'log OK']


def test_7_only_the_class_fires_it(tmp_path):
    big = 'class Big inherits Button\n    public void function boom()\n        clicked(this)\n\n'
    message = errors(tmp_path, OK + '    ok.clicked(ok)\n', TYPES + big)
    assert "Only Button fires its event 'clicked'" in message
    assert message.count("Only Button fires") == 2           # Big's boom() too


def test_8_not_a_value(tmp_path):
    assert "is changed with += (add a handler) and -= (take one off)" in errors(
        tmp_path, OK + '    ok.clicked = sayHello\n')
    assert "Event 'clicked' of class 'Button' isn't a value" in errors(tmp_path, OK + '    print(ok.clicked)\n')


def test_9_a_handler_of_another_type(tmp_path):
    assert "A handler of event 'clicked' takes (Button) -> void - got (int) -> void" in errors(
        tmp_path, OK + '    ok.clicked += count\n')


def test_10_private_and_protected(tmp_path):
    assert "Event 'hidden' of class 'Button' is private" in errors(tmp_path, OK + '    ok.hidden += count\n')
    assert "Event 'inner' of class 'Button' is protected" in errors(tmp_path, OK + '    ok.inner += count\n')


def test_11_declarations_that_dont_fit(tmp_path):
    types = 'class A\n    public event (int) -> int changed\n\n'
    assert "Event 'changed': its handlers return nothing" in errors(tmp_path, '    print("a")\n', types)
    types = 'class A\n    public static event (int) -> void changed\n\n'
    assert "An event takes only public / private / internal / protected before it" in errors(
        tmp_path, '    print("a")\n', types)


def test_12_a_null_object(tmp_path):
    body = '    Button gone = null\n    try\n        gone.clicked += sayHello\n    catch NullError e\n        print("caught")\n'
    assert run(tmp_path, body) == ['caught']


def test_13_a_lambda_reading_a_local_waits_for_closures(tmp_path):
    body = OK + '    string name = "x"\n    ok.clicked += func(Button b) : print(name)\n'
    assert "closures" in errors(tmp_path, body)


def test_the_showcase_sample_runs(tmp_path):
    source = (ROOT / 'files' / 'showcase' / 'Events.fusion').read_text(encoding='utf-8')
    (tmp_path / 'prog.fusion').write_text(source, encoding='utf-8')
    built = subprocess.run([sys.executable, str(ROOT / 'main.py'), 'prog.fusion'], cwd=tmp_path,
                           capture_output=True, text=True, env=dict(os.environ, FUSION_NO_LOG='1'))
    assert built.returncode == 0, built.stdout + built.stderr
    ran = subprocess.run([str(built_program(tmp_path / 'prog')), '--headless'], capture_output=True, text=True)
    assert ran.stdout.splitlines() == ['[OK pressed]', '[OK pressed]', 'hello from OK', 'log: OK was pressed',
                                       'a lambda sees OK', '[OK pressed]', 'log: OK was pressed', 'a lambda sees OK']
