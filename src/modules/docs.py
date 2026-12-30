"""`python main.py prog.fusion --docs` (Task 69.2, D.281; comment levels 69.3, D.284): the program's documentation,
written from its doc comments - one Markdown file next to the program, `prog.docs.md`: the program's own public
types and functions first, then each module it imports, one section each.

Each declaration: its signature, its doc comment's text, the parameters (the doc's words, else the type and name -
as the IDE shows them), what it returns, an example, and a doc comment starting `WHY:` in a "Why" part (level 3).
Private and protected members are never shown (D.115); a property is shown as a property, not its get / set.
"""

from typing import List, Optional

from src.parser.ast_nodes import EnumDecl, ErrorDecl, FunctionDecl, StructDecl, VarDeclStmt
from .loader import ModuleLoader, make_file_parser, settings_text, type_text

_MADE = ('get_', 'set_', 'add_', 'remove_', 'fire_')     # a property's or event's own methods (68.1, 68.4)


def _params(decl, own: str) -> str:
    return ', '.join([f'{type_text(p.param_type, own)} {p.name}{settings_text(p)}' for p in decl.parameters
                     if p.name != 'this'])


def _signature(decl, own: str) -> str:
    if isinstance(decl, FunctionDecl):
        name = getattr(decl, 'method_name', None) or decl.name.rpartition('.')[2]
        if name == 'new' or name.startswith('new_'):
            return f'constructor({_params(decl, own)})'
        return f'{type_text(decl.return_type, own)} function {name}({_params(decl, own)})'
    short = decl.name.rpartition('.')[2]               # a module's struct: cart.Item inside - Item as written
    if isinstance(decl, StructDecl):
        kind = 'class' if decl.is_class else 'struct'
        return f'{kind} {short}'
    if isinstance(decl, EnumDecl):
        return f'enum {short}'
    if isinstance(decl, ErrorDecl):
        return f'error {short}'
    if isinstance(decl, VarDeclStmt):
        return f"{'const ' if decl.is_const else ''}{type_text(decl.var_type, own)} {decl.name.rpartition('.')[2]}"
    return getattr(decl, 'name', '?')


def _body(decl, own: str) -> List[str]:
    """The doc comment's parts under a declaration's signature."""
    doc = getattr(decl, 'doc', None)
    lines: List[str] = []
    if doc is not None and doc.summary and not doc.why:
        lines += [doc.summary, '']
    if isinstance(decl, FunctionDecl):
        params = [p for p in decl.parameters if p.name != 'this']
        if params:
            lines.append('Parameters:')
            for p in params:
                said = doc.params.get(p.name, '') if doc is not None else ''
                lines.append(f'- `{p.name}` ({type_text(p.param_type, own)}){" - " + said if said else ""}')
            lines.append('')
        result = type_text(decl.return_type, own)
        if result != 'void' and not getattr(decl, 'method_name', '').startswith('new'):
            said = doc.returns if doc is not None else ''
            lines += [f'Returns: {result}{" - " + said if said else ""}', '']
    if doc is not None and doc.example:
        lines += ['Example:', '', '```fusion', doc.example, '```', '']
    if doc is not None and doc.why:
        lines += ['Why:', '', doc.why, '']
    return lines


def _shown(member) -> bool:
    return not getattr(member, 'is_private', False) and not getattr(member, 'is_protected', False)


def _class_section(decl: StructDecl, own: str) -> List[str]:
    lines = [f'### {_signature(decl, own)}', '']
    lines += _body(decl, own)
    fields = [f for f in decl.fields if _shown(f) and not f.name.startswith('__')]
    if fields:
        lines.append('Fields:')
        for f in fields:
            doc = getattr(f, 'doc', None)
            said = f' - {doc.summary}' if doc is not None and doc.summary else ''
            lines.append(f'- `{type_text(f.field_type, own)} {f.name}`{said}')
        lines.append('')
    methods = {m.method_name if hasattr(m, 'method_name') else m.name: m for m in getattr(decl, 'methods', [])}
    properties = getattr(decl, 'properties', {}) or {}
    for info in properties.values():
        if info.level in ('private', 'protected'):
            continue
        getter = methods.get(info.getter)
        kind = type_text(getter.return_type, own) if getter is not None else ''
        access = '{ get; set; }' if info.setter and not info.set_level else (
            f'{{ get; {info.set_level} set; }}' if info.setter else '{ get; }')
        lines += [f'#### property {info.name}: {kind} {access}', '']
        doc = getattr(getter, 'doc', None)
        if doc is not None and doc.summary:
            lines += [doc.summary, '']
    for name, method in methods.items():
        if name.startswith(_MADE) or not _shown(method):
            continue
        lines += [f'#### {_signature(method, own)}', ''] + _body(method, own)
    return lines


def _section(title: str, declarations, own: str) -> List[str]:
    lines = [f'## {title}', '']
    for decl in declarations:
        if isinstance(decl, FunctionDecl) and (decl.name == 'main' or getattr(decl, 'method_of', None)):
            continue
        if not (getattr(decl, 'is_public', False) or getattr(decl, 'is_internal', False)):
            continue
        if isinstance(decl, StructDecl):
            lines += _class_section(decl, own)
        else:
            lines += [f'### {_signature(decl, own)}', ''] + _body(decl, own)
    return lines


def program_docs(main_file: str, config=None) -> str:
    """The Markdown text of `--docs`."""
    import os
    parse = make_file_parser(config)
    with open(main_file, encoding='utf-8') as f:
        program = parse(f.read(), main_file)
    own_declarations = list(program.declarations)
    loader = ModuleLoader(main_file, parse, config.libraries if config is not None else None)
    loader.load(program)
    name = os.path.splitext(os.path.basename(main_file))[0]
    lines = [f'# {name} - documentation', '',
             f'Written by `python main.py {os.path.basename(main_file)} --docs` from its documentation comments.', '']
    lines += _section(f'Program {name}', own_declarations, '')
    for module_id in sorted(loader.modules):
        if module_id.startswith('Fusion.'):
            continue                                   # Fusion's own library - its own documentation
        module = loader.modules[module_id]
        lines += _section(f'Module {module_id}', [module.names[n] for n in sorted(module.names)], module_id)
    return '\n'.join(lines).rstrip() + '\n'
