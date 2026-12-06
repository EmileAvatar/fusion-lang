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
- Done 2026-11-28: Task 63 import only some names (tests/test_import_names.py, examples/13_projects/shapes) - its plan in
  task/taskSummaryArchive.md
- Done 2026-11-28: the site's pages into four folders (learn/, special/, hidl/, cross-compiler/)
- Done 2026-11-28: Task 64 the site's top bar (Home, Learn, Reference Sheets, GitHub) and
  files/tutorial/special/reference.html - a folding group per page
- Done 2026-12-05: Task 65 the site up to date - Learn (61 lessons) and Examples (13 topics, 130 programs) written by
  tools/site_lessons.py, the hand-written pages kept in step by tools/site_reference.py, the site check (links,
  anchors, tags, pages up to date) - its plan in task/taskSummaryArchive.md
- **Next Action:** the proposal below - waiting for the user (2026-12-05); nothing in FEATURES yet

---

## Proposal (2026-12-05) - the tasks still to add (not approved yet)

From a check of FEATURES and FeatureTree: 14 features decided or designed with no task (Decisions.md lines without a
FEATURES item), and some stale lines.

#### Clean-up first (documents only)
- FeatureTree "Still to be implemented": `loop { }`, do-while, `assert`, partial / grouped imports, `private` on
  top-level items are built - move them out
- Decisions SYN.019 (`loop { }` [DESIGN]) - built as SYN.045

#### Task 66 Small syntax gaps
- Compound assignment `+= -= *= /= %=` (L7.10 - README's Services example uses it); `**` power (SYN.035);
  `++` / `--` as statements (L7.3); `switch` / `elif` aliases (L7.1); match guards (L7.6)

#### Task 67 Errors you can follow
- Stack traces (FUN.013); errors for tools and AI agents - `fix:` hints, `--errors json` (L2.1, SET.009); `?` after a
  call (L9.1)

#### Task 68 Classes completed
- Properties (CLS.011); class constants always static (CLS.012); `virtual` (CLS.018); callbacks and events (MOD.007)

#### Task 69 Annotations and documentation
- `@annotations` (SYN.035 - the form permissions use, R13.2); doc comments, `#Region` (SYN.032); comment levels,
  coding hints (SYN.036)

#### Task 70 Copying and settings
- `copy(x)` / `copyDeep(x)` (MEM.008); `[strings] assignment` (29.7); `[project]` (SET.019); `[threads] enabled`
  (SET.021); strict-mode extras (SET.022); minimum name length (SYN.038)

#### Task 71 String settings - kinds of string (user, 2026-12-05)
Settings for a string - per string, or an abstract set (a profile) a string type takes:
- a maximum capacity (e.g. 5 characters only - `fixed(n)` today), never pooled, copy only, a maximum size, mutable,
  readonly, a template string (mainly for interpolation - templates built in 29.3)
- The kinds:
  1. A small status string, as an enum - a limited range of values
  2. A normal string - up to 64KB, most strings; pooled or not
  3. Size classes: 255 bytes, 8KB, 16KB, 32KB, 64KB ... up to 4GB
  4. Encodings: ASCII, UTF-8, UTF-16
  5. An ultra large string - up to 4GB
- With what exists: `fixed(n) string` (47.5), `[strings] maxLength` / `encoding` (built), pooling (29.4), assignment
  copy / move (29.7, D.244), templates (29.3), paged / memory-mapped strings (STR.010), FSMA's StringPool Data Stack
  (R11) - questions for the user when it is planned (OpenQuestions)
- Google AI's string cheat sheet (user, 2026-12-05): files/Research/Strings/Google_string_types.md - encodings,
  header widths (255B / 64KB / 4GB / unlimited), presets, pooling, SSO, three syntax options, edge cases

#### Into existing tasks
- The `bit` type (TYP.014) -> Task 41 (HIDL); `--asm` (R12.6) -> Task 36; 35.0b stays under Task 35

#### Suggested order
- The clean-up; Task 66 (small, makes README's example work); Task 59 (the review before self-hosting); then 67-71
