# src/utils/ - shared helpers

| File | What it does |
|---|---|
| `errors.py` | Diagnostics shared by the stages: `LexerError`, error/warning collection with source locations |
| `diagnostics.py` | Every compiler error and warning in one form (Task 67.2): `Diagnostic` (file, line, column, severity, stage, message, fix), `fix_for` - hints for the common messages, `spelling_fix` - "did you mean ...?", `Reporter` - text on stderr or `--errors json` (JSON Lines on stdout), the first error at a place only |
| `__init__.py` | Package marker |
