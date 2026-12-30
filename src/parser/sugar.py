"""Notations - sugar declarations (Task 72.3, D.328, D.332, D.334; variations 72.15, D.335-D.337):
`notation pattern [places] : replacement`, or `sugar` - the same declaration in two words (D.334): `notation` the
formal one, preferred in libraries and professional code; `sugar` the quick one, for small projects. Messages use the
word that was written.

A module declares short forms; a file that imports it with `import dsl <package>` writes them as if they were
Fusion's own - only that file (D.332):

    // com/myshop/Pricing/Pricing.fusion
    notation {percent}% over {over} : Discount(percent, over)

    // main.fusion
    import dsl com.myshop.Pricing
    Discount d = 10% over 100m          // Discount(10, 100m)

The pattern (D.336, D.337) - its items:
    words and symbols       over  %                 matched as written
    a quoted symbol         ':'                     a symbol of the pattern - a ':' must be quoted (the first
                                                    unquoted ':' ends the pattern)
    a hole                  {amount}                one simple value (Parser.parse_call - `10% over` never reads %
                                                    as the remainder)
    a typed hole            {amount: money}         only that kind of value; {text: literal} - text in quotes
    a whole expression      {amount...}             up to the pattern's next word or symbol
    an optional part        [memo {note}]           left out, the calls' arguments it fills are left out
    a repeated part         (then {stop})...        the hole a List of every value; `(, {stop})...` a list by
                                                    commas - stops before an item that doesn't fit (72.16g, D.389)
    a block                 {block}                 last - the block written after the match builds the object
Places after the pattern (D.335): `in arguments`, `in a List`, `as a statement`, `as a value` (a declaration's,
an assignment's or a return's value), `in <Type>` (inside a builder block of that type); none - wherever a value or
a statement starts.

Sugar is read from tokens alone (`collect`): a file's parser needs it before it parses the file, while the
package's own declarations are only loaded as a module later (src/modules/loader.py). Fusion's own notations
(src/stdlib/Fusion/notations.fusion - the replacement pairs 'x':'y', 72.7) come with every parser (`builtin_rules`).
"""

import copy
import json
import os
from dataclasses import dataclass, field, fields as dataclass_fields, is_dataclass
from typing import Callable, Dict, List, Optional, Tuple

from src.lexer.token import Token, TokenType
from src.utils.deep import any_of  # a walk that recurses - no C limit (HP.10)

KEYWORDS = ('notation', 'sugar')     # D.334 - interchangeable
LITERAL = 'literal'                  # a typed hole taking only text written in quotes (D.336 A)
BLOCK = 'block'                      # `{block}` last in a pattern (D.336 D)

_SKIP = ('location', 'inferred_type', 'declaration', 'scope', 'callee_declaration', 'resolved_arguments')

# What ends a statement - a pattern matched at a statement's start must reach one (72.3e)
_ENDS = (TokenType.NEWLINE, TokenType.EOF, TokenType.DEDENT, TokenType.RBRACE, TokenType.SEMICOLON)

PLACES_TEXT = 'in arguments, in a List, as a statement, as a value, in <Type>'

BUILTIN_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'stdlib', 'Fusion', 'notations.fusion')


@dataclass
class Hole:
    """One hole of a pattern: `{amount}`, `{amount: money}`, `{amount...}`, `{block}` (D.336)."""
    name: str
    kind: str = 'one'              # 'one' - a simple value; 'expr' - a whole expression; 'block'
    type: Optional[str] = None     # `{amount: money}` - 'money'; 'literal' - written text only
    optional: bool = False         # only inside [ ... ] - left out, its arguments not passed
    repeated: bool = False         # inside ( ... )... - its values a List


@dataclass
class SugarRule:
    """One `notation` / `sugar` declaration."""
    pattern: list            # items: ('text', TokenType, value), ('quoted', text), ('hole', name), ('opt' | 'rep', items)
    replacement: object      # the replacement as an expression, holes as IdentifierExpr
    holes: List[str]
    package: str             # where it was declared - a module id, or the file
    text: str                # the pattern as written, for messages
    key: Tuple[str, int]     # (file, line) - the same declaration found twice is one rule
    location: object = None
    module: Optional[str] = None   # the module its replacement's names belong to (the loader resolves them)
    imported: bool = False   # from `import dsl` - its words can't also be names declared in the file (72.3f)
    word: str = 'sugar'      # `notation` or `sugar` - as written (D.334)
    hole_info: Dict[str, Hole] = field(default_factory=dict)
    places: List[str] = field(default_factory=list)      # D.335 - [] anywhere
    has_block: bool = False  # `{block}` last (D.336 D)
    deprecated: Optional[str] = None   # `@deprecated("use ...")` above it - its text, '' with none (72.16d)

    def named(self) -> str:
        """`the notation '{percent} % over {over}'` - for messages."""
        return f"the {self.word} '{self.text}'"

    def words(self) -> List[str]:
        """The pattern's words - names that are not holes (`over`)."""
        found = []

        def walk(items):
            for item in items:
                if item[0] == 'text' and item[1] == TokenType.IDENTIFIER:
                    found.append(item[2])
                elif item[0] in ('opt', 'rep'):
                    walk(item[1])
        walk(self.pattern)
        return found

    def type_places(self) -> List[str]:
        return [p[5:] for p in self.places if p.startswith('type:')]


