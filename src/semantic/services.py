"""`service int` / `service long` and service parameters (Task 42.52c, the service prototype; files/taskSummary2.md
truth table A).

After type checking. Inside a function a service is used as its number - `hits += 1`, `print("{hits}")` - and each
statement on it is one step (the C writer locks it). Checked here:
- a service is an `int` or a `long` (any other type - 42.1) and always holds a value (row 6)
- a service parameter is given a service - the same one, another handle (table C row 2); a service given to a plain
  parameter is read (its value copied out)
- a statement naming two services (row 4 - groups, 42.3), or using a service and passing it on in one statement
- a service in a lambda - not in the prototype; another variable of a service's name in the same function
- an explicit service never given to a thread or a function - a warning: no other thread uses it (row 5)

Marks: `service_handle` on an argument passed on as the service itself; `service_lock` on a statement that uses
one service - the C writer takes its lock for the statement.
"""
from dataclasses import fields, is_dataclass

from src.parser.ast_nodes import (
    ArrayType, AssignmentStmt, BinaryExpr, BlockStmt, CallExpr, ExpressionStmt, FunctionDecl, IdentifierExpr, IndexExpr,
    LambdaExpr, ListType, MapType, MemberExpr, PassingExpr, PrimitiveType, StructType, UnaryExpr, VarDeclStmt,
)
from .errors import SemanticError
from src.utils.deep import any_of  # a walk that recurses - no C limit (HP.10)

_SKIP = ('location', 'inferred_type', 'scope', 'declaration', 'callee_declaration', 'resolved_arguments', 'symbol')
_KINDS = ('int', 'long')


def _children(node):
    if isinstance(node, list):
        return list(node)
    if not is_dataclass(node) or isinstance(node, type):
        return []
    return [getattr(node, f.name) for f in fields(node) if f.name not in _SKIP]


def _walk(node, stop=()):
    """Every node under `node`, not going into the types in `stop`."""
    yield node
    if isinstance(node, stop):
        return
    for child in _children(node):
        if isinstance(child, list):
            for item in child:
                yield from _walk(item, stop)
        elif is_dataclass(child) and not isinstance(child, type):
            yield from _walk(child, stop)


def _all_statements(node):
    """Every statement in a function's body, nested ones too - not inside a lambda."""
    for item in _walk(node, stop=(LambdaExpr,)):
        if isinstance(item, BlockStmt):
            yield from item.statements


def _own_nodes(stmt):
    """The nodes of a statement itself - not of the blocks inside it, not inside a lambda."""
    yield stmt
    for child in _children(stmt):
        items = child if isinstance(child, list) else [child]
        for item in items:
            if isinstance(item, (BlockStmt, LambdaExpr)) or not is_dataclass(item) or isinstance(item, type):
                continue
            yield from _own_nodes(item)


_MOVES = [True]     # [memory] assignment = "move": a variable put into a service's field is moved in, never shared


def check_services(program, moves: bool = True) -> tuple:
    errors, warnings = [], []
    _MOVES[0] = moves
    _STRUCTS.clear()
    _STRUCTS.update({d.name: d for d in program.declarations if type(d).__name__ == 'StructDecl'})
    for function in program.declarations:
        if not isinstance(function, FunctionDecl) or not isinstance(function.body, BlockStmt) or function.is_lambda:
            continue
        e, w = _check_function(function)
        errors += e
        warnings += w
    return errors, warnings


def _calls_a_service_parameter(function) -> bool:
    return any_of(isinstance(node, CallExpr) and isinstance(getattr(node, 'callee_declaration', None), FunctionDecl)
               and any(getattr(p, 'is_service', False) for p in node.callee_declaration.parameters)
               for node in _walk(function.body, stop=(LambdaExpr,)))


