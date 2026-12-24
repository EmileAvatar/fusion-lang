# Fusion DSL Scaffolding — Review and Recommendations

**Purpose:** Architecture review of the framework that will let Fusion developers and third-party library authors create domain-specific languages (DSLs). This document focuses on the scaffolding, not the future domain libraries themselves.

## 1. Executive summary

Fusion should provide a **language-extension framework**, not a fixed collection of domain-specific syntax features.

The objective is to let library developers define domain vocabulary, notation, builders, checked text, validation rules and, where necessary, independent grammars—without requiring the Fusion language designer to add new syntax to the core language for every domain.

> Fusion defines the rules and infrastructure for extending the language. DSL developers define the extensions. Application developers import and use them.

This creates three groups:

- **Fusion developers:** Build the compiler, extension APIs, common representations, diagnostics and tooling interfaces.
- **Library/DSL developers:** Build domain-specific types, syntax, validation and implementations.
- **Application developers:** Use those DSLs to express application logic in the language of their problem domain.

The central architectural rule is that DSLs converge into Fusion's common AST/IR and compiler pipeline. A DSL should not need its own independent backend.

## 2. Existing Fusion direction

The supplied DSL design already establishes useful foundations:

- Fusion translates readable source into an AST, then generated C and ultimately machine code.
- Other language front ends, such as `Lang.<language>.Fusion`, can translate another language into Fusion's representation.
- External formats and languages such as settings files and HIDL can use dedicated front ends.
- Developer-created DSLs can add domain-specific language constructs.
- A DSL package can combine domain types, notation, builders, checked text and an optional grammar.
- DSL notation maps to ordinary Fusion constructs and receives normal Fusion type and semantic checking.
- DSL imports are scoped to the importing source file by default.
- Reverse-organisation package naming helps avoid collisions.
- Conflicting notation must not be selected silently.
- Compiler-time extension execution must be controlled and restricted.

### The six DSL levels

Keep the six levels as capabilities that a DSL can combine, not mandatory implementation stages.

| Level | Capability | Description | Example |
|---|---|---|---|
| 1 | Domain vocabulary | Types, enums, functions and domain names | `money`, `Distance`, `Discount` |
| 2 | Notation / syntactic sugar | Concise expressions mapped to ordinary Fusion | `10% over 100m` |
| 3 | Builders | Structured blocks that construct values | `rules { ... }` |
| 4 | Checked text | Text validated according to its receiving type | SQL, coupon formats |
| 5 | Independent grammar | A dedicated grammar translated into Fusion's representation | HIDL, specialist rules |
| 6 | DSL package | An importable package combining the other capabilities | `import dsl Finance.Accounting` |

Examples:
- A logging DSL may need levels 1 and 2.
- An accounting DSL may need levels 1, 2, 3 and 4.
- A state-machine DSL may need levels 1, 3 and 5.
- A scientific DSL may need domain types, units, builders and checked notation.

Do not require every DSL to implement all six levels.

## 3. Target architecture

```text
                    Fusion Compiler Core
       Lexer / Parser / AST / Types / Semantic Checks
              Diagnostics / Optimisation / Codegen
                              |
                              v
                 Fusion Language Extension API
                              |
          +-------------------+-------------------+
          |                   |                   |
          v                   v                   v
      Notation             Builders          Checked Text
      Framework            Framework          Framework
          |                   |                   |
          +-------------------+-------------------+
                              |
                    Grammar Extension API
                              |
                              v
                 Common Fusion AST / IR
                              |
                              v
                 Existing Fusion Compiler
                              |
                              v
                  C / Native / Other Backends
```

DSL packages and ordinary libraries can share package infrastructure, dependency management, versioning and build tooling. However, they should remain distinct concepts:

- An ordinary library provides functionality.
- A DSL package additionally contributes syntax, language interpretation or compiler-recognised validation to importing source files.

### Core architectural rule

All DSL constructs should become a representation Fusion understands. This allows the same compiler services to work across core Fusion and DSL code:

- Type checking
- Ownership and lifetime checks
- Semantic validation
- Optimisation
- Diagnostics
- Debugging and source navigation
- Code generation

A DSL should normally have its own front end or extension definitions, not its own backend.

## 4. DSL extension API

A DSL author should not need to understand or modify Fusion's internal compiler implementation. Fusion should expose a stable, documented extension API.

