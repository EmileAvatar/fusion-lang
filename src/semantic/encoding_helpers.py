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
from src.utils.deep import all_of, any_of  # a walk that recurses - no C limit (HP.10)

ENCODING_CALLS = ('byteSize', 'toText', 'toBytes', 'toEncoding', 'asciiOnly', 'fitsIn', 'isText')
PAIR_STRUCT = 'CharacterReplace'          # the built-in struct of a replacement pair (D.303, D.304)
HELD = ('IdentifierExpr', 'MemberExpr', 'IndexExpr')   # read in place: a name, a field, an element (71.2d2)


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
    """`struct CharacterReplace { string textToReplace, string textReplacing }` (71.2d, D.303, D.304; any text since
    71.2d3, D.315) - added to a program that uses a replacement pair; a program's own CharacterReplace stays its own."""
    from src.parser.ast_nodes import StructDecl, StructField
    if any(isinstance(d, StructDecl) and d.name == PAIR_STRUCT for d in program.declarations) \
            or not _uses_pairs(program):
        return
    where = program.location
    decl = StructDecl(location=where, name=PAIR_STRUCT, fields=[
        StructField(location=where, field_type=PrimitiveType(location=where, name='string'), name='textToReplace'),
        StructField(location=where, field_type=PrimitiveType(location=where, name='string'), name='textReplacing')])
    decl.added_by_compiler = True
    program.declarations.insert(0, decl)


