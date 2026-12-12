# The Core language - compared with Fusion (Task 53)

Read 2026-12-12 (Research R9.10). Sources:
- https://core-lang.dev - the home page, [design](https://core-lang.dev/design.html), about, overview, status
- https://codeberg.org/core-lang/core - the code (Rust), its README

Only the pages and the README were read, not the source. Core is input, not decisions (CLAUDE.md Rule 3c).

---

## What Core is

- "A simple, modern and highly-polished programming language" - derived from Dora (by dinfuehr), renamed Core and
  relicensed on 2026-10-29
- Written in Rust; compiles to bytecode (a `Bytecode` type, `core-asm`; the repo is tagged `jit` and
  `garbage-collection` - neither stated on its pages)
- Status: "work in progress", version 0.1.0, no releases; the language design "done, ongoing improvements"; the
  compiler and runtime "works"; a package manager, language server, doc generator and debugger "to do"
- Licence: the code EUPL-1.2 (Dora's part MIT); the old website repo MIT (archived 2025-02-18, moved to Codeberg)
- Shape: `class`, `value` (a value type), `union Pet of Cat, Dog`, `trait`, generics in `[ ]` (`List[T]`,
  `Map[K, V]`), `Option[T]`, `Result[T, E]` (Pass / Fail), lambdas `|p| ...`, `$name` in strings

---

## Its principles beside Fusion's

Each of Core's principles in one line: **same** (Fusion does the same), **differs** (with Fusion's reason), or
**idea** (worth taking - scheduled below).

| Core | Fusion | Verdict |
|---|---|---|
| Simplicity - a language "content with itself", not one that keeps adding features | GOL.007 a simple working language first, advanced after; GOL.006 features become settings | differs - Fusion grows, but each feature is a setting with a safe default, so a project stays as small as it wants |
| Consistency - "always rules" over "almost rules"; each symbol one role (`.` selects, `=` assigns, `:` ascribes, `@` annotates) | `:` has about nine roles today (below) | **idea** - D.318 (53.3) |
| Readability - read left to right, few precedence levels; "every definition starts with a keyword" | `void function main()`, `string name = ""` - the type first, as C, Java and C# (D.002 familiar defaults) | differs - familiar to C-family developers; `function` already marks a function |
| Compatibility - "the least painful time for a breaking change is now" | D.316: the rename and 1.0 later; the fully self-hosted compiler 0.25 | same before 1.0; **idea** for after - D.319 |
| Performance - "no language features that introduce a slow-path" | only what is used pays (a string limit only on a marked local, 71.1b); as fast as C (CLAUDE.md) | same - Fusion's "pay only where used" |
| Minimal - no modifiers, no exceptions, no null, no statics, no collection literals, no implicit conversions, no overloading | visibility (32.2h), try / catch errors (26), nullable types with `?.` (30, 52), statics (32.2c), `[1, 2]` literals | differs - each is familiar (D.002) and safe by its own rules: a null is checked (strict mode, 70.5), an error is handled or passed on |
| No null pointers - `Option[T]` | `T?`, `?.`, `??`, a null a NullError when not checked (Rule 4b) | differs - the same safety, the familiar shape |
| No exceptions - `Result[T, E]` | errors as values passed up, `catch` (Task 26, D.268-D.270); `Result<T, E>` Later (L9.3) | close - already scheduled (L9.3) |
| Typed - "all operations used need to be declared" | generic conditions (33.2d), interfaces (32.5) | same |
| Expressions, not statements | a match that gives a value (46), `? :` | partly - enough for now |
| Modules named by reverse domain, a `module.core` manifest with a version (not built yet) | `module Fusion.Currency` from the folder (57.5); `[libraries]` (57.3); a library checked by its signature (GOL.008, Task 39) | **idea** - a library's version, Task 39 (39.6) |
| Accessible - "safe, small, hackable, open source" | the same aims; the repository public | same |
| A status page - each part of the project "done / works / to do" | FeatureTree.md, FEATURES.md | same |

### `:` in Fusion today (for Q.168)

The parser reads `:` as: `? :`; a replacement pair `'x':'y'` (71.2d); a growable array `int:[2][3]`; a function
type's result `(int, int): int` (beside `->`); a one-line function `int function add(int a, int b) : a + b`; a
lambda's parameters; a loop label `outer: for` (56.3); a match case's value `case 1: "one"`; a property's type
`property Name: string` (68.1); a type parameter's condition `<T : Vehicle>` (beside `extends`); planned - a pattern in
interpolation `{value:pattern}`.

---

## Ideas worth taking - scheduled

- **Few roles per symbol** (Core's "always rules") - D.318 (Q.168 A): a table of every symbol's roles (53.3), a new
  role approved first; `:` preferred to `=>` / `->` - the same `:` in each place reads the same
- **Breaking changes** - D.319 (Q.169 A): no versions until fully self-hosted (0.25); then a program names its
  version, as Rust's editions
- **A library's version** - 39.6: a library states its version, a program the versions it accepts (with Core's
  manifest in mind, and Go / Cargo); checked as a library's signature is (GOL.008)

Not taken: generics in `[ ]` (Fusion `< >`, familiar), `|p|` lambdas, no statics / overloading / collection
literals (Fusion keeps the familiar forms - D.002), bytecode (Fusion compiles through C - GOL.002).

---

## 53.2 The name

- Core uses none of "Fusion", "FusionCore" or "CoreFusion" - its names are `core`, `core-asm`, `core-parser`,
  `module.core`; "Core" is a common word, so beside it **FusionCore and CoreFusion don't clash with Core**
- No programming language is called FusionCore or CoreFusion (web search, 2026-12-12)
- **FusionCore is used** by other software, none a language:
  - Photon's **Fusion Core** - the C++ networking SDK at the heart of Photon Fusion 3 (games) - the closest: a
    developer tool, well known in game development
  - `fusioncore` - a ROS 2 sensor-fusion package (robots); FusionCore - an Android runtime of a game launcher;
    a Minecraft mod; `fusion-core` on npm (Fusion.js); a Fallout game item
- **CoreFusion:** nothing found
- So (D.317, the user): FusionCore the most likely name at 1.0 - the logo a crane lifting C (Fusion replacing C, or
  hoisting C with a new language - samples in Notes/icons examples); checked for legal issues before 1.0 (trademarks,
  domain, packages, Photon's Fusion Core), another name chosen if there are any; CoreFusion - nothing uses it
