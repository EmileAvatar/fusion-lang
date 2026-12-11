# Fusion - Working File (the active plan only)

Only the plan being worked on now and the next action - nothing done, nothing waiting (user,
2026-11-13). Keep it small.
- Status of every task: `files/FEATURES.md` - `[ ]` open, `[DONE]`, `[POSTPONED to X]` with a one-line why
- Finished plans and old sessions: `task/taskSummaryArchive.md` (verbatim)
- Tasks not started: `task/taskBacklog.md`

---

## Next

- **Next Action:** 69.2 doc comments, `#Region`, `--docs`; then 69.3; then 71

---

## Tasks 70, 68, 69, 71 - the plan (2026-12-07, the user: "then task 67-71"; 67 done 2026-12-10, 70 and 68 done 2026-12-11)

Order: 70 (copying and settings - mostly small, settings already decided) -> 68 (classes) -> 69 (annotations,
comments) -> 71 (string kinds - design first). Each task shipped on its own (Rule 7, `--full` at the end
of each). Open details are asked when that sub-task starts (D.161), as Q.137 on.

- **69 Annotations and documentation:** `@name(...)` (SYN.035 - with R13.2), documentation comments and `#Region`
  (SYN.032), `'''` blocks, comment levels, hints (SYN.036). Settings: maybe a comment-level setting - asked then
- **71 String kinds:** design only first - the settings and kinds (71.1-71.3) go to OpenQuestions; built after the
  user decides. Settings: the string profile settings - decided then

#### Task 69 Annotations and documentation - in detail (2026-12-11, approved - Q.144-Q.148 A, D.280-D.284)

Settings: `[docs] checkParams` (D.281, default true) - to files/fusionSettings.xml when built. A region not
closed - a warning (D.282); the IDE shows a parameter's type and name where no doc line is written:
- **69.2a Doc comments:** `/** */` just above a declaration kept by the lexer (not skipped) and attached by the
  parser; `@param` / `@return` / `@example`; `[docs] checkParams` warnings; `--interface` shows them
- **69.2b `#Region` / `#End Region`:** read by the lexer as a marker, balanced (an error naming the line),
  nested; no effect on the program; the editors' grammar folds them (`build_grammar.py --vsix`)
- **69.2c `--docs`:** Markdown per module - public types, functions, signatures, doc comments, examples
- **69.3 Comment levels:** `--todo` lists `// TODO`, `@todo` and `@deprecated` with file and line; `--docs`
  puts a doc comment starting `WHY:` in a Why part; the triple quote stays text (D.283) - spec 130 says so; coding hints -
  `[POSTPONED to fusionlib.IDE]` in FEATURES
- Each: SYNTAX_REFERENCE example, spec 130 / 131, fusion.ebnf, showcase, FeatureTree, Decisions SYN.032 /
  SYN.035 / SYN.036, FEATURES; Task 69 complete with `--full`
