# The ecosystem around Fusion - Gemini's six layers, reviewed

Research **R18** (files/FEATURES.md). The user's note of 2026-12-13: Gemini's diagram of everything a language needs
besides its compiler, from the core outward to industry and law. Gemini sees only a small part of Fusion, so this is
input, not decisions (CLAUDE.md Rule 3c).

![Ecosystem architecture](Ecosystem_Architecture.svg)

Contents:
- [Gemini's notes (verbatim)](#gemini-notes)
- [Where Gemini misreads Fusion](#misreads)
- [Each item against Fusion](#against-fusion)
- [What is new - scheduled as R18](#new)

<a id="gemini-notes"></a>
## Gemini's notes (verbatim)

When presenting or planning **FusionCore**, organize the ecosystem into **6 concentric layers** (from the innermost
technical kernel to the outermost socio-legal world):

1. **Layer 1: The Core Specification (Language DNA)** - Formal Grammar (EBNF), Type & Memory Model, ABI/FFI Standards,
   an official Conformance Test Suite so alternative compilers can verify compliance.
2. **Layer 2: Execution Engine & Toolchain** - Intermediate Representation (Fusion IR), Compiler Backends (LLVM,
   Cranelift, WebAssembly, or custom bytecode VM), Runtime System (async task scheduler, memory allocator),
   Cross-Compilation.
3. **Layer 3: Developer Experience (DX) & Tooling** - Language Server Protocol (LSP), Unified CLI & Build System
   (`fusion build`, `fusion test`), Opinionated Formatter & Linter, Debugger (DAP), Profiler, Web Playground / REPL.
4. **Layer 4: Libraries, Frameworks & Distribution** - Standard Library (`std`), a central Package Registry (like
   crates.io or npm), Domain SDKs (Web, AI/ML, Systems, Embedded), AI/LLM Readiness (structured docs and training
   datasets so AI coding assistants write accurate code).
5. **Layer 5: Human, Education & Community** - (the user had: people, community managers, YouTubers, professors,
   students, beginners) Core Maintainers & Contributors, DevRel advocates, conference and hackathon organizers,
   technical writers ("The FusionCore Book", interactive tutorials), senior developers migrating from other languages
   ("FusionCore for Python / C++ devs" guides).
6. **Layer 6: Industry, Legal, Compliance & Governance** - (the user had: industry, laws of specific industries)
   a FusionCore Foundation (non-profit), an RFC process, sponsors; open-source licences (Apache-2.0, MIT), trademark
   for the name and logo, patent grants; certification (ISO / ECMA), safety-critical standards (ISO 26262 automotive,
   DO-178C aerospace, MISRA), sector rules (HIPAA health, PCI-DSS finance); supply chain security (SBOMs, signed
   packages, a security / CVE response team).

<a id="misreads"></a>
## Where Gemini misreads Fusion

- **"Runtime / GC"** - Fusion is ownership first (CLAUDE.md, Object_Lifetime.md); GC is only a project option (Task 38)
- **"Compiler / LLVM", "Bytecode VM", "JIT"** - Fusion compiles to C, then GCC; LLVM is a later backend (Task 40);
  a VM / interpreter is Task 60 and R7, not the main path
- **"Event loop, async scheduler"** - Fusion's concurrency is services and threads (Task 42); async is a service on
  one variable (D.326), not an event loop
- **"FusionCore"** - the name is decided at 1.0 (D.317); FusionCore is the likely one, not settled
- **"BDFL"** - how the project is run is the user's choice, not a given
- **The licence (MIT / Apache-2.0)** - the user chose Apache-2.0 (R18.5)

<a id="against-fusion"></a>
## Each item against Fusion

| Layer | Item | Fusion |
|---|---|---|
| 1 | Formal grammar | files/fusion.ebnf, kept in step by check.py (`ebnf`) |
| 1 | Type and memory model | Ownership.md, Object_Lifetime.md, Task 38, FSMA (R11) |
| 1 | ABI / FFI | R12 (ABI, x86-64), Task 49 (other languages' libraries), L-interop |
| 1 | Conformance test suite | **new - R18.1** (the tests exist, but tied to the Python compiler) |
| 2 | IR, backends | Task 40 (IR, LLVM), R12; WebAssembly for the playground (L15.4) |
| 2 | Runtime | runtime/fusion_runtime.h; services and threads (Task 42), R16 (a million tasks) |
| 2 | Cross-compiling | 40.14 |
| 3 | LSP | 36.5 |
| 3 | CLI and build system | `python main.py`, `run` (Task 58); `console build / run / test / add` (L-line, Compiler_and_Commands.md) |
| 3 | Formatter and linter | **new - R18.2** (warnings exist; no formatter) |
| 3 | Debugger (DAP), profiler | 36.12 (each value of a call chain in the debugger), Task 36 profiling; DAP **new - R18.3** |
| 3 | REPL, playground | R7.3, L15.4 (the compiler in the browser) |
| 4 | Standard library | Task 43 (fusionlib) |
| 4 | Package registry | Task 39 (library trust), 39.7 (versions); a registry **new - R18.4** |
| 4 | Domain SDKs | Task 72 (DSL packages per domain), R8 (libraries) |
| 4 | AI / LLM readiness | `--errors json` (67.2), L2.1 (errors for agents); docs for AI assistants **new - R18.6** |
| 5 | Community, education | the tutorial site (L15.3), courses (L15.2), README; later |
| 5 | Guides for people from other languages | Precepts (Task 54), R9 (pitfalls per language) |
| 6 | Governance | Decisions.md + OpenQuestions.md already work as a small RFC process; a foundation much later |
| 6 | Licence, trademark | Apache-2.0 (R18.5, done); the name (D.317, Task 53) |
| 6 | Industry standards, sector rules | Precepts and domain profiles (54.3), Fusion.Governance (R8.6), R13 |
| 6 | Supply chain | Task 39, R13 (security), R8.7 (signed policy profiles); SBOMs **in R18.7** |

<a id="new"></a>
## What is new - scheduled as R18

- **R18.1 A conformance test suite** - Fusion programs with their expected output and expected errors, not tied to
  the Python compiler: the self-hosted compiler (Task 35) must pass the same suite; examples/ and the
  SYNTAX_REFERENCE programs are its start
- **R18.2 A formatter and a linter** - one standard layout (`fusion format`), so code reads the same everywhere;
  the linter the warnings Fusion already gives, plus style rules as settings
- **R18.3 A debugger through DAP** (Debug Adapter Protocol, as VS Code uses) - with 36.12; GDB on the C for now
- **R18.4 A package registry** - where libraries are published and found, with Task 39's trust rules and signed
  packages; after self-hosting
- **R18.5 The licence** - done 2026-12-13: Apache-2.0 (the user) - LICENSE and NOTICE in the root (the repo had an
  MIT text in README but no LICENSE file); the name's trademark at 1.0 (D.317)
- **R18.6 Docs for AI assistants** - a short, structured description of Fusion (an `llms.txt`-style file, the
  reference sheets) so AI coding assistants write correct Fusion; with L2.1
- **R18.7 Safety standards and SBOMs** - what MISRA C, ISO 26262, DO-178C ask of a language and its compiler, and a
  build's bill of materials (SBOM) - for Precepts (54.3) and R13; long-term
