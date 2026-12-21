# Fusion Programming Language - Claude Code Instructions

**Project:** Fusion compiler (Python, compiles Fusion -> C -> native executable via GCC)
**Icon:** 🏗️ (official)

This file holds only **rules and how to run things**. It is loaded every session, so keep it
short. Status, features and plans live elsewhere (see "Where things are").

---

## 🚨 Rules

### Rule 1: Plan first, then act
1. At session start run `python check.py --status` (open items + next action)
2. For any new work, write a detailed plan in `files/taskSummary2.md` - including a **Settings**
   line: which project settings the task adds or changes (or "none"). Every new or changed
   setting goes into `files/fusionSettings.xml` (user, 2026-10-28)
3. Show the plan to the user and get approval
4. Only then implement it
5. After each sub-task: update its line in `files/FEATURES.md`, write at most a few lines in
   `files/taskSummary2.md`, add or update any setting it needs in `files/fusionSettings.xml`, and
   run `python check.py`
6. When a task or a section is finished: go through FEATURES "Later / advanced" (L1, L2.1 ...) and
   bring in any item the work can now handle - e.g. once threading exists, the threading example (user, 2026-11-13)
7. **Every task ends with `NN.T` - the tutorial updated (user, 2026-12-14):** every feature the task added, changed or
   fixed is shown in the tutorial's Learn index - a lesson in `files/tutorial/tutorial.json` (and `main.md`) with its
   example program, then `python tools/site_lessons.py`; so the tutorial keeps up while the system is built. A new
   task gets its `NN.T` line in `files/FEATURES.md` when it is written

### Rule 2: No emojis in code files
Emojis and other non-ASCII characters cause encoding errors (cp1252 vs UTF-8). OK in `*.md`
files and chat; never in `.py`, `.c`, `.h`, `.fusion`, config, JSON or YAML. Use `[OK]`,
`[FAIL]`, `[WARN]`, `# TODO` instead. `check.py` enforces this.

### Rule 3: Tracking - where status and detail go
- **`files/FEATURES.md`** - the status of every open and postponed task and feature, one line each:
  `[ ]` open, `[POSTPONED to X]` (waits for task X or a missing feature). When a task is
  complete, its `[DONE]` lines move to `task/featuresArchive.md` (verbatim, same session).
  Tasks are `#### NN Title [status]`; sub-tasks are one tab + `[status] NN.N`; parts two
  tabs. Postponed advanced features are listed there too
- **`files/taskSummary2.md`** - the active plan only (user, 2026-11-13): the plan being worked on
  and the next action - nothing done, nothing waiting; keep it small. Everything else moves
  (verbatim) to `task/taskSummaryArchive.md` or `task/taskBacklog.md`
- **`files/FEATURES.md`** holds the status: `[DONE]`, `[ ]`, `[POSTPONED to X]` with a one-line why
- **`task/taskSummaryArchive.md`** - when a task **or a sub-task** is complete, move its
  detail there verbatim (same session); its `files/FEATURES.md` lines, marked `[DONE]`, move to
  `task/featuresArchive.md` when the whole task is complete
- **`task/taskBacklog.md`** - write-ups of tasks not started yet; a task's section moves
  back to `files/taskSummary2.md` when it becomes active
- Detail of *what* changed is in git commit messages and tests - don't repeat it in notes
- **"Add it to the tasks"** (user phrase) means: schedule it in `files/FEATURES.md` - under the task
  being worked on if it belongs there, otherwise under the future task it fits, or "Later /
  advanced" with a `[POSTPONED to X]`

### Rule 3b: Decisions.md - one list of every feature and decision
From 2026-10-31 (user): `Decisions.md` lists every Fusion language feature in one line
(`AREA.NNN [STATUS] ...`) and the latest decision on each subject in one table row.
- Before designing anything: grep it for the subject; if a proposal goes against an
  ACTIVE decision, tell the user before going further
- Anything needing the user's approval is asked in `OpenQuestions.md` as a Q.NNN (user, 2026-12-12) - not left as a
  PROPOSED row waiting
- Each decision row has a short "why"; Claude may add a row as `PROPOSED` - only the user
  makes it `ACTIVE` (user, 2026-11-07)
