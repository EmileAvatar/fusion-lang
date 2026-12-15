"""`--settings` and `--diff` (Task 31.7, D.322, SET.030): the settings a build really uses.

Every setting of the master template (files/fusionSettings.xml) with its value and where it came from - its default,
the settings file, or a `Fusion.Settings { }` block in the program; `--diff` only those changed from their default.
The values are the ones read (`config.settings_data`, names already made canonical), so the list is exactly what
the build used.
"""
import os
from typing import List

from .settings_files import read_template

DEFAULT = 'default'


def _source_name(config, main_file: str) -> str:
    """Where the settings came from: the file's name, or the block in the program."""
    path = config.source_path or ''
    if path.endswith('(Fusion.Settings)'):
        return f'Fusion.Settings in {os.path.basename(main_file)}'
    return os.path.basename(path) if path else ''


def _text(value) -> str:
    if isinstance(value, bool):
        return 'true' if value else 'false'
    if isinstance(value, str):
        return f'"{value}"'
    return str(value)


def _same(value, default, kind: str) -> bool:
    """A value equal to its default - a choice ignores case ("Strict" is "strict"), a number its form (2 is 2.0)."""
    if isinstance(value, bool) or isinstance(default, bool):
        return value is default
    if isinstance(value, str) and isinstance(default, str):
        return value.lower() == default.lower() if kind in ('choice', 'int-or-max', 'bytes') else value == default
    if isinstance(value, (int, float)) and isinstance(default, (int, float)):
        return value == default
    return False


def settings_report(config, main_file: str, only_changed: bool = False) -> List[str]:
    """The lines `--settings` (every setting) or `--diff` (only those changed) prints."""
    source = _source_name(config, main_file)
    data = getattr(config, 'settings_data', None) or {}
    sections, settings = read_template()
    by_section = {name: [] for name in sections}
    for s in settings:
        by_section.setdefault(s.section, []).append(s)

    rows = {}                                              # section -> [(name = value, note)]
    for section, items in by_section.items():
        read = data.get(section) if isinstance(data.get(section), dict) else {}
        out = []
        for s in items:
            if s.name in read:
                value = read[s.name]
                changed = not _same(value, s.default, s.type)
                if only_changed and not changed:
                    continue
                note = f'(default {_text(s.default)})' if only_changed else source
            else:
                if only_changed:
                    continue
                value, note = s.default, DEFAULT
            out.append((f'{s.name} = {_text(value)}', note))
        if not items:                                      # [libraries]: names chosen by the project, no default
            for name, value in read.items():
                out.append((f'{name} = {_text(value)}', '(no default)' if only_changed else source))
        if out:
            rows[section] = out

    program = os.path.basename(main_file)
    origin = f' - from {source}' if source else ' - no settings file, every default'
    if only_changed:
        if not rows:
            return [f'Settings for {program}{origin}', 'every setting is at its default']
        lines = [f'Settings changed from their default for {program}{origin}']
    else:
        lines = [f'Settings for {program}{origin}']
    width = max((len(text) for out in rows.values() for text, _ in out), default=0) + 4
    for section, out in rows.items():
        lines.append(f'[{section}]')
        for text, note in out:
            lines.append(f'  {text.ljust(width)}{note}')
    return lines
