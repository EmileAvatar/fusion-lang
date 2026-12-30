# src/utils/ - shared helpers

| File | What it does |
|---|---|
| `errors.py` | Diagnostics shared by the stages: `LexerError`, error/warning collection with source locations |
| `diagnostics.py` | Every compiler error and warning in one form (Task 67.2): `Diagnostic` (file, line, column, severity, stage, message, fix), `fix_for` - hints for the common messages, `spelling_fix` - "did you mean ...?", `Reporter` - text on stderr or `--errors json` (JSON Lines on stdout), the first error at a place only |
| `deep.py` | Deep code without a fixed limit (HP.10): `any_of` / `all_of` - a recursive walk never hands a generator to a C built-in (Python 3.13's C limit, about 1,000 levels); `run_deep` - the compile on a thread with a large stack and a recursion limit from `[source] nestingBytes` |
| `__init__.py` | Package marker |