- A question not decided yet goes into `OpenQuestions.md` (`Q.NNN`, with an example code
  block showing Claude's understanding and the options A / B / C - user, 2026-11-07) instead
  of a guess; once answered, the answer goes into `Decisions.md` and the question is removed
- **Defer until built (user, 2026-11-21 - D.161):** an open question is settled when its section is
  actually being built, not ahead - it moves to `files/FEATURES.md` under the task it waits for (OpenQuestions.md holds
  active questions only; answers live in `Decisions.md` - user, 2026-12-13). Fusion provides a
  simple implementation by default; a project changes it by settings, in `settings.toml` or on the object
- After the user decides: update the feature line and the decision row in the same session;
  a replaced decision is removed (git keeps the history); a conflict is a `CLASH` row until
  the user settles it
- Language features only - no bug fixes, no discussions; keep it small
- Keep it ordered: a new line goes at the end of its area with the next number (STC.006 after
  STC.005), decisions by number (user, 2026-10-31)
- Keep it up to date at the end of every task and session: `[DESIGN]` still being planned,
  `[BUILT]` implemented, `[PARTIAL]` some parts built and some not - every PARTIAL resolved
  before self-hosting is complete (user, 2026-11-07)

### Rule 3c: Reviews by other AIs have a limited view
The user sometimes asks other AIs (ChatGPT, Gemini, another Claude) to review part of Fusion, give ideas or explain
something (user, 2026-11-20). They see only a small part of the project, so their reviews are input, not
decisions: Fusion's own design, `Decisions.md` and the project's files override them. Where one disagrees with a
decision or misreads the design, say so and go by ours - e.g. a review called `Fusion.Lang` a clash with
`Lang.<language>.Fusion`, but `Fusion.Lang` is the library that loads those modules (D.158).

### Rule 4: Ship an example for every new feature
When a language feature lands: add a short example to `files/SYNTAX_REFERENCE.md` (it becomes an
example program in `examples/` - see `examples/CLAUDE.md`), or a fuller demo program in
`examples/` with its expected output in `tests/verify_examples.py`.

### Rule 4b: Test with and without null checks
From 2026-10-28 (user): a feature where a value can be null is tested both ways - without a
check, the null is a NullError that a `catch` handles correctly; with `?.` / `?.null` /
`case null`, the code runs on as intended.

### Rule 4c: A truth table when there are many permutations
From 2026-10-30 (user): when a design has many combinations (visibility x where it is used,
form x order x what it may change, ...), write them out as a truth table in its design
document (`files/Classes.md`, `files/Object_Lifetime.md`, `files/Ownership.md`, `files/Nullable_Values.md`, `files/Arrays.md`) - every row
a case, so it can be checked at a glance and each row becomes a test.

### Rule 5: Headings in tracking and reference files
In `files/FEATURES.md`, `files/SYNTAX_REFERENCE.md` and similar files, `##` is only for **major
sections**. Tasks and headings inside a major section use `####` - easier to read.

### Rule 6: README.md states goals, not status
`README.md` says what Fusion is trying to achieve and points to `files/FEATURES.md` (status) and
`files/SYNTAX_REFERENCE.md` (what works now). It never lists what currently works or not. Update it
only for a major change - e.g. a new feature direction that wasn't accounted for before.

### Rule 7: Commit and push after every completed task
When a task or sub-task is complete and `python check.py` passes: commit, then push to
GitHub (`git push`) - automatically, without asking (user decision, 2026-10-09).
`python check.py --ship "message" --claude` does both, only if every check passes.
- **Documents only (user, 2026-11-13):** when every changed file is a Markdown document, `--ship`
  runs only the document checks (a few seconds) - no test suite
- **Markdown changes are not committed straight away (user, 2026-11-21):** run `python check.py --docs`,
  then leave them uncommitted so the user can review the diff, and list what was changed or added.
  Commit them (`--ship`) when moving on to the next task, or when the user says so
- **The full suite** runs for code work, and once when a whole task is complete (e.g. Task 51) to
  verify everything still works: `--ship "message" --claude --full`

### Rule 8: Work efficiently (token budget is limited)
- Find before reading: `grep -n` for a heading or task number, then read only that range
- Don't re-read large files - grep them; the spec is split into `files/spec/`, the future ideas into
  `files/future/` (one topic per file)
- Edit code with the Edit tool or a Python script file - not shell heredocs with escapes
  (they mangle `\n` and quotes)
- Verify with `python check.py` rather than running the individual commands

### Rule 9: Usage status (user, 2026-11-25 - Pro plan)
After every third completed task (and when asked), run `python tools/claude_status/usage_status.py` (it runs
`npx ccusage blocks --json`) and put what it prints **above** the task's report in chat, as plain text - a blank line
between the two lines and before the `---` (without it Markdown turns the text above into a heading):
```text
Estimate Used: 17.8 million tokens, which is 13.5% of the estimated limit.

Estimate Left: 113.8 million tokens (86.5%), with 3h 17m to go.

---
(the report as usual)
```
- The limit is ccusage's estimate (the largest block so far - "assuming ... token limit"), not the plan's real one;
  the Account & Usage button shows the plan's own figure - if the user gives it, say both
- The status bar (the extension in `tools/claude_status/` - its README says how to install it) shows the usage and
  the task: check.py writes its stages itself; for other long work set it with
  `python tools/claude_status/task_status.py "47.10 parser" 2 5` (`--done`, `--failed`, `--idle`)
- **Stop at 90% used:** no coding task starts or goes on past 90% - finish the step in hand so the tree builds,
  don't commit half a task, report the status and what is next, and wait for the next block

---

## How to run

```text
python main.py program.fusion        # compile -> program.c and program.exe (settings.toml optional - none is written)
python main.py main.fusion --interface [module]   # public interface of the modules it imports
python main.py program.fusion --errors json       # errors and warnings as JSON Lines on stdout (67.2)
python main.py program.fusion --docs              # program.docs.md from its /** */ doc comments (69.2)
python main.py program.fusion --todo              # every TODO comment, @todo and @deprecated, with file and line (69.3)
python main.py program.fusion --settings          # every setting in force and where from; --diff only those changed (31.7)
python main.py run tidy.fusion [arguments]        # a script: built once (into the cache folder), then run
python check.py                      # all checks, short summary (about 1 min - tests on every core)
python check.py --quick              # unit tests only
python check.py --status             # open items + next action, no build
python check.py --failures           # the failures logged (logs/failures/), by kind - open / resolved (67.4)
python check.py --resolve <log> "how" # mark a failure resolved: fixed, or the task that will
python check.py --ship "msg" --claude # all checks; commit + push only if all pass (Rule 7) - skipped
                                     # when every check just passed on the same files
python check.py --ship "msg" --claude --full  # every check, even when only documents changed
python check.py --docs               # the document checks only (a few seconds)
python check.py --example wordcount  # build, run, compare one example
python check.py --builtins           # rewrite files/Builtins.md after adding a built-in
python tools/editors/build_grammar.py --vsix   # rewrite the editors' grammar after a keyword change (+ VS Code package)
python check.py --runtime            # rewrite runtime/fusion_runtime.h after changing the C run-time
python tools/ebnf_html.py            # rewrite files/tutorial/special/fusion.ebnf.html after changing files/fusion.ebnf
python check.py --selfhost           # the Fusion-written compiler vs the Python one, tier 1 (28.7)
python check.py --fix-ascii          # non-ASCII -> \uXXXX where the meaning is unchanged
python tools/patch.py edits.py       # exact (file, old, new) edits, all or nothing
python -m pytest tests/ -q           # tests directly
python tests/verify_examples.py      # examples directly
```

Debug logs (67.4, git-ignored `logs/`): a failure is read in `logs/last/check.log` / `compile.log` (the last run, with
timings), not run again; each failure also kept in `logs/failures/` until resolved - a small one fixed as it comes
in, a big one a sub-task. A program listed in `logs/debug_log.toml` `[ignore] programs` (a test program broken on
purpose) keeps only its newest log, in `logs/ignored/` (user, 2026-12-08).

`check.py` runs: the test suite (end-to-end tests compile with `-DFUSION_LEAK_CHECK`), the
examples, a leak check of every example and every `files/SYNTAX_REFERENCE.md` program (exit 3 =
string never freed, 4 = freed twice), that `files/Builtins.md` and `runtime/fusion_runtime.h`
match the compiler, that the editors' grammar matches the lexer (`tools/editors/`), that `Decisions.md` is in shape
(Rule 3b), and the ASCII rule.

### Setting up a new machine
1. Python 3.11+ (`tomllib`), and GCC on PATH (Windows: MinGW-w64, e.g.
   `winget install BrechtSanders.WinLibs.POSIX.UCRT`, then restart the editor)
2. `pip install -r files/requirements.txt`
3. `python check.py` - every line should say `[OK]`
4. Optional (Windows): double-click `tools/windows/fusion-file-preview.reg` so Explorer's
   preview pane shows `.fusion` files (undo: `fusion-file-preview-undo.reg`)

On a Dropbox copy of the repo, git may need `git config windows.appendAtomically false`
(already set locally). Use one PC at a time and let Dropbox finish syncing before switching.

---

## Where things are

`Main.md` is the map of every file, one line each - look there to find a document, and update
it in the same session when a file is added, moved or removed (user, 2026-11-08). Most used:
`Decisions.md`, `OpenQuestions.md`, `files/FEATURES.md`, `files/taskSummary2.md`,
`files/SYNTAX_REFERENCE.md`, `files/fusion-language-spec.md` (grep it).

Folders (user, 2026-11-07): the root keeps only `CLAUDE.md`, `README.md`, `Main.md`, `Decisions.md`,
`OpenQuestions.md`, `FeatureTree.md`, `LICENSE`, `NOTICE` (Apache-2.0) and `Credits.md` (user 2026-12-13), `main.py`, `check.py`, `pytest.ini` (pytest finds it only there) and `.gitignore`; every other
document and file goes in `files/` (old debug scripts: `debug/`); tests in `tests/`; no
`docs/` folder until the compiler goes live. `Notes/` is for
our internal discussion (reviews, sources); `files/` is for developers who need to understand
the language and its code (user, 2026-10-29). `files/Research/<topic>/` holds research for a task,
listed in FEATURES "Research" (user, 2026-11-16). **Other languages kept for review (user, 2026-12-20):**
`C:\Programming Projects\<name>` holds clones of other programming languages' repositories - for research only: Fusion
never imports, builds, links or copies code from them, and nothing there is committed here; the review goes in
`files/Research/` - `rattle/` (Anthropic's Rattle, R21; four files Windows can't name left out by its sparse checkout,
`git pull` to update). Files the user drops in the root (from the Mac) are
reviewed, then moved. Planned: `files/Notes/Random/<topic>/` for topic notes kept together; the more
important ones stay in `Notes/`.

---

## Auto-update policy

When a language feature or spec changes, update every affected file without asking:

| Change | Update |
|---|---|
| Any implemented feature | `files/FEATURES.md`, `files/SYNTAX_REFERENCE.md`, an example program, its `Decisions.md` line ([BUILT]), its lesson in the tutorial (`tutorial.json` - the task's `NN.T`, Rule 1.7) |
| Any language decision (new, changed, postponed, rejected) | `Decisions.md` (Rule 3b) |
| A feature built, partly built, newly planned / designed, postponed or rejected (user, 2026-11-22) | `FeatureTree.md` - the at-a-glance tree of what Fusion has and still needs: move or add its one line (group, name, short description), keep it simple, update the date |
| Any new or changed language feature or rule - built, decided, postponed or rejected (user, 2026-11-03) | `files/showcase/` stays an up-to-date sample showcase of the whole language (samples only - the full definitions are in `files/` and `src/`): `Fusion_showcase.fusion` (every feature, its tag [built] / [designed] / [idea] / [rejected] kept current), `Fusion_template.fusion` (each construct's shape and choices) and the topic file it belongs to (`Ownership.fusion`, `Interfaces.fusion`, or a new one for a new topic, listed in the main file); an ownership / readonly / const rule also in `.claude/skills/fusion-ownership/SKILL.md` |
| Syntax (lambdas, blocks, types, keywords, operators) | `files/fusion.ebnf`, `files/fusion-language-spec.md`, `files/SYNTAX_REFERENCE.md` |
| A symbol given a new role (user, 2026-12-12 - D.318) | ask first (a Q.NNN); once built, its row in `files/spec/200-ReservedWords.md` "Symbols and their roles" - `:` preferred to `=>` / `->` |
| String interpolation | language spec, `files/SYNTAX_REFERENCE.md`, examples |
| Standard library module | language spec |
| A concurrency idea, design decision, trap, principle or real-world case | `files/Concurrency.md` (full write-up), `files/Concurrency_Traps.md` (the overview tables) and `files/Service.md` (the `service` reference) - keep them in step; schedule any new feature in `files/FEATURES.md` Task 42 |
| An ownership decision (moving, borrowing, `shared`, readonly at the call, threads) | `files/Ownership.md` (truth tables + decisions log); the thread side also `files/Service.md` and `files/Concurrency.md` 3.13; schedule in `files/FEATURES.md` Task 48 / 42 |
| A null-handling decision (`?.`, `??`, nullable types, number conditions) | `files/Nullable_Values.md` (decisions log + tables); schedule in `files/FEATURES.md` Task 30 |
| A project setting decided, added or changed - every one, built or not (user, 2026-11-08) | `files/spec/001-TomlSettings.md`: when decided, a row in "Decided, not built"; once built, the row goes and `python tools/settings_doc.py` regenerates "Built" from `files/fusionSettings.xml` (the `settings` check) |
| A project setting added or changed (`settings.toml` / `.yaml` / `.json` / `.ini`) | **Once the feature is built** (not before): `files/fusionSettings.xml` (the master template - its type, values, default, description, task), `src/config/project_config.py`, spec "Project Configuration", `files/SYNTAX_REFERENCE.md` settings section - `tests/test_settings_formats.py` checks template and compiler agree |
| A task done (any new, changed or newly decided setting) | `files/showcase/fusion.toml` - a sample showing every setting a finished Fusion will have (the full list: `files/fusionSettings.xml`), tagged [built] / [designed] / [idea] / [rejected] (user, 2026-10-28) |
| A source file added, renamed or given a new job | that folder's `CLAUDE.md` (one line per file) |
| Someone else's work added or used - a paper, article, video transcript, picture, library (user, 2026-12-06) | `Credits.md` (root, user 2026-12-13) - its authors, link and licence; a paper kept in full only when its licence allows |

---

## Project notes
- **Core concept:** an agnostic language - each project configures features, safety level,
  memory strategy and backend (`settings.toml`)
- **Long-term concurrency goal:** a million requests on one machine with many cores - no
  data races by construction, deadlocks and freezes prevented by rules (any that slip through
  become clear errors), no slowdown - with as small a memory and CPU footprint as
  possible, and very scalable. The core: a resource becomes a service (`service` keyword),
  instead of every caller updating it by hand; manual locking is a last resort
  (`files/Concurrency.md`, `files/Concurrency_Traps.md`, files/FEATURES.md Task 42)
- **Features become settings:** design each feature so a project can switch it in
  `settings.toml` where that makes sense, with a safe default (e.g. `[structs]`: holding
  List / Map on, functions on structs off; a struct may hold an object). Reviewing an idea
  means deciding: a setting, a fixed rule, or discarded (files/FEATURES.md, top)
- **Method names say what they do (user, 2026-10-27):** a verb where possible -
  `copyPart`, `removeLast`, `removeRange`, `insertAll`; a method that changes the
  collection says so, one that copies leaves the original alone. A short familiar name may
  be added as quick typing (sugar) for the clear one: `slice` / `copyPart`, `pop` /
  `removeLast`, `len()` / `length()`
- **Program to an interface, not an implementation (user, 2026-10-28):** code - Fusion's own
  and its libraries - uses an interface where it makes sense (`List`, `Collection`), so the
  implementation behind it can change later; an array is one fixed implementation, a `List`
  has a default one (never null) that can be swapped (the Dependency Inversion Principle)
- **Memory: OWNERSHIP first, always (user, 2026-10-29):** memory stability - no crashes where
  avoidable, no leaks (they cause instability and security holes); GC / MANUAL only where a
  project needs them (`files/Object_Lifetime.md`)
- **No outside price or rate lookups (user, 2026-10-29) - a hard rule:** the core and every
  module (Currency included) never call an external API to fetch prices or exchange rates;
  the developer using them fetches the data and passes it in
- **Guiding rule:** a simple working language first, advanced features after
  (`files/FutureFeaturesCaution.md`). Security principle: never trust code
- **Sugar and structs for readability (user, 2026-12-11):** when designing, look for where syntactic sugar or a
  struct makes Fusion code easier to read - `'ë':'e'` is sugar for `CharacterReplace('ë', "e")` (D.303); `money` and
  `string` are structs for value types where that makes sense. The goal: simple to use, read and understand, yet as
  flexible and as fast as needed - as fast as C or faster, and more capable; so good to use (fast, readable,
  reliable, fun) that developers naturally want to use more of it
- **Repository is public** on GitHub (`EmileAvatar/fusion-lang`); history was scrubbed of a
  personal email on 2026-08-04
- **Name conflict:** another language is called Fusion (fusion-lang.org). Keep the name
  during development; rename once the language works reliably, before 1.0. Naming candidates
  (user, 2026-11-01 / 11-07): **CoreFusion**, **FusionCore**, **MaiaFusion** ("Fuse" is taken) - decided at the
  1.0 release, FusionCore the likely one - the logo a crane lifting C (samples in `Notes/icons examples`, professional
  ones later), another name if there are legal issues (D.317); no versions until fully self-hosted - that is 0.25, not
  1.0 (user, 2026-12-12 - D.316, D.319). Check first:
  "Maia" is the maia-eda.net verification language (below); "Core" is core-lang.dev (Task 53)
- **To check for HIDL (Task 41):** https://maia-eda.net/ - Maia, a small C-like language for
  self-checking HDL testbenches (compiles to a Verilog testbench). Its ideas we could use:
  a `DUT` block (ports, widths, clocks), drive / expect vectors (`[CLK, RST] -> [Q]`),
  pipeline depth `->n`, clock / timing declarations, `trigger f() when cond`, arbitrary bit
  widths, 2- / 4-state values (X, Z), bit slices
- **Performance (user, 2026-11-23):** tune only what actively hinders compiling / building the language until
  self-hosting; then profile against Goose's benchmarks - the goal is nanosecond performance (FEATURES L16.0)
- **Memory: FSMA (user, 2026-11-24):** the Fusion Structured Memory Architecture - Data Stacks in the heap,
  each with a purpose, created and managed by the compiler - is research R11 (FEATURES):
  `files/Research/Memory/FSMA/FSMA.md` (rules and settings), images in the same folder (v2 Complex the main one)
- **Gemini's notes (user, 2026-11-26)**, some to explain the steps to the user: from source to machine code (pipeline,
  IR, ABI, x86-64, a HIDL compiler) - research R12, `files/Research/Compiler/`; C++, Goose, Rust and Zig compared
  for Fusion - R4.7, `files/Research/RustZig/Systems Language Design Comparison.docx`
- **Notes of 2026-11-27 (user)**, scheduled in FEATURES: data structures and the twelve new Data Stack kinds, a Data
  Stack made by hand, the v4 picture - R11.9; `files/Fusion Structured Memory Architecture.md` - R11.10; tuples -
  L6.7; a block of text in print - L3.10; coalesce and other helpers - 43.9; `Result<T, E>` - L9.3; structs made
  without being declared - L8.10; vectorised loops - L16.7; HTML reference cards - L15.4
- **Notes of 2026-12-01 (user)**, moved to research and scheduled in FEATURES: security beyond memory safety - R13
  (`files/Research/Security/`; capability permissions - annotations and permission blocks, both - R13.2); Goose explained - R11.11; a Data Stack
  for graphs and hash tables - R11.12; four less common languages - R9.5; Mini-C, compiler libraries, TinyCC and small
  compilers - R12.3-R12.5 (`files/Research/Compiler/MiniC/`, links restored); each language's quirks in
  `Lang.<language>.Fusion` - 49.10
- **Notes of 2026-12-05 (user)**, moved to research and scheduled in FEATURES: seven free tools, the Compiler Explorer
  view (Fusion -> C -> assembly) - R12.6 (`files/Research/Tools/`); three languages for 2030 - R9.6; VMs, Docker, a
  small OS and security - R13.5 (untrusted input in the types), R13.6 (a security report), R14 (a Fusion OS)
  (`files/Research/Security/VM_Docker_OS_security.md`)
- **Notes of 2026-12-07 (user)**: post-quantum cryptography and crypto agility (a video) - R13.7
  (`files/Research/Security/Post_quantum_crypto_agility.md`); several return values - separate variables or a struct
  made in the signature - Q.136 (L5.4, L6.7, L8.10)
- **Notes of 2026-12-08 (user)**: a truth table of every data structure, a Data Stack configuration for each - R11.16
  (`files/Research/Memory/FSMA/DataStructures/FSMA_Data_Structure_Research.md`, ChatGPT's brief); Goose vs Rust vs C++
  (a video) - R11.11 (`FSMA/Goose_vs_Rust_vs_Cpp.md`); B-Tree slides for the user (git-ignored, link in Credits)
- **Notes of 2026-12-10 (user)**: Partitioned Resource Management - one resource split among worker services, an
  optional advanced service capability, not a default - R15 (`files/Research/Services/Partitioned_Resource_Management.md`);
  memory for a million tasks in 7 languages (a video) - crucial for services, threads and FSMA: Fusion small in memory,
  fast, a million tasks easily; study Tokio; a stripped-down program for performance-critical hot-path code, when
  the whole language isn't needed - R16 (R16.5)
  (`files/Research/Services/Million_tasks_memory.md`)
- **Notes of 2026-12-12 (user)**: The 5 Levels of C++ (a video) - why Fusion must be simple to use - R9.7
  (`files/Research/Languages/Five_levels_of_Cpp.md`); Learn C before it's too late (a video) - close to the hardware, a
  string a struct that knows its size, never a terminator to scan for - R9.8 (`files/Research/Strings/Learn_C_before_too_late.md`);
  strings by the size of their length (byte / int / long) - ideas only, `files/Strings.md` Ideas (D.286)
- **Notes of 2026-12-13 (user)**: Code Archaeology's encyclopedia of languages - R9.13; the Chemistry Development Kit
  (cdk.github.io) for a chemistry DSL - R17.7; Gemini's six layers of a language's ecosystem (tools, libraries, people,
  law) - R18 (`files/Research/Ecosystem/Ecosystem_review.md`, the SVG beside it)
- **Notes of 2026-12-15 (user)**: an `NN.S` like `NN.T` - every task updates a Fusion skill that teaches exactly how
  Fusion works (one file or several, designed later) - Task 74; OOP, ECS and DOD - Fusion supports all three ways -
  R19 (`files/Research/Paradigms/`, ChatGPT's chat and brief, Claude's `Review.md`); one record in many layouts - the
  user's 4 x 1000 in one allocation, a record read by its index while SIMD runs along a row; the physical layout may be
  fixed on purpose for high-performance code; any struct, particles only the example - R11.19
  (`files/Research/Memory/FSMA/DataStructures/Fusion_FSMA_Unified_Particle_Storage_AoS_SoA_AoSoA.md`)
- **Notes of 2026-12-20 (user)**: for HIDL - Tiny Tapeout (a small real chip on a shared shuttle; its HDL guides) so
  the user learns how chips are made, and a Linear Distributed Processor Module proposal (an upright CPU with
  spread-out cores, Gemini's picture) - R20, 41.12 (`files/Research/Hardware/`); the aim: Fusion and HIDL cater for
  our own hardware with instructions other than a PC's - HIDL describes it, Fusion produces its code (R20.6, 41.13);
  Rattle, Anthropic's verified systems language (github.com/anthropics/rattle) - reviewed, R21
  (`files/Research/Languages/Rattle/Review.md`)
- **Notes of 2026-12-21 (user)**: Rattle vs Rust (a video) - reviewed in R21 (`files/Research/Languages/Rattle/Rattle_vs_Rust.md`,
  Review.md section 9): the signature is the contract (D.016) - a value's condition could sit in the signature
  (L5.11); index loops - the length is stored and read once, every index checked