def _check_function(function):
    errors, warnings = [], []
    services = {p.name: p for p in function.parameters if getattr(p, 'is_service', False)}
    declared = {}
    for stmt in _all_statements(function.body):
        if isinstance(stmt, VarDeclStmt) and stmt.is_service:
            services[stmt.name] = stmt
            declared[stmt.name] = stmt
            if stmt.initializer is None:
                errors.append(SemanticError(f"Service '{stmt.name}' needs a value - a service always holds one: "
                                            f"service int {stmt.name} = 0", stmt.location))
    objects = set()
    for name, decl in services.items():
        kind = decl.param_type if not isinstance(decl, VarDeclStmt) else decl.var_type
        if isinstance(kind, StructType) and kind.declaration is not None and kind.declaration.is_class:
            objects.add(name)          # service Account account (42.52d)
        elif not (isinstance(kind, PrimitiveType) and kind.name in _KINDS):
            errors.append(SemanticError(f"A service of {getattr(kind, 'name', 'this type')} is not built yet - the "
                                        f"prototype has service int, service long and a class's object (42.1)",
                                        decl.location))
    runs = [n for n in _walk(function.body, stop=(LambdaExpr,)) if getattr(n, 'service_run', None)]
    if not services and not runs and not _calls_a_service_parameter(function):
        return errors, warnings
    for stmt in _all_statements(function.body):
        if isinstance(stmt, VarDeclStmt) and stmt.name in services and services[stmt.name] is not stmt:
            errors.append(SemanticError(f"'{stmt.name}' is a service in this function - give this variable another "
                                        f"name (42.52c)", stmt.location))
        if isinstance(stmt, AssignmentStmt) and isinstance(stmt.target, IdentifierExpr) \
                and stmt.target.name in objects:
            errors.append(SemanticError(f"Service '{stmt.target.name}' keeps the object it was given - its fields "
                                        f"change, never the object itself (42.52d)", stmt.location))
    for node in _walk(function.body):
        if isinstance(node, LambdaExpr) and any_of(isinstance(n, IdentifierExpr) and n.name in services
                                                for n in _walk(node)):
            errors.append(SemanticError("A service used in a lambda isn't in the prototype (42.52c)", node.location))
    # service(x).run (table B): x a service; inside it no go and no second service
    in_run = {}
    for run in runs:
        name = run.service_run
        if name not in services:
            errors.append(SemanticError(f"service({name}).run - '{name}' isn't a service: service Account {name} = "
                                        f"... or a service parameter (42.52d)", run.location))
            continue
        for stmt in _all_statements(run.body):
            in_run[id(stmt)] = name
            if getattr(stmt, 'service_run', None):
                errors.append(SemanticError(
                    f"service({stmt.service_run}).run inside service({name}).run - it would wait for a lock the outer "
                    f"block already holds, for ever (D.264); one block does it all (42.52i)", stmt.location))
            if isinstance(stmt, ExpressionStmt) and getattr(stmt, 'go', False):
                errors.append(SemanticError(f"'go' inside service({name}).run - the block is one step; start the "
                                            f"thread outside it (42.3)", stmt.location))
    passed = set()
    # each call: a service parameter is given a service, passed on as itself
    for node in _walk(function.body, stop=(LambdaExpr,)):
        if not isinstance(node, CallExpr) or not isinstance(getattr(node, 'callee_declaration', None), FunctionDecl):
            continue
        arguments = node.resolved_arguments if node.resolved_arguments is not None else node.arguments
        for param, arg in zip(node.callee_declaration.parameters, arguments):
            if not getattr(param, 'is_service', False):
                continue
            if isinstance(arg, IdentifierExpr) and arg.name in services:
                arg.service_handle = True
                passed.add(arg.name)
            else:
                errors.append(SemanticError(
                    f"'{param.name}' of '{node.callee_declaration.name}' is a service - give it a service "
                    f"(service int {param.name} = ...) (42.52c)", getattr(arg, 'location', None) or node.location))
    # each statement: at most one service, used or passed on - never both
    for stmt in _all_statements(function.body):
        used, handed = [], False
        for node in _own_nodes(stmt):
            if isinstance(node, IdentifierExpr) and node.name in services:
                if getattr(node, 'service_handle', False):
                    handed = True
                elif node.name not in used:
                    used.append(node.name)
        is_go = isinstance(stmt, ExpressionStmt) and getattr(stmt, 'go', False)
        run_of = in_run.get(id(stmt))
        if run_of is not None and handed:
            errors.append(SemanticError(
                f"A service passed on inside service({run_of}).run - the function would wait for a lock this block "
                f"already holds, for ever (D.264); call it after the block, or give it the values it needs (42.52i)",
                stmt.location))
        elif run_of is not None and any(n != run_of for n in used):
            errors.append(SemanticError(f"A second service inside service({run_of}).run - one at a time in the "
                                        f"prototype; groups come with 42.3", stmt.location))
        elif len(used) > 1:
            errors.append(SemanticError(
                f"One statement uses two services ({', '.join(repr(n) for n in used)}) - one at a time in the "
                f"prototype; groups of services come with 42.3", stmt.location))
        elif used and handed and not is_go:
            errors.append(SemanticError(
                f"This statement uses service '{used[0]}' and passes a service on - split it in two (42.52c)",
                stmt.location))
        elif used and isinstance(stmt, (ExpressionStmt, VarDeclStmt, AssignmentStmt)) and not is_go:
            stmt.service_lock = used[0]
        elif used and used[0] in objects and run_of is None and not is_go:
            errors.append(SemanticError(
                f"Service '{used[0]}' read in an if, a loop or a return - read it into a variable first "
                f"(int b = {used[0]}.balance), or use service({used[0]}).run (42.52d)", stmt.location))
        errors.extend(_escapes(stmt, objects))
    for name, decl in declared.items():
        if name not in passed:
            warnings.append(SemanticError(
                f"Service '{name}' is never given to a thread or a function - no other thread uses it, so a plain "
                f"variable does (Concurrency.md 3.11)", decl.location))
    function.service_names = set(services)
    return errors, warnings