| Extension point | Responsibility |
|---|---|
| Type definitions | Define domain-specific types and type relationships |
| Units and dimensions | Define units such as metres, kilograms and domain-specific quantities |
| Notation definitions | Define domain-specific textual patterns |
| Builder definitions | Define structured blocks and construction behaviour |
| Text validators | Validate text assigned to domain-specific types |
| Grammar providers | Supply a grammar for a specialist language |
| Semantic validators | Check domain-specific rules and constraints |
| AST mappings | Map DSL constructs into Fusion's common representation |
| Diagnostics | Produce domain-specific errors and warnings |
| Tooling metadata | Supply highlighting, completion, documentation and navigation information |
| Standards adapters | Read or write external domain formats and standards |

### API stability

Version the extension API independently from the language syntax and internal compiler implementation. Otherwise, an internal compiler refactor could break every third-party DSL package.

Define:
- Supported extension API versions.
- Compatibility rules between Fusion compiler versions and DSL packages.
- Deprecation policy for extension points.
- Migration guidance for breaking changes.
- A way for packages to declare supported framework versions.

## 5. Notation expansion: prefer structured expansion

The existing notation mechanism maps a pattern to ordinary Fusion. This is a good starting point. The long-term target should be structured expansion rather than unrestricted text replacement.

```fusion
notation debit {account} {amount} :
    JournalEntry.debit(account, amount)
```

The compiler should understand that:
- `account` is an expression or specifically constrained value.
- `amount` must satisfy the expected money type.
- The expansion produces an ordinary Fusion call or equivalent structured representation.
- Normal type and semantic checking apply.
- Diagnostics can point back to the original DSL expression.

Unrestricted text replacement can become fragile: nested expressions, precedence, overlapping replacements and error locations become difficult to manage.

Each expansion should preserve:
- Original source file, line and column.
- DSL package identity and version.
- The notation declaration responsible for the expansion.
- The generated Fusion representation.
- A traceable relationship between original and expanded nodes.

Developers should be able to inspect the expanded Fusion representation when debugging.

## 6. DSL scope and conflict management

The current implementation already addresses important conflicts, including overlapping notation patterns and collisions with ordinary Fusion syntax. Formalise and extend those rules:

1. Notations are scoped to the importing file by default.
2. A DSL package explicitly declares which names and notations it exports.
3. Two DSL packages cannot silently claim the same notation.
4. Import order must never silently determine which notation wins.
5. A notation conflicting with ordinary Fusion syntax produces a clear diagnostic.
6. Nested DSL scopes have predictable rules.
7. A DSL cannot silently change the meaning of existing Fusion expressions.
8. Transitive DSL imports do not automatically inject syntax into every consumer.
9. Explicit qualification or aliasing is available where it resolves a genuine conflict.
10. Diagnostics identify the packages that introduced conflicting declarations.

### Transitive imports

If library A depends on DSL B, importing library A should not necessarily import DSL B's syntax into the consumer's source file. Dependencies and syntax imports are different concerns. Keep them separate unless a package explicitly declares that a DSL dependency must be exposed.

## 7. Diagnostics and source mapping

This is essential for a usable DSL framework.

Example:

```fusion
import dsl Finance.Accounting

journal "Monthly Sales" {
    debit Cash 500m
    credit Sales 450m
}
```

A useful diagnostic:

```text
Accounting Error:
Journal does not balance.

Expected debits: 500m
Actual credits: 450m
Difference: 50m

Source: monthly_sales.fusion
Line: 5
```

It must not report an error in generated internal Fusion code.

Diagnostics should preserve:
- Original source location.
- DSL package and version.
- DSL-specific error code, where appropriate.
- Clear description of the problem.
- Relevant expected and actual values.
- Related source locations.
- The expansion or rule responsible.
- A suggested correction, where reliable.

Provide a compiler or IDE facility to inspect original DSL source, expanded Fusion, source relationships and validation steps.

## 8. IDE and language tooling

Define a common tooling interface even if the full IDE implementation comes later.

| Capability | Purpose |
|---|---|
| Syntax highlighting | Recognise DSL-specific words and notation |
| Autocomplete | Suggest domain-specific functions, types and expressions |
| Error highlighting | Show parsing and semantic errors |
| Go to definition | Find the declaration behind a DSL construct |
| Hover documentation | Explain a domain-specific expression |
| Formatting | Format DSL blocks consistently |
| Debugging | Relate generated code to original DSL source |
| Documentation generation | Generate reference documentation from declarations |
| Rename support | Rename DSL-defined symbols safely |
| Find references | Locate uses of a symbol or notation |

DSL packages should provide metadata for these capabilities without implementing a separate IDE.

## 9. Validation at the correct stage

