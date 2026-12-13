# A prompt for ChatGPT - DSL domains for Fusion (R17.6)

Copy everything below the line into ChatGPT. Its answer goes into `files/Research/Languages/DSL/` (input, not
decisions - Rule 3c); Claude reviews it against Fusion's decisions.

---

I am designing **Fusion**, a new compiled programming language (Fusion -> C -> native code). I want Fusion code to
**speak the customer's language**: a developer writes code in the words, units and rules of the customer's domain, so
an accountant, engineer, scientist or biologist can read the code and check it is right. Fusion does this with
**DSL packages** (domain-specific languages) that developers create and import.

## Fusion's six levels of DSL

1. **Words** - types, enums and functions named for the domain; the plumbing hidden inside (as a `money` type holds
   its amount, currency and rounding, and the developer just uses `money`). Units of measure are enums:
   `double<m> distance = 100.0<m>`, checked while compiling.
2. **Sugar** - a short form the compiler maps to ordinary code. Built-in example: `'é':'e'` becomes
   `CharacterReplace("é", "e")` in `s.toEncoding(Encoding.ASCII, 'é':'e')`. A developer declares their own:
   `sugar {percent}% over {over} : Discount(percent, over)`.
3. **Builder blocks** - a block where one object's methods are used without its name:
   `RuleSet summer = rules { add(10% over 100m); freeShipping(over: 50m) }`.
4. **Checked text** - text in another notation, checked while compiling by the type it goes into:
   `Coupon c = "SALE-2026"`, `Dna gene = "ATGCGTTA"` (only A, C, G, T), `Sql q = "select name from cars"`.
5. **A grammar of its own** - a block in a notation of its own, read by a grammar module into ordinary Fusion:
   `rules Discounts { when total > 100 then discount 10% }`.
6. **A DSL package** - levels 1-5 together for one domain, in one file, imported with
   `import dsl com.myshop.Pricing`; its short forms work only in the file that imports it.

A full example:
```fusion
// com/myshop/Pricing.fusion - the DSL package
struct Discount { decimal percent; money over }
sugar {percent}% over {over} : Discount(percent, over)
class RuleSet { add(Discount d) ...; freeShipping(money over) ... }
struct Coupon { string code; check(string text) { /* 4 capitals, '-', 4 digits */ } }

// main.fusion
import dsl com.myshop.Pricing
RuleSet summer = rules {
    add(10% over 100m)          // becomes Discount(10, 100m)
    freeShipping(over: 50m)
}
Coupon bad = "sale"             // a compile error: a coupon is 4 capitals, '-', 4 digits
```

Rules Fusion keeps: no hidden magic (no macros, no code that writes code - a grammar module is a front end of the
compiler); a mistake found while compiling where possible; no silent changes of a value; a DSL's code never fetches
prices or exchange rates from outside - the developer passes them in.

## What I need from you

For each of these domains, and each sub-domain in it (add sub-domains I missed):
- **Financial:** banking, accounting (double-entry), insurance, trading and markets, payroll, tax, lending and loans
- **Engineering:** civil / structural, electrical and electronics, mechanical, control systems and embedded, manufacturing, chemical engineering
- **Science:** physics, chemistry, statistics and data analysis, astronomy, earth and climate science
- **Biology:** genetics, bioinformatics, lab protocols, ecology, medicine and clinical, pharmacology

give, per sub-domain:
1. **The customer's words** - the 10-20 most used nouns and verbs (the things and the actions), as the customer says them
2. **Units and value types** - the units of measure, value kinds (money, percentages, dates, codes) and their usual precision
3. **Rules the code must keep** - the checks a customer expects (a journal balances, a dose has a maximum, a DNA
   string holds only A C G T, a reaction balances), and which could be checked while compiling
4. **Three short examples** of what a customer would want to read in code, written in the domain's own words
5. **Which of the six levels** each example needs (1-6), and why
6. **Existing DSLs and standards** in that sub-domain (for example FpML, ISO 20022, XBRL, Modelica, VHDL, SysML,
   SBML, CellML, FASTA, HL7 / FHIR, SMILES) - what each does well and what Fusion could learn from it
7. **Pitfalls** - where code in this domain usually goes wrong (rounding, units mixed up, time zones, floating point)

## The form of your answer

- Markdown, one `##` section per domain and one `###` per sub-domain
- Points 1-3 and 5-7 as short bullet lists or a table, one point per line - no long paragraphs
- Examples in a ```fusion code block, using the six levels as shown above
- End with a table of every sub-domain: domain, sub-domain, the levels it needs most, the one DSL package you would
  build first for it, and why
- Name your sources (standards, books, sites) at the end