_STRUCTS = {}       # name -> StructDecl of the program being checked (a type read from a List may carry no link)


def _shared_kind(kind, seen=()) -> bool:
    """A value that would share part of a service if it got out: an object, a List, a Map, an array, or a struct
    holding one (a string or a number is copied)."""
    if isinstance(kind, (ListType, MapType, ArrayType)):
        return True
    if isinstance(kind, StructType):
        decl = kind.declaration or _STRUCTS.get(kind.name)
        if decl is None:
            return False
        if decl.is_class:
            return True
        if decl.name in seen:
            return False
        return any_of(_shared_kind(f.field_type, seen + (decl.name,)) for f in decl.fields)
    return False


def _escapes(stmt, objects) -> list:
    """Row 7 - nothing escapes a service: an object, List or Map reached through it may be read further
    (`account.owner.name`), compared, or copied with byVal - never kept, passed or returned."""
    if not objects or (isinstance(stmt, ExpressionStmt) and getattr(stmt, 'go', False)):
        return []              # a go: what a thread is given is go_rules.py's (table C)
    found = []

    def rooted(node) -> bool:
        while True:
            if isinstance(node, IdentifierExpr):
                return node.name in objects and not getattr(node, 'service_handle', False)
            if isinstance(node, MemberExpr):
                node = node.object
            elif isinstance(node, IndexExpr):
                node = node.array
            elif isinstance(node, CallExpr) and getattr(node, 'struct_method', False) and node.arguments:
                node = node.arguments[0]
            elif isinstance(node, CallExpr) and (getattr(node, 'list_method', None) or getattr(node, 'map_method', None)) \
                    and isinstance(node.callee, MemberExpr):
                node = node.callee.object                 # ledger.entries.removeLast() - read from the service
            else:
                return False

    def walk(node, parent):
        if isinstance(node, (BlockStmt, LambdaExpr)) or not is_dataclass(node) or isinstance(node, type):
            return
        if node is not stmt:
            kind = getattr(node, 'inferred_type', None)
            if kind is not None and _shared_kind(kind) and rooted(node) and not _stays(node, parent):
                found.append(SemanticError(
                    "Nothing escapes a service - this would share part of it; byVal copies it (42.52d)",
                    getattr(node, 'location', None) or stmt.location))
                return
        for child in _children(node):
            for item in (child if isinstance(child, list) else [child]):
                walk(item, node)

    def _stays(node, parent) -> bool:
        if isinstance(parent, MemberExpr) and parent.object is node:
            return True
        if isinstance(parent, IndexExpr) and parent.array is node:
            return True
        if isinstance(parent, CallExpr) and getattr(parent, 'struct_method', False) and parent.arguments \
                and parent.arguments[0] is node:
            return True
        if isinstance(parent, PassingExpr) and parent.by_val:
            return True
        if isinstance(parent, (BinaryExpr, UnaryExpr)) or type(parent).__name__ == 'IsNullExpr':
            return True        # compared - `account.owner == null`, `account.owner is not null`
        if isinstance(parent, ExpressionStmt):
            return True        # a method's result left unused
        if isinstance(parent, AssignmentStmt) and parent.target is node:
            return True        # account.owner = Person("ann") - a value put in, nothing taken out (42.52i)
        if type(parent).__name__ == 'ForStmt' and getattr(parent, 'iterable', None) is node:
            return True        # for x in ledger.names - inside a run block; a loop variable kept is a borrow stored (48.2)
        return False

    for child in _children(stmt):
        for item in (child if isinstance(child, list) else [child]):
            walk(item, stmt)
    if isinstance(stmt, AssignmentStmt) and not _MOVES[0] and rooted(stmt.target) \
            and isinstance(stmt.value, (IdentifierExpr, MemberExpr, IndexExpr)) \
            and _shared_kind(getattr(stmt.value, 'inferred_type', None)):
        found.append(SemanticError(         # under "share" the variable would stay a second, unlocked name for it
            "Nothing escapes a service - under assignment = \"share\" this value would keep a second name outside "
            "it; put in a new one or a copy: byVal (42.52i)", stmt.location))
    return found
