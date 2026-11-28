# Fusion - Working File (the active plan only)

Only the plan being worked on now and the next action - nothing done, nothing waiting (user,
2026-11-13). Keep it small.
- Status of every task: `files/FEATURES.md` - `[ ]` open, `[DONE]`, `[POSTPONED to X]` with a one-line why
- Finished plans and old sessions: `task/taskSummaryArchive.md` (verbatim)
- Tasks not started: `task/taskBacklog.md`

---

## Next

- Task 33 (generics) complete 2026-11-22 - its plan in task/taskSummaryArchive.md
- Done 2026-11-22: 45.10 an array as a Collection<T> (D.090) - its plan in task/taskSummaryArchive.md
- Done 2026-11-23: 36.0 a simple highlighter for VS Code and Sublime Text (tools/editors/, installed in VS Code)
- Done 2026-11-24: 47.1 `long` / `short` (tests/test_long_short.py, syntax_long) - its plan in task/taskSummaryArchive.md
- Done 2026-11-24: 36.8 Fusion's colours (tools/editors/colors.json, four themes) - its plan in task/taskSummaryArchive.md
- Done 2026-11-24: research R10 written - files/Research/Money/Money.md
- Done 2026-11-25: files/fusion.ebnf synced with the compiler (no version until self-hosting - 35.7), the "ebnf" check;
  the memory tiers note to R11.8, Vale to R11.6, flash wear 41.11e
- Done 2026-11-25: 47.7 `int128` / `int256` (tests/test_wide_numbers.py, syntax_wide_numbers) - its plan in task/taskSummaryArchive.md
- Done 2026-11-25: 47.8 `decimal` (tests/test_decimal.py, syntax_decimal) - its plan in task/taskSummaryArchive.md
- Done 2026-11-25: 47.2a `money` - the type (tests/test_money.py, syntax_money)
- Done 2026-11-25: 47.2b the Currency module (tests/test_currency.py, syntax_currency) - 47.2 complete, its plan in task/taskSummaryArchive.md
- Done 2026-11-25: 47.6 ranges over decimals and money (tests/test_decimal_ranges.py, syntax_ranges) - its plan in
  task/taskSummaryArchive.md
- Done 2026-11-25: 47.3 an enum as a built-in value struct (tests/test_enum_fields.py, syntax_enum_planets) - its plan
  in task/taskSummaryArchive.md
- Done 2026-11-27: 47.10 an enum value alone anywhere (tests/test_bare_enum.py) - its plan in task/taskSummaryArchive.md
- Done 2026-11-27: 47.11 enum values written with their enum (tests/test_bare_enum.py) - its plan in task/taskSummaryArchive.md
- Done 2026-11-27: 47.12 `[source] shadowing` (tests/test_shadowing.py) - its plan in task/taskSummaryArchive.md
- Done 2026-11-27: 47.9 number notations (tests/test_number_notations.py) - its plan in task/taskSummaryArchive.md
- Done 2026-11-27: 47.4 FusionType (tests/test_fusion_type.py) - its plan in task/taskSummaryArchive.md
- Done 2026-11-27: 47.5 `fixed(n)` (tests/test_fixed.py) - Task 47 complete, its plans in task/taskSummaryArchive.md
- Done 2026-11-24: R11 FSMA set up (files/Research/Memory/FSMA/, FEATURES R11, R3.9-R3.11) - its plan in task/taskSummaryArchive.md
- Done 2026-11-27: Tasks 33, 45, 47 closed - their postponed items moved (L6.9, 42.19, L8.11)
- Done 2026-11-28: Task 57 namespaces and modules (tests/test_namespaces.py, examples/13_projects/suppliers) - its plan
  in task/taskSummaryArchive.md
- Done 2026-11-28: Task 56 loop safety (tests/test_loop_checks.py, syntax_loop_checks) - its plan in
  task/taskSummaryArchive.md
- Done 2026-11-28: Task 58 script mode (tests/test_scripts.py, syntax_script) - its plan in
  task/taskSummaryArchive.md
- Done 2026-11-28: Task 61 loopCounter, loop, do-while, settings in code, tests split (tests/test_one_slot_array.py,
  test_loop_counter.py, test_loop_statement.py, test_do_while.py, test_settings_in_code.py) - its plan in
  task/taskSummaryArchive.md; 61.5c moved to L2.5 (waits for approval)
- Done 2026-11-28: 59.4 the `comptime` review - D.237-D.240 (levels 1, 2 now; 3 after self-hosting; 4 rejected)
- Done 2026-11-28: Task 62 comptime levels 1 and 2 (tests/test_comptime.py, syntax_constants) - its plan in
  task/taskSummaryArchive.md
- **Next Action:** Task 63 - the plan below, waiting for approval and Q.111-Q.113

---

## Task 63 - Import only some names (L10.1, MOD.005 - user, 2026-11-28)

**Settings:** none.

Today: `import money.Price` - one name, no prefix; `import money.*` - every public name (Task 18.4.2).

#### 63.1 Several names in one import (Q.111)
- `import geometry { square, circle }` - the parser makes one `import geometry.square` per name, so every rule of
  a one-name import holds: no prefix, public only (`internal` in its namespace), a clash with the file's own name
  or another import an error
- Over several lines in the braces; a module in a namespace (`import SQL.Database { connect, Conn }`); a quoted
  folder (`import "C:/vendor".SQL.Database { connect }`)
- Errors: an empty `{ }`, a name twice, a name the module doesn't have (listing what it has), a private one

#### 63.2 Renaming as it is imported (Q.112, if A)
- `{ square as sq }` and `import geometry.square as sq` - the name known only as `sq` in that file

#### 63.3 Grouped import blocks (Q.113, only if A)

#### 63.4 Closing
- Tests (tests/test_import_names.py) - each rule a row in spec 150's truth table; an example in
  examples/13_projects (a module and a main file); spec 150, fusion.ebnf, SYNTAX_REFERENCE, FeatureTree, the
  showcase, Decisions MOD.005 BUILT; FEATURES L10.1 done; the Later list checked again
