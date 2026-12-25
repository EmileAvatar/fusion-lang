[< 140 Collections](140-Collections.md) | [Index](index.md) | [160 GameExample >](160-GameExample.md) <!-- nav -->

# 150 Modules

**Contents**

- [Module System](#module-system)

## Module System

**Status:** [DONE 18.4, 32.2, 57] module folders, `import`, aliases, `public` / `internal` / `private`, namespaces
as folders, `[libraries]`, full names, Fusion's own modules, `--interface` (MOD.001, MOD.002, MOD.012); importing only
some names [DESIGN] (MOD.005)

Description: Organized code structure with clear dependencies.

**As built (Task 18.4.2, user decisions 2026-10-10; classes since Task 32)** - a module holds structs,
classes, interfaces, enums, error types, functions and module variables:

* **A module is a folder** next to the program's main file:
  - Every `.fusion` file in `money/` belongs to module `money`; they share each other's names freely
  - `geometry/shapes/` is module `geometry.shapes` (folders nest; modules don't contain each other)
  - The program itself is just its main file, so a folder of separate programs (like `examples/`) still works
* **Imports come first in a file, and each file imports what it uses** (as in Go, Java and
  Python):
  ```
  import money                    // money.round(x), money.Price, money.make(5)
  import money.Price              // Price - one name, no prefix
  import money.*                  // every name, no prefix
  import geometry.shapes          // used by the last part of its path: shapes.area(2)
  import lib.utils as libutils    // an alias: libutils.trim(s)
  import geometry { square, circle as c }   // some names, one renamed - no prefix (Task 63, D.241, D.242)
  from geometry import square, circle       // the same, Python's form
  money.Price p = money.make(100) // a struct from another module in a type
  ```
* **Some names, renaming and blocks** (Task 63, D.241-D.243): one import per line is the default style; a block
  is there for those who prefer it
  ```
  import geometry {                // over several lines in the braces
      square,
      circle
  }
  import                           // a block - one import per indented line
      money.Price
      geometry { square, circle }
      SQL as Q
  import {                         // or in braces
      money.Price
      SQL as Q
  }
  ```

  | Written | Means |
  |---|---|
  | `import geometry { square, circle }` / `from geometry import square, circle` | `import geometry.square` + `import geometry.circle` |
  | `{ square as sq }` / `from geometry import square as sq` / `import geometry.square as sq` | `sq` - `square` unknown in this file |
  | `from geometry import *` | `import geometry.*` |
  | a name the module lacks | an error listing what it has |
  | an internal / private name | an error, as for one name |
  | a name also declared in the file | an error |
  | `{ }`, a name twice in one line, `from geometry` without `import` | a parse error |
  | `from` anywhere else | an ordinary name (`int from = 1`) |

* **Each module is loaded once**, from one list of loaded modules: imports may criss-cross
  (`money` imports `tax`, `tax` imports `money`) without looping
* **Name rules:**
  - A file's own names win over a `.*` import
  - The same name from two `.*` imports is an error where it's used ("'f' is ambiguous: a.f or b.f -
    use the module prefix")
  - `import money.Price` next to a declared `Price` is an error
  - **Two different modules with the same name** in one file (`shop/utils`, `lib/utils`) are an error -
    give one an alias with `as`
  - A local variable may share a name with an imported one; inside its block the variable wins
* Only the main file may have `main`. A module can't be named after a built-in type class
  (`String`, `Int`, ...) or contain `__`
* All modules compile into one C file; `money.round` is `fu_money__round` there, and two
  Fusion names that would share a C name are reported
* **Module interfaces** (Task 18.4.4): `python main.py main.fusion --interface [module]`:
  - Prints the public structs, enums, error types, module variables and functions of the modules a
    program imports, with their types and defaults: what other modules may rely on
  - Internal names too, never private ones (D.115)
  - A module inside a namespace shows `namespace SQL` and `module Database`, its functions and variables
    `static` (Task 57.6); `--interface SQL` shows every imported module of the namespace
  - The groundwork for library signatures and capability checks (Task 39)
  ```
  module money
      public struct Price
          int cents
      public Price function make(int cents)
      public string function show(Price p)
  ```
* Example: `examples/13_projects/shop/` - a program of three files in two modules
* **`public` / `internal` / `private`** (Task 18.4.3; 32.2a; 32.2h, user decisions 2026-10-30):
  - Structs, classes, enums, error types and functions are public unless written `internal`
  - Module variables are private to their module unless written `public` / `internal`
  - `internal` means the namespace - a file without one: its module
  - Other modules use public names through `money.round`, `import money.round` or `import money.*`
    (public names only); a module's own files see all of each other's names
  - `private` on a top-level struct, class, enum, error type or function is an error ("write 'internal'")
  - A public function or struct can't use an internal struct of its module in its parameters, result
    or fields ("make 'Secret' public too") - other modules would get values of a type they can't name
  ```
  public struct Price          // other modules may use it
      int cents
  public Price function make(int cents) : Price(cents + fee())
  internal int function fee() : 50   // only module money (or its namespace) sees it
  ```
* **The folder gives the namespace and module** (Task 57.1, D.204): `Shop/stock/` is namespace Shop, module stock;
  `money/` is module money, without a namespace
  - `namespace Shop` and `module stock` - optional lines, first in the file, before the imports; one that doesn't
    match the folder is an error naming both ("write 'namespace Shop', or move the file")
  - Modules of one namespace see each other's internal names and class members (D.207)
  - The main file is the program - a `namespace` or `module` line in it is an error
* **A structured module** (Task 57.2, D.211, D.212) - a module inside a namespace:
  - Holds classes, interfaces, structs, enums, error types, constants, and static variables and functions -
    normal functions belong in a class; a static function is used sparingly
  - A function or variable at the top without `static` is static all the same - the compiler adds it, with a
    warning: "write 'public static' before it, or put it in a class"
  - A function is public or internal; a variable private by default (`static int made`); a class, struct, enum or
    interface may be `private` - its module only (`internal` - the namespace)
  - A module folder without a namespace (`money/`) and the main file are free, as before
* **External libraries** (Task 57.3, D.206, D.213):
  - settings.toml lists each library the project imports - its namespace and its folder, relative to the settings
    file (as a VB.NET project reference):
    ```toml
    [libraries]
    SQL = "C:/vendor/SQL"
    "com.example.SQL" = "../libs/com/example/SQL"
    ```
    then `import SQL.Database` finds `C:/vendor/SQL/Database/`
  - Not listed: `import "C:/vendor".SQL.Database` - the folder holding the namespace, then the names
  - Searched in order: the program's folder, then `[libraries]`; a module in two places is an error naming both
* **Importing a namespace, full names** (Task 57.4, D.208, D.209):
  ```fusion
  import SQL as Q                  // a namespace: Q.Database.name(), Q.Pool.size(), Q.Database.Conn c
  import SQL                       // SQL.Database.name()
  import SQL.Database              // Database.name(), and the full name SQL.Database.name()
  import B.Database as BD          // a second Database - an alias needed (BD.name(), B.Database.name())
  ```
  - A namespace import loads only the modules the file uses; `Q.Nope.x` is an error ("Namespace SQL has no module
    'Nope'")
  - Two imported modules with the same name are an error until one (or both) gets an alias
* **Fusion's own modules** (Task 57.5, D.208, D.210): the namespace `Fusion` is reserved for them - a folder or a
  `[libraries]` name Fusion is an error
  - `Fusion.Core` - the built-ins (print, write ...) - is always there; `import Fusion.Core` changes nothing, and
    `Fusion.Core.print("x")` is print's full name
  - `Fusion.Currency` (src/stdlib/Fusion/Currency/) is added when a program uses money, or with `import
    Fusion.Currency`; `Fusion.Currency.Currency.places("JPY")` its full name

**Words (D.136, D.204, D.205):**

| Word | What it is | Example |
|---|---|---|
| Namespace | A supplier's group of modules - a folder holding them | `Fusion` (Fusion's own), `SQL`, `com.example.SQL` |
| Module | A folder of one or more files: classes, interfaces, structs, enums, static variables and functions | `SQL/Database/` |
| A full name | `Namespace.Module.Name` | `SQL.Database.createConnection(...)` |
| A library | One module compiled to one library - later, needs `extern` (MOD.003, FEATURES 57.8) | `Fusion.IO.dll` |

**The truth table (Task 57, Rule 4c)** - each row a test in tests/test_namespaces.py:

| Case | Result |
|---|---|
| A file in `SQL/Database/`, no lines | namespace SQL, module Database |
| ... with `namespace SQL` / `module Database` / both | the same |
| ... with `namespace Shop` or `module Data` | an error naming the line and the folder |
| A file in `money/` with `namespace SQL` | an error: a module without a namespace |
| The main file with `namespace` or `module` | an error: the main file is the program |
| `internal` in `Shop/stock`, used from `Shop/till` | allowed - one namespace |
| `internal` in `Shop/stock`, used from `Office/desk` or the main file | an error |
| In a namespace: a function or variable with `static` | as written |
| In a namespace: a function or variable without `static` | static, with a warning |
| In a namespace: a constant, enum, interface, error type, class, struct | allowed as written |
| In `money/` (no namespace): a function without `static` | free - no warning |
| `private` on a top-level class, struct, enum, interface | its module only |
| `private` on a top-level function | an error |
| `import SQL.Database` - next to the main file / in `[libraries]` / with its path | found |
| ... in two places | an error naming both |
| ... nowhere | an error |
| `import SQL as Q` / `import SQL` | `Q.Database.x` / `SQL.Database.x`; only the modules used loaded |
| `Q.Nope.x` | an error: the namespace has no module Nope |
| `SQL.Database.x` after `import SQL.Database` (or `as D`) | the full name works |
| `import A.Database` and `import B.Database` | an error until one has an alias |
| `import Fusion.Core` / `import Fusion.Currency` | accepted; Fusion.Core is always there |
| `import Fusion.IO`, a folder or `[libraries]` name Fusion | an error - Fusion is reserved |

The earlier design - a `module.fusion` file with `export` lines, one class per file - was never built and is
replaced by the folders above (D.135, D.204).

#### A DSL package and notations - `import dsl` (Task 72.3, D.328, D.332, D.334)

A module may declare short forms; a file that imports it with `import dsl` writes them as if they were Fusion's own:

```fusion
// com/myshop/Pricing/Pricing.fusion - an ordinary module folder
notation {percent}% over {over} : Discount(percent, over)     // at the top - the preferred place

public struct Discount
    int percent
    money over

// main.fusion
import dsl com.myshop.Pricing

void function main()
    Discount d = 10% over 100m          // Discount(10, 100m)
```

- `notation pattern : replacement` - a top-level line; the pattern is words, symbols and holes `{name}`, the
  replacement (after the first `:`) an expression using every hole. `sugar` is the same declaration, interchangeable
  (D.334): `notation` the formal word for libraries and professional code, `sugar` the quick one for small projects;
  messages use the word written. `notation`, `sugar` and `dsl` are words only there
- Where: anywhere at the top level of a file - it works wherever it is written in its file or package; preferred at
  the top, after the file's imports (imports always come first)
- `import dsl X` loads the package like any module (its folder next to the main file, in `[libraries]`, or with a path),
  gives its public names without the prefix as well, and its sugar to **this file only**; the package's own files use
  their sugar too
- A pattern is tried where a value starts (a variable's value, an argument, an element, a return, an assignment) and
  at the start of a statement - in a builder block `debit "cash" 100m` with `sugar debit {account} {amount} :
  debit(account, amount)` calls the object's own method (72.2)
- A hole takes one simple value - a literal (with its suffix), a name, a call, a member, or anything in brackets - so
  `10% over 100m` never reads `%` as the remainder; the match becomes the replacement, checked as ordinary Fusion
- Never a silent pick: two patterns matching the same text, or a pattern's word that is also a name declared in the
  file - a compile error naming both

| Written | Imported with `import dsl` | Result |
|---|---|---|
| `Discount d = 10% over 100m` | yes | `Discount(10, 100m)` |
| `show(10% over 100m)` - an argument | yes | the same, as the argument |
| `[10% over 100m, 15% over 250m]` - elements | yes | two Discounts |
| `(a + 5)% over limit` - brackets in a hole | yes | `Discount(a + 5, limit)` |
| `debit "cash" 100m` - a statement in a builder block | yes | `j.debit("cash", 100m)` |
| `10% over 100m` | no (or a plain `import`) | an error, as before |
| two packages, both match the text | yes | a compile error naming both |
| a variable named `over` in the file | yes | a compile error naming both |
| `sugar {a} {b} : f(a, b)` - holes only | - | an error in the package |
| a hole named twice, never used, or a replacement that isn't an expression | - | an error in the package |
| the replacement gives null (`rate of "XYZ"`) | yes | as ordinary Fusion - a NullError a catch handles; `?.` / `is not null` runs on |

#### Notation variations (72.15, D.335-D.337)

- **Places** (D.335), after the pattern, several with commas: `in arguments`, `in a List`, `as a statement`, `as a value`
  (a declaration's, an assignment's or a return's value), `in <Type>` (inside a builder block of that class, or one
  building on it - checked by the type checker where the parser can't see the block's type); none named - anywhere
- **What ends the pattern** (D.337): the first `:` not in quotes and not in braces; a quoted symbol (`':'`, `'::'`) is
  part of the pattern - matched against the tokens written, in a row
- **Holes** (D.336): `{amount: money}` typed - a value of another type doesn't match (the parser decides what it can
  see - a literal, a typed local; the type checker the rest); `{from: literal}` - text written in the source only;
  `[memo {note}]` optional - its holes passed straight to a call, dropped when missing; `(then {stop})...` / `(, {stop})...`
  repeated - the hole a List (a comma list stops before an item that doesn't fit - 72.16g, D.389); `{block}` last - the replacement ends with `{block}` and the block after the match builds what it
  makes; `{amount...}` - a whole expression, up to the pattern's next word
- **The longest match wins**; two left - an error naming both (and, with typed holes, "give the value a declared type")
- **Fusion's own pairs** (72.7): `notation {from: literal} ':' {to: literal} in arguments, in a List, as a value :
  CharacterReplace(from, to)` in `src/stdlib/Fusion/notations.fusion`, read for every program

| # | Written | Result |
|---|---|---|
| 1 | a notation with no place | tried wherever a value or a statement starts |
| 2 | `in arguments` - used in a call's arguments | matched |
| 3 | `in arguments` - used as a variable's value | not tried - ordinary Fusion (or its error) |
| 4 | `in Journal` - inside `Journal() { }` / `with j { }` | matched - `j.debit(...)` |
| 5 | `in Journal` - inside another class's block | an error: written for a Journal block |
| 6 | an unknown place (`in argument`) | an error at the notation, listing the places |
| 7 | `{from: literal}` given a variable | not a pair - ordinary Fusion's error |
| 8 | `{amount: money}` given an int (`12`, an `int` local, a call giving int) | that notation doesn't match; another may; none - an error naming the hole and the type |
| 9 | two notations fitting the same text after types and length | an error naming both |
| 10 | `ok ? 'x' : 'y'` with the pair notation loaded | the conditional |
| 11 | `machine "Door" { state "Closed" { on "open" go "Open" } }` | each `{block}` builds its object; `in State` reaches it |
| 12 | every 71.2d-71.2d3 pair test, the pairs now a notation | passes unchanged |
| 13 | `[memo {note}]` left out / given | the call without / with `memo = note` |
| 14 | `route "A" then "B" then "C"` / `route "A"` | `Route(["A", "B", "C"])` / `Route(["A"])` |
| 15 | `charge price * qty + delivery to "sales"` | `charge("sales", price * qty + delivery)` |
| 14b | `route "A", "B", "C"` - `(, {stop})...` (72.16g, D.389) | `Route(["A", "B", "C"])` |
| 14c | `[route "A", "B", route "C"]` - the next item starts a notation | two Routes - the list stops before `route` |
| 14d | `plan(route "A", "B", 5)` - `{stop: string}` | 5 doesn't fit - plan's own second argument |
| 14e | the same with `{stop}` untyped | 5 read as a stop (its type error); `plan((route "A", "B"), 5)` ends it |
| 14f | `route "A" then 42` - a word, not a comma | 42 is the notation's - the error names `{stop}` |
| 16 | a pattern: `[` not closed, `{block}` not last, `{x...}` last, an optional hole inside an expression | an error in the package |

#### A notation's errors - in the words the user wrote (72.16a, D.385)

A type error in a hole's value names the notation, its package and the hole, at the value's own place; a second line
shows the Fusion it became. Any other error (a name not found, an error in the notation's own code) is said as usual.
```text
Discount d = "ten"% over 100m
main.fusion:4:18: the sugar '{percent} % over {over}' (com.myshop.Pricing): {percent} takes an int - got string
    it became: Discount("ten", 100m)
```

| # | Written | Error |
|---|---|---|
| 1 | a hole given a value of the wrong type (an argument, a named argument, a List element) | the notation and its hole, at the value; `it became: ...` |
| 2 | a repeated hole - one value wrong (`route "a" then 6`) | at that value only |
| 3 | a whole-expression hole (`charge a + "y" to "sales"`) | the hole; the expression as written in `it became` |
| 4 | a name not found in a hole | as usual - the name |
| 5 | a typed hole the type checker refuses (`{amount: money}` given a call giving int) | as before - "takes {amount: money} - here it is int" |
| 6 | a hole given an object that is null - no check / `?? Box()` | a NullError a catch handles / runs on (Rule 4b) |

#### `--expand` - what each notation became (72.16b, D.386)

`python main.py main.fusion --expand` checks the program as a build does, then prints one line per notation and per
builder block - file and line, what was written, the Fusion it became - sorted by place; nothing is built. Fusion's own
library files are left out. With errors the list is printed, then the errors, and it ends with 1.

| # | Used | Line |
|---|---|---|
| 1 | `10% over 100m` | `main.fusion:4   10% over 100m   ->  Discount(10, 100m)` |
| 2 | `[5% over 50m, 20% over 500m]` | one line per element, once each |
| 3 | `Store s = Store() { stock 12 of "chairs" }` | `block building s (Shop.Store) -> s.add`, then the notation's own line |
| 4 | a nested block (`state "Closed" { ... }`) | `block building a Machines.State -> <the new Machines.State>.on` |
| 5 | none | `No notations or builder blocks` |

#### `@deprecated` on a notation (72.16d, 69.1's annotation, D.280)

`@deprecated("why")` on the line above a `notation` / `sugar` line - the text optional, written as it is (no `{...}`).
Read with the rule from tokens (`deprecated_before`, sugar.py), so a package's notations carry it when imported.

| # | Case | Result |
|---|---|---|
| 1 | a use in another file | `warning: the notation 'send {box} to {place}' from Shop is deprecated: use ...` at the use |
| 2 | no text given | the warning ends at `is deprecated` |
| 3 | two uses on one line / on two lines | one warning / two |
| 4 | a use inside the notation's own module (its folder) | no warning - the module may still use it |
| 5 | the notation it points to | no warning |
| 6 | `@todo` (or another) before a notation | a parse error: only `@deprecated` goes on a notation |
| 7 | the program | builds and runs as before - a warning, never an error |
| 8 | a hole given null - no check / `?? Box()` | a NullError a catch handles / runs on, still warned (Rule 4b) |

#### Tests for a DSL's author - `--expand --expect` (72.16e, D.388)

`python main.py tests.fusion --expand --expect [file]` checks the program as a build does - nothing built, so a test
never reaches the program shipped (D.388) - then compares; one line per difference, `[OK]` / `[FAIL]` last; 0 or 1.

| # | Case | Result |
|---|---|---|
| 1 | the expansion the same as the file | `[OK] tests.fusion: the expansion matches expected.txt, 0 expected error(s) found` |
| 2 | only the spaces between columns differ | the same - they don't count |
| 3 | a line changed | a short diff - `-` the file's line, `+` the expansion's now |
| 4 | `// expect error: text` and that line's error contains it | found - counted in the `[OK]` line |
| 5 | ... and that line has no error / another one | `tests.fusion:4: expected an error with 'text' - no error there` / `- its error: ...` |
| 6 | an error no line expects | `not expected: <the error>` |
| 7 | a parse error | can be expected too - the first one only, as the parser stops there |
| 8 | `--expect` with no file | only the errors are checked |
| 9 | the file named doesn't exist | an error saying how to write it: `--expand > expected.txt` |
| 10 | a hole given null - no check / `?? Box()` | the known null an expected error (D.117) / the expansion shows `nothing ?? Box()` (Rule 4b) |

#### Fusion's own DSL packages - `Fusion.StateMachine`, `Fusion.Rules` (72.8, D.338-D.341)

- `import dsl Fusion.X` (or `import Fusion.X`) loads a folder of `src/stdlib/Fusion/` as a module - its names full
  (`Fusion.Rules.DecisionTable`), its public names and notations without the prefix in the file importing it with
  `dsl`; Fusion.Core and Fusion.Currency stay as before (57.5); an unknown one an error listing Fusion's modules
- A generic class works as a builder block's object and as a notation's `in <Type>` (`DecisionTable<Order, money>`
  is a DecisionTable); a name written inside a nested builder block is resolved like any other

| # | Written | Result |
|---|---|---|
| 1 | `fire("open")` - the state has the move | the new state; `history` grows |
| 2 | `fire("lock")` - no move from here | an Error, the state stays (D.339) |
| 3 | a move `when hasKey` - the guard false | as 2 |
| 4 | `go "Opne"` - no such state | an Error thrown as the machine's block ends (72.10) |
| 5 | a start naming no state; a state named twice | as 4 |
| 6 | a table: two rows match | the first wins (D.340) |
| 7 | a table: no row matches | `otherwise`'s value |
| 8 | a table without `otherwise` | thrown as its block ends; one made without a block - at `decide` |
| 9 | `decide(x)` - x null, the test reads `c.name` / `c?.name ?? ""` | a NullError a catch handles / runs on |
| 10 | the notations without `import dsl Fusion.StateMachine` | ordinary Fusion's error |
| 11 | `import dsl Fusion.Machines` | an error listing Fusion's modules |
| 12 | `StateMachine<DoorState, DoorEvent>`, `state Closed { on Lock go Locked }` | short names in the block - the enum values (D.368) |
| 13 | `on Open go ...` - Open a state and an event | compile error - write DoorState.Open or DoorEvent.Open |
| 14 | `on Clos go ...` (a typo); `go Lock` (an event where a state goes) | compile error |
| 15 | `door.fire(Lock)` outside the block | compile error - full names outside (D.199) |
| 16 | `StateMachine` alone | `StateMachine<string, string>` - the string machine (D.372) |
| 17 | `hit = Hit.Unique` - two rows true / `Hit.Collect` - `decide` / `decideAll` | an Error naming both rows / an Error / every match (D.367) |
| 18 | a machine of enums that may be null - `fire` / with `is not null` | a NullError a catch handles / runs on |

#### A builder that checks itself - `implements Built` (72.10, D.342-D.345)

- `interface Built { Error function validate() }` is built in - added to a program that implements it; a class
  implements it itself, through its parent class, or through an interface that builds on it
- Every builder block that builds such an object ends with `Error e = obj.validate(); if e { throw e }` - nothing
  else changes; a class without Built is never checked (tests/test_builder_check.py)

| # | The block | The class | `validate()` gives | Result |
|---|---|---|---|---|
| 1 | a declaration's set-up block | implements Built | nothing | runs on |
| 2 | a declaration's set-up block, in try | implements Built | an Error | the catch gets it |
| 3 | a declaration's set-up block, no try | implements Built | an Error | the program stops with its text |
| 4 | nested `section("B") { }` | both implement Built | an Error from the inner one | the inner checked first, thrown at its end |
| 5 | `with obj { }` | implements Built | an Error | thrown as the with block ends |
| 6 | any | has `validate`, not Built | - | never called |
| 7 | any | inherits a class that implements Built | an Error | as 2 |
| 8 | any | implements an interface built on Built | an Error | as 2 |
| 9 | - | implements Built, no `validate` | - | compile error (the interface's) |
| 10 | - | `bool function validate()` | - | compile error (the interface's) |
| 11 | `validate` reads `owner.name` - owner null / `owner?.name ?? ""` | implements Built | - | a NullError a catch handles / runs on (Rule 4b) |

**Every problem at once - `problems()` (72.16c, D.387):** a Built class may also give `List<Error> function problems()`;
then each builder block ends with it instead of `validate()`.

| # | `problems()` gives | Result |
|---|---|---|
| 12 | an empty List | runs on |
| 13 | one Error | thrown as it is |
| 14 | several | one Error: `2 problems:` and a line `  - <message>` each, in the order given |
| 15 | nested blocks, both with `problems()` | the inner checked first (as row 4) |
| 16 | a `with obj { }` block, uncaught | thrown as it ends; the program stops with its text |
| 17 | `int function problems()` | compile error: `Odd's problems() must give List<Error>` |
| 18 | a field named `problems` (not a method) | `validate()` as before |
| 19 | reads `owner.name` - owner null / `owner?.name ?? ""` | a NullError a catch handles / runs on (Rule 4b) |

#### Versions - `Tax.Version.getVersion()` (72.13, D.361-D.365)

- A library states its version in `package.toml` (`[package] name, version` - the module's folder, else its
  library's root) and / or on its module line: `module Tax version "1.4.2"`; the program's own is `[project] version`
- The form: at least major.minor.patch, then anything (`1.4.2`, `1.4.2.0-beta`, `1.4.2.alpha`, `1.4.2+145`) - a
  string, kept as written; no ordering, no ranges - the developer's own code checks (tests/test_versions.py)

| # | Stated | `[libraries]` names | Result |
|---|---|---|---|
| 1 | module line `"1.4.2"` | - | `Tax.Version.getVersion()` is `"1.4.2"` |
| 2 | package.toml `"1.4.2"` | - | the same |
| 3 | both, the same | - | the same |
| 4 | both, different | - | compile error naming both places |
| 5 | none | - | `""` - never null |
| 6 | `"1.4"`, `"v1.4.2"`, `"1.4.2-"` | - | compile error - at least major.minor.patch |
| 7 | `"1.4.2"` | `version = "1.4.2"` | builds |
| 8 | `"1.4.3"` | `version = "1.4.2"` | compile error - the build names another |
| 9 | none | `version = "1.4.2"` | compile error - the library states no version |
| 10 | package.toml with another key | - | compile error - name, version only |
| 11 | `Version.getVersion()` in the program | - | `[project] version`; in a library, the library's own |
| 12 | the program declares its own `Version` | - | its own - nothing added |
| 13 | `--version` | `[project] versionLibraries = true` | the program's line, then each library and its version |
| 14 | a `Version` held in a variable, null / `?.` | - | a NullError a catch handles / runs on (Rule 4b) |
| 15 | `[project] version = "1.0"` | - | settings error - at least major.minor.patch, fix `"1.0.0"` (Q.222 A) |

[< 140 Collections](140-Collections.md) | [Index](index.md) | [160 GameExample >](160-GameExample.md) <!-- nav -->
