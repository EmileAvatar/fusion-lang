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
- **Next Action:** Task 61 - the plan below, waiting for approval (every question answered); then Task 59.4 (`comptime` review)

---

## Task 61 - `loop`, do-while, settings read in code, tests split across cores (user, 2026-11-28)

From the Later list: L7.2, L7.5, L13.1, L2.5 (part), L13.4 closed. **Settings:** `[safety] loopLimit` (D.230,
default 1,000,000) - into files/fusionSettings.xml once built; nothing else.

**Against ACTIVE decisions:**
- D.220 (nothing added to a loop by itself) - a limit the compiler adds to a `loop` without a sure end (D.233)
- D.217 (`loop.count`, built in 56.4) - `loopCounter` replaces it (D.235); the example, tests and docs follow

#### 61.1a A one-slot array read as a value (COL.021, D.236) - DONE 2026-11-28
- An array of one dimension fixed at one slot (`int[1]`, `fixed int[1]`) is read as its slot where a single value
  is expected: `best + 1`, `print(best)`, `show(best)` to an int parameter
- Reading only: `best = 9` stays an error (a number is not an array) - writing is `best[0] = 9`
- An array parameter (`int[]`) still takes the array itself; a growable array or more dimensions: an error without [0]
- Tests: read in an expression, an interpolation, a call, a condition; the write error; a growable array, a 2-dimension
  array; a one-slot array of objects - null without a check a NullError, with `?.` fine (Rule 4b); example in
  SYNTAX_REFERENCE arrays

#### 61.1b `loopCounter` (SYN.044, D.235) - DONE 2026-11-28
- Every loop's pass count (1 in the first pass), made by the compiler: read in the body and the checks only
- A kept name: declared anywhere (a variable, parameter, field, function), assigned, or used outside a loop - an error
- Nested: `loopCounter[0]` the outermost, `[1]` the next ...; `loopCounter` alone is `[0]` (61.1a's rule); an index past
  the loops nested there an error
- Each function its own: a function called inside a loop starts again at `[0]` - its own stack frame, so recursion too
- In C: each loop a counter with a hidden id (`_lc_<id>`); `loopCounter[i]` is worked out while compiling to that
  loop's counter - no array in memory, and only the loops it is read in get one (D.220)
- `check >= N` short for the loop's own slot; replaces `loop.count` (D.217): syntax_loop_checks,
  tests/test_loop_checks.py, spec 070 changed
- Tests (a truth table in spec 070 - Rule 4c): 1 / 2 / 3 nested loops x read as alone / [i] x in the body / a check;
  loops one after another; a function's own loops; recursion; each error

#### 61.2 The `loop` statement and a sure end (L7.2, D.230, D.233, D.234) - DONE 2026-11-28
- `loop` body - runs until `break`, `return`, `exit loop` or a `with` check ends it; braces or indented
- No way out at all: an error
- No sure end (only break / return, or checks the compiler can't be sure of - Q.104): the compiler adds
  `[safety] loopLimit` (default 1,000,000; 0 = none; the smaller with maxIterations) - a LoopLimitError past it
- A check on loopCounter: a sure end; on another value: allowed, a warning, the limit kept (D.234)
- A check on a variable the loop never changes: an error
- Works with what Task 56 built: labels, `end loop` / `exit loop`, the `with` part
- Tests (a truth table in spec 070 - Rule 4c): each kind of end x has a check or not x the limit 0 / set
- Example: syntax_loop (SYNTAX_REFERENCE) - reading lines until "quit"

#### 61.3 do-while (L7.5, D.231) - DONE 2026-11-28
- `do` body `while cond` - the body runs once before the condition is tested
- `continue` goes to the condition; `break`, labels, `loopCounter`, the `with` part after `while cond`
- `do` a new keyword (count 75): the lexer, the editors' grammar (build_grammar), the self-hosted lexer (35.0b list)
- Tests: runs once when false at the start, continue, break, a check, nested; example syntax_do_while

#### 61.4 Settings read in code: `Fusion.Settings.name` (L13.1, D.232) - DONE 2026-11-28
- The compiler's settings - the settings file, a `Fusion.Settings { }` block or the default - read as constants
- Fixed when the program is built: the values are inside the exe, no settings file read while it runs
- They say how this app is compiled and runs - read only; an app keeps its own settings (loaded and saved while
  it runs) in its own code
- `if Fusion.Settings.safety.mode == "fast"` decided while compiling - the other branch not built
- Read only: assigning to one is an error; an unknown or unclear name an error listing the sections
- Tests: each setting type (int, bool, string, choice), the default, from the file, from the block, unknown,
  unclear, assigned; example syntax_settings_in_code

#### 61.5 The tests themselves in parallel (L2.5, part) - DONE 2026-11-28 (61.5c waits for approval)
- Today: the suite is already spread over every core (pytest-xdist), about 1,050 s of work on 12 cores
- What's slow: a test that builds many programs one after another runs on one core at the end, while the others wait
- 61.5a measure: the 30 slowest tests (`--durations`), and how many programs each builds
- 61.5b split them: each program in its own test case (parametrize), so the cores share them; checks the same things
- 61.5c (if approved) build the C run-time once per run instead of in every program's GCC call - less work, not just
  spread wider; the leak-check build kept the same
- Done when: the full `check.py` time before and after reported; no test lost (the count of checks the same or more)
- Result: the suite 133 s before, 137 s after (3974 -> 3980 tests) - no gain: it is CPU-bound; the selfhost
  group 31 s -> 14 s (8 s when its build is reused). The work itself is GCC on the embedded run-time (61.5c)

#### 61.6 Closing
- L13.4 `[modules] paths` closed - replaced by `[libraries]` (D.213)
- Decisions (D.230+), spec 070 (loop, do-while), spec 001 (reading settings), fusion.ebnf, FeatureTree, the
  showcase, FEATURES; Rule 1.6 - the Later list checked again

#### After Task 61: 59.4 the `comptime` review
- Research R4.4, files/Research/RustZig/Points.md section 4 - gone through with the user: take, a setting, or rejected
- 61.4's settings read while compiling are the first, simple piece of it - the review decides what more
