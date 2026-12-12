"""Encoding helpers (71.2b, D.299): how many bytes text takes in an encoding, and the bytes themselves.

    int a = '\u00e9'.byteSize(Encoding.UTF8)      // 2 (e-acute) - a char or a string; the encoding optional
    bytes raw = "hello".toBytes(Encoding.UTF16)   // 10 bytes - UTF-16 little-endian, no byte-order mark
    string back = Bytes.toText(raw, Encoding.UTF16)

A character the encoding can't hold is an EncodingError (a TextEncodingError) - never changed or dropped; caught or
going up like any error. Given no encoding: a string's own (`name.encoding`, 71.2), else the project's.
`EncodingHelpersMixin` is a mixin of the type checker; the C is in c_bytes.py (fusion_*_byteSize, _toBytesIn, toText).
"""

from src.parser.ast_nodes import CallExpr, IdentifierExpr, LiteralExpr, PrimitiveType
from .errors import SemanticError

ENCODING_CALLS = ('byteSize', 'toText', 'toBytes', 'toEncoding', 'asciiOnly', 'fitsIn', 'isText')
PAIR_STRUCT = 'CharacterReplace'          # the built-in struct of a replacement pair (D.303, D.304)
HELD = ('IdentifierExpr', 'MemberExpr', 'IndexExpr')   # a pair held: a name, a field, an element (71.2d2)


def _is_pair(node) -> bool:
    """`'x':'y'` or `CharacterReplace('x', "y")` written in a call."""
    return isinstance(node, CallExpr) and isinstance(node.callee, IdentifierExpr) and node.callee.name == PAIR_STRUCT


def _uses_pairs(program) -> bool:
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
        if getattr(node, 'name', None) == PAIR_STRUCT:
            return True
        for f in dataclass_fields(node):
            if f.name != 'location':
                todo.append(getattr(node, f.name))
    return False


def add_character_replace_struct(program) -> None:
    """`struct CharacterReplace { char charToReplace, string charReplacing }` (71.2d, D.303, D.304) - added to a
    program that uses a replacement pair; a program's own CharacterReplace stays its own."""
    from src.parser.ast_nodes import StructDecl, StructField
    if any(isinstance(d, StructDecl) and d.name == PAIR_STRUCT for d in program.declarations) \
            or not _uses_pairs(program):
        return
    where = program.location
    decl = StructDecl(location=where, name=PAIR_STRUCT, fields=[
        StructField(location=where, field_type=PrimitiveType(location=where, name='char'), name='charToReplace'),
        StructField(location=where, field_type=PrimitiveType(location=where, name='string'), name='charReplacing')])
    decl.added_by_compiler = True
    program.declarations.insert(0, decl)


