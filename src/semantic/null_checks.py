"""Strict mode: null checks forced (Task 70.5, SET.022 - option A, user 2026-12-10).

In strict mode (`[safety] mode = "strict"`) a `.` on an object that may be null, with no check before it, is a
compile error. Outside strict mode nothing changes - a null there is a NullError a `catch` can handle.

Known not null (a "fact", per path - `car`, `car.engine`, `this.engine`):
- a new object (`Car()`, the constructor's own object), `this`
- inside `if x is not null` / `x != null`, and after `if x is null` whose block always leaves (return, throw, break,
  continue); the right side of `x is not null and x.f`, `x is null or x.f`; the branches of `(c) ? a : b`
- a local given a known value

May be null: a parameter, a field, a call's result, a List element or loop value, a local given any of those.
A fact ends when the path (or the start of it) is given a new value, and a field path when a call gets the object
holding it (it may change the field); a loop forgets whatever its body changes. Fusion's own library code is
never checked. `?.` is rewritten into these checks before this pass.
"""
from typing import Optional, Set

from src.parser.ast_nodes import (
    AssignmentStmt, BinaryExpr, BlockStmt, BreakStmt, CallExpr, CastExpr, ConditionalExpr, ContinueStmt,
    ExpressionStmt, ForStmt, FunctionDecl, GuardStmt, IdentifierExpr, IfStmt, IsNullExpr, LambdaExpr, MatchStmt,
    MemberExpr, ObjectMakeExpr, PassingExpr, ReturnStmt, StructDecl, StructType, ThrowStmt, TryStmt, UnaryExpr,
    UncheckedStmt, VarDeclStmt, WhileStmt,
)
from .errors import SemanticError
from .source_rules import _own_code

_SKIP = ('location', 'inferred_type', 'declaration', 'callee_declaration', 'scope', 'resolved_arguments')

Facts = Set[str]


def check_null_uses(program) -> list:
    """Every `.` on an object that may be null, not checked first - strict mode only (the analyzer decides)."""
    classes = {d.name: d for d in program.declarations if isinstance(d, StructDecl)
               and (d.is_class or getattr(d, 'is_interface', False))}
    errors = []
    functions = []
    for d in program.declarations:
        if isinstance(d, FunctionDecl):
            functions.append(d)
        elif isinstance(d, StructDecl):
            functions += list(d.methods) + list(getattr(d, 'static_methods', []))
    seen = set()
    for f in functions:
        if id(f) in seen or not isinstance(getattr(f, 'body', None), BlockStmt) or not _own_code(f):
            continue
        seen.add(id(f))
        _Check(classes, errors).block(f.body.statements, set())
    return errors


def _path(expr) -> Optional[str]:
    if isinstance(expr, IdentifierExpr):
        return expr.name
    if isinstance(expr, MemberExpr) and not expr.guarded:
        inner = _path(expr.object)
        return f'{inner}.{expr.member}' if inner else None
    return None


def _kill(facts: Facts, path: str, longer_only: bool = False) -> Facts:
    """Forget `path` (unless longer_only) and every path that starts with it."""
    return {f for f in facts if not f.startswith(path + '.') and (longer_only or f != path)}


