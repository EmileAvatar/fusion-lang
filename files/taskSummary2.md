# Fusion - Working File (the active plan only)

Only the plan being worked on now and the next action - nothing done, nothing waiting (user,
2026-11-13). Keep it small.
- Status of every task: `files/FEATURES.md` - `[ ]` open, `[DONE]`, `[POSTPONED to X]` with a one-line why
- Finished plans and old sessions: `task/taskSummaryArchive.md` (verbatim)
- Tasks not started: `task/taskBacklog.md`

---

## Task 72's smaller items - 72.15g, 72.8g, 72.8f, 72.11g-j (plan - 2026-12-20, waiting for Q.224-Q.228)

**Settings:** none (a table's hit rule is a property on the table, not a project setting).

- **72.15g** A typed hole that repeats - `route {stop: string} (then {stop})...`: the repeat shares the first's type,
  every value checked; two different types on one name a parse error (built - 3 tests)
- **72.8g** Decision tables (Q.224): `hit = Hit.Unique` in the table's block - two rows true an Error from `decide`;
  `Hit.Collect` - every matching row's value; `Hit.First` the default (as now). `Hit` an enum in Fusion.Rules; tests
  (each hit rule, otherwise / none, null both ways); the rules example and lesson
- **72.8f** States and events as enums (Q.225): `StateMachine<DoorState, DoorEvent>` beside today's strings (kept);
  a state or event that isn't the enum's a compile error; `fire(DoorEvent.Open)`; tests, example, lesson
- **72.11g** Combined units (Q.226): `d / t` a speed, `w * l` an area - a kind made of others, worked out while
  compiling; another kind still an error
- **72.11h** Temperatures (Q.227): a temperature (a point) and a temperature change (a difference) as two kinds;
  months / years left to dates (43.1); logarithmic units after 1.0
- **72.11i** One dimension, different meanings (Q.228)
- **72.11j** `{d:km}` in interpolation (Q.228); the bare suffix `2min` stays with the IDE (D.349 - Task 36)
- **72.T** Lessons: Notation Variations, Rules, Units updated; SYNTAX_REFERENCE, spec 150 / 030 truth tables,
  Decisions, FeatureTree, showcase

## Next
- **Next Action:** the user answers Q.224-Q.228; then 72.8g, 72.8f, 72.11g-j in that order (72.15g built)
