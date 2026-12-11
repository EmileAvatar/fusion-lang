"""Regions and documentation comments (Task 69.2, D.281, D.282).

- `#Region <name>` / `#End Region` (any case - `#region`, `#REGION`, `#endregion` too; Fusion writes Region): a
  line of its own, read here and turned into a comment line so line numbers and indentation stay as they are -
  no effect on the program. One never closed, or an end with no region open: a warning.
- `/** ... */` just above a declaration: the lexer keeps its text (`TokenList.doc_comments`, by the line it ends
  on); the parser puts a `DocComment` on the declaration below it (`decl.doc`).
"""

import re
import textwrap
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple

_REGION = re.compile(r'^([ \t]*)#[ \t]*(end[ \t]*region|region)\b(.*)$', re.IGNORECASE)


@dataclass
class Region:
    name: str
    line: int
    end_line: Optional[int] = None


def mark_regions(source: str) -> Tuple[str, List[Region], List[Tuple[str, int]]]:
    """Each region line becomes a `//` comment; returns (source, regions, [(warning, line)])."""
    lines = source.split('\n')
    regions: List[Region] = []
    open_ones: List[Region] = []
    warnings: List[Tuple[str, int]] = []
    for number, text in enumerate(lines, start=1):
        found = _REGION.match(text)
        if not found:
            continue
        indent, word, rest = found.groups()
        if word.lower().replace(' ', '').replace('\t', '') == 'endregion':
            if open_ones:
                open_ones.pop().end_line = number
            else:
                warnings.append(("'#End Region' with no '#Region' open - nothing to close", number))
        else:
            region = Region(name=rest.strip(), line=number)
            regions.append(region)
            open_ones.append(region)
        lines[number - 1] = indent + '//' + text[len(indent) + 2:]   # '#R' -> '//': the same length, columns kept
    for region in open_ones:
        warnings.append((f"'#Region {region.name}' is never closed - write '#End Region' where it ends", region.line))
    return '\n'.join(lines), regions, warnings


class TokenList(list):
    """The lexer's tokens, with what it read beside them: doc comments by end line, and the regions."""
    doc_comments: Dict[int, Tuple[int, str]] = {}
    regions: List[Region] = []


@dataclass
class DocComment:
    """A documentation comment, read: its text, then the tags."""
    summary: str = ''
    params: Dict[str, str] = field(default_factory=dict)
    returns: str = ''
    example: str = ''
    tags: List[Tuple[str, str]] = field(default_factory=list)     # any other @tag, kept as written
    location: object = None

    @property
    def why(self) -> str:
        """A doc comment starting `WHY:` - level 3, an implementation decision (69.3, D.284)."""
        return self.summary[4:].strip() if self.summary.upper().startswith('WHY:') else ''


def read_doc_comment(text: str, location=None) -> DocComment:
    """`/** ... */` -> a DocComment: the lines with their leading `*` taken off; `@param name text`,
    `@return text`, `@example` (the lines after it, until the next tag)."""
    body = text[3:-2] if text.endswith('*/') else text[3:]
    lines = []
    for line in body.split('\n'):
        stripped = line.strip()
        if stripped.startswith('*'):
            stripped = stripped[1:]
            if stripped.startswith(' '):
                stripped = stripped[1:]
        lines.append(stripped.rstrip())
    doc = DocComment(location=location)
    summary: List[str] = []
    current = None          # (tag, name, [lines])
    parts = []
    for line in lines:
        if line.startswith('@'):
            if current:
                parts.append(current)
            tag, _, rest = line[1:].partition(' ')
            current = (tag, rest, [])
        elif current:
            current[2].append(line)
        else:
            summary.append(line)
    if current:
        parts.append(current)
    doc.summary = '\n'.join(summary).strip()
    for tag, rest, more in parts:
        extra = '\n'.join(more).strip()
        if tag == 'param':
            name, _, what = rest.strip().partition(' ')
            doc.params[name] = (what.strip() + ('\n' + extra if extra else '')).strip()
        elif tag in ('return', 'returns'):
            doc.returns = (rest.strip() + ('\n' + extra if extra else '')).strip()
        elif tag == 'example':
            doc.example = textwrap.dedent('\n'.join([rest] + more if rest.strip() else more)).strip('\n')
        else:
            doc.tags.append((tag, (rest.strip() + ('\n' + extra if extra else '')).strip()))
    return doc
