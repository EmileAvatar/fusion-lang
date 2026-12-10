# Fusion - Working File (the active plan only)

Only the plan being worked on now and the next action - nothing done, nothing waiting (user,
2026-11-13). Keep it small.
- Status of every task: `files/FEATURES.md` - `[ ]` open, `[DONE]`, `[POSTPONED to X]` with a one-line why
- Finished plans and old sessions: `task/taskSummaryArchive.md` (verbatim)
- Tasks not started: `task/taskBacklog.md`

---

## Next

- **Next Action:** Task 70 (approved 2026-12-10) - 70.7 `[source] strictTypes` next; then 68, 69

---

## Tasks 70, 68, 69, 71 - the plan (2026-12-07, the user: "then task 67-71"; 67 done 2026-12-10)

Order: 70 (copying and settings - mostly small, settings already decided) -> 68 (classes) -> 69 (annotations,
comments) -> 71 (string kinds - design first). Each task shipped on its own (Rule 7, `--full` at the end
of each). Open details are asked when that sub-task starts (D.161), as Q.137 on.

#### Task 70 Copying and settings - in detail
- **Settings:** new - `[errors] maxTraceLines`, `[source] minNameLength`; decided, built here - `[memory] copy`,
  `[strings] assignment`, `[project] name` / `version` / `main`, `[source] strictTypes`, `[source] maxChainOnLine`;
  `[threads] enabled` postponed to Task 42 (nothing makes a thread yet). Each into fusionSettings.xml, project_config,
  the spec's "Built" table, the showcase's fusion.toml
- Order: smallest first - 70.7, 70.8, 70.6, 70.3, 70.1, 70.2, 70.5; each shipped on its own, `--full` at the end
- **70.7 `[source] strictTypes`** (D.249, default false): `let` / `var` an error - "write the type: int count = 0",
  with the type the compiler worked out as the fix. Tests: on / off, a `let` const, a for loop's own variable allowed
- **70.8 `[source] maxChainOnLine`** (D.250): a warning when more chained calls than that are on one line; calls on
  separate lines never counted. Default: 0 (off - user, 2026-12-10). Tests: 5 on a line, 6 on a line, 6 over lines
- **70.6 A minimum name length** (SYN.038): `[source] minNameLength` (default 3), checked in strict mode only -
  a variable or parameter named shorter is an error; excepted: a for loop's counter (`for i in`), type parameters
  (`T`), `_`. Tests: strict on / off, each exception
- **70.3 `[project]` name, version, main** (SET.019)
	- `main` - the file that holds main: `python main.py` with no file builds it (settings found in the folder)
	- `name` - the program's .exe name (else the file's name); `version` - text, read in code as
	  `Fusion.Settings.version` (61.4); the built program answers `--version` with its name and version (user)
	- Tests: no file given, the exe name, the version read in code, a missing main file an error
- **70.1 `copy(x)` and `copyDeep(x)`** (MEM.008, D.033)
	- `copyDeep(x)`: a deep copy, as `byVal` today; `copy(x)` follows `[memory] copy` - `deep` (default) or `shallow`:
	  a new object / List / struct whose objects and Lists inside are shared (counted), strings copied
	- On a number, bool, enum: the value; ownership - the copy is new and owned, the original untouched
	- Tests: deep and shallow on a class with an inner object, a List of objects, a struct; changing the copy leaves the
	  original alone (deep) / shows through (shallow, inner only); with null inside (Rule 4b); the leak check
- **70.2 `[strings] assignment = "copy" | "move"`** (D.244, was 29.7)
	- copy (default) - as today; move - a string owned as a List is: `string b = a` hands it over, `a` can't be used
	  until it gets a new value, `byVal a` copies, passing lends it - with Task 48's ownership checks
	- A truth table in Ownership.md first (assign, pass, return, store in a field / List, `byVal`, in a loop, a
	  captured lambda) - each row a test, both settings
- **70.5 Strict mode: null checks forced** (SET.022 - A, user 2026-12-10): in strict mode `.` on an object that may
  be null, with no check before it (`?.`, `if x is not null`, `case null`), is a compile error; `Weak<T>` (Task 38) and
  callbacks (68.4) get their strict rules when they are built
- **Afterwards:** FEATURES "Later" checked (Rule 1.6); Decisions MEM.008, SET.019, SET.022 (part), SYN.038, D.244,
  D.249, D.250 lines to [BUILT]; spec, SYNTAX_REFERENCE examples, showcase, FeatureTree

- **68 Classes completed:** properties (CLS.011), a class constant always static (CLS.012), `virtual`'s job (CLS.018 -
  a question), callbacks and events (MOD.007 - design questions first). Settings: none expected
- **69 Annotations and documentation:** `@name(...)` (SYN.035 - with R13.2), documentation comments and `#Region`
  (SYN.032), `'''` blocks, comment levels, hints (SYN.036). Settings: maybe a comment-level setting - asked then
- **71 String kinds:** design only first - the settings and kinds (71.1-71.3) go to OpenQuestions; built after the
  user decides. Settings: the string profile settings - decided then
