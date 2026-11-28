"""Settings read in the code (Task 61.4, D.232): `Fusion.Settings.maxIterations`, `Fusion.Settings.safety.mode`.

The compiler's own settings - from the settings file, a `Fusion.Settings { }` block or the default - as constants,
fixed when the program is built: the values are inside the exe. Read only. They say how this app is compiled and
runs; an app's own settings (loaded and saved while it runs) are its own code's job.

`constant_value` works out an `if` whose condition is fixed - only the branch that runs is built.
"""
from src.parser.ast_nodes import (
    LiteralExpr, PrimitiveType, SettingExpr, BinaryExpr, UnaryExpr,
)
from .errors import SemanticError

_TEMPLATE = None


def _template():
    global _TEMPLATE
    if _TEMPLATE is None:
        from src.config.settings_files import read_template
        _TEMPLATE = read_template()
    return _TEMPLATE


def setting_type(checker, node: SettingExpr):
    """The setting's value as a literal (node.literal) and its type; an error for a name it can't place."""
    sections, settings = _template()
    void = PrimitiveType(location=node.location, name='void')
    written = 'Fusion.Settings.' + '.'.join(node.path)
    if len(node.path) == 2:
        section, name = node.path
        if section not in sections:
            checker.errors.append(SemanticError(
                f"{written}: no settings section '{section}' (sections: {', '.join(sorted(sections))})",
                node.location))
            return void
        found = [s for s in settings if s.section == section and s.name == name]
    else:
        name = node.path[0]
        found = [s for s in settings if s.name == name]
        if len(found) > 1:
            checker.errors.append(SemanticError(
                f"{written}: '{name}' is in " + ' and '.join(f'[{s.section}]' for s in found) + ' - write '
                + ' or '.join(f'Fusion.Settings.{s.section}.{name}' for s in found) + ' (D.232)', node.location))
            return void
    if not found:
        checker.errors.append(SemanticError(
            f"{written}: no such setting (files/fusionSettings.xml lists every one - D.232)", node.location))
        return void
    setting = found[0]
    data = getattr(checker, 'settings_data', {}) or {}
    value = data.get(setting.section, {}).get(setting.name, setting.default)
    if isinstance(value, bool):
        kind, hint = 'bool', 'bool'
    elif isinstance(value, int):
        kind = 'int' if -2 ** 31 <= value < 2 ** 31 else 'long'
        hint = 'int'
    elif isinstance(value, float):
        kind, hint = 'double', 'float'
    else:
        kind, hint, value = 'string', 'string', str(value)
    node.literal = LiteralExpr(location=node.location, value=value, type_hint=hint)
    checker.visit(node.literal)
    node.inferred_type = PrimitiveType(location=node.location, name=kind)
    if kind == 'long':
        node.literal.inferred_type = node.inferred_type
    return node.inferred_type


_COMPARE = {'==': lambda a, b: a == b, '!=': lambda a, b: a != b, '<': lambda a, b: a < b,
            '>': lambda a, b: a > b, '<=': lambda a, b: a <= b, '>=': lambda a, b: a >= b}


def constant_value(expr):
    """The value of a condition fixed when the program is built - settings, literals, comparisons, and / or /
    not of them - or None if it depends on the running program."""
    if isinstance(expr, SettingExpr):
        return expr.literal.value if expr.literal is not None else None
    if isinstance(expr, LiteralExpr) and expr.type_hint in ('bool', 'int', 'float', 'string'):
        return expr.value
    if isinstance(expr, UnaryExpr) and expr.operator in ('not', '!'):
        inner = constant_value(expr.operand)
        return (not inner) if isinstance(inner, bool) else None
    if isinstance(expr, BinaryExpr):
        left, right = constant_value(expr.left), constant_value(expr.right)
        if left is None or right is None:
            return None
        if expr.operator in ('and', 'or') and isinstance(left, bool) and isinstance(right, bool):
            return (left and right) if expr.operator == 'and' else (left or right)
        if expr.operator in _COMPARE and type(left) is type(right) or (
                expr.operator in _COMPARE and isinstance(left, (int, float)) and isinstance(right, (int, float))
                and not isinstance(left, bool) and not isinstance(right, bool)):
            return _COMPARE[expr.operator](left, right)
    return None


def has_setting(expr) -> bool:
    """Whether a condition reads a setting - only then is an `if` decided while compiling (a plain `if true` stays)."""
    if isinstance(expr, SettingExpr):
        return True
    if isinstance(expr, UnaryExpr):
        return has_setting(expr.operand)
    if isinstance(expr, BinaryExpr):
        return has_setting(expr.left) or has_setting(expr.right)
    return False
