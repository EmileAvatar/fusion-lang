"""What differs by system, in one place for the tests, check.py and the tools (CLAUDE.md Rule 0b, 35.17b).

    from tools.system_names import built_program, EXE
    built_program(tmp_path / 'prog')          # Path('.../prog.exe') on Windows, Path('.../prog') elsewhere
    built_program('out/main.fusion')          # 'out/main.exe' / 'out/main' - a .fusion, .c or .exe name changed to the program's
"""
import os
import sys
from pathlib import PurePath

# [OS] a program's file name, as main.py writes it (main.py: exe_suffix) - windows: name.exe;
#      linux / macos / other Unix: name, no suffix. A program built by calling gcc -o NAME directly gets NAME on
#      every system, so those need no change.
EXE = '.exe' if sys.platform == 'win32' else ''

_SOURCE_SUFFIXES = ('.fusion', '.c', '.exe')


def built_program(path):
    """The program main.py builds for `path` - a source (.fusion / .c), an .exe name or a bare name; a Path gives a
    Path back, a str a str."""
    if isinstance(path, PurePath):
        base = path.with_suffix('') if path.suffix in _SOURCE_SUFFIXES else path
        return base.with_name(base.name + EXE)
    root, suffix = os.path.splitext(path)
    return (root if suffix in _SOURCE_SUFFIXES else path) + EXE
