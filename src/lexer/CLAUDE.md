# src/lexer/ - source text -> tokens

| File | What it does |
|---|---|
| `lexer.py` | The `Lexer` class: walks the source and produces the token list (entry point of this folder) |
| `token.py` | `Token`, `TokenType` and `SourceLocation` (file, line, column) definitions |
| `keywords.py` | The reserved-word table: maps words like `if`, `struct`, `int` to token types |
| `operators.py` | Recognises operators and punctuation (`+`, `==`, `->`, `.`, brackets) |
| `literals.py` | Numbers (incl. `0xFF` / `0b1010` / `0o17` and `_` separators), strings (incl. `{name}` / `{@N}` interpolation parts, escapes) and char literals; a `'...'` of two or more characters (or `''`) a string - either quotes, each escaping its own (71.2f, D.305) |
| `doc_comments.py` | Regions and documentation comments (69.2, D.281, D.282): `mark_regions` - `#Region` / `#End Region` lines (any case) become comment lines, one not closed a warning; `TokenList` - the tokens with `doc_comments` (each `/** */` by the line it ends on) and `regions`; `read_doc_comment` -> `DocComment` (text, @param, @return, @example, a `WHY:` one's `why`) |
| `comments.py` | Skips `//` and `/* */` comments |
| `indentation.py` | Tracks indentation and emits INDENT / DEDENT tokens (tab width, mixed tabs/spaces) |
| `block_style.py` | Tracks which of the three block styles (indentation, braces, `End`) is in use |
| `source_security.py` | Rejects invisible/bidirectional characters and look-alike identifiers (Task 19.6) |
| `__init__.py` | Exports `Lexer` and the token types |
