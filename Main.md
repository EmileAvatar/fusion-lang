[Main](Main.md) | [Spec](files/spec/index.md) | [Decisions >](Decisions.md) <!-- nav -->

# Fusion - Start Here

**What Fusion is for:** a language where each project chooses what it needs - safety, memory
model, concurrency, backend - in `settings.toml`, instead of picking a different language for
each trade-off. Memory-safe by ownership (no GC by default); a million requests on one
machine without data races. Today: a compiler in Python, Fusion -> C -> a native program
(GCC); next a compiler written in Fusion. The full pitch: [README.md](README.md).

This file is the map: every document, one line each. Rules for working on the project:
[CLAUDE.md](CLAUDE.md). A file added, moved or removed is updated here in the same session.

**Read first, by question:** what Fusion has, at a glance -> [FeatureTree.md](FeatureTree.md); what is decided -> [Decisions.md](Decisions.md); what is open -> [OpenQuestions.md](OpenQuestions.md);
what is being worked on -> [files/FEATURES.md](files/FEATURES.md) and [files/taskSummary2.md](files/taskSummary2.md); what works today ->
[files/SYNTAX_REFERENCE.md](files/SYNTAX_REFERENCE.md).

---

#### The root
| File | What it holds |
|---|---|
| [README.md](README.md) | Fusion's goals - never its status |
| [LICENSE](LICENSE) | The licence: Apache License 2.0 (the user, 2026-12-13) |
| [NOTICE](NOTICE) | The copyright notice that goes with the Apache licence |
| [Credits.md](Credits.md) | Credits: the papers kept in full and their licences, articles and videos used, inspirations, tools and libraries, AI assistance |
| [CLAUDE.md](CLAUDE.md) | The rules only, and the few commands used most (loaded every session) |
| [files/Research/Checks/Runtime_monitors.md](files/Research/Checks/Runtime_monitors.md) | Checks at compile time and at run time - prove or check, the progress monitor, the flight recorder (debug only), the truth table (R28, L18) |
| [files/Recursion_template.svg](files/Recursion_template.svg) | The recursion template picture at the top of Recursion.md - each slot coloured, the one frame (after a Gemini diagram) |
| [files/Recursion_split_threads.svg](files/Recursion_split_threads.svg) | A recursion over a million items split among a thread pool - start index, end index, base (future, L17.6) |
| [files/Recursion.md](files/Recursion.md) | Recursion - truth tables of what happens today (each kind, the settings, what is freed), every row run; the gaps found |
| [files/Research/Memory/Nesting_depth.md](files/Research/Memory/Nesting_depth.md) | How deep code may go: both compilers measured, 10 languages' limits, the byte-size setting (Q.262), recursion apart (HP.10) |
| [files/HowToRun.md](files/HowToRun.md) | Every command, the debug logs, what check.py runs, setting up a new machine (from CLAUDE.md, 2026-12-30) |
| [files/DesignPrinciples.md](files/DesignPrinciples.md) | The principles every design keeps to - read before designing (CLAUDE.md Rule 10) |
| [files/ProjectNotes.md](files/ProjectNotes.md) | Project facts (public repo, the name, Maia) and the user's dated notes, each scheduled or reviewed |
| [Main.md](Main.md) | This map |
| [Decisions.md](Decisions.md) | Every feature in one line (`AREA.NNN [STATUS]`) and every decision with its why (`D.NNN`) |
| [OpenQuestions.md](OpenQuestions.md) | Questions not decided yet, each with an example (`Q.NNN`) |
| [FeatureTree.md](FeatureTree.md) | At a glance: what Fusion has and still needs - a simple tree by group, one line per feature |
| [main.py](main.py) / [check.py](check.py) | The compiler's command line / every check, `--status`, `--ship` |

#### Status and planning
| File | What it holds |
|---|---|
| [files/FEATURES.md](files/FEATURES.md) | Every open and postponed task and feature, one line each |
| [files/taskSummary2.md](files/taskSummary2.md) | The active task's plan and the next action |
| [task/featuresArchive.md](task/featuresArchive.md) / [task/taskSummaryArchive.md](task/taskSummaryArchive.md) | Finished tasks: their lines / their detail |
| [task/taskBacklog.md](task/taskBacklog.md) | Tasks not started yet, written up |
| [task/taskSummary.md](task/taskSummary.md) | MVP history (Tasks 1-4) |
| [task/automation.md](task/automation.md) | Commands we repeat / could automate |
| [task/Revisit.md](task/Revisit.md) | Skipped tests and technical debt (old - 2025) |
| [task/selfhost_report.md](task/selfhost_report.md), [task/selfhost_subset.md](task/selfhost_subset.md) | The self-hosting test run (Task 28) |

