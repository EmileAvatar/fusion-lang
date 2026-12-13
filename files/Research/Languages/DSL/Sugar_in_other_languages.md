# Syntactic sugar in other languages - for a language and for a domain (R17, 2026-12-13)

Examples of how other languages use sugar: the short form, and what it really means underneath. Input for Task 72
(DSL.md, D.328-D.333).

#### Contents
- [Kinds of sugar - and their proper names](#kinds-of-sugar---and-their-proper-names)
- [General-purpose sugar](#general-purpose-sugar)
- [Sugar for a domain](#sugar-for-a-domain)
- [Regex in words - a reverse DSL](#regex-in-words---a-reverse-dsl-the-user-2026-12-13)
- [Document first, code inside - PHP and template languages](#document-first-code-inside---php-and-template-languages-the-user-2026-12-13)
- [What these show for Fusion](#what-these-show-for-fusion)

#### Kinds of sugar - and their proper names

The proper names: **syntactic sugar** is a short or friendlier way to write something the language can already say;
**desugaring** is the compiler turning it back into the plain form (also called **lowering**). The reverse - showing
the plain form as the friendly one again (as an IDE showing a regex in words) - has a name in research too:
**resugaring**.

| # | Kind (its usual name) | Direction | Example | Desugars to | In Fusion |
|---|---|---|---|---|---|
| 1 | Syntactic sugar - shorthand | short form -> plain code | `c += 5`, `x?.name`, `f()?` | `c = c + 5`, an `if` on null, a `return` of the error | built (66.1, 52.8, 67.3) |
| 2 | Literal notation / user-defined literals (C++ `100_km`) | text -> a value, struct or class | `'é':'e'`, `9.99m`, `100.0<m>`, `[1, 2]` | `CharacterReplace("é", "e")`, a money, a unit struct, a List | built / 72.11 |
| 3 | Custom notation (a pattern sugar) | words and holes -> a struct or call | `10% over 100m` | `Discount(10, 100m)` | 72.3 |
| 4 | Type-safe builders / fluent interfaces | a block or chain -> method calls on one object | `page { title("x") }`, `a.where(...).select(...)` | `p.title("x")` | built (72.2) |
| 5 | Comprehensions / query syntax | a description -> a loop | `[x * 2 for x in nums]`, LINQ `from ... where ...` | a loop that filters and adds | - (an idea) |
| 6 | Destructuring / pattern matching | one value -> several names | `val (name, age) = person` | `name = person.component1() ...` | match built; destructuring - L6.7 |
| 7 | Operator overloading / infix notation | a symbol -> a method call | `a + b` on money, `a should equal (b)` | `a.add(b)` | built for money; general - off by default (TYP.008) |
| 8 | Language injection / checked text (tagged templates) | text in another language -> checked, then a value | `Sql q = "select ..."`, `` sql`...` `` | a checked query with parameters | 72.4 |
| 9 | Verbal / fluent notation - a **reverse DSL** | symbols -> words | regex as `start`, `digits(2)`, `maybe(space)` | `^\d{2}\s?` | an idea (Regex section below) |
| 10 | Template languages - **document first, code inside** (inverted embedding) | a document with code islands -> code that writes the document | PHP `<?= $o->name ?>`, Razor `@name`, Jinja `{{ name }}` | `print("<li>" + name + "</li>")` | interpolation and templates built (29.3); template files - 72.14 |
| 11 | Markup in code (JSX) | markup as syntax inside code | `<li>{o.name}</li>` in JavaScript | `createElement("li", o.name)` | - |
| 12 | Macros - code that writes code | anything -> generated code | Rust `macro_rules!`, Lisp | hidden code | rejected (D.240) |

Kinds 1-4 and 8 map **friendly text to plain code** (the usual direction). Kinds 9 and 10 go **the other way round**:
9 turns hard symbols into words, 10 keeps the document as the main text and puts the code inside it.

#### General-purpose sugar

| Language | Sugar | What it means underneath |
|---|---|---|
| C# | `var total = items.Sum(x => x.Price);` | a lambda: `Sum(delegate(Item x) { return x.Price; })` |
| C# | `person?.Address?.City ?? "unknown"` | nested `if (person != null && ...)` checks |
| Python | `[x * 2 for x in nums if x > 0]` | a loop that filters, then appends to a new list |
| Python | `with open("f") as f:` | `try / finally` that always closes the file |
| Kotlin | `val (name, age) = person` | `name = person.component1(); age = person.component2()` |
| Rust | `let v = read()?;` | `match read() { Ok(v) => v, Err(e) => return Err(e.into()) }` |
| JavaScript | `` `Hello ${name}` `` | `"Hello " + name` |

#### Sugar for a domain

The closest to Fusion's DSL levels.

**Queries: C# LINQ** - reads like SQL, but it's ordinary method calls:
```csharp
var cheap = from c in cars where c.Price < 10000 orderby c.Year select c.Name;
// is really:
var cheap = cars.Where(c => c.Price < 10000).OrderBy(c => c.Year).Select(c => c.Name);
```

**UI layout: Kotlin and Swift builders** - a block where one object's methods are used without its name (Fusion 72.2):
```kotlin
html {
    body {
        h1 { +"Report" }
        p { +"Sales up 10%" }
    }
}
```
```swift
VStack {
    Text("Report")
    Button("Save") { save() }
}
```

**Units: F# units of measure** - checked while compiling, no cost while running (Fusion 72.11):
```fsharp
let distance = 100.0<m>
let time = 9.58<s>
let speed = distance / time        // float<m/s>
let wrong = distance + time        // compile error: m and s don't match
```

**Money and time: Ruby on Rails** - methods added to numbers:
```ruby
5.days.ago
2.hours.from_now
1.5.megabytes
```

**Testing: specs that read like English:**
```kotlin
// Kotest
result shouldBe 42
list shouldContain "Ann"
```
```scala
// ScalaTest
result should equal (42)
```

**Builds and configuration: Gradle and Terraform:**
```groovy
dependencies {
    implementation "org.json:json:20231013"
    testImplementation "junit:junit:4.13"
}
```
```hcl
resource "aws_instance" "web" {
  instance_type = "t3.micro"
}
```

**Async workflows: F# computation expressions:**
```fsharp
let page = async {
    let! html = download url      // let! means "wait for this"
    return parse html
}
```

**Text in another language, checked: Rust sqlx and JavaScript tagged templates** (Fusion 72.4):
```rust
// checked against the real database while compiling
let rows = sqlx::query!("SELECT name FROM cars WHERE year > ?", year)
```
```javascript
// sql`` turns ${year} into a parameter, so SQL injection can't be written
const rows = sql`SELECT name FROM cars WHERE year > ${year}`;
```

**Science and maths: Julia and R:**
```julia
f(x) = 3x^2 + 2x        # 3x means 3 * x, as on paper
A \ b                   # solve the linear system Ax = b
```
```r
model <- lm(price ~ size + age, data = houses)   # a formula: price explained by size and age
```

**Hardware: Chisel** (close to Fusion's HIDL plans, Task 41):
```scala
val sum = io.a + io.b       // describes an adder circuit, not a run-time sum
io.out := sum               // := means "wire this to that"
```

#### Regex in words - a reverse DSL (the user, 2026-12-13)

A regular expression is itself a tiny DSL - but its symbols are hard to read. A **reverse DSL** goes the other way:
it splits the symbols back into words, so people who struggle with regex write words instead of the complex code. The
words map to an ordinary regex underneath, as every short form maps to ordinary Fusion (D.328).

The same pattern - a South African phone number such as `+27 82 123 4567`:
```text
^\+27\s?\d{2}\s?\d{3}\s?\d{4}$
```

**Swift RegexBuilder** (Swift 5.7) - built into the language:
```swift
let phone = Regex {
    Anchor.startOfLine
    "+27"
    Optionally(.whitespace)
    Repeat(.digit, count: 2)
    Optionally(.whitespace)
    Repeat(.digit, count: 3)
    Optionally(.whitespace)
    Repeat(.digit, count: 4)
    Anchor.endOfLine
}
```

**VerbalExpressions** (JavaScript, also Python, Java, C#):
```javascript
const url = VerEx()
    .startOfLine()
    .then("http").maybe("s")
    .then("://")
    .maybe("www.")
    .anythingBut(" ")
    .endOfLine();
```

**Melody** - a small language that compiles to regex:
```text
<start>;
"+27";
option of <space>;
2 of <digit>;
```

**Possible Fusion form** - a builder block (72.2) or sugar (72.3), checked while compiling (72.4); the regex it
makes can be shown in the IDE:
```fusion
Regex phone = regex {
    start
    text("+27")
    maybe(space)
    digits(2)
    maybe(space)
    digits(3)
    maybe(space)
    digits(4)
    end
}
Regex same = "^\\+27\\s?\\d{2}\\s?\\d{3}\\s?\\d{4}$"    // the symbol form still works - a Regex checks either
```
- Both forms make the same Regex - a developer who knows regex writes the symbols, one who doesn't writes the words
- The IDE can turn one into the other - show the words for a regex, or the regex for the words

#### Document first, code inside - PHP and template languages (the user, 2026-12-13)

PHP began (1995, "Personal Home Page Tools") as a DSL for one domain - making web pages: a PHP file is HTML, and only
the parts in `<?php ... ?>` are code. It grew into a general-purpose language, but kept this template mode. It turns
the usual way round: the **document is the host**, the **code is embedded** - instead of code holding the text in
strings.

```php
<h1>Orders</h1>
<ul>
<?php foreach ($orders as $o): ?>
    <li><?= $o->name ?> - R<?= $o->total ?></li>
<?php endforeach; ?>
</ul>
```

| Approach | Host | Embedded | Examples |
|---|---|---|---|
| Normal code | the programming language | text as strings | `print("<li>" + name + "</li>")` |
| Template (document first) | the document (HTML, XML, text) | code in tags | PHP, JSP, ASP, Razor (`@name`), Ruby ERB, Jinja / Django (`{{ name }}`), XSLT for XML |
| Markup in code | the programming language | markup as syntax | React JSX: `<li>{o.name}</li>` inside JavaScript |

**Why it matters for Fusion (the user):** creating files in a set format with calculated parts - a template XML that
makes an output XML, an HTML page as PHP does, a report, an invoice, an email. Most of the file is fixed; only a few
values are worked out. A possible Fusion form - a template file read as a document, its code parts ordinary Fusion
(a grammar of its own, level 5 - D.331):
```text
<!-- invoice.xml.ftl - a Fusion template -->
<invoice number="{{ invoice.number }}">
{{ for line in invoice.lines }}
    <line item="{{ line.item }}" total="{{ line.quantity * line.price }}"/>
{{ end }}
    <total>{{ invoice.total() }}</total>
</invoice>
```
```fusion
Template invoiceXml = Template.load("invoice.xml.ftl")      // checked while compiling: names, types, the XML's shape
string xml = invoiceXml.render(invoice)
```
- Fusion already has the small form: interpolation (`"Total {o.total}"`) and templates (`template string`, 29.3)
- The template's code is checked while compiling like any Fusion - an unknown name an error, not a blank in the output
- Values are escaped for the document's format by default (`<` in XML / HTML), so a value can't break the document -
  as `{...}` in checked SQL text becomes a parameter (D.330)
- Scheduled: FEATURES 72.14 (after self-hosting, with the grammar modules, 72.5)
- A full sample - an invoice as an XML and an HTML template, with the output each makes: [Templates/](Templates/README.md)

#### What these show for Fusion
- **The best sugar always maps to something ordinary:** LINQ to method calls, `?` to a `match`, builders to method
  calls - D.328: every short form maps to ordinary Fusion
- **Domain sugar reads in the customer's words:** `5.days.ago`, `100.0<m>`, `result shouldBe 42`
- **Checked sugar beats loose sugar:** F# units and Rust's sqlx catch mistakes while compiling; Ruby's catch them
  while running - Fusion's 72.4 (checked text) and 72.11 (units) follow F# and sqlx
- **Sugar with hidden magic is what to avoid:** Scala's implicits and Ruby's `method_missing` are hard to read and
  debug - D.240 (no code that writes code) keeps Fusion on the safe side
