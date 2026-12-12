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
    if type(value).__name__ == 'EnumValueExpr' and value.enum_name == 'Encoding' and value.member in ENCODINGS:
        return value.member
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


def _program_functions(program) -> list:
    functions, seen = [], set()
    for d in program.declarations:
        for f in ([d] if isinstance(d, FunctionDecl) else
                  d.methods + d.static_methods + list(getattr(d, 'constructors', None) or [])
                  if isinstance(d, StructDecl) else []):
            if id(f) not in seen:
                seen.add(id(f))
                functions.append(f)
    return functions


def _setting_of(name: str, statement: AssignmentStmt) -> AssignmentStmt:
    """`maxLength = 8` written bare - `name.maxLength = 8`."""
    where = statement.target.location
    statement.target = MemberExpr(location=where, object=IdentifierExpr(location=where, name=name),
                                  member=statement.target.name)
    return statement


def find_held_limits(program) -> List[SemanticError]:
    """71.1c (D.310, D.311) - before names are resolved: a parameter's settings in its signature become its
    function's first statements (`from_signature` - checked as the argument arrives); a module variable's own
    (`string_settings`, applied as main starts); `program.limited_fields` - the name of each field whose maxLength
    or encoding is set somewhere (`c.name.maxLength = 80`, a class field's set-up) - those fields are checked."""
    from dataclasses import fields as dataclass_fields, is_dataclass
    errors: List[SemanticError] = []
    functions = _program_functions(program)
    for function in functions:
        mine = []
        for p in function.parameters:
            settings = getattr(p, 'settings', None)
            if not settings:
                continue
            if not _is_string(p.param_type):
                errors.append(SemanticError(f"Only a string parameter has settings (maxLength, encoding) - "
                                            f"'{p.name}' is not a string", p.location))
                continue
            for s in settings:
                kind = s.target.name
                if (kind == 'maxLength' and _constant(s.value) is None) or \
                        (kind == 'encoding' and _written_encoding(s.value) is None):
                    errors.append(SemanticError(
                        f"A parameter's {kind} is part of its signature - written as "
                        f"{'a number (8, 8KB)' if kind == 'maxLength' else 'Encoding.ASCII or Encoding.UTF8'}",
                        s.value.location))
                    continue
                statement = _setting_of(p.name, s)
                statement.from_signature = p.name
                mine.append(statement)
            p.string_limited = True
        if mine and isinstance(function.body, BlockStmt):
            function.body.statements[:0] = mine

    sets: Dict[str, int] = {}
    fields = set()

    def walk(node):
        if isinstance(node, list):
            for item in node:
                walk(item)
            return
        if not is_dataclass(node) or isinstance(node, type):
            return
        if isinstance(node, AssignmentStmt) and isinstance(node.target, MemberExpr) \
                and node.target.member in STRING_SETTINGS:
            if isinstance(node.target.object, MemberExpr):
                fields.add(node.target.object.member)
            elif isinstance(node.target.object, IdentifierExpr):
                sets[node.target.object.name] = sets.get(node.target.object.name, 0) + 1
        for f in dataclass_fields(node):
            if f.name not in ('location', 'inferred_type', 'declaration', 'scope', 'callee_declaration'):
                walk(getattr(node, f.name))
    for function in functions:
        walk(function.body)
    program.limited_fields = fields

    for d in program.declarations:
        if not (isinstance(d, VarDeclStmt) and _is_string(d.var_type)):
            continue
        settings = [_setting_of(d.name, s) for s in (d.setup.statements if d.setup is not None else [])]
        d.string_settings = settings
        if not settings and not sets.get(d.name):
            continue
        d.string_limited = True                         # a module variable with its own settings (71.1c)
        if d.initializer is not None:
            d.initializer.string_limit = 'reset'
        if not sets.get(d.name):                        # set only here: known while compiling
            for s in settings:
                if s.target.member == 'maxLength' and (_constant(s.value) or 0) > 0:
                    d.known_limit = _constant(s.value)
                elif s.target.member == 'encoding':
                    d.known_ascii = _written_encoding(s.value) == 'ASCII'
    return errors


