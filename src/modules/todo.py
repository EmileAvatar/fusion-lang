"""`python main.py prog.fusion --todo` (Task 69.3, D.284): comment levels 4 and 5 - what is still to do, and what is
to be removed - with file and line, from the program and each module it imports (Fusion's own library left out).

- Level 4, to do: a `// TODO` comment (or `TODO` starting a line of a `/* */` comment), and `@todo("what")`
- Level 5, deprecated: `@deprecated("why")`
"""

import os
import re
from typing import List, Tuple

from src.parser.ast_nodes import StructDecl
from .loader import ModuleLoader, make_file_parser

_TODO = re.compile(r'^\s*(?:/\*+|\*)?\s*TODO\b:?\s*(.*?)\s*(?:\*/)?\s*$')


def _comment_todos(path: str) -> List[Tuple[int, str]]:
    """`// TODO ...` (outside a string) and a `/* */` line starting `TODO` - (line, text)."""
    found = []
    in_block = False
    with open(path, encoding='utf-8') as f:
        for number, line in enumerate(f, start=1):
            text = line.rstrip('\n')
            if in_block:
                if '*/' in text:
                    in_block = False
                match = _TODO.match(text)
                if match:
                    found.append((number, match.group(1)))
                continue
            index, quoted = 0, False
            while index < len(text):
                ch = text[index]
                if ch == '\\' and quoted:
                    index += 2
                    continue
                if ch == '"':
                    quoted = not quoted
                elif not quoted and text.startswith('//', index):
                    match = re.match(r'//\s*TODO\b:?\s*(.*)$', text[index:])
                    if match:
                        found.append((number, match.group(1).strip()))
                    break
                elif not quoted and text.startswith('/*', index):
                    rest = text[index:]
                    match = _TODO.match(rest)
                    if match:
                        found.append((number, match.group(1)))
                    if '*/' not in rest[2:]:
                        in_block = True
                    break
                index += 1
    return found


def _annotated(program):
    """Each annotated declaration once per annotation: (annotation, declaration)."""
    from src.semantic.annotations import _display
    items = []
    for decl in program.declarations:
        items.append((decl, None))
        if isinstance(decl, StructDecl):
            for f in list(decl.fields) + list(getattr(decl, 'static_fields', []) or []):
                items.append((f, decl.name))
    seen = set()
    for item, owner in items:
        for mark in getattr(item, 'annotations', None) or ():
            key = (mark.location.line, mark.location.column, mark.name)
            if key in seen:
                continue
            seen.add(key)
            name = f'{owner}.{item.name.lstrip("_")}' if owner else _display(item)
            yield mark, name


def program_todo(main_file: str, config=None) -> List[str]:
    """The lines `--todo` prints."""
    parse = make_file_parser(config)
    with open(main_file, encoding='utf-8') as f:
        program = parse(f.read(), main_file)
    loader = ModuleLoader(main_file, parse, config.libraries if config is not None else None)
    loader.load(program)
    files = [(main_file, program)]
    for module_id in sorted(loader.modules):
        if not module_id.startswith('Fusion.'):
            files += loader.modules[module_id].files
    base = os.path.dirname(os.path.abspath(main_file))
    todo, deprecated = [], []
    for path, parsed in files:
        shown = os.path.relpath(os.path.abspath(path), base)
        for line, text in _comment_todos(path):
            todo.append((shown, line, f'TODO {text}'.rstrip()))
        for mark, name in _annotated(parsed):
            entry = (shown, mark.location.line, f'@{mark.name} {name}' + (f' - {mark.text()}' if mark.text() else ''))
            (todo if mark.name == 'todo' else deprecated).append(entry)
    if not todo and not deprecated:
        return ['Nothing to do: no TODO comment, @todo or @deprecated']
    lines = []
    for title, entries in (('To do (level 4)', todo), ('Deprecated - to remove (level 5)', deprecated)):
        if entries:
            lines.append(f'{title}:')
            lines += [f'  {path}:{line}: {text}' for path, line, text in sorted(entries)]
            lines.append('')
    return lines[:-1]
