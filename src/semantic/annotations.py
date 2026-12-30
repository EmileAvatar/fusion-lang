"""Annotations (Task 69.1, D.280): a warning at each use of something `@deprecated("why")`.

Runs after type checking (properties already lowered to their get / set calls). A use is a call (a
function, a method, a constructor, a property's or event's methods), a field read, a module variable or
constant (a class's static too), or a type written (`Ship s`). Never inside the deprecated thing itself,
nor inside its own class - as Java. One warning per name per line.
"""

import os
from typing import List

from src.parser.annotations import annotation_of
from src.parser.ast_nodes import (
    CallExpr, FunctionDecl, IdentifierExpr, MemberExpr, StructDecl, TypeNode, VarDeclStmt,
)
from .errors import SemanticError

_SKIP = ('location', 'inferred_type', 'scope', 'declaration', 'callee_declaration', 'symbol', 'resolved_arguments')


def _display(decl) -> str:
    """How a declaration is named in a message: Ship, Ship.area, Ship.Name (a property), Ship.count."""
    name = getattr(decl, 'method_name', None) or decl.name
    owner = getattr(decl, 'method_of', None)
    for prefix in ('get_', 'set_', 'add_', 'remove_', 'fire_'):
        if owner and name.startswith(prefix) and name != prefix:
            name = name[len(prefix):]
            if name.endswith('_at'):
                name = name[:-3]
            break
    if name == 'new' or name.startswith('new_'):
        return f"{owner}'s constructor"
    return f'{owner}.{name}' if owner else name


def _folder(path: str) -> str:
    """A file's module folder, written one way whatever the case or form of its path."""
    return os.path.dirname(os.path.normcase(os.path.abspath(path)))


def check_deprecated(program) -> List[SemanticError]:
    declarations = program.declarations
    structs = {d.name: d for d in declarations if isinstance(d, StructDecl)}
    named = {d.name: d for d in declarations
             if not isinstance(d, (FunctionDecl, VarDeclStmt)) and getattr(d, 'name', None)}
    module_vars = {d.name: d for d in declarations
                   if isinstance(d, VarDeclStmt) and annotation_of(d, 'deprecated')}
    warnings: List[SemanticError] = []
    seen = set()

    def warn(decl, location, display=None):
        mark = annotation_of(decl, 'deprecated')
        if mark is None or location is None:
            return
        who = display or _display(decl)
        key = (who, getattr(location, 'filename', None), location.line)
        if key in seen:
            return
        seen.add(key)
        why = f": {mark.text()}" if mark.text() else ""
        warnings.append(SemanticError(f"'{who}' is deprecated{why}", location))

    def visit(node, here, own_class, locals_):
        if isinstance(node, list):
            for item in node:
                visit(item, here, own_class, locals_)
            return
        if not hasattr(node, '__dataclass_fields__'):
            return
        if isinstance(node, VarDeclStmt):
            locals_.add(node.name)
        if isinstance(node, CallExpr):
            decl = getattr(node, 'callee_declaration', None)
            if isinstance(decl, FunctionDecl) and decl is not here \
                    and (getattr(decl, 'method_of', None) is None or decl.method_of != own_class):
                warn(decl, node.location)
            elif isinstance(decl, StructDecl) and decl.name != own_class:
                warn(decl, node.location)
        elif isinstance(node, MemberExpr):
            owner = getattr(node.object, 'inferred_type', None)
            struct = structs.get(getattr(owner, 'name', None))
            if struct is not None and struct.name != own_class:
                for f in struct.fields:
                    if f.name == node.member and not f.name.startswith('__'):
                        warn(f, node.location, f'{struct.name}.{f.name}')
        elif isinstance(node, IdentifierExpr):
            decl = module_vars.get(node.name)
            static_of = getattr(decl, 'static_of', None)
            if decl is not None and node.name not in locals_ and (static_of is None or static_of != own_class) \
                    and decl is not here:
                warn(decl, node.location, node.name)
        elif isinstance(node, TypeNode):
            decl = named.get(getattr(node, 'name', None))
            if decl is not None and decl.name != own_class:
                warn(decl, node.location or getattr(here, 'location', None))
        for f in node.__dataclass_fields__:
            if f not in _SKIP:
                visit(getattr(node, f), here, own_class, locals_)

    for d in declarations:
        if isinstance(d, FunctionDecl):
            own = getattr(d, 'method_of', None)
            visit(d.parameters, d, own, {p.name for p in d.parameters})
            visit(d.return_type, d, own, set())
            visit(d.body, d, own, {p.name for p in d.parameters})
        elif isinstance(d, VarDeclStmt):
            visit(d.var_type, d, getattr(d, 'static_of', None), set())
            visit(d.initializer, d, getattr(d, 'static_of', None), set())
        elif isinstance(d, StructDecl):
            for f in d.fields:
                visit(f.field_type, f, d.name, set())
    for use in getattr(program, 'notation_uses', None) or ():     # a notation marked @deprecated (72.16d)
        if use.deprecated is None or use.location is None:
            continue
        here = str(getattr(use.location, 'filename', '') or '')
        if here and use.declared_in and _folder(here) == _folder(use.declared_in):
            continue                                               # its own module uses it freely
        key = (use.named, here, use.location.line)
        if key in seen:
            continue
        seen.add(key)
        why = f": {use.deprecated}" if use.deprecated else ""
        warnings.append(SemanticError(f"{use.named} from {use.package} is deprecated{why}", use.location))
    return warnings


def check_doc_params(program) -> List[SemanticError]:
    """`[docs] checkParams` (69.2, D.281): an `@param` naming no parameter of its function - a warning. A parameter
    with no `@param` is fine - the IDE shows its type and name."""
    warnings: List[SemanticError] = []
    for d in program.declarations:
        doc = getattr(d, 'doc', None)
        if not isinstance(d, FunctionDecl) or doc is None or not doc.params:
            continue
        names = [p.name for p in d.parameters if p.name != 'this']
        for name in doc.params:
            if name not in names:
                have = ', '.join(names) if names else 'none'
                warnings.append(SemanticError(
                    f"'@param {name}' names no parameter of '{_display(d)}' - its parameters: {have}",
                    doc.location))
    return warnings