class _Check:
    def __init__(self, classes, errors):
        self.classes = classes
        self.errors = errors

    # ------------------------------------------------------------ what is known

    def _is_object(self, type_node) -> bool:
        return isinstance(type_node, StructType) and type_node.name in self.classes

    def known(self, expr, facts: Facts) -> bool:
        """The expression's value is never null here."""
        if isinstance(expr, ObjectMakeExpr):
            return True
        if isinstance(expr, IdentifierExpr) and expr.name == 'this':
            return True
        if isinstance(expr, CallExpr) and isinstance(expr.callee, IdentifierExpr):
            name = expr.callee.name
            made = name[:-4] if name.endswith('.new') else name
            if made in self.classes:
                return True                                   # a constructor: a new object
        if isinstance(expr, (PassingExpr,)):
            return self.known(expr.value, facts)
        if isinstance(expr, CastExpr):
            return self.known(expr.operand, facts)
        if isinstance(expr, ConditionalExpr):
            return self.known(expr.then_value, facts | self.when(expr.condition, True, facts)) and \
                self.known(expr.else_value, facts | self.when(expr.condition, False, facts))
        path = _path(expr)
        return path is not None and path in facts

    def when(self, cond, value: bool, facts: Facts) -> Facts:
        """What a condition being `value` proves not null."""
        if isinstance(cond, IsNullExpr):
            path = _path(cond.operand)
            # `x is not null` true, or `x is null` false: x is there
            return {path} if path and (cond.negated == value) else set()
        if isinstance(cond, UnaryExpr) and cond.operator in ('not', '!'):
            return self.when(cond.operand, not value, facts)
        if isinstance(cond, BinaryExpr) and cond.operator in ('and', '&&') and value:
            left = self.when(cond.left, True, facts)
            return left | self.when(cond.right, True, facts | left)
        if isinstance(cond, BinaryExpr) and cond.operator in ('or', '||') and not value:
            left = self.when(cond.left, False, facts)
            return left | self.when(cond.right, False, facts | left)
        return set()

    # ------------------------------------------------------------ expressions

    def expr(self, node, facts: Facts) -> None:
        if node is None or isinstance(node, type):
            return
        if isinstance(node, list):
            for item in node:
                self.expr(item, facts)
            return
        if isinstance(node, MemberExpr):
            if self._is_object(getattr(node.object, 'inferred_type', None)) and not node.guarded \
                    and not self.known(node.object, facts):
                self._error(node.object, node)
            self.expr(node.object, facts)
            return
        if isinstance(node, BinaryExpr) and node.operator in ('and', '&&', 'or', '||'):
            self.expr(node.left, facts)
            self.expr(node.right, facts | self.when(node.left, node.operator in ('and', '&&'), facts))
            return
        if isinstance(node, ConditionalExpr):
            self.expr(node.condition, facts)
            self.expr(node.then_value, facts | self.when(node.condition, True, facts))
            self.expr(node.else_value, facts | self.when(node.condition, False, facts))
            return
        if isinstance(node, LambdaExpr):
            body = node.body
            if isinstance(body, BlockStmt):
                self.block(body.statements, set())
            else:
                self.expr(body, set())
            return
        if not hasattr(node, '__dataclass_fields__'):
            return
        for name in node.__dataclass_fields__:
            if name not in _SKIP:
                self.expr(getattr(node, name), facts)

    def _error(self, obj, member) -> None:
        what = _path(obj) or 'this value'
        callee = getattr(getattr(obj, 'callee', None), 'name', '') if isinstance(obj, CallExpr) else ''
        if '.get_' in callee and obj.arguments and _path(obj.arguments[0]):     # Car.get_Motor(car) - a property (68.1)
            what = f"{_path(obj.arguments[0])}.{callee.split('.get_', 1)[1]}"
        self.errors.append(SemanticError(
            f"'{what}' may be null here - check it before '.{member.member}' (strict mode: null checks forced)",
            getattr(member, 'location', None),
            fix=f"if {what} is not null ..., {what}?.{member.member}, or case null" if _path(obj)
            else "store it in a variable, then check it: if x is not null ..."))

    def after_calls(self, node, facts: Facts) -> Facts:
        """A call that gets an object may change its fields: forget what was known about them."""
        found = []

        def visit(n):
            if isinstance(n, list):
                for item in n:
                    visit(item)
                return
            if not hasattr(n, '__dataclass_fields__') or isinstance(n, type):
                return
            if isinstance(n, CallExpr):
                if isinstance(n.callee, MemberExpr):
                    found.append(_path(n.callee.object))
                elif isinstance(n.callee, IdentifierExpr):
                    found.append('this')                     # a method of this class may change this
                for arg in n.arguments:
                    found.append(_path(getattr(arg, 'value', arg)))
            for name in n.__dataclass_fields__:
                if name not in _SKIP:
                    visit(getattr(n, name))
        visit(node)
        for path in found:
            if path:
                facts = _kill(facts, path, longer_only=True)
        return facts

    # ------------------------------------------------------------ statements

    def block(self, statements, facts: Facts) -> Optional[Facts]:
        """The facts after the statements, or None when they never get to the end."""
        for s in statements:
            facts = self.statement(s, facts)
            if facts is None:
                return None
        return facts

    def body(self, node, facts: Facts) -> Optional[Facts]:
        if node is None:
            return facts
        return self.block(node.statements if isinstance(node, BlockStmt) else [node], facts)

    def statement(self, s, facts: Facts) -> Optional[Facts]:
        if isinstance(s, VarDeclStmt):
            self.expr(s.initializer, facts)
            facts = _kill(self.after_calls(s.initializer, facts), s.name)
            if s.initializer is not None and self.known(s.initializer, facts):
                facts = facts | {s.name}
            return facts
        if isinstance(s, AssignmentStmt):
            self.expr(s.value, facts)
            if isinstance(s.target, MemberExpr):
                self.expr(s.target, facts)                    # x.f = v: x must be there
            else:
                self.expr(s.target, facts)
            known = self.known(s.value, facts)
            facts = self.after_calls(s.value, facts)
            path = _path(s.target)
            if path:
                facts = _kill(facts, path)
                if known:
                    facts = facts | {path}
            return facts
        if isinstance(s, ExpressionStmt):
            self.expr(s.expression, facts)
            return self.after_calls(s.expression, facts)
        if isinstance(s, (ReturnStmt, ThrowStmt)):
            self.expr(getattr(s, 'value', None), facts)
            return None
        if isinstance(s, (BreakStmt, ContinueStmt)):
            return None
        if isinstance(s, GuardStmt):
            self.expr(s.condition, facts)
            return facts | self.when(s.condition, True, facts)
        if isinstance(s, BlockStmt):
            return self.block(s.statements, facts)
        if isinstance(s, UncheckedStmt):
            return self.body(s.body, facts)
        if isinstance(s, IfStmt):
            self.expr(s.condition, facts)
            then = self.body(s.then_branch, facts | self.when(s.condition, True, facts))
            other = self.body(s.else_branch, facts | self.when(s.condition, False, facts))
            ends = [f for f in (then, other) if f is not None]
            if not ends:
                return None
            result = ends[0]
            for f in ends[1:]:
                result = result & f
            return result
        if isinstance(s, (WhileStmt, ForStmt)):
            inside = self._forget_changed(s.body, facts)
            if isinstance(s, WhileStmt):
                self.expr(s.condition, inside)
                self.body(s.body, inside | self.when(s.condition, True, inside))
            else:
                self.expr(s.iterable, facts)
                self.body(s.body, _kill(inside, s.variable))
            return _kill(inside, s.variable) if isinstance(s, ForStmt) else inside
        if isinstance(s, TryStmt):
            inside = self._forget_changed(s.body, facts)
            self.body(s.body, facts)
            for c in s.catches:
                self.body(c.body, inside)
            if s.finally_body is not None:
                self.body(s.finally_body, inside)
            return inside
        if isinstance(s, MatchStmt):
            self.expr(s.subject, facts)
            ends = []
            for case in s.cases:
                ends.append(self.body(case.body, facts))
            ends.append(self.body(s.else_body, facts) if s.else_body is not None else facts)
            ends = [f for f in ends if f is not None]
            if not ends:
                return None
            result = ends[0]
            for f in ends[1:]:
                result = result & f
            return result
        # anything else: its expressions checked, what it may change forgotten
        self.expr(s, facts)
        return self._forget_changed(s, facts)

    def _forget_changed(self, node, facts: Facts) -> Facts:
        """Facts minus every path a statement inside may give a new value, or a call inside may change."""
        def visit(n):
            nonlocal facts
            if isinstance(n, list):
                for item in n:
                    visit(item)
                return
            if not hasattr(n, '__dataclass_fields__') or isinstance(n, type):
                return
            if isinstance(n, AssignmentStmt) and _path(n.target):
                facts = _kill(facts, _path(n.target))
            elif isinstance(n, VarDeclStmt):
                facts = _kill(facts, n.name)
            elif isinstance(n, ForStmt):
                facts = _kill(facts, n.variable)
            elif isinstance(n, (ExpressionStmt, CallExpr)):
                facts = self.after_calls(n, facts)
            for name in n.__dataclass_fields__:
                if name not in _SKIP:
                    visit(getattr(n, name))
        visit(node)
        return facts
