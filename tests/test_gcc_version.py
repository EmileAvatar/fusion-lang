"""Tests for HP.1 (Q.246 A) - Fusion needs GCC 14 or newer.

int256 is C23's `_BitInt(256)`, and decimal works in it; every program's C carries the runtime, so a GCC without
`_BitInt` (GCC 13 and older) used to fail on hello world with many errors. Now the runtime stops at one line, and the
build shows it alone, naming the GCC found. There is no older GCC here, so `-DFUSION_NO_BITINT` takes the same path.
"""

import json
import os
import subprocess
import sys

import main as fusion_main

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HELLO = 'void function main()\n    print("hello")\n'


def _c_file(tmp_path, source=HELLO):
    """The C the compiler writes for `source` (main.py builds it; the .c stays beside the source)."""
    src = tmp_path / 'hello.fusion'
    src.write_text(source, encoding='utf-8')
    done = subprocess.run([sys.executable, os.path.join(ROOT, 'main.py'), str(src)], capture_output=True, text=True,
                          cwd=str(tmp_path))
    assert done.returncode == 0, done.stdout + done.stderr
    return tmp_path / 'hello.c'


def _old_gcc(monkeypatch):
    """main.py's GCC runs as one without _BitInt would."""
    real = subprocess.run

    def run(cmd, *args, **kwargs):
        if cmd[0] == 'gcc' and '-dumpfullversion' not in cmd:
            cmd = [cmd[0], '-DFUSION_NO_BITINT'] + list(cmd[1:])
        return real(cmd, *args, **kwargs)
    monkeypatch.setattr(fusion_main.subprocess, 'run', run)


def test_this_gcc_has_bitint_and_hello_runs(tmp_path):
    c_file = _c_file(tmp_path)
    exe = tmp_path / 'hello.exe'
    built = subprocess.run(['gcc', str(c_file), '-o', str(exe), '-lm'], capture_output=True, text=True)
    assert built.returncode == 0, built.stderr
    assert subprocess.run([str(exe)], capture_output=True, text=True).stdout == 'hello\n'


def test_without_bitint_gcc_gives_one_error_only(tmp_path):
    c_file = _c_file(tmp_path)
    built = subprocess.run(['gcc', '-DFUSION_NO_BITINT', str(c_file), '-o', str(tmp_path / 'x.exe'), '-lm'],
                           capture_output=True, text=True)
    assert built.returncode != 0
    errors = [line for line in built.stderr.splitlines() if ': error:' in line]     # warnings may follow; not shown
    assert len(errors) == 1, built.stderr
    assert 'FUSION_NEEDS_GCC14' in errors[0]


def test_the_build_shows_the_clear_line_with_the_gcc_found(tmp_path, monkeypatch, capsys):
    c_file = _c_file(tmp_path)
    _old_gcc(monkeypatch)
    assert fusion_main.compile_c_to_executable(str(c_file), str(tmp_path / 'x.exe')) == 1
    shown = capsys.readouterr()
    text = shown.out + shown.err
    assert 'Fusion needs GCC 14 or newer (C23 _BitInt, for int256 and decimal) - found GCC ' in text
    assert fusion_main._gcc_version() in text
    assert 'a compiler bug' not in text                 # not reported as Fusion's own fault
    assert '#error' not in text                         # GCC's own lines left out


def test_the_clear_line_as_json(tmp_path, monkeypatch, capsys):
    from src.utils.diagnostics import Reporter
    c_file = _c_file(tmp_path)
    _old_gcc(monkeypatch)
    assert fusion_main.compile_c_to_executable(str(c_file), str(tmp_path / 'x.exe'), Reporter('json')) == 1
    lines = [json.loads(line) for line in capsys.readouterr().out.splitlines() if line.startswith('{')]
    assert len(lines) == 1
    assert lines[0]['severity'] == 'error' and 'GCC 14 or newer' in lines[0]['message']


def test_a_decimal_program_also_builds_with_this_gcc(tmp_path):
    c_file = _c_file(tmp_path, 'void function main()\n    decimal d = 1.5d * 2.25d\n    print("{d}")\n')
    exe = tmp_path / 'hello.exe'
    built = subprocess.run(['gcc', str(c_file), '-o', str(exe), '-lm'], capture_output=True, text=True)
    assert built.returncode == 0, built.stderr
    assert subprocess.run([str(exe)], capture_output=True, text=True).stdout.strip() == '3.375'