class EncodingHelpersMixin:
    """The type rules of byteSize, toText and toBytes(encoding)."""

    def is_encoding_call(self, node, func_name: str) -> bool:
        """toBytes(x, Encoding.UTF16) - not toBytes(x, bigEndian); asciiOnly only with pairs."""
        if func_name == 'asciiOnly':
            return any_of(self._pair_kind(arg) for arg in node.arguments[1:])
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
        """`s.toEncoding(e, 'x':'y', ...)` and `asciiOnly(s, ['?',] 'x':'y', ...)` (71.2d, D.301; 71.2d3, D.315): the
        pairs - `CharacterReplace... pairs`, the variadic rule: one by one, or one List / array alone. Written ones are
        checked here (the target can hold each replacement, a text listed once, none hidden by an earlier one); the
        rest while running. The first listed wins. `recode_call` - (name, target, fallback, pairs, mode, the List):
        'table' the pairs read in place, 'list' a List held, 'temp' a List made for the call (freed after)."""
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
        pairs, seen = [], []
        lists = [arg for arg in rest if self._pair_kind(arg) == 'list']
        if lists and len(rest) > 1:
            self.errors.append(SemanticError(
                "A List of pairs goes alone - put every pair in it (pairs.add('x':'y'))", lists[0].location))
        for arg in rest:
            kind = self._pair_kind(arg)
            if kind in ('held', 'list'):                 # checked while running (71.2d2): an EncodingError
                pairs.append(arg)
                continue
            pair = self._written_pair(arg)
            if pair is None:
                continue
            if pair == 'made':                           # CharacterReplace(a, b) of values - checked while running
                pairs.append(arg)
                continue
            find, text = pair
            if find in seen:
                self.errors.append(SemanticError(f"'{_shown(find)}' is listed twice - one replacement for each "
                                                 "text", arg.location))
            else:
                hidden = next((s for s in seen if find.startswith(s)), None)
                if hidden is not None:
                    self.warnings.append(SemanticError(
                        f"'{_shown(find)}' is never replaced - '{_shown(hidden)}' comes first and wins; list the "
                        "longer text first", arg.location))
            seen.append(find)
            if written == 'ASCII' and any(ord(c) > 0x7F for c in text):
                self.errors.append(SemanticError(
                    f"'{_shown(find)}' is replaced with \"{_shown(text)}\" - ASCII can't hold it; the replacement must "
                    "be ASCII", arg.location))
            pairs.append(arg)
        mode, made = self._pairs_mode(pairs, lists)
        node.recode_call = (func_name, target, fallback, pairs, mode, made)
        node.resolved_arguments = list(node.arguments)
        node.inferred_type = PrimitiveType(location=node.location, name='string')
        return node.inferred_type

    def _pairs_mode(self, pairs, lists):
        """How the C gets the pairs: 'table' - each read in place (written, or a name / field / element); 'list' - a
        List held; 'temp' - a List made for the call and freed after (an array, a List from a call, or a pair from a
        call among the values - each value evaluated once)."""
        from src.parser.ast_nodes import ArrayLiteralExpr, MemberExpr, CallExpr as Call, StructType, ListType
        if lists and len(pairs) == 1:
            given = pairs[0]
            kind = self.checked_receivers.get(id(given))
            if isinstance(kind, ListType) and not kind.array_form and type(given).__name__ in HELD:
                return 'list', given
            if isinstance(kind, ListType) and not kind.array_form:
                return 'temp', given                      # a List from a call - ours to free
            made = Call(location=given.location, arguments=[],
                        callee=MemberExpr(location=given.location, object=given, member='toList'))
            self.visit(made)
            return 'temp', made
        if all_of(_is_pair(p) and getattr(p, 'written_pair', False) or type(p).__name__ in HELD for p in pairs):
            return 'table', None
        where = pairs[0].location
        made = ArrayLiteralExpr(location=where, elements=list(pairs))
        for p in pairs:
            self.checked_receivers.pop(id(p), None)
        expected = ListType(location=where, element_type=StructType(location=where, name=PAIR_STRUCT,
                                                                     declaration=self._pair_declaration()))
        self._visit_value_for(expected, made)
        return 'temp', made

    def _pair_declaration(self):
        symbol = self.symbol_table.lookup(PAIR_STRUCT)
        return getattr(symbol, 'declaration', None)

    def _pair_kind(self, arg):
        """'written' - `'x':'y'` in the call; 'held' - a CharacterReplace; 'list' - a List<CharacterReplace> (71.2d2)."""
        if _is_pair(arg):
            return 'written'
        if id(arg) not in self.checked_receivers:
            self._typed_once(arg)
        kind = self.checked_receivers.get(id(arg))
        if getattr(kind, 'name', None) == PAIR_STRUCT:
            return 'held'
        if type(kind).__name__ in ('ListType', 'ArrayType') \
                and getattr(kind.element_type, 'name', None) == PAIR_STRUCT:
            return 'list'
        return None

    def _written_pair(self, arg):
        """A pair written in the call - its text and its replacement; 'made' for CharacterReplace(a, b) of other
        values (checked while running); else an error and None."""
        if _is_pair(arg) and len(arg.arguments) == 2 \
                and not all(isinstance(a, LiteralExpr) for a in arg.arguments):
            kind = self.visit(arg)
            if getattr(kind, 'name', None) == PAIR_STRUCT:
                return 'made'
            return None
        if not _is_pair(arg) or len(arg.arguments) != 2 \
                or any(a.type_hint not in ('char', 'string') for a in arg.arguments):
            self.errors.append(SemanticError(
                "A replacement pair is 'x':'y', \"ab\":\"c\" or 'x':\"\" - or a CharacterReplace, a List or an "
                "array of them", arg.location))
            return None
        for n, part in enumerate(arg.arguments):
            if part.type_hint == 'char':
                arg.arguments[n] = LiteralExpr(location=part.location, value=part.value, type_hint='string')
        if str(arg.arguments[0].value) == '':
            self.errors.append(SemanticError("A replacement pair's first text is empty - nothing to replace",
                                             arg.location))
        for a in arg.arguments:
            a.inferred_type = PrimitiveType(location=a.location, name=a.type_hint)
        arg.written_pair = True
        arg.inferred_type = StructTypeOf(arg.location, self._pair_declaration())
        return str(arg.arguments[0].value), str(arg.arguments[1].value)


def StructTypeOf(location, declaration):
    """The type CharacterReplace - a written pair's type, for a List made of the pairs."""
    from src.parser.ast_nodes import StructType
    return StructType(location=location, name=PAIR_STRUCT, declaration=declaration)


def _shown(text: str) -> str:
    """Text for a message: a character past ASCII as \\uXXXX, so a message prints the same everywhere."""
    return ''.join(c if ord(c) < 0x80 else f'\\u{ord(c):04x}' for c in text)
