"""A string's own limit (71.1b, D.285-D.294): `name.maxLength = 50` - in bytes, set in its set-up block or later.

    string name = "" { maxLength = 50 }     // or: name.maxLength = 50 (8KB, 64MB with a unit)
    name = readLine()                       // past 50 bytes: a CapacityError - nothing cut
    string copy = name                      // the limit is the variable's: copy has none (D.292)

`string_settings_in_setup` makes a string's set-up block settings (`maxLength = 50`) member assignments;
`find_string_limits` marks, per function, each name whose maxLength is set (`string_limits`) - only such
a variable pays for the check; `StringLimitsMixin` - the type rules: a written text past a limit known while
compiling, or a limit past settings.toml's `[strings] maxLength` (the ceiling, D.294), is an error; every
other value is checked while running (fusion_limited_str / fusion_str_set_limit).
"""

from typing import Dict, List

from src.parser.ast_nodes import (
    AssignmentStmt, BlockStmt, FunctionDecl, IdentifierExpr, LiteralExpr, MemberExpr, PrimitiveType,
    StructDecl, UnaryExpr, VarDeclStmt,
)
from .errors import SemanticError

STRING_SETTINGS = ('maxLength', 'encoding')


def _is_string(type_node) -> bool:
    return isinstance(type_node, PrimitiveType) and type_node.name == 'string'


def string_settings_in_setup(decl: VarDeclStmt) -> None:
    """`string name = "" { maxLength = 50 }`: a bare setting in a string's set-up block is the string's own -
    `name.maxLength = 50`."""
    if not _is_string(decl.var_type) or decl.setup is None:
        return
    for statement in decl.setup.statements:
        if isinstance(statement, AssignmentStmt) and isinstance(statement.target, IdentifierExpr) \
                and statement.target.name in STRING_SETTINGS:
            where = statement.target.location
            statement.target = MemberExpr(location=where, object=IdentifierExpr(location=where, name=decl.name),
                                          member=statement.target.name)


def _constant(value):
    """A whole number written (50, 8KB, -1) - else None."""
    if isinstance(value, LiteralExpr) and value.type_hint == 'int':
        return value.value
    if isinstance(value, UnaryExpr) and getattr(value, 'operator', None) == '-' \
            and isinstance(value.operand, LiteralExpr) and value.operand.type_hint == 'int':
        return -value.operand.value
    return None


def find_string_limits(program) -> None:
    """Each function's `string_limits`: name -> {'sets': n, 'known': the limit when it is set once, in the
    set-up block, to a written number}."""
    from dataclasses import fields as dataclass_fields, is_dataclass
    functions = []
    for d in program.declarations:
        if isinstance(d, FunctionDecl):
            functions.append(d)
        elif isinstance(d, StructDecl):
            functions += d.methods + d.static_methods + list(getattr(d, 'constructors', None) or [])

    def walk(node, found: Dict[str, dict], setting_up):
        if isinstance(node, list):
            for item in node:
                walk(item, found, setting_up)
            return
        if not is_dataclass(node) or isinstance(node, type):
            return
        if isinstance(node, BlockStmt) and getattr(node, 'sets_up', None):
            setting_up = node.sets_up
        if isinstance(node, AssignmentStmt) and isinstance(node.target, MemberExpr) \
                and node.target.member == 'maxLength' and isinstance(node.target.object, IdentifierExpr):
            name = node.target.object.name
            info = found.setdefault(name, {'sets': 0, 'known': None})
            info['sets'] += 1
            value = _constant(node.value)
            info['known'] = value if info['sets'] == 1 and setting_up == name and value and value > 0 else None
        for f in dataclass_fields(node):
            if f.name not in ('location', 'inferred_type', 'declaration', 'scope', 'callee_declaration'):
                walk(getattr(node, f.name), found, setting_up)

    seen = set()
    for function in functions:
        if id(function) in seen or getattr(function, 'body', None) is None:
            continue
        seen.add(id(function))
        found: Dict[str, dict] = {}
        walk(function.body, found, None)
        function.string_limits = found


