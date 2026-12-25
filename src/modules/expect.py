"""Tests for a DSL's author (72.16e, D.388): `python main.py app.fusion --expand --expect expected.txt`.

The program is checked as a build does - nothing is built, so a test never reaches the program shipped. Then:

- **the expansion** (`--expand`'s listing, 72.16b) is compared with the file named - lines kept beside the tests,
  written once by `--expand` and checked by eye; spaces between the columns don't count;
- **`// expect error: text`** at the end of a line of the main file - that line must have an error containing the
  text, and every error must be expected. Without a file after `--expect`, only these are checked.

Each difference is one line; the result 0 when everything matches, 1 when not.
"""

import difflib
import os
import re
from typing import List, Optional, Tuple

_EXPECT = re.compile(r'//\s*expect error:\s*(.+?)\s*$')


def expected_errors(source: str) -> List[Tuple[int, str]]:
    """(line, text) for each `// expect error: text` in the source."""
    found = []
    for number, line in enumerate(source.splitlines(), start=1):
        match = _EXPECT.search(line)
        if match:
            found.append((number, match.group(1)))
    return found


def _same(a: str, b: str) -> bool:
    return os.path.normcase(os.path.abspath(a)) == os.path.normcase(os.path.abspath(b))


def _message(error) -> str:
    return getattr(error, 'message', None) or str(error)


def _place(error):
    """Where an error is - its location, or a parser error's token's."""
    found = getattr(error, 'location', None)
    if found is None and getattr(error, 'token', None) is not None:
        found = getattr(error.token, 'location', None)
    return found


def check_errors(expected: List[Tuple[int, str]], errors: list, source_path: str) -> List[str]:
    """The differences between the errors expected and those found - one line each."""
    problems, used = [], set()
    name = os.path.basename(source_path)
    for line, text in expected:
        hit = None
        for k, error in enumerate(errors):
            location = _place(error)
            if k in used or location is None or getattr(location, 'line', None) != line \
                    or not _same(str(getattr(location, 'filename', '') or ''), source_path):
                continue
            if text in _message(error):
                hit = k
                break
        if hit is None:
            on_line = [_message(e) for e in errors if getattr(_place(e), 'line', None) == line]
            got = f" - its error: {on_line[0]}" if on_line else " - no error there"
            problems.append(f"{name}:{line}: expected an error with '{text}'{got}")
        else:
            used.add(hit)
    for k, error in enumerate(errors):
        if k not in used:
            problems.append(f"not expected: {error}")
    return problems


def _plain(line: str) -> str:
    return ' '.join(line.split())


def check_expansion(lines: List[str], expect_path: str) -> List[str]:
    """The differences between `--expand`'s lines and the file - a short diff, spaces between columns ignored."""
    try:
        with open(expect_path, encoding='utf-8') as f:
            wanted = [_plain(line) for line in f.read().splitlines() if line.strip()]
    except OSError as e:
        return [f"Can't read {expect_path}: {e.strerror}"]
    got = [_plain(line) for line in lines]
    if got == wanted:
        return []
    diff = difflib.unified_diff(wanted, got, fromfile=f"{expect_path} (expected)", tofile="--expand (now)",
                                n=0, lineterm='')
    return [line for line in diff if not line.startswith('@@')]


def run_expect(source_path: str, expect_path: Optional[str], config) -> int:
    """Check the program, compare; print the result. 0 - all as expected, 1 - not."""
    from src.modules.expand import expansion_lines
    from src.modules.loader import load_program, make_file_parser
    from src.semantic import SemanticAnalyzer
    with open(source_path, encoding='utf-8') as f:
        source = f.read()
    errors, program, analyzed = [], None, False
    parse = make_file_parser(config, source_path)
    try:
        program = parse(source, source_path)
        program, import_errors = load_program(source_path, program, parse, config.libraries,
                                              config.library_versions)
        errors.extend(import_errors)
        if not import_errors:
            analyzer = SemanticAnalyzer.for_project(config)
            analyzer.analyze(program)
            errors.extend(analyzer.get_errors())
            analyzed = True
    except Exception as e:                    # a lexer or parser error - the first one only; it has a place
        if _place(e) is None:
            raise
        errors.append(e)
    problems = check_errors(expected_errors(source), errors, source_path)
    if expect_path:
        if analyzed:
            problems.extend(check_expansion(expansion_lines(program, source_path), expect_path))
        else:
            problems.append(f"the expansion not compared - the program stopped before it was checked")
    name = os.path.basename(source_path)
    if problems:
        for line in problems:
            print(line)
        print(f"[FAIL] {name}: {len(problems)} difference(s) from what was expected")
        return 1
    parts = [f"{len(expected_errors(source))} expected error(s) found"]
    if expect_path:
        parts.insert(0, f"the expansion matches {os.path.basename(expect_path)}")
    print(f"[OK] {name}: " + ', '.join(parts))
    return 0
