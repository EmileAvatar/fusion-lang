"""A notation's expansion written back as Fusion (72.16a / 72.16b, D.385, D.386).

Only what a notation's replacement holds is written out - calls, names, members, named arguments, literals,
operators, Lists; a hole's value is shown as the user wrote it (`sugar_written`, set by the parser). Anything
else is `...` - this text is for messages and `--expand`, never compiled.
"""

import json
from dataclasses import is_dataclass

_NO_SPACE_BEFORE = {')', ']', ',', '.'}
_NO_SPACE_AFTER = {'(', '[', '.'}


def tokens_text(tokens) -> str:
    """Tokens joined as written - `f(x, y)`, `price * qty`, `10% over 100m`: a space where the source has one (by
    the tokens' columns), else where it reads best."""
    from src.parser.parser import _token_text
    out, end = '', None
    for token in tokens:
        text = _token_text(token)
        where = getattr(token, 'location', None)
        if out:
            if end is not None and where is not None and where.line == end[0]:
                space = where.column > end[1]
            else:
                space = text not in _NO_SPACE_BEFORE and out[-1:] not in _NO_SPACE_AFTER
            if space:
                out += ' '
        out += text
        end = (where.line, where.column + len(text)) if where is not None else None
    return out


def to_fusion(node) -> str:
    """The node as Fusion text."""
    written = getattr(node, 'sugar_written', None)
    if written is not None:
        return written
    kind = type(node).__name__
    if kind == 'IdentifierExpr':
        return node.name
    if kind == 'LiteralExpr':
        value = node.value
        if node.type_hint == 'string':
            return json.dumps(value) if isinstance(value, str) else str(value)
        if node.type_hint == 'char':
            return f"'{value}'"
        if node.type_hint == 'bool' or isinstance(value, bool):
            return 'true' if value else 'false'
        if value is None:
            return 'null'
        return str(value) + ('m' if node.type_hint == 'money' else '')
    if kind == 'CallExpr':
        return f"{to_fusion(node.callee)}({', '.join([to_fusion(a) for a in node.arguments])})"
    if kind == 'NamedArgument':
        return f"{node.name} = {to_fusion(node.value)}"
    if kind == 'MemberExpr':
        return f"{to_fusion(node.object)}.{node.member}"
    if kind == 'BinaryExpr':
        operator = getattr(node.operator, 'value', node.operator)
        return f"{to_fusion(node.left)} {operator} {to_fusion(node.right)}"
    if kind == 'UnaryExpr':
        operator = str(getattr(node.operator, 'value', node.operator))
        return f"{operator}{' ' if operator.isalpha() else ''}{to_fusion(node.operand)}"
    if kind == 'ArrayLiteralExpr':
        return f"[{', '.join([to_fusion(e) for e in node.elements])}]"
    if kind == 'IndexExpr':
        return f"{to_fusion(node.array)}[{to_fusion(node.index)}]"
    if kind == 'ExpressionStmt' and is_dataclass(node):
        return ('go ' if getattr(node, 'go', False) else '') + to_fusion(node.expression)   # go f(...) (42.52b)
    return '...'
