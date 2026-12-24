# Review - ChatGPT's "Fusion DSL Scaffolding - Review and Recommendations" (2026-12-24)

Claude's review of [ChatGPT_DSL_Scaffolding_Review.md](ChatGPT_DSL_Scaffolding_Review.md), against what Task 72 has
built and decided. ChatGPT saw only part of Fusion (CLAUDE.md Rule 3c) - its advice is input; Fusion's decisions
(D.325-D.384) go first. Each point was checked in the compiler or the decisions on 2026-12-24.

Contents:
- [1. Verdict](#1-verdict)
- [2. What Fusion already does - the review asks for it](#2-what-fusion-already-does---the-review-asks-for-it)
- [3. Where the review misreads Fusion](#3-where-the-review-misreads-fusion)
- [4. Gaps worth acting on now](#4-gaps-worth-acting-on-now)
- [5. Worth doing later](#5-worth-doing-later)
- [6. Not for Fusion](#6-not-for-fusion)

---

## 1. Verdict

A sound review, and mostly a confirmation: its central rule - every DSL becomes Fusion's own tree, checked and
compiled like any Fusion code, never a backend of its own - is Fusion's design already (D.328-D.332). Most of its
"formalise these" list is built (section 2). Its real value is a short list of gaps in **developer experience** -
what a DSL author and user see when something goes wrong (section 4): five small items Task 72 can take now.

---

## 2. What Fusion already does - the review asks for it

| The review asks for | Fusion has it | Where |
|---|---|---|
| Six levels as capabilities a DSL combines, not stages | yes - a package takes what it needs | DSL.md, D.328 |
| Every DSL becomes the common AST - no backend of its own | yes - a notation becomes Fusion's tree while parsing; a grammar module (level 5) gives Fusion's tree too | src/parser/sugar.py, D.331 |
| Structured expansion, not text replacement | yes - a hole takes one value (or `{x...}` a whole expression), the match becomes an AST node, checked as ordinary Fusion | spec 150, D.336 |
| Typed holes - `amount` must be money | yes - `{amount: money}`, the type checker deciding what the parser can't | 72.15, D.336 |
| Notations scoped to the importing file | yes - `import dsl X` gives its sugar to that file only | D.332 |
| Syntax imports apart from dependencies; no transitive syntax | yes - `import` gives the code, `import dsl` the sugar too; a library's own `import dsl` stays in its files | D.332 |
| No silent pick between two notations; import order never decides | yes - two matches a compile error naming both; the longest match wins first | spec 150, D.337 |
| A notation clashing with Fusion's own syntax or a name - a clear error | yes - a pattern word that is a name in the file, an error naming both | spec 150 |
| Errors at the original DSL line, never in generated code | yes - the line and column of the use (`main.fusion:4:18`) | checked 2026-12-24 |
| Builder validation when the block ends | yes - `implements Built`, `validate()` run as each builder block ends, nested inner first | 72.10, D.342-D.344 |
| Values checked by type in a DSL as anywhere | yes - widening allowed, narrowing an error; `exact` | 72.12, D.357-D.360 |
| Checked text (SQL, coupon codes) - the type decides | decided, planned after self-hosting | D.330, 72.4 |
| A grammar of its own, one mechanism for `Lang.X.Fusion`, HIDL and DSLs | decided, planned | D.331, 72.5 |
| Compile-time execution restricted, by permission | decided - `[dsl] allowed`, comptime limits (no files, network, clock) | D.332, D.239, 72.6 |
| Package versions pinned; a library's version checked | yes - `package.toml`, `[libraries] X = { version }` | 72.13, D.361-D.365 |
| Units and dimensions | yes - kinds, combined kinds, temperatures | 72.11, D.347-D.373 |
| `500m` money against `m` metres | settled - units only in `<>` (`500.0<m>`), `500m` stays money; no magnitude suffix exists | D.349 |
| Domain standards (ISO 20022, FHIR, FASTA ...) kept out of the core | yes - domain packages after 1.0, with experts | D.346 |

---

## 3. Where the review misreads Fusion

- **"An extension API, versioned on its own"** - Fusion has no separate extension API to version: a DSL is written
  in Fusion itself (a `notation` line, a class with methods, `implements Built`), so the language's version is the
  DSL framework's version (D.366: Fusion's own libraries take the language's version). A separate API version makes
  sense only for grammar modules (72.5), when they are built
- **"Diagnostics with the DSL package's version"** - the package's version is known (72.13), but naming it in every
  error adds noise; worth it only in a conflict between two packages (section 5)
- **"Tooling metadata from each package"** - the editors' grammar is generated from the compiler (`tools/editors/`);
  a package's own words highlighted waits for the IDE (Task 36), not a format of its own now
- **"Semantic definitions apart from syntax"** (its section 11) - Fusion already splits them: the notation is the
  syntax, the class and its methods the meaning, an interface the contract with a swappable implementation (D.001,
  "program to an interface"); nothing new to build

---

## 4. Gaps worth acting on now

Small, each a sub-task of Task 72 - proposed, not scheduled yet:

| # | Gap (checked 2026-12-24) | Proposal |
|---|---|---|
| G1 | A notation's error speaks of the code it became: `Discount d = "ten"% over 100m` gives "Argument 1 to 'Pricing.Discount' (field 'percent'): expected int, got string" - the user never wrote `Discount(...)` | name the notation and its hole: "`{percent}% over {over}` (Pricing): {percent} takes an int - got string"; the expanded call only as a second line |
| G2 | No way to see what a notation became | `python main.py app.fusion --expand` - each notation used, its line, and the Fusion it became (`10% over 100m` -> `Discount(10, 100m)`); builder blocks too (`j.debit(...)`) |
| G3 | `validate()` gives one Error - a builder with three mistakes shows the first only | `validate()` may report every problem at once (a List of them, or an Error holding several); warnings too - a question (Q) when built |
| G4 | A notation can't be phased out | `@deprecated("use ...")` on a notation line (69.1's annotation) - a warning at each use |
| G5 | No test support for a DSL author | a way to test that a pattern expands to the Fusion expected, or fails with the message expected - with the testing task (TDD document), or a small `expectExpansion` helper |

G1 and G2 matter most: the review's strongest point is that a DSL is only as good as its error messages.

---

## 5. Worth doing later

- Several DSL packages working together (Accounting + Tax + Payroll) - an example project once a second toy package
  exists; the conflict rules already hold
- A conflict message naming each package's version (G1's wording, extended) - with the package registry (Task 39)
- Error recovery inside a DSL block - with the parser's error recovery generally (Task 67)
- Internationalised terms (user-facing words apart from identifiers) - after 1.0
- Provenance - which package and rule produced a value - for regulated and scientific domains, after 1.0 (D.346)
- Caching parsed packages - when compile time shows a need (the performance rule: only what hinders the build)

---

## 6. Not for Fusion

- **Unrestricted compile-time metaprogramming** - the review agrees; Fusion keeps it out (D.332, D.239)
- **A parser per DSL** - levels 1-4 need none; level 5 only where a domain truly needs its own grammar (D.331)
- **A backend per DSL** - every DSL becomes Fusion's tree (D.328)
- **Capital letters to tell `500M` (million) from `500m` (money)** - Fusion has no magnitude suffixes, and a unit is
  written in `<>` (D.349)
