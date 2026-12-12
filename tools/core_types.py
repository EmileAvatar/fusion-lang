"""The "Core types" section of files/Builtins.md (Task 71.7a) - how each core type is built under the hood.

Developers use the type classes (`String`, `Money` ...); this shows the structure behind each type - its fields,
size and why - so a future developer knows how and why. Everything but the "why" comes from the compiler:
- the structs: a small sample program compiled to C by the compiler itself, each typedef read from that C
- the sizes: worked out from the fields (x86-64), and checked against FusionType's table (src/semantic/fusion_type.py)
- the enums, interfaces and errors: the compiler's own tables

A core struct without a "why" here, or a size that doesn't match FusionType's, is a problem - the builtins check fails.
"""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

# A program that makes the compiler write every core struct
SAMPLE = '''void function main()
    string s = "a"
    bytes b = s.toBytes()
    decimal d = 1.5dec
    money m = money(1.50, "ZAR", "R")
    string plain = s.toEncoding(Encoding.ASCII, 'x':"y")
    List<int> xs = [1, 2]
    Map<string, int> ages
    print("{@1} {@2} {@3} {@4} {@5}", plain, len(b), xs.length(), ages.length(), m)
    print("{d}")
'''

# Fusion type -> (C struct, why, task) - the only hand-written part; each a struct the sample makes
STRUCTS = [
    ('string', 'fusion_string',
     'One struct for every string (D.293, D.308): the size in bytes and characters kept, so nothing scans for an end; '
     'the limit and encoding a string may carry (71.1b, 71.2); `owned` says who frees the text; the text last. Never '
     'null - an empty string still has the struct. Internal: a developer uses the string, never the struct',
     '71.1a'),
    ('bytes', 'fusion_bytes',
     'Raw bytes are the string struct above (`typedef fusion_string fusion_bytes`): the same fields, size and copying '
     'rules, any byte value allowed', '18.3.8'),
    ('decimal', 'fusion_decimal',
     'An exact number: a whole number in an int128 and how many of its digits are after the point - no rounding '
     'from binary fractions, every step worked in int256', '47.8'),
    ('money', 'fusion_money',
     'An amount in cents (or the currency\'s smallest unit) in 64 bits, its scale, the 3-letter currency and its '
     'symbol - 16 bytes, passed by value, adding two currencies an error', '47.2'),
    ('CharacterReplace', 'fusion_char_replace',
     'A replacement pair, `\'x\':"y"` or `"ab":"c"` (D.303, D.304, D.315): the text to replace and the text that '
     'replaces it - any text either side; where several match, the first listed wins', '71.2d3'),
    ('Error', 'fusion_error',
     'The error travelling up while `fusion_failed` is set: its code, message, where it happened, the trace of '
     'functions it passed, its kind (a custom error type\'s number) and that type\'s own fields', '26'),
]

COLLECTIONS = [
    ('List<T>', 'fusion_list_int_s',
     'A pointer to a counted block (32.10a): `count` how many places hold it, `fusion_class` first so a List is a '
     'Collection<T> value; the elements, length and room; `changes` checked by a loop going over it; `ext` / `ops` a '
     'List of your own behind it (33.3d2). Shown for List<int> - one is made for each element type', '18.5.1'),
    ('Map<K, V>', 'fusion_map_string__int_s',
     'A pointer to a counted block: the keys and values side by side, the hash slots, `changes` as a List. Shown for '
     'Map<string, int> - one is made for each key and value type', '18.5.2'),
]

PLAIN = [   # (Fusion type, C type, why, task) - types made from a C one
    ('char', 'fusion_char', '`uint32_t` - any Unicode character, an emoji too; `unsigned char` (1 byte) in a project '
     'whose [strings] encoding is ascii', '18.3.2b'),
    ('int128', 'fusion_int128', "GCC's `__int128`, checked + - * /", '47.7'),
    ('int256', 'fusion_int256', "C23's `_BitInt(256)`", '47.7'),
    ('bool', 'bool', '', ''), ('byte', 'uint8_t', 'one raw byte, 0-255', '18.3.8'),
    ('short', 'short', '', '47.1'), ('int', 'int', '', ''), ('long', 'long long', '64 bits', '47.1'),
    ('float', 'float', '', ''), ('double', 'double', '', ''),
]

