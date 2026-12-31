"""Writes selfhost/codegen/settingsTable.fusion - every built setting's section, name, kind and default - from
files/fusionSettings.xml, as the Python compiler reads it (src/config/settings_files.py read_template). The
self-hosted compiler uses the table for `Fusion.Settings.name` and the `Fusion.Settings { }` block (Task 35.1f4).

    python tools/selfhost_settings.py           # write the table
    python tools/selfhost_settings.py --check   # exit 1 when the table is not current
"""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from src.config.settings_files import read_template  # noqa: E402

TABLE = os.path.join(ROOT, 'selfhost', 'codegen', 'settingsTable.fusion')


def fusion_text(text: str) -> str:
    """A Fusion string literal of the text."""
    out = text.replace('\\', '\\\\').replace('"', '\\"').replace('{', '\\{').replace('}', '\\}')
    return '"' + out + '"'


def kind_and_value(default):
    """The setting's kind as the Python compiler gives it (settings_in_code.py setting_type) and its value as text."""
    if isinstance(default, bool):
        return 'bool', 'true' if default else 'false'
    if isinstance(default, int):
        return ('int' if -2 ** 31 <= default < 2 ** 31 else 'long'), str(default)
    if isinstance(default, float):
        return 'double', repr(default)
    return 'string', str(default)


def table_text() -> str:
    sections, settings = read_template()
    lines = [
        '// Module codegen - every built setting and its default (Task 35.1f4)',
        '//',
        '// Written by tools/selfhost_settings.py from files/fusionSettings.xml - do not edit; run the tool again',
        '// when the settings change (tests/test_selfhost.py checks it is current)',
        '',
        '// One setting: its section, name, kind (bool, int, long, double, string, int-or-max) and default as text',
        'struct SettingDefault {',
        '    string section',
        '    string name',
        '    string kind',
        '    string value',
        '}',
        '',
        'List<SettingDefault> function settingDefaults() {',
        '    List<SettingDefault> all = []',
    ]
    for s in settings:
        kind, value = kind_and_value(s.default)
        if s.type == 'int-or-max':
            kind = 'int-or-max'                     # a whole number, or "max" (no limit)
        lines.append(f'    all.add(SettingDefault({fusion_text(s.section)}, {fusion_text(s.name)}, '
                     f'{fusion_text(kind)}, {fusion_text(value)}))')
    lines += ['    return all', '}', '']
    return '\n'.join(lines)


def main() -> int:
    text = table_text()
    current = ''
    if os.path.exists(TABLE):
        with open(TABLE, encoding='utf-8') as f:
            current = f.read()
    if '--check' in sys.argv:
        if current != text:
            print('[FAIL] selfhost/codegen/settingsTable.fusion is not current - run python tools/selfhost_settings.py')
            return 1
        print('[OK] selfhost/codegen/settingsTable.fusion is current')
        return 0
    with open(TABLE, 'w', encoding='utf-8', newline='\n') as f:
        f.write(text)
    print(f'[OK] wrote {os.path.relpath(TABLE, ROOT)}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