def pattern_end(tokens: List[Token], i: int) -> int:
    """The index of the `:` ending the pattern that starts at tokens[i] - the first one outside braces (a typed
    hole `{amount: money}` holds one; D.337), or -1 before the line ends."""
    depth = 0
    while i < len(tokens) and tokens[i].type not in (TokenType.NEWLINE, TokenType.EOF):
        kind = tokens[i].type
        if kind == TokenType.LBRACE:
            depth += 1
        elif kind == TokenType.RBRACE:
            depth -= 1
        elif kind == TokenType.COLON and depth <= 0:
            return i
        i += 1
    return -1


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
    return pattern_end(tokens, i + 1) != -1


def _quoted_text(token: Token) -> str:
    """`':'` or `"::"` in a pattern - the symbol or word it stands for (D.337)."""
    if token.type == TokenType.CHAR_LIT:
        from src.lexer.literals import decode_char_literal
        try:
            return decode_char_literal(token.value)
        except Exception:
            return token.value
    try:
        parts = json.loads(token.value)
        return ''.join(part[1] for part in parts if part[0] == 'STRING_PART')
    except (ValueError, IndexError, KeyError, TypeError):
        return token.value


def _read_places(tokens: List[Token]):
    """`in arguments, in a List, as a statement, as a value, in Journal` (D.335) - the places, or None when the
    tokens aren't a list of places."""
    places, k = [], 0
    while True:
        if k >= len(tokens):
            return None
        word = tokens[k]
        if not (word.type == TokenType.IN or (word.type == TokenType.IDENTIFIER and word.value == 'as')):
            return None
        k += 1
        rest = [t.value for t in tokens[k:k + 2]]
        if word.value == 'in' and rest[:1] == ['arguments']:
            places.append('arguments')
            k += 1
        elif word.value == 'in' and rest == ['a', 'List']:
            places.append('list')
            k += 2
        elif word.value == 'as' and len(rest) == 2 and rest[0] == 'a' and rest[1] in ('statement', 'value'):
            places.append(rest[1])
            k += 2
        elif word.value == 'in' and k < len(tokens) and tokens[k].type == TokenType.IDENTIFIER \
                and tokens[k].value[:1].isupper():
            name = tokens[k].value
            k += 1
            while k + 1 < len(tokens) and tokens[k].type == TokenType.DOT and tokens[k + 1].type == TokenType.IDENTIFIER:
                name += '.' + tokens[k + 1].value
                k += 2
            places.append('type:' + name)
        else:
            return None
        if k == len(tokens):
            return places
        if tokens[k].type != TokenType.COMMA:
            return None
        k += 1


def _looks_like_places(tokens: List[Token]) -> bool:
    """`in argument`, `as a stmt` - written as places but not one (an error, not a pattern)."""
    if not tokens or not (tokens[0].type == TokenType.IN or tokens[0].value == 'as'):
        return False
    if len(tokens) < 2 or tokens[1].type != TokenType.IDENTIFIER:
        return False
    if tokens[0].value == 'as' and tokens[1].value != 'a':
        return False
    return all(t.type in (TokenType.IDENTIFIER, TokenType.IN, TokenType.COMMA, TokenType.DOT) for t in tokens)


