"""Errors and warnings in one form, for people, tools and AI agents (Task 67.2, SET.009).

Every compiler error and warning - settings, lexer, parser, modules, semantic - becomes a Diagnostic and is shown as

    shop.fusion:2:9: error: Cannot assign string to variable of type int
        fix: convert the value - toInt(x) - or declare the variable as string

`--errors json` writes the same, one JSON object per line on stdout (JSON Lines):

    {"file": "shop.fusion", "line": 2, "column": 9, "severity": "error", "stage": "semantic",
     "message": "Cannot assign string to variable of type int", "fix": "convert the value ..."}

A fix comes from the error itself (an unknown name's closest match - "did you mean 'count'?") or from FIXES below,
the hints for the most common messages. Messages themselves are unchanged.
"""

import difflib
import json
import re
import sys
from dataclasses import dataclass, asdict
from typing import Iterable, List, Optional


@dataclass
class Diagnostic:
    severity: str                      # "error" or "warning"
    message: str
    file: str = ''
    line: int = 0
    column: int = 0
    stage: str = ''                    # settings, lexer, parser, modules, semantic, codegen, gcc
    fix: Optional[str] = None

    def text(self) -> str:
        where = f'{self.file}:{self.line}:{self.column}: ' if self.file and self.line else \
            (f'{self.file}: ' if self.file else '')
        shown = f'{where}{self.severity}: {self.message}'
        if self.fix:
            shown += f'\n    fix: {self.fix}'
        return shown

    def json(self) -> str:
        return json.dumps(asdict(self), ensure_ascii=True)


# The most common messages and a hint for each - matched on the message, in order; {1}, {2} are the pattern's groups
FIXES = [
    (r"(?:of type|expected) exact (money|decimal)\b",
     "an exact type takes only itself - convert the value with {1}(x)"),
    (r"(?:of type|expected) exact (\w+)",
     "an exact type takes only itself - convert the value with to{1:cap}(x)"),
    (r"Cannot assign (\w+) to variable of type (\w+)",
     "convert the value - to{2:cap}(x) - or declare the variable as {1}"),
    (r"Cannot assign (\w+) to (?:array element|a character|field) .*of type (\w+)",
     "convert the value to {2}, or change what it is stored in"),
    (r"Cannot assign to constant: '(\w+)'",
     "a const never changes - declare '{1}' with its type instead of const, or use a new name"),
    (r"Undefined variable: '(\w+)'",
     "declare '{1}' before it is used - e.g. int {1} = 0 - or check the spelling"),
    (r"Undefined function: '([\w.]+)'",
     "write the function, import the module that has it, or check the spelling"),
    (r"Unknown type '?([\w.<>]+)",
     "declare it (struct, class, enum) or import the module that has it"),
    (r"Function '(\w+)' must return (.+) on all code paths",
     "add a return at the end of '{1}', or in every branch"),
    (r"Expected the end of the line after this statement",
     "one statement per line - put the rest on a new line"),
    (r"'(\w+)' (?:was|may have been) moved to",
     "pass a copy with byVal {1}, or give '{1}' a new value before it is used again"),
    (r"Argument (\d+) to '(\w+)': expected (\w+), got (\w+)",
     "pass a {3} - convert the value, or check which argument goes where"),
    (r"Duplicate declaration of '(\w+)'",
     "use another name, or drop one of the two declarations"),
]


def fix_for(message: str) -> Optional[str]:
    for pattern, hint in FIXES:
        match = re.search(pattern, message)
        if match:
            def group(m):
                value = match.group(int(m.group(1)))
                return value[:1].upper() + value[1:] if m.group(2) else value
            return re.sub(r'\{(\d)(:cap)?\}', group, hint)
    return None


def spelling_fix(name: str, known: Iterable[str]) -> Optional[str]:
    """For an unknown name: the closest names in scope - "did you mean 'count'?"."""
    close = difflib.get_close_matches(name, [k for k in known if k != name], n=2, cutoff=0.75)
    if not close:
        return None
    return 'did you mean ' + ' or '.join(f"'{c}'" for c in close) + '?'


def _location_parts(location) -> tuple:
    if location is None:
        return '', 0, 0
    return (str(getattr(location, 'filename', '') or ''), int(getattr(location, 'line', 0) or 0),
            int(getattr(location, 'column', 0) or 0))


def from_error(error, stage: str, severity: str = 'error') -> Diagnostic:
    """A LexerError / LexerWarning / ParserError / SemanticError / anything with a message - as a Diagnostic."""
    location = getattr(error, 'location', None)
    if location is None and getattr(error, 'token', None) is not None:
        location = error.token.location                       # ParserError
    message = getattr(error, 'message', None) or str(error)
    file, line, column = _location_parts(location)
    if not file and stage == 'settings':                      # "path: what is wrong" from the settings loader
        match = re.match(r'(.+?\.(?:toml|yaml|yml|json|ini|fusion)): (.*)', message, re.S)
        if match:
            file, message = match.group(1), match.group(2)
    # A message that already says how to fix it (" - use byVal x") gets no second hint from the table
    fix = getattr(error, 'fix', None) or (None if ' - ' in message else fix_for(message))
    return Diagnostic(severity, message, file, line, column, stage, fix)


class Reporter:
    """Where diagnostics go: text on stderr (the default), or JSON Lines on stdout (`--errors json`)."""

    def __init__(self, mode: str = 'text', out=None, err=None):
        self.mode = mode
        self.out = out
        self.err = err
        self.shown: List[Diagnostic] = []

    def show(self, diagnostic: Diagnostic) -> None:
        self.shown.append(diagnostic)
        if self.mode == 'json':
            print(diagnostic.json(), file=self.out or sys.stdout, flush=True)
        else:
            print(diagnostic.text(), file=self.err or sys.stderr)

    def errors(self, items, stage: str) -> None:
        """In line order; only the first error at a place - the same error found by two passes, or one that follows
        from it ("got void" after an unknown name), would only add noise."""
        found = [item if isinstance(item, Diagnostic) else from_error(item, stage) for item in items]
        seen = {(d.file, d.line, d.column) for d in self.shown if d.severity == 'error' and d.line}
        for diagnostic in sorted(found, key=lambda d: (d.file, d.line, d.column)):
            place = (diagnostic.file, diagnostic.line, diagnostic.column)
            if diagnostic.line and place in seen:
                continue
            seen.add(place)
            self.show(diagnostic)

    def warnings(self, items, stage: str) -> None:
        for item in items:
            self.show(item if isinstance(item, Diagnostic) else from_error(item, stage, 'warning'))

    def summary(self) -> None:
        """The counts at the end, in the text form only - JSON readers count the lines."""
        if self.mode == 'json':
            return
        errors = sum(1 for d in self.shown if d.severity == 'error')
        warnings = len(self.shown) - errors
        if errors:
            print(f"\n{errors} error(s) found", file=self.err or sys.stderr)
        if warnings:
            print(f"{warnings} warning(s) found", file=self.err or sys.stderr)
