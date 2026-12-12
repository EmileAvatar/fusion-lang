"""Literal tokenization for Fusion lexer.

This module provides literal value parsing including:
- Integer literals (decimal, with optional L/l suffix)
- Float/Double literals (with optional f/F/d/D suffix)
- String literals with interpolation support ({var} and {@1})
- Character literals with escape sequences
- Boolean literals (true/false - handled by keywords)
- Null literal (handled by keywords)
"""

from typing import Tuple, List, Optional, Union
import json
import re

from src.utils.errors import LexerError, LexerErrorMessages
from src.lexer.token import SourceLocation


# ============================================================
# Escape Sequence Support
# ============================================================

ESCAPE_SEQUENCES = {
    'n': '\n',   # Newline
    't': '\t',   # Tab
    'r': '\r',   # Carriage return
    '0': '\0',   # Null character
    '"': '"',    # Double quote
    "'": "'",    # Single quote
    '\\': '\\',  # Backslash
    '{': '{',    # A literal { - not the start of an interpolation (Task 28.1.5)
    '}': '}',    # A literal } - written \} to match
}


def parse_escape_sequence(text: str, position: int) -> Tuple[str, int]:
    """Parse an escape sequence starting at position.

    Args:
        text: The source text
        position: Current position (should be at backslash)

    Returns:
        Tuple of (escaped_char, new_position)

    Raises:
        ValueError: If escape sequence is invalid
    """
    if position >= len(text) or text[position] != '\\':
        raise ValueError(f"Expected backslash at position {position}")

    if position + 1 >= len(text):
        raise ValueError("Unexpected end of string in escape sequence")

    escape_char = text[position + 1]

    if escape_char in ESCAPE_SEQUENCES:
        return ESCAPE_SEQUENCES[escape_char], position + 2

    # \uXXXX - exactly four hex digits (Task 19.6). This is the visible, deliberate way to
    # write a character that is rejected when it appears raw in source (invisible and
    # bidirectional control characters), or any other Unicode character.
    if escape_char == 'u':
        hex_digits = text[position + 2:position + 6]
        if len(hex_digits) != 4 or not all(c in '0123456789abcdefABCDEF' for c in hex_digits):
            raise ValueError(
                f"Invalid \\u escape: expected exactly 4 hex digits after \\u, "
                f"got '{hex_digits}'"
            )
        code_point = int(hex_digits, 16)
        if 0xD800 <= code_point <= 0xDFFF:
            raise ValueError(
                f"Invalid \\u escape: U+{code_point:04X} is a UTF-16 surrogate, "
                f"not a character"
            )
        return chr(code_point), position + 6

    # Unknown escape sequence
    raise ValueError(f"Invalid escape sequence: \\{escape_char}")


# ============================================================
# Integer Literal Parsing
# ============================================================

def is_digit(char: str) -> bool:
    """Check if character is a digit."""
    return char and len(char) == 1 and '0' <= char <= '9'


def _skip_digits(text: str, pos: int, digits: str = '0123456789') -> int:
    """Position after a run of digits, where a single `_` may sit between two digits
    (`1_000_000`, Task 18.3.6d). A `_` not followed by a digit ends the run."""
    while pos < len(text):
        if text[pos] in digits:
            pos += 1
        elif text[pos] == '_' and pos > 0 and text[pos - 1] in digits \
                and pos + 1 < len(text) and text[pos + 1] in digits:
            pos += 1
        else:
            break
    return pos


_BASE_PREFIXES = {'x': (16, '0123456789abcdefABCDEF', 'a hex'),
                  'b': (2, '01', 'a binary'),
                  'o': (8, '01234567', 'an octal')}


def parse_based_integer(text: str, position: int) -> Optional[Tuple[str, int]]:
    """Parse a hex, binary or octal literal: 0xFF, 0b1010_0101, 0o17 (Task 18.3.6d).

    Returns (literal_text, new_position), or None when there's no 0x / 0b / 0o prefix.

    Raises:
        ValueError: no digits after the prefix, a digit that doesn't belong to the base,
            or a value larger than 32 bits
    """
    if not (text.startswith('0', position) and position + 1 < len(text)
            and text[position + 1].lower() in _BASE_PREFIXES):
        return None
    base, digits, name = _BASE_PREFIXES[text[position + 1].lower()]
    start = position + 2
    pos = _skip_digits(text, start, digits)
    if pos == start:
        raise ValueError(f"{name.capitalize()} literal needs digits after '{text[position:start]}'")
    if pos < len(text) and (text[pos].isalnum() or text[pos] == '_'):
        raise ValueError(f"'{text[pos]}' is not {name} digit in this literal")
    if int(text[start:pos].replace('_', ''), base) >= 1 << 255:
        raise ValueError(f"The {name.split()[1]} literal {text[position:pos]} is larger than an int256 (255 bits "
                         f"and a sign)")
    return text[position:pos], pos


