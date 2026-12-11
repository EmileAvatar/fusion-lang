"""Annotations (Task 69.1, D.280): `@deprecated("why")` / `@todo("what")` before a declaration.

Built-in ones only for now (more may come - your own with R13.2's permissions). The parser reads them
before a top-level declaration or a class member and keeps them on what follows as `annotations`
(a list of `Annotation`) - a plain attribute, not a dataclass field, so no pass walks it.
src/semantic/annotations.py reads them: each use of something `@deprecated` is a warning.
"""

from dataclasses import dataclass, field
from typing import List

from src.lexer.token import TokenType

# name -> (what it does, the most values it takes, the fewest)
KNOWN = {
    'deprecated': ('a warning at each use, naming why', 1, 0),
    'todo': ('listed by --todo', 1, 1),
}


@dataclass
class Annotation:
    name: str
    values: List[str] = field(default_factory=list)
    location: object = None

    def text(self) -> str:
        return self.values[0] if self.values else ''


def annotation_of(decl, name: str):
    """The annotation `name` on a declaration, or None."""
    for a in getattr(decl, 'annotations', None) or ():
        if a.name == name:
            return a
    return None


class Marks(list):
    """A declaration's annotations, and the doc comment right above them (`doc` - 69.2) - an empty list may
    still carry a doc."""
    doc = None


class AnnotationParsing:
    """A mixin of the Parser."""

    def doc_above(self, line: int):
        """The `/** ... */` ending on the line right above `line` (69.2, D.281), read - or None."""
        from src.lexer.doc_comments import read_doc_comment
        from src.lexer.token import SourceLocation
        found = getattr(self.tokens, 'doc_comments', {}).get(line - 1)
        if found is None:
            return None
        first_line, text = found
        return read_doc_comment(text, SourceLocation(self.peek().location.filename, first_line, 1))

    def read_annotations(self) -> List[Annotation]:
        """`@name` or `@name("text")`, each on its own line (or several on one), before a declaration; the doc
        comment right above the first of them (or the declaration) rides along as `.doc`."""
        from src.parser.parser import ParserError
        found = Marks()
        found.doc = self.doc_above(self.peek().location.line)
        while self.check(TokenType.AT):
            at = self.advance()
            if not self.check(TokenType.IDENTIFIER):
                raise ParserError(self.peek(), "Expected an annotation's name after '@' - "
                                               + self._known_annotations())
            name_token = self.advance()
            name = name_token.value
            if name not in KNOWN:
                raise ParserError(name_token, f"'@{name}' is not an annotation Fusion knows - "
                                              + self._known_annotations())
            if any(a.name == name for a in found):
                raise ParserError(name_token, f"'@{name}' is written twice on one declaration")
            values = []
            if self.match(TokenType.LPAREN):
                if not self.check(TokenType.RPAREN):
                    values.append(self._annotation_text(name))
                    while self.match(TokenType.COMMA):
                        values.append(self._annotation_text(name))
                self.consume(TokenType.RPAREN, f"Expected ')' after '@{name}''s text")
            most, fewest = KNOWN[name][1], KNOWN[name][2]
            if len(values) > most:
                raise ParserError(name_token, f"'@{name}' takes one text at most: @{name}(\"...\")")
            if len(values) < fewest:
                raise ParserError(name_token, f"'@{name}' needs its text: @{name}(\"...\")")
            found.append(Annotation(name=name, values=values, location=at.location))
            while self.match(TokenType.NEWLINE):
                pass
        return found

    def _annotation_text(self, name: str) -> str:
        from src.parser.parser import ParserError
        import json
        token = self.peek()
        if token.type != TokenType.STRING_LIT:
            raise ParserError(token, f"'@{name}' takes a text in quotes: @{name}(\"...\")")
        parts = json.loads(token.value)
        if any(kind != 'STRING_PART' for kind, _ in parts):
            raise ParserError(token, f"'@{name}''s text is written as it is - no {{...}} in it")
        self.advance()
        return ''.join(text for _, text in parts)

    @staticmethod
    def _known_annotations() -> str:
        return "the known ones: " + ', '.join(f"@{n} ({what})" for n, (what, _, _) in KNOWN.items())

    @staticmethod
    def attach_annotations(items, annotations) -> None:
        """Put the annotations (and the doc comment - 69.2) on each item - a property's or event's get / set /
        add methods too."""
        doc = getattr(annotations, 'doc', None)
        for item in items:
            if annotations:
                item.annotations = list(annotations)
            if doc is not None:
                item.doc = doc

    def annotation_misplaced(self, annotations, what: str):
        from src.parser.parser import ParserError
        if annotations:
            raise ParserError(self.peek(), f"An annotation (@{annotations[0].name}) goes right before a "
                                           f"declaration - a function, class, struct, field or property - "
                                           f"not {what}")
