<a id="top"></a>
# Fusion - Feature and Task Status

The single place to see what is done, open, or postponed - one line per item.

**Contents**

- [Preface](#preface)
- [Index](#index)
- [HP High Priority List](#hp)
- [Phase 2](#phase-2)
- [Phase 3](#phase-3)
- [Later](#later)
- [Known limitations](#known-limitations)

---

<a id="preface"></a>
## Preface [index](#index)

#### The rules [index](#index)

- `[ ]` open · `[DONE]` finished · `[POSTPONED to X]` waits for X (a task, or a missing feature)
- `##` = major sections only. Tasks: `#### NN Title [status]`. Sub-tasks: one tab +
  `[status] NN.N`. Parts: two tabs
- Sections (user, 2026-11-13): Preface (these rules, the counts, what is done, the old task
  numbers), Index (every task in working order), HP High Priority List (before every other task - the user,
  2026-12-25), Phase 2, Phase 3, Later, Known limitations
- Only open and postponed items are kept here; a finished one moves to
  `task/featuresArchive.md` when its task is complete
- Find things: `grep -n "\[ \]" files/FEATURES.md` (open), `grep -n "POSTPONED" files/FEATURES.md`,
  `grep -rn "18\.3\.2" files/FEATURES.md files/taskSummary2.md task/` (one item everywhere)
- Detail: active task -> `files/taskSummary2.md`; finished -> `task/taskSummaryArchive.md`;
  not started -> `task/taskBacklog.md`. What the language can do today, with examples ->
  `files/SYNTAX_REFERENCE.md`
- `taskSummary2.md` holds only the active plan; a postponed item says in one line what it waits for (user, 2026-11-13)
- Links: every task heading has a fixed anchor line above it, `<a id="task-NN"></a>` (sections:
  `preface`, `index`, `phase-2`, ...) - the Index links to it; a new task gets one too. Each heading's
  `[index](#index)` goes back to the Index; the Index heading's `[top](#top)` to the top (user, 2026-11-13)

**Features become settings (user, 2026-10-24).** Each feature is designed so a project can
turn it on or off in `settings.toml` where that makes sense, with a safe default. When an item
here is reviewed (for example the showcase [idea] list), decide whether it becomes a
setting, a fixed rule, or is discarded. Example - structs:
- a struct is a value type, never null: it always has a value;
- it may hold empty or filled `List`, `Map`, `string` (a setting, on by default since it is
  built);
- functions on structs: a setting, off by default;
- holding an object: allowed - null until set, shared when the struct is copied (user, 2026-11-01).

#### The counts (2026-11-28 - `python check.py --status` gives them live) [index](#index)

| | Items |
|---|---|
| Done - in task/featuresArchive.md | 257 |
| Open (`[ ]`) | 276 |
| Postponed | 48 |

#### What is done [index](#index)

Every finished task and item is in `task/featuresArchive.md` (archived 2026-10-27 - this file
keeps only what is open or postponed). Finished tasks keep their numbers; their plans and
notes are in `task/taskSummaryArchive.md`.

First major goal (user, 2026-10-11): a **simple working self-host** - a compiler written in
Fusion, covering only the simple part of the language, whose exe compiles the programs in
`examples/` by itself. A test run: the Python compiler stays the real compiler until the
self-hosted one is fully independent (Phase 2). Guide: `Notes/04/notes.md` section 5.

**Phase 1 is complete (2026-10-26):** Tasks 25 (enums), 26 (errors), 27 (the semantic contract
and safety), 28 (the self-hosting test run - report: `task/selfhost_report.md`). Their lines
are in `task/featuresArchive.md`.

#### Old task numbers (renumbered 2026-10-11) [index](#index)

Old notes, commits and code comments may use these. Old numbers are never reused.

| Old | New |
|---|---|
| 10 Self-hosting | 28 (phase 1), 35 (phase 2) |
| 11 LLVM backend | 40 |
| 13 HIDL | 41 |
| 14 Nullable & safe navigation | 30 |
| 15 Deferred decisions | 15.1 -> 40.1, 15.2 -> 37.1, 15.4 decided (self-hosting first), 15.5 -> 38, 15.6 -> 31.5, 15.12 -> 37.2; the rest done |
| 16 Example coverage | 34 (16.2 -> 32.3, 16.3 -> 33.2, 16.5 -> 26) |
| 17 Strings | 29 (17.N -> 29.N) |
| 19 Library security | 39 (19.N -> 39.N, 19.6 done, 19.7 -> 39.6) |
| 20 Config formats | 31 (20.N -> 31.N) |
| 21 Error handling | 26 |
| 24 Editor support | 36 (24.N -> 36.N) |

---

<a id="index"></a>
## Index [top](#top)

Every task in this file, in the order to work on them - not the number order: the active task first,
then the open tasks, the postponed ones, and the phase's goal last.

| Task | Title | Phase | Status |
|---|---|---|---|
| [HP](#hp) | High Priority List - before every other task | - | open |
| [R](#research) | Research - files to study in full before a task starts | - | open |
| [71](#task-71) | String settings - the postponed parts: text past 2 GB in pieces, extending string | 2 | postponed |
| [29](#task-29) | Strings - the postponed parts (29.0-29.3, 29.6 done 2026-10-27: task/featuresArchive.md) | 2 | postponed |
| [35](#task-35) | Self-hosting phase 2 - fully independent | 2 | open |
| [36](#task-36) | Editor support: syntax highlighting for code editors and IDEs | 3 | open |
| [37](#task-37) | Deferred decisions (rest of 15 - user: after self-hosting, some become own sub-tasks) | 3 | open |
| [38](#task-38) | Memory model: Unique / Shared / Weak, GC as a project option | 3 | open |
| [39](#task-39) | Library trust, isolation & security | 3 | open |
| [40](#task-40) | IR layer and LLVM backend | 3 | open |
| [41](#task-41) | HIDL - hardware interface definition language | 3 | open |
| [42](#task-42) | Concurrency: services and threads | 3 | open |
| [43](#task-43) | Core modules design (fusionlib) | 3 | open |
| [72](#task-72) | DSLs: internal, external and a developer's own | 3 | open |
| [74](#task-74) | A Fusion skill - NN.S, an AI taught how Fusion works | 3 | open |
| [75](#task-75) | The Dev Admin for every developer | 3 | open |
| [49](#task-49) | Multi-language support: `Lang.<language>.Fusion` modules | 3 | postponed to 35 |
| [54](#task-54) | Precepts: a project that behaves like C, Java, Python, Rust | 3 | postponed to 35 |
| [60](#task-60) | Script libraries: Lua, JavaScript, a Fusion interpreter, the compiler as a library | 3 | postponed to 35 |
| [L](#later) | Later / advanced - numbered L1, L2.1 ... | - | postponed |

---

<a id="research"></a>
## Research [index](#index)

Files to study before a task starts (user, 2026-11-16). Nothing here is decided: when the task
starts, every line is researched in full, the findings are saved in `files/Research/<topic>/`, and
then each point is decided and solved completely. One line per section and per list or table.

#### R1 Services: isolation, resilience, failure containment - for Task 42 (42.00) [ ] [index](#index)
	File: [files/Research/Services/Service_Resilience_Recommendations.md](Research/Services/Service_Resilience_Recommendations.md)
	(ChatGPT's review of the Microsoft 365 outage and a CD/DVD Explorer hang; section 14 is Claude's gap analysis)
	[ ] R1.1 Executive summary - the three isolations: ownership, execution, failure (section 1)
	[ ] R1.2 The Microsoft 365 outage - how services could help: the benefits list (2.1)
	[ ] R1.3 What a service does not solve automatically: the list (2.2)
	[ ] R1.4 The CD/DVD hang - the service approach and its six-step flow (3.1)
	[ ] R1.5 A timeout is not cancellation: the list (3.2)
	[ ] R1.6 Isolating devices that can block: the list (3.3)
	[ ] R1.7 Ownership isolation: the list (4.1)
	[ ] R1.8 Execution isolation, and the classifications blocking / async / cancellable / nonblocking (4.2)
	[ ] R1.9 Failure isolation: the list (4.3)
	[ ] R1.10 Existing features to reuse: the table, and the semantic details to keep (5)
	[ ] R1.11 Service health: the states STARTING ... FAILED and the questions (6.1)
	[ ] R1.12 A watchdog / progress monitoring (6.2)
	[ ] R1.13 A circuit breaker / admission control: closed, open, half-open (6.3)
	[ ] R1.14 Retry: backoff, jitter, transient errors only, unknown outcomes (6.4)
	[ ] R1.15 Queue age and overload diagnostics: the list (6.5)
	[ ] R1.16 Bulkheads and partitioning services (6.6)
	[ ] R1.17 Controlled recovery and load shedding (6.7)
	[ ] R1.18 Safe shutdown with requests still running: the questions and the safety rule (6.8)
	[ ] R1.19 Resources as services - devices: CD/DVD, USB, serial ports, printers, cameras, audio (7)
	[ ] R1.20 Head-of-line blocking (8.1)
	[ ] R1.21 Nested service waits (8.2)
	[ ] R1.22 No central bottleneck (8.3)
	[ ] R1.23 The 14 test scenarios (9)
	[ ] R1.24 The design review checklist: the table (10)
	[ ] R1.25 The 10 implementation constraints (11)
	[ ] R1.26 The task as ChatGPT wrote it, and its final position (12, 13)
	[ ] R1.27 Claude's gap analysis: already specified / partly / not specified, and the 7 next steps (14)
	[ ] R1.28 The admin dashboard (the user's idea): service and pool health, changing Timeout / pool size while running -
		designed once a GUI and services work; it plugs into whatever GUI or service the developer uses

#### R2 Fusion against Go and Rust - for README and after self-hosting [ ] [index](#index)
	File: [Notes/06/GoVsRust.md](../Notes/06/GoVsRust.md) (a YouTube short's transcript and Claude's pointers; not in git)
	[ ] R2.1 Speed - no collector, C through GCC; a benchmark against Go and Rust after self-hosting
	[ ] R2.2 Memory - ownership first; Discord's GC latency spikes as the argument for the default
	[ ] R2.3 Concurrency - services: Rust's safety with Go's ease (`go worker()`, no locks written)
	[ ] R2.4 Learning curve - familiar defaults, strict / relaxed ownership, errors that name the fix; the keyword count
	[ ] R2.5 Shipping speed - watch the compiler's own speed (check.py's report)
	[ ] R2.6 Popularity - "deliberately boring"; the memory-safe push - README's guarantees in a few lines
	[ ] R2.7 README's opening claim (user, 2026-12-01): "It separates language semantics from implementation strategies,
		allowing projects to configure how their code is compiled, executed, managed and optimized without changing what
		the code means" - check it holds: which settings change only how code is checked or built (safety mode, ownership
		strict / relaxed, build mode, loopLimit) and which change what a program does (overflowWrap, money rounding,
		numbers as conditions); "executed" and "compiler platform" while C is the only backend; keep the claim true -
		the design, or the wording
	[ ] R2.8 README's "what Fusion takes from each language" (user, 2026-12-01) - checked against Decisions.md as the
		languages are researched (R4, R9.5, R11.11), the user to advise on changes

#### R5 Script libraries: use cases and safety - for Task 60 (user, 2026-11-17) [ ] [index](#index)
	Nothing decided beyond D.155-D.157; findings saved in files/Research/Scripts/
	[ ] R5.1 The use cases, each looked at in detail: game mods and game scripts (how WoW, Roblox, Factorio, Garry's Mod
		do it); business rules that change often, without rebuilding the app; when a script is the wrong choice
	[ ] R5.2 How scripts get round a sandbox to steal or corrupt data - known escapes in Lua, JavaScript and game mods,
		and what stops each; what the developer's interfaces must never hand over
	[ ] R5.3 Limits: steps, memory, time; what happens to the program when a script hits one
	[ ] R5.4 Which Lua (Q.037, deferred until needed): Lua 5.4's C source as the basic choice for now; a developer
		installing their own Lua also acceptable; LuaJIT and Luau compared then

#### R6 Memory: Goose, arenas, Fil-C, where Rust is not memory safe (user, 2026-11-20) [ ] [index](#index)
	File: [files/Research/Memory/Points.md](Research/Memory/Points.md) - Claude's points from ChatGPT's Goose comparison (same folder),
	fil-c.org and the user's notes; each marked have / take / discuss / skip
	[ ] R6.1 What an arena is: allocating and freeing, the speed against the heap, when it fits (section 1) - with MEM.009 and R4.3 (an arena per service)
	[ ] R6.2 Goose G1-G11 (section 2) - to take: a `--check` command (G7); TinyCC for script mode (G6, Task 58.2) - links (user):
		https://bellard.org/tcc/, https://github.com/dakudaddy3390/TinyCC-builder, Goose's threads
		https://aardappel.github.io/goose/docs/reference.html#22-threads (also R3); ChatGPT's Goose against Rust:
		[files/Research/Memory/GooseVsRust.md](Research/Memory/GooseVsRust.md) (its FSMA part goes to R11)
	[ ] R6.3 Fil-C F1-F4 (section 3) - a memory-safe C compiler: a second safety net for the generated C and for C libraries (Task 60, 39)
	[ ] R6.4 Rust's gaps R1-R7 (section 4) - check the list of Rust CVEs in safe code and what each means for Fusion's checker
	[ ] R6.5 Zig's allocators (section 5, R4 C1 / Z5) - where an arena is chosen: per function, service or request

#### R7 Ways a program is written and run: AOT, script, VM, REPL, notebook, live programming (user, 2026-11-20) [ ] [index](#index)
	File: [files/Research/ExecutionModels/fusion_programming_execution_models.md](Research/ExecutionModels/fusion_programming_execution_models.md) (ChatGPT)
	[ ] R7.1 The models (1-4, 6): compiled ahead (Fusion today), script (Task 58), VM / JIT (SET.013), batch, REPL - which Fusion wants
	[ ] R7.2 A notebook `.fusionnb`: code cells, notes and results in one file, the state kept between cells (5, 6A)
	[ ] R7.3 A REPL on the same compiler and checker (6C) - with Task 60.7 (the Fusion interpreter)
	[ ] R7.4 Live programming and hot reload of a service: replace it at a safe point, or start a new one and send new
		requests to it while the old one finishes (5B, 7 - Smalltalk) - with Task 42 and 58.5
	[ ] R7.5 The four layers: interfaces (IDE, notebook, REPL, CLI) / compiler services / execution engine / run time (6) -
		check against Task 40 (IR) and Task 60.8 (the compiler as a library)
	[ ] R7.6 The other models (3): event-driven, reactive, actor, dataflow, graph, declarative, serverless, distributed, GPU - which Fusion libraries cover

#### R8 Libraries: the fusionlib list, and SourceControl / WorkTracking / Governance (user, 2026-11-20) [ ] [index](#index)
	Files: [files/Research/Libraries/FusionLibraries.md](Research/Libraries/FusionLibraries.md) (the 21 planned modules, gathered from spec 180-183)
	and [files/Research/Libraries/NewLibrarys.md](Research/Libraries/NewLibrarys.md) (three proposed libraries, version 3)
	[ ] R8.1 The list against the decisions: `Fusion.Lang` loads the `Lang.<language>.Fusion` modules (D.158 - no clash);
		`Fusion.Reflection`'s "dynamic code execution" against the script libraries (Task 60, D.155); the numbering - "(22) fusionlib.IDE" and the three new ones
	[ ] R8.2 Two modes, a project setting: Standard (links optional) and Controlled (every change linked to a ticket and a rule) (2)
	[ ] R8.3 What others do: OpenFastTrace, StrictDoc, DO-178C, ReqToCode, SPARK, Jira, Cedar / OPA, DMN (3) - and the audit evidence asked for (SOX, ISO 27001, SOC 2)
	[ ] R8.4 `Fusion.SourceControl`: a provider contract (Git first), Fusion-aware diffs, Fusion's own link record (5)
	[ ] R8.5 `Fusion.WorkTracking`: ticket references in the source, resolved by the IDE (6)
	[ ] R8.6 `Fusion.Governance`: rules, laws, compliance as versioned data; suspect and orphan code; the audit trail (7)
	[ ] R8.7 Locked, signed policy profiles; development-time vs run-time permissions (8); the project checklist (9)
	[ ] R8.8 How a link is written: a comment tag, an annotation, or a side file (10); `Fusion.Rules` and `Fusion.Events` (11)
	[ ] R8.9 The incidents since 2020 and the requirements SEC-01 to SEC-13 (15) - e.g. SEC-01, a secret written in the source a compile error
	[ ] R8.10 Its own open questions (12, 15.6) and investigation tasks 1-13 (14)

#### R9 Pitfalls and pain points of other languages - for newcomers and for experienced users (user, 2026-11-21) [ ] [index](#index)
	Findings go into files/Research/Pitfalls/; builds on files/Programming Languages Pain points.md (why each language was made)
	and Research R4 (Rust, Zig). Goal: Fusion easy for newcomers and still right for experienced users
	[ ] R9.1 Newcomers, per language: setting up, first errors, null, confusing syntax (Symbols.md), error messages, tools
	[ ] R9.2 Experienced users, per language: async, generics, build systems, upgrades between versions, hidden performance traps
	[ ] R9.3 Async across languages: one "colour" of function infecting the rest, a forgotten `await`, blocking the event loop
		(JavaScript, Python), sync-over-async deadlocks (C#), `Pin` / `Send` (Rust), leaked goroutines (Go) - against Concurrency.md 11-14 and D.127
	[ ] R9.4 For each pitfall: does Fusion avoid it, a rule or a setting - fed into Task 59, Symbols.md and the courses (L15.2)
	[ ] R9.5 Four less common languages (user, 2026-12-01 - files/Research/Languages/Four_uncommon_languages.md): Gleam
		(Erlang VM and JavaScript), Onyx (WebAssembly, data-oriented), Lobster (Python-like, compile-time memory
		management - by Goose's designer), Mojo (Python syntax, C speed, AI) - what each does that Fusion could learn from
	[ ] R9.6 Three languages for 2030 (a YouTuber's view - files/Research/Languages/Three_languages_2030.md):
		JavaScript, Go, Rust; Java, Python, C++ stay. Go's easy cloud services and Rust's safe systems are what Fusion's
		services and ownership combine - an argument for README. A viewer's comment: AI may write code humans don't read
		- Fusion's answer: code stays readable for review ("never trust code"), and good for AI agents (L2.1's errors)
	[ ] R9.7 The 5 Levels of C++ (user, 2026-12-12 - files/Research/Languages/Five_levels_of_Cpp.md): why Fusion must be
		simple to use - C++ grew features on old ones (templates, SFINAE, forwarding references, remove_if that removes
		nothing until erase); even experts can't be sure a vector is right. For each: Fusion's simpler way (comptime as
		plain code - D.237; method names that say what they do; List / Map built in and checked) - for README and courses
	[ ] R9.8 Learn C before it's too late (user, 2026-12-12 - files/Research/Strings/Learn_C_before_too_late.md): memory
		as numbered boxes, pointers, the OS and system calls; a C string ends at a zero and knows no length - Heartbleed.
		Fusion: close to the hardware, a string a struct knowing its size and encoding (D.293, D.294), every index
		checked; a huge text split into pieces (71.5); C the meeting point of languages (L-interop) - for the courses
	[DONE] R9.9 A string's size and limits in other languages (user, 2026-12-12 - for Q.167, 71.1d -
		files/Research/Strings/String_size_and_limits.md): bytes / code points / graphemes; name the unit (Swift, Oracle)
	[DONE] R9.10 The Core language (Task 53 - files/Research/Languages/Core_lang.md): its principles beside Fusion's -
		every symbol's roles in a table (D.318, 53.3), versions after full self-hosting (D.319), a library's version (39.7); the name (D.317)
	[DONE] R9.11 ChatGPT's notes on features, domains and DSLs (Task 55 - files/Research/Languages/ChatGPT_features_and_domains.md): each idea built,
		decided, scheduled, a question or discarded - Q.172-Q.177 (contracts, domain profiles, --settings, units of
		measure, a requirements toolchain, DSLs) - answered: D.320-D.325
	[ ] R9.12 Languages for what the main ones don't show (Task 55): Dafny / SPARK / Rattle (proof - R21), Chapel (parallel), Eiffel
		(contracts), D, Odin (data-oriented), Smalltalk (messages), APL / J (arrays), Prolog (logic)
	[ ] R9.13 Code Archaeology's encyclopedia of programming languages, by status (the user, 2026-12-13 -
		https://codearchaeology.dev/languages/encyclopedia/#by_status): a list to look through later for languages to study

#### R10 Money and decimals: COBOL and other languages - for Task 47 (47.2, 47.6) (user, 2026-11-23) [ ] [index](#index)
	Findings: [files/Research/Money/Money.md](Research/Money/Money.md) (2026-11-24) - the preference holds; new: the steps
	in between in 128 bits (Q.051), rates kept exact (Q.052); Q.047 / Q.048 supported - waiting for the user's answers.
	Money handled accurately, as COBOL does (user) - the research comes before any money code and settles Q.047 (the literal form) and Q.048 (the default rounding). The preference (user,
	2026-11-23): money stays a long (D.021) - the long just holds a value, the Currency module (43.3) gives it its
	meaning (places, steps, symbol); a decimal type is the backup, in case the research shows a long falls short
	[DONE 2026-11-24] R10.1 COBOL: PIC 9(n)V99 fixed-point fields, packed decimal (COMP-3), how arithmetic keeps its scale, the
		ROUNDED clause and its modes, ON SIZE ERROR (overflow), intermediate precision - why banks still trust it
	[DONE 2026-11-24] R10.2 Other languages: C# decimal (128-bit), Java BigDecimal (RoundingMode, MathContext), Python decimal
		(contexts, ROUND_HALF_EVEN), SQL DECIMAL(p, s) / NUMERIC and SQL Server's MONEY (its known flaws), PL/I fixed
		decimal, Ada fixed-point and decimal types, IEEE 754-2008 decimal64 / decimal128, Rust / Go decimal libraries,
		JavaScript (none built in) - what each gets right and wrong
	[DONE 2026-11-24] R10.3 Money in practice: minor units against a decimal type, each currency's places (ISO 4217), rounding rules
		by country and by use (banker's or half-up, tax, interest), splitting an amount (Fowler's Money pattern - where
		the remainder goes), the order of steps, the range needed (a long or 128 bits), exchange rates (more places
		than money - not money)
	[ ] R10.4 (written - Money.md section 4; waits for the answers to Q.047, Q.048, Q.051, Q.052) For Fusion: check the preference - money a long of minor units (D.021), its meaning from the Currency
		module - against what COBOL and the others show; where a long falls short (range, more places, rates), the
		decimal backup (`decimal(p, s)`, TYP.015); the literal and printed form (Q.047 - A for now), the default
		rounding (Q.048 - halfEven for now), money and decimal ranges (47.6) - each a decision for the user

#### R11 FSMA - the Fusion Structured Memory Architecture - after R10 (user, 2026-11-24) [ ] [index](#index)
	File: [files/Research/Memory/FSMA/FSMA.md](Research/Memory/FSMA/FSMA.md) - the abstract of every rule and setting (proposals); the
	primers, Gemini's review and the five images in the same folder (v2 Complex the main image). The heap becomes Data Stacks with a
	purpose; the compiler creates and manages them; ownership stays first (D.013). The full form of MEM.009; ends in decisions, then a task
	[ ] R11.1 The kinds: Single (two forms), Mixed (a grid, reused slots), Scoped frame (Gemini, as needed), General, StringPool, NamePool - how each allocates and is released
	[ ] R11.2 The rules A1-A11 (FSMA.md section 3): one owner per stack, outlives, promotion, service-owned stacks, generation handles, GC apart
	[ ] R11.3 The memory profiles FULL / STATIC / REGISTER-ONLY - with Task 41 (HIDL) and `[stdlib] layer`
	[ ] R11.4 The `[memory]` settings (FSMA.md section 5) - names, defaults, each a decision
	[ ] R11.5 Gemini's v3 checked point by point (taken, as needed, not taken - FSMA.md section 6)
	[ ] R11.6 Prior work: Goose's data stacks, Zig's allocators, Rust arenas, Erlang's per-process heaps, mimalloc - with R6 and R4.3;
		Vale (https://vale.dev/guide/introduction - generational references and regions: FSMA's A8, a check made free
		inside a region that can't change)
	[ ] R11.8 Memory tiers by machine (Gemini - files/Research/Memory/FSMA/MemoryTiers_Gemini.md): the languages by how
		they treat the heap, five practices, low / standard / high memory (page sizes, warm pages, the string pool's cap,
		huge pages) and `[memory.machine.min|standard|high]` settings beside Service.md's `[concurrency.machine.*]`; it
		uses `<Scoped>` in place of `<Mixed>` - Scoped is added as needed, beside Mixed (Rule 3c)
	[ ] R11.9 Data structures (ChatGPT - FSMA/DataStructures/, user 2026-11-27): the guide's sections 1-7 (arrays to
		concurrent queues, and which languages have each) against Fusion's collections; section 8's twelve Data Stack
		kinds - Single, Mixed, General, Grid, Temporal, Versioned, Shared, Stream, Indexed, Transactional, Spatial,
		Compressed - and the v4 picture (fusion_structured_memory_architecture_v4.svg). The user's notes: a Data Stack
		is configurable, so it can be any of the new kinds; a developer may make one by hand, not only the compiler:
		`DataStack<Customer> customers { layout: contiguous, allocation: dynamic, growth: automatic, reclamation:
		automatic }`
	[DONE 2026-11-27] R11.10 files/Fusion Structured Memory Architecture.md (user, 2026-11-27) - written; a new SVG of
		the new kinds still to make (v4 shows them): FSMA as a whole - before, now and the
		new kinds - explained for readers, with its pictures (v2 Complex, v4); perhaps a new SVG of the new kinds
	[ ] R11.11 Goose explained (user, 2026-12-01 - FSMA/Goose_explained.md): data stacks and bump allocation; at most one
		growable object per stack, on top; relative offsets instead of pointers - data written to a file or the network as
		it is, checked when read; per-thread memory and copying queues; where it fits badly (long-lived, random, shared data)
		Goose vs Rust vs C++ (a video, 2026-12-08 - FSMA/Goose_vs_Rust_vs_Cpp.md): an order in 29 bytes and no
		allocation (C++ 160, Rust 153 and four); enum values stored at their real size; its own 16 benchmarks - 1.12x
		safe Rust, 3.3x everyday C++, no gain on flat number arrays, 0.82x Rust on an interpreter - not checked by
		others, cleanup counted; its limits: recursion can't grow data, some arrays not indexable, no escaping closures
		or function pointers, the whole program compiled together - each one for Fusion to avoid or to accept
	[ ] R11.16 A truth table of every data structure (user, 2026-12-08): every kind of data structure the languages of
		the last 20 years have - from simple arrays to how complex graphs are stored in RAM - one row each: its
		layout, how it is reached, grows and is freed, which languages have it; then a Data Stack configuration
		designed for each. The brief: FSMA/DataStructures/FSMA_Data_Structure_Research.md (ChatGPT, Rule 3c) - its
		fields (section 6.1), a first catalogue (7), AoS / SoA, the settings a Data Stack could take (9), handles and
		offsets (10), benchmarks (11), 35 questions (12), an order to research in (14 - arrays first, concurrent
		allocation last), a machine-readable catalogue (13.1). Its main point agrees with R11.9: the Data Stack kinds
		are examples - settings decide what a Data Stack does, not one fixed kind per structure. Also: B-Tree slides
		for the user (DataStructures/B-Trees_slides.pdf - git-ignored, the link in Credits.md)
	[ ] R11.17 Footprint (R4.7, G1): Goose reserves about 24.5 GiB of virtual memory, its resident memory isn't given back
		after a stack is reset, and it scales less well across workers - FSMA's Data Stacks keep each in check (measured)
	[ ] R11.18 Compact layouts (R4.7, G7): each enum variant stored at its own size; 1- to 4-byte relative references;
		a Data Stack saved and loaded with no copying
	[ ] R11.12 A special Data Stack for graph objects and hash tables (user, 2026-12-01) - what doesn't fit a normal data
		stack (objects linked every way, entries added and removed at random): its own kind, how it frees, how it grows
	[ ] R11.13 Data Stack<Transactional> (user, 2026-12-01 - the v4 picture): a Data Stack for transactional data - the
		rollback journal / undo log, a snapshot published at once on commit, a clean rollback on a conflict or an
		abort; all-or-nothing across several objects. With 42.29 / 42.43 (the `transaction` keyword) - the storage and
		the language designed together; the rough draft: files/Research/Services/Transactions.md
	[ ] R11.14 Research papers (user, 2026-12-06 - files/Research/Memory/FSMA/Papers/: a reading list of ten, two in full):
		When Lifetimes Liberate (OOPSLA 2026, in full) - three allocation modes: non-lexical (as a move), lexically
			bounded (as a scoped Data Stack) and coallocation into shadow arenas (as a Data Stack freed at once);
			reachability types - what a value can reach, cyclic structures (R11.12); files and sockets as resources
		Spegion (ECOOP 2025, in full) - regions the compiler works out, not written by the developer; non-lexical; split
			into sub-regions; sized allocations - a region never over-filled (FSMA's slabs, Task 71's string sizes);
			an effect system instead of Rust-like linear types
		Project Verona (OOPSLA 2024, PLDI 2025) - isolated regions, each its own strategy, one region changed at a time
			- services owning Data Stacks (R11.2, Task 42); OCaml modes (ICFP 2024) - the compiler choosing stack, heap
			or in place; serialized heaps (ISMM 2024) - as Goose's relative offsets (R11.11); Bosque (ISMM 2026) -
			predictable pauses; regions with generational GC (2021) - FSMA's opt-in @gc beside Data Stacks; GPU memory
			(two papers) - a separate target; huge-page reclamation (ISMM 2025) - the OS side (R14.3)
		For each: what FSMA takes, a rule or a setting (R11.2, R11.4); the papers' order in Reading_List.md section 4
	[ ] R11.15 Decided in Task 59 (D.251, D.252, D.254): consts in a const Data Stack on the heap, a very large one in a
		Data Stack for very large objects - never on the stack (debug and release the same); small strings not
		referenced elsewhere may stay on the stack, large strings and Lists in their own Data Stacks; the compiler
		chooses a Data Stack, a developer may choose and set one up; arenas come with FSMA; the stack kept minimal
	[ ] R11.19 One record, many layouts (user, 2026-12-15 - FSMA/DataStructures/Fusion_FSMA_Unified_Particle_Storage_AoS_SoA_AoSoA.md,
		ChatGPT; files/Research/Paradigms/Review.md section 4): a struct's fields stored as rows in one allocation (the
		user's 4 x 1000 - single-allocation SoA), so `p[i].x` is one indexed load (no copy) and SIMD runs along a row;
		AoS and blocked AoSoA the other layouts; any struct, not only particles
		[ ] R11.19a The code using the data reads the same in every layout; the default the compiler's, a project or the
			object itself may fix the physical layout on purpose (as `setStorage`, D.147) - for high-performance code
		[ ] R11.19b A DOD example with today's Fusion first: an array of structs and a struct of arrays, the C looked at -
			does GCC vectorise the row loop? No new syntax
		[ ] R11.19c Alignment, growth (a new allocation and a copy - never free), the last part-block of AoSoA, views
			that cannot outlive the Data Stack; the file's ten benchmarks (section 10) - with L16.0, L16.7
	[ ] R11.20 The primary stack is one Data Stack kind, `<Call>` (user, 2026-12-28 - FSMA.md section 2, D.405, R26): small
		values there, larger ones on the heap; FSMA makes more call stacks when needed - a thread's or service worker's own,
		a fresh one for deep recursion (R26.1), a small fixed one for a hot-path service; 35.16 the first step, the rest
		with Task 42
	[ ] R11.7 The decisions for the user, then a task (with Task 38 / 42); measured against today's counting (L16.0)

#### R12 From source to machine code: the pipeline, IR, ABI and x86-64 - for Tasks 40 and 41 (user, 2026-11-26) [ ] [index](#index)
	Gemini's notes, in files/Research/Compiler/ - partly to explain the steps to the user; reviews with a limited view (Rule 3c)
	[ ] R12.1 How C compiles to assembly (how_c_compiles_to_assembly.md): preprocessing, the frontend (tokens, AST,
		checks), the middle-end (IR and its optimisation passes), the backend (instruction selection, register
		allocation, the calling convention, scheduling); a walk-through to x86-64 - against Fusion's own stages
		(lexer, parser, semantic, C) and Task 40's IR layer
	[ ] R12.2 A HIDL compiler (hidl_compiler_architecture_ast_ir_abi_x86_64_codegen.md): a HIDL AST, an LLVM-style
		hardware IR, the ABI as a first-class contract (System V AMD64), x86-64 output, a MicrowaveController end to end,
		and how it fits Fusion - for Task 41 (HIDL) and Task 40 (IR); what to take, what is Gemini's guess
	[ ] R12.3 Mini-C (user, 2026-12-01 - files/Research/Compiler/MiniC/, ChatGPT; its links restored): a small C-like
		language with fixed sizes, automatic cleanup, one owner, no semicolons - nearly all of it in Fusion already;
		what is left to take. Compiler libraries: re2c / Lemon / Bison not for Fusion (a hand-written lexer and parser,
		and the self-hosted compiler is in Fusion); QBE and LLVM for Task 40
	[ ] R12.4 TinyCC (user: interesting) - https://bellard.org/tcc/ : a very small, fast C compiler with its own assembler
		and linker; as Goose ships a small C compiler, Fusion could carry one - a program built where GCC isn't
		installed, a fast build for scripts (Task 58) and tests (L2.5); its licence (LGPL) checked first
	[ ] R12.5 Small compilers to study for the self-hosted compiler and the C backend: chibicc (the clearest), cproc
		(a front end on the QBE backend), 8cc, lacc, jcc - links in MiniC_Summary.md; and QBE as a smaller backend than
		LLVM for Task 40
	[ ] R12.6 A Compiler-Explorer-style view (user, 2026-12-05 - files/Research/Tools/Seven_free_tools.md): Compiler
		Explorer (godbolt.org) shows code beside the instructions it compiles to; for Fusion: Fusion -> C -> assembly side
		by side - soon a `--asm` option keeping GCC's assembly (gcc -S) next to the .c (for the tutorial and L16.0);
		after 1.0, Fusion added to Compiler Explorer itself. The video's other tools as ideas: TL;DR pages (with L2.3's
		console), an Exercism track, a Jupyter kernel (R7.3), Learn Git Branching's draw-as-you-type style (the site),
		Ollama's warning - a local AI server left open to the internet (R13)

<a id="research-13"></a>
#### R13 Security beyond memory safety (user, 2026-12-01) [ ] [index](#index)
	files/Research/Security/Fusion_security_architecture.md (ChatGPT; reviews with a limited view - Rule 3c). Memory safety
	is about 70% of security holes (Microsoft, 2019); the rest: authentication, permissions, injection, crypto, input,
	logic, races, leaks, configuration, network, denial of service, the supply chain. Proper research later (user)
	[ ] R13.1 The six layers against Fusion: memory, concurrency, types (built or designed); access, execution,
		operations (not yet) - where each belongs: the compiler, the run-time, the library, the developer
	[ ] R13.2 Capability permissions (user, 2026-12-01) - what code may touch (files, a database, the network) and who may
		run it: control over who can do what in an app, for security-conscious companies and developers. Several forms,
		each supported - how a developer uses permissions is up to them, not Fusion:
		an annotation on a class, a function, or a piece of code inside a function
		a permission block: checks the permission is allowed before what follows may run
		(the annotation the user's own preference; the block for those who want it)
		With Task 39 (library trust, D.122) and Task 42 (services); checked by the compiler where it can, by the
		run-time otherwise - to research
	[ ] R13.3 Resource limits on a service (memory, a timeout, workers) - enforced by the run-time; with Task 42 and
		`[safety] loopLimit` (D.230)
	[ ] R13.4 The library's part: parameterised SQL the natural default, input checking, cryptography in fusionlib
		(never written by the developer) - with Task 43 / R8
	[ ] R13.5 Untrusted input in the types (ChatGPT, 2026-12-05 - files/Research/Security/VM_Docker_OS_security.md section
		6.1): `Input<String>` from outside and `Validated<String>` after checking - the compiler refuses an Input where
		trusted data is needed (a query, a command, a path); beside parameterised SQL, not instead of it
	[ ] R13.6 The compiler's security report and a release pipeline (same file, sections 4-7): `[PASS] ownership`,
		`[PASS] array bounds` ...; what tools catch - scanning the code (SAST), testing it running (DAST), checking the
		libraries (SCA), fuzzing, sanitizers - and which Fusion makes part of compiling; nothing released until they pass
		(check.py's leak check is a small version, for the compiler itself)
	[ ] R13.7 Crypto agility (user, 2026-12-07 - files/Research/Security/Post_quantum_crypto_agility.md, a video): the
		developer never writes crypto - fusionlib wraps vetted libraries (with R13.4); the algorithm a setting, not
		hard-coded, so ML-KEM can be swapped for HQC / FrodoKEM; hybrid key exchange (X25519 + ML-KEM) the default
		for TLS; a key or secret written in the source a compiler warning - keys from a vault (KMS / HSM / TPM);
		the crypto a program uses listed in the security report (R13.6)

#### R14 A Fusion OS - long-term idea (user, 2026-12-05) [ ] [index](#index)
	files/Research/Security/VM_Docker_OS_security.md (ChatGPT, a part of a longer chat on VMs and Docker; Rule 3c)
	[ ] R14.1 Small systems to study: FreeRTOS, Zephyr, Contiki-NG, TinyOS - most for microcontrollers, without the memory
		protection (MMU) needed to keep untrusted programs apart
	[ ] R14.2 Two ways: A - a tiny Fusion Runtime OS; B - a stripped-down Linux booting straight into Fusion (reusing
		drivers, scheduling, process isolation; it can host Docker) - B first (the file's advice)
	[ ] R14.3 Four layers kept apart: hardware, kernel, the Fusion runtime (services, Data Stacks, ownership),
		applications. FSMA's Data Stacks don't replace the OS's memory manager - the OS hands out pages, Fusion manages
		objects within them - so Fusion keeps one memory model on Linux, Windows or its own OS (with R11)
	[ ] R14.4 An OS's twenty systems and the order to build them (the file's sections 1-20) - for reference

#### R15 Partitioned Resource Management (PRM) - an optional advanced service capability, for Task 42 (user, 2026-12-10) [ ] [index](#index)
	files/Research/Services/Partitioned_Resource_Management.md (from another AI - Rule 3c: its syntax is illustrative, not Fusion's)
	Not a default: ordinary services stay simple; PRM only where profiling shows one resource is fought over
	[ ] R15.1 The idea: a central owner (a service) hands parts of one resource - an account's balance, stock, seats, a
		quota - to worker services, each spending its own part without touching the centre; the centre is asked only to
		hand out more, take back, or settle. Total = centre + the workers' parts + what was used
	[ ] R15.2 Against Fusion's services (Service.md, D.266's tiers 0-4): the centre and each worker are services; PRM a
		pattern, a library (fusionlib) or a service setting - decide which when Task 42 builds services
	[ ] R15.3 Allocation policies - fixed, dynamic (thresholds: top up, give back, refuse or queue at 0), hybrid - and
		their settings (initial, min, max, thresholds, lease, settle interval, priority, what happens when the centre
		has none); per pool or worker group, as settings with safe defaults
	[ ] R15.4 A large withdrawal beyond one worker's part: the centre reserves from workers under one operation id,
		commits or releases - a coordinated operation, with Transactions.md (42.29, 42.43)
	[ ] R15.5 Inside a worker: still one request at a time on its part (a service's queue already does this); atomics
		for simple counts
	[ ] R15.6 Failure: allocation records kept, operations idempotent (an id - D.262's request ids), a worker restored
		from records, not re-given its first part; leases and fencing so a stale worker can't spend a reclaimed part;
		reconciliation reports a difference, never overwrites it (no silent changes)
	[ ] R15.7 Money: exact types only - Fusion's `money` / `decimal` (Task 47), never a float; a ledger the history
	[ ] R15.8 The file's ten open questions (its section 15) and four phases (section 16) - settled when it is built
		(D.161); phase 1 first: one pool, fixed parts, one request at a time per worker, records, reconciliation

#### R16 A million tasks: memory per task, and Tokio - for Task 42 and R11 (user, 2026-12-10) [ ] [index](#index)
	files/Research/Services/Million_tasks_memory.md (a video on Piotr Kolaczkowski's benchmark: 1, 10k, 100k, 1M tasks
	each waiting 10 s - Rust threads, Tokio, async-std, Go, Java threads and virtual threads, C#, Node, Python, Elixir)
	Goal (CLAUDE.md): a million requests on one machine - small in memory, fast; this is the number to beat
	[ ] R16.1 The results: Tokio lowest at 1M; Go over 12x Tokio; OS threads stop at about 100k (system limits); a
		runtime's idle memory hides what each task costs - measure the cost per task, not the total
	[ ] R16.2 Why tasks are cheap or not: a task's own state plus its stack - a stackless task (a state machine, as
		Tokio's futures) costs little; a thread or goroutine keeps a stack. Fusion's service request and thread kinds
		(42.35) designed against this; where a task's memory comes from - an FSMA Data Stack for tasks (R11)
	[ ] R16.3 Study Tokio (https://tokio.rs/): its scheduler (work stealing, a few worker threads), tasks, timers,
		channels - with 42.36's baseline timings (Go, Tokio, .NET, Erlang, Java)
	[ ] R16.4 The same benchmark in Fusion once threads work: 10k / 100k / 1M tasks, memory and launch time - a test kept
		with the others; then the video's better test: long-lived connections sending messages (a chat over websockets) -
		memory, messages per second, what a loop over clients costs
	[ ] R16.5 The user's idea: a simple separate service that only processes hot-path data - a small, fixed job on its
		own worker, nothing else on it; against D.266's tier 4 (hot path, declared by the developer)
		What it means (user, 2026-12-10): a stripped-down program made for one performance-critical job, when the whole
		language isn't needed - built with only the parts it uses (a small run-time: no services, threads, stack
		traces or modules it doesn't use - most already left out when unused); the main program hands it the hot-path
		data. To decide: how it is declared (a project setting or a build profile), what it may use, how it talks to
		the main program

#### R17 DSLs - domain-specific languages: Fusion's own, `Lang.<language>.Fusion`, and a developer's (user, 2026-12-13) [ ] [index](#index)
	files/Research/Languages/DSL/DSL.md - for Task 72 (D.325); Fowler's guide in files/Research/Languages/ChatGPT_features_and_domains.md 55.3
	[DONE 2026-12-13 - DSL.md] R17.1 Fusion as a DSL: readable text turned into what the machine runs - what that view gives the compiler's design
	[DONE 2026-12-13 - DSL.md] R17.2 Internal DSLs in other languages: Kotlin builders, Ruby, Scala, F# computation expressions, C# LINQ, Lisp macros
	[DONE 2026-12-13 - DSL.md] R17.3 External DSLs and their tools: SQL, regular expressions, HCL, parser generators, language workbenches (lock-in)
	[DONE 2026-12-13 - DSL.md] R17.4 What `Lang.<language>.Fusion` (Task 49) needs: keywords, grammar, rules of another language read by Fusion
	[DONE 2026-12-13 - DSL.md] R17.5 A developer's own DSL on top of Fusion: what `money` and `decimal` show - types, sugar, checks for one domain
	[DONE 2026-12-13 - DSL.md, reviewed] R17.6 Speaking the customer's language (the user, 2026-12-13): domains and their sub-domains - financial,
		engineering, science, biology - their words, units, rules, standards; ChatGPT's answer to ChatGPT_domains_prompt.md:
		Fusion_DSL_Domain_Research_R17.6.md (26 sub-domains)
	[ ] R17.7 The Chemistry Development Kit (the user, 2026-12-13 - https://cdk.github.io/): a Java library for molecules,
		structures and chemical file formats - what a chemistry DSL package (72.9) needs: its words, its checked text
		(SMILES), its units

#### R18 The ecosystem around Fusion: tools, libraries, people, law (user, 2026-12-13) [ ] [index](#index)
	files/Research/Ecosystem/Ecosystem_review.md - Gemini's six layers (Rule 3c), each item against Fusion; most are
	scheduled already (Tasks 36, 39, 40, 43, 54, R7, R12, R13), these are new
	[ ] R18.1 A conformance test suite: programs with their expected output and errors, not tied to the Python compiler -
		the self-hosted compiler (Task 35) passes the same suite; examples/ and the SYNTAX_REFERENCE programs its start
	[ ] R18.2 A formatter (`fusion format`, one standard layout) and a linter (today's warnings plus style rules as settings)
	[ ] R18.3 A debugger through DAP (the Debug Adapter Protocol, as VS Code uses) - with 36.12; GDB on the C until then
	[ ] R18.4 A package registry: libraries published and found, with Task 39's trust rules and signed packages - after self-hosting
	[DONE 2026-12-13] R18.5 The licence: Apache-2.0 (the user) - LICENSE and NOTICE in the root, README's licence section
		(was an MIT text in README, no LICENSE file); the name's trademark at 1.0 (D.317)
	[ ] R18.6 Docs for AI assistants: a short structured description of Fusion (an llms.txt-style file, the reference
		sheets) so AI coding assistants write correct Fusion - with L2.1
	[ ] R18.7 Safety standards and SBOMs: what MISRA C, ISO 26262, DO-178C ask of a language and its compiler; a build's
		bill of materials - for Precepts (54.3) and R13; long-term

#### R19 OOP, ECS and DOD - all three ways in Fusion (user, 2026-12-15) [ ] [index](#index)
	files/Research/Paradigms/ - ChatGPT's chat (OOP_vs_ECS_vs_DOD.md) and research brief (Fusion_OOP_ECS_DOD_Research.md,
	Rule 3c), Claude's review (Review.md): three layers, not rival modes - OOP models the program, ECS many changing
	entities, DOD how data sits in memory
	[DONE 2026-12-15 - Review.md section 2] R19.1 OOP mapped against Fusion: classes, interfaces, inheritance,
		properties, events, composition, value / reference, ownership - all built; nothing new needed
	[ ] R19.2 DOD: the layouts are R11.19 (one record, many layouts); bulk loops and SIMD with L16.7
	[ ] R19.3 ECS as a library first, no keywords (the brief's phase 3): entities with a generation, components
		added / got / removed, a query, systems run in order on one thread; sparse pools first, archetypes compared
		(phase 4); written with builder blocks (72.2) and a game package's notations (72.3) - Review.md section 3
	[ ] R19.4 ECS and ownership: a component borrowed only inside its system, never past a structural change;
		changes during a query deferred (a command buffer); components that own resources freed with the entity
	[ ] R19.5 Systems on services - in parallel only where reads and writes don't overlap (Task 42)
	[ ] R19.6 Benchmarks: the same work as OOP, ECS and plain arrays (the brief's section 11) - with L16.0
	[ ] R19.7 The brief's 14 open decisions (section 14) - settled when ECS is built (D.161); a keyword only if the
		library proves not enough
	[ ] R19.8 Reading: The Essence of Entity Component System (Tasnim, Zhao - SAC '26); EnTT, Flecs, Bevy ECS,
		Unity Entities; Data Locality (Game Programming Patterns); Mike Acton's Data-Oriented Design

#### R20 Hardware: how chips are made, HDLs and Tiny Tapeout - for Task 41 (user, 2026-12-20) [ ] [index](#index)
	Files: [files/Research/Hardware/TinyTapeout.md](Research/Hardware/TinyTapeout.md) (Tiny Tapeout and its HDL guides -
	notes, the steps from Verilog to silicon, ideas for HIDL), [Review.md](Research/Hardware/Review.md) (the user's
	Linear Distributed Processor Module proposal and Gemini's picture beside it - an upright, spread-out CPU)
	[ ] R20.1 The learning path for the user (TinyTapeout.md section 5): gates and flops, Verilog (HDLBits), a CPU in
		Ripes, the OSS CAD Suite, a Tiny Tapeout template, a small design of our own
	[ ] R20.2 The HDL ideas for HIDL (section 4): a fixed port block (Maia's DUT, 41.10), widths in the type, reset
		before use, unused logic warned about, synthesis warnings as errors, cocotb-style tests
	[ ] R20.3 Languages that generate Verilog - Chisel (Scala), Amaranth (Python), SpinalHDL, Clash (Haskell): how
		each describes hardware and what HIDL would take (as Fusion to C, HIDL to Verilog)
	[ ] R20.4 Whether HIDL ever describes the hardware itself (an HDL), or only the hardware a program talks to (41.1)
		- a Q when Task 41 starts (D.161)
	[ ] R20.5 The LDPM proposal as a sample: its two-worker prototype (coordinator, workers, a bus, shared memory -
		its section 16) described and simulated, once HIDL can; its coordinator and workers mapped to services (Task 42)
	[ ] R20.6 Fusion on custom hardware (user, 2026-12-20 - TinyTapeout.md section 6): the chip, the board and the
		software as three layers; a processor's instruction set, registers and memory map described in HIDL; a backend
		for it from the IR (40.1) - RISC-V with custom instructions first (GCC already targets it), a wholly new
		instruction set later; a tiny CPU on a Tiny Tapeout tile as the first target
	[ ] R20.7 HIDL describes instruction sets (user, 2026-12-24 - 41.14):
		[files/Research/Hardware/HIDL_Instruction_Sets.md](Research/Hardware/HIDL_Instruction_Sets.md) - three levels (the
		instruction set, a chip model's timing, configurable operations), what a description holds, a Tiny8 sketch; the
		formats compared when Task 41 starts (TableGen, GCC's machine descriptions, Sail, riscv-opcodes, Intel XED)
	[ ] R20.8 Custom instructions through the C backend: a HIDL instruction becomes a function whose C body is the GNU
		assembler's `.insn` - no GCC change (HIDL_Instruction_Sets.md section 5, stage 1)
	[ ] R20.9 The Configurable Execution Architecture proposal (user, 2026-12-24 - research only, not implementation now):
		a hybrid CPU, configure once and run many times (O / X) - [Review.md](Research/Hardware/Review.md) second part;
		Intel's manuals kept for the user, not in git (`Intel_SDM/`, their terms in HIDL_Instruction_Sets.md section 7)

#### R21 Rattle - Anthropic's verified systems language (user, 2026-12-20) [ ] [index](#index)
	File: [files/Research/Languages/Rattle/Review.md](Research/Languages/Rattle/Review.md) - Claude's review of
	github.com/anthropics/rattle (released 2026-12-17, Apache-2.0, a research preview): Rust-like, contracts and proofs
	in AnTT, a verified backend down to an x86 model; what Fusion can take (its section 6) and what not
	[ ] R21.1 Contracts (D.320, L5.11): short marks (`total`, never fails), `old` / `new` for a changed value, a check
		the compiler proves left out of the build - contracts kept in Fusion itself, not a second language
	[ ] R21.2 Deadlock freedom by lock levels - each lock a level, the order checked while compiling, where
		`[concurrency] locks = true` (D.125, Task 42)
	[ ] R21.3 A dialect as a record of settings, the passes reading only the settings - the pattern for Precepts (Task 54)
	[ ] R21.4 A threat model for Fusion - what it guarantees, trusts and leaves open (with R13.6)
	[ ] R21.5 A byte-for-byte self-build - the Fusion-written compiler built twice, the two identical (Task 35)
	[ ] R21.6 The x86 model as the shape of a processor description - for HIDL's custom processors (R20.6, 41.13)
	[ ] R21.7 Values that must be used exactly once (a file to close, a transaction to commit) - an option, not the
		default (Task 48, D.120)
	[ ] R21.8 Named implementations - one type, an interface done two ways (`impl Ord for Point as ByX`)

#### R22 The console, packages and swappable toolchains - better than C++'s and Cargo's (user, 2026-12-24) [ ] [index](#index)
	File: [files/Research/Ecosystem/Tooling_review.md](Research/Ecosystem/Tooling_review.md) - the video "The President of
	the C++ Alliance Just Chose Rust. Not for Safety." (Cpp_Alliance_chose_Rust.md) and ChatGPT's proposal beside it
	(Rule 3c); how Fusion's console does better (section 5); after self-hosting, with L2.3 and Task 39
	[ ] R22.1 The console's parts behind contracts - builder, package manager, tester, formatter each an interface, the
		default built in, another chosen in settings
	[ ] R22.2 Build profiles - development, validation, release, embedded - as settings files (Precepts, Task 54); the
		checks that always run, whatever the profile
	[ ] R22.3 Package forms: Fusion source by default; prebuilt C parts per target, source as the fallback; the
		dependency list always visible; artefacts stored once, by their hash
	[ ] R22.4 The lock file: exact versions and hashes, written on the first build, a changed hash a hard error;
		signatures and provenance from the standards (Sigstore, TUF, in-toto, SLSA) - with 39.5
	[ ] R22.5 No code run while building a package (or only sandboxed - 39.4); its permissions checked by the compiler
		(R13.2, 39.1) - so a taken-over package can't reach what it was never allowed
	[ ] R22.6 The video's test measured in Fusion: an empty project to the answer, each step timed apart
	[ ] R22.7 The proposal's research documents (its section 16, A-H) - each when its part is built (D.161)

#### R23 A GUI framework - for later, research only (user, 2026-12-24) [ ] [index](#index)
	File: [files/Research/GUI/Review.md](Research/GUI/Review.md) - ChatGPT's proposal (Rule 3c) and the layers picture
	(Fusion_Layers.svg); after services (Task 42), files and networking (Task 43) and extern (60.1)
	[ ] R23.1 HTML / CSS by default; a code-built interface with builder blocks (72.2) as an option, both making the same
		page (the user)
	[ ] R23.2 The window and web view through C (WebView2, WebKitGTK, WKWebView and small C libraries over them) compared
		with Tauri / Electron - size, start time, differences between systems
	[ ] R23.3 The bridge: a page calls a Fusion service, off the screen's thread, only the visible data sent back
	[ ] R23.4 The first proof: a log viewer for a file of several GB - searched in a service, shown in a virtual list
	[ ] R23.5 The libraries in layers: four Layer 1 libraries (GUI, Data, Media, Platform), split only when needed;
		Layer 2 kits after
	[ ] R23.6 The proposal's 15 open questions (its section 17) - settled when built (D.161)

#### R24 AI that can act: capability, judgement, restraint (user, 2026-12-24) [ ] [index](#index)
	File: [files/Research/AI/Review.md](Research/AI/Review.md) - six principles ("capability isn't permission") against
	Fusion; for fusionlib.AI (39.6) and Fusion's tools for AI agents (L2.1, R18.6)
	[ ] R24.1 An agent's permissions as capabilities (R13.2) - checked while compiling, least privilege by default
	[ ] R24.2 Irreversible actions marked in a function's signature, called only with a confirmation step - an idea, a Q
		when the library is built
	[ ] R24.3 Tests for agents: side effects, overreach, attempts to get round a limit - not only "was the task done"

#### R25 An error taxonomy and testing specification (user, 2026-12-27) [POSTPONED - after the HP list] [index](#index)
	File: [files/Research/Testing/Fusion_Error_Taxonomy_and_Testing_Specification.md](Research/Testing/Fusion_Error_Taxonomy_and_Testing_Specification.md) -
	a draft: error kinds by area (SYN, TYP, MEM, CON, SEC ...), severities, mutation and property-based testing, Python / C /
	Fusion test roles, differential testing, a test-case file format, the dimensions every feature is tested on, release gates
	[ ] R25.1 Review it against Fusion's own design and tests (Rule 3c if another AI wrote it) - what we have, what is new,
		what to schedule; its area codes against Decisions.md's


#### R26 The stack and large values - how other languages do it (2026-12-28, for Q.255) [index](#index)
	File: [files/Research/Memory/Stack_and_enum_layout.md](Research/Memory/Stack_and_enum_layout.md) - each system's stack, how
	GCC, Clang, rustc and Roslyn survive deep recursion, where Rust, Swift, Zig, C++, OCaml and Java keep a value with several shapes
	[ ] R26.1 Carrying on on a fresh stack when it runs low (Clang's runWithSufficientStackSpace, rustc's stacker) - after 35.16,
		with the self-hosted compiler's needs measured


#### R27 Watching a program - how other languages, game engines and servers do it (2026-12-29, for the Dev Admin) [index](#index)
	File: [files/spec/171-DevAdmin.md](spec/171-DevAdmin.md) section 14 - Java, .NET, Go, Rust, Python, Node, Erlang, C / C++,
	Zig, Swift; Unity, Unreal Insights, Godot, Tracy, Remotery, the GPU tools; OpenTelemetry, Prometheus, Perfetto, eBPF
	[DONE 2026-12-29 - D.412] R27.1 What the Dev Admin takes from it - Q.261 A (a Perfetto trace export, OTLP / Prometheus, bounded buffers and its own
		footprint, a run's record kept and reopened)

#### R28 Checks at compile time and at run time - prove or check (the user, 2026-12-30) [index](#index)
	File: [files/Research/Checks/Runtime_monitors.md](Research/Checks/Runtime_monitors.md) - the difference, Ada / SPARK, Rust,
	Dafny, the sanitizers, JDK Flight Recorder, rr; the design and its truth table - built as L18 (D.415)
---

<a id="hp"></a>
## HP High Priority List [index](#index)

#### HP High Priority - before every other task (the user, 2026-12-25) [ ] [index](#index)
	Information that changes the plans, a major error, or a design issue to work out - it goes before every other task
	- Each item small and specific; one needing far more work goes under its task (a number of its own there), and the HP
		line names it
	- Close as many as possible, as soon as possible; the list stays even when empty; a finished item is removed
		at once (its detail to `task/featuresArchive.md`); work postponed for later goes under its own task, not here
	To do, top first (the user, 2026-12-30 - short names; a finished one removed at once):
	Self-host
		[ ] List B (35.1)
			[ ] Classes
			[ ] Try / catch
			[ ] Null
			[ ] Smaller syntax
			[ ] Interfaces, generics
			[ ] Library
			[ ] Decimal, money
			[ ] Notations
			[ ] Services
			[ ] Settings
			[ ] Checks
	Language
		[ ] Extern C (FUN.011)
		[ ] Weak<T> (38.3)
	Tools
		[ ] Console (R22)
			[ ] new, run, build, test, check
	DSL
		[ ] Checked text (72.4)
		[ ] Grammar modules (72.5)
	Runtime
		[ ] GC (38.10)

---

<a id="phase-2"></a>
## Phase 2 - growing the language, then a fully independent compiler [index](#index)

<a id="task-71"></a>
#### 71 String settings - the postponed parts (71.1-71.4, 71.7 done 2026-12-12: task/featuresArchive.md) [POSTPONED] [index](#index)
	No new words: a string's settings are properties on it (D.285-D.296, Q.149-Q.161 answered). Input:
	files/Research/Strings/Google_string_types.md (Google AI - input, not decisions)
	[POSTPONED - needs STR.010 and FSMA (R11)] 71.5 A text longer than an int holds (2 GB) kept as pieces - one string to the
		developer (D.293)
	[POSTPONED - after 71.1-71.4] 71.6 Extending string itself - a string as a struct a developer builds on (D.293)
	[ ] 71.T The tutorial updated - every feature of this task added, changed or fixed shown in Learn (user, 2026-12-14)

<a id="task-29"></a>
#### 29 Strings - the postponed parts (29.0-29.3, 29.6 done 2026-10-27: task/featuresArchive.md) [POSTPONED] [index](#index)
	[POSTPONED - needs fusionlib.Crypto] 29.5 Secure string storage, constant-time comparison
	[ ] 29.T The tutorial updated - every feature of this task added, changed or fixed shown in Learn (user, 2026-12-14)

<a id="task-35"></a>
#### 35 Self-hosting phase 2 - fully independent (was 10.9-10.12) [ ] [index](#index)
	[DONE] 35.0 The self-hosted lexer (selfhost/lexer) reads `1...10` as a range, as the Python one does (from Task 33.2f) -
		already built (scanNumber); now tested beside the Python lexer (tests/test_selfhost.py FIRST_LINES)
	[DONE] 35.0b The self-hosted lexer skips a `#!` first line and blanks a `Fusion.Settings { }` block first in a file, as the
		Python one does (from Task 58.1, 58.2) - the settings block was built; the `#!` line now a blank line (its newline
		at column 1, as Python's), tested
	[DONE 2026-12-27] 35.0c The self-hosted lexer and a file ending in CRLF (found 2026-12-14, 72.3): every line's NEWLINE, not
		only the last, was one column further on than the Python lexer's - Python reads the source as text, so `\r\n`
		reaches it as `\n`; colAt now counts a `\r` before a `\n` as nothing; three CRLF files in FIRST_LINES
		[ ] 35.0d A lone `\r` (old Mac line ends): a line break to the Python compiler (it reads text), a space to the
			self-hosted lexer - make it a line break too, with a test (found in 35.0c)
	[ ] 35.1 The self-hosted compiler covers the whole language - the scoreboard: 73 of 179 examples the same (2026-12-31)
		[DONE 2026-12-30] 35.1a The scoreboard (D.418): every example built by both compilers, both run, stdout / stderr /
			exit code compared, the leak check - tools/selfhost_compare.py (28 s, what stops the rest counted),
			tests/selfhost_scoreboard.txt held by tests/test_selfhost.py, `check.py --selfhost`; 32 the same, none different
		[DONE 2026-12-30] 35.1b Numbers in the self-hosted compiler, as the Python compiler's
			[DONE 2026-12-30] 35.1b1 `long`, `short`, `int128`, `int256`: a literal typed by its value (read from its digits),
				widening, checked + - * / % and minus in the wider kind, `toInt` / `toShort` / `toLong` / `toInt128` /
				`toInt256` / `toDouble`, printing, text, a Map key, a List sorted - NUMBER_PROGRAMS in tests/test_selfhost.py
			[DONE 2026-12-30] 35.1b2 `**` (above `*` and the minus, right to left; int / long checked, a double by C's pow) and
				`%` on decimals (fmod)
			[DONE 2026-12-30] 35.1b3 Numbers as conditions (`if count` is count > 0 - positive, the settings read in 35.1l),
				`while` checked for a bool too; `toByte`, `b[i] = v` on bytes; `Double.MAX` / `MIN` / `EPSILON` / `INFINITY` / `NAN`
				- printing bytes (their hex) moved to 35.1h; `round` and `toDecimal` with decimal (35.1i)
		[DONE 2026-12-30] 35.1c Classes in the self-hosted compiler, as the Python compiler's
			[DONE 2026-12-30] 35.1c1 A class: fields with defaults, constructors (`constructor` / `Name(...)`, several by
				their count, `this(...)` first), no constructor, methods, `this`, a bare field / method name, `new`, `obj.f`
				read and set, `==` the same object, `is null` / `is not null`, null used a NullError, `byVal` a deep copy;
				an object a counted block (retain / release), in Lists, struct fields, passed and returned - CLASS_PROGRAMS
				in tests/test_selfhost.py; the scoreboard 32 -> 38
			[DONE 2026-12-30] 35.1c2 Inheritance: `inherits` / `extends`, a child laid out as its parent (its fields first),
				used where its parent is expected, `super(...)` (the parent's `init`), `super.f()`, `override` - a method
				written again called by the object's own class (`__virtual` dispatchers), the class record (name, parent,
				release, clone - a child held as its parent freed and copied as itself), `typeOf` (Person.Employee)
			[DONE 2026-12-30] 35.1c3 Properties and getters, `static` members, class constants, constructors chosen by type, printing an object -
				properties are get_X / set_X methods (get_X_at when indexed), a const its value, a static a C global set up
				when main starts; syntax_statics the same; syntax_properties / syntax_class_consts wait for `+=`, `? :` (35.1f)
			[DONE 2026-12-30] 35.1c4 Events; `implements` with interfaces - an interface an empty class whose methods call the
				object's own class's, a class record listing what it implements (`x is Circle`, `(Circle)x` - a CastError);
				an event a hidden List of handlers and add_ / remove_ / fire_, as the Python compiler's; `+=` and the other
				compound assignments (from 35.1f - a target that calls a function waits); a lambda that prints; "{field}"
				inside a method; syntax_events the same - syntax_interfaces waits for `try` (35.1d), interfaces with generics
				for 35.1g
		[DONE 2026-12-31] 35.1d Errors in the self-hosted compiler, as the Python compiler's (its C shape: src/codegen/c_errors.py)
			[DONE 2026-12-31] 35.1d1 `try` / `catch` / `finally` / `throw`: a failure in the try goes to the catch (its locals freed),
				`catch err` / `catch Error e` / `catch IndexError e` by Fusion's own error types (the first that matches,
				an untyped one last), none matching - the error goes on; `finally` on every way out - the end, a catch,
				an error passing through, `return` / `break` / `continue`; `throw Error("text", code)`; `err.kind`; an Error
				printed as its message - the same C shape and traces as the Python compiler's; syntax_try, syntax_interfaces,
				syntax_arithmetic, syntax_long, syntax_wide_numbers the same (TRY_PROGRAMS in tests/test_selfhost.py)
			[DONE 2026-12-31] 35.1d2 Error types: `error ConfigError : FileError` with fields, a default message / code; made by
				position or by name; thrown, returned, caught by type, `match` on the type, captured
				(`int n, ConfigError err = ...`, the short `Setting s, err = ...`), their fields read (`err.path`, `err.line`);
				a field without a default must be given; kind numbers after Fusion's own (a table set as main starts), the
				fields in a block of data, the parent's first - as the Python compiler's C; syntax_error_types the same -
				errors_demo waits for `trim` (35.1h)
		[DONE 2026-12-31] 35.1e Null, as the Python compiler's null_guards.py (52.8): `null` given to an object or an enum
			(a string, List, number ... is never null - an error, D.138); `x == null` / `is null` / `x?.null` on objects and
			enums; `?.` rewritten as it is read (selfhost/parser/guards.fusion) - a statement skipped on null, a guarded
			test false, `a?.b?.c ?? d` a choice with every link checked; `!` around a guarded test, `?.` / `??` after a
			call and a guard with no default - errors; `case null` in a match on an enum (the NullError check then
			left out); `match` on an object an error, as in Python; a `Default` class (CLS.014) made when declared and
			by `= null` - a field of one with no value waits (an error naming it); `T?` types were rejected (NUL.004);
			both ways (Rule 4b - NULL_PROGRAMS in tests/test_selfhost.py); syntax_null_guard, syntax_null_enums,
			syntax_strict_null_checks, syntax_default, syntax_object_text, syntax_one_writer the same
		[DONE 2026-12-31] 35.1f The smaller syntax, in five slices by what each example needs
			[DONE 2026-12-31] 35.1f1 Control flow: `(c) ? a : b` (the lowest, nests to the right - a Node.Choice, its
				condition a guarded one), `elif` in every block style, `x++` / `x--` as statements, `unchecked` blocks (whole
				number + - * wrap - fusion_wrap_*), `fall match` (the first matching case's number, then every case from it
				until a break - as the Python compiler's C); `f()?` and `f() ? default` named as later (35.1f4);
				syntax_conditional, syntax_elif, syntax_compound_power, syntax_overflow, syntax_fall_match,
				syntax_properties the same (SYNTAX_PROGRAMS in tests/test_selfhost.py)
			[DONE 2026-12-31] 35.1f2 Loops: `do ... while`, `loop` ([safety] loopLimit - 1000000 passes, its default
				until 35.1l - unless a `check >= N` ends it), the `with` part as the Python parser builds it (the pass's
				own block, then each check an `if` - `continue` lands between), `loopCounter` / `loopCounter[k]`, labels
				(`continue outer`, `break outer`, `exit loop found` - only in a check, as in Python), `for i in a...b`
				over whole numbers (a step and decimals: 35.1i); syntax_do_while, syntax_loop, syntax_loop_checks,
				syntax_loop_counter the same
			[DONE 2026-12-31] 35.1f3 Constants and module variables: a module `const` of a plain type its value, any
				other module variable a global `fusion_g_X` set up when main starts (`<mod>____vars__setup`), changing a
				const an error; `assert cond [, "text"]` (an AssertionError, "the assert is false" when no text); `let` /
				`var` - the type from the value, `let x` from the value first given further on, on parameters;
				syntax_module_variables, syntax_let_var the same; what `let` forbids (home.x = 5, set twice) and an assert
				of constants decided while compiling - with the checks (35.1m)
			[DONE 2026-12-31] 35.1f3b A const as an array size: `int[BUFFER]`, `int[Ship.MAX_CREW]` (TypeRef.Sized
				until resolved - every whole-number const worked out first, `knownSizes`: + - * and minus, in any order),
				arrays of arrays `int[ROWS][COLS]`, `data.length`; syntax_constants, syntax_class_consts the same
			[DONE 2026-12-31] 35.1f4 Settings in the code: every built setting's default from files/fusionSettings.xml
				(`tools/selfhost_settings.py` writes selfhost/codegen/settingsTable.fusion - a test keeps it current), the
				`Fusion.Settings { }` block over them (the name alone or section.name, its errors as Python's),
				`Fusion.Settings.name` a literal, [safety] loopLimit read from them; `f()?` a mark, `T v, Error e = f() ?
				d` with [errors] fallback (the default a value - else an error); syntax_settings_in_code,
				syntax_question_mark the same; an `if` on settings still builds both branches (the output the same - one
				branch with the checks, 35.1m), a mark on a call that can't fail - no warning yet (35.1m)
			[DONE 2026-12-31] 35.1f5 The rest: `+=` / `++` on a target that calls a function an error, as Python's
				("needs a plain target"); passing words on a parameter (`readonly` / `byRef` shared, `byVal` the function's
				own copy - `byValParams`); `return err` - an Error held in a variable travels on (none in it: the zero
				value); widening a byte / short / long into a float or double (a long checked exact); a string with no
				text prints "null"; what readonly forbids - with the checks (35.1m)
		[ ] 35.1g Generics, as the Python compiler's generics.py - a copy per set of types (lambdas and function types
			pass already)
			[DONE 2026-12-31] 35.1g1 Generic functions: `<T>` after the name or T / K / V / T1 alone in the signature, the
				types from the values (inside List / Map / arrays too) or written (`first<int>(xs)` - Node.Generic); a copy
				per set of types (`first__int`, its name in a trace as Python's), made when the code generator meets the
				call - the program generated again with the copies until none is new (a generic calling a generic:
				another round); a generic method waits for 35.1g3 (an error, not dropped)
			[DONE 2026-12-31] 35.1g2 Struct methods and generic structs: a method `S__m(S* this, ...)` - `this` the caller's struct,
				never copied; `struct Pair<A, B>` a copy per set of types (`Pair__int__string`, its methods too), named by a type
				`Pair<int, string>` (TypeRef.Applied) or worked out from the values (`Pair(1, "one")`, `Wrap(Box("in"), 1)`),
				from a module too; the wrong number of types named as Python does (a type alone gives the struct's line - a
				type has none); syntax_struct_methods the same - syntax_generics waits for 35.1g3 (classes); the
				`[structs] functions` setting is read with settings.toml (35.1l); an Error inside `and` / `or` (`if err and
				...`) the self-hosted compiler doesn't take yet - with the checks (35.1m)
			[ ] 35.1g3 Generic classes: from the constructor or the left, a parent, defaults, statics per copy
			[ ] 35.1g4 Conditions, `Collection<T>`, a class implementing `List<T>`, `T... items` packs
		[ ] 35.1n A local name that is a C keyword (`register`, `auto`, `int` ...) - the Python compiler takes it, the
			self-hosted one writes it into the C as it is and GCC fails (found in 35.1c2): give such names a prefix; until
			then the "subset" check rejects one in selfhost/ (tools/selfhost_subset.py `C_KEYWORDS` - the user: never
			another language's keywords as names)
	[DONE 2026-12-28] 35.2 Bootstrap twice: the compiler compiles itself, and that one compiles itself again - the Python-built compiler writes stage 2's C, stage 2 writes stage 3's, the same byte for byte (2.6 MB); a test (test_selfhost_compiles_itself_twice_to_the_same_c) and `check.py --selfhost`; on list A - list B (the rest of the language) is 35.1
	[ ] 35.3 The whole test suite runs against it
	[ ] 35.4 Performance
	[ ] 35.5 The Python compiler no longer the main one - kept as a backup and for maintenance (D.401, the user 2026-12-27); docs
	[ ] 35.6 No `[PARTIAL]` line left in Decisions.md - each finished or split (user, 2026-11-07)
	[ ] 35.8 The self-hosted compiler follows files/fusion.ebnf - synced with the Python one 2026-11-25 (built rules apart
		from PLANNED ones; Gemini's checklist in Notes/Gemini_EBNF_sync_review.md, corrected); the "ebnf" check keeps every
		keyword and reserved word in it; a new or changed syntax updates it (CLAUDE.md auto-update)
	[ ] 35.7 Version numbers start only after self-hosting (user, 2026-11-25): until then nothing carries a version (the
		EBNF's "Version 1.0" removed); after it, 0.25 - the fully self-hosted compiler (D.316, D.319); then a scheme to
		choose - suggested Semantic Versioning, MAJOR.MINOR.PATCH (MAJOR: a change that breaks existing code; MINOR: new
		features, nothing broken; PATCH: fixes only); 1.0 once the language is stable - one version for the language,
		the compiler and the grammar
	[ ] 35.9 Documentation made on every build (user, 2026-12-11 - D.281): `[docs] generate` / `output` - the
		self-hosted compiler writes it from the doc comments into a folder, as `--docs` does on request today (69.2)
	[ ] 35.10 (was L3.13) UTF-16 bytes with a byte-order mark, or big-endian - rechecked after self-hosting (D.306,
		user 2026-12-12); little-endian, no mark until then
	[ ] 35.11 (was L6.8) Check again every interface of Fusion's own (List<T>, Collection<T>, Iterator<T>,
		Comparable, Service ...) and the classes implementing the basics - what each must write, what Fusion
		builds from it (user, 2026-11-22 - D.174)
	[ ] 35.12 A fixed list of the features to self-host on (HP.6.6, the review's step 6) - written down first, so the
		compiler being rewritten stops growing; anything not on it waits until after. Everything built on 2026-12-27, list A
		first; types only on the way (D.401, D.402 - plan: files/taskSummary2.md)
		[DONE 2026-12-27] 35.12a The list written down (task/selfhost_subset.md "35.12 The fixed list") and a check that the compiler's own source uses nothing off list A - tools/selfhost_subset.py (LIST_A, 115 features), the "subset" check, tests/test_selfhost_subset.py
		[DONE 2026-12-27] 35.13 Tier 2 in the self-hosted compiler: List, Map, enums with data, match - the five tier-2 examples built by both compilers, the same output, leak-free
			[DONE 2026-12-27] 35.13a The parser: `List<T>` / `Map<K, V>` / `Dictionary<K, V>` types (nested, `>>` as two tokens), `List<T>()`, `enum` (one line, block, braces, End enum, values, data), `match` (cases with several values, bindings, else / default, the three block styles), `byVal` / `byRef` / `readonly` before a value; `--ast` tested form by form (tests/test_selfhost.py AST_CASES) and on the five tier-2 examples
			[DONE 2026-12-27] 35.13b `List<T>` in the code generator: a counted block per element type, as the Python compiler's (shared when passed or assigned, deep-copied by `byVal` and a struct's copy); literals, `List<T>()`, `.add .insert .removeAt .len .contains .indexOf .sort .filter .reduce .join`, `xs[i]` read / set / a field of it (checked), `for x in xs`, `==`, Lists in structs and Lists of Lists, `split` / `join` / `lines` / `words`; an uncaught error ends the program without a leak report (no `try` yet); syntax_lists in the slices, LIST_PROGRAMS in tests/test_selfhost.py
			[DONE 2026-12-27] 35.13c `Map<K, V>` in the code generator (string, char, int and byte keys): a counted block in the order keys were added with a hash index, as the Python compiler's; `Map<K, V>()`, `m[k]` read (a KeyError when missing) and set (added or replaced), `.len .has .get(k, default) .remove .keys()`, `.toList()`, `for k in m`, `==`, Maps in structs, Lists as values, `byVal`; `text[i]` (a char) on the way; syntax_maps in the slices
			[DONE 2026-12-27] 35.13d Enums in the code generator, as the Python compiler's: a plain enum an int (numbers counting up or given, null when not set), `{e}` / `.toString()` its name, `.toInt()`, `==`, `values()`, `fromString` (UnknownValueError), a Map key, a struct field with a default; an enum with data a struct (its tag and each value's fields - copied, freed, compared as one), `Shape.RECT(height = 3.0, width = 2.0)`; holding itself - the field boxed (`TypeRef.Boxed`); `match` on an enum (bindings, `_`, else; every value needs a case - null checked first) and on values, the part 35.13d needed; `formatNumber` on the way; syntax_enums / syntax_enum_data in the slices, ENUM_PROGRAMS (a tree, data on the heap, the run-time errors)
			[DONE 2026-12-27] 35.13e `match`: `break` in a case ends the match (what the case holds freed, a goto to its end), a loop inside a case keeps its own break, `continue` acts on the loop; on an int, char or string an else is needed; syntax_match in the slices, `match_break` in ENUM_PROGRAMS
		[DONE 2026-12-28] 35.14 The rest of list A: errors, modules and import, bytes, files, run, string... args, the library functions
			[DONE 2026-12-28] 35.14a The parser: `import a` / `import a.Name` (Import), `public` (read, not checked - D.402), `T, Error function` (the result `TypeRef.Fails`), `T x, Error err = f()` (Capture); its own source parses (a test per file); Windows programs get an 8 MB stack as Linux and macOS do (main.py) - an enum with data is one big struct, the parser's frames large (Q.255)
			[DONE 2026-12-28] 35.14b Errors: every failure travels (returned and run-time), captured (`T x, Error err = f()`) or ending the program with its call trace; `Error` (`.message`, `.code`, `if err`, `not err`), `return Error(msg[, code])`; values in flight freed through local labels in each expression (codegen.fusion "failures"); tests compare stderr too (ERROR_PROGRAMS)
			[DONE 2026-12-28] 35.14c Modules - one file a module (D.403): parser/ast.fusion moved into parser.fusion; each imported module read once (`<folder>/<name>/<name>.fusion`), its names `m__f` (C `fu_m__f`, the trace `m.f`) - `m.f()`, `m.Type`, `import m.Name` then `Name`, a local hiding a module's name; the test build folder per version of the sources
			[DONE 2026-12-28] 35.14d Program and library functions - a table (`builtin`): exit, run, readBytes, writeText, toBytes, charCode, fromCharCode, slice, left, right, startsWith, endsWith, lastIndexOf, replace, repeat, toUpper, toHex, toInt, wrapAdd, wrapMul, lenb, toString; as functions and as methods; `main(string... args)`, `bytes`, `byte`; the driver gives a Windows program an 8 MB stack (asks GCC its target - Q.255). The self-hosted compiler now builds its own source
			[DONE 2026-12-28] 35.14e It builds itself: stage 2 (built by the self-hosted compiler from its own source) passes every test in tests/test_selfhost.py (`FUSION_SELFHOST_STAGE=2`)
		[DONE 2026-12-28] 35.2 (below) It compiles itself twice - stage 2's and stage 3's C the same; HP.6.6 closes there
		[DONE 2026-12-29] 35.15 `listFiles(folder)` on every system (D.403, D.404 - Q.256 A): a folder's file names, sorted, a missing folder a FileError; in the runtime ([OS] windows FindFirstFileW, others opendir / readdir), both compilers and list A; then a module may be a folder of several files again - parser/ast.fusion back in its own file. Added after the freeze by the user's decision - an exception to D.401
			[DONE 2026-12-29] 35.15a-c The runtime's `fusion_list_folder` ([OS] FindFirstFileW / opendir + stat), sorted by bytes, folders left out; FileNotFoundError / FileReadError / PermissionError; `listFiles` in both compilers and list A; example syntax_list_files, tests/test_list_files.py
			[DONE 2026-12-29] 35.15d A module a folder again in the self-hosted driver - every `.fusion` file, sorted, each its own entry, one scope (`moduleDecls`); parser/ast.fusion back; the bootstrap the same C
			[DONE 2026-12-29] 35.15e Linux (Docker): listFiles and the self-hosted tests pass
		[DONE 2026-12-30] 35.16 The stack and large values (D.405 - Q.255; research R26): `[build] stackSize` built (default 8 MB on every system); an enum with data a C union in both compilers, a big variant on the heap - before list B (35.1)
			[DONE 2026-12-29] 35.16a `[build] stackSize` (at least 64KB, 8 MB unless set) - [OS] windows `--stack`, macos `-stack_size` (not run yet), linux / other the soft limit set at start; past it a StackOverflowError; the self-hosted driver 8 MB on each; tests/test_stack_size.py on Windows and Linux
			[DONE 2026-12-29] 35.16b An enum with data a C union in both compilers - the tag, then each value's fields in a struct of their own (no names, so `v.Number__value` stays); made by name, copied / freed / `==` by the tag; the self-hosted compiler's Node from about 1.5 KB to 104 bytes (stage 1 and 2)
		[DONE 2026-12-29] 35.16c `[memory] boxLargerThan` (128 bytes, at least 16): a value whose fields take more gets a struct of its own (`Shape__Label`), the enum one box of it (`Label__`) - read `(*v.Label__).a`, copied / freed / `==` through the box; both compilers (the self-hosted one measures after every struct is known, 128 fixed - it reads no settings yet); tests/test_large_values.py, leak check, stage 1 and 2
			[DONE 2026-12-30] 35.16d Measured (files/Research/Memory/Stack_and_enum_layout.md section 6): frames 2.64 MB -> 0.60 MB in all, one bracket level 341 KB -> 17 KB, the deepest expression 19 -> 148 (the code generator's frames the limit now - with list B, 35.1), stage 2 13.5 s -> 4.8 s; past the limit a StackOverflowError; the 8 MB stack kept
		[ ] 35.17 Every system-dependent place already written gets its `[OS]` note (CLAUDE.md Rule 0b) - main.py, check.py, the runtime's `#ifdef _WIN32` parts, selfhost/main.fusion; a check that a new one has its note; Linux runs of the tests once WSL or Docker is on the PC (the user installs it)
			[DONE 2026-12-28] 35.17a The Linux runner `tools/linux/` (Dockerfile, setup_wsl.sh, linux_check.py) - Docker Desktop installed (winget), WSL being installed by the user; not run yet (both need WSL 2 and a restart)
			[DONE 2026-12-29] 35.17b1 `tools/system_names.py` (`EXE`, `built_program`) - the programs main.py builds named right on every system (21 files); the runner shows its output live, a progress line with the busiest processes, Ctrl+C / `--stop` / `--timeout` stop the run (never the container), `--cmd`; nothing PC-specific (tools/local/linux.toml)
			[DONE 2026-12-29] 35.17b2 Every check passes on Linux (Docker): fixed what it found - `nanosleep` undeclared under strict C (threads, a real compiler bug), the self-hosted driver's `.exe`, a Windows path's file name in debug_log, missing example output on a fresh copy and the file order by case in the Learn pages, links into the local-only Notes/
			[ ] 35.17b3 The same in WSL's Ubuntu - once its user is made (open the Ubuntu app once), `--setup-wsl`, then `--wsl`
		[DONE 2026-12-29] 35.18 The Dev Admin's first version, for Fusion's own development (D.407-D.412, files/spec/171-DevAdmin.md; for every
			developer later - Task 75): what is running, the logs, every command a button, the memory trail - on any PC and
			system (nothing PC- or user-specific); plan in taskSummary2.md
			[DONE 2026-12-29] 35.18a The HTML mockup `tools/debugger/mockup.html` - two tabs, Runs & logs and PC specs & memory - approved
			[DONE 2026-12-29] 35.18b The backend `tools/debugger/` - the data (logs, runs, Docker, WSL), the fixed command table, runs started
				and stopped, bounded buffers, each run's record kept and reopened (D.412); HTTP on 127.0.0.1 with a token (D.409)
			[DONE 2026-12-29] 35.18b2 The footprint - the PC's, each run's and the Dev Admin's own CPU and memory (psutil), the memory trail
				in the data folder outside the repo (`FUSION_MEMORY_TRAIL` asked of check.py only by the Dev Admin)
			[DONE 2026-12-29] 35.18c The window - the mockup's pages served by the backend, in the system's web view (pywebview - D.408),
				or in a browser where pywebview is missing
			[DONE 2026-12-29] 35.18d `tools/debugger/README.md` - how to use it; tools/CLAUDE.md, CLAUDE.md "How to run", Main.md
	[ ] 35.19 The C written flat for code nested thousands deep (from HP.10e): each call level a temporary, not a GCC
		statement expression inside the one above - GCC's own stack on Windows stops between 6,000 and 10,000 levels
		(Linux GCC raises its own limit); only past `nestingBytes = 1`
	[ ] 35.20 The self-hosted compiler reads `[source] nestingBytes` / `maxNesting` (255 fixed today) and walks a flat
		chain without recursion - 3,000 terms take 25 s and 54 KB of stack a term; the `[build] stackSize` of a program it
		builds (8 MB fixed - so the stage-2 compiler has 8 MB, not 256) - from HP.10d; with list B, 35.1
	[ ] 35.T The tutorial updated - every feature of this task added, changed or fixed shown in Learn (user, 2026-12-14)

---

<a id="phase-3"></a>
## Phase 3 - the advanced parts [index](#index)

<a id="task-36"></a>
#### 36 Editor support: syntax highlighting for code editors and IDEs (was 24) [ ] [index](#index)
	(user request 2026-10-11 - after self-hosting, when the syntax has settled)
	[DONE 2026-11-23] 36.0 First small version - right after Task 32 (user, 2026-10-29): VS Code and Sublime
		Text / TextMate (macOS too) - keywords, types, numbers, strings with {name} / {@1},
		chars, comments, function names; installed by copying a folder (no marketplace) - tools/editors/, installed in
		VS Code (code --install-extension); tests/test_editor_grammar.py, the "editors" check
	[DONE 2026-11-23] 36.1 One shared TextMate grammar (fusion.tmLanguage) - written by tools/editors/build_grammar.py
		from src/lexer/keywords.py (JSON for VS Code, a plist for Sublime / TextMate); - VS Code, Sublime Text, JetBrains
		IDEs (TextMate bundles), Atom-family editors and GitHub all read this format
	[DONE 2026-11-23] 36.2 VS Code extension: the grammar, comment / bracket / indent rules, folding - a `.vsix` made
		by build_grammar.py --vsix; the `.fusion` file icon (a crane over a building - the official icon's idea, user
		2026-11-23), shown where the file-icon theme has none of its own
	[DONE 2026-11-23] 36.3 Sublime Text package - tools/editors/sublime/ (the grammar, comment toggling), installed by copying
		(installed on this PC 2026-11-23); `step` coloured as a keyword everywhere - accepted (user)
	[DONE 2026-11-24] 36.8 Fusion's colours (user, 2026-11-23): tools/editors/colors.json - every colour in one file,
		changeable by the developers; four palettes (Fusion Dark / Light, Colour-Safe Dark / Light - Okabe-Ito); colour
		never the only signal (keywords bold, comments italic); WCAG AA contrast tested; written from it: four VS Code
		themes (extension 0.1.2, installed), four Sublime colour schemes (installed), the site's fusion-code.css
	[DONE 2026-11-27] 36.9 Fusion code in VS Code's Markdown preview (user, 2026-11-27): ```fusion blocks coloured with
		Fusion's colours - a markdown-it plugin in the extension (vscode-fusion/preview/fusion-markdown.js), the dark or
		light palette by the theme (fusion-preview.css), both written by build_grammar.py from the lexer and colors.json;
		GitHub can't show it until Fusion is in Linguist (its language list)
	[ ] 36.4 Others as needed: Notepad++ (user-defined language), Vim / Neovim, tree-sitter grammar
	[ ] 36.6 Later: a thread view - a "stack of threads" (what each thread does, which variables
		and files / sockets / databases it touches), profiling, graphs and heat maps
		(user, 2026-10-23; files/Concurrency.md section 3.3 H - design later)
	[ ] 36.5 Later: a language server (LSP) - errors as you type, go to definition, completion -
		built on the self-hosted compiler, one server for every editor
	[ ] 36.7 A hint showing how number conditions are set for the project (`[conditions]
		numbers`, Task 30.9) - e.g. on `if count` (user, 2026-10-27)
	[ ] 36.10 A quick fix: write `public static` on a structured module's top-level function or variable that
		lacks it - the compiler's warning (D.212, Task 57; user, 2026-11-27)
	[ ] 36.12 Each step of a call chain's value shown in the editor / debugger (D.250, Task 59)
	[ ] 36.11 `--asm`: keep GCC's assembly (gcc -S) next to the .c - Fusion, C and assembly side by side (R12.6)
	[ ] 36.13 A hint on replacement pairs (D.315, user 2026-12-12): where `CharacterReplace... pairs` is taken
		(toEncoding, asciiOnly, a developer's function), the IDE shows that the order matters - the first listed wins
	[ ] 36.T The tutorial updated - every feature of this task added, changed or fixed shown in Learn (user, 2026-12-14)

<a id="task-37"></a>
#### 37 Deferred decisions (rest of 15 - user: after self-hosting, some become own sub-tasks) [ ] [index](#index)
	[ ] 37.1 Stdlib runtime lowering decision (was 15.2)
	[ ] 37.2 Operator operands evaluated in C's order (`next(c) - next(c)`); call arguments are
		left-to-right already (was 15.12)
	[ ] 37.3 Incremental builds, stable symbol identities (ChatGPT review; files/notes.md step 5)
	[ ] 37.T The tutorial updated - every feature of this task added, changed or fixed shown in Learn (user, 2026-12-14)

<a id="task-38"></a>
#### 38 Memory model: Unique / Shared / Weak, GC as a project option (was 15.5) [ ] [index](#index)
	[ ] 38.1 Scope it (semantics decided in 12.7, not built)
	[ ] 38.2 (covered by Task 48 - moving by default) More moves where one owner is proven (after 32.10e): a variable's last use storing
		it (`xs.add(b)`, `field = b`, `Car d = b`) moves it instead of counting; no null check
		on a local just made (`Car c = Car()`) - a "last use" analysis over branches and loops
	[ ] 38.3 Weak references - break a circle of objects (32.10d warns where one can form)
		- `Weak<T>` an error in strict mode (SET.022, from 70.5)
	[ ] 38.4 Manual memory in `unsafe` (`allocate`, a raw malloc) never freed: the compiler frees it at the end
		of the scope it is declared in (user, 2026-11-11 - D.134, files/Object_Lifetime.md 2); one returned or
		stored moves to its new owner (user, 2026-11-11)
	[ ] 38.5 Counting removed where a move proves one owner (the speed gain) - was 48.6, postponed here
		(user, 2026-11-14): the counting stays a safety net while the ownership checks are young
	[ ] 38.6 (was 29.4) String pooling: `[strings] pooling` (default off) and `pool(s)` -
		needs a reference count, as Task 38's Shared does (`[structs] stringStorage =
		"pooled"` waits for this)
	[ ] 38.7 (was L3.1) String pool (shared storage for identical text) - when pooling is on,
		strings are pooled and mutable strings use a StringBuilder internally (user note 2026-10-09)
	[ ] 38.8 (was L3.2) StringBuilder for fast repeated appends (internal for mutable strings)
	[ ] 38.9 (was L3.3) Copy-on-write string sharing (in-place editing, s[i] = c, done in 29.1)
	[ ] 38.10 (was L4.1) Garbage collection as a project-selectable memory strategy
	[ ] 38.11 (was L4.2) Shared<T> / Weak<T> (decided in 12.7, not built); Unique<T> and `.move()` dropped - every object moves by default (D.080)
	[ ] 38.12 (was L14.2) Memory model (Unique/Shared/Weak) example (was 16.6)
	[ ] 38.13 Who may hold what, owned / GC / manual (review section 5, HP.5) - a truth table in `files/Object_Lifetime.md`
		(Rule 4c) before 38.10: a GC object holding a file / socket / lock an error (it closes late); a manual one holding a GC
		one only as a root; the order suggested - `Weak<T>` (38.3), then `unsafe` with `deallocate`, GC last
	[ ] 38.14 Parameters by the signature (D.393, HP.6.3): strict - a plain object parameter is taken, `byRef` /
		`readonly` / `byVal` in the signature borrow / borrow unchanged / copy; relaxed - plain borrows; the call-site forms
		stay; a body breaking its signature a compile error in it; replaces D.100 / D.172 - every row of Ownership.md truth
		table 1c a test; the examples and tests that pass an object and use it after get `byRef` in the signature;
		the lesson on ownership rewritten (38.T). A change to what is built, allowed by D.392
	[ ] 38.T The tutorial updated - every feature of this task added, changed or fixed shown in Learn (user, 2026-12-14)

<a id="task-39"></a>
#### 39 Library trust, isolation & security (was 19) [ ] [index](#index)
	[ ] 39.1 Compiler-verified capability signatures (was 19.1; layers from 18.5.6 are the groundwork)
	[ ] 39.2 Project restrictions (pragma Restrictions-style) (was 19.2)
	[ ] 39.3 Closed, compiled, licensed libraries (was 19.3)
	[ ] 39.4 Sandboxing and resource budgets (was 19.4) - nothing trusted by default (D.122): a library without
		source is sandboxed (no files / network) unless the developer trusts it; the customer running the app
		may still forbid files / network
	[ ] 39.5 Supply-chain security (was 19.5)
	[POSTPONED - needs fusionlib.AI] 39.6 AI module input guard (was 19.7)
	[DONE] 39.7 A library's version - built with 72.13 (D.361-D.365): a library states it, the build names the one it
		uses in `[libraries]`; no ranges - the developer's own code checks (D.361)
	[ ] 39.8 A library's settings manifest (Q.242 A, D.391): the settings that change meaning stay the library's own,
		part of its signature; the manifest (with the library or DLL) lists every setting it changes and why; importing
		it warns about each difference from the project and how to handle it; the project's restrictions and strategies
		still apply (one broken a compile error); best practice in the docs - a library keeps Fusion's defaults
	[ ] 39.T The tutorial updated - every feature of this task added, changed or fixed shown in Learn (user, 2026-12-14)

<a id="task-40"></a>
#### 40 IR layer and LLVM backend (was 11, 15.1) [ ] [index](#index)
	[ ] 40.1 IR layer decision (was 15.1) - the IR expresses Fusion's meaning; the C and LLVM
		backends only translate it (ChatGPT review)
	[ ] 40.2-40.13 Environment, IR generator, types, functions, codegen, strings, stdlib,
		optimization, tests, docs (was 11.2-11.13)
	[ ] 40.14 Cross-compiling - after self-hosting (D.253, Task 59): build for another machine with `[backend] platform`
		(SET.020) - Windows on a Mac, Linux from Windows, a microcontroller; GCC cross-compilers or clang / zig cc
	[ ] 40.T The tutorial updated - every feature of this task added, changed or fixed shown in Learn (user, 2026-12-14)

<a id="task-41"></a>
#### 41 HIDL - hardware interface definition language (was 13) [ ] [index](#index)
	Note (user, 2026-10-24): the [stdlib] layers map to hardware - core: microcontrollers with
	no heap, bare metal (Arduino AVR, Cortex-M0; 2-64 KB RAM); alloc: microcontrollers /
	microprocessors with a heap, no OS or a small RTOS (ESP32, Cortex-M4/M7, STM32); std: a
	full OS (PCs, servers, Raspberry Pi on Linux). An RTOS (FreeRTOS, Zephyr): no layer of its
	own - the IO standard library covers what exists there, HIDL creates the tasks and timers (D.118)
	[ ] 41.1 Grammar & format decision
	[ ] 41.2 Scope v1 vs. future layers
	[ ] 41.3 Memory model reconciliation
	[ ] 41.4 HIDL parser
	[ ] 41.5 Fusion code generation from HIDL
	[ ] 41.6 Compile-time hardware safety checks
	[ ] 41.7 Multi-language code generation (stretch)
	[ ] 41.8 Simulator & tooling (stretch)
	[ ] 41.9 Docs & examples
	[ ] 41.10 Hardware testing ideas from Maia (maia-eda.net): a DUT block, drive / expect vectors,
		clocks, bit widths - in the HIDL library, not the core (files/FutureFeatures.md "HIDL Library")
	[ ] 41.12 Real chips (user, 2026-12-20 - R20): what HIDL needs to reach Tiny Tapeout's flow (Verilog out, its fixed
		ports, cocotb tests) - files/Research/Hardware/TinyTapeout.md
	[ ] 41.13 Custom hardware (user, 2026-12-20 - R20.6): HIDL describes a processor with instructions other than a PC's
		(its instructions and encodings, registers, memory map, pins) so Fusion produces code that runs on it as normal -
		with Task 40's backends; RISC-V custom instructions as functions the compiler turns into one instruction
	[ ] 41.14 HIDL stores instruction sets (user, 2026-12-24): registers, formats, each instruction's encoding and meaning,
		extensions, the calling convention; a chip model's timing and configurable operations as optional parts - so
		Fusion can produce code for any future device (R20.7, files/Research/Hardware/HIDL_Instruction_Sets.md)
	[ ] 41.11 Sizes on small or restricted targets (user, 2026-11-24) - recheck every size decided for a full machine:
		older CPUs and restricted environments may have only 8 or 16 bytes or less for a value, or no heap at all, so
		the compiler may override the sizes depending on the final output
		[ ] 41.11a Money's 16 bytes (D.184) - smaller layouts for small targets
		[ ] 41.11b Every primitive type - int, long, int128 / int256 (47.7), decimal (47.8) - what each target can hold
		[ ] 41.11c Strings with no heap memory - fixed sizes, static storage (with R11's STATIC / REGISTER-ONLY profiles)
		[ ] 41.11d A hot-path service's ring buffer: the bytes a target has for it, while keeping the <50 ns goal
			(Service.md H1-H9)
		[ ] 41.11e Flash wear (user, 2026-11-25): ordinary RAM (DRAM) doesn't wear out and the OS chooses where data
			physically sits, but a microcontroller's flash (about 10,000-100,000 writes) and EEPROM (100,000-1,000,000)
			do - a program saving values there needs wear levelling (writes spread over the cells); FRAM / MRAM don't wear
	[ ] 41.12 A `bit` type and bit-level operations (TYP.014)
	[ ] 41.T The tutorial updated - every feature of this task added, changed or fixed shown in Learn (user, 2026-12-14)

<a id="task-42"></a>
#### 42 Concurrency: services and threads (user, 2026-10-23) [ ] [index](#index)
	Goal: a million requests on one machine with many cores - no data races by construction,
	deadlocks and freezes prevented by rules (any that slip through become clear errors), no
	slowdown, a small memory / CPU footprint, very scalable. A resource becomes a service;
	manual locking is a last resort. Design: files/Concurrency.md (sections 3-4); overview:
	files/Concurrency_Traps.md. Plan first when the task starts.
	[ ] 42.00 Research first (user, 2026-11-16): every line of Research R1 studied in full, the findings saved in
		files/Research/Services/, then each point decided and solved completely - before services are built
	[ ] 42.0 Version one (agreed 2026-10-24, files/Concurrency.md 3.11): five rules - one owner,
		each operation one step, copies out, handles shared; the compiler picks plain variable
		/ atomic / mailbox on a shared pool (never a thread per service); waits in order,
		`async` to not wait, not re-entrant by default; `service(x).run { }` for several steps;
		a timeout = the caller stopped waiting. Created only by a parent thread, outside loops
		(class field or function variable); a warning when no other thread uses it.
		A reserved keyword (Task 46, 2026-10-29). Settings v1: Mailbox, WhenFull, Timeout, final. Roadmap phases
		1-5 and the 8 first tests in 3.11; a prototype measuring cost first
	[ ] 42.1 `service` keyword: `service <type> <name>` makes a variable, struct or class object
		a service with Fusion's default thread settings (`service int counter = 0`,
		`service Person person = ...`, `service Car honda = Honda(Color.Black)`)
	[ ] 42.2 Settings with `service(name).X = ...` - only from the thread that created it, never
		a sub-thread; the compiler picks the defaults not given (Mailbox, WhenFull, Scheduler,
		Timeout, ...)
	[ ] 42.3 (after version one) Group services: `service(a, b, ...) group` - two or more
		plain variables become one service; every call on a or b goes through the group's
		queue, atomically; released at the end of its scope. A variable has one owner only
		(a second group: compile error); nesting allowed; each service keeps its own
		settings; undone where possible; formed before use; also from class methods. A
		warning above `max_unit_warn` (5), an error above `max_unit` (32) - files/Service.md
	[ ] 42.3b (after version one) Service classes: `service class CarPerson { ... }` - every
		object is a service and each method is one atomic step; for advanced, more complex
		operations; not recommended in a loop (a warning); SINGLE / SHARED and the prime
		settings chosen by the developer (files/Service.md). `run { }` is a one-time atomic
		operation where it is written; the service carries out one operation at a time
	[ ] 42.4 `service(x).final = { ... }` - extra clean-up; leaving scope always releases every
		associated resource (like try-with-resources)
	[ ] 42.5 Resources as services by default: files, sockets, pipes, databases
		(`[concurrency] resourceAsService = true`; direct access only in unsafe mode)
	[ ] 42.6 Settings that fit the machine: built-in defaults < settings.toml < the program's
		defaults < service(x) in code. Levels from MIN (embedded or unknown memory) up, e.g.
		2GB as low end. Runs on any machine: never blocks the program or errors - a machine
		matching no level gets MIN
	[ ] 42.7 The Thread class (to be designed): ID (never reused, main = 0), GUID, hierarchy
		key (0.2.1), priority, an internal counter and helper functions that track threads as
		they are created and end
	[ ] 42.8 Default timeouts and other defaults per resource kind - confirm the exact values
		(starting point: files/Concurrency.md 3.7)
	[ ] 42.9 (after version one) Custom contention rules and schedulers (files/Concurrency.md 3.8); Rule.HIERARCHY default
	[ ] 42.10 Trap checks: warnings by default, errors when settings.toml says so (two resources
		per thread, shared variables, missing timeouts, services blocking on each other)
	[ ] 42.11 (after version one) Possible service settings to go through (user + Claude, 2026-10-23):
		Mailbox (size) / WhenFull (WAIT, ERROR, DROP_OLDEST, DROP_NEWEST) / Timeout per
		request / IdleTimeout (release the thread when unused) / Scheduler (IMMEDIATE,
		BATCHED, custom) / BatchSize and BatchDelay / Priority / Rule (who wins contention) /
		Threads (pool size, min and max) / MaxParallelReads / final (clean-up) / OnError
		(restart, stop, report to parent) / RestartLimit (n restarts per period) / Name (for
		tools and logs) / Trace (profiling on) / Affinity (pin to CPU cores) / MemoryLimit /
		Lifetime (scope, until close, whole program) / Snapshot (readers see copies) /
		WarnAt (mailbox fill level that warns, e.g. 80%) / Retry policy / Shutdown (finish
		the mailbox, or drop it) / Access (which threads may send to it) / Weight (share of
		turns)
	[POSTPONED - later, own framework] 42.12 Cluster threads over several servers
		(ClusterThreadPool) - a separate cluster framework, probably outside Fusion's first scope
	[ ] 42.14 Prime settings (user, 2026-10-24; files/Service.md): Mailbox (default 12), WhenFull
		(default WAIT), Timeout, final, Scheduler (IMMEDIATE), Priority ("5.4.1"), Rule
		(HIERARCHY), WorkerThreadType, ThreadPool, run - defaults in settings.toml
		[concurrency.defaults]; the rest are secondary settings (Coalesce, BatchSize, ...)
		[ ] Priority "5.4.1" (user, 2026-11-07): weighted turns - in every 10, high gets 5,
			medium 4, low 1, so low-priority work never starves; custom shares allowed
			A level with no work gives its turns to the others (no turn wasted)
			Turns are spread through the cycle (H M H M H L ...), not in blocks of 5
	[ ] 42.15 WorkerThreadType per resource: AUTO (default - SHARED as more threads read it,
		SINGLE when its work is heavy) | SINGLE (workers dedicated to this resource: one thread
		or its own ThreadPool) | SHARED (shared workers from a specific ThreadPool); can be set
		by hand. Coalesce is a secondary setting; custom schedulers / rules / priorities: one
		method per class (files/Service.md)
	[ ] 42.16 Duration literals: `500ms`, `5s`, `2min`, `1h` - an int of milliseconds for now;
		also read from text (strings, settings.toml). The full time module: Task 43.1
		[ ] Two precisions (user, 2026-11-07): everyday code and ordinary services - `int`
			milliseconds (`ms`, `s`, `min`, `h`); hot path (42.23, 42.24) - `long` nanoseconds
			(`ns`, `us`; needs `long`, 47), where Fusion controls the CPU directly (a pinned core
			that spins), not the operating system. Nanoseconds are exact for measuring (a
			monotonic clock); an OS sleep / wake is only ~1 ms (Windows) / ~50 us (Linux)
		[ ] Kept separate (user, 2026-11-07): two different kinds of timing, never mixed or
			converted into each other - `1s` / `2min` stay int milliseconds for convenience;
			nanoseconds are always long, so the two can't be confused. Mixing them is an error
	[ ] 42.13 The compiler checks P9 (a service handling a request calls only down the
		hierarchy, or sends without waiting) across modules - to be designed
	[ ] 42.17 Collections and threads (files/Concurrency.md 3.12; settled 2026-10-31, D.057)
		An array, List or Map used by two or more threads gets a temporary service (42.19)
		`[collections] threads` picks its worker: "shared" pool (default) | "dedicated"
		`sharedThreads = 10` (default): the pool's size
	[ ] 42.18 Ownership in a service (user, 2026-10-31 - files/Service.md "Ownership in a service")
		S1 The worker is the only writer
		S2 The service owns its value; a request borrows it (read or change, by the signature)
		S3 Nothing escapes a request - `byVal` copies out
		S4 Readers in parallel: readonly requests together, a change alone (`Readers` setting)
		S5 Temporary services (42.19)
		S6 Into a request: borrowed for the request, moved in (send), or copied
		S7 A thread using two or more resources: a group service; waiting inside a request is an error
		S8 Plain counts inside a service, atomic only for handles
		S9 The thread-boundary check (42.22)
		S10 The Service interface (42.21)
	[ ] 42.19 Temporary services (files/Ownership.md section 6)
		An array used by two or more threads gets one too (D.057 - was 45.8)
		Two or more threads use one variable: the compiler makes `service(acc)`
		The service owns it; the thread functions borrow it
		One request = one whole call (`deposit(acc)`); the others wait in the mailbox
		The parent's own use while threads run is a request too
		The last thread ends: the variable owns its value again
		`[concurrency] autoService = "on"` (a note per variable) | "warn" | "off" (an error)
	[ ] 42.20 Several resources: the group service (files/Ownership.md section 7, D.077)
		A service manages one resource; a group service several
		A thread using two or more resources: a group service - written (42.3) or made by the compiler
		It owns them while its requests run; its worker borrows them
		Done: it lets go, each variable owns its value again
		No thread holds two separate services at once (P2)
	[ ] 42.21 The Service interface (needs 32.5)
		`interface Service<T>`: send, `T fetch()` (the worker's next request), start, stop, state, waiting
		BasicService (one worker thread), SharedService (temporary), FileService, DatabaseService, HotPathService
		Settings checked against the implementation (`Core` only on a HotPathService)
	[ ] 42.22 The thread boundary - send and sync (files/Ownership.md truth table 5)
		send: a value goes to another thread, the sender no longer has it
		sync: many threads use a value through a service; only its thread changes it
		Worked out by the compiler, never written; errors say send / copy / service
	[ ] 42.23 `hotpath` functions: the H checks (files/Service.md "Hot-path services")
		H1 no allocating; H2 no blocking; H3 no count changes
		H4 no unknown calls; H5 no unbounded loops (a setting); H6 errors stay inside
		H7 fixed-size ring messages; H8 only the set-up allocates; H9 sizes from the hardware
	[ ] 42.24 `hotpath service`: a HotPathService - a dedicated thread that never sleeps (after 43.4 RingBuffer)
		T1 pinned to a core, real-time priority
		T2 an input ring (one / many producers, power-of-2, cache-line padded)
		T3 wait SPIN (default) or YIELD - never PARK
		T4 memory locked and touched at set-up
		T5 no replies - results go to other rings
		T6 a latency histogram and the `Budget` warning
		T7 a watchdog
		T8 set-up -> warm-up -> running -> drain -> stop
		Settings: Core, Ring, Producers, WhenFull (never WAIT), Wait, Budget, Priority, Prefault, WarmUp
		Project defaults: `[hotpath]` in settings.toml
	[ ] 42.25 Examples per processor kept busy: CPU (trading), GPU, FPGA, NIC, DSP / audio, radio, NPU (files/Service.md table)
	[ ] 42.26 A block that can't sleep or be interrupted (user, 2026-11-02 - files/FutureFeatures.md "Threads,
		Schedulers and Services" 2): within one loop iteration the thread doesn't sleep, yield or take an
		interrupt; interrupts and requests wait in its mailbox until the next safe point (builds on `check interrupt`)
		Starving others: a request timeout (seconds) and / or `sleepEvery(5)`; long-running work (a large file
			loaded or downloaded) always on its own thread
		Issues: the OS can always pause a thread (only the hot path avoids it); safe points outside loops;
			how far the mailbox grows meanwhile
	[ ] 42.27 A system shutdown is always handled (user, 2026-11-02): the interrupt reaches services and loops
		where the critical logic is - the log file and database connections closed, nothing left unstable
		(the `Shutdown` setting, `final` clean-up 42.4)
		A loop's safe point for it: `check interrupt(signal, data)` / `check InterruptSignal.Stop` in the loop's `with`
		part (D.214 - was 56.7; the `with` part and `check` built in Task 56)
	[ ] 42.28 Recheck later: an identity for everything (user, 2026-11-02 - files/FutureFeatures.md "An Identity
		for Everything"): a GUID per name and a small database of the hierarchy with the code's hashes, so
		the compiler can tell by GUID which variables / objects are in a thread or a group service
	(The thread view in the editor: 36.6. The service reference: files/Service.md)

	[ ] 42.29 A `Transaction` interface (user, 2026-11-07 - D.120): commit gives OK / FAILED, rollback; marks a call
		as part of a transaction - only OK commits. Design properly first. Also: a step that can't be undone
		(a log line, a send) inside one - a warning "put it last, or in finally"?
		With 42.43 (the `transaction` keyword) and Research R11.13 (its Data Stack); a rough draft of the interface and
		how other languages do it: files/Research/Services/Transactions.md (not designed)
	[ ] 42.43 The `transaction` keyword (user, 2026-12-01): `transaction.run { accountA.balance -= 500;
		accountB.balance += 500 }` - every change in the block commits together or none does (a conflict or an error
		rolls it all back); its data in a Data Stack<Transactional> (R11.13); the interface of 42.29
		As a service too: `service transaction.run { ... }` - when several transactions run at once, only one updates
		at a time (the others wait their turn); a transaction keeps things consistent, a service controls who gets
		access - each usable alone or together
		Run only on an object that implements `Transaction` (user, 2026-12-01): often a database, service, file or
		app object brings its own - the developer supplies what to do, the object handles the transaction
		(`transaction(ordersDb).run { ... }`); the developer implements it only for their own objects
		To design: how it sits beside group services (42.3 / 42.20 - several resources in one step), what may be
		inside one (no step that can't be undone - 42.29), nesting, a timeout; `transaction` reserved as a word
	[ ] 42.30 Compare services with the actor model and other languages - Erlang / Elixir, Akka, Go, Rust
		(user, 2026-11-10 - Notes/chat gpt actove vs service.md, from ChatGPT: limited knowledge of Fusion)
		ChatGPT's name for it: an "Actor-inspired Resource Service Model" - the compiler finds the resources,
			makes the services, decides how requests run; check what is new and what an actor already does
	[ ] 42.31 Service forms, each configurable for its situation (user, 2026-11-10 - Notes/chatgpt serverices
		understanding.md, ChatGPT: limited knowledge of Fusion); the hot path service (42.23) is one form
		Auto lanes (like lanes at an airport): the primary thread full or heavy - a new lane for DBAccount;
			could split by kind (one worker for Account, one for Price) when one is overloaded
		A database split by table, and a request over two tables taking them over as a group (user, 2026-11-21):
			files/Concurrency.md 3.14, D.159 (proposed), D.160 - giving back and who splits decided when built (D.161)
		Reads during a write see a snapshot by default, a database setting (D.160); a simple implementation
			in the Database library (DatabaseService, 42.5 / 42.21), built with it - giving back and who splits decided then
		The query read first, then routed to its parts' worker; a busy part a dedicated thread (3.14)
		Monitoring per part: reads / writes per table, view, stored procedure; hand-overs; locks and waits;
			queues; what AUTO decided - so the developer can tune the scheduling (with 36.6)
		Several writers on one table by row: inserts in parallel; an update / delete locks the row or the
			table; the database's own writer interleaves them. Too many row-lock clashes: one dedicated
			thread takes the table (advanced)
		A limit on the threads, or use of the thread pool
		Forms: 1 a single thread; 2 several threads with a simple buffer; 100x many threads with ring
			buffers, simple buffers, or channels (other threads send to a named channel); a shared buffer;
			a buffer on the calling thread that the service asks for its requests
	[ ] 42.32 Request order by a monotonically increasing sequence number, not time + thread id - the
		time can differ per CPU core (user, 2026-11-10)
	[ ] 42.33 Explain services to others (user, 2026-11-10): ChatGPT kept answering with the usual locks
		Two text boxes, ready to copy: one for people, one for another AI - in files/Service.md or
			files/Concurrency.md
		Diagrams showing how a service works (callers, mailbox, worker, resource)
	[ ] 42.34 Channels in a service (user, 2026-11-10 - provisional; D.126 proposed; spec 100 3.14)
		A default mailbox with no name - every service and group service; named channels (writes, reads,
			status) for many threads with special work; an interrupt channel; outbound channels
		The interrupt channel: only the OS sends (D.132 proposed)
		Design a `Channel` interface and a `ChannelType` enum (INBOUND, OUTBOUND) - first check how other
			languages do it and best practice: Go channels, Rust mpsc / crossbeam, Java BlockingQueue,
			C# System.Threading.Channels, Erlang mailboxes (pseudo code in spec 100 3.14)
	[ ] 42.35 Kinds of threads (user, 2026-11-10 - spec 100 3.15): worker, writer, reader, field reader
		(named), watcher, scheduler, outbound; one thread may do every job, some pooled or shared
		The names are suggestions, perhaps an enum (`ThreadType`); the compiler tells threads apart by ID
	[ ] 42.36 Sleep and wake (user, 2026-11-10 - D.131 proposed; spec 100 3.16): the parent holds the
		worker's channel, checks it, wakes the worker; a worker stays awake while it has tasks
		The parent's timings: baseline from other languages gathered (spec 100 3.18 - Go, Tokio, .NET,
			Erlang, Java); set and tuned once threads work
	[ ] 42.37 A service's interrupt handler `service(x).setCheckInterrupt(signal, data) { }` (user, 2026-11-10 -
		spec 100 3.14) - with the loop's check interrupt (42.27); no `exit loop` / `continue loop` in it (D.132 proposed); not handled:
			Shutdown terminates, Pause suspends, others nothing; interrupts only from the OS, passed down
		[ ] 42.37b `[preCommands]` (D.406, SET.033 - user 2026-12-29): commands a program answers only when its developer
			turns them on - `STOP = false` the first (when true: a stop from the system - Ctrl+C, a service stop, a
			close - stops the program cleanly, its loops' stop checks and finally parts run); nothing added that the
			developer did not ask for; `[OS]` windows console events and service control, linux / macos signals
		[ ] 42.37c A debug control channel (D.406): only in a debug build, for the Dev Admin (35.18, Task 75.11) - stop, log level,
			status; never in a release program; local only, the same user, a fixed list of commands (Rule 0)
	[ ] 42.38 Locks off by default (D.125 proposed): `[concurrency] locks` in settings.toml, a lock inside
		`unsafe`; the setting into 001-TomlSettings once decided
		The compiler unlocks a lock at the end of the scope it is declared in, even if the developer
			forgot it (user, 2026-11-11 - D.133)
	[ ] 42.39 A thread holds no state (D.130 proposed; spec 100 3.17): variables made in `run { }` are its
		own; thread-local storage only in `unsafe`
	[ ] 42.40 The showcase section 18 rewritten (user, 2026-11-10): files/showcase/Fusion_showcase.fusion
		"Concurrency (no task yet)" -> services, temporary and group services, channels in a service, the
		interrupt handler, `go`, async / await (a service on one variable - D.326), a mutex inside `unsafe`, `check interrupt`
		Keywords: `service`, `go`, `async`, `await` reserved already; reserve `unsafe` and `check` (56.3);
			decide whether `channel` / `lock` are keywords or library types (`Channel<T>`, `Mutex`)
	[ ] 42.41 `parallel for` - each loop pass may run on a pool thread (idea, from the earlier spec text;
		user, 2026-11-11: kept for the future, `go` used for now)
	[ ] 42.42 Traps 18-23 (2026-11-21 - files/Concurrency_Traps.md): each covered by a rule, a check or a setting
		18 self-deadlock; 19 unknown outcome after a timeout; 20 hidden blocking; 21 no bulkhead;
			22 retry storm; 23 two groups that overlap - a test for each once services are built
	[ ] 42.44 From Task 59 (D.257, D.258): an async function's type is `Future<T>` - no lifetimes, pinning or
		thread marks to write; a test - a plain `retry(operation, times)` over any async call compiles and runs
	[ ] 42.45 The service gaps decided in Task 59 (D.261-D.266 - research R3): a failed group `run` puts its members back
		(copied when it starts); a request's state - waiting, taken, done / failed, cancelled while waiting, asked by
		its id; a thread in a group's scope finishes its task before the group ends, taking no new one (a setting -
		recheck and retest then); waiting on itself or a cycle a compile error, a service stuck on itself released
		while running; "add x to your group"; routed reads marked, `[concurrency] warnRouted`; a changeable borrowed
		local in `run` a warning, made safe and explained; blocking work marked - AUTO its own worker, SHARED a
		warning; tiers 0-3 the compiler's or the developer's, a hot path the developer's; R3.7 (a worked example of
		Scheduler / Priority / Rule) and R3.8 (Service.md tidy-ups) done with it
	[ ] 42.46 `[threads] enabled` - threads off for small devices (SET.021, was 70.4): built with the first thing that
		makes a thread
	[ ] 42.47 (was 43.7) File handle manager (user, 2026-11-07): a FileManager
		(later the same for databases) keeps every open file, keyed by its path - each file its
		own service with its own reader / writer thread; parts of the program (or a file the user
		picks) opening the same file get the handle already open, not a second one that clashes.
		Opening a file directly, without the manager, still works as usual
	[ ] 42.48 Flat messages (R4.7, G5): a message of flat values (no references inside) copied whole between threads,
		with no ownership checks - the fast path; anything else moved or copied as today
	[ ] 42.49 `async` / `await` as a service on one variable (D.326 - the full example: spec 100-Concurrency 4.8): a worker
		from the pool or a new one; `await` waits at that point; every async variable awaited before its scope ends, on
		every path - else a compile error; a class field awaited by a method its owner must call; `[concurrency] asyncFunctions`
	[ ] 42.50 A default timeout (D.327): `[concurrency] defaultTimeout = "10min"`, a warning naming it where none is written
	[DONE 2026-12-27] 42.52 A `service` prototype (HP.6.5, the review's step 5 - the design: `files/taskSummary2.md`; D.396-D.398):
		built before self-hosting, the one exception to the freeze; what it teaches changes the design before the
		compiler is rewritten
		[DONE] 42.52a The runtime for threads: the layer (Windows / POSIX), the thread-local state, the leak list - `src/codegen/c_threads.py`, `tests/test_threads_runtime.py`
		[DONE] 42.52b `go f(...)` and the waits the compiler places (D.397); a thread that fails (D.396) - `src/semantic/go_rules.py`, `src/codegen/c_go.py`, `tests/test_go.py`
			[DONE] 42.52b1 Closed by 42.52g (a parent's error lists its threads) and 42.52d2 (a loop's condition reading a shared value - an error; a copied one needs no wait)
		[DONE] 42.52c `service int` / `long` and service parameters - `src/semantic/services.py`, `src/codegen/c_go.py`, `tests/test_services.py` (4 threads x 10,000 = 40,000 every time)
		[DONE] 42.52d service objects, `service(x).run`, a plain object promoted (D.398), `go x.method()`
			[DONE] 42.52d1 A class's object as a service (`service Account a`, service parameters) and `service(x).run` (tables A, B) - nothing escapes (byVal copies), one read in an if / loop / return goes through a variable or a run block; `tests/test_services.py`
			[DONE] 42.52d2 A plain object, List or Map promoted for the time (table C rows 2-5, D.398) - one lock for every thread given it, each thread's whole call one request; `go x.method()`, `go f(byVal x)`; not a value worked out, not one a function keeps, not one made in the loop starting the thread, not read by that loop's condition; threads joined before what they borrow is freed; `tests/test_services.py`
		[DONE] 42.52g A parent's error stops its children safely - cooperative, at safe points (each function a thread can run, each loop pass): a CancelledError unwinds the child; the parent waits; its error lists each child (D.399, D.400); `tests/test_go.py`
		[DONE] 42.52h The real test - classes as services and shared with threads: objects holding Lists, strings and arrays, Lists of strings and of objects, a Map; changed from several threads at once, under the leak check (the user, 2026-12-26 - HP.9: an int can be an atomic, so it proves little) - it found two gaps, fixed: an object read out of a service's List escaped unseen (its type carried no link to its class), and `for x in service.list` inside run was refused; `tests/test_services.py`
			[DONE 2026-12-26 - in 42.52i] 42.52h1 Under `[memory] assignment = "share"` (the ownership pass doesn't run) a thread's function storing a field of a plain object it was given (`archive.add(book.names)`) slipped through - now refused: what each function keeps worked out from readonly.py's uses (go_rules.py `_kept_parameters`)
		[DONE 2026-12-26] 42.52i The full service test suite (the user): tests/test_services_suite.py - facets 1-12 of the plan, every compile error, shared-state tests 5 times; 166 thread and service tests pass 5 runs in a row. It found and fixed: a service passed on inside its own run block, and a run inside a run, waited for themselves for ever - compile errors (D.264); a grandchild never stopped when its parent was blocked waiting for it - a waiting thread now passes the stop on; `account.owner = Person("ann")` wrongly refused; 42.52h1. Kept as prototype limits (errors, tested): a function value given to a thread, a service given to a plain function except by go
		[DONE 2026-12-27] 42.52e A `service int` / `long` an atomic when every statement on every number service is one step - a store, a compare-and-swap loop (the overflow check kept), a load; one that doesn't fit, or a run block on one, keeps them all locked (c_go.py `plan_atomics`). The cost (files/Research/Services/Prototype_cost.md, tools/service_cost.py): 30-40 ns a change at the default build against 14 for a plain int, almost nothing at -O2 with one thread; atomic 10-25% faster, except four threads on one value at -O2 (the loop retries)
		[DONE 2026-12-27] 42.52f README Feature 5 runnable (HP.3, a test runs it); the example `examples/13_projects/bank_services/`; SYNTAX_REFERENCE (syntax_services, syntax_service_run); Service.md "The prototype (42.52)" with truth tables A-D; Ownership.md 6; spec 100; fusion.ebnf (go, service, run moved to the built part); Decisions CON.001 / 003 / 012 / 013 PARTIAL, CON.015 BUILT; FeatureTree; the showcase and template; the lesson Fusion Services: a First Look (42.T's part) and the Services sheet
	[POSTPONED to 42.52] 42.53 A child that fails is recovered or ended without stopping its parent; the parent may rerun its task, with a most-tries limit (the user, 2026-12-26 - D.399; future planning: with 42.2 / 42.14)
	[ ] 42.T The tutorial updated - every feature of this task added, changed or fixed shown in Learn (user, 2026-12-14)

<a id="task-43"></a>
#### 43 Core modules design (fusionlib) (user, 2026-10-24) [ ] [index](#index)
	The standard library's core modules, designed one at a time (spec "Fusion Standard
	Library (fusionlib)"). Plan first.
	[ ] 43.1 Time: hours, minutes, seconds, milliseconds, nanoseconds; days, months, years; time
		zones; epochs; durations and time calculations (a Math sub-module, user). Duration
		literals map to int milliseconds until then (42.16)
		R17.6: an instant, a local date, a local time, a zoned date-time, a duration, a period, a time range - a date
		without a time zone is not an instant; date literals decided here
	[ ] 43.2 Data formats module (user, 2026-10-28; extended 2026-11-01 - files/FutureFeatures.md
		"Data Formats Module"): JSON, XML, TOML, YAML, INI, MD (and CSV, others) read into an
		in-memory document, easy to read and change, then saved - load / save, from or to a
		string; recovering from minor syntax mistakes where that is safe. In fusionlib, not the core.
		Replaces the compiler's Python readers (Task 31) once the compiler is written in Fusion -
		a big task, after Fusion modules exist
		[ ] JSON and XML written in the code: (FILE_LANG.XML)"""...""".save("a.xml") - needs
			multi-line strings (Later); the marker's form, compile-time checks, escaping open
	[ ] 43.3 Currency module (user, 2026-10-29) - started 2026-11-25 as src/stdlib/Fusion/Currency/Currency.fusion (47.2b: the ISO 4217
		table, divide, split, percent, round, convert, format); what is left here: parsing, locale formats - how `money` (47.2) is used per currency -
		currency definitions with their decimal places (USD 2, JPY 0, KWD 3) and so their
		units (USD 100, JPY 100 in whole steps, KWD 1000), formatting, parsing, and exchange-
		rate conversion with rates the developer supplies.
		Hard rule: it never fetches prices or rates from an external API - the developer
		using it fetches the rates and gives them to it (see CLAUDE.md project notes)
	[ ] 43.4 Collections module (user, 2026-10-30): more collection types beyond the core ones
		that are always there (array, List, Map) - first a RingBuffer: a fixed number of
		slots used round and round, the newest replacing the oldest; more later (with 43.5)
	[ ] 43.5 The study of collection kinds - Java, C#, Rust, Go, Python - which to offer in fusionlib (was 32.9)
	[ ] 43.6 Plan every fusionlib module - just its name first (user, 2026-11-01); each designed
		later, one at a time (files/FutureFeatures.md "fusionlib: Every Planned Module")
	[ ] 43.8 DocWiki (user, 2026-11-12 - files/spec/183-fusionlib-IDE.md): a separate app that runs alongside
		the developer's app (a doc wiki made by hand or from sources, not part of the app's code), and
		`Fusion.DocWiki` built into an app - its own wiki, e.g. showcasing the Fusion language or a library;
		documents Fusion code, other languages and DLL files (even from another language), or a custom wiki
	[ ] 43.9 Small helper functions (user, 2026-11-27): `coalesce(a, b, c)` - the first that isn't null (beside `??`),
		and others like it for text, numbers and dates - a list to make first
	[ ] 43.10 Resources closed by themselves (D.256, Task 59): a file, database, socket, lock - or a library class that
		implements `Closeable`; `[resources] autoClose = true` (default) - a local one closed at the end of its scope, or
		earlier by `close()`; `using File f = openFile(...) { ... }` (in a function) closed at the block's end, with
		`finally`; `defer x.close()` for more logic or an unknown library; autoClose off - never closed a warning; held by
		a class - its owner calls the closing function on every path or hands it on, else a compile error (the
		ownership checker follows the paths); `using` and `defer` taken off the reserved list; a truth table (Rule 4c)
	[ ] 43.11 (with 43.8, after self-hosting) Coding hints (SYN.051, D.284 - from 69.3): an editor suggests
		simpler structure - control flow, extract a method, design patterns, DRY / SOLID (files/future/062-CommentLevels.md)
	[ ] 43.12 (was 31.6) `config.fusion` - a Fusion program whose only job is to create the
		settings file from the master template (user, 2026-10-28)
	[ ] 43.13 (was L3.12) Every non-ASCII character replaced by itself (é -> e, ß -> ss) - a class of
		the string library; until then each replacement is written (D.301, user 2026-12-11)
	[ ] 43.T The tutorial updated - every feature of this task added, changed or fixed shown in Learn (user, 2026-12-14)

<a id="task-72"></a>
#### 72 DSLs: internal, external and a developer's own (user, 2026-12-13 - D.325, D.328-D.332) [ ] [index](#index)
	Designed (research R17, files/Research/Languages/DSL/DSL.md): Fusion is itself a kind of DSL - readable text turned into binary code; crucial for
	`Lang.<language>.Fusion` (Task 49), and for developers who add their own DSL on top of Fusion so their domain is
	handled better - as `money` and `decimal` do
	Tutorials of a DSL task (user, 2026-12-20): a lesson shows the regular methods in normal code first - how the class
	is used without the DSL, the full program - then the DSL on top of it, the same work written with the notation; a
	few examples of each. For DSL tasks only, for now
	[DONE 2026-12-13] 72.1 Discussed: six levels, a DSL package imported (Q.179-Q.183 -> D.328-D.332; DSL.md, the example)
	[DONE 2026-12-13] 72.2 Builder blocks (level 3, D.329): a set-up block or `with obj { }` - the object's fields and
		methods without its name; a name on both the object and outside a compile error; `page { }` calls page();
		`section("A") { }` nested (src/semantic/builder_blocks.py; tests/test_builder_blocks.py; syntax_builder_blocks)
	[DONE 2026-12-14] 72.3 Sugar declarations and `import dsl` (levels 2 and 6, D.332): `sugar pattern : replacement`,
		the short forms only in a file that imports it (and the package's own files), its public names without the
		prefix; a clash with another package, a declared name or Fusion's own syntax a compile error naming both
		(src/parser/sugar.py; tests/test_sugar_dsl.py; examples/13_projects/pricing; spec 150 truth table)
	[ ] 72.4 Checked text (level 4, D.330): a type's checker run while compiling, `{...}` a parameter - after self-hosting,
		with comptime (D.239)
	[ ] 72.5 Grammar modules (level 5, D.331): one mechanism with `Lang.<language>.Fusion` (49) and HIDL (41) - after
		self-hosting
	[ ] 72.6 `[dsl] allowed` (D.332, SET.032) - with 72.4 / 72.5, the first DSL module that runs while compiling
	[DONE] 72.7 Fusion's own `'x':'y'` written as a DSL with 72.3 - proof the mechanism works (2026-12-15:
		src/stdlib/Fusion/notations.fusion, read for every program; the parser's own pair code removed; every pair test passes)
	[DONE] 72.8 Decision tables and state machines (L6.10) as the first domain DSL package (D.338-D.341, 2026-12-16):
		72.8a `import dsl Fusion.X`, 72.8b Fusion.StateMachine, 72.8c Fusion.Rules, 72.8d tests/test_rules_dsl.py,
		72.8e examples/13_projects/rules/, lesson Fusion State Machines and Decision Tables
	[DONE] 72.8f States and events as enums (D.368): `StateMachine<DoorState, DoorEvent>`, short names in the
		machine's block (a name in both enums in full), a typo a compile error; one class with default type arguments,
		`StateMachine<S = string, E = string>` (D.372); fixed: a generic class holding List<Item<T>> -
		tests/test_rules_dsl.py, syntax_machine_methods, syntax_machine_enums, syntax_generic_defaults
	[DONE] 72.8g Decision tables' hit rule (D.367): `hit = Hit.First` (default) / `Hit.Unique` (two true rows an Error
		naming both) / `Hit.Collect` (`decideAll` - every match, the otherwise when none; `decide` an Error) -
		Rules.fusion, tests/test_rules_dsl.py, syntax_rules_hit
	[DONE] 72.8h A machine or table checked when its block ends, not at its first use - built with 72.10
	[ ] 72.8i Methods of a class returning `T, Error` (today only functions) - `decide` could return its Error then
	[POSTPONED to after 1.0] 72.9 Domain DSL packages (accounting, physics, genetics, engineering ...) - written by
		subject-matter experts on Fusion's DSL structure, after the 1.0 release; Fusion builds only the structure now
		(D.346, the user 2026-12-16) - the accounting / physics / genetics in the documents are toy examples of use
	[DONE] 72.10 A builder checks itself when its block ends (R17.6, Q.193-Q.196 -> D.342-D.345): a class `implements
		Built` (`Error function validate()`); every builder block that builds it - declaration, nested, `with` - ends with
		its check, a failure thrown - tests/test_builder_check.py, the rules example, lesson Fusion Builders That Check
		Themselves; Fusion.StateMachine and Fusion.Rules implement Built (72.8h)
	[POSTPONED to 60.7] 72.10f The check while compiling when the values are written - needs comptime level 3 (methods run
		while compiling, D.239)
	[DONE] 72.11 (was L8.12) Units of measure - the scaffolding (D.346-D.356, the user 2026-12-16): a toy kind
		`Units.Distance` built in; `double<Units.Distance>` (any unit, kept as written) and `double<Units.Distance<m>>`
		(the unit in the type); `12.5<m>`; + - and comparisons within a kind, .value / .unit / .to(km); another kind an
		error; `[units] convert` "error" / "auto"; `enum X extends Units.Distance` / `extends Units`; an int never cut -
		src/semantic/units.py, tests/test_units.py, examples/13_projects/units/, lesson Fusion Units. Why: the Mars
		Climate Orbiter and the Gimli Glider (files/Research/Units/Why_explicit_units.md)
	[DONE] 72.11g Combined units (D.369; the toy kinds in the examples only - D.373): named kinds `enum Speed per(Distance, Time)`, `enum Area times(Distance,
		Distance)` - units from the parts (`km/h`, `m2`, a library's `mi/h`); `d / t`, `v * t`, `d / v`, `w * l`, `a / w`;
		a result no kind names an error; `.to(km/h)` - units.py, tests/test_units_combined.py, syntax_units_combined
	[DONE] 72.11h Temperatures (D.370): `Units.Temperature` a point with an offset (K, degC, degF), `TemperatureChange`
		its difference - point + change, point - point, point + point an error; toy conversions (a tested library
		later). Months and years belong to dates (Task 43); logarithmic units (dB, pH) after 1.0 - with 72.11k
	[POSTPONED to after 1.0] 72.11i One dimension with different meanings kept apart (metres of cable, metres of
		height), a measured value's uncertainty (R17.6) - with the catalogue (D.371)
	[POSTPONED to 36] 72.11j The bare suffix `2min` read by the variable's kind (D.349 - with the IDE); the IDE showing
		a unit's symbol over its ASCII name (`um` as the micro sign - D.352); a unit in printed text waits for method
		calls in interpolation, `{d.to(km)}` - no `{d:km}` (D.371)
	[POSTPONED to after 1.0] 72.11k The real catalogue of kinds and units - written with subject-matter experts
		(D.346; ChatGPT's list and brief in files/Research/Units/)
	[DONE] 72.12 Values in a DSL (the user, 2026-12-17 - Q.209-Q.212, D.357-D.360): the compiler checks the type (a wrong
		type a compile error; widening allowed); the value itself checked by the developer's own properties / functions,
		through which a builder block sets and calls - no built-in Valid; `exact long id` takes only its own type; a money
		field's written default (`= 0.00`) fixed - tests/test_dsl_values.py, lesson Values in a DSL
		[ ] 72.12h A written value checked while compiling by the developer's own check (72.4, D.330 - comptime level 3)
		[ ] 72.12i A generic interface of your own - `interface Valid<T> { bool function validate(T value) }` (today
			only the built-in Iterator<T> / Collection<T>; the toy uses a plain one)
		[ ] 72.12j `for c in text` - a string's characters looped over directly (today `for i in range(0, s.length())`)
	[DONE] 72.13 Versions (the user, 2026-12-18 - Q.213-Q.221, D.361-D.365): a library states its version in `package.toml`
		or on its module line (`module Tax version "1.4.2"`); the build names it in `[libraries]` (another one a compile
		error); `Tax.Version.getVersion()`, the program's own `Version.getVersion()`; at least major.minor.patch, a
		string; `[project] versionLibraries` lists the libraries in `--version`; no rule sets, years or ranges -
		tests/test_versions.py, examples/13_projects/versions/, lesson Fusion Versions
		[ ] 72.13g Later (files/Research/Versioning/Review.md): a version's parts read in code (major, minor, patch) and
			an ordering - only if asked; Fusion's own libraries' versions at 0.25 (D.319); build facts (date, commit) in
			`--version`; a minimum Fusion version a library needs; a lock file and signed packages (39.5)
		[DONE] 72.13h `[project] version` checked in the same form as a library's (Q.222 A, D.363) - `"1.0"` an error
			with the fix `"1.0.0"`; tests/test_project_settings.py
		[POSTPONED to 0.25] 72.13i Fusion's own libraries' versions (Q.223 C, D.366): those shipped with the compiler
			the language's version, one installed on its own its own version and the lowest Fusion it needs - no versions
			before full self-hosting (D.319)
	[ ] 72.14 Template files - document first, code inside (as PHP, Razor, Jinja; the user, 2026-12-13): a template XML,
		HTML, report or invoice with Fusion code in it makes the output file; the code checked while compiling, values escaped
		for the format - level 5 (D.331), with 72.5 after self-hosting (Sugar_in_other_languages.md)
		Samples: files/Research/Languages/DSL/Templates/ - an invoice as XML and HTML, template and output (README.md)
		[ ] 72.14a The template parts: `{{ value }}`, any expression, `{{ for ... }} ... {{ end }}`, `{{ if ... }} ... {{ end }}`,
			`{{-- comment --}}` - the syntax asked as a Q when 72.14 starts
		[ ] 72.14b Every name and type in a template checked against the classes given to it, while compiling
		[ ] 72.14c Values escaped for the format by default (XML / HTML: `&` `<` `>` `"`); unescaped output only when asked
		[ ] 72.14d The filled-in output still well-formed (XML) - checked while compiling where it can be, else an error while running
		[ ] 72.14e `Template.load(file).render(values)` and writing the result - needs IO (18.5); no code runs while compiling
		[ ] 72.14f An example program: the invoice sample built from real classes, its output compared (Rule 4)
	[DONE] 72.15 Notation variations (the user, 2026-12-15 - Q.186-Q.188, D.335-D.337): typed holes, optional and repeated
		parts, a block, a whole-expression hole; a quoted symbol in a pattern (`':'`); where a notation applies -
		tests/test_notation_variations.py, examples/13_projects/notations/, lesson Fusion Notation Variations
	[DONE] 72.15g A typed hole that also repeats (`route {stop: string} (then {stop})...`): the repeat shares the
		first's type, every value checked; two types on one name a parse error - tests/test_notation_variations.py
	[DONE 2026-12-25] 72.16 A DSL's errors and tools (Scaffolding_Review.md G1-G5, the user 2026-12-24) - what a DSL's
		user and author see when something goes wrong; the lesson Fusion DSL Errors and Tests (examples/13_projects/dsl_tests
		- 72.T's part)
		[DONE] 72.16a A type error inside a notation names the notation and its hole, at the hole's value (Q.236 A, D.385) - src/semantic/notation_errors.py, tests/test_notation_errors.py
		[DONE] 72.16b `--expand` - each notation and builder block used, and the Fusion it became (Q.237 A, D.386) - src/modules/expand.py, tests/test_expand.py
		[DONE] 72.16c A builder with several problems reports them all - an optional `List<Error> function problems()` (Q.238 B, D.387)
		[DONE] 72.16d `@deprecated("use ...")` on a notation - a warning at each use naming it, its package and why; never in its own module (69.1's annotation) - sugar.py `deprecated_before`, semantic/annotations.py, tests/test_notation_deprecated.py; fixed: a module using its own notation inside itself had it twice ("matches two patterns")
		[POSTPONED - recheck later, the user] 72.16f Recheck later (the user, 2026-12-24 - a small space is ok for now): a pattern's text in messages has a space
			the author didn't write - `'{percent} % over {over}'` for `{percent}% over {over}` (sugar.py `_pattern_text`
			joins every item with a space); existing tests expect it
		[DONE] 72.16g A list in a notation by commas (Q.240 B, D.389): `(, {stop})...` - `route "Cape Town", "Worcester"`;
			in a call or a List it stops before an item that doesn't fit (another notation's word, a wrong type for a typed
			hole); `then` still possible; the examples use the comma
		[DONE] 72.16e Tests for a DSL's author (Q.239 C, D.388): `--expand --expect [file]` - the expansion compared with the file (spaces between columns don't count), each `// expect error: text` checked, every error expected; nothing built, never in the exe - src/modules/expect.py, main.py `expect_check`, tests/test_expect.py
			[POSTPONED - needs tests written in Fusion] 72.16e2 The Fusion helper (`expectExpansion`) - D.388's second half
	[ ] 72.17 From the review (S4, S5 - HP.5): each example DSL read by someone of its domain who doesn't program; the
		tutorial says a notation earns its place by matching the domain's own words, not by saving typing
	[POSTPONED to 35 - new syntax, D.392] 72.18 Decision tables by field (D.394): `table "Shipping" for Order { when total
		> 100m give 50m }` beside today's `when func(Order o) : ...`
	[POSTPONED to 35 - new syntax, D.392] 72.19 A DSL word clashing with a name (D.395): `import dsl ... as ot`, the word
		written `ot.over`; the error today names both
	[POSTPONED - an idea, the user 2026-12-26] 72.20 Several forms of one word in a DSL - `{percent}% over {over}`,
		`{price}m over {over}`, `over {over}` - only within the same DSL, or by adding to an existing DSL
	[ ] 72.T The tutorial updated - every feature of this task added, changed or fixed shown in Learn (user, 2026-12-14)

<a id="task-74"></a>
#### 74 A Fusion skill - NN.S, an AI taught how Fusion works (user, 2026-12-15) [ ] [index](#index)
	Like NN.T for the tutorial: every task ends by updating a Fusion skill - files that teach exactly how Fusion
	operates (its syntax, rules, what is an error), so an AI assistant writes correct Fusion; designed later
	[ ] 74.1 The design: one file or several (by topic, as .claude/skills/fusion-ownership/ now), where it lives, what
		goes in (syntax, rules, decisions, the errors) - with R18.6 (docs for AI assistants, llms.txt)
	[ ] 74.2 Once designed: the rule (CLAUDE.md, as Rule 1.7) and an `NN.S` line in every open task, as `NN.T`
	[ ] 74.3 A check, as the tutorial's (73.3), that the skill names every built feature
	[ ] 74.T The tutorial updated - every feature of this task added, changed or fixed shown in Learn (user, 2026-12-14)

<a id="task-75"></a>
#### 75 The Dev Admin for every developer (user, 2026-12-29 - D.407-D.412) [ ] [index](#index)
	The first version (35.18) is for Fusion's own development; this task makes it part of Fusion's tooling - the place to
	come back to and build on. Spec: files/spec/171-DevAdmin.md; research R27
	[ ] 75.1 `fusion admin`, `--admin` and `[admin]` in fusion.toml (D.410 - enabled, dataFolder, trail, keepRuns, in
		fusionSettings.xml): a build reports to it, never waits for it, never fails because of it (spec 171 section 2)
	[ ] 75.2 Tab 1 for a developer's app - compiled, run, its output and failures; tab 2 the running program's resources
	[ ] 75.3 The backend for other fronts - the asks of spec 171 section 5 settled, documented and tested
	[ ] 75.4 A named pipe / Unix socket beside HTTP (D.409 B, later) - `[OS]` windows: a named pipe; linux / macos: a Unix socket
	[ ] 75.5 A run exported as a Chrome / Perfetto trace - opened in ui.perfetto.dev, nothing sent away (D.412)
	[ ] 75.6 OTLP and a Prometheus `/metrics` answer - Grafana and other dashboards read Fusion's data (D.412)
	[ ] 75.7 The VS Code panel - the same pages in Fusion's extension (Task 36)
	[ ] 75.8 A developer's own tabs (spec 171 section 6, `[admin] tabsFolder`) - designed first: how a tab is added, what
		it may ask, how a developer adds their own data
	[ ] 75.9 Keys by reference (spec 171 section 7, `[admin.credentials.<name>]` - env, file, aws, others); a path inside
		the project refused; never stored, logged or shown (Rule 0)
	[ ] 75.10 Left running - closing the window keeps it in the background (`[OS]` windows: the tray; macos: the menu bar;
		linux: the tray where the desktop has one)
	[ ] 75.11 A running debug program watched without a restart - through the debug control channel (42.37c)
	[ ] 75.12 Written in Fusion once Fusion can; in fusionlib.IDE as Fusion Monitor (D.411, spec 183)
	[ ] 75.T The tutorial updated - every feature of this task added, changed or fixed shown in Learn (user, 2026-12-14)

<a id="task-49"></a>
#### 49 Multi-language support: `Lang.<language>.Fusion` modules (user, 2026-11-03) [POSTPONED to 35] [index](#index)
	Design: files/Fusion_Multi_Language_Compiler_Architecture.md - after self-hosting (D.105)
	A language module brings its own lexer, parser, AST and rules; the compiler loads it through one
		injection point and never holds C / Java / Python logic itself (MOD.011; SYN.037)
	Two capabilities: migrate (source -> Migration IR -> Fusion AST -> new .fusion files, the
		original never changed) and compile the language by its own rules (separate, later)
	Why (user, 2026-11-21): a working project never has to be rewritten by hand - the compiler reads the code and
		translates it, or better, compiles it as it is (the 18-month Rust rewrite - Research R4.6, P14)
	[ ] 49.0 A gap table per language, before 49.1 (user, 2026-11-12): every feature of C, C++, Go, Java, C#,
		Rust, Python, JavaScript - its syntax, meaning, run time and standard library - and where it belongs:
		Fusion has it / partly / needs it; a gap is placed, not just listed:
		In Fusion's core - only when Fusion itself wants it (closures 52.1, generics 33, GC 38, `extern`)
		Only in that language's module - not part of Fusion: e.g. `Lang.C.Fusion` brings the C preprocessor,
			macros and pointer arithmetic; Python's dynamic objects and `eval` only in `Lang.Python.Fusion`
		Shared by a family of languages - one piece several modules use: the C family (C, C++, Objective-C),
			the JVM (Java, Kotlin), .NET (C#, VB.NET), dynamic scripting (Python, JavaScript, Ruby)
		A flavour or version of one language: C89 / C99 / C11 / GNU C, Python 2 / 3, Java 8 / 21, ...
			its own module named `Lang.<language>.<optional flavour>.Fusion` - `Lang.Python.2.Fusion`,
			`Lang.Python.3.Fusion` (user, 2026-11-12 - D.137)
		Passed through: interop with the real library (FFI) instead of a rewrite - NumPy, the JDK
		The table feeds the language modules (49.5, 49.9) and the precepts (Task 54)
	[ ] 49.1 The language-module contract and the injection point: registry, capabilities, versions
	[ ] 49.2 `Lang.Fusion.Fusion` first - Fusion as its own module proves the design
	[ ] 49.3 A Fusion source writer: Fusion AST -> readable .fusion (today's code generator writes C) -
		also serves formatting and upgrading old syntax
	[ ] 49.4 The Migration IR - small, grown from real translations (not the Task 40 backend IR)
	[ ] 49.5 `Lang.C.Fusion`: a subset of C, then C -> Fusion for types, functions, expressions,
		control flow; checked by Fusion's own semantic pass
	[ ] 49.6 Pointers, allocation and lifetimes -> Fusion ownership (needs Task 48)
	[ ] 49.7 A migration report and sidecar notes per node: converted, needs review, unsupported
	[ ] 49.8 Compiling C itself through its module (separate from migrating; GCC does it today)
	[ ] 49.9 C++, Java, Python modules - each on its own
	[ ] 49.10 Each language's bugs, quirks and patches (user, 2026-12-01): a language module carries a profile per
		version of the behaviour programs rely on, so translated or compiled code keeps it - e.g. a Linux date tool
		rewritten in Rust stopped updates, as it relied on a quirk of the C one (Ubuntu's coreutils, 2025)
	Open: language modules are code the compiler runs - trust and sandboxing (Task 39);
		their name next to `fusionlib.Lang` (files/FutureFeatures.md "Cross-Language Compilation Support")
	[ ] 49.T The tutorial updated - every feature of this task added, changed or fixed shown in Learn (user, 2026-12-14)

<a id="task-54"></a>
#### 54 Precepts: a project that behaves like C, Java, Python, Rust (user, 2026-11-08) [POSTPONED to 35] [index](#index)
	A precept is a ready-made set of settings and behaviour, so a new project acts like a familiar
	language without editing settings.toml by hand: `c.precept.fusion`, `cpp.precept.fusion`,
	`java.precept.fusion`, `python.precept.fusion`, `rust.precept.fusion` ... Built and checked only
	after self-hosting (Task 35); goes with Task 49 (language modules)
	D.321 (user, 2026-12-13): a Precept is a settings file (toml / json), not Fusion code - C, C++, Java, JavaScript,
	Python, VB.NET, C#, Rust ...; the settings each needs are built up step by step now, Precepts used after self-hosting
	[ ] 54.1 Design: what a precept holds (settings, defaults, warnings), how a project picks one, and
		how its own settings.toml overrides a precept's setting
	[ ] 54.2 The first precepts, each tested against programs written the way that language works
	[ ] 54.3 Domain profiles (financial, embedded ...) - a Precept of its own kind, several combined, a clash an error (D.321)
	[ ] 54.4 Step by step until then: when a feature lands, note the setting each language's Precept would need
	[ ] 54.6 Settings in four kinds (review section 3, HP.5): restriction, strategy, vocabulary, meaning - a `kind` on each
		setting in `files/fusionSettings.xml`; bundles tested, not every combination; a game Precept sets `[safety] loopLimit = 0`
	[ ] 54.T The tutorial updated - every feature of this task added, changed or fixed shown in Learn (user, 2026-12-14)

<a id="task-60"></a>
#### 60 Script libraries: Lua, JavaScript, a Fusion interpreter, the compiler as a library (user, 2026-11-17 - D.155-D.157) [POSTPONED to 35] [index](#index)
	A running program runs scripts - game mods, business rules that change often - without being rebuilt; libraries,
	never the core (a program that doesn't import one pays nothing); the implementations may change as they improve.
	The plan (approved 2026-11-17): task/taskBacklog.md "TASK 60". Research R5 first.
	A script reaches the program only through the interfaces the developer gives it (D.157)
	[ ] 60.1 `extern "C"`, the minimum: call a C function; ints, floats, bools, strings copied; an opaque handle; a callback (FUN.011)
	[ ] 60.2 A library folder: `import Fusion.Script.Lua` finds its .fusion files and C sources; built only when imported
	[ ] 60.3 `Fusion.Script.Lua`: a Lua state freed by ownership; run a string or file; globals; call; `expose`; a Lua error a
		`ScriptError` (never a crash); reload a changed script while running
	[ ] 60.4 The sandbox: no files, OS or loading other code - only what the program exposes; a step limit and a memory limit
	[ ] 60.5 An example: a small game loop whose enemy behaviour comes from a mod, changed and reloaded while it runs
	[ ] 60.6 The `Script` interface; `Fusion.Script.JS` (QuickJS) behind it
	[ ] 60.7 `Fusion.Script.Fusion` - a Fusion interpreter; also the engine for `comptime` (R4.4), script mode (58), 58.5
		Then comptime level 3 (D.239): `const int[256] CRC = crcTable()` worked out while compiling - `[compile] comptime`, default off; no files, network or clock, a step limit
	[ ] 60.9 Running other Fusion code while a program runs (was 59.5 - Points.md section 5, R4.5): plugins,
		`eval`, hot reload - the same engine as 60.7; loaded code is untrusted - its own limits (Task 39)
	[ ] 60.8 `Fusion.Compiler` - the compiler as a library: compile Fusion code while a program runs
	[ ] 60.T The tutorial updated - every feature of this task added, changed or fixed shown in Learn (user, 2026-12-14)

---

<a id="later"></a>
## Later / advanced (after MVP) [index](#index)

Kept in Fusion's design, deliberately postponed - the simple version comes first. Numbered L1, L2.1 ...
(L for Later, so they never clash with task numbers); a group keeps related items together.
Each time a task or section is finished, this list is checked for items the current work can now take
(user, 2026-11-13) - e.g. once threading exists, L14.1 and L14.2 join it.

	L1 Patterns
		[POSTPONED - after Task 32] L1.1 The builder pattern (user, 2026-10-30): a separate object that
			collects settings, then `build()` makes the result - a different idea from form B
			set-up (files/Classes.md section 4)
	L2 Tools
		[POSTPONED - needs `extern`] L2.2 A Fusion library other programs load: a `.dll` / `.so` with a
			C interface, so Python and other languages can call Fusion code
			A module compiled to a DLL: its folders and files become one library, ready for a larger
				application (user, 2026-11-12 - MOD.003; was 57.8 - `Fusion.IO.dll`, `SQL.Database.dll`; extern: 60.1)
		[POSTPONED - after the compiler no longer needs Python] L2.3 `console` - one tool (not named
			cargo): `console build / run / test / add` (packages) - every command mapped in files/Compiler_and_Commands.md (draft, 2026-11-20)
		[POSTPONED - not needed while the suite runs in about a minute] L2.4 Run only the tests the changed
			code needs: map source folders to test files (lexer -> test_lexer*, ...) - was 59.3
		[POSTPONED - waits for the user's approval] L2.5 Faster end-to-end tests: several programs per GCC call, cache
			unchanged builds - was 59.4 (its parallel part is done)
			The C run-time built once per run instead of in every program's GCC call (was 61.5c, 2026-11-28): the
				suite is CPU-bound (133 s, splitting it changed nothing - 61.5); a hello world is 2,400 lines of C,
				GCC about 310 ms of its 590 ms build
		[POSTPONED - at the first release (0.25, after self-hosting)] L2.6 Signed executables (the user, 2026-12-26 - an antivirus flagged an unsigned test build as malware): look at this again then
			The options: SignPath Foundation (free for open source - Fusion is public, Apache-2.0), Azure Trusted Signing (about US$10 a month, eligibility by country), Certum's open-source certificate (about EUR 30-70 a year), a commercial OV / EV certificate ($200-600 a year); `signtool sign` after GCC, perhaps a `[build] sign` setting (fusionSettings.xml when decided)
			Signing does not stop heuristic antivirus alerts on development builds - those are built by check.py and the tests only, never in Temp
			The keys and certificates live outside the repo folder entirely - never in it (not even git-ignored), its history, a commit, a log, a test or an example (the user - CLAUDE.md Rule 0)
			No key is ever leaked: .gitignore patterns for key files (*.pfx, *.p12, *.pem, *.key) and a check.py check that refuses to commit one; CI signing through the service's own secret store, never a key in a workflow file - how third-party repos have been hacked (the user)
	L3 Strings and text
		[POSTPONED - after MVP] L3.4 Full Unicode letters and case changes beyond Latin-1 (Greek, Cyrillic, ...
			- 18.3.6 covers ASCII + Latin-1), normalization (é typed two ways
			compares equal), counting what users see as one symbol (emoji families)
		[POSTPONED - needs IO (18.5) / Data module] L3.5 Bytes <-> string, Base64, URL encoding,
			JSON/HTML escaping, validating UTF-8 from files and networks
		[POSTPONED - needs Regex module] L3.6 Pattern matching: matches, find, replaceAll with patterns; a regex also
			written by name, one call per line (user, 2026-12-06 - D.250) - a reverse DSL: `regex { start; text("+27");
			maybe(space); digits(2) }` in words for people who struggle with regex code (the user, 2026-12-13;
			Sugar_in_other_languages.md "Regex in words")
		[POSTPONED - after MVP] L3.7 Full expressions inside `{...}` (`{a + b}`)
		[ ] L3.8 A format inside `{}`: `{value:pattern}` (`{19.5:$0.00}`)
		[ ] L3.9 Raw strings: `r"C:\path"` - no escapes
		[ ] L3.10 Multi-line strings: `"""..."""`, indentation removed up to the closing quotes - also to print or
			write a block of text: `print("""...""")`; `'''...'''` the same (D.198)
		[POSTPONED - after MVP] L3.11 Paged / memory-mapped strings: load only the part of a huge string in use
	L4 Memory
		[POSTPONED - needs references] L4.3 Identity operator (same object in memory)
		[POSTPONED - until a real need (D.106)] L4.4 `shared` objects: `shared Car c = a` one more reader; only the
			holder that made it shared changes it - was 48.5
	L5 Functions and lambdas
		[POSTPONED - no task yet (SYN.028); string ownership done in 18.3] L5.1 Closures (lambdas using outer variables)
		[POSTPONED - after MVP] L5.2 Named lambdas inside functions; multi-line lambda bodies
		[POSTPONED - after MVP] L5.3 Lambdas / function types returning arrays; const array set from a call
		[ ] L5.4 Several return values (D.267, user 2026-12-07): an Error alone whatever the return type; up to 3
			loose values + the Error (`[functions] maxLooseReturns`, default 3), the Error last; an open struct
			written in the signature (`struct(int id, string name) getPerson(...)`, read by name, taken apart);
			a declared struct (`struct Person getPerson(...)` - `struct` optional, recommended) or an object
			returned by its type; taking a struct apart (`int id, string name, _, _ = ...`) moves it - not usable
			after; `maxLooseReturns = 0`: one value or struct + the Error; with L6.7, L8.10
		[ ] L5.5 Operator overloading, off by default - `[language] operatorOverloading = true`
		[ ] L5.6 Function overloading by parameter types
		[ ] L5.7 Extension methods: `extend string { ... }` adds methods to a type you didn't write
		[POSTPONED - with L5.1 closures (SYN.028)] L5.8 Form D (CLS.016, D.119): a set-up block on an abstract class or an interface - where it is
			implemented in place (form B sets a value up; form D gives the missing functions) - design first - was 52.1
		[ ] L5.9 A pack (33.2e2): break / continue in a loop over a pack; T as the result of a pack function
		[ ] L5.10 To study (Task 55): generators (`yield`), lazy evaluation, tail calls, pure functions and effect tracking
		[ ] L5.11 Design by contract (D.320, FUN.018): `requires` / `ensures`, a class's `invariant` - proved while compiling
			where possible, else checked while running like `assert` (debug only, left out of a release build); input:
			C++26's always-enforced contract label (Points.md G9)
			(from Task 33)
	L6 Lists, maps and other collections
		[ ] L6.1 Lists (user, 2026-10-27 - files/Arrays.md): add many at once (another list, a group of
			values); capacity and a growth buffer that can be set; a kept sort order (every
			added item goes into its sorted place)
		[DONE - 45.4, 45.5] L6.2 List copyPart (user, 2026-10-27): rename `slice` to `copyPart(start, count)`, `slice` kept
			as quick typing; a count past the end gives the items up to the end (today an
			IndexError); a start outside the list is an IndexError. `copyPartAt(start, end)`
			(`sliceAt`): end included, stops at the end, start after end gives the items reversed.
			Positions count from 0. Also `+` for lists (`a + b + c`)
		[ ] L6.3 Map keys (user, 2026-10-27): values of any type; keys a non-empty constant string (never
			pooled) or a whole number 0 or above (byte, int - no floats). A map can bring its own
			hash function and key rules (e.g. only non-empty strings, or ints only). Today: keys
			are string, int or char. Combining: `m.add(otherMap)` (no `+`); a setting on the map
			decides a key already there - replace by default (user, 2026-10-27)
		[ ] L6.4 Map literals: `Map<string, int> stock = {"apples": 3, "pears": 0}` (missed while writing
			examples/control_flow, 2026-10-11 - a map is filled one key at a time today)
		[ ] L6.5 `Set<T>`: each value once
		[ ] L6.6 Slices: a part of a list or string by range (`numbers[0...1]`)
		[ ] L6.7 Tuples: a few values without declaring a struct (`(string, int) pair = ("Ada", 36)`)
			User (2026-11-27): a tuple is a struct underneath - made by the compiler, const, no field names,
			read by position (`pair[0]`), its values of mixed types (int, string, double, an object)
		[POSTPONED - when needed] L6.9 Arrays, the rest of Task 45 (files/Arrays.md 8c):
			45.14 A struct field or module variable `fixed`
			45.12c A part of strings / objects passed; returning any size (heap); copying a part of
				an any-size parameter; `==` on parts
			45.12e A heap array (growable, or plain given another shape) given whole to a new array or
				replaced from another heap array or a function; a parameter of any size replaced as a whole
			45.12e A 3D array as a struct field (inside a struct on the stack) - on the heap too (D.154)
			45.15 JAGG on 3 dimensions; passing a whole jagged array, copying it (byVal / move),
				toList, toCSV, `==`, `j[][1]` - each an error "comes later" today
			[a real need, D.164] 45.15 RECT storage - reusing JAGG's per-row blocks
			[a class of its own, later] 45.11b An Excel file, several files, a custom CSV or a binary file for many dimensions (D.151)
	L7 Control flow
		[DONE] L6.10 To study with Task 72 (Task 55): decision tables and state machines for business rules - built as 72.8
			(Fusion.StateMachine, Fusion.Rules); what remains is 72.8f, 72.8g, 72.8i
		[DONE - 61.2] L7.2 `loop`: a `loop { }` with no break / return inside is a compile error (user, 2026-10-24);
			kept (user, 2026-11-28) - without a sure end [safety] loopLimit is added
		[ ] L7.4 `if` as a value: `string size = if a > 5 then "big" else "small"`
		[DONE - 61.3] L7.5 do-while: the body runs at least once
		[DONE 2026-11-22] L7.7 Ranges in match cases: `case 0...9` - with 33.2f
		[DONE - 62.2] L7.8 `assert cond, "message"` - an AssertionError when false
		[ ] L7.11 Guards in a match that gives a value: `x if x < 0 : "negative"` (from 66.5, D.246 - a
			statement only today)
		[ ] L7.12 `**` on int128 / int256 / decimal / money, and wrapping with `[numbers] overflowWrap` or in an
			`unchecked` block (from 66.3 - an error "comes later" / always checked today)
		[ ] L7.9 A range in a number of steps (user, 2026-11-22 - Q.041, left out for now as it may confuse):
			`for x in 0.0...2.5 step %5` - 5 equal steps, the size worked out (0.5)
	L8 Types, enums and structs
		[ ] L8.2 Struct settings (user, 2026-10-24): a struct is a value type and never null - it always
			has a value, so it may hold an empty List / Map / string but never null. In
			settings.toml [structs]: holding List / Map (on by default - built), functions on
			structs (off by default, Task 32.1); an object in a struct: allowed since 2026-11-01 (D.097)
		[ ] L8.3 Type tests with `is` (`if s is string`) - the spec uses `is` only for null
		[ ] L8.4 `typeOf(x)` gives the type's name as text - for a parent type, the chain (32.7)
		[ ] L8.5 Flag enums: values combine with `|` (`Permission.Read | Permission.Write`)
		[ ] L8.6 Copy with changes: `Point moved = a with { x = 5 }`
		[ ] L8.7 Generics (from Task 33): a generic never called is not checked (only its copies are) - with it,
			the generic code itself checked against its conditions (today each copy is checked with its real type,
			so a T without a condition can use what its type happens to have)
		[ ] L8.8 Generics (from Task 33): named arguments to a generic; a Map's entries / keys looped inside a
			generic for a Map type written nowhere else in the program
		[ ] L8.9 A struct made while the program runs (user, 2026-11-25): from a CSV file or the records of a database
			query - the headings become the fields, each row one struct's data, all the rows in an array; the developer
			loops through it row by row, reading each field by name (`for row in sales` / `row.amount`); with the data
			formats module (43.2) and files/Value_Structs.md
		[ ] L8.10 Structs made automatically, without being declared (user, 2026-11-27) - the shape from the values
			(as an anonymous type), with L8.9 and L6.7; to discuss
		[POSTPONED - to revisit] L8.11 Reaching a hidden outer name (was 47.12b, user 2026-11-27): `:total` (one step
			out) and `Orders.total` (the object's field) - left out for now: `:` has other jobs and `Class.name` means a static
	L9 Errors
		[ ] L9.3 `Result<Customer, DatabaseError> customer = database.getCustomer(id)` (user, 2026-11-27) - a value or its
			error in one, as Rust's Result, beside Fusion's `Customer, Error function` (Task 26) - to discuss
		[POSTPONED - when a project needs it] L9.4 `(c) ? a : b` with a call in a or b used when c fails or errors
			(user, 2026-12-08 - D.269: `? :` is for simple values now; the `?` default stays a value)
		[POSTPONED - with each feature] L9.2 More error types (Task 26 list, 2026-10-16): NetworkError /
			TimeoutError (a network module), ParseError (JSON / data modules), CancelledError
			(threads), AssertionError (an `assert` statement - built 62.2), NotSupportedError (a backend that
			can't do something) - each an Error subtype
	L10 Modules, interop and hardware
		[DONE - 63] L10.1 Import only some names from a module: `import geometry { square, circle }`
		[ ] L10.2 Calling a C function by declaring it: `extern "C" int function abs(int x)`
		[ ] L10.3 Hardware descriptions: `import hardware "x.hidl" as microwave`; registers as typed
			properties, out-of-range values compile errors (Task 41)
		[DONE - 57.2, D.212] L10.4 `private` on a top-level item (CLS.017): on a class, struct, enum or interface - its
			module; on a function still an error - a rule, no setting (was 52.3)
	L11 Concurrency
		[ ] L11.1 Wait for several tasks together: `await all([...])`
	L12 Output
		[ ] L12.1 println with a line ending: the PC's own, or set in settings.toml. Kept for later (user,
			2026-10-24); note for developers: `print` already ends the line
	L13 settings.toml settings
		[DONE - 61.4] L13.1 A whole-program setting read from settings.toml at compile time - `Fusion.Settings.name`
		[ ] L13.2 settings.toml: `block_styles` - allow only some block styles in a project
		[ ] L13.3 settings.toml: `[threads] poolSize = "auto"` (one per CPU core)
		[DONE - replaced by `[libraries]`, 57.3, D.213] L13.4 settings.toml: `[modules] paths` - extra folders searched for imported modules
	L14 Example programs (was Task 34 - user, 2026-11-13: added once threading / the memory model exist)
		[POSTPONED - needs threading, no task yet] L14.1 Multithreading / async example (was 16.4)
	L15 Documentation
		[POSTPONED - only if needed] L15.1 HTML pages for people (a kit.js template, generated from the .md) - was 51.7
		[POSTPONED - after self-hosting and a 1.0 the user is happy with; years away] L15.2 Learning Fusion (user, 2026-11-17):
			a curated course for beginners and one for experienced professionals, so the language is easy to pick up;
			a skill.md so other AIs can learn and write Fusion. The goal: people want to program in Fusion.
			Use the Rust complaints (Research R4.1, Points.md) as a guide - what puts people off a language
		[DONE - Tasks 64, 65: the bar, Learn and Examples pages written by tools, the Reference Sheets, the site check; its review below stays open] L15.3 The tutorial site files/tutorial/ (user, 2026-11-22 - w3schools style: tabs on top, a folding index on
			the left, the lesson on the right) - started 2026-11-22: index.html (Home), learn.html (the Learn index), site.css, fusion-code.css,
			tutorial.json (the structure), main.md (the plan as a text hierarchy), CLAUDE.md; next: one JS file (the bar
			and index from tutorial.json), then a page per lesson - each example a real program from examples/
			[ ] To review (user, 2026-11-23): Goose's tutorial https://aardappel.github.io/goose/docs/tutorial.html -
				the other option for the tutorial's style: simple and clean (compare with the w3schools layout)
		[ ] L15.4 HTML reference cards (user, 2026-11-27) - listed on files/tutorial/special/reference.html (Task 64) - started: files/tutorial/special/DataStructures.html (the first), Library.html (written by tools/library_doc.py, 71.7c), FusionTypes.html's Core types (71.7b) - one page per topic, as files/tutorial/special/FusionTypes.html: 1. what the
			sheet explains, 2. an index table with a description and columns that tell the kinds apart, 3. each
			item; for what is built and what is coming - first the data structures (R11.9)
		[POSTPONED - after self-hosting (Task 35)] L15.5 Run the examples on the site (user, 2026-12-11): a "Run" button
			on each example, as w3schools / OneCompiler do - edit the code, run it, see the output on the page, so the
			examples become interactive. Security first: the program runs in a sandbox - no reading or writing local
			files, nor the files where it runs, no network, limits on time and memory. Ways to weigh then: the
			self-hosted compiler and the program built to WebAssembly in the browser (nothing leaves the reader's
			machine), or a locked-down server that builds and runs it (R13 - VMs, containers, untrusted input)
	L16 Compiler optimisation - after self-hosting, profiled first (user, 2026-11-14: "we profile the heck out of it", no pre-optimising)
		[POSTPONED - after self-hosting] L16.0 Profile Fusion against Goose's benchmarks (user, 2026-11-23):
			https://aardappel.github.io/goose/bench/results.html - the goal: nanosecond performance. Until then, tune
			only what actively hinders compiling / building the language (as reading files as text was slow and as
			bytes fast); a slow spot found now may be profiled now
		[POSTPONED - after self-hosting (Task 35) and profiling] L16.1 Large arrays through two buffers on the
			stack: one being worked on by the CPU while the other loads the next part from the heap, then they swap
		[POSTPONED - after self-hosting and profiling] L16.2 Or a ring buffer on the stack: one part read
			while the next is written, so the stack never grows while a large array is read
		[POSTPONED - after self-hosting and profiling] L16.3 Buffers (D.146): `[arrays] bufferSmall` / `bufferLarge`
			(2KB / 8KB), `bufferType`; per array `setBufferType(SINGLE / TWO / THIRD / RING)`, `setSize(n)` in bytes;
			THIRD fills from the L2 / L3 cache while the CPU works on the stack; above `stackLimit` the compiler picks RING
		[POSTPONED - after self-hosting and profiling] L16.4 The program sets its own stack amounts where it
			runs: a small PC less, a server more - and plays nice, never taking memory other programs need
		[POSTPONED - after self-hosting] L16.5 Large arrays on a GPU or the CPU: special options per array
		[POSTPONED - after self-hosting and profiling] L16.6 Which arrays live on the stack and which on the heap - for now
			the stack holds only a 1D or 2D array, FLAT or RECT (an active copy used in loops); a large one on the heap with a small part copied to the stack; JAGG only on the heap (D.154)
	L17 Recursion in one stack frame (the user, 2026-12-30 - files/Recursion.md - its graphs section 1, the design section 2, D.414; today: its truth tables A-C)
		[POSTPONED - after self-hosting (Task 35)] L17.1 One stack frame for a recursion, however deep: the new value replaces the
			initial value in the same frame, round after round, until a return check is met - the compiler turns it into a
			loop; `[safety] reuseRecursionFrame = true` (the default; false: a frame per call, as today)
			Open (D.161): a call that is not last (`return n + sum(n - 1)`) - a running total for + and *; two calls
				(`fib(n - 1) + fib(n - 2)`, a tree) can't run in one frame - suggested a frame per call and a note why
		[POSTPONED - with L17.1] L17.2 The guard check: the compiler checks the operation moves the value toward the return
			check (`n + 1` toward `n == 0` from 5 never ends - a compile error; `n - 2` over an odd start jumps past 0);
			a value known only when it runs - checked once at the start, an error at once, never stuck (gap G1)
			Open: several values (`gcd(a, b)`) - the one that shrinks each round; else the run-time check and the maximum
		[POSTPONED - with L17.1] L17.3 The maximum by byte size: `[safety] recursionBytes` (1 = 255 rounds the default, 2 =
			65,535, 4, 8 - a project on huge data, as space astronomy's billions of pixels, takes 4 or 8) and `maxRecursion`
			(a number below it, or max); it stretches to fit the initial value (starting at 13,000: 2 bytes for that call)
			Open: `[safety] maxCallDepth` kept for every call - suggested, these for recursion only
		[POSTPONED - with L17.1] L17.4 The `?` values of a return check passed in as parameters (`down(n, stopAt)`), not only
			written in the code - the guard check reads them as it reads the initial value
		[POSTPONED - with L17.1] L17.5 The trace from one frame: one line with the round and the value (`round 500,123 of the
			recursion, n = -1`); mutual recursion folded as one cycle (gap G2)
		[POSTPONED - after L17.1 and Task 42] L17.6 A recursion over a range split among threads - thread 1 takes 0-4,999,
			thread 2 5,000-9,999 ... - each in its own single frame, the `?` values (each part's start and end) passed in,
			the results put together; only where the rounds don't depend on each other (a sum, a count, a search)
			Each part's start index, end index and base (the value its result starts from) - the graph:
			files/Recursion_split_threads.svg (Recursion.md 1.3)
		[POSTPONED - with L17.1] L17.7 tests/test_recursion.py from files/Recursion.md's truth tables (every row a test), with
			the rows the design adds
		[POSTPONED - with L17.1, before it is built] L17.8 More complex recursion - checked case by case (the user, 2026-12-30 -
			files/Recursion.md 2.7): other calls in a round, not only + - * / (X1); the initial value still needed after the
			call, so it can't be overwritten (X2 - a running total, a heap stack of values, or a frame per call); calls that
			change another object, their order kept (X3); GPU work - not a recursion to rewrite but work split (X4, L16.5);
			two calls in a round, a tree (X5); recursion the compiler can't see - a function value, an interface (X6); a
			round holding a file or a lock (X7). One frame only where each round provably needs nothing but the new value;
			else the safe way, with a note why
	L18 Prove or check - a value watched where compiling can't decide (the user, 2026-12-30 - R28, D.415; files/Research/Checks/Runtime_monitors.md)
		[POSTPONED - after self-hosting (Task 35)] L18.1 Every check one of three answers while compiling: proven (nothing
			put in, no cost), disproven (a compile error), unknown (a run-time check put in at that place) - for the
			checks Fusion has (bounds, null, overflow, divide by zero, maxLength, units) and those to come
		[POSTPONED - with L17.2] L18.2 A progress monitor: a recursion or loop whose end depends on a run-time value -
			each round the distance to its end must shrink, else it stops at once: "down() isn't heading for n == 0 -
			n went 5, 6, 7" (the guard check of L17.2 when the value comes from outside; `loopLimit` the same way)
		[POSTPONED - with L18.1] L18.3 The flight recorder - debug builds only (the user, 2026-12-30): the last values of each
			checked variable in a small ring buffer (`[diagnostics] flightRecorder = 8`), shown when a check fails; never in
			a release build
		[POSTPONED - with L18.1] L18.4 `--checks`: each check, where it is and its answer (proven / disproven / at run time),
			so a developer can add a guard that proves one (`[diagnostics] checkReport`); `runtimeChecks` auto / all / none
		[POSTPONED - with L18.1] L18.5 The Dev Admin shows the monitors' stops and the flight recorder's values in its log view
		[POSTPONED - after the freeze (D.392)] L18.6 `watch(x)` - the flight recorder on any variable a developer chooses (a new built-in)
		[POSTPONED - with L18.1] L18.7 Tests from the truth table (Runtime_monitors.md section 4 - T1-T8), in both build modes

---

<a id="known-limitations"></a>
## Known limitations (by design for now) [index](#index)
	[ ] A string-holding variable can't reuse the name of one in an enclosing block (clear error)
	[ ] Single-quote comments disabled (clash with char literals) - 8 skipped tests
	[ ] Identifiers ASCII-only unless settings.toml opts in (text and chars are Unicode since 18.3.2b)

		[ ] L16.7 Vectorising loops (ChatGPT, user 2026-11-27): the compiler finds the loops that can safely run as
		[ ] L16.8 Saturating arithmetic (Task 55): a sum past the top stays at the top - for signals, colours, games
			SIMD instructions (several values at once) and emits them - after profiling (L16.0); GCC does some of it
			from the C today (-O2 / -O3)