Not every DSL rule can be checked at the same time.

| Stage | Example |
|---|---|
| Parsing | Is the expression grammatically valid? |
| Compile-time type checking | Is this a money value rather than a string? |
| Compile-time semantic checking | Does a journal balance when all required values are known? |
| Runtime validation | Does the customer's account actually exist? |
| External validation | Does submitted data comply with an external service or standard? |

A DSL should declare which stage its checks require. The compiler must not claim that a runtime or external condition has been verified at compile time.

### Builder validation

The existing `Built` pattern, where a builder validates the constructed object when its block ends, is a useful foundation. Formalise:
- When validation is invoked.
- Whether validation is compile-time or runtime.
- How nested builders are validated.
- How multiple errors are reported.
- Whether validation can return warnings as well as errors.
- How validation results are represented.
- Whether a partially built value can exist after validation fails.

## 10. Money and literal notation

Fusion's money suffix needs explicit documentation.

```fusion
money amount = 500m
```

means **500 money units**, not 500 million. The `m` is a money/type-domain suffix, not a magnitude multiplier.

Recommended rules:
1. Every literal suffix has one explicitly defined meaning.
2. Packages document their literal suffixes, units and accepted forms.
3. A notation cannot be silently reinterpreted by another imported DSL.
4. If a notation has different meanings in different domains, the compiler requires an unambiguous context or explicit alternative.
5. Currency remains part of the money value's type or value semantics.
6. A bare number must not silently become a particular currency unless Fusion's money rules explicitly define that behaviour.

For example, `money price = 500m` means a money value of 500 units. The applicable currency must be established according to Fusion's money rules.

If a financial DSL wants `500M` to mean 500 million, it should declare that separately rather than changing the meaning of `500m`.

**Recommendation:** Keep magnitude suffixes separate from domain/type suffixes. Do not rely on capitalisation alone to resolve ambiguity unless the grammar explicitly guarantees it.

## 11. Separate syntax, semantics, implementation and execution

These four responsibilities should be formally distinct.

### 1. Syntax — how the developer writes something

```fusion
debit Cash 500m
```

### 2. Semantic model — what the expression means

```text
Debit account Cash by 500 money units.
```

### 3. Implementation — what performs the operation

```fusion
JournalEntry.debit(Cash, 500m)
```

### 4. Execution — what happens when the program runs

```text
Validate account
Apply debit
Record transaction
```

Two DSLs could use different syntax to describe the same underlying operation.

This also connects to Fusion's interface and implementation mechanisms:
- An interface defines the contract.
- A default implementation provides standard behaviour.
- A developer can supply a replacement implementation.
- A DSL provides a domain-friendly way of expressing the operation.

These should be compatible parts of Fusion, but should not become one inseparable mechanism.

## 12. Additional capabilities to consider

| Area | Recommendation | Reason |
|---|---|---|
| Semantic definitions | Define what an expression means, not just how it is written | Syntax alone does not define domain behaviour |
| Type constraints | Allow DSL-specific accepted types and conversions | Prevent invalid combinations |
| Composability | Define how multiple DSL packages work together | Applications may use Accounting, Tax and Payroll DSLs |
| Package compatibility | Declare supported Fusion and extension API versions | Avoid compiler upgrades breaking packages |
| Reproducible builds | Pin DSL package versions and dependencies | The same source should produce repeatable results |
| Security | Restrict compiler-time execution | A DSL package should not gain unrestricted machine access |
| Testing framework | Provide syntax, semantic and diagnostic test support | Package authors need to prove behaviour |
| Documentation metadata | Store descriptions, examples and parameter information | Supports IDE assistance and generated documentation |
| External standards | Provide adapters for domain formats | Enables interoperability |
| Debugging and inspection | Expose original and expanded source | Helps diagnose complex notation |
| Deprecation | Allow old notation to be phased out safely | Libraries evolve without unexpected breakage |
| Performance | Cache parsed grammar and validated metadata | Avoid repeated processing |
| Error recovery | Define how parsing continues after malformed DSL input | Prevent cascades of unrelated errors |
| Internationalisation | Separate user-facing terminology from internal identifiers | Useful for customer-facing specifications |
| Provenance | Track which package and rule produced a result | Important in regulated and scientific domains |

## 13. Security and compiler-time execution

The existing design restricts arbitrary code generation and controls compiler-time execution. Preserve this principle.

A DSL package should not be able to execute unrestricted code merely because it is imported.

