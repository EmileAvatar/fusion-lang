"""What a thread may be given - `go f(...)` (Task 42.52b, the service prototype; files/taskSummary2.md truth table C).

After type checking, so each call knows the function it calls and each argument its type:
- `go` runs a call to a function by its name that gives nothing (row 7: a value - async, 42.49)
- each argument is copied (row 1): a number, bool, char, enum, string, bytes, or a struct made of those
- an object, List, Map or array - promoted to a service (rows 3-5): not built yet (42.52d); `byVal x` the same
- `byRef x` / `readonly x` - a compile error (row 6, 42.22)
- `go x.method()` - 42.52d; `go` in a lambda - not in the prototype
"""
from dataclasses import fields, is_dataclass

from src.parser.ast_nodes import (
    ArrayType, CallExpr, EnumType, ExpressionStmt, FunctionDecl, IdentifierExpr, LambdaExpr, PassingExpr,
    PrimitiveType, StructType,
)
from .errors import SemanticError

_SKIP = ('location', 'inferred_type', 'scope', 'declaration', 'callee_declaration', 'resolved_arguments', 'symbol')


def _walk(node, in_lambda=False):
    """(node, inside a lambda) for every node under `node`."""
    if isinstance(node, list):
        for item in node:
            yield from _walk(item, in_lambda)
        return
    if not is_dataclass(node) or isinstance(node, type):
        return
    yield node, in_lambda
    inner = in_lambda or isinstance(node, LambdaExpr)
    for f in fields(node):
        if f.name not in _SKIP:
            yield from _walk(getattr(node, f.name), inner)


def is_go(node) -> bool:
    return isinstance(node, ExpressionStmt) and getattr(node, 'go', False)


def _copied(kind, seen=()) -> bool:
    """A value a thread gets a copy of (row 1)."""
    if isinstance(kind, PrimitiveType):
        return kind.name != 'void'
    if isinstance(kind, EnumType):
        return True
    if isinstance(kind, StructType):
        decl = kind.declaration
        if decl is None or decl.is_class or decl.name in seen:
            return False
        return all(_copied(f.field_type, seen + (decl.name,)) for f in decl.fields)
    return False


def _shown(kind) -> str:
    return getattr(kind, 'name', None) or type(kind).__name__.replace('Type', '')


def check_go(program) -> list:
    errors = []
    for function in program.declarations:
        if not isinstance(function, FunctionDecl) or function.body is None:
            continue
        for node, in_lambda in _walk(function.body):
            if not is_go(node):
                continue
            errors.extend(_check_one(node, in_lambda))
    return errors


def _check_one(stmt, in_lambda) -> list:
    call = stmt.expression
    where = stmt.location
    if in_lambda:
        return [SemanticError("'go' in a lambda isn't in the prototype - start the thread in the function (42.52)",
                              where)]
    decl = getattr(call, 'callee_declaration', None)
    if not isinstance(call.callee, IdentifierExpr) or getattr(call, 'is_method', False) \
            or getattr(call, 'struct_method', False):
        return [SemanticError("go x.method() is not built yet (42.52d) - go f(...) runs a function", where)]
    if not isinstance(decl, FunctionDecl):
        return [SemanticError(f"go runs a function by its name - '{call.callee.name}' isn't one (42.52)", where)]
    result = getattr(call, 'inferred_type', None)
    if not (result is None or (isinstance(result, PrimitiveType) and result.name == 'void')) \
            or getattr(decl, 'returns_error', False):
        return [SemanticError(f"go runs a call that gives nothing - '{decl.name}' gives a value; "
                              f"a value from a thread: async (42.49)", where)]
    errors = []
    arguments = call.resolved_arguments if call.resolved_arguments is not None else call.arguments
    for param, arg in zip(decl.parameters, arguments):
        if isinstance(arg, PassingExpr):
            if not arg.by_val:
                written = 'readonly' if getattr(arg, 'is_readonly', False) else 'byRef'
                errors.append(SemanticError(
                    f"A thread can't be given '{written}' - it would share the caller's value (42.22)",
                    arg.location or where))
                continue
            errors.append(SemanticError("go f(byVal x) - a thread's own copy - is not built yet (42.52d)",
                                        arg.location or where))
            continue
        kind = param.param_type
        if getattr(param, 'is_service', False) or _copied(kind):    # a service: the same one, another handle
            continue
        if isinstance(kind, StructType) and kind.declaration is not None and kind.declaration.is_class \
                or type(kind).__name__ in ('ListType', 'MapType'):
            errors.append(SemanticError(
                f"A thread given an object, List or Map ('{param.name}', a {_shown(kind)}) - promoted to a service "
                f"- is not built yet (42.52d)", arg.location or where))
        elif isinstance(kind, ArrayType):
            errors.append(SemanticError(
                f"A thread can't be given an array ('{param.name}') in the prototype - a List, once 42.52d is built",
                arg.location or where))
        else:
            errors.append(SemanticError(
                f"A thread can't be given '{param.name}', a {_shown(kind)}, in the prototype (42.52)",
                arg.location or where))
    return errors