def read_rule(tokens: List[Token], start: int, package: str, module: Optional[str] = None) -> Tuple[SugarRule, int]:
    """The rule declared at tokens[start] (`notation` / `sugar`) and the index of the token ending its line. Raises
    ParserError for a pattern or replacement that can't be one (72.3b, 72.15)."""
    from src.parser.parser import Parser, ParserError
    sugar = tokens[start]
    word = sugar.value
    colon_at = pattern_end(tokens, start + 1)
    head = tokens[start + 1:colon_at]
    colon = tokens[colon_at]
    i = colon_at + 1
    replacement_tokens = []
    while tokens[i].type not in (TokenType.NEWLINE, TokenType.EOF):
        replacement_tokens.append(tokens[i])
        i += 1
    if not head:
        raise ParserError(sugar, f"A {word} declaration needs its pattern before ':' - {word} {{percent}}% over "
                                 f"{{over}} : Discount(percent, over)")
    # the places after the pattern (D.335): the first top-level `in` / `as` from which the rest are places
    places, pattern_tokens, depth = [], head, 0
    for k, token in enumerate(head):
        if token.type == TokenType.LBRACE:
            depth += 1
        elif token.type == TokenType.RBRACE:
            depth -= 1
        elif depth == 0 and k > 0 and (token.type == TokenType.IN or token.value == 'as'):
            found = _read_places(head[k:])
            if found is not None:
                places, pattern_tokens = found, head[:k]
                break
            if _looks_like_places(head[k:]):
                raise ParserError(token, f"Not a place for a {word} - the places are: {PLACES_TEXT}")
    holes: Dict[str, Hole] = {}
    pattern = _read_items(pattern_tokens, 0, len(pattern_tokens), word, holes, optional=False, repeated=False)
    text = _pattern_text(pattern)
    if not _has_text(pattern):
        raise ParserError(sugar, f"The {word} pattern '{text}' is holes only - it needs at least one word or symbol "
                                 f"to be recognised by")
    _check_order(pattern, holes, word, text, sugar, top=True)
    if not replacement_tokens:
        raise ParserError(colon, f"The {word} '{text}' needs what it stands for after ':' - an expression using its "
                                 f"holes")
    has_block = BLOCK in holes and holes[BLOCK].kind == 'block'
    if has_block:
        tail = replacement_tokens[-3:]
        if [t.type for t in tail] != [TokenType.LBRACE, TokenType.IDENTIFIER, TokenType.RBRACE] \
                or tail[1].value != BLOCK:
            raise ParserError(colon, f"The {word} '{text}' has a {{block}} - its replacement ends with it too: "
                                     f"StateMachine(name) {{block}}")
        replacement_tokens = replacement_tokens[:-3]
        if not replacement_tokens:
            raise ParserError(colon, f"The {word} '{text}' needs a call before its {{block}}")
    end = Token(TokenType.EOF, '', replacement_tokens[-1].location)
    parser = Parser(replacement_tokens + [end], sugars=[], builtin=False)
    try:
        replacement = parser.parse_expression()
        if not parser.is_at_end():
            raise ParserError(parser.peek(), "unexpected text")
    except ParserError as e:
        raise ParserError(replacement_tokens[0], f"The replacement of the {word} '{text}' is not an expression "
                                                 f"Fusion can read ({e.message})") from None
    used = set()
    _names(replacement, used)
    for name, hole in holes.items():
        if hole.kind == 'block':
            continue
        if name not in used:
            raise ParserError(colon, f"The hole {{{name}}} of the {word} '{text}' is never used in its replacement - "
                                     f"use it, or take it out of the pattern")
        if hole.optional and not _only_as_argument(replacement, name):
            raise ParserError(colon, f"The optional hole {{{name}}} of the {word} '{text}' is passed straight to a "
                                     f"call - debit(account, amount, memo = {name}) - so it can be left out")
    location = sugar.location
    rule = SugarRule(pattern=pattern, replacement=replacement, holes=list(holes), package=package, text=text,
                     key=(_same_file(str(getattr(location, 'filename', ''))), location.line), location=location,
                     module=module,
                     word=word, hole_info=holes, places=places, has_block=has_block,
                     deprecated=deprecated_before(tokens, start))
    return rule, i


def _same_file(name: str) -> str:
    """A file named one way in the module loader and another in the file's own parser is one file - a module using
    its own notation inside itself had it twice, 'matches two patterns' (found with 72.16d)."""
    return os.path.normcase(os.path.abspath(name)) if os.path.isfile(name) else name


_LINE_BREAKS = (TokenType.NEWLINE, TokenType.INDENT, TokenType.DEDENT)


