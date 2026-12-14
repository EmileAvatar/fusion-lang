"""Notations - sugar declarations (Task 72.3, D.328, D.332, D.334): `notation pattern : replacement`, or `sugar` -
the same declaration in two words (D.334): `notation` the formal one, preferred in libraries and professional code;
`sugar` the quick one, for small projects. Messages use the word that was written.

A module declares short forms; a file that imports it with `import dsl <package>` writes them as if they were
Fusion's own - only that file (D.332):

    // com/myshop/Pricing/Pricing.fusion
    sugar {percent}% over {over} : Discount(percent, over)

    // main.fusion
    import dsl com.myshop.Pricing
    Discount d = 10% over 100m          // Discount(10, 100m)

The pattern is words, symbols and holes `{name}`; after the first `:` comes the replacement - an expression using
every hole. Where a value starts (or a statement), each pattern is tried; a hole takes one simple value (a literal,
a name, a call, a member, anything in brackets - Parser.parse_call), so `10% over 100m` never reads `%` as the
remainder. The match becomes the replacement with the holes filled in, then checked as ordinary Fusion.

Sugar is read from tokens alone (`collect`): a file's parser needs it before it parses the file, while the
package's own declarations are only loaded as a module later (src/modules/loader.py).
"""

import copy
import os
from dataclasses import dataclass, fields as dataclass_fields, is_dataclass
from typing import Callable, List, Optional, Tuple

from src.lexer.token import Token, TokenType

KEYWORDS = ('notation', 'sugar')     # D.334 - interchangeable

_SKIP = ('location', 'inferred_type', 'declaration', 'scope', 'callee_declaration', 'resolved_arguments')

# What ends a statement - a pattern matched at a statement's start must reach one (72.3e)
_ENDS = (TokenType.NEWLINE, TokenType.EOF, TokenType.DEDENT, TokenType.RBRACE, TokenType.SEMICOLON)


@dataclass
class SugarRule:
    """One `sugar` declaration."""
    pattern: list            # ('hole', name) or ('text', TokenType, value), in order
    replacement: object      # the replacement as an expression, holes as IdentifierExpr
    holes: List[str]
    package: str             # where it was declared - a module id, or the file
    text: str                # the pattern as written, for messages
    key: Tuple[str, int]     # (file, line) - the same declaration found twice is one rule
    location: object = None
    module: Optional[str] = None   # the module its replacement's names belong to (the loader resolves them)
    imported: bool = False   # from `import dsl` - its words can't also be names declared in the file (72.3f)
    word: str = 'sugar'      # `notation` or `sugar` - as written (D.334)

    def named(self) -> str:
        """`the notation '{percent} % over {over}'` - for messages."""
        return f"the {self.word} '{self.text}'"

    def words(self) -> List[str]:
        """The pattern's words - names that are not holes (`over`)."""
        return [item[2] for item in self.pattern if item[0] == 'text' and item[1] == TokenType.IDENTIFIER]


def is_sugar_line(tokens: List[Token], i: int) -> bool:
    """Whether a top-level `notation` / `sugar` declaration starts at tokens[i] - a word only there: first on its
    line, at column 1, followed by its pattern (not `=`, `.`, `(`), with a `:` before the line ends."""
    token = tokens[i]
    if token.type != TokenType.IDENTIFIER or token.value not in KEYWORDS or token.location.column != 1:
        return False
    if i > 0 and tokens[i - 1].type not in (TokenType.NEWLINE, TokenType.DEDENT, TokenType.INDENT):
        return False
    after = tokens[i + 1].type if i + 1 < len(tokens) else TokenType.EOF
    if after in (TokenType.ASSIGN, TokenType.DOT, TokenType.LPAREN, TokenType.NEWLINE, TokenType.EOF):
        return False
    j = i + 1
    while j < len(tokens) and tokens[j].type not in (TokenType.NEWLINE, TokenType.EOF):
        if tokens[j].type == TokenType.COLON:
            return True
        j += 1
    return False


