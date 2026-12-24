"""`python main.py app.fusion --expand` (72.16b, D.386): each notation and builder block the program uses, and the
Fusion it became - one line each, by file and line. A DSL never hides what runs.

    main.fusion:5   10% over 100m                   ->  Discount(10, 100m)
    main.fusion:7   block building shop (Store)     ->  shop.add, shop.items

Fusion's own library files are left out; the program's modules are shown.
"""

import os
from typing import List

_STDLIB = os.path.join('src', 'stdlib')


def _ours(filename: str) -> bool:
    return bool(filename) and _STDLIB not in os.path.normpath(filename)


def _where(location, base: str) -> tuple:
    filename = getattr(location, 'filename', '') or ''
    try:
        shown = os.path.relpath(filename, base)
    except ValueError:                                  # another drive
        shown = filename
    return shown.replace('\\', '/'), getattr(location, 'line', 0), getattr(location, 'column', 0)


def expansion_lines(program, source_path: str) -> List[str]:
    """The lines `--expand` prints - sorted by file, line and column; "No notations or builder blocks" when none."""
    base = os.path.dirname(os.path.abspath(source_path))
    rows = []
    for use in getattr(program, 'notation_uses', None) or ():
        if _ours(getattr(use.location, 'filename', '')):
            rows.append((_where(use.location, base), use.written, use.became))
    for location, owner, type_name, names in getattr(program, 'builder_uses', None) or ():
        if _ours(getattr(location, 'filename', '')):
            hidden = owner.startswith('__')                 # a nested block's own object - no name in the source
            shown = f"<the new {type_name}>" if hidden else owner
            became = ', '.join(f"{shown}.{name}" for name in names) if names else '(no names of its own)'
            what = f"block building a {type_name}" if hidden else f"block building {owner} ({type_name})"
            rows.append((_where(location, base), what, became))
    if not rows:
        return ['No notations or builder blocks']
    rows = sorted(set(rows), key=lambda row: row[0])     # a List's elements may be read twice by the parser
    places = [f"{file}:{line}" for (file, line, _), _, _ in rows]
    width_place = max(len(p) for p in places)
    width_written = max(len(written) for _, written, _ in rows)
    return [f"{place.ljust(width_place)}   {written.ljust(width_written)}   ->  {became}"
            for place, (_, written, became) in zip(places, rows)]