# A short note on each field of the structs above - a field the compiler adds without one here is a problem
NOTES = {
    'fusion_string': {'len': "the text's size in bytes", 'chars': 'how many characters',
                      'maxSize': 'the limit on the text in its unit, 0 none (71.1b, 71.1d)',
                      'owned': '1 when this string frees its text',
                      'encoding': "0 the project's, else an Encoding value + 1 (71.2)",
                      'unit': "0 the project's size unit, else a SizeUnit value + 1 - Characters, Bytes (71.1d)",
                      'data': 'the text itself - always last'},
    'fusion_decimal': {'value': 'every digit, as a whole number', 'scale': 'how many of them are after the point'},
    'fusion_money': {'value': "the amount in the currency's smallest unit", 'scale': 'digits after the point',
                     'currency': 'the ISO code, ZAR', 'symbol': 'what it prints with, R'},
    'fusion_char_replace': {'from': 'textToReplace - the text', 'to': 'textReplacing - its replacement'},
    'fusion_error': {'active': '1 while it is raised', 'code': 'a built-in error\'s number',
                     'message': 'what went wrong', 'where': 'file:line', 'runtime': '1 when the run-time raised it',
                     'trace': 'the functions it passed, innermost first (67.1)',
                     'kind': "0 Error, else a custom error type's number (26.9)",
                     'extra': "a custom error type's own fields, on the heap - or NULL"},
    'fusion_list_int_s': {'count': 'how many places hold it - freed at 0 (32.10a)',
                          'fusion_class': 'first, laid out like an object: a List is a Collection<T> (32.6)',
                          'data': 'the elements', 'len': 'how many', 'cap': 'room for how many',
                          'changes': 'elements added / removed - a loop going over it checks it (27.2e)',
                          'flags': '1 noDuplicates, 2 noNull, 4 readOnly, 8 a shallow copy',
                          'max': 'fixed(n) - the most it holds, 0 none (47.5)',
                          'ext': 'a List of your own behind it (33.3d2)', 'ops': "that List's core five",
                          'held': 'what get gave - a borrowed read', 'heldAt': 'its place',
                          'pending': 'an element changed in place, set back by flush', 'pendingSlot': 'its place',
                          'snap': 'a copy for reading many at once'},
    'fusion_map_string__int_s': {'count': 'how many places hold it - freed at 0', 'fusion_class': 'as a List',
                                 'keys': 'the keys, in the order added', 'vals': 'their values, side by side',
                                 'len': 'how many', 'cap': 'room for how many',
                                 'slots': 'the hash table - a key\'s place in keys', 'nslots': 'its size',
                                 'changes': 'as a List', 'flags': 'as a List', 'max': 'as a List'},
}

SIZES = {'int': 4, 'short': 2, 'bool': 1, 'uint8_t': 1, 'char': 1, 'int64_t': 8, 'long long': 8, 'float': 4,
         'double': 8, 'fusion_char': 4, 'fusion_int128': 16, 'size_t': 8}
ALIGN = {'fusion_int128': 16}


def sample_c() -> str:
    """The C the compiler writes for SAMPLE - the runtime and the program's own structs."""
    from src.lexer import Lexer
    from src.parser.parser import Parser
    from src.semantic import SemanticAnalyzer
    from src.codegen.c_generator import CCodeGenerator
    ast = Parser(Lexer(SAMPLE, 'core_types.fusion').tokenize()).parse_program()
    analyzer = SemanticAnalyzer()
    if not analyzer.analyze(ast):
        raise RuntimeError(f'the core-types sample no longer compiles: {analyzer.get_errors()}')
    return CCodeGenerator().generate(ast)


def typedefs(c: str) -> dict:
    """name -> [(C type, field name)] for every `typedef struct ... { fields } name;` (one line or several)."""
    found = {}
    for match in re.finditer(r'typedef struct(?: \w+)? \{(.*?)\} (\w+);', c, re.S):
        body = re.sub(r'//[^\n]*', '', match.group(1))
        fields = []
        for part in body.split(';'):
            part = ' '.join(part.split())
            if not part:
                continue
            if '(*' in part:                                     # a function pointer
                fields.append(('fn*', re.search(r'\(\*(\w+)\)', part).group(1)))
                continue
            matched = re.match(r'((?:const |struct |unsigned )*\w+(?: long)?\**)\s+(.*)', part)
            if matched is None:                                  # e.g. a union - not in a core struct
                fields.append(('?', part))
                continue
            kind, names = matched.groups()
            for name in names.split(','):
                name = name.strip()
                stars = len(name) - len(name.lstrip('*'))
                fields.append((kind + '*' * stars, name.lstrip('*')))
        found[match.group(2)] = fields
    if 'fusion_bytes' not in found and 'typedef fusion_string fusion_bytes;' in c:
        found['fusion_bytes'] = found['fusion_string']
    return found


def size_of(kind: str, structs: dict) -> tuple:
    """(size, alignment) of one field type on x86-64."""
    if kind.endswith('*') or kind == 'fn*':
        return 8, 8
    if kind in SIZES:
        return SIZES[kind], ALIGN.get(kind, SIZES[kind])
    if kind in structs:
        return struct_size(structs[kind], structs)
    raise KeyError(kind)


