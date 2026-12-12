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


ENCODINGS = ('ASCII', 'UTF8', 'UTF16')            # the built-in default enum Encoding (71.2, D.295), in order


def _written_encoding(value):
    """`Encoding.ASCII` written - its name, else None."""
    if isinstance(value, MemberExpr) and isinstance(value.object, IdentifierExpr) \
            and value.object.name == 'Encoding' and value.member in ENCODINGS:
        return value.member
    return None


def _uses_encoding(program) -> bool:
    """The program names Encoding, or reads / sets a string's encoding."""
    from dataclasses import fields as dataclass_fields, is_dataclass
    seen, todo = set(), [program.declarations]
    while todo:
        node = todo.pop()
        if isinstance(node, list):
            todo.extend(node)
            continue
        if not is_dataclass(node) or isinstance(node, type) or id(node) in seen:
            continue
        seen.add(id(node))
        if getattr(node, 'name', None) == 'Encoding' or getattr(node, 'parent', None) == 'Encoding' \
                or (isinstance(node, MemberExpr) and node.member == 'encoding'):
            return True
        for f in dataclass_fields(node):
            if f.name != 'location':
                todo.append(getattr(node, f.name))
    return False


def add_encoding_enum(program) -> None:
    """`default enum Encoding { ASCII, default UTF8, UTF16 }` (71.2, D.295) - added to a program that uses it,
    before the enums are normalised; a program's own Encoding stays its own."""
    from src.parser.ast_nodes import EnumDecl, EnumVariant
    if any(isinstance(d, EnumDecl) and d.name == 'Encoding' for d in program.declarations) \
            or not _uses_encoding(program):
        return
    where = program.location
    decl = EnumDecl(location=where, name='Encoding',
                    variants=[EnumVariant(location=where, name=n, value=i) for i, n in enumerate(ENCODINGS)])
    decl.is_default, decl.default_variant = True, 'UTF8'
    decl.added_by_compiler = True
    program.declarations.insert(0, decl)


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
                and node.target.member in STRING_SETTINGS and isinstance(node.target.object, IdentifierExpr):
            name = node.target.object.name
            info = found.setdefault(name, {'sets': 0, 'known': None, 'enc_sets': 0, 'known_enc': None})
            if node.target.member == 'maxLength':
                info['sets'] += 1
                value = _constant(node.value)
                info['known'] = value if info['sets'] == 1 and setting_up == name and value and value > 0 else None
            else:                                   # encoding = Encoding.ASCII written (71.2)
                info['enc_sets'] += 1
                written = _written_encoding(node.value)
                info['known_enc'] = written if info['enc_sets'] == 1 and setting_up == name else None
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
    """The type rules of a string's own settings - maxLength and encoding (a mixin of the type checker)."""

    def _text_bytes(self, value):
        """A written text's size in bytes (D.287) - else None."""
        if isinstance(value, LiteralExpr) and value.type_hint == 'string':
            return len(str(value.value).encode('utf-8'))
        return None

    def string_limit_declared(self, node: VarDeclStmt) -> None:
        """A string variable whose maxLength or encoding is set somewhere in its function: its value is stored
        without another variable's settings (D.292); a written text past a known limit, or not ASCII in a string
        known to be ASCII, an error."""
        info = getattr(self, 'string_limits', {}).get(node.name)
        if info is None or not _is_string(node.var_type):
            return
        node.string_limited = True
        node.known_limit = info['known']
        node.known_ascii = info.get('known_enc') == 'ASCII'
        if node.initializer is not None:
            node.initializer.string_limit = 'reset'
            self._check_known_limit(node, node.initializer)

    def string_limit_assigned(self, node: AssignmentStmt, symbol) -> None:
        """`name = value` on a string with its own settings: checked where it lands (D.288)."""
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
        if getattr(decl, 'known_ascii', False) and size is not None and size != len(str(value.value)):
            self.errors.append(SemanticError(
                f"\"{value.value}\" has a character ASCII can't hold - '{decl.name}' is ASCII (encoding)",
                value.location))

    def _encoding_type(self, where):
        symbol = self.symbol_table.lookup('Encoding')
        decl = getattr(symbol, 'declaration', None)
        from src.parser.ast_nodes import EnumType
        return EnumType(location=where, name='Encoding', declaration=decl)

    def string_setting_read(self, node: MemberExpr, object_type):
        """`name.maxLength` - the variable's limit in bytes, 0 when it has none of its own; `name.encoding` - its
        Encoding, the project's when it has none of its own."""
        if not (_is_string(object_type) and node.member in STRING_SETTINGS):
            return None
        own = False
        if isinstance(node.object, IdentifierExpr):
            symbol = self.symbol_table.lookup(node.object.name)
            own = getattr(getattr(symbol, 'declaration', None), 'string_limited', False)
        if node.member == 'encoding':
            node.string_encoding = 'own' if own else 'none'
            return self._encoding_type(node.location)
        node.string_max = 'own' if own else 'none'
        return PrimitiveType(location=node.location, name='int')

    def string_setting_write(self, node: AssignmentStmt) -> bool:
        """`name.maxLength = 50`, `name.encoding = Encoding.ASCII` (D.291) - True when this is one. Only on a
        local string variable for now (a field, module variable or parameter: 71.1c); a written value checked
        here, any other while running."""
        target = node.target
        if not (isinstance(target, MemberExpr) and target.member in STRING_SETTINGS):
            return False
        object_type = self.visit(target.object)
        if not _is_string(object_type):
            return False
        setting = target.member
        symbol = self.symbol_table.lookup(target.object.name) if isinstance(target.object, IdentifierExpr) else None
        decl = getattr(symbol, 'declaration', None)
        if not getattr(decl, 'string_limited', False) or getattr(symbol, 'symbol_type', None) == 'parameter':
            self.errors.append(SemanticError(
                f"{setting} is set on a local string variable for now - on a field, a module variable or a "
                f"parameter it comes later (FEATURES 71.1c)", node.location))
            return True
        if node.compound:
            self.errors.append(SemanticError(f"{setting} is set with '=' - {target.object.name}.{setting} = ...",
                                             node.location))
            return True
        if setting == 'encoding':
            return self._encoding_write(node)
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

    def _encoding_write(self, node: AssignmentStmt) -> bool:
        """`name.encoding = Encoding.ASCII` (71.2): an Encoding; UTF16 reserved; never past the project's
        [strings] encoding - an ascii project's strings stay ASCII (D.294)."""
        from src.parser.ast_nodes import EnumValueExpr
        if isinstance(node.value, LiteralExpr) and node.value.type_hint == 'null':
            self.errors.append(SemanticError("A string's encoding is never null - Encoding is a default enum; "
                                             "given nothing it is the project's (D.295)", node.value.location))
            return True
        value_type = self.visit(node.value)
        from .enum_parents import enum_extends
        decl = getattr(value_type, 'declaration', None)
        while getattr(decl, 'parent_decl', None) is not None:       # an enum extending Encoding (71.3)
            decl = decl.parent_decl
        if decl is not None and decl.name == 'Encoding' and enum_extends(getattr(value_type, 'declaration', None), decl):
            value_type = self.enum_type(decl, node.value.location)
        if isinstance(node.value, EnumValueExpr) and node.value.member not in ENCODINGS:
            self.errors.append(SemanticError(
                f"{node.value.enum_name}.{node.value.member} is not one of Fusion's encodings (ASCII, UTF8) - a "
                f"string can't be held in it (D.309)", node.value.location))
            return True
        if getattr(value_type, 'name', None) != 'Encoding':
            given = self.type_to_string(value_type)
            self.errors.append(SemanticError(
                f"encoding is an Encoding - Encoding.ASCII or Encoding.UTF8, not "
                f"{'an' if given[:1].lower() in 'aeiou' else 'a'} {given}", node.value.location))
            return True
        written = node.value.member if isinstance(node.value, EnumValueExpr) else None
        if written == 'UTF16':
            self.errors.append(SemanticError("UTF16 is reserved - a string is UTF8 or ASCII for now (71.2)",
                                             node.value.location))
        elif written == 'UTF8' and self.strings_config.encoding == 'ascii':
            self.errors.append(SemanticError(
                "The project's [strings] encoding is ascii - a string can't be UTF8 (settings.toml says what code "
                "can do - D.294)", node.value.location))
        node.string_encoding_set = True
        return True
