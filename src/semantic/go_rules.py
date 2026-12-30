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
    ArrayType, BlockStmt, CallExpr, EnumType, ExpressionStmt, FunctionDecl, IdentifierExpr, LambdaExpr, PassingExpr,
    PrimitiveType, StructType,
)
from .errors import SemanticError
from src.utils.deep import all_of  # a walk that recurses - no C limit (HP.10)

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
        return all_of(_copied(f.field_type, seen + (decl.name,)) for f in decl.fields)
    return False


def _shown(kind) -> str:
    return getattr(kind, 'name', None) or type(kind).__name__.replace('Type', '')


def check_go(program, ownership_ran: bool = True) -> list:
    global _KEPT
    _KEPT = set() if ownership_ran else _kept_parameters(program)
    errors = []
    for function in program.declarations:
        if not isinstance(function, FunctionDecl) or function.body is None:
            continue
        loop_names, headers = {}, {}     # id(go) -> names declared in / read by the headers of the loops around it
        _loop_locals(function.body, [], loop_names, [], headers)
        for node, in_lambda in _walk(function.body):
            if not is_go(node):
                continue
            errors.extend(_check_one(node, in_lambda, loop_names.get(id(node), set()), headers.get(id(node), set())))
    return errors


_KEPT = set()      # (function, parameter index) kept - worked out here when the ownership pass didn't run


def _kept_parameters(program) -> set:
    """Under `[memory] assignment = "share"` the ownership pass doesn't run, so no parameter is marked kept: what
    each function keeps - stored in a field, a List or a module variable, or returned, itself or a part of it
    (`archive.add(book.names)`) - from readonly.py's uses, followed through the calls (42.52h1)."""
    from .readonly import _parameter_uses
    _, found, _, _ = _parameter_uses(program)
    kept = {key for key, events in found.items() if any(kind in ('keep', 'unknown') for kind, _, _ in events)}
    while True:
        more = {key for key, events in found.items() if key not in kept
                and any(kind == 'pass' and extra in kept for kind, _, extra in events)}
        if not more:
            return kept
        kept |= more


def _loop_locals(node, declared, found, read=(), headers=None):
    """For each go: the variables declared inside the loops around it - one of those given to a thread would be
    freed at the pass's end while the thread still runs (its wait is after the loop - D.397)."""
    if isinstance(node, list):
        for item in node:
            _loop_locals(item, declared, found, read, headers)
        return
    if not is_dataclass(node) or isinstance(node, type) or isinstance(node, LambdaExpr):
        return
    if is_go(node):
        found[id(node)] = set(declared)
        headers[id(node)] = set(read)
        return
    if type(node).__name__ in ('ForStmt', 'WhileStmt'):
        inner, header = [], list(read)
        names = [node.variable] if isinstance(getattr(node, 'variable', None), str) else []
        for f in fields(node):
            if f.name not in _SKIP:
                _collect_decls(getattr(node, f.name), inner)
                part = getattr(node, f.name)
                if not isinstance(part, BlockStmt):    # the condition / what it goes over - read at every pass
                    header += [n.name for n, _ in _walk(part) if isinstance(n, IdentifierExpr)]
        for f in fields(node):
            if f.name not in _SKIP:
                _loop_locals(getattr(node, f.name), declared + inner + names, found, header, headers)
        return
    for f in fields(node):
        if f.name not in _SKIP:
            _loop_locals(getattr(node, f.name), declared, found, read, headers)


def _collect_decls(node, out):
    for item, _ in _walk(node):
        if type(item).__name__ == 'VarDeclStmt':
            out.append(item.name)


def _shared_kind(kind) -> bool:
    return isinstance(kind, StructType) and kind.declaration is not None and kind.declaration.is_class \
        or type(kind).__name__ in ('ListType', 'MapType')


