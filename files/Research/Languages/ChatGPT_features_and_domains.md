# ChatGPT's notes on features, domains and DSLs - reviewed (Task 55)

Reviewed 2026-12-13 (Research R9.11). Sources:
- `Notes/06/Fusion_Language_Feature_Analysis.md` (55.1) and `Notes/06/Fusion_Application_Domains_and_Targets.md`
  (55.2) - ChatGPT, from the user's Mac notes (git-ignored)
- 55.3: Martin Fowler, [Introduction to Domain Specific Languages](https://www.infoq.com/presentations/domain-specific-languages/)
  (JAOO 2006 - the page holds only a summary), his [DSL guide](https://martinfowler.com/dsl.html) and
  [Language Workbenches](https://martinfowler.com/articles/languageWorkbench.html)

ChatGPT saw little of Fusion (CLAUDE.md Rule 3c): its notes are input, not decisions. Each idea gets one verdict:
**built** / **decided** (Fusion has it, or has settled it), **scheduled** (a FEATURES line), **question** (a Q.NNN
for the user), **differs** (Fusion's own decision stands - why), **discard**.

---

## 55.1 Language features

#### Languages to study

25 languages ranked (C, C++, Rust, Go, Java, C#, Python, JavaScript ... COBOL, Verilog) - **decided**: R9 and the
ideas README cover the main ones. Its extra list - Dafny / SPARK (proof), Chapel (parallel), Eiffel (contracts), D,
Odin (data-oriented), Smalltalk (messages), APL / J (arrays), Prolog (logic) - **scheduled** R9.11.

#### Features as settings - group by group

| Group | Its ideas | Fusion |
|---|---|---|
| Memory | model, ownership, borrowing, lifetimes, disposal, arenas, null safety, immutability | **built** - `[memory] ownership` / `assignment` (48, 70.2), borrowing checked (48.2), strict mode's null checks (70.5), `let` / `const`; resources closed by themselves **decided** 43.10; arenas - FSMA (R11). **Differs:** it says GC must never be a setting - Fusion keeps OWNERSHIP first and GC / MANUAL as a project's choice (Task 38, files/Object_Lifetime.md) |
| Types | static / gradual, inference, generics, unions, ADTs, pattern matching, aliases, reflection, multiple dispatch | **built** - static, `let` / `var` (46), generics (33), `match` (18.4), enums with data (47.3); unions - enums carrying data; aliases, reflection - **discard** for now (no need found); multiple dispatch - **discard** (overloading is SYN.025) |
| Objects | interfaces, traits, multiple inheritance, extension methods, properties, overloading, DI | **built** - interfaces with default methods (= traits, 32.5a), properties (68.1); extension methods, overloading - **decided** SYN.025 [DESIGN]; multiple inheritance - **discard** (interfaces instead); DI - a library pattern, not the language. Its "Trait -> Object <- Interface" model is not Fusion's - **differs** |
| Concurrency | threads, tasks, actors, channels, supervision, pools | **decided** - Task 42, services (files/Concurrency.md); its advice - never a thread per service, a bounded pool, backpressure, cancellation, shutdown - is already Fusion's (P1-P11, D.075) |
| Functions | lambdas, closures, generators, lazy, TCO, purity / effects | **built** - lambdas, function values, defaults, named, variadic (18, 33.2e); closures **decided** SYN.028 [POSTPONED]; generators, lazy evaluation, tail calls, effect tracking - **scheduled** L5.10 (to study) |
| Errors | exceptions / Result, contracts, assertions, exhaustive match | **built** - errors as values with `catch` (26, 67), `assert` (62.2), `Result<T, E>` L9.3; contracts - **decided** D.320 |
| Data | overflow, floating point, decimal, rounding, endianness, bit fields | **built** - checked overflow, wrapping on request (47.7), `decimal` / `money` (47.8, 47.2), rounding per operation and `[numbers] rounding` (as it advises - not one global only), `toBytes(bigEndian)`; saturating arithmetic - **scheduled** L16.8; bit fields - HIDL (41) |
| Metaprogramming | macros, comptime, reflection, annotations, custom DSLs | **built** - comptime levels 1-2 (62), annotations (69.1); macros - **discard** (comptime and templates instead - readable code, GOL.007); DSLs - 55.3 |
| Interop / hardware | FFI, C ABI, SIMD, backends, targets | **decided** - spec 191 Interop, HIDL (41), IR and LLVM (40), vectorised loops L16.7 |

#### Organising the settings

- Sections, not one long list of switches - **built** (`settings.toml` sections, files/fusionSettings.xml)
- A misspelled setting, a bad value, a conflict an error, never ignored - **decided** D.076
- Profiles as presets that resolve to visible settings - **decided** for languages: Precepts (SET.025, Task 54); for
  domains (Financial, Embedded ...) - **decided** D.321
- Print the fully resolved settings - **decided** D.322

#### Not configurable

Ownership, scopes, type correctness, diagnostics, module isolation - **differs** in one place: ownership is Fusion's
default and first, but GC / MANUAL remain a project's choice (above). The rest - **decided**: they are fixed rules.

#### An injectable language architecture

`Lang.<language>.Fusion` modules translating other languages into Fusion's tree, syntax kept apart from semantics -
**decided** Task 49 (D.137, D.158, D.165). Its compiler layout (Lexer, Parser, IR, Backend ...) matches the
self-hosted compiler's (Task 28, 35, 40).

#### A feature catalogue and a decision workflow

**Built** - Decisions.md (every feature one line, every decision one row, PROPOSED / ACTIVE), OpenQuestions.md,
FeatureTree.md; AI never changes an accepted decision silently - CLAUDE.md Rule 3b.

---

## 55.2 Application domains and targets

- 44 domains (trading, games, embedded, science, healthcare, requirements ...) - **scheduled** as input to 43.6 (every
  fusionlib module named first): a domain is a library, not new syntax - as its own rule 5 says
- Layers - paradigms, domains, targets, domain modules, optimisation profiles - kept apart; a domain never changes the
  core rules - **decided** (features become settings with safe defaults; the core fixed)
- Domain profiles, composable, per module - **decided** D.321
- Execution targets apart from domains (CPU, GPU, WebAssembly, FPGA) - **decided** SET.020 `[backend]`, HIDL (41)
- Units of measure checked by the compiler (engineering) - **decided** D.323
- A requirements and specification toolchain (requirements, traceability, acceptance) - **decided** D.324
- Decision tables and state machines for business rules - **scheduled** L6.10 (to study with 55.3's DSL answer)
- "A profile never claims compliance" - **decided** in spirit: Fusion never claims what it can't check (D.003)

---

## 55.3 DSLs - Fowler

- A DSL: "a computer language that's targeted to a particular kind of problem"
- **Internal** - the host language used so it reads like a small language (fluent code): the host's tools, editor and
  checks still work; limited by the host's syntax
- **External** - its own syntax and parser (SQL, CSS, regular expressions, make): any form, but no "symbolic
  integration" - a rename in the IDE doesn't reach it, weaker editor and debugger support
- The hard part is a good abstraction - "no harder than API design"
- Language workbenches - a model edited in projectional editors; no standards, lock-in

Fusion so far: internal - sugar that reads as the problem (`'x':'y'` pairs, templates `greet("Ann")`, `1...10 step
2`, `Fusion.Settings`); external - `settings.toml`, HIDL (41). The stance - **decided** D.325.
