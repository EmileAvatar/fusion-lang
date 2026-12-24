"""A notation's errors in the words the user wrote (72.16a, D.385).

A type error in a hole's value is reported by the check that found it - "Argument 1 to 'Pricing.Discount' (field
'percent'): expected int, got string" - about a call the user never wrote. `reword` names the notation, its package
and the hole instead, at the value's own place, with the Fusion it became as a second line.
"""

import re

from src.semantic.errors import SemanticError

# The checks' type mismatches - "expected int, got string", "must be string, got int"
_MISMATCH = re.compile(r"(?:expected|must be) (?P<expected>[^,]+?), got (?P<got>.+?)$")
_NO_ARTICLE = {'money', 'decimal'}


def _with_article(type_text: str) -> str:
    """`an int`, `a string`, `money`, `a List<string>`."""
    if type_text in _NO_ARTICLE:
        return type_text
    return ('an ' if type_text[:1].lower() in 'aeiou' else 'a ') + type_text


def reword(errors: list, uses) -> list:
    """The errors, each type mismatch at a notation hole's value said in the notation's words."""
    if not uses:
        return errors
    holes = {}
    for use in uses:
        for where, name in use.holes.items():
            holes.setdefault(where, (use, name))
    out = []
    for error in errors:
        found = holes.get(str(error.location)) if isinstance(error, SemanticError) else None
        match = _MISMATCH.search(error.message) if found else None
        if not match:
            out.append(error)
            continue
        use, name = found
        reworded = SemanticError(
            f"{use.named} ({use.package}): {{{name}}} takes {_with_article(match['expected'])} - got "
            f"{match['got']}\n    it became: {use.became}", error.location, getattr(error, 'fix', None))
        out.append(reworded)
    return out
