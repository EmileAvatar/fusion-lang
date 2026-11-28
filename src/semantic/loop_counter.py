"""`loopCounter` (Task 61.1b, D.235) - every loop's pass count, made by the compiler.

The dev reads it (`loopCounter`, `loopCounter[1]`) and never declares, assigns or shadows it. The parser turns each
use into a LoopCountExpr; the type checker works out which loop it reads (`resolve_loop_count`) and marks that loop
as counted, so only the loops read get a counter in C.
"""
from dataclasses import fields, is_dataclass

from src.parser.ast_nodes import (
    LOOP_COUNTER, VarDeclStmt, TemplateDecl, CatchClause, MatchPattern, ForStmt, WhileStmt, ParameterDecl,
    FunctionDecl, StructField, StructDecl, ErrorDecl, EnumVariant, EnumDecl, LiteralExpr, PrimitiveType,
)
from .errors import SemanticError

# The fields that name something declared - `loopCounter` in any of them is an error
_DECLARED = {VarDeclStmt: ('name', 'error_name'), TemplateDecl: ('name',), CatchClause: ('name',),
             MatchPattern: ('name',), ForStmt: ('variable', 'label'), WhileStmt: ('label',),
             ParameterDecl: ('name',), FunctionDecl: ('name',), StructField: ('name',), StructDecl: ('name',),
             ErrorDecl: ('name',), EnumVariant: ('name',), EnumDecl: ('name',)}
_SKIP = ('location', 'inferred_type', 'scope', 'declaration', 'callee_declaration', 'resolved_arguments', 'symbol')


def kept_name_errors(program) -> list:
    """Every declaration named `loopCounter` - a variable, parameter, field, function, type, catch or loop name."""
    errors, seen, todo = [], set(), [program]
    while todo:
        node = todo.pop()
        if isinstance(node, list):
            todo.extend(node)
            continue
        if not is_dataclass(node) or isinstance(node, type) or id(node) in seen:
            continue
        seen.add(id(node))
        for name in _DECLARED.get(type(node), ()):
            if getattr(node, name, None) == LOOP_COUNTER:
                errors.append(SemanticError(
                    f"'{LOOP_COUNTER}' is kept by the compiler - every loop's pass count, read only; give this "
                    f"another name (D.235)", node.location))
        for f in fields(node):
            if f.name not in _SKIP:
                todo.append(getattr(node, f.name))
    return errors


def resolve_loop_count(checker, node):
    """Which loop a `loopCounter` reads (D.235): [0] the outermost loop in this function, [1] the next ...;
    `loopCounter` alone is [0]; a check's `>= N` its own loop. Marks that loop counted; the type is long."""
    long_type = PrimitiveType(location=node.location, name='long')
    if node.target_id is not None:           # checked again later (a loop's conditions): once is enough
        node.inferred_type = long_type
        return long_type
    stack = getattr(checker, 'loop_stack', [])
    node.inferred_type = long_type
    if not stack:
        checker.errors.append(SemanticError(
            f"'{LOOP_COUNTER}' is the pass count of a loop - use it inside one (D.235)", node.location))
        return long_type
    if node.own:
        position = len(stack) - 1
    elif node.index is None:
        position = 0
    else:
        index = node.index
        if not (isinstance(index, LiteralExpr) and index.type_hint == 'int' and isinstance(index.value, int)):
            checker.errors.append(SemanticError(
                f"{LOOP_COUNTER}[...] takes a written number - [0] the outermost loop, [1] the one inside it (D.235)",
                node.location))
            return long_type
        position = index.value
        if position >= len(stack):
            around = len(stack)
            checker.errors.append(SemanticError(
                f"{LOOP_COUNTER}[{position}] - {around} loop{'s' if around != 1 else ''} around here: "
                f"[0]{' to [' + str(around - 1) + ']' if around > 1 else ''} (D.235)", node.location))
            return long_type
    loop = stack[position]
    loop.counts_passes = True
    node.target_id = loop.loop_id
    return long_type