def find_string_limits(program) -> None:
    """Each function's `string_limits`: name -> {'sets': n, 'known': the limit when it is set once, in the
    set-up block, to a written number}."""
    from dataclasses import fields as dataclass_fields, is_dataclass
    functions = _program_functions(program)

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
            first = setting_up == name or getattr(node, 'from_signature', None) == name
            if getattr(node, 'from_signature', None) == name:
                info['param'] = True                # a parameter's, from its signature (71.1c, D.311)
            if node.target.member == 'maxLength':
                info['sets'] += 1
                value = _constant(node.value)
                info['known'] = value if info['sets'] == 1 and first and value and value > 0 else None
            else:                                   # encoding = Encoding.ASCII written (71.2)
                info['enc_sets'] += 1
                written = _written_encoding(node.value)
                info['known_enc'] = written if info['enc_sets'] == 1 and first else None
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

    def _class_field(self, node: MemberExpr) -> bool:
        """`c.name` - a string field of a class whose settings are set somewhere (71.1c, D.310)."""
        if node.member not in getattr(self, 'limited_fields', ()):
            return False
        owner = getattr(node.object, 'inferred_type', None)
        symbol = self.symbol_table.lookup(owner.name) if getattr(owner, 'name', None) else None
        decl = getattr(symbol, 'declaration', None)
        return isinstance(decl, StructDecl) and decl.is_class

    def has_own_settings(self, held) -> bool:
        """A string that keeps its own maxLength / encoding: a local or module variable set somewhere, a
        parameter with them in its signature, a class field (71.1b, 71.1c)."""
        if isinstance(held, IdentifierExpr):
            symbol = self.symbol_table.lookup(held.name)
            if getattr(symbol, 'symbol_type', None) == 'parameter':
                return bool(getattr(self, 'string_limits', {}).get(held.name, {}).get('param'))
            return getattr(getattr(symbol, 'declaration', None), 'string_limited', False)
        return isinstance(held, MemberExpr) and self._class_field(held)

    def string_limit_declared(self, node: VarDeclStmt) -> None:
        """A string variable whose maxLength or encoding is set somewhere in its function: its value is stored
        without another variable's settings (D.292); a written text past a known limit, or not ASCII in a string
        known to be ASCII, an error."""
        if getattr(node, 'string_settings', None) is not None:    # a module variable (71.1c) - find_held_limits
            if getattr(node, 'string_limited', False) and node.initializer is not None:
                self._check_known_limit(node, node.initializer)
            return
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
        if not self.has_own_settings(node.target):
            return
        node.value.string_limit = node.target
        decl = getattr(symbol, 'declaration', None)
        if decl is None:                            # a parameter with settings in its signature (71.1c)
            info = self.string_limits.get(node.target.name, {})
            self._check_known(node.target.name, info.get('known'), info.get('known_enc') == 'ASCII', node.value)
            return
        self._check_known_limit(decl, node.value)

    def string_field_assigned(self, node: AssignmentStmt) -> None:
        """`c.name = value` on a class field with its own settings (71.1c, D.310): checked where it lands, against
        this object's field."""
        if isinstance(node.target, MemberExpr) and _is_string(getattr(node.target, 'inferred_type', None)) \
                and self._class_field(node.target):
            node.value.string_limit = node.target

    def parameter_limits_at_call(self, node, declaration) -> None:
        """A written text given to a parameter with settings in its signature (71.1c, D.311): past its maxLength,
        or not ASCII for an ASCII one, a compile error."""
        arguments = getattr(node, 'resolved_arguments', None) or []
        parameters = list(getattr(declaration, 'parameters', None) or [])
        if len(parameters) == len(arguments) + 1 and parameters and parameters[0].name == 'this':
            parameters = parameters[1:]
        for p, arg in zip(parameters, arguments):
            limit, ascii_only = None, False
            for s in getattr(p, 'settings', None) or []:
                kind = getattr(s.target, 'member', None) or getattr(s.target, 'name', None)
                if kind == 'maxLength':
                    limit = _constant(s.value)
                elif kind == 'encoding':
                    ascii_only = _written_encoding(s.value) == 'ASCII'
            if arg is not None and (limit or ascii_only):
                self._check_known(p.name, limit if limit and limit > 0 else None, ascii_only, arg, 'parameter ')

    def _check_known_limit(self, decl, value) -> None:
        self._check_known(decl.name, getattr(decl, 'known_limit', None), getattr(decl, 'known_ascii', False), value)

    def _check_known(self, name, limit, ascii_only, value, kind='') -> None:
        size = self._text_bytes(value)
        if limit is not None and size is not None and size > limit:
            self.errors.append(SemanticError(
                f"\"{value.value}\" takes {size} bytes - {kind}'{name}' holds at most {limit} bytes (maxLength)",
                value.location))
        if ascii_only and size is not None and size != len(str(value.value)):
            self.errors.append(SemanticError(
                f"\"{value.value}\" has a character ASCII can't hold - {kind}'{name}' is ASCII (encoding)",
                value.location))

    @staticmethod
    def _shown_holder(node) -> str:
        if isinstance(node, IdentifierExpr):
            return node.name
        if isinstance(node, MemberExpr):
            inner = StringLimitsMixin._shown_holder(node.object)
            return f'{inner}.{node.member}' if inner else node.member
        return "a value that isn't stored"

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
        own = self.has_own_settings(node.object)
        if node.member == 'encoding':
            node.string_encoding = 'own' if own else 'none'
            return self._encoding_type(node.location)
        node.string_max = 'own' if own else 'none'
        return PrimitiveType(location=node.location, name='int')

    def string_setting_write(self, node: AssignmentStmt) -> bool:
        """`name.maxLength = 50`, `name.encoding = Encoding.ASCII` (D.291) - True when this is one. On a local or
        module variable, a class field (each object's own), a parameter in its signature (71.1c); a written value
        checked here, any other while running."""
        target = node.target
        if not (isinstance(target, MemberExpr) and target.member in STRING_SETTINGS):
            return False
        object_type = self.visit(target.object)
        if not _is_string(object_type):
            return False
        setting = target.member
        symbol = self.symbol_table.lookup(target.object.name) if isinstance(target.object, IdentifierExpr) else None
        shown = self._shown_holder(target.object)
        if getattr(symbol, 'symbol_type', None) == 'parameter' and not getattr(node, 'from_signature', None):
            self.errors.append(SemanticError(
                f"A parameter's {setting} is written in its signature - string {shown} {{ {setting} = ... }} "
                f"(D.311)", node.location))
            return True
        if not self.has_own_settings(target.object):
            self.errors.append(SemanticError(
                f"{setting} is set on a string variable, a class's string field or a parameter (in its signature) "
                f"- not on {shown}", node.location))
            return True
        if node.compound:
            self.errors.append(SemanticError(f"{setting} is set with '=' - {shown}.{setting} = ...",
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