def struct_size(fields, structs) -> tuple:
    at, widest = 0, 1
    for kind, name in fields:
        count = 1
        array = re.match(r'(\w+)\[(\d+)\]', name)
        if array:
            count = int(array.group(2))
        size, align = size_of(kind, structs)
        at = (at + align - 1) // align * align + size * count
        widest = max(widest, align)
    return (at + widest - 1) // widest * widest, widest


def c_block(c_name: str, fields, problems: list) -> list:
    """The struct one field a line, each with its note (NOTES) when it has one."""
    notes = NOTES.get(c_name)
    width = max(len(k) for k, _ in fields)
    names = max(len(n) for _, n in fields) + 1
    out = []
    for kind, name in fields:
        line = f'    {kind.ljust(width)}  {(name + ";").ljust(names)}'
        if notes is not None:
            note = notes.get(re.sub(r'\[.*', '', name))
            if note is None:
                problems.append(f'{c_name}.{name}: a field with no note in tools/core_types.py NOTES')
            else:
                line += f'  // {note}'
        out.append(line.rstrip())
    return ['```c', 'typedef struct {'] + out + [f'}} {c_name};', '```']


def render() -> tuple:
    """(the section's lines, problems)."""
    from src.semantic.fusion_type import TYPES
    from src.semantic.error_rules import BUILTIN_ERROR_TYPES
    from src.semantic.interfaces import BUILTIN_INTERFACES, GENERIC_INTERFACES
    from src.semantic.many_dims import DIMENSION_VALUES, ROUNDING_VALUES, STORAGE_VALUES
    from src.semantic.string_limits import ENCODINGS
    from src.parser.list_methods import CORE_SHOWN

    c = sample_c()
    structs = typedefs(c)
    known = {t[0]: t[2] for t in TYPES.values()}
    problems = []
    lines = ['## Core types - how each type is built', '',
             'Developers use the types and their type classes (`String`, `Money` ...); this is what is underneath - the structure '
             'behind each core type, its size and why it is built that way (Task 71.7, D.308). These structs are '
             "Fusion's own: the compiler and run-time use them to represent the type, a developer never edits them. "
             'Read from the C the compiler writes; sizes on x86-64.', '',
             '#### Structs behind a type', '']
    for fusion, c_name, why, task in STRUCTS:
        fields = structs.get(c_name)
        if fields is None:
            problems.append(f'core type {fusion}: no struct {c_name} in the C the compiler writes')
            continue
        size = struct_size(fields, structs)[0]
        if known.get(fusion, size) not in (size, -1):
            problems.append(f'core type {fusion}: its struct is {size} bytes, FusionType says {known[fusion]}')
        lines += [f'**{fusion}** - `{c_name}`, {size} bytes (Task {task})', '', why, '']
        lines += [] if c_name == 'fusion_bytes' else c_block(c_name, fields, problems) + ['']
    lines += ['#### Types made from a C type', '', '| Fusion | C | Size | Why | Task |', '|---|---|---|---|---|']
    for fusion, c_name, why, task in PLAIN:
        lines.append(f'| `{fusion}` | `{c_name}` | {known.get(fusion, "")} | {why} | {task} |')
    lines += ['', '#### Collections', '',
              'A List or Map variable is one pointer (8 bytes) to its block; a plain array is a C array with its '
              'length kept beside it; an array that gets a new size (a heap array, 45.10) is a List block marked '
              '`array_form`.', '']
    for fusion, c_name, why, task in COLLECTIONS:
        fields = structs.get(c_name)
        if fields is None:
            problems.append(f'core type {fusion}: no struct {c_name} in the C the compiler writes')
            continue
        size = struct_size(fields, structs)[0]
        lines += [f'**{fusion}** - the block `{c_name}`, {size} bytes (Task {task})', '', why, ''] \
            + c_block(c_name, fields, problems) + ['']
    lines += ['#### Enums', '',
              "An enum is an `int` (its value's number, 4 bytes); one with fields (47.3) also has a const struct for "
              'each value, worked out while compiling. A `default enum` is never null - the value marked default when '
              'none is given (D.295). The built-in ones, each added to a program that uses it:', '',
              '| Enum | Values | For | Task |', '|---|---|---|---|']
    enums = [('Encoding', ENCODINGS, 'UTF8', "a string's encoding, byteSize, toBytes, toEncoding", '71.2'),
             ('Rounding', ROUNDING_VALUES, None, 'round / divide of a decimal', '47.8'),
             ('Dimension', DIMENSION_VALUES, None, 'expand on a growable array', '45.12'),
             ('Storage', STORAGE_VALUES, None, "setStorage - how an array's dimensions are kept", '45.15'),
             ('FusionType', tuple(TYPES), None, "every type's kind, size, min, max, default", '47.4')]
    for name, values, default, used, task in enums:
        shown = ', '.join(f'**default {v}**' if v == default else v for v in values)
        lines.append(f'| `{"default enum " if default else ""}{name}` | {shown} | {used} | {task} |')
    lines += ['', '#### Interfaces', '', '| Interface | Asks for | Task |', '|---|---|---|']
    for name, methods in BUILTIN_INTERFACES.items():
        asks = ', '.join(f'`{r} {n}()`' for r, n in methods) or {
            'Cloneable': 'its own `clone()`', 'Default': 'a value when none is given - never null'}.get(name, '')
        lines.append(f'| `{name}` | {asks} | 32.5b |')
    for name, methods in GENERIC_INTERFACES.items():
        asks = ', '.join(f'`{n}()`' for _, n, _ in methods)
        lines.append(f'| `{name}<T>` | {asks} | 32.4 |')
    lines += [f'| `List<T>` | the core five - `{CORE_SHOWN}`; Fusion adds the rest | 33.3d1 |', '',
              '#### Errors', '',
              'Every error is the `Error` struct above; a type below adds only its name and place in the tree '
              '(a custom one also its fields). The built-in tree:', '']
    children = {}
    for name, parent, *_ in BUILTIN_ERROR_TYPES:
        children.setdefault(parent, []).append(name)

    def tree(name, depth):
        lines.append(f'{"  " * depth}- `{name}`')
        for child in children.get(name, []):
            tree(child, depth + 1)
    tree('Error', 0)
    lines.append('')
    return lines, problems