def read_rule(tokens: List[Token], start: int, package: str, module: Optional[str] = None) -> Tuple[SugarRule, int]:
    """The rule declared at tokens[start] (`sugar`) and the index of the token ending its line. Raises
    ParserError for a pattern or replacement that can't be one (72.3b)."""
    from src.parser.parser import Parser, ParserError
    from src.parser.ast_nodes import IdentifierExpr
    sugar = tokens[start]
    word = sugar.value
    i = start + 1
    pattern_tokens = []
    while tokens[i].type != TokenType.COLON:
        pattern_tokens.append(tokens[i])
        i += 1
    colon = tokens[i]
    i += 1
    replacement_tokens = []
    while tokens[i].type not in (TokenType.NEWLINE, TokenType.EOF):
        replacement_tokens.append(tokens[i])
        i += 1
    if not pattern_tokens:
        raise ParserError(sugar, f"A {word} declaration needs its pattern before ':' - {word} {{percent}}% over "
                                 f"{{over}} : Discount(percent, over)")
    pattern, holes, k = [], [], 0
    while k < len(pattern_tokens):
        token = pattern_tokens[k]
        if token.type == TokenType.LBRACE:
            if k + 2 >= len(pattern_tokens) or pattern_tokens[k + 1].type != TokenType.IDENTIFIER \
                    or pattern_tokens[k + 2].type != TokenType.RBRACE:
                raise ParserError(token, f"A hole in a {word} pattern is a name in braces - {{percent}}")
            name = pattern_tokens[k + 1].value
            if name in holes:
                raise ParserError(pattern_tokens[k + 1], f"The hole {{{name}}} is named twice in this pattern - "
                                                         f"give each hole its own name")
            holes.append(name)
            pattern.append(('hole', name))
            k += 3
            continue
        if token.type == TokenType.RBRACE:
            raise ParserError(token, f"A '}}' in a {word} pattern without its '{{name' - a hole is {{name}}")
        pattern.append(('text', token.type, token.value))
        k += 1
    text = ' '.join('{' + item[1] + '}' if item[0] == 'hole' else item[2] for item in pattern)
    if not any(item[0] == 'text' for item in pattern):
        raise ParserError(sugar, f"The {word} pattern '{text}' is holes only - it needs at least one word or symbol "
                                 f"to be recognised by")
    if not replacement_tokens:
        raise ParserError(colon, f"The {word} '{text}' needs what it stands for after ':' - an expression using its "
                                 f"holes")
    end = Token(TokenType.EOF, '', replacement_tokens[-1].location)
    parser = Parser(replacement_tokens + [end])
    try:
        replacement = parser.parse_expression()
        if not parser.is_at_end():
            raise ParserError(parser.peek(), "unexpected text")
    except ParserError as e:
        raise ParserError(replacement_tokens[0], f"The replacement of the {word} '{text}' is not an expression "
                                                 f"Fusion can read ({e.message})") from None
    used = set()
    _names(replacement, used)
    for name in holes:
        if name not in used:
            raise ParserError(colon, f"The hole {{{name}}} of the {word} '{text}' is never used in its replacement - "
                                     f"use it, or take it out of the pattern")
    location = sugar.location
    rule = SugarRule(pattern=pattern, replacement=replacement, holes=holes, package=package, text=text,
                     key=(str(getattr(location, 'filename', '')), location.line), location=location, module=module,
                     word=word)
    return rule, i


def _names(node, found: set) -> None:
    """Every identifier's name in an expression."""
    from src.parser.ast_nodes import IdentifierExpr
    if isinstance(node, list):
        for item in node:
            _names(item, found)
        return
    if not is_dataclass(node) or isinstance(node, type):
        return
    if isinstance(node, IdentifierExpr):
        found.add(node.name)
    for f in dataclass_fields(node):
        if f.name not in _SKIP:
            _names(getattr(node, f.name), found)


def collect(folder: str, package: str, lex: Callable[[str, str], List[Token]],
            module: Optional[str] = None) -> List[SugarRule]:
    """Every sugar declared in a module folder's files, read from their tokens (72.3c)."""
    rules = []
    for name in sorted(os.listdir(folder)):
        if not name.endswith('.fusion'):
            continue
        path = os.path.join(folder, name)
        with open(path, encoding='utf-8') as f:
            tokens = lex(f.read(), path)
        for i in range(len(tokens)):
            if is_sugar_line(tokens, i):
                rules.append(read_rule(tokens, i, package, module)[0])
    return rules


def expand(rule: SugarRule, values: dict, location) -> object:
    """The replacement with its holes filled in; its own nodes placed where the sugar was written and marked with
    the module whose names they use (`sugar_module` - the loader resolves them there)."""
    from src.parser.ast_nodes import IdentifierExpr
    used = set()

    def fill(node):
        if isinstance(node, list):
            for index, item in enumerate(node):
                new = fill(item)
                if new is not item:
                    node[index] = new
            return node
        if not is_dataclass(node) or isinstance(node, type) or getattr(node, '__dataclass_params__').frozen:
            return node
        if isinstance(node, IdentifierExpr) and node.name in values:
            value = values[node.name]
            if node.name in used:                 # a hole used twice - each place its own copy
                value = copy.deepcopy(value)
            used.add(node.name)
            return value
        if hasattr(node, 'location') and not isinstance(node, Token):
            node.location = location
        if isinstance(node, IdentifierExpr) and rule.module:
            node.sugar_module = rule.module
        if type(node).__name__ == 'StructType' and rule.module:
            node.sugar_module = rule.module
        for f in dataclass_fields(node):
            if f.name not in _SKIP:
                old = getattr(node, f.name)
                new = fill(old)
                if new is not old:
                    setattr(node, f.name, new)
        return node

    return fill(copy.deepcopy(rule.replacement))