#### What the language is - reference
| File | What it holds |
|---|---|
| [files/spec/index.md](files/spec/index.md) | The language specification, one topic per file, navigable (Task 51.5) |
| [files/SYNTAX_REFERENCE.md](files/SYNTAX_REFERENCE.md) | What works now, with examples (each becomes a program in [examples/](examples/)) |
| [files/fusion-language-spec.md](files/fusion-language-spec.md) | Moved to [files/spec/](files/spec/index.md) - only "Moved to" notes left (Task 51.5) |
| [files/fusion.ebnf](files/fusion.ebnf) | The grammar - built rules, then the PLANNED ones; synced 2026-11-25, the "ebnf" check keeps the keywords in it |
| [files/tutorial/special/fusion.ebnf.html](files/tutorial/special/fusion.ebnf.html) | The grammar as a page to read (open in a browser): each entry's task, its status in colour, its comment and its rules, with an index - written by tools/ebnf_html.py |
| [files/Compiler_and_Commands.md](files/Compiler_and_Commands.md) | A draft map: every job of the compiler, the `console` app's commands, the IDE and other apps - from 35 languages' tools (to plan what to add) |
| [files/Symbols.md](files/Symbols.md) | Every symbol (`.` `<>` `=` `==` `:` `;` arrows ...) - its job in Fusion and in other languages, the Rust call-chain example explained, the symbols with more than one job (to review - keep syntax consistent) |
| [files/Builtins.md](files/Builtins.md) | Every built-in function and method, and the core types - how each is built (generated) |
| [files/Library.md](files/Library.md) | Fusion's own library modules and their classes, from src/stdlib/ (generated - 71.7c) |
| [files/tutorial/special/FusionTypes.html](files/tutorial/special/FusionTypes.html) | Every type: default, range, size, status (open in a browser) |
| [files/tutorial/special/ArrayCube.html](files/tutorial/special/ArrayCube.html) | An array of 3 dimensions as a cube: which slots `cube[1]`, `cube[][2][1]`, `foreach` and `expand` reach, the flat block (open in a browser, Task 45.16) |
| [files/tutorial/special/DataStructures.html](files/tutorial/special/DataStructures.html) | Reference card: every data structure - which Fusion has, which are coming, how other languages offer them (open in a browser, L15.4) |
| [files/fusionSettings.xml](files/fusionSettings.xml) | Every built project setting: values, default (the master template) |
| [files/tutorial/](files/tutorial/) | The tutorial site (w3schools style, started 2026-11-22): `index.html`, `site.css`, `site.js`, `fusion-code.css`, `tutorial.json`, the plan in [main.md](files/tutorial/main.md); `learn/` (the tutorial), `special/` (`reference.html` - Reference Sheets; ownership, services, HIDL, cross compiler and the reference cards - held there until they have a place in the top bar); checked by the `site` check - [CLAUDE.md](files/tutorial/CLAUDE.md) |
| [files/showcase/](files/showcase/) | A sample showcase - samples of each feature, not the full definition ([CLAUDE.md](files/showcase/CLAUDE.md)): `Fusion_showcase.fusion` (every feature, tagged), `Fusion_template.fusion` (each construct's shape), `Ownership.fusion`, `Interfaces.fusion`, `Events.fusion` (an event, a complete sample - designed), `settings.toml` (every setting, tagged) |
| [files/FusionTemplate.md](files/FusionTemplate.md) | How a .fusion file is laid out |

#### Design documents - one topic each, with truth tables
| File | What it holds |
|---|---|
| [files/Ownership.md](files/Ownership.md) | Moves, borrows, readonly, one writer (Task 48); every rule as code in [files/showcase/Ownership.fusion](files/showcase/Ownership.fusion), for Claude the skill [.claude/skills/fusion-ownership](.claude/skills/fusion-ownership) |
| [files/Object_Lifetime.md](files/Object_Lifetime.md) | When an object is freed; memory strategies; copies |
| [files/Fusion Structured Memory Architecture.md](files/Fusion%20Structured%20Memory%20Architecture.md) | FSMA for readers: the problem, the idea, v1-v4, the kinds of Data Stack, the rules, a Data Stack made by hand, the twelve new kinds proposed (Research R11) |
| [files/Classes.md](files/Classes.md) | Visibility, constructors, static set-up (forms A-C), Default, ToString |
| [files/Strings.md](files/Strings.md) | A string's own settings (Task 71): maxLength in bytes, encoding - the struct and truth tables |
| [files/Value_Structs.md](files/Value_Structs.md) | Structs as the value type, and built-in value structs - money and enums: a complicated thing used as one value; how other languages do it |
| [files/Nullable_Values.md](files/Nullable_Values.md) | Null: `?.`, `??`, number conditions, `length()` on null |
| [files/Arrays.md](files/Arrays.md) | Arrays, Lists, Maps: what each does, when to use it |
| [files/Loops.md](files/Loops.md) | Every kind of loop: the rules (D.374-D.379), a truth table, sample code, how other languages do it |
| [files/Service.md](files/Service.md) | The `service` keyword - the reference |
| [files/Concurrency.md](files/Concurrency.md) / [files/Concurrency_Traps.md](files/Concurrency_Traps.md) | Concurrency: the full write-up / the overview tables |
| [files/Research/Services/Service_Resilience_Recommendations.md](files/Research/Services/Service_Resilience_Recommendations.md) | Research for Task 42: service isolation, resilience and failure containment (the Microsoft 365 outage, a CD/DVD hang) - to study in full first (FEATURES "Research" R1) |
| [files/Research/Services/Fusion_Concurrency_Atomicity_and_Group_Services.md](files/Research/Services/Fusion_Concurrency_Atomicity_and_Group_Services.md) | Why the CPU can pause a thread mid-check, a lock against a service's `run`, group services (ChatGPT, corrected to Service.md - Research R3) |
| [files/Research/Services/Prototype_cost.md](files/Research/Services/Prototype_cost.md) | What a service costs - a plain int, a `service int` by lock and by atomic, one thread and four (42.52e, tools/service_cost.py) |
| [files/Research/Services/Service_Review_Notes.md](files/Research/Services/Service_Review_Notes.md) | A second Claude review of Service.md: the gaps to decide (Research R3) |
| [files/Research/Memory/Points.md](files/Research/Memory/Points.md) | Memory: what an arena is and its speed, Goose (ChatGPT's comparison in the same folder), Fil-C, where Rust is not memory safe, Zig's allocators (Research R6) |
| [files/Research/Money/Money.md](files/Research/Money/Money.md) | Money and decimals: COBOL, C#, Java, Python, SQL (MONEY's flaw), Ada, IEEE decimal; money in practice (ISO 4217, rounding by use, splitting); the preference checked - a long holds money, the steps in between in 128 bits, rates kept exact (Research R10) |
| [files/Research/Memory/Stack_and_enum_layout.md](files/Research/Memory/Stack_and_enum_layout.md) | The stack and large values: each system's stack, how compilers survive deep recursion, enum layouts in Rust, Swift, Zig, C++, OCaml, Java (Research R26, Q.255 - D.405) |
| [files/Research/Memory/GooseVsRust.md](files/Research/Memory/GooseVsRust.md) | ChatGPT: Goose against Rust, then the FSMA follow-up - generation handles, named pools, 12 principles (Research R6.2, R11) |
| [files/Research/Memory/FSMA/DataStructures/](files/Research/Memory/FSMA/DataStructures/DataStructures_Guide.md) | ChatGPT: data structures across languages (sections 1-7) and twelve new Data Stack kinds for Fusion (section 8, its own file) - Research R11.9 |
| [files/Research/Memory/FSMA/FSMA.md](files/Research/Memory/FSMA/FSMA.md) | FSMA, the Fusion Structured Memory Architecture: the abstract of every rule and setting, all proposals (Research R11) |
| [files/Research/Memory/FSMA/Papers/Reading_List.md](files/Research/Memory/FSMA/Papers/Reading_List.md) | FSMA's research papers: a reading list of ten (arenas, regions, Verona, OCaml modes, GPU memory) with a reading order; two in full - When_Lifetimes_Liberate_OOPSLA2026.pdf, Spegion_ECOOP2025.pdf (Research R11.14) |
| [files/Research/Strings/Google_string_types.md](files/Research/Strings/Google_string_types.md) | A configurable string type (Google AI): encodings, header widths, presets, pooling, syntax options, edge cases - for Task 71 |
| [files/Research/Memory/FSMA/MemoryAllocation.md](files/Research/Memory/FSMA/MemoryAllocation.md) / [MemoryAllocationNew.md](files/Research/Memory/FSMA/MemoryAllocationNew.md) | A primer on memory models (stack, heap, GC, counting, ownership, arenas, pools) / the first FSMA sketch: Data Stacks A, B, C (Research R11) |
| [files/Research/Memory/FSMA/MemoryTiers_Gemini.md](files/Research/Memory/FSMA/MemoryTiers_Gemini.md) | Gemini: memory management across languages (one heap, arenas, managed runtimes, game-engine storage) and by machine size - low / standard / high memory settings (Research R11.8) |
| [files/Research/Memory/FSMA/Gemini_FSMA_Review.md](files/Research/Memory/FSMA/Gemini_FSMA_Review.md) | Gemini's FSMA review: rules R1-R3, service-owned stacks, a C bump allocator - what is taken in FSMA.md section 6 (Research R11) |
| [files/Research/Memory/FSMA/images/](files/Research/Memory/FSMA/images/) | The FSMA images: v1 Simple, v2 Complex (the main one), v3 Complex to fix, Hierarchy (where data lives), Register-Only (devices, HIDL) |
| [files/Research/Services/Gemini_Service_Review.md](files/Research/Services/Gemini_Service_Review.md) | Gemini's service review: call cycles, `run` captures, `[blocking]`, timed-out queued requests, group lifetimes, tiers 0-4 (Research R3) |
| [files/Research/ExecutionModels/fusion_programming_execution_models.md](files/Research/ExecutionModels/fusion_programming_execution_models.md) | Ways code is written and run: AOT, script, VM, REPL, notebook, live programming (ChatGPT - Research R7) |
| [files/Research/Libraries/FusionLibraries.md](files/Research/Libraries/FusionLibraries.md) / [NewLibrarys.md](files/Research/Libraries/NewLibrarys.md) | The 21 planned fusionlib modules in one table / three proposed libraries: SourceControl, WorkTracking, Governance (Research R8) |
| [files/Research/Compiler/](files/Research/Compiler/how_c_compiles_to_assembly.md) | From source to machine code (Gemini): how C compiles to assembly; a HIDL compiler - AST, LLVM-style IR, the ABI, x86-64 (Research R12, Tasks 40-41) |
| [files/Research/Compiler/MiniC/MiniC_Summary.md](files/Research/Compiler/MiniC/MiniC_Summary.md) | Mini-C (ChatGPT): a small C-like language with Fusion's ideas, small C compilers to study (chibicc, TinyCC, cproc ...), compiler libraries (re2c, Lemon, Bison, QBE, LLVM) - links restored; the chat in MiniC_QA_ChatGPT.md (Research R12.3-R12.5) |
| [files/Research/Security/Fusion_security_architecture.md](files/Research/Security/Fusion_security_architecture.md) | Security beyond memory safety (ChatGPT): the other 30%, six layers, capability permissions, safe SQL, resource limits (Research R13) |
| [files/Research/Security/VM_Docker_OS_security.md](files/Research/Security/VM_Docker_OS_security.md) | VMs, Docker, a small OS for Fusion and why security tools miss holes (ChatGPT): small systems, a Fusion OS, an OS's twenty systems, untrusted input in the types, a security report (Research R13.5, R13.6, R14) |
| [files/Research/Paradigms/Review.md](files/Research/Paradigms/Review.md) | OOP, ECS and DOD in Fusion - Claude's review: what Fusion has, ECS as a library with builder blocks and notations, the logical view vs a fixed physical layout (Research R19) |
| [files/Research/Languages/Rattle/Rattle_vs_Rust.md](files/Research/Languages/Rattle/Rattle_vs_Rust.md) | The video "Rattle vs Rust" - summary, transcript and the user's two notes (answered in Review.md section 9) |
| [files/Research/Languages/Rattle/Review.md](files/Research/Languages/Rattle/Review.md) | Rattle - Anthropic's verified Rust-like systems language (2026-12-17): how it works, its strengths and limits, Rattle against Fusion, what Fusion can take and not (Research R21) |
| [files/Research/Hardware/TinyTapeout.md](files/Research/Hardware/TinyTapeout.md) | Tiny Tapeout - a small real chip on a shared shuttle: the steps from Verilog to silicon in plain words, its HDL guides summarised, ideas for HIDL, a learning path (Research R20, Task 41) |
| [files/Research/Hardware/Review.md](files/Research/Hardware/Review.md) | The Linear Distributed Processor Module - the user's proposal (`Linear_Distributed_Processor_Module_Proposal.md`) and Gemini's picture (`LDPM_Unrolled_CPU_Gemini.jpeg`): an upright CPU module with spread-out cores; Claude's review - what it means for services, FSMA and HIDL (R20); its second part reviews `Fusion_Configurable_Execution_Architecture_Research.md` - a hybrid CPU with configurable units, configure once and run many times (O / X), research only (R20.9) |
| [files/Research/Hardware/HIDL_Instruction_Sets.md](files/Research/Hardware/HIDL_Instruction_Sets.md) | Should HIDL store instruction sets - yes, as data the compiler reads: three levels, what a description holds, a tiny 8-bit sketch, three stages, formats to study; Intel's manuals and what their terms allow - the PDFs in `Intel_SDM/`, kept for the user, not in git (R20.7-R20.9, Task 41.14) |
| [files/Research/Units/Why_explicit_units.md](files/Research/Units/Why_explicit_units.md) | Why a value's unit is explicit: the Mars Climate Orbiter (lbf s against N s) and the Gimli Glider (litres, pounds and kilograms) - the reason for D.355 |
| [files/Research/Units/ChatGPT_units_list.md](files/Research/Units/ChatGPT_units_list.md) | Units of measure - ChatGPT's first list of kinds and units (`Units.Distance`, `Units.Time` ...) with Claude's notes: ASCII names, a name in two kinds, units that aren't a plain factor (Task 72.11, D.348) |
| [files/Research/Units/Fusion_Units_DSL_Science_and_Engineering_Brief.md](files/Research/Units/Fusion_Units_DSL_Science_and_Engineering_Brief.md) | Units of measure - ChatGPT's brief: SI, prefixes, a catalogue by field, conversions (linear, offset, logarithmic), dimensions, a unit's metadata, extensions - input for future science / engineering libraries (Task 72.11, D.346) |
| [files/Research/Versioning/Fusion_Versioning_and_Manifest_Proposal.md](files/Research/Versioning/Fusion_Versioning_and_Manifest_Proposal.md) / [Review.md](files/Research/Versioning/Review.md) | Versions - ChatGPT's proposal (SemVer, a manifest, build facts, Cargo / npm / Go manifest features) and Claude's review: a version a string, at least major.minor.patch (the user), what is taken now, later and not (Task 72.13); `Sources/` - the SemVer 2.0.0 specification and Cargo's manifest format, kept in full (Credits.md) |
| [files/Research/Paradigms/OOP_vs_ECS_vs_DOD.md](files/Research/Paradigms/OOP_vs_ECS_vs_DOD.md) / [Fusion_OOP_ECS_DOD_Research.md](files/Research/Paradigms/Fusion_OOP_ECS_DOD_Research.md) | ChatGPT: the three ways explained with a game, and a research brief - phases, open decisions, reading list (Research R19) |
| [files/Research/Memory/FSMA/DataStructures/Fusion_FSMA_Unified_Particle_Storage_AoS_SoA_AoSoA.md](files/Research/Memory/FSMA/DataStructures/Fusion_FSMA_Unified_Particle_Storage_AoS_SoA_AoSoA.md) | ChatGPT: AoS, SoA, AoSoA, and the user's 4 x 1000 layout in one allocation - one record by index, SIMD along a row (Research R11.19) |
| [files/Research/Ecosystem/Ecosystem_review.md](files/Research/Ecosystem/Ecosystem_review.md) | The ecosystem around a language (Gemini, with its SVG): six layers from the core to tools, libraries, people and law, each item against Fusion (Research R18) |
| [files/Research/Ecosystem/Tooling_review.md](files/Research/Ecosystem/Tooling_review.md) | The console, packages and swappable toolchains - the video "The President of the C++ Alliance Just Chose Rust" (`Cpp_Alliance_chose_Rust.md`) and ChatGPT's proposal (`Fusion_Research_Proposal_Tooling_Packages_and_Swappable_Toolchains.md`) reviewed: how Fusion's console does better than C++ and Cargo (Research R22) |
| [files/Research/GUI/Review.md](files/Research/GUI/Review.md) | A GUI framework - ChatGPT's proposal (`Fusion_GUI_Framework_Research_Proposal.md`) and the layers picture (`Fusion_Layers.svg`) reviewed: HTML / CSS by default, code-built UI with builder blocks as an option, services for the slow work; for later (Research R23) |
| [files/Research/Testing/Fusion_Error_Taxonomy_and_Testing_Specification.md](files/Research/Testing/Fusion_Error_Taxonomy_and_Testing_Specification.md) | An error taxonomy and testing specification (a draft, the user's) - error kinds, severities, testing techniques, differential testing, release gates; to review after the HP list (Research R25) |
| [files/Research/AI/Review.md](files/Research/AI/Review.md) | AI that can act - six principles (`ai_capability_judgement_and_restraint.md`: capability isn't permission ...) against Fusion: fusionlib.AI, capability permissions, irreversible actions (Research R24) |
| [files/Research/Security/Post_quantum_crypto_agility.md](files/Research/Security/Post_quantum_crypto_agility.md) | Post-quantum cryptography and crypto agility (a video transcript): hybrid key exchange, keys in a vault, the algorithm swappable (Research R13.7) |
| [files/Research/Tools/Seven_free_tools.md](files/Research/Tools/Seven_free_tools.md) | Seven free tools for learners (a video): Compiler Explorer, Exercism, Jupyter, TL;DR ... (Research R12.6) |
| [files/Research/Languages/Three_languages_2030.md](files/Research/Languages/Three_languages_2030.md) | Three languages for 2030 (a YouTuber's view): JavaScript, Go, Rust (Research R9.6) |
| [files/Research/Languages/Fusion_Review_and_Suggestions.md](files/Research/Languages/Fusion_Review_and_Suggestions.md) | Claude Opus 5.6's review of the whole of Fusion (2026-12-25, a chat with the user) - four kinds of setting, a memory table, DSLs, toolchain, document fixes, five questions; input only (Rule 3c) |
| [files/Research/Languages/Core_lang.md](files/Research/Languages/Core_lang.md) | The Core language beside Fusion: its principles, ideas taken (Q.168, Q.169, 39.7), the name (Task 53, R9.10) |
| [files/Research/Languages/ChatGPT_features_and_domains.md](files/Research/Languages/ChatGPT_features_and_domains.md) | ChatGPT's notes on features, domains and DSLs reviewed - each idea's verdict, Q.172-Q.177 (Task 55, R9.11) |
| [files/Research/Languages/DSL/DSL.md](files/Research/Languages/DSL/DSL.md) | DSLs - Fusion's own, `Lang.<language>.Fusion` and a developer's own; internal vs external (R17, for Task 72) |
| [files/Research/Languages/DSL/Sugar_in_other_languages.md](files/Research/Languages/DSL/Sugar_in_other_languages.md) | Syntactic sugar in other languages - general and for a domain (LINQ, builders, F# units, sqlx), what it means underneath (R17) |
| [files/Research/Languages/DSL/Templates/README.md](files/Research/Languages/DSL/Templates/README.md) | Template files sample (72.14 idea): an invoice as an XML and an HTML template with Fusion code inside, and the output each makes |
| [files/Research/Languages/DSL/ChatGPT_domains_prompt.md](files/Research/Languages/DSL/ChatGPT_domains_prompt.md) | A prompt for ChatGPT: each domain's words, units, rules and standards for DSL packages (R17.6) |
| [files/Research/Languages/DSL/Fusion_DSL_Domain_Research_R17.6.md](files/Research/Languages/DSL/Fusion_DSL_Domain_Research_R17.6.md) | ChatGPT's answer: 26 sub-domains - words, units, rules, standards, pitfalls, a build order (R17.6, reviewed in DSL.md) |
| [files/Research/Languages/DSL/ChatGPT_DSL_Scaffolding_Review.md](files/Research/Languages/DSL/ChatGPT_DSL_Scaffolding_Review.md) | ChatGPT's review of the DSL scaffolding (2026-12-24) - reviewed in Scaffolding_Review.md |
| [files/Research/Languages/DSL/Scaffolding_Review.md](files/Research/Languages/DSL/Scaffolding_Review.md) | Claude's review of it: what Fusion has, where it misreads, gaps G1-G5 for Task 72 (notation errors, `--expand`, several validation errors, deprecated notations, DSL tests) |
| [files/Research/Languages/Five_levels_of_Cpp.md](files/Research/Languages/Five_levels_of_Cpp.md) | The 5 Levels of C++ (a video): why Fusion must be simple to use (Research R9.7) |
| [files/Research/Strings/Learn_C_before_too_late.md](files/Research/Strings/Learn_C_before_too_late.md) | Learn C before it's too late (a video): memory, pointers, C strings and Heartbleed; the user's string notes (Research R9.8) |
| [files/Research/Strings/String_size_and_limits.md](files/Research/Strings/String_size_and_limits.md) | A string's size and limits in other languages and databases - the units, what goes wrong, best practice (Research R9.9, Q.167) |
| [files/Research/Services/Partitioned_Resource_Management.md](files/Research/Services/Partitioned_Resource_Management.md) | Partitioned Resource Management - one resource split among worker services, the centre asked only to hand out, take back or settle; an optional advanced capability (another AI - Research R15) |
| [files/Research/Services/Million_tasks_memory.md](files/Research/Services/Million_tasks_memory.md) | How much memory a million tasks take in 7 languages (a video on a blog's benchmark) - Tokio lowest; the number for Fusion's services to beat (Research R16) |
| [files/Research/Services/Transactions.md](files/Research/Services/Transactions.md) | Transactions - a rough draft, not designed: a `Transaction` interface, `transaction(t).run` and `service transaction(t).run`, how SQL and other languages handle failures and rollback, open questions (FEATURES 42.29, 42.43, R11.13) |
| [files/Research/Memory/FSMA/Goose_explained.md](files/Research/Memory/FSMA/Goose_explained.md) | Goose explained (a video's summary and transcript): data stacks, bump allocation, relative offsets, trade-offs (Research R11.11) |
| [files/Research/Memory/FSMA/Goose_vs_Rust_vs_Cpp.md](files/Research/Memory/FSMA/Goose_vs_Rust_vs_Cpp.md) | Goose vs Rust vs C++ (a video): Goose's memory, its benchmarks and their limits (Research R11.11) |
| [files/Research/Memory/FSMA/DataStructures/FSMA_Data_Structure_Research.md](files/Research/Memory/FSMA/DataStructures/FSMA_Data_Structure_Research.md) | FSMA - a research brief on Data Stacks and data structures (ChatGPT): the truth table's fields, a catalogue, settings, questions (Research R11.16) |
| [files/Research/Languages/Four_uncommon_languages.md](files/Research/Languages/Four_uncommon_languages.md) | Gleam, Onyx, Lobster, Mojo - a short (Research R9.5) |
| files/Research/RustZig/Systems Language Design Comparison.docx | Gemini: C++, Goose, Rust and Zig compared for designing Fusion - lessons for Fusion (Research R4.7) |
| [files/Research/RustZig/Points.md](files/Research/RustZig/Points.md) | Rust and Zig: the points for Fusion, `comptime`, and the pitfalls of a rewrite in Rust (RustPitfalls.md, section 6) - from two YouTube transcripts and a ChatGPT comparison in the same folder (Research R4) |
| [files/Fusion_Multi_Language_Compiler_Architecture.md](files/Fusion_Multi_Language_Compiler_Architecture.md) | `Lang.<language>.Fusion` modules (Task 49) |
| [files/Fusion_Hardware_Interface_Definition_Language_HIDL.md](files/Fusion_Hardware_Interface_Definition_Language_HIDL.md) | HIDL - hardware description (Task 41) |
| [files/Literals.md](files/Literals.md) | Ways to write values directly - a proposal only |

#### Ideas, reviews and background - not decisions
| File | What it holds |
|---|---|
| [files/FutureFeaturesCaution.md](files/FutureFeaturesCaution.md) | Read before picking a future feature |
| [files/future/index.md](files/future/index.md) | Ideas not decided or scheduled yet, one topic per file, navigable (Task 51.5b) |
| [files/FutureFeatures.md](files/FutureFeatures.md) | A table of where each old section went in files/future/ |
| [files/FutureFeatures Add Later.md](<files/FutureFeatures Add Later.md>) | A checklist of what may be missing (ChatGPT) |
| [files/Fusion_Memory_Ownership_and_Services.md](files/Fusion_Memory_Ownership_and_Services.md) | A review of memory, ownership and services (ChatGPT) |
| [files/Programming Languages Pain points.md](<files/Programming Languages Pain points.md>) | Why 30 languages were made; what each domain needs |
| [files/Fusion_domain.md](files/Fusion_domain.md) | A map of Fusion's whole feature domain |
| [files/Fusion Ecosystem Map.md](<files/Fusion Ecosystem Map.md>) | The wider ecosystem (ChatGPT, to review) |
| [files/OtherFusionLanauge.md](files/OtherFusionLanauge.md) | The other language called Fusion (fusion-lang.org) |
| [files/DocumentationSystemProposal.md](files/DocumentationSystemProposal.md) | The documentation system proposal (Task 51) |
| [files/ASTs.md](files/ASTs.md) | What an abstract syntax tree is |
| [files/TestDriven Development and specialised testing.md](<files/TestDriven Development and specialised testing.md>) | TDD and testing one function across implementations |
| [files/dbcontext.md](files/dbcontext.md) | A database of task context for AI agents (future idea) |
| [files/fusion-devcontainer.md](files/fusion-devcontainer.md) | A Docker development environment (future project) |
| [files/notes.md](files/notes.md) | Early notes with IGNORE / PLANNED / DONE sections |
| [files/reviews/](files/reviews/) | Reviews by ChatGPT, Claude, Gemini |

#### Older documents - kept for history, may be out of date
| File | What it holds |
|---|---|
| [files/README.md](files/README.md) | The old documentation index (2025) |
| [files/fusion-strict.md](files/fusion-strict.md) | Strict mode (2025) |
| [files/fusion-threading-concurrency.md](files/fusion-threading-concurrency.md) | Threading (2025) - replaced by [files/Concurrency.md](files/Concurrency.md), [files/Service.md](files/Service.md) |
| [files/fusion_specs.md](files/fusion_specs.md), [files/json/](files/json/) | JSON configurations and templates (2025) |
| [files/fusion-overview.yaml](files/fusion-overview.yaml) | An overview in YAML (2025) |
| [files/fusion-planning.md](files/fusion-planning.md), [files/fusion-summary.md](files/fusion-summary.md) | Historical snapshots of progress |
| [files/archive/](files/archive/) | Merged-away plans and specs |
| [files/reports/verification_report.md](files/reports/verification_report.md) | Written by [tests/verify_examples.py](tests/verify_examples.py) |

#### Code
| Folder | What it holds |
|---|---|
| [src/](src/) | The compiler - [src/CLAUDE.md](src/CLAUDE.md) explains the pipeline; each subfolder's [CLAUDE.md](CLAUDE.md) has one line per file |
| [runtime/](runtime/) | The C run-time (`fusion_runtime.h` is generated) |
| [selfhost/](selfhost/) | The compiler written in Fusion (Task 28, 35) |
| [tests/](tests/) | The test suite; [examples/](examples/) - example programs with expected output, in numbered topic folders (`01_basics` ... `13_projects`) |
| [tools/](tools/) | Helper scripts (`patch.py`, `builtins_doc.py`, `example_files.py` - where the examples live, `debug_log.py` - the debug logs in the git-ignored `logs/` (67.4), Windows preview); `tools/linux/` - the checks on Linux in Docker or WSL (`linux_check.py`, Rule 0b); [tools/debugger/](tools/debugger/README.md) - the Dev Admin: what is running, the logs, every command a button, CPU, memory and the memory trail (35.18, spec 171); [tools/editors/](tools/editors/README.md) - syntax highlighting for VS Code and Sublime Text (Task 36), Fusion's colours in `colors.json` - four themes, colour-blind safe ones too (36.8); [tools/claude_status/](tools/claude_status/README.md) - Claude usage and task progress in VS Code's status bar (Rule 9) |
| [debug/](debug/) | Old debug scripts |
| [Notes/](Notes/) | Internal discussion and sources - not in git |
| [files/requirements.txt](files/requirements.txt) | Python packages to install |

[Main](Main.md) | [Spec](files/spec/index.md) | [Decisions >](Decisions.md) <!-- nav -->