def integer_value(literal: str) -> int:
    """The int value of an integer literal's text. A hex / binary / octal literal of up to 32 bits is a 32-bit
    pattern, so 0xFFFFFFFF is -1 - the same rule as fromHex (Task 18.3.6d, C# style two's complement); past 32
    bits it is its value - a long, int128 or int256 (47.9b)."""
    literal = literal.rstrip('Ll')
    if len(literal) > 1 and literal[0] == '0' and literal[1].lower() in _BASE_PREFIXES:
        value = int(literal, 0)
        if value > 0xFFFFFFFF:
            return value
        return value - 0x100000000 if value > 0x7FFFFFFF else value
    return int(literal.replace('_', ''))


# The suffixes a number with a point or an exponent may end in (47.9d, D.196): money, decimal, float, double
NUMBER_SUFFIXES = ('dec', 'm', 'f', 'F', 'd', 'D')


def split_number(written: str):
    """A decimal number as written - `19.99m`, `1.25e2`, `6.67E-11f` - as (digits before the point, after it, the
    exponent, the suffix): ('19', '99', 0, 'm')."""
    suffix = next((s for s in NUMBER_SUFFIXES if written.endswith(s)), '')
    body = written[:len(written) - len(suffix)].replace('_', '')
    mantissa, _, exponent = body.lower().partition('e')
    whole, _, places = mantissa.partition('.')
    return whole, places, int(exponent) if exponent else 0, suffix


def decimal_digits(written: str):
    """A decimal number as written, exactly: (the whole number of its smallest steps, its scale). The places written
    are kept and a negative exponent adds places - 1.25e2 is 12500 at scale 2 (125.00), 1.5e-3 is 15 at scale 4
    (0.0015) (47.8, 47.9a)."""
    whole, places, exponent, _ = split_number(written)
    digits = int((whole or '0') + places)
    scale = len(places) + max(0, -exponent)
    return digits * 10 ** (exponent - len(places) + scale), scale


def parse_integer(text: str, position: int) -> Optional[Tuple[str, int]]:
    """Parse an integer literal starting at position.

    Supports:
    - Decimal integers: 123, 456
    - Long suffix: 123L, 456l

    Args:
        text: The source text
        position: Current position

    Returns:
        Tuple of (integer_string, new_position) or None if not an integer
    """
    if position >= len(text) or not is_digit(text[position]):
        return None

    start = position
    pos = position

    # Read all digits (a `_` may separate them - Task 18.3.6d)
    pos = _skip_digits(text, pos)

    # Check for long suffix (L or l)
    if pos < len(text) and text[pos] in 'Ll':
        pos += 1

    return text[start:pos], pos


# ============================================================
# Float/Double Literal Parsing
# ============================================================

def parse_float(text: str, position: int) -> Optional[Tuple[str, int]]:
    """Parse a float/double literal starting at position.

    Supports:
    - Basic floats: 3.14, 0.5, 2.0
    - Float suffix: 3.14f, 3.14F
    - Double suffix: 3.14d, 3.14D
    - Scientific notation: 1e5, 2.5e-3 (future support)

    Args:
        text: The source text
        position: Current position

    Returns:
        Tuple of (float_string, new_position) or None if not a float

    Note:
        Requires at least one digit before or after decimal point.
    """
    if position >= len(text) or not is_digit(text[position]):
        return None

    start = position
    pos = _skip_digits(text, position)
    decimal = False

    # The point: a '.' followed by a letter starts a method call (255.toHex() - 18.3.7); '...' a range (1...10 -
    # 33.2f); otherwise a digit must follow it (D.195 - `5.` is written 5.0)
    if pos < len(text) and text[pos] == '.' and not text.startswith('...', pos) \
            and not (pos + 1 < len(text) and (text[pos + 1].isalpha() or text[pos + 1] == '_')):
        if not (pos + 1 < len(text) and is_digit(text[pos + 1])):
            raise ValueError(f"write {text[start:pos]}.0 - a number has a digit on both sides of its point (D.195)")
        pos = _skip_digits(text, pos + 1)
        decimal = True

    # An exponent: 6.67e-11, 1e6, 5.976E24 (47.9a)
    if pos < len(text) and text[pos] in 'eE':
        after = pos + 1
        if after < len(text) and text[after] in '+-':
            after += 1
        if after < len(text) and is_digit(text[after]):
            pos = _skip_digits(text, after)
            decimal = True

    # A suffix: m money, dec decimal (47.9d, D.196) - on any number; f / d float / double - after a point or an
    # exponent; never the start of a longer name (5min stays a 5 and a name)
    for suffix in NUMBER_SUFFIXES:
        end = pos + len(suffix)
        if text.startswith(suffix, pos) and not (end < len(text) and (text[end].isalnum() or text[end] == '_')):
            if suffix in ('m', 'dec') or decimal:
                pos = end
                decimal = True
            break

    if not decimal:
        return None
    return text[start:pos], pos


