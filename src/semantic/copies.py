"""`copy(x)` and `copyDeep(x)` (Task 70.1, MEM.008, D.033).

- `copyDeep(x)` - always a deep copy: the same as `byVal x` (objects, Lists and Maps inside copied too)
- `copy(x)` - follows `[memory] copy`: "deep" (the default) as copyDeep; "shallow" - a new object / List / Map /
  struct whose Lists, Maps and objects inside are shared with the original (counted); strings and plain values copied
- On a number, bool, char or enum: the value itself

Both become a `byVal` PassingExpr before names are resolved (`shallow` marks the shallow one), so ownership, the
type rules and the C writer treat them as byVal. A program's own function named copy / copyDeep keeps its name.
"""
from dataclasses import fields as dataclass_fields, is_dataclass

from src.parser.ast_nodes import CallExpr, IdentifierExpr, PassingExpr, FunctionDecl
from .errors import SemanticError

NAMES = ('copy', 'copyDeep')
_SKIP = ('location', 'inferred_type', 'declaration', 'callee_declaration', 'scope', 'resolved_arguments')


def expand_copies(program, mode: str = 'deep') -> list:
    """Rewrite every `copy(x)` / `copyDeep(x)` call into `byVal x`; the errors found (a wrong argument count)."""
    own = {d.name for d in program.declarations if isinstance(d, FunctionDecl)}
    names = [n for n in NAMES if n not in own]
    if not names:
        return []
    errors = []

    def rewrite(node):
        if isinstance(node, CallExpr) and isinstance(node.callee, IdentifierExpr) and node.callee.name in names:
            for i, arg in enumerate(node.arguments):
                node.arguments[i] = rewrite(arg)
            if len(node.arguments) != 1 or type(node.arguments[0]).__name__ == 'NamedArgument':
                errors.append(SemanticError(
                    f"{node.callee.name}(x) takes one value - the one to copy", node.location))
                return node
            made = PassingExpr(location=node.location, value=node.arguments[0], by_val=True)
            made.shallow = node.callee.name == 'copy' and mode == 'shallow'
            return made
        _rewrite_children(node, rewrite)
        return node

    for decl in program.declarations:
        _rewrite_children(decl, rewrite)
    return errors


def _rewrite_children(node, rewrite) -> None:
    if not is_dataclass(node) or isinstance(node, type):
        return
    for f in dataclass_fields(node):
        if f.name in _SKIP:
            continue
        value = getattr(node, f.name)
        if isinstance(value, list):
            for i, item in enumerate(value):
                if is_dataclass(item) and not isinstance(item, type):
                    value[i] = rewrite(item)
        elif is_dataclass(value) and not isinstance(value, type):
            setattr(node, f.name, rewrite(value))