class StringLimitsMixin:
    """The type rules of a string's own limit (a mixin of the type checker)."""

    def _text_bytes(self, value):
        """A written text's size in bytes (D.287) - else None."""
        if isinstance(value, LiteralExpr) and value.type_hint == 'string':
            return len(str(value.value).encode('utf-8'))
        return None

    def string_limit_declared(self, node: VarDeclStmt) -> None:
        """A string variable whose maxLength is set somewhere in its function: its value is stored without
        another variable's limit (D.292); a written text past a known limit an error."""
        info = getattr(self, 'string_limits', {}).get(node.name)
        if info is None or not _is_string(node.var_type):
            return
        node.string_limited = True
        node.known_limit = info['known']
        if node.initializer is not None:
            node.initializer.string_limit = 'reset'
            self._check_known_limit(node, node.initializer)

    def string_limit_assigned(self, node: AssignmentStmt, symbol) -> None:
        """`name = value` on a string with its own limit: checked where it lands (D.288)."""
        decl = getattr(symbol, 'declaration', None)
        if not getattr(decl, 'string_limited', False):
            return
        node.value.string_limit = node.target
        self._check_known_limit(decl, node.value)

    def _check_known_limit(self, decl, value) -> None:
        limit, size = getattr(decl, 'known_limit', None), self._text_bytes(value)
        if limit is not None and size is not None and size > limit:
            self.errors.append(SemanticError(
                f"\"{value.value}\" takes {size} bytes - '{decl.name}' holds at most {limit} bytes (maxLength)",
                value.location))

    def string_setting_read(self, node: MemberExpr, object_type):
        """`name.maxLength` - the variable's limit in bytes, 0 when it has none of its own."""
        if not (_is_string(object_type) and node.member in STRING_SETTINGS):
            return None
        if node.member == 'encoding':
            self.errors.append(SemanticError("A string's encoding comes with 71.2 (FEATURES) - not built yet",
                                             node.location))
        elif isinstance(node.object, IdentifierExpr):
            symbol = self.symbol_table.lookup(node.object.name)
            node.string_max = 'own' if getattr(getattr(symbol, 'declaration', None), 'string_limited', False) \
                else 'none'
        else:
            node.string_max = 'none'
        return PrimitiveType(location=node.location, name='int')

    def string_setting_write(self, node: AssignmentStmt) -> bool:
        """`name.maxLength = 50` (D.291) - True when this is one. Only on a local string variable for now (a
        field, module variable or parameter: 71.1c); a written size checked here, any other while running."""
        target = node.target
        if not (isinstance(target, MemberExpr) and target.member in STRING_SETTINGS):
            return False
        object_type = self.visit(target.object)
        if not _is_string(object_type):
            return False
        if target.member == 'encoding':
            self.errors.append(SemanticError("A string's encoding comes with 71.2 (FEATURES) - not built yet",
                                             node.location))
            return True
        symbol = self.symbol_table.lookup(target.object.name) if isinstance(target.object, IdentifierExpr) else None
        decl = getattr(symbol, 'declaration', None)
        if not getattr(decl, 'string_limited', False) or getattr(symbol, 'symbol_type', None) == 'parameter':
            self.errors.append(SemanticError(
                "maxLength is set on a local string variable for now - on a field, a module variable or a "
                "parameter it comes later (FEATURES 71.1c)", node.location))
            return True
        if node.compound:
            self.errors.append(SemanticError(f"maxLength is set with '=' - {target.object.name}.maxLength = 50",
                                             node.location))
            return True
        value_type = self.visit(node.value)
        size = _constant(node.value)
        if size is None and getattr(value_type, 'name', None) not in ('int', 'short', 'byte'):
            self.errors.append(SemanticError(
                f"maxLength is a size in bytes - a whole number (50, 8KB), not a "
                f"{self.type_to_string(value_type)}", node.value.location))
            return True
        ceiling = self.strings_config.max_length
        if size is not None and size < 0:
            self.errors.append(SemanticError(
                f"maxLength {size} - a size is 0 (no limit of its own) or more bytes", node.value.location))
        elif size is not None and ceiling is not None and size > ceiling:
            self.errors.append(SemanticError(
                f"maxLength {size} bytes is more than the project's maxLength of {ceiling} bytes ([strings] in "
                f"settings.toml) - code never goes past it (D.294)", node.value.location))
        elif size is not None and size > 2147483647:
            self.errors.append(SemanticError(
                f"maxLength {size} bytes is past what a string holds (2,147,483,647 bytes)", node.value.location))
        node.string_limit_set = True
        return True