# ============================================================
# String Interpolation Support
# ============================================================

StringPart = Union[Tuple[str, str], Tuple[str, str, str]]  # ('STRING_PART', text) or ('INTERP_VAR', name) or ('INTERP_POS', index)


def parse_string_interpolation(text: str, position: int, quote: str = '"') -> Tuple[List[StringPart], int]:
    """Parse string contents with interpolation support.

    Supports:
    - Inline interpolation: {varName}
    - Positional interpolation: {@1}, {@2}
    - Escape sequences: \n, \t, \", \\, etc.

    Args:
        text: The source text
        position: Current position (should be after opening quote)

    Returns:
        Tuple of (parts_list, new_position)
        parts_list contains tuples: ('STRING_PART', text), ('INTERP_VAR', name), ('INTERP_POS', index)

    Raises:
        ValueError: If string is malformed
    """
    parts: List[StringPart] = []
    current_str = ""
    pos = position

    while pos < len(text) and text[pos] != quote:
        if text[pos] == '\\':
            # Escape sequence
            try:
                escaped_char, pos = parse_escape_sequence(text, pos)
                current_str += escaped_char
            except ValueError as e:
                raise ValueError(f"Invalid escape sequence at position {pos}: {e}")

        elif text[pos] == '{':
            # Interpolation start
            # Always add STRING_PART (even if empty) before interpolation
            parts.append(('STRING_PART', current_str))
            current_str = ""

            pos += 1  # Skip {

            if pos >= len(text):
                raise ValueError("Unexpected end of string in interpolation")

            if text[pos] == '@':
                # Positional interpolation: {@1}
                pos += 1  # Skip @

                # Read number
                num_start = pos
                while pos < len(text) and is_digit(text[pos]):
                    pos += 1

                if pos == num_start:
                    raise ValueError("Expected number after @ in positional interpolation")

                index = text[num_start:pos]
                parts.append(('INTERP_POS', index))

            else:
                # Inline interpolation: {varName}, or a struct field path {point.x}
                # (Task 18.2.1). Read identifiers (alphanumeric + underscore) joined by '.'
                ident_start = pos
                while pos < len(text) and (text[pos].isalnum() or text[pos] == '_'):
                    pos += 1

                if pos == ident_start:
                    raise ValueError("Expected variable name in inline interpolation")

                while pos < len(text) and text[pos] == '.':
                    field_start = pos + 1
                    pos = field_start
                    while pos < len(text) and (text[pos].isalnum() or text[pos] == '_'):
                        pos += 1
                    if pos == field_start:
                        raise ValueError("Expected field name after '.' in interpolation")

                var_name = text[ident_start:pos]
                parts.append(('INTERP_VAR', var_name))

            # Expect closing }
            if pos >= len(text) or text[pos] != '}':
                raise ValueError("Expected } to close interpolation")

            pos += 1  # Skip }

        else:
            # Regular character
            current_str += text[pos]
            pos += 1

    # Always add final string part (even if empty) after last interpolation or content
    parts.append(('STRING_PART', current_str))

    # Check for closing quote
    if pos >= len(text) or text[pos] != quote:
        raise ValueError("Unterminated string literal")

    pos += 1  # Skip closing "

    return parts, pos


