"""Encoding helpers (71.2b, D.299): how many bytes text takes in an encoding, and the bytes themselves.

    int a = '\u00e9'.byteSize(Encoding.UTF8)      // 2 (e-acute) - a char or a string; the encoding optional
    bytes raw = "hello".toBytes(Encoding.UTF16)   // 10 bytes - UTF-16 little-endian, no byte-order mark
    string back = Bytes.toText(raw, Encoding.UTF16)

A character the encoding can't hold is an EncodingError (a TextEncodingError) - never changed or dropped; caught or
going up like any error. Given no encoding: a string's own (`name.encoding`, 71.2), else the project's.
`EncodingHelpersMixin` is a mixin of the type checker; the C is in c_bytes.py (fusion_*_byteSize, _toBytesIn, toText).
"""

from src.parser.ast_nodes import IdentifierExpr, LiteralExpr, PrimitiveType
from .errors import SemanticError

ENCODING_CALLS = ('byteSize', 'toText', 'toBytes')


class EncodingHelpersMixin:
    """The type rules of byteSize, toText and toBytes(encoding)."""

    def is_encoding_call(self, node, func_name: str) -> bool:
        """toBytes(x, Encoding.UTF16) - not toBytes(x, bigEndian)."""
        if func_name != 'toBytes':
            return True
        if len(node.arguments) != 2:
            return False
        second = node.arguments[1]
        if isinstance(second, LiteralExpr):
            return False
        return getattr(self._typed_once(second), 'name', None) == 'Encoding'

    def check_encoding_call(self, node, func_name: str):
        args = node.arguments
        first = {'byteSize': ('char', 'string'), 'toText': ('bytes',), 'toBytes': ('char', 'string')}[func_name]
        result = {'byteSize': 'int', 'toText': 'string', 'toBytes': 'bytes'}[func_name]
        if not 1 <= len(args) <= 2 or (func_name == 'toBytes' and len(args) != 2):
            self.errors.append(SemanticError(
                f"{func_name} takes {' or '.join(first)} and an optional Encoding, got {len(args)} argument(s)",
                node.location))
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
                      'toBytes': f'fusion_{prefix}_toBytesIn'}[func_name]
        own = None                                          # the string's own encoding, when it has one
        if len(args) == 1 and isinstance(args[0], IdentifierExpr):
            held = self.symbol_table.lookup(args[0].name)
            if getattr(getattr(held, 'declaration', None), 'string_limited', False):
                own = args[0]
        node.encoding_call = (c_function, own, result)
        node.resolved_arguments = list(args)
        node.inferred_type = PrimitiveType(location=node.location, name=result)
        return node.inferred_type
