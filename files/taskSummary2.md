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
- **Next Action:** Task 62 - the plan below (the user: "complete these while I am busy")

---

## Task 62 - comptime levels 1 and 2 (user, 2026-11-28 - D.237, D.238)

**Settings:** `[build] mode` = debug (default) / release - into files/fusionSettings.xml. A release build leaves
the running asserts out. Note: `mode` is then in [safety] and [build] - written alone in a `Fusion.Settings`
block it becomes unclear (an error naming both - D.226): `safety.mode` / `build.mode`.

#### 62.1 Constants worked out while compiling (D.237)
- A module `const` of a number / bool type made only of written values and other consts: the compiler works its
  value out (the enum evaluator, ConstantValues) and writes it as a literal; past its type (FusionType's min / max)
  or divided by 0 a compile error
- An array's size may name such a const: `int[BUFFER] data`, `int[ROWS][COLS] grid`
- Tests: each type's range, a chain of consts, division by 0, a non-constant (a call) left to run as today, an
  array size by name (one and two dimensions), an unknown / non-int / 0 size an error; example syntax_constants

#### 62.2 `assert cond, "message"` (D.238, L7.8)
- `assert` a keyword (was reserved - 76 keywords; the editors' grammar, the self-hosted lexer)
- All constants (consts, settings, written values): checked while compiling - false a compile error with its
  message, true nothing in the C
- Otherwise: a debug build checks it while running - an AssertionError (a new built-in error) a `catch` handles;
  a release build leaves it out (its condition not run at all - as C's assert)
- The message: optional, written text
- Tests: compile-time true / false, a setting, running true / false, caught, release leaves it out; example

#### 62.3 `[build] mode` (D.238, SET.020)
- debug (default) / release; read in code as `Fusion.Settings.build.mode` (61.4)
- Tests: the setting, a bad value; release drops running asserts (62.2)