def parse_string(text: str, position: int) -> Optional[Tuple[str, int]]:
    """Parse a string literal with interpolation support.

    Args:
        text: The source text
        position: Current position (should be at opening quote)

    Returns:
        Tuple of (json_encoded_parts, new_position) or None if not a string
        The json_encoded_parts is a JSON string containing the interpolation parts

    Raises:
        ValueError: If string is malformed
    """
    if position >= len(text) or text[position] not in ('"', "'"):
        return None

    pos = position + 1  # Skip opening quote - "..." or '...' (71.2f, D.305), each escaping its own

    try:
        parts, pos = parse_string_interpolation(text, pos, text[position])
        # Return JSON-encoded parts for storage in token value
        return json.dumps(parts), pos
    except ValueError:
        # Re-raise with original position info
        raise


# ============================================================
# Character Literal Parsing
# ============================================================

def parse_char(text: str, position: int) -> Optional[Tuple[str, int]]:
    """Parse a character literal.

    Supports:
    - Basic chars: 'a', 'Z', '0'
    - Escape sequences: '\\n', '\\t', '\\\\'

    Args:
        text: The source text
        position: Current position (should be at opening single quote)

    Returns:
        Tuple of (char_string, new_position) or None if not a char

    Raises:
        ValueError: If char literal is malformed
    """
    if position >= len(text) or text[position] != "'":
        return None

    pos = position + 1  # Skip opening '
    start = position

    if pos >= len(text):
        raise ValueError("Unterminated character literal")

    # Check for escape sequence
    if text[pos] == '\\':
        try:
            char_value, pos = parse_escape_sequence(text, pos)
        except ValueError as e:
            raise ValueError(f"Invalid escape sequence in character literal: {e}")
    else:
        # Regular character
        char_value = text[pos]
        pos += 1

    # A char holds any Unicode character (Task 18.3.2b) - but not a lone surrogate, which
    # isn't a character at all. (A project using ascii encoding rejects non-ASCII later, in
    # semantic analysis, which knows the project settings.)
    if 0xD800 <= ord(char_value) <= 0xDFFF:
        raise ValueError(
            f"Character literal U+{ord(char_value):04X} is a surrogate, not a character"
        )

    # Expect closing '
    if pos >= len(text) or text[pos] != "'":
        raise ValueError("Unterminated character literal (expected closing ')")

    pos += 1  # Skip closing '

    return text[start:pos], pos


def decode_char_literal(raw: str) -> str:
    """Decode a char literal's raw source text into the single character it represents.

    The lexer's CHAR_LIT token keeps the raw text (e.g. "'a'", "'\\\\n'", "'\\\\u0041'") -
    parse_char() validates it but returns it unchanged. The parser calls this to produce
    the actual character for the AST, which is what code generation expects.

    Before this existed nothing decoded the literal at all: `char c = 'a'` reached codegen
    with its quotes still attached and compiled to the C multi-character constant
    `'\\'a\\''`, printing a quote mark instead of `a` (found and fixed in Task 19.6).

    Args:
        raw: Raw char literal text including the surrounding single quotes

    Returns:
        The decoded single character
    """
    inner = raw[1:-1]
    if inner.startswith('\\'):
        char_value, _ = parse_escape_sequence(inner, 0)
        return char_value
    return inner


# ============================================================
# Helper Functions
# ============================================================

def is_literal_start(char: str) -> bool:
    """Check if character can start a literal.

    Args:
        char: Single character to check

    Returns:
        True if char can start a literal
    """
    if not char or len(char) != 1:
        return False

    return is_digit(char) or char == '"' or char == "'"


def decode_string_parts(json_parts: str) -> List[StringPart]:
    """Decode JSON-encoded string parts back to list.

    Args:
        json_parts: JSON string from token value

    Returns:
        List of string parts as tuples
    """
    return json.loads(json_parts)


def has_interpolation(json_parts: str) -> bool:
    """Check if a string literal contains interpolation.

    Args:
        json_parts: JSON string from token value

    Returns:
        True if string contains interpolation
    """
    parts = json.loads(json_parts)
    return any(part[0] in ('INTERP_VAR', 'INTERP_POS') for part in parts)


def get_plain_string(json_parts: str) -> str:
    """Get plain string value without interpolation markers.

    Args:
        json_parts: JSON string from token value

    Returns:
        Plain string value (for non-interpolated strings)
    """
    parts = json.loads(json_parts)
    if len(parts) == 1 and parts[0][0] == 'STRING_PART':
        return parts[0][1]
    # Has interpolation - return JSON representation
    return json_parts