Recommended safeguards:
- Explicit permission for compiler-time execution.
- No unrestricted file, network or clock access during compilation.
- Execution limits, including time and resource limits.
- Deterministic behaviour where possible.
- Explicitly declared compiler-time capabilities.
- Clear separation between parsing, validation and arbitrary execution.
- A way to audit which DSL packages execute compiler-time logic.
- Package integrity checks and version pinning.
- A safe failure mode if a DSL extension crashes or exceeds its limits.

Prefer declarative DSL definitions. Reserve compiler-time functions for cases where declarative definitions are insufficient.

## 14. External standards and format adapters

The DSL framework should eventually support domain standards without embedding those standards into Fusion's core language.

| Domain | Standard or format | Possible use |
|---|---|---|
| Finance | ISO 20022 | Financial messaging |
| Accounting | XBRL | Financial reporting |
| Healthcare | FHIR | Healthcare data exchange |
| Biology | FASTA / VCF | Sequence and variant data |
| Astronomy | FITS | Scientific image and data files |
| Earth science | NetCDF | Environmental and climate data |
| Engineering | Modelica | Physical system modelling |
| Databases | SQL | Query language integration |

These are future adapters, not requirements for the initial DSL foundation. Adapters should map external data or grammar into Fusion's common types and representations where appropriate.

## 15. What to avoid

### Do not turn the DSL framework into unrestricted compiler metaprogramming

Preserve the principle:
- DSL packages declare syntax and mappings.
- DSL packages provide validators through defined extension points.
- Compiler extensions operate through controlled APIs.
- Arbitrary compiler-time execution remains restricted.
- A DSL cannot silently modify the meaning of core Fusion constructs.

### Do not require every DSL to have its own parser

Levels 1–4 should cover a substantial number of domains. Level 5 should be used when a domain genuinely benefits from a separate grammar.

### Do not let DSLs create independent compiler backends

The common Fusion AST/IR is one of the strongest parts of this architecture. Preserve it.

### Do not mix syntax imports with ordinary dependencies

A dependency on a library should not automatically inject its syntax into every consumer.

### Do not make DSL-specific behaviour invisible

Developers must be able to discover which packages contribute syntax, validation and compiler-time behaviour.

## 16. Suggested development priorities

This is a roadmap for completing and formalising existing work, not a recommendation to rebuild completed features.

| Priority | Foundation | Reason |
|---:|---|---|
| 1 | Common AST/IR mapping | All DSLs must converge into Fusion |
| 2 | DSL extension API | Establish the contract for library developers |
| 3 | Notation and scope management | Prevent ambiguity and syntax conflicts |
| 4 | Type and semantic validation | Make DSLs more than syntax shortcuts |
| 5 | Source mapping and diagnostics | Essential for developer usability |
| 6 | Builder validation | Generalise the existing mechanism |
| 7 | Checked text framework | Support SQL and other embedded languages |
| 8 | Grammar extension framework | Support specialist notations and imported languages |
| 9 | Package security and versioning | Protect the ecosystem |
| 10 | IDE integration | Make third-party DSLs feel native |

### Suggested acceptance criteria

The foundation is mature enough when an independent developer can:

1. Create a DSL package without modifying Fusion's compiler source.
2. Define and export domain-specific types and functions.
3. Define notation that maps to ordinary Fusion constructs.
4. Define builder blocks with validation.
5. Define checked text types and validators.
6. Add a separate grammar through the supported extension API.
7. Import the DSL into a source file with predictable scope.
8. Receive clear diagnostics at the original DSL source location.
9. Inspect the expanded Fusion representation.
10. Test the DSL independently.
11. Declare dependencies and compatible framework versions.
12. Use the DSL with ordinary Fusion libraries and compiler tooling.

## 17. Final architectural recommendation

Give this part of Fusion its own architectural identity:

# Fusion Language Extension Framework

Its responsibility is to let developers extend the language without requiring changes to Fusion itself.

The design principle:

> Fusion defines the rules for extending the language. DSL developers define the language extensions. Application developers use those extensions to express their domain.

Keep a DSL package separate from an ordinary library package, even if both use the same underlying package infrastructure. A normal library provides functionality; a DSL package additionally changes the syntax or interpretation available to importing source files.

**Key success criterion:** An independent developer can create a useful DSL without modifying the compiler, and Fusion can still type-check, validate, debug, optimise and compile it like ordinary Fusion code.

**Overall recommendation:** Do not keep adding domain-specific syntax to Fusion's core. Mature the extension framework first. The long-term value is not the number of built-in DSLs Fusion ships with; it is how safely and easily the ecosystem can create its own.
