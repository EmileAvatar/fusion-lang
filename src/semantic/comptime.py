"""comptime levels 1 and 2 (Task 62, D.237, D.238) - worked out while compiling.

Level 1 - constants: a module `const` of a whole-number or bool type made only of written values and other consts
is worked out here (the enum evaluator, `ConstantValues`) and becomes a written value; past its type's range, or a
division by 0, is a compile error. An array's size may name such a const (`int[BUFFER] data`). A const made from
anything else (a call, a variable) is left to be worked out when the program starts, as before.

Level 2 - `assert`: `assert_value` gives an assert's answer when everything in it is a constant (consts, settings,
written values); the type checker then reports a false one and the generator leaves it out.
"""
from dataclasses import fields, is_dataclass

from src.parser.ast_nodes import (
    ArrayType, VarDeclStmt, LiteralExpr, PrimitiveType, IdentifierExpr, BinaryExpr, UnaryExpr, SettingExpr,
)
from .enum_fields import ConstantValues, NotConstant
from .errors import SemanticError
from .fusion_type import TYPES

_RANGES = {spec[0]: (spec[4], spec[5]) for spec in TYPES.values()
           if spec[0] in ('int', 'byte', 'short', 'long', 'int128', 'int256')}
_SKIP = ('location', 'inferred_type', 'scope', 'declaration', 'callee_declaration', 'resolved_arguments', 'symbol')


def _whole_or_bool(type_node) -> str:
    if isinstance(type_node, PrimitiveType) and (type_node.name in _RANGES or type_node.name == 'bool'):
        return type_node.name
    return ''


def fold_constants(program) -> list:
    """Work out each module const that is made of constants (D.237); the errors. Then the array sizes that name one."""
    errors = []
    values = ConstantValues(program)
    known = {}
    for decl in program.declarations:
        if not (isinstance(decl, VarDeclStmt) and decl.is_const and decl.initializer is not None):
            continue
        kind = _whole_or_bool(decl.var_type)
        if not kind or isinstance(decl.initializer, LiteralExpr) and kind == 'bool':
            continue
        try:
            value = values.value(decl.initializer)
        except NotConstant as e:
            if e.message == 'divided by 0':
                errors.append(SemanticError(f"const {decl.name}: divided by 0 - worked out while compiling (D.237)",
                                            decl.location))
            continue                              # a call or a variable: worked out when the program starts
        if kind == 'bool':
            if isinstance(value, bool):
                decl.initializer = LiteralExpr(location=decl.initializer.location, value=value, type_hint='bool')
                known[decl.name] = value
            continue
        if not isinstance(value, int) or isinstance(value, bool):
            continue                              # the type checker reports the wrong type
        low, high = _RANGES[kind]
        if not low <= value <= high:
            errors.append(SemanticError(
                f"const {decl.name} = {value} - past {kind}'s range ({low} to {high}); worked out while compiling "
                f"(D.237)", decl.location))
            decl.initializer = LiteralExpr(location=decl.initializer.location, value=low, type_hint='int')
            continue                              # one error, not a second about its type
        if not isinstance(decl.initializer, LiteralExpr):
            decl.initializer = LiteralExpr(location=decl.initializer.location, value=value, type_hint='int')
            decl.folded = True
        known[decl.name] = value
    errors.extend(_array_sizes(program, values))
    return errors


def _array_sizes(program, values) -> list:
    """`int[BUFFER]` / `int[ROWS][COLS]` - each named size a const whole number above 0 (D.237)."""
    errors, seen, todo = [], set(), [program]
    while todo:
        node = todo.pop()
        if isinstance(node, list):
            todo.extend(node)
            continue
        if not is_dataclass(node) or isinstance(node, type) or id(node) in seen:
            continue
        seen.add(id(node))
        names = getattr(node, 'size_names', None)
        if isinstance(node, ArrayType) and names:
            sizes = []
            for name in names:
                if not isinstance(name, str):
                    sizes.append(name)
                    continue
                try:
                    size = values.value(IdentifierExpr(location=node.location, name=name))
                except NotConstant:
                    errors.append(SemanticError(
                        f"An array's size '{name}' must be a const whole number, worked out while compiling - "
                        f"const int {name} = 10 (D.237)", node.location))
                    size = None
                if size is not None and (not isinstance(size, int) or isinstance(size, bool) or size < 1):
                    errors.append(SemanticError(
                        f"An array's size '{name}' is {size} - a whole number of 1 or more (D.237)", node.location))
                    size = None
                sizes.append(size)
            node.size_names = None
            if None not in sizes:
                if len(sizes) == 1:
                    node.size = sizes[0]
                else:
                    node.dims = sizes
                    total = 1
                    for s in sizes:
                        total *= s
                    node.size = total
            else:
                node.size = 1                     # an error is reported - keep the rest of the checks going
        for f in fields(node):
            if f.name not in _SKIP:
                todo.append(getattr(node, f.name))
    return errors


_COMPARE = {'==': lambda a, b: a == b, '!=': lambda a, b: a != b, '<': lambda a, b: a < b,
            '>': lambda a, b: a > b, '<=': lambda a, b: a <= b, '>=': lambda a, b: a >= b}


def assert_value(expr, values):
    """An assert's condition worked out while compiling - True / False - or None if it reads the running program."""
    try:
        return _value(expr, values)
    except NotConstant:
        return None


def _value(expr, values):
    if isinstance(expr, SettingExpr):
        if expr.literal is None:
            raise NotConstant('a setting not placed', expr)
        return expr.literal.value
    if isinstance(expr, UnaryExpr) and expr.operator in ('not', '!'):
        inner = _value(expr.operand, values)
        if isinstance(inner, bool):
            return not inner
        raise NotConstant('not on a number', expr)
    if isinstance(expr, BinaryExpr) and expr.operator in ('and', 'or'):
        left, right = _value(expr.left, values), _value(expr.right, values)
        if isinstance(left, bool) and isinstance(right, bool):
            return (left and right) if expr.operator == 'and' else (left or right)
        raise NotConstant('and / or on numbers', expr)
    if isinstance(expr, BinaryExpr) and expr.operator in _COMPARE:
        left, right = _value(expr.left, values), _value(expr.right, values)
        both_numbers = all(isinstance(v, (int, float)) and not isinstance(v, bool) for v in (left, right))
        if both_numbers or type(left) is type(right):
            return _COMPARE[expr.operator](left, right)
        raise NotConstant('values of two kinds', expr)
    return values.value(expr)