PAGE = ROOT / 'files' / 'tutorial' / 'special' / 'FusionTypes.html'
START, END = '<!-- core-types: tools/core_types.py -->', '<!-- /core-types -->'


def _inline(text: str) -> str:
    """`code` and **bold** in one line of the section, made HTML."""
    text = text.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
    text = re.sub(r'`([^`]+)`', r'<code>\1</code>', text)
    return re.sub(r'\*\*([^*]+)\*\*', r'<b>\1</b>', text)


def to_html(lines: list) -> str:
    """The section's Markdown as the page's HTML (71.7b) - headings, paragraphs, C blocks, tables, the error tree."""
    out, i = ['<div class="core">'], 0
    while i < len(lines):
        line = lines[i]
        if line.startswith('## '):
            out.append(f'  <h2>{_inline(line[3:])}</h2>')
        elif line.startswith('#### '):
            out.append(f'  <h3>{_inline(line[5:])}</h3>')
        elif line.startswith('```'):
            i += 1
            block = []
            while not lines[i].startswith('```'):
                block.append(lines[i].replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;'))
                i += 1
            out.append('  <pre class="c">' + '\n'.join(block) + '</pre>')
        elif line.startswith('|'):
            rows = []
            while i < len(lines) and lines[i].startswith('|'):
                rows.append([cell.strip() for cell in lines[i].strip('|').split(' | ')])
                i += 1
            out.append('  <div class="table-wrap"><table>')
            out.append('    <tr>' + ''.join(f'<th>{_inline(c)}</th>' for c in rows[0]) + '</tr>')
            for row in rows[2:]:
                out.append('    <tr>' + ''.join(f'<td>{_inline(c)}</td>' for c in row) + '</tr>')
            out.append('  </table></div>')
            continue
        elif line.lstrip().startswith('- '):
            out.append('  <ul class="tree">')
            while i < len(lines) and lines[i].lstrip().startswith('- '):
                depth = (len(lines[i]) - len(lines[i].lstrip())) // 2
                out.append(f'    <li style="margin-left: {depth * 22}px">{_inline(lines[i].lstrip()[2:])}</li>')
                i += 1
            out.append('  </ul>')
            continue
        elif line:
            out.append(f'  <p>{_inline(line)}</p>')
        i += 1
    return '\n'.join(out + ['</div>'])


def page_text(lines: list) -> str:
    """FusionTypes.html with the section between its markers - right after "What the columns mean"."""
    page = PAGE.read_text(encoding='utf-8')
    block = f'{START}\n{to_html(lines)}\n{END}'
    if START in page:
        return page[:page.index(START)] + block + page[page.index(END) + len(END):]
    anchor = '  <h2>Open points this table brought up</h2>'
    return page.replace(anchor, block + '\n\n' + anchor, 1)


if __name__ == '__main__':
    out, issues = render()
    print('\n'.join(out))
    print('\n'.join(issues), file=sys.stderr)
