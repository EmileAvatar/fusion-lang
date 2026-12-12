"""files/Library.md and files/tutorial/special/Library.html - Fusion's own library modules and their classes (71.7c).

    python check.py --builtins      writes them, with files/Builtins.md (the core: built-ins and core types)
    python check.py                 the "builtins" check fails when either is out of date

Builtins.md holds the core - the built-in functions, the type classes and how each core type is built; this holds the
library: every module in src/stdlib/ (module Fusion.<Name>), each public class with its statics and methods, each
public function - from the module's own source. A module's leading // comment is its introduction; the // comment
right above a function is its description (a /** */ doc comment too, as `--docs` reads it - 69.2).
"""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

STDLIB = ROOT / 'src' / 'stdlib'
MD = ROOT / 'files' / 'Library.md'
PAGE = ROOT / 'files' / 'tutorial' / 'special' / 'Library.html'


def _comments_above(source: str) -> dict:
    """function name -> the // lines right above its declaration."""
    found, block = {}, []
    for line in source.splitlines():
        text = line.strip()
        if text.startswith('//'):
            block.append(text[2:].strip())
            continue
        named = re.search(r'\bfunction\s+(\w+)\s*\(', text)
        if named and block:
            found[named.group(1)] = ' '.join(block)
        block = []
    return found


def _intro(source: str) -> str:
    lines = []
    for line in source.splitlines():
        if not line.startswith('//'):
            break
        lines.append(line[2:].strip())
    return ' '.join(lines)


def module_lines(path: Path) -> list:
    """One module's section: its introduction, its public classes (statics, methods) and functions."""
    from src.modules.docs import _body, _class_section, _signature
    from src.modules.loader import make_file_parser
    from src.parser.ast_nodes import FunctionDecl, StructDecl
    source = path.read_text(encoding='utf-8')
    program = make_file_parser(None)(source, str(path))
    module_id = 'Fusion.' + path.parent.name
    said = _comments_above(source)
    lines = [f'## Module {module_id}', '', f'`{path.relative_to(ROOT).as_posix()}`', '']
    if _intro(source):
        lines += [_intro(source), '']
    public = [d for d in program.declarations if getattr(d, 'is_public', False)]
    for decl in public:
        if isinstance(decl, StructDecl):
            lines += _class_section(decl, module_id)
            for f in public:
                if isinstance(f, FunctionDecl) and getattr(f, 'method_of', None) == decl.name \
                        and getattr(f, 'is_static', False):
                    lines += [f'#### static {_signature(f, module_id)}', '']
                    if f.method_name in said and getattr(f, 'doc', None) is None:
                        lines += [said[f.method_name], '']
                    lines += _body(f, module_id)
        elif isinstance(decl, FunctionDecl) and not getattr(decl, 'method_of', None):
            lines += [f'### {_signature(decl, module_id)}', ''] + _body(decl, module_id)
    return lines


def render() -> list:
    """The Markdown lines of Library.md."""
    lines = ['# Fusion library - modules and classes', '',
             '**Generated from src/stdlib/** by `python check.py --builtins` (Task 71.7c, tools/library_doc.py) - '
             'do not edit by hand.', '',
             "Fusion's own library modules, each written in Fusion, and their classes. The core - every built-in "
             'function, the type classes and how each core type is built - is in [Builtins.md](Builtins.md).', '']
    modules = sorted(STDLIB.glob('Fusion/*/*.fusion'))
    lines += ['Modules: ' + ', '.join(f'`Fusion.{m.parent.name}`' for m in modules), '']
    for path in modules:
        lines += module_lines(path)
    while lines and lines[-1] == '':
        lines.pop()
    return lines


CSS = '''
  :root { --bg: #f7f7f5; --panel: #ffffff; --text: #1d1d1f; --muted: #5f6368; --line: #e2e2de; --code-bg: #f0f0ec; }
  @media (prefers-color-scheme: dark) {
    :root { --bg: #16171a; --panel: #1f2024; --text: #e8e8ea; --muted: #a0a3aa; --line: #33353b; --code-bg: #2a2c31; }
  }
  body { margin: 0; background: var(--bg); color: var(--text); font: 15px/1.5 system-ui, -apple-system, "Segoe UI",
         Roboto, sans-serif; }
  main { max-width: 1000px; margin: 0 auto; padding: 32px 24px 64px; }
  h1 { font-size: 28px; margin: 0 0 8px; }
  h2 { font-size: 20px; margin: 36px 0 8px; border-bottom: 1px solid var(--line); padding-bottom: 4px; }
  h3 { font-size: 17px; margin: 26px 0 6px; }
  h4 { font-size: 15px; margin: 18px 0 4px; font-family: ui-monospace, "Cascadia Code", Consolas, monospace; }
  p { margin: 6px 0; }
  code { font-family: ui-monospace, "Cascadia Code", Consolas, monospace; font-size: 13px; background: var(--code-bg);
         padding: 1px 5px; border-radius: 4px; }
  pre { background: var(--code-bg); border: 1px solid var(--line); border-radius: 8px; padding: 12px 14px;
        font: 13px/1.45 ui-monospace, "Cascadia Code", Consolas, monospace; overflow-x: auto; }
  ul { margin: 4px 0; }
  a { color: #2f6fd6; }
'''


def page_text(lines: list) -> str:
    """Library.html - the same text as Library.md, a reference sheet of the site."""
    from tools.core_types import _inline
    from tools.site_reference import SHEET_BAR
    out, i = [], 0
    while i < len(lines):
        line = lines[i]
        heading = re.match(r'(#{1,4}) (.*)', line)
        if heading:
            level = len(heading.group(1))
            out.append(f'<h{level}>{_inline(heading.group(2))}</h{level}>')
        elif line.startswith('```'):
            i += 1
            block = []
            while not lines[i].startswith('```'):
                block.append(lines[i].replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;'))
                i += 1
            out.append('<pre>' + '\n'.join(block) + '</pre>')
        elif line.startswith('- '):
            out.append('<ul>')
            while i < len(lines) and lines[i].startswith('- '):
                out.append(f'  <li>{_inline(lines[i][2:])}</li>')
                i += 1
            out.append('</ul>')
            continue
        elif line:
            text = _inline(line)
            text = re.sub(r'\[([^\]]+)\]\(Builtins\.md\)', r'the <a href="FusionTypes.html">Fusion Types</a> sheet (files/\1)', text)
            out.append(f'<p>{text}</p>')
        i += 1
    return '\n'.join(['<!DOCTYPE html>', '<html lang="en">', '<head>', '<meta charset="utf-8">',
                      '<meta name="viewport" content="width=device-width, initial-scale=1">',
                      '<title>Fusion Library</title>', f'<style>{CSS}</style>', '</head>', '<body>', SHEET_BAR,
                      '<main>'] + out + ['</main>', '</body>', '</html>']) + '\n'


def write() -> None:
    lines = render()
    MD.write_text('\n'.join(lines) + '\n', encoding='utf-8', newline='\n')
    PAGE.write_text(page_text(lines), encoding='utf-8', newline='\n')


def problems() -> list:
    lines = render()
    found = []
    if not MD.exists() or MD.read_text(encoding='utf-8') != '\n'.join(lines) + '\n':
        found.append('files/Library.md is missing or out of date - fix: python check.py --builtins')
    if not PAGE.exists() or PAGE.read_text(encoding='utf-8') != page_text(lines):
        found.append('files/tutorial/special/Library.html is missing or out of date - fix: python check.py --builtins')
    return found


if __name__ == '__main__':
    print('\n'.join(render()))