def _check_one(stmt, in_lambda, loop_names, loop_reads=frozenset()) -> list:
    call = stmt.expression
    where = stmt.location
    if in_lambda:
        return [SemanticError("'go' in a lambda isn't in the prototype - start the thread in the function (42.52)",
                              where)]
    decl = getattr(call, 'callee_declaration', None)
    if not isinstance(call.callee, IdentifierExpr) or not isinstance(decl, FunctionDecl):
        return [SemanticError(f"go runs a function or a method by its name - "
                              f"'{getattr(call.callee, 'name', 'this')}' isn't one (42.52)", where)]
    if decl.parameters and decl.parameters[0].name == 'this' and getattr(decl.parameters[0], 'by_ref', False):
        return [SemanticError("go on a struct's method isn't in the prototype - a struct is a value; give the thread "
                              "a copy: go f(s) (42.52d)", where)]
    result = getattr(call, 'inferred_type', None)
    if not (result is None or (isinstance(result, PrimitiveType) and result.name == 'void')) \
            or getattr(decl, 'returns_error', False):
        return [SemanticError(f"go runs a call that gives nothing - '{decl.name}' gives a value; "
                              f"a value from a thread: async (42.49)", where)]
    errors, shared = [], []
    arguments = call.resolved_arguments if call.resolved_arguments is not None else call.arguments
    for index, (param, arg) in enumerate(zip(decl.parameters, arguments)):
        name = 'this' if param.name == 'this' else param.name
        if isinstance(arg, PassingExpr):
            if not arg.by_val:
                written = 'readonly' if getattr(arg, 'is_readonly', False) else 'byRef'
                errors.append(SemanticError(
                    f"A thread can't be given '{written}' - it would share the caller's value (42.22)",
                    arg.location or where))
            elif not (_copied(param.param_type) or _shared_kind(param.param_type)):
                errors.append(SemanticError(f"A thread can't be given a copy of '{name}' in the prototype (42.52d)",
                                            arg.location or where))
            continue                           # byVal x: the thread's own deep copy (table C row 5)
        kind = param.param_type
        if getattr(param, 'is_service', False):
            shared.append(getattr(arg, 'name', name))        # a service: the same one, another handle (row 2)
            continue
        if _copied(kind):
            continue
        if _shared_kind(kind):
            # an object, List or Map: promoted to a service until the parent waits (rows 3-4, D.398)
            if not isinstance(arg, IdentifierExpr):
                errors.append(SemanticError(
                    f"A thread is given an object, List or Map by its variable - '{name}' here is worked out; "
                    f"keep it in a variable first, or give a copy: byVal (42.52d)", arg.location or where))
                continue
            if getattr(param, 'kept', False) or (decl.name, index) in _KEPT:
                errors.append(SemanticError(
                    f"'{decl.name}' keeps its '{name}' - a thread can't be given an object it keeps; give it a copy: "
                    f"byVal {arg.name} (42.52d)", arg.location or where))
                continue
            if arg.name in loop_names:
                errors.append(SemanticError(
                    f"'{arg.name}' is made inside the loop that starts the thread - it would be gone at the pass's "
                    f"end while the thread runs; make it before the loop, or give a copy: byVal {arg.name} (42.52d)",
                    arg.location or where))
                continue
            if arg.name in loop_reads:
                errors.append(SemanticError(
                    f"The loop around this go reads '{arg.name}' at every pass while its threads use it - read it "
                    f"into a variable inside the loop (that waits for them), or give a copy: byVal {arg.name} (42.52d)",
                    arg.location or where))
                continue
            arg.go_shared = True
            shared.append(arg.name)
            continue
        if isinstance(kind, ArrayType):
            errors.append(SemanticError(
                f"A thread can't be given an array ('{name}') in the prototype - a List, or byVal (42.52d)",
                arg.location or where))
        else:
            errors.append(SemanticError(
                f"A thread can't be given '{name}', a {_shown(kind)}, in the prototype (42.52)",
                arg.location or where))
    if len(shared) > 1:
        errors.append(SemanticError(
            f"One thread given two services or shared values ({', '.join(repr(n) for n in shared)}) - one at a "
            f"time in the prototype; groups come with 42.3 / 42.20", where))
    return errors