class EncodingHelpersMixin:
    """The type rules of byteSize, toText and toBytes(encoding)."""

    def is_encoding_call(self, node, func_name: str) -> bool:
        """toBytes(x, Encoding.UTF16) - not toBytes(x, bigEndian); asciiOnly only with pairs."""
        if func_name == 'asciiOnly':
            return any(self._pair_kind(arg) for arg in node.arguments[1:])
        if func_name == 'isText':                       # isText(bytes) - UTF-8, as before; isText(bytes, e) (71.2e)
            return len(node.arguments) == 2
        if func_name != 'toBytes':
            return True
        if len(node.arguments) != 2:
            return False
        second = node.arguments[1]
        if isinstance(second, LiteralExpr):
            return False
        return getattr(self._typed_once(second), 'name', None) == 'Encoding'

    def check_encoding_call(self, node, func_name: str):
        if func_name in ('toEncoding', 'asciiOnly'):
            return self.check_recode_call(node, func_name)
        args = node.arguments
        first = {'byteSize': ('char', 'string'), 'toText': ('bytes',), 'toBytes': ('char', 'string'),
                 'fitsIn': ('char', 'string'), 'isText': ('bytes',)}[func_name]
        result = {'byteSize': 'int', 'toText': 'string', 'toBytes': 'bytes', 'fitsIn': 'bool', 'isText': 'bool'}[func_name]
        needed = func_name in ('toBytes', 'fitsIn', 'isText')       # the Encoding is the question - always written
        if not 1 <= len(args) <= 2 or (needed and len(args) != 2):
            self.errors.append(SemanticError(
                f"{func_name} takes {' or '.join(first)} and {'an' if needed else 'an optional'} Encoding, "
                f"got {len(args)} argument(s)", node.location))
        kind = self.visit(args[0]) if args else None
        if args and getattr(kind, 'name', None) not in first:
            self.errors.append(SemanticError(
                f"Argument 1 to '{func_name}': expected {' or '.join(first)}, got {self.type_to_string(kind)}",
                args[0].location))
        if len(args) == 2:
            symbol = self.symbol_table.lookup('Encoding')
            decl = getattr(symbol, 'declaration', None)
            given = self._visit_value_for(self.enum_type(decl, args[1].location), args[1]) if decl is not None \
                else self.visit(args[1])
            if getattr(given, 'name', None) != 'Encoding':
                self.errors.append(SemanticError(
                    f"Argument 2 to '{func_name}': an Encoding - Encoding.ASCII, Encoding.UTF8 or Encoding.UTF16",
                    args[1].location))
        prefix = 'char' if getattr(kind, 'name', None) == 'char' else 'bytes' if func_name == 'toText' else 'str'
        c_function = {'byteSize': f'fusion_{prefix}_byteSize', 'toText': 'fusion_bytes_toText',
                      'toBytes': f'fusion_{prefix}_toBytesIn', 'fitsIn': f'fusion_{prefix}_fitsIn',
                      'isText': 'fusion_bytes_isTextIn'}[func_name]
        own = None                                          # the string's own encoding, when it has one
        if len(args) == 1 and self.has_own_settings(args[0]):   # a local, module variable, field, parameter (71.1c)
            own = args[0]
        if len(args) == 2 and getattr(args[1], 'member', None) == 'UTF32':
            self.errors.append(SemanticError("UTF32 is reserved - text is ASCII, UTF8 or UTF16 for now (D.313)",
                                             args[1].location))
        node.encoding_call = (c_function, own, result)
        node.resolved_arguments = list(args)
        node.inferred_type = PrimitiveType(location=node.location, name=result)
        return node.inferred_type

    def check_recode_call(self, node, func_name: str):
        """`s.toEncoding(e, 'x':'y', ...)` and `asciiOnly(s, ['?',] 'x':'y', ...)` (71.2d, D.301): the pairs written in
        the call, checked here - each replacement the target can hold, a character listed once."""
        from src.parser.ast_nodes import EnumValueExpr
        args = list(node.arguments)
        if not args:
            self.errors.append(SemanticError(f"{func_name} takes a string", node.location))
            return PrimitiveType(location=node.location, name='string')
        kind = self.visit(args[0])
        if getattr(kind, 'name', None) != 'string':
            self.errors.append(SemanticError(
                f"Argument 1 to '{func_name}': expected string, got {self.type_to_string(kind)}", args[0].location))
        rest, target, written, fallback = args[1:], None, 'ASCII', None
        if func_name == 'toEncoding':
            if not rest or _is_pair(rest[0]) or (not isinstance(rest[0], EnumValueExpr) and self._pair_kind(rest[0])):
                self.errors.append(SemanticError(
                    "toEncoding takes the Encoding first - s.toEncoding(Encoding.ASCII, 'x':'y', ...)", node.location))
                written = None
            else:
                target, rest = rest[0], rest[1:]
                symbol = self.symbol_table.lookup('Encoding')
                decl = getattr(symbol, 'declaration', None)
                given = self._visit_value_for(self.enum_type(decl, target.location), target) if decl is not None \
                    else self.visit(target)
                if getattr(given, 'name', None) != 'Encoding':
                    self.errors.append(SemanticError(
                        "Argument 2 to 'toEncoding': an Encoding - Encoding.ASCII or Encoding.UTF8", target.location))
                written = target.member if isinstance(target, EnumValueExpr) else None
                if written in ('UTF16', 'UTF32'):
                    self.errors.append(SemanticError(f"{written} is reserved - a string is UTF8 or ASCII for now "
                                                     f"(71.2, D.313)", target.location))
        elif rest and not self._pair_kind(rest[0]):
            fallback, rest = rest[0], rest[1:]
            if getattr(self.checked_receivers.get(id(fallback)) or self.visit(fallback), 'name', None) != 'char':
                self.errors.append(SemanticError(
                    "asciiOnly's second argument is the character for any not listed ('?'), then the pairs",
                    fallback.location))
            elif isinstance(fallback, LiteralExpr) and ord(str(fallback.value)[:1] or 'a') > 0x7F:
                self.errors.append(SemanticError("asciiOnly's character for the rest must be ASCII",
                                                 fallback.location))
        pairs, seen = [], {}
        lists = [arg for arg in rest if self._pair_kind(arg) == 'list']
        if lists and len(rest) > 1:
            self.errors.append(SemanticError(
                "A List of pairs goes alone - put every pair in it (pairs.add('x':'y'))", lists[0].location))
        for arg in rest:
            kind = self._pair_kind(arg)
            if kind in ('held', 'list'):                 # checked while running (71.2d2): an EncodingError
                if type(arg).__name__ not in HELD:
                    self.errors.append(SemanticError(
                        "Hold the pair in a variable first - a pair given here is a name, a field or an element",
                        arg.location))
                pairs.append(arg)
                continue
            pair = self._written_pair(arg)
            if pair is None:
                continue
            char, text = pair
            if char in seen:
                self.errors.append(SemanticError(f"'{_shown(char)}' is listed twice - one replacement for each "
                                                 "character", arg.location))
            seen[char] = True
            if written == 'ASCII' and any(ord(c) > 0x7F for c in text):
                self.errors.append(SemanticError(
                    f"'{_shown(char)}' is replaced with \"{_shown(text)}\" - ASCII can't hold it; the replacement must "
                    "be ASCII", arg.location))
            pairs.append(arg)
        node.recode_call = (func_name, target, fallback, pairs)
        node.resolved_arguments = list(node.arguments)
        node.inferred_type = PrimitiveType(location=node.location, name='string')
        return node.inferred_type

    def _pair_kind(self, arg):
        """'written' - `'x':'y'` in the call; 'held' - a CharacterReplace; 'list' - a List<CharacterReplace> (71.2d2)."""
        if _is_pair(arg):
            return 'written'
        if id(arg) not in self.checked_receivers:
            self._typed_once(arg)
        kind = self.checked_receivers.get(id(arg))
        if getattr(kind, 'name', None) == PAIR_STRUCT:
            return 'held'
        if type(kind).__name__ == 'ListType' and getattr(kind.element_type, 'name', None) == PAIR_STRUCT:
            return 'list'
        return None

    def _written_pair(self, arg):
        """A pair written in the call - its character and its replacement - else an error and None."""
        if not _is_pair(arg) or len(arg.arguments) != 2 \
                or not all(isinstance(a, LiteralExpr) for a in arg.arguments) \
                or arg.arguments[0].type_hint != 'char' or arg.arguments[1].type_hint not in ('char', 'string'):
            self.errors.append(SemanticError(
                "A replacement pair is 'x':'y', 'x':\"yz\" or 'x':\"\" - or a CharacterReplace, or a "
                "List<CharacterReplace>, held in a variable", arg.location))
            return None
        right = arg.arguments[1]
        if right.type_hint == 'char':
            arg.arguments[1] = LiteralExpr(location=right.location, value=right.value, type_hint='string')
        for a in arg.arguments:
            a.inferred_type = PrimitiveType(location=a.location, name=a.type_hint)
        return str(arg.arguments[0].value), str(arg.arguments[1].value)


def _shown(text: str) -> str:
    """Text for a message: a character past ASCII as \\uXXXX, so a message prints the same everywhere."""
    return ''.join(c if ord(c) < 0x80 else f'\\u{ord(c):04x}' for c in text)
