"""Rules on how the source is written, from [source] settings (Task 70):

- `strictTypes` (70.7, D.249): `let` / `var` an error - every type written; the fix names the type worked out
- `maxChainOnLine` (70.8, D.250): a warning when more calls than that are chained on one line (0 - off, the default);
  a chain split over lines - inside brackets, a line break there continues the line (44.3) - counts each line apart
- `minNameLength` (70.6, SYN.038): in strict mode a variable or parameter named shorter is an error (3 by default);
  a for loop's own variable, a type parameter, a constant, a lambda's parameter and `_` are left alone

Fusion's own library code (src/stdlib) is never checked.
"""
from dataclasses import fields as dataclass_fields, is_dataclass
from typing import List, Tuple

from src.lexer.token import SourceLocation
from .errors import SemanticError

_SKIP = ('location', 'inferred_type', 'declaration', 'callee_declaration', 'scope', 'resolved_arguments')


def _own_code(node) -> bool:
    """The program's own code - not Fusion's library, not code the compiler wrote."""
    where = (getattr(getattr(node, 'location', None), 'filename', '') or '').replace('\\', '/')
    return '/stdlib/' not in where and not where.startswith('<')


def _walk(node, visit) -> None:
    if isinstance(node, list):
        for item in node:
            _walk(item, visit)
        return
    if not is_dataclass(node) or isinstance(node, type):
        return
    if visit(node) is False:
        return
    for f in dataclass_fields(node):
        if f.name not in _SKIP:
            _walk(getattr(node, f.name), visit)


# ---------------------------------------------------------------- written before checking (the parse tree)

def chain_warnings(program, limit: int) -> List[SemanticError]:
    """More than `limit` calls chained on one line (70.8): `a.b().c().d()` is 3 on its line."""
    if not limit:
        return []
    longest = {}                                    # (file, line) -> (calls, location)

    def method_line(call):
        callee = getattr(call, 'callee', None)
        if type(call).__name__ == 'CallExpr' and type(callee).__name__ == 'MemberExpr':
            return getattr(callee, 'member_line', None)
        return None

    def visit(node):
        line = method_line(node)
        if line is None or not _own_code(node):
            return
        count, inner = 1, node.callee.object
        while method_line(inner) == line:
            count += 1
            inner = inner.callee.object
        key = (node.location.filename, line)
        if count > longest.get(key, (0, None))[0]:
            column = node.location.column if node.location.line == line else 1
            longest[key] = (count, SourceLocation(node.location.filename, line, column))

    _walk(program.declarations, visit)
    return [SemanticError(f"{count} calls chained on one line - more than [source] maxChainOnLine ({limit})", where,
                          fix="one call per line: put the chain in brackets and break the line before each '.' - "
                              "a line break inside ( ) continues the line")
            for (_, _), (count, where) in sorted(longest.items()) if count > limit]


def short_name_errors(program, minimum: int) -> List[SemanticError]:
    """Strict mode (70.6): a variable or parameter named shorter than `minimum`."""
    if not minimum:
        return []
    found = []

    def check(name, location, what):
        if name == '_' or name.startswith('_') or '.' in name or len(name) >= minimum:
            return
        found.append(SemanticError(
            f"The {what} name '{name}' is shorter than {minimum} characters ([source] minNameLength, strict mode)",
            location, fix=f"a name that says what it holds - e.g. 'count', 'total', 'name'"))

    def visit(node):
        if not _own_code(node):
            return False
        kind = type(node).__name__
        if kind == 'VarDeclStmt' and not node.is_const:
            check(node.name, node.location, 'variable')
            if node.error_name:
                check(node.error_name, node.error_location or node.location, 'variable')
        elif kind == 'FunctionDecl' and not getattr(node, 'is_lambda', False):
            for parameter in node.parameters:
                if parameter.name != 'this':
                    check(parameter.name, parameter.location, 'parameter')
        return True

    _walk(program.declarations, visit)
    return found


# ---------------------------------------------------------------- after checking (the types known)

def strict_type_errors(program) -> List[SemanticError]:
    """`[source] strictTypes` (70.7): `let` / `var` an error - the fix names the type worked out."""
    from src.parser.parser import type_text
    found = []

    def visit(node):
        if not _own_code(node):
            return False
        if type(node).__name__ == 'VarDeclStmt' and node.inferred:
            kind = node.var_type or getattr(node.initializer, 'inferred_type', None)
            written = f'{type_text(kind)} {node.name}' if kind is not None else f'<type> {node.name}'
            value = ' = ...' if node.initializer is not None else ''
            found.append(SemanticError(
                f"'{node.inferred} {node.name}' - every type is written in this project ([source] strictTypes)",
                node.location, fix=f"write the type: {written}{value}"))
        return True

    _walk(program.declarations, visit)
    return found


def source_rules(program, source_config, strict: bool) -> Tuple[List[SemanticError], List[SemanticError]]:
    """The parse-tree rules: (errors, warnings)."""
    errors = short_name_errors(program, getattr(source_config, 'min_name_length', 3)) if strict else []
    warnings = chain_warnings(program, getattr(source_config, 'max_chain_on_line', 0))
    return errors, warnings