def deprecated_before(tokens: List[Token], start: int) -> Optional[str]:
    """The `@deprecated("why")` on the annotation lines right above the declaration at tokens[start] (72.16d) - its
    text, '' when it gives none, None when there is none. The file's own parser checks the annotations themselves
    (read_annotations); this only reads them, from tokens, as `collect` must."""
    import json
    found, j = None, start - 1
    while True:
        while j >= 0 and tokens[j].type in _LINE_BREAKS:
            j -= 1
        end = j
        while j >= 0 and tokens[j].type not in _LINE_BREAKS:
            j -= 1
        line = tokens[j + 1:end + 1]
        if not line or line[0].type != TokenType.AT:
            return found
        for k, token in enumerate(line):
            if token.type == TokenType.AT and k + 1 < len(line) and line[k + 1].value == 'deprecated':
                text = ''
                if k + 3 < len(line) and line[k + 2].type == TokenType.LPAREN \
                        and line[k + 3].type == TokenType.STRING_LIT:
                    text = ''.join(part for _, part in json.loads(line[k + 3].value))
                found = text


def _read_items(tokens: List[Token], k: int, end: int, word: str, holes: Dict[str, Hole], optional: bool,
                repeated: bool) -> list:
    """The pattern's items from tokens[k:end] - text, quoted symbols, holes and groups."""
    from src.parser.parser import Parser, ParserError, type_text
    items = []
    while k < end:
        token = tokens[k]
        kind = token.type
        if kind == TokenType.LBRACE:                       # a hole
            close = k + 1
            while close < end and tokens[close].type != TokenType.RBRACE:
                close += 1
            inner = tokens[k + 1:close]
            if close >= end or not inner or inner[0].type != TokenType.IDENTIFIER:
                raise ParserError(token, f"A hole in a {word} pattern is a name in braces - {{percent}}, "
                                         f"{{amount: money}}, {{amount...}}")
            name = inner[0].value
            hole = Hole(name=name, optional=optional, repeated=repeated)
            rest = inner[1:]
            if rest and rest[-1].type == TokenType.RANGE:       # {amount...}
                hole.kind = 'expr'
                rest = rest[:-1]
            if rest:
                if rest[0].type != TokenType.COLON or len(rest) < 2:
                    raise ParserError(rest[0], "A typed hole is {name: type} - {amount: money}")
                if len(rest) == 2 and rest[1].value == LITERAL:
                    hole.type = LITERAL
                else:
                    tparser = Parser(rest[1:] + [Token(TokenType.EOF, '', rest[-1].location)], sugars=[], builtin=False)
                    try:
                        hole.type = type_text(tparser.parse_type())
                        if not tparser.is_at_end():
                            raise ParserError(tparser.peek(), 'unexpected')
                    except ParserError:
                        raise ParserError(rest[1], f"The hole {{{name}: ...}} names a type Fusion can't read - "
                                                   f"{{amount: money}}, {{text: literal}}") from None
            if name == BLOCK and not rest and hole.kind == 'one':
                hole.kind = 'block'
            if name in holes:
                first = holes[name]
                if not (repeated or first.repeated) or first.kind != hole.kind:
                    raise ParserError(inner[0], f"The hole {{{name}}} is named twice in this pattern - give each "
                                                f"hole its own name (only a repeated part may name one again)")
                if first.type and hole.type and first.type != hole.type:      # 72.15g
                    raise ParserError(inner[0], f"The hole {{{name}}} is given two types - {first.type} and "
                                                f"{hole.type}; write the type once, the repeat shares it")
                first.type = first.type or hole.type          # a repeat shares its first's type (72.15g)
                first.repeated = True
            else:
                holes[name] = hole
            items.append(('hole', name))
            k = close + 1
            continue
        if kind == TokenType.RBRACE:
            raise ParserError(token, f"A '}}' in a {word} pattern without its '{{name' - a hole is {{name}}")
        if kind == TokenType.LBRACKET:                     # [ optional part ]
            close = _closing(tokens, k, end, TokenType.LBRACKET, TokenType.RBRACKET, word)
            group = _read_items(tokens, k + 1, close, word, holes, True, repeated)
            if not group:
                raise ParserError(token, f"An optional part [ ] in a {word} pattern is empty")
            items.append(('opt', group))
            k = close + 1
            continue
        if kind == TokenType.LPAREN:                       # ( repeated part )...
            close = _closing(tokens, k, end, TokenType.LPAREN, TokenType.RPAREN, word)
            if close + 1 >= end or tokens[close + 1].type != TokenType.RANGE:
                raise ParserError(token, f"A ( ) in a {word} pattern is a part that repeats - written ( ... )... ; "
                                         f"a bracket of the text itself in quotes: '('")
            group = _read_items(tokens, k + 1, close, word, holes, optional, True)
            if not group:
                raise ParserError(token, f"A repeated part ( )... in a {word} pattern is empty")
            items.append(('rep', group))
            k = close + 2
            continue
        if kind in (TokenType.CHAR_LIT, TokenType.STRING_LIT):    # ':' - a symbol of the pattern (D.337)
            items.append(('quoted', _quoted_text(token)))
            k += 1
            continue
        items.append(('text', kind, token.value))
        k += 1
    return items


