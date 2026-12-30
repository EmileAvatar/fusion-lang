"""How a loop ends (Task 61.2, D.233, D.234) - after type checking, so each `loopCounter` knows its loop.

- A `loop` with no way out (no break, return, exit loop, exit(...) or a check with a condition) is an error
- A `loop` without a sure end - only break / return, or checks on other values - gets `[safety] loopLimit` (the
  generator reads `loop_limited`); each check on another value a warning that it may never be true
- A sure end: a check's `>= N`, or a check reading this loop's `loopCounter`
- A check (any loop) whose condition reads only local variables the loop never changes is an error
"""
from dataclasses import fields, is_dataclass

from src.parser.ast_nodes import (
    WhileStmt, ForStmt, MatchStmt, LambdaExpr, ReturnStmt, BreakStmt, ContinueStmt, CallExpr, MemberExpr,
    IndexExpr, IdentifierExpr, LoopCountExpr, AssignmentStmt, VarDeclStmt, FunctionDecl, BlockStmt, IfStmt,
)
from .errors import SemanticError
from src.utils.deep import any_of  # a walk that recurses - no C limit (HP.10)

_SKIP = ('location', 'inferred_type', 'scope', 'declaration', 'callee_declaration', 'resolved_arguments', 'symbol')


def _children(node):
    if isinstance(node, list):
        return list(node)
    if not is_dataclass(node) or isinstance(node, type):
        return []
    return [getattr(node, f.name) for f in fields(node) if f.name not in _SKIP]


def _walk(node, stop=()):
    """Every node under `node` (itself included), not going into the node types in `stop` below the top."""
    seen, todo = set(), [(node, True)]
    while todo:
        item, top = todo.pop()
        if isinstance(item, list):
            todo.extend((child, False) for child in item)
            continue
        if not is_dataclass(item) or isinstance(item, type) or id(item) in seen:
            continue
        seen.add(id(item))
        yield item
        if not top and isinstance(item, stop):
            continue
        todo.extend((child, False) for child in _children(item))


def _root_name(expr):
    while isinstance(expr, (IndexExpr, MemberExpr)):
        expr = expr.array if isinstance(expr, IndexExpr) else expr.object
    return expr.name if isinstance(expr, IdentifierExpr) else None


def _checks(loop) -> list:
    """The loop's checks - the `if`s the parser made of its `with` part (after the pass's own block)."""
    if not getattr(loop, 'has_checks', False) or not isinstance(loop.body, BlockStmt):
        return []
    return [s for s in loop.body.statements[1:] if isinstance(s, IfStmt) and getattr(s, 'check_kind', None)]


def _changed_names(loop) -> set:
    """The names the loop may change: assigned, a loop variable, passed to a call, a method called on."""
    names = set()
    for node in _walk(loop):
        if isinstance(node, AssignmentStmt):
            names.add(_root_name(node.target))
        elif isinstance(node, ForStmt):
            names.add(node.variable)
        elif isinstance(node, CallExpr):
            for arg in node.arguments:
                names.add(_root_name(arg))
            if isinstance(node.callee, MemberExpr):
                names.add(_root_name(node.callee.object))
    return names


def _never_changes(check, loop, locals_) -> list:
    """The local names a check's condition reads, if the loop changes none of them (D.234) - else []."""
    condition = check.check_condition
    reads = []
    for node in _walk(condition):
        if isinstance(node, (CallExpr, MemberExpr, LoopCountExpr, LambdaExpr)):
            return []                         # a call, a field or a count: can't tell - not an error
        if isinstance(node, IdentifierExpr) and not getattr(node, 'bare_enum', False):
            reads.append(node.name)
    if not reads or any(name not in locals_ for name in reads):
        return []                             # a module's variable may change in a function called
    changed = _changed_names(loop)
    return [] if any(name in changed for name in reads) else reads


def _ways_out(loop) -> bool:
    """A break, return, exit loop, exit(...), a labelled jump past it, or a check with a condition."""
    if _checks(loop):
        return True
    own_labels = set()
    for node in _walk(loop.body, stop=(LambdaExpr,)):
        if isinstance(node, (WhileStmt, ForStmt)) and node.label:
            own_labels.add(node.label)
    for node in _walk(loop.body, stop=(LambdaExpr,)):
        if isinstance(node, ReturnStmt):
            return True
        if isinstance(node, CallExpr) and isinstance(node.callee, IdentifierExpr) and node.callee.name == 'exit':
            return True
        if isinstance(node, (BreakStmt, ContinueStmt)) and node.label and node.label not in own_labels:
            return True                       # break / continue an outer loop - or this one by its label
    return _plain_break(loop.body)


def _plain_break(node) -> bool:
    """An unlabelled break that ends this loop - not one inside a loop or a match within it."""
    for child in _children(node):
        items = child if isinstance(child, list) else [child]
        for item in items:
            if isinstance(item, BreakStmt) and not item.label:
                return True
            if isinstance(item, (WhileStmt, ForStmt, MatchStmt, LambdaExpr)):
                continue
            if is_dataclass(item) and not isinstance(item, type) and _plain_break(item):
                return True
    return False


def falls_out(loop) -> bool:
    """Whether the code after a `loop` can run: a break of its own (plain, or by its label) or a check ends it."""
    if _checks(loop) or _plain_break(loop.body):
        return True
    return bool(loop.label) and any_of(isinstance(n, BreakStmt) and n.label == loop.label
                                    for n in _walk(loop.body, stop=(LambdaExpr,)))


def _sure_end(loop) -> bool:
    for check in _checks(loop):
        if check.check_kind == 'count':
            return True
        if any_of(isinstance(n, LoopCountExpr) and n.target_id == getattr(loop, 'loop_id', None)
               for n in _walk(check.check_condition)):
            return True
    return False


def check_loops(program) -> tuple:
    """The errors and warnings of every loop in the program (D.233, D.234); marks a `loop` that needs the limit."""
    errors, warnings = [], []
    for function in _walk(program):
        if not isinstance(function, FunctionDecl) or function.body is None:
            continue
        locals_ = {p.name for p in function.parameters}
        locals_ |= {n.name for n in _walk(function.body, stop=(LambdaExpr,)) if isinstance(n, VarDeclStmt)}
        for loop in _walk(function.body, stop=(LambdaExpr,)):
            if not isinstance(loop, (WhileStmt, ForStmt)):
                continue
            for check in _checks(loop):
                if check.check_kind == 'condition':
                    names = _never_changes(check, loop, locals_)
                    if names:
                        listed = ', '.join(f"'{n}'" for n in dict.fromkeys(names))
                        errors.append(SemanticError(
                            f"This check reads {listed}, which the loop never changes - it is true at the first pass "
                            f"or never (D.234)", check.location))
            if not getattr(loop, 'is_loop', False):
                continue
            if not _ways_out(loop):
                errors.append(SemanticError(
                    "This loop has no way out - add a break, return, exit loop or a check that ends it (D.233)",
                    loop.location))
                continue
            if _sure_end(loop):
                continue
            loop.loop_limited = True          # [safety] loopLimit added (D.230)
            for check in _checks(loop):
                if check.check_kind == 'condition':
                    warnings.append(SemanticError(
                        "This check may never be true - [safety] loopLimit is added to the loop; "
                        "`check >= N` or `check loopCounter >= N` is a sure end (D.234)", check.location))

    def where(error):
        return (getattr(error.location, 'line', 0) or 0, getattr(error.location, 'column', 0) or 0)
    return sorted(errors, key=where), sorted(warnings, key=where)
