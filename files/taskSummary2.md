# Fusion - Working File (the active plan only)

Only the plan being worked on now and the next action - nothing done, nothing waiting (user,
2026-11-13). Keep it small.
- Status of every task: `files/FEATURES.md` - `[ ]` open, `[DONE]`, `[POSTPONED to X]` with a one-line why
- Finished plans and old sessions: `task/taskSummaryArchive.md` (verbatim)
- Tasks not started: `task/taskBacklog.md`

---

## Plan - 72.16 A DSL's errors and tools (Scaffolding_Review.md G1-G5)

**Settings:** none - `--expand` / `--expect` are compiler options, not project settings.
**Decided:** D.385 (Q.236 A), D.386 (Q.237 A), D.387 (Q.238 B), D.388 (Q.239 C - tests never in the exe).

- **72.16a notation errors (Q.236):**
	- `sugar.expand` marks each hole's value with its notation and hole (`sugar_hole = (rule.named(), package, name)`), and the root with `sugar_origin` (the text written, the rule)
	- the type checker's argument / field / assignment mismatches: when the value is a marked hole, the message names the notation and hole; the column is the value's own
	- a value that isn't a hole (the rule's own code goes wrong) - the notation named, "in its replacement", the call as written
	- tests: `tests/test_notation_errors.py` - a typed hole, an untyped one, a field, a builder block's bare name, a repeated hole; null both ways (Rule 4b)
- **72.16b `--expand` (Q.237):**
	- the parser records each expansion (file, line, the tokens written, the node); a small printer writes a node back as Fusion (`src/parser/unparse.py` - only the node kinds a replacement can hold)
	- builder blocks: the bare names that became `obj.name`, one line per block
	- `main.py --expand`; main.py's options list, src/CLAUDE.md
- **72.16c several problems (Q.238):** as answered; the thrown Error's message lists them all, in the order given; nested blocks inner first as today
- **72.16d `@deprecated` on a notation:** `read_annotations` before a `notation` line (also in `collect`, which reads tokens); a warning at each use, naming the notation and the reason; never inside its own module
- **72.16e tests for an author (Q.239):** as answered - with A: `--expect file` compares the `--expand` output; `// expect error: text` on a line checks that line's error
- **Docs per part:** spec 150 (a row each), SYNTAX_REFERENCE, Decisions (a feature line per part), FeatureTree, showcase, DSL.md; an example program per part (Rule 4)
- **72.T:** lessons - "When a notation goes wrong" (the message, `--expand`) and "Testing a DSL"; per the DSL tutorial rule, normal code first, then the DSL

## Next
- **Next Action:** 72.T - the lessons "When a notation goes wrong" (the message, `@deprecated`, `--expand`) and "Testing a DSL" (`--expect`); normal code first, then the DSL