def _closing(tokens, k, end, opening, closing, word) -> int:
    from src.parser.parser import ParserError
    depth = 0
    for j in range(k, end):
        if tokens[j].type == opening:
            depth += 1
        elif tokens[j].type == closing:
            depth -= 1
            if depth == 0:
                return j
    raise ParserError(tokens[k], f"A '{tokens[k].value}' in a {word} pattern without its closing one")


def _has_text(items) -> bool:
    return any_of(item[0] in ('text', 'quoted') or (item[0] in ('opt', 'rep') and _has_text(item[1])) for item in items)


def _check_order(items, holes: Dict[str, Hole], word, text, where, top) -> None:
    """A whole-expression hole needs a word or symbol after it (or ends the pattern); `{block}` comes last."""
    from src.parser.parser import ParserError
    for n, item in enumerate(items):
        if item[0] in ('opt', 'rep'):
            _check_order(item[1], holes, word, text, where, False)
            continue
        if item[0] != 'hole':
            continue
        following = items[n + 1] if n + 1 < len(items) else None
        hole = holes[item[1]]
        if hole.kind == 'block' and (following is not None or not top):
            raise ParserError(where, f"{{block}} comes last in the {word} pattern '{text}'")
        if hole.kind == 'expr' and ((following is None and not top) or
                                    (following is not None and following[0] not in ('text', 'quoted'))):
            raise ParserError(where, f"The whole-expression hole {{{item[1]}...}} in the {word} pattern '{text}' "
                                     f"needs a word or symbol after it, where it ends")


def _pattern_text(items) -> str:
    out = []
    for item in items:
        if item[0] == 'hole':
            out.append('{' + item[1] + '}')
        elif item[0] == 'quoted':
            out.append(f"'{item[1]}'")
        elif item[0] == 'opt':
            out.append('[' + _pattern_text(item[1]) + ']')
        elif item[0] == 'rep':
            out.append('(' + _pattern_text(item[1]) + ')...')
        else:
            out.append(item[2])
    return ' '.join(out)


def _only_as_argument(replacement, name: str) -> bool:
    """Whether every use of the hole `name` is a call's argument by itself - so it can be left out (D.336 B)."""
    from src.parser.ast_nodes import CallExpr, IdentifierExpr, NamedArgument
    ok = [True]

    def walk(node, as_argument):
        if isinstance(node, list):
            for item in node:
                walk(item, as_argument)
            return
        if not is_dataclass(node) or isinstance(node, type):
            return
        if isinstance(node, IdentifierExpr) and node.name == name and not as_argument:
            ok[0] = False
        if isinstance(node, CallExpr):
            walk(node.callee, False)
            for argument in node.arguments:
                value = argument.value if isinstance(argument, NamedArgument) else argument
                walk(value, isinstance(value, IdentifierExpr))
            return
        for f in dataclass_fields(node):
            if f.name not in _SKIP:
                walk(getattr(node, f.name), False)
    walk(replacement, False)
    return ok[0]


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


_BUILTIN: List[SugarRule] = []


def builtin_rules() -> List[SugarRule]:
    """Fusion's own notations (72.7) - src/stdlib/Fusion/notations.fusion, read once."""
    if not _BUILTIN and os.path.exists(BUILTIN_FILE):
        from src.lexer.lexer import Lexer
        with open(BUILTIN_FILE, encoding='utf-8') as f:
            tokens = Lexer(f.read(), 'Fusion notations').tokenize()
        for i in range(len(tokens)):
            if is_sugar_line(tokens, i):
                rule = read_rule(tokens, i, 'Fusion')[0]
                rule.builtin = True
                _BUILTIN.append(rule)
    return list(_BUILTIN)


def expand(rule: SugarRule, values: dict, location, missing=()) -> object:
    """The replacement with its holes filled in; its own nodes placed where the sugar was written and marked with
    the module whose names they use (`sugar_module` - the loader resolves them there). `missing` - optional holes
    left out: the call arguments they fill are dropped (D.336 B)."""
    from src.parser.ast_nodes import CallExpr, IdentifierExpr, NamedArgument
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
        if isinstance(node, CallExpr) and missing:
            node.arguments = [a for a in node.arguments
                              if not (isinstance(a.value if isinstance(a, NamedArgument) else a, IdentifierExpr)
                                      and (a.value if isinstance(a, NamedArgument) else a).name in missing)]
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
