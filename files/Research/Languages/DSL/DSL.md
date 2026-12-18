# DSLs - domain-specific languages in Fusion (research R17, for Task 72)

Started 2026-12-13 (the user, D.325); designed the same day - D.328-D.332, built in Task 72.

#### Contents
- [The user's view](#the-users-view)
- [Internal and external (Fowler)](#internal-and-external-fowler)
- [What Fusion has already](#what-fusion-has-already)
- [To study](#to-study)
- [Speaking the customer's language](#speaking-the-customers-language-the-user-2026-12-13)
- [R17.6 ChatGPT's domain research - reviewed](#r176-chatgpts-domain-research---reviewed-2026-12-13)
- [Scaffolding first](#scaffolding-first-the-user-2026-12-13)
- [R17.1 Fusion as a DSL](#r171-fusion-as-a-dsl)
- [R17.2 Internal DSLs elsewhere](#r172-internal-dsls-elsewhere)
- [R17.3 External DSLs and their tools](#r173-external-dsls-and-their-tools)
- [R17.4 What Lang.language.Fusion needs](#r174-what-langlanguagefusion-needs)
- [R17.5 Five levels of DSL in Fusion](#r175-five-levels-of-dsl-in-fusion)
- [Decisions that bound the design](#decisions-that-bound-the-design)
- [The design](#the-design-decided-2026-12-13---d328-d332)
- [Built: sugar and import dsl (72.3)](#built-sugar-and-import-dsl-723---2026-12-14)

#### The user's view
- Fusion, and C under it, are a kind of DSL: readable text turned into the binary code the computer runs
- Crucial for `Lang.<language>.Fusion` (Task 49): another language's words and rules read by Fusion
- Developers can add their own DSL on top of Fusion, so their app's domain is handled better - as `money` and
  `decimal` do for amounts
- The stance (D.325): internal first; external where a specialist area needs it (HIDL, settings files); a
  developer's own DSLs allowed

#### Internal and external (Fowler)
From Martin Fowler's DSL guide and "Language Workbenches" (summary in
[ChatGPT_features_and_domains.md](../ChatGPT_features_and_domains.md), 55.3):
- Internal: written in the host language's syntax - its editor, checks and debugger still work; limited by that syntax
- External: a syntax of its own - free to fit the domain, but it needs its own parser and tools, and loses the
  link to the host's symbols
- Language workbenches: tools for making external DSLs - the risk is being locked in to the tool

#### What Fusion has already
- Sugar: `'x':'y'` for `CharacterReplace` (D.303, D.315), ranges `1...10`, `?.` / `??`
- Value types with their own rules: `money` (currencies checked), `decimal`, `string` as a struct
- Enums extended (TYP.021) - planned: units of measure on top of them (D.323)
- Settings in a block: `Fusion.Settings { }`, a set-up block on a variable
- External: `settings.toml`, HIDL (Task 41, designed)

#### To study
- R17.1 Fusion as a DSL - what that view gives the compiler's design
- R17.2 Internal DSLs elsewhere: Kotlin builders, Ruby blocks, Scala, F# computation expressions, C# LINQ, Lisp macros
- R17.3 External DSLs: SQL, regular expressions, HCL, parser generators, language workbenches
- R17.4 What `Lang.<language>.Fusion` needs: another language's keywords, grammar and rules
- R17.5 A developer's own DSL: what `money` and `decimal` show - a type, sugar and checks for one domain

#### Speaking the customer's language (the user, 2026-12-13)
- A DSL is meant for the code to speak the customer's language: an accountant reads `debit cash 100m`, an engineer
  `span 6.0<m>`, a biologist `incubate 37<C> for 2h` - the developer writes it, the customer can read and check it
- The words, units and rules come from the domain; the DSL package maps each to ordinary Fusion (D.328)
- Each domain has sub-domains, each its own words - a package per sub-domain, sharing the domain's base (units, money)
- A reverse DSL (the user, 2026-12-13): symbols split back into words - a regex written as `start`, `digits(2)`,
  `maybe(space)` for people who struggle with regex; both forms make the same Regex (Sugar_in_other_languages.md)
- Document first, code inside (the user, 2026-12-13): as PHP - a template XML / HTML / report with Fusion code in it
  makes the output file (72.14); the kinds of sugar and their names: Sugar_in_other_languages.md
- Research for the domains: the prompt for ChatGPT in [ChatGPT_domains_prompt.md](ChatGPT_domains_prompt.md)
  (input, not decisions - Rule 3c); R17.6

| Domain | Sub-domains | The customer says | Levels |
|---|---|---|---|
| Financial | banking | `transfer 500m from savings to current` | 1 words, 2 sugar |
| | accounting | `debit cash 100m` / `credit sales 100m` - a journal that must balance | 1, 3 builder, a check |
| | insurance | `policy { premium 120m monthly; excess 500m }` | 1, 3 |
| | trading | `buy 100 ACME at limit 150.00m` - prices passed in, never fetched (CLAUDE.md hard rule) | 2, 5 grammar |
| | payroll, tax | `tax 15% over 50000m` | 2 |
| Engineering | civil / structural | `beam B1 { span 6.0<m>; load 12<kN/m> }` | 1 units, 3 |
| | electrical | `resistor R1 = 4.7<kOhm>` | 1 units, 2 |
| | mechanical | `shaft { diameter 25<mm>; tolerance "h7" }` - the tolerance text checked | 3, 4 checked text |
| | control, embedded | `when temperature > 80<C> then fan on` - a state machine (L6.10); hardware: HIDL (41) | 5 |
| | manufacturing | a bill of materials, CNC steps | 3, 5 |
| Science | physics | `9.81<m/s2>`, constants with units | 1 units |
| | chemistry | `Formula water = "H2O"`; `2 H2 + O2 : 2 H2O` (a reaction, balanced - checked) | 4, 5 |
| | statistics, data | `experiment { samples 30; confidence 95% }` | 3 |
| | astronomy, climate | coordinates, time series with units | 1 |
| Biology | genetics | `Dna gene = "ATGCGTTA"` - only A, C, G, T (checked while compiling) | 4 checked text |
| | bioinformatics | an alignment, a FASTA file read into types | 4, 5 |
| | lab protocols | `protocol { incubate 37<C> for 2h; centrifuge 3000<rpm> for 10min }` | 1 units, 3 |
| | ecology | populations, species, observations | 1 |
| | medicine, clinical | `dose 5<mg/kg> every 8h` - a dose past its limit a compile error | 1 units, 2, 4 |

#### R17.6 ChatGPT's domain research - reviewed (2026-12-13)
[Fusion_DSL_Domain_Research_R17.6.md](Fusion_DSL_Domain_Research_R17.6.md) - 5 domains, 26 sub-domains (each: words, units, rules, three examples, levels,
standards, pitfalls), a priorities table, shared foundations, a compile-time / runtime / external matrix, a build
order. Input, not decisions (Rule 3c). What it agrees with, what we take, where it differs from Fusion:
- **Agrees:** the six levels stay universal - a package defines its words and rules, never its own meaning of a level
  (D.328); most domains need levels 1-3 and 6, a grammar (5) only where the customers already use a notation
  (reactions, control logic, rule tables); no hidden fetching of prices or data (CLAUDE.md hard rule)
- **Its three first packages:** `Finance.Accounting` (domain types, a builder, a balance check), `Science.Physics`
  (units, conversions) and `Biology.Genetics` (checked text, an alphabet) - three different uses of the levels with
  one mechanism; not built by Fusion - domain packages come after 1.0, written by experts on Fusion's DSL structure
  (D.346, the user 2026-12-16); here they are toy examples of how a DSL is used
- **Take - a builder checks itself when its block ends** (foundation 5): a journal must balance, a policy needs its
  required fields - while compiling when the values are written, else a typed error while running - 72.10
- **Take - units (for 72.11):** absolute against difference units (20 C + 5 C-difference, never 20 C + 20 C); one
  dimension, different meanings kept apart (metres of cable, metres of height); a measured value's uncertainty later
- **Take - time types (for 43.1):** an instant, a local date, a local time, a zoned date-time, a duration, a period, a
  time range - a date without a time zone is not an instant
- **Take - versioned rule sets:** tax years, accounting standards, clinical codes change - a DSL package and its
  reference data carry a version, pinned by the build (with 39.7, a library's version; D.319)
- **Later:** provenance (source, instrument, method, calibration) - an idea; adapters for ISO 20022, XBRL, FHIR,
  FASTA, VCF, FITS, NetCDF, Modelica - with 43.2 (data formats)
- **Differs from Fusion:** money written `12000.00<ZAR>` - Fusion's money holds its currency (D.184-D.187) and money
  is `m` (D.196); a package named `com.fusion.accounting` - the `Fusion` namespace is Fusion's own (D.210), a
  developer's package uses its own reverse-org name; date literals (`2026-12-01`) are not decided - with 43.1;
  `debit RentExpense 12000.00` without brackets is sugar a package declares (level 2, 72.3), not a builder alone

#### Scaffolding first (the user, 2026-12-13)
- Fusion builds the scaffolding that makes DSLs possible - the domain packages in R17.6 are out of scope for now and
  need subject-matter experts
- From R17.6 section 6, scheduled: units (72.11, D.333), a builder checking itself (72.10), values in a DSL - the type
  checked, the value the developer's own, `exact` (72.12 built, D.357-D.360), versions (72.13 built, D.361-D.365), time types (43.1); data-format adapters (43.2); provenance - an idea
- Units in `<>` as ChatGPT wrote them (`100.0<m>`, `12000.00<ZAR>`) besides Fusion's suffixes, mapped to the domain's
  enums; a variable declared with its kind of unit (`int<Units.Distance> length` - after the type, as generics, Q.184 A) is a struct of its value and its unit,
  so a unit of another kind is an error - only where the domain needs it; a plain int stays an int (D.333)

#### R17.1 Fusion as a DSL
- A compiler is a translator: readable text -> a tree (AST) -> C -> machine code; Fusion is the "domain language" for
  what C and the machine can do
- The view that helps: one core (Fusion's tree, its types and checks) with several ways in - Fusion's own syntax, a
  `Lang.<language>.Fusion` module (D.158), a settings file, HIDL, a developer's DSL; everything lands in the same tree,
  so the same checks, errors, C generator and IDE work for all of them
- So a DSL never gets its own back end - only its own front end (words and grammar), or none at all (internal)

#### R17.2 Internal DSLs elsewhere
| Language | How | Example | For Fusion |
|---|---|---|---|
| Kotlin | lambdas with a receiver ("type-safe builders") | `html { body { p("hi") } }` | a block where one object's methods are in scope - Q.180 |
| Swift | result builders | SwiftUI `VStack { Text("a") }` | the same idea, the compiler gathers the values |
| C# | LINQ query syntax, rewritten to method calls | `from c in cars where c.year > 2020 select c` | sugar over calls - as `'x':'y'` (D.303) |
| F# | computation expressions; units of measure | `async { let! x = ... }`, `float<m>` | units: D.323 |
| Ruby, Groovy | blocks, optional brackets | Gradle `dependencies { implementation "x" }` | readable, but loose - errors found late |
| Scala | infix calls, implicits | `a should equal (b)` | implicits are hidden magic - skip |
| Lisp, Rust | macros (code that writes code) | `macro_rules!`, proc macros | rejected (D.240) |
| JavaScript, Scala, Julia | tagged strings | `` sql`select ...` ``, `r"\d+"` | text in another language checked while compiling - Q.181 |

#### R17.3 External DSLs and their tools
- SQL, regular expressions, CSS, HCL (Terraform), Make, GraphQL - each its own grammar and checker
- Rust's `sqlx` checks SQL against the database while compiling; C# and Java check a regex only while running -
  checking while compiling is the safer way (the pit of success, D.259)
- Parser generators (ANTLR, tree-sitter) - a grammar in, a parser out; tree-sitter also gives the editor colours
- Language workbenches (JetBrains MPS, Xtext, Spoofax) - make external DSLs fast, but lock a project to the tool (Fowler)
- Fusion has two already: `settings.toml` (read by the compiler) and HIDL (Task 41, designed)

#### R17.4 What Lang.language.Fusion needs
- A lexer and a parser for the language, producing Fusion's tree (D.158); its keywords (D.165), its quirks (49.10)
- The same machinery would serve a developer's DSL with its own grammar: a grammar module, a parser, a mapping to the
  tree - one mechanism, not two (Q.182)
- Errors must point at the DSL's own lines, not at the code made from it; the editor colours from the same grammar

#### R17.5 Five levels of DSL in Fusion
| Level | What | Fusion today | Example |
|---|---|---|---|
| 1 Words | types, enums, functions named for the domain | built - `money`, `decimal`, enums extended, units planned | `money price = 9.99m` |
| 2 Sugar | a short form the compiler turns into ordinary calls | built - `'x':'y'`, ranges, `?.` | `s.toEncoding(Encoding.ASCII, 'é':'e')` |
| 3 Builders | a block where one object's methods are used without its name | set-up blocks only | `page { title("Hi") ; para("text") }` |
| 4 Checked text | text in another language, checked while compiling by the type it goes into | none | `Sql q = "select name from cars"` |
| 5 Own grammar | a block or file in a grammar of its own, turned into Fusion's tree | Lang modules, HIDL - designed | `rules { when total > 100 then discount 10% }` |

#### Decisions that bound the design
- D.240 (ACTIVE): making types or code while compiling is rejected - code that writes code is hidden magic. Levels 1-4
  keep to it; level 5 is a front end (as D.158's Lang modules), not code in a program writing code - Q.182 asks
- D.239: a function run while compiling - no files, network or clock, a step limit, after self-hosting, off by default
- TYP.008: operator overloading only for exceptional cases, a setting, off
- GOL.008: never trust code - a DSL module runs inside the compiler, so it is checked like any library (Task 39)
- D.303 / D.318: sugar where it reads better; a new symbol role asked first, `:` preferred

#### The design (decided 2026-12-13 - D.328-D.332)
- Six levels: 1 words, 2 sugar, 3 builder blocks, 4 checked text, 5 a grammar of its own, **6 a DSL package** - levels
  1-5 for one domain in one module, made by a developer, imported, then used as if it were part of Fusion (D.328)
- Every short form maps to ordinary Fusion - as `'é':'e'` maps to `CharacterReplace` - and is checked as usual
- `import dsl <reverse org>.<package>` - an ordinary Fusion file, imported as any other; `dsl` shows a DSL is added;
  its short forms work only in that file; the reverse-org name keeps packages of the same name apart (D.332)
- Any module may declare sugar; keeping a DSL in a package of its own, apart from code, is encouraged
- Sugar: `sugar pattern : what it maps to` - `:` for now; a DSL may extend it; tested once built
- Builder blocks: a block after a call, the object's methods without its name; `with obj { }` (D.329)
- Checked text: the type checks a written text while compiling; `{...}` a parameter (D.330)
- A grammar module: one mechanism with `Lang.<language>.Fusion` and HIDL, a front end - D.240 kept (D.331)
- Safe: a module that runs while compiling is listed in `[dsl] allowed`, with the comptime limits (D.332)

The example - a shop's pricing DSL:

```fusion
// --- com/myshop/Pricing.fusion - the developer's DSL package (an ordinary Fusion file) -------
// Level 1 - words: the domain's types, the plumbing hidden inside (as money does)
struct Discount {
    decimal percent
    money over                                // applies to a total over this amount
}

// Level 2 - sugar: a short form and the ordinary Fusion it maps to (as 'x':'y' maps to CharacterReplace)
sugar {percent}% over {over} : Discount(percent, over)

// Level 3 - a builder block: inside rules { }, the RuleSet's own methods without its name
class RuleSet {
    public void function add(Discount d) { ... }
    public void function freeShipping(money over) { ... }
}

// Level 4 - checked text: a type that checks a written text while compiling (comptime limits)
struct Coupon {
    string code
    check(string text) {
        if not text.matches("[A-Z]{4}-[0-9]{4}")
            error "a coupon is 4 capitals, '-', 4 digits"
    }
}

// Level 5 - a grammar of its own, only where levels 1-4 can't say it (a grammar module, after self-hosting)

// --- main.fusion - the developer using it --------------------------------------------------
import dsl com.myshop.Pricing                 // its short forms work in this file only

RuleSet summer = rules {
    add(10% over 100m)                        // Discount(10, 100m)
    add(15% over 250m)
    freeShipping(over: 50m)
}
Coupon c = "SALE-2026"                        // checked while compiling
Coupon bad = "sale"                           // a compile error: a coupon is 4 capitals, '-', 4 digits
money total = cart.total(summer, c)
```

Questions Q.179-Q.183 answered 2026-12-13: D.328-D.332.

#### Built: sugar and import dsl (72.3 - 2026-12-14)

Levels 2 and 6 work now: `sugar pattern : replacement` in any module, `import dsl <package>` in the file that uses it.
- The truth table (Rule 4c), each row a test in tests/test_sugar_dsl.py: files/spec/150-Modules.md "A DSL package and
  sugar"; the reference: files/SYNTAX_REFERENCE.md; a whole project: examples/13_projects/pricing/
- How it works: a file's parser reads the sugar of each `import dsl` package from the package's tokens as soon as the
  import lines are read (imports come first) - before any code that uses it (src/parser/sugar.py)
- `import dsl` also gives the package's public names without the prefix - a DSL's words (`Discount d = ...`)
- Never a silent pick: two packages matching the same text, a pattern word also declared as a name in the file, or a
  pattern whose text is also ordinary Fusion (`sugar {a} + {b}`) - each a compile error naming both
- Not yet: checked text (72.4), grammar modules (72.5), `[dsl] allowed` (72.6), Fusion's own `'x':'y'` as sugar (72.7)
- Two words, one declaration (Q.185 A + D - D.334, 2026-12-14): `notation` - formal, preferred for libraries and
  professional code; `sugar` - quick, for small projects; interchangeable. Preferred at the top of the file, after its
  imports; it works wherever it is written

| Term (D.334) | Meaning |
|---|---|
| notation | the textual pattern declared - words, symbols, holes |
| notation declaration | the line: `notation pattern : replacement` (or `sugar ...`) |
| notation expansion | the ordinary Fusion the matched text becomes |
| syntactic sugar | the general idea in programming - not the name of Fusion's feature (`sugar` the keyword is its quick spelling) |
| DSL | a domain's language: its types, notations, builders and checks together |
| DSL package | the module imported with `import dsl` that holds them |
| place (D.335) | where a notation applies: `in arguments`, `in a List`, `as a statement`, `as a value`, `in <Type>` |
| hole (D.336) | `{name}` one value; `{name: type}` typed; `{name: literal}` written text; `{name...}` a whole expression; `{block}` the block after it; `[ ]` optional, `( )...` repeated parts |

- Variations built (72.15, Q.186-Q.188 - D.335-D.337, 2026-12-15): every one of A-E, places, and a quoted `':'` in a
  pattern; Fusion's own `'x':'y'` pairs are now a notation of its own (72.7, `src/stdlib/Fusion/notations.fusion`) -
  the proof the mechanism carries Fusion's own syntax. The rules and truth table: `files/spec/150-Modules.md`
- The first domain DSL packages (72.8, Q.189-Q.192 - D.338-D.341, 2026-12-16): `import dsl Fusion.StateMachine` -
  `machine "Door" start "Closed" { state "Closed" { on "open" go "Open" when hasKey } }`, `fire` an Error when no move;
  `import dsl Fusion.Rules` - `table "Shipping" { when func(Order o) : ... give 50m; otherwise give 300m }`, the first
  row wins (DMN "first"); in Fusion's own library (src/stdlib/Fusion/). The example: `examples/13_projects/rules/`
- A builder checks itself when its block ends (72.10, Q.193-Q.196 - D.342-D.345, 2026-12-16): a class `implements
  Built` (`Error function validate()`); every builder block that builds it - declaration, nested, `with` - ends with
  its check, a failure thrown; StateMachine and DecisionTable implement it, so a typo in a machine is caught where it
  is written. While compiling: later, with comptime level 3 (72.10f). A builder method keeps a child and returns
  `parts[parts.length() - 1]` (D.345)
- Units of measure (72.11, Q.199-Q.208 - D.347-D.356, 2026-12-16): the scaffolding with a toy `Units.Distance` -
  `double<Units.Distance<km>> range = 3.2<km>`, the unit explicit so nobody guesses (the Mars Climate Orbiter, the
  Gimli Glider - files/Research/Units/Why_explicit_units.md); a library adds units (`enum Imperial extends
  Units.Distance`) or a kind (`extends Units`); the real catalogue after 1.0, with experts (D.346)
- Versions (72.13, Q.213-Q.221 - D.361-D.365, 2026-12-18): a DSL package - any library - states its version in
  `package.toml` or on its module line; the build names the one it uses in `[libraries]`; `Tax.Version.getVersion()`;
  no rule sets or years in packages - those are data; no ranges - the developer's own code checks
