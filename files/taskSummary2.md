# Fusion - Working File (the active plan only)

Only the plan being worked on now and the next action - nothing done, nothing waiting (user,
2026-11-13). Keep it small.
- Status of every task: `files/FEATURES.md` - `[ ]` open, `[DONE]`, `[POSTPONED to X]` with a one-line why
- Finished plans and old sessions: `task/taskSummaryArchive.md` (verbatim)
- Tasks not started: `task/taskBacklog.md`

---

## Next

- **Next Action:** Task 68 - questions answered (D.273-D.277); the plan below waits for approval; then 69, 71

---

## Tasks 70, 68, 69, 71 - the plan (2026-12-07, the user: "then task 67-71"; 67 done 2026-12-10, 70 done 2026-12-11)

Order: 70 (copying and settings - mostly small, settings already decided) -> 68 (classes) -> 69 (annotations,
comments) -> 71 (string kinds - design first). Each task shipped on its own (Rule 7, `--full` at the end
of each). Open details are asked when that sub-task starts (D.161), as Q.137 on.

#### Task 68 Classes completed - in detail (2026-12-11, for approval)
- **Settings:** none - unless Q.142 B (`[classes] overrideDefault`)
- **Answered 2026-12-11** (D.273-D.277): Q.139 A and B, Q.140 B, Q.141 A, Q.142 A, Q.143 A (`->` or `:` in the type)
- Order: 68.2 (smallest), 68.1, 68.3, 68.4; each shipped on its own, `--full` at the end
- **68.2 A constant in a class is static** (CLS.012, Q.141)
	- `const` in a class: one value, `Ship.MAX_CREW`; inside the class by name; from an object `ship.MAX_CREW` too
	  (as statics today); `static` optional (D.275)
	- Tests: read in and outside the class, in a static and an object method, change it - an error; folded while
	  compiling like a module const (62.1)
- **68.1 Properties** (CLS.011, D.273, D.274) - both forms: `public string Name { get; set; }` and
	  `property Name: string { get; set; }`; indexed ones (`public Item Items[int index]`) now too
	- `{ get; set; }` - a hidden field; `private set` / `protected set` - written only inside; `get` / `set` bodies with
	  `value`; a computed one (`get` only) - never stored
	- Read and written as a field: `ship.Name`, `ship.Name = "x"` (the set runs), `ship.Speed += 1` (get, then set)
	- Truth table (Rule 4c) in files/Classes.md: kind (auto / with bodies / computed) x where used (inside, child,
	  outside) x read / write / `+=` / passed / `?.`
	- Works with interfaces (a property in an interface), inheritance (`override` a property), `readonly`, strict
	  mode's null checks (a property's value may be null)
	- Tests: each table row; a set with a check; a computed one; `private set` from outside - an error; leak check
- **68.3 `virtual`** (CLS.018, D.276) - a message and a test only
- **68.4 Events** (MOD.007, Q.143)
	- D.277: `public event (Button) -> void clicked` (or `: void`), add / remove, call in order, only the class calls it; a handler removed while the
	  event runs; ownership - the event holds its handlers (counted), a lambda can't capture yet (closures later)
	- Tests: add, remove, call with none, with several, order, from outside an error; leak check
- **Afterwards:** FEATURES "Later" checked (Rule 1.6); Decisions CLS.011, CLS.012, CLS.018, MOD.007; spec 050 and 190,
  SYNTAX_REFERENCE examples, showcase, the editors' grammar if a keyword is added (`event`), FeatureTree

- **68 Classes completed:** properties (CLS.011), a class constant always static (CLS.012), `virtual`'s job (CLS.018 -
  a question), callbacks and events (MOD.007 - design questions first). Settings: none expected
- **69 Annotations and documentation:** `@name(...)` (SYN.035 - with R13.2), documentation comments and `#Region`
  (SYN.032), `'''` blocks, comment levels, hints (SYN.036). Settings: maybe a comment-level setting - asked then
- **71 String kinds:** design only first - the settings and kinds (71.1-71.3) go to OpenQuestions; built after the
  user decides. Settings: the string profile settings - decided then
