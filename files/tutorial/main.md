# The Fusion site - what will be built

A simple view of the site. The **top bar** holds the site's parts - not the tutorial itself; each part may have its own
**index** on the left. In an index (as w3schools' C# tutorial): the main items are always visible; only an item with
items of its own folds (a caret on the right); a group heading never folds. Each lesson's example is a real program
from `examples/`, built and run by the test suite. `tutorial.json` holds the same structure for the site.

```text
Top bar
|
+-- Home                  what Fusion is, why, and its major features          index.html
|   +-- Welcome
|   +-- What is Fusion?
|   +-- Why Fusion?
|   +-- Major features   (folds)
|   |   +-- Code as Infrastructure / Syntax without lock-in / One owner, one writer / FSMA / Services /
|   |       Native through C   (as README's six features - 2026-12-01)
|   +-- What works today
|   +-- Start learning  -> Learn
|
+-- Learn                 the tutorial - a page per item (learn/<name>.html, tools/site_lessons.py)   learn/learn.html
|   +-- Fusion HOME / Intro / Get Started
|   +-- Fusion Syntax (folds)         long lines, call chains over lines
|   +-- Fusion Output / Comments
|   +-- Fusion Variables (folds)      Declaring, let and var, const, Constants and assert
|   +-- Fusion Data Types
|   +-- Fusion Numbers (folds)        long and short, wide numbers, writing numbers, overflow, numbers as conditions,
|   |                                 decimal, fixed(n), money, the Currency module
|   +-- Fusion Type Casting / User Input
|   +-- Fusion Operators (folds)      Arithmetic, +=, ++ and **, Comparison, and / or / not, the conditional
|   +-- Fusion Strings (folds)        Strings, Interpolation, the string library, Unicode and bytes, single quotes,
|   |                                 operations, changing a character, printing an object, encodings, converters
|   |                                 and replacement pairs, limits, characters or bytes, whole characters, raw bytes
|   +-- Fusion If...Else (folds)      if, else if, else; elif
|   +-- Fusion match (folds)          match, ranges in a case, switch, default and guards, fall match, match as a value
|   +-- Fusion While Loop
|   +-- Fusion For Loop (folds)       for, ranges and step, foreach
|   +-- Fusion do-while / Fusion loop
|   +-- Fusion Loop Checks (folds)    checks and labels, loopCounter
|   +-- Fusion Arrays (folds)         arrays, growable, 2 and 3 dimensions, length, copying, combining, resizing,
|   |                                 jagged, toCSV, the Array class, as a Collection, one slot, many-dimension lessons
|   +-- [Fusion Functions]            Functions (folds: blocks, module variables, templates, at the call, functions as
|   |                                 methods), Parameters, Lambdas, Any number of values, Doc comments
|   +-- [Fusion Classes]              Structs (folds), Classes (folds: methods, statics, getters, constants, Default,
|   |                                 copies, as text, set-up and builder blocks, builders that check themselves,
|   |                                 every problem at once,
|   |                                 values in a DSL - exact),
|   |                                 Interfaces, Inheritance, Properties, Events, Annotations, Enums (folds)
|   +-- [Fusion Collections]          Lists (folds), Maps (folds), Generics (folds)
|   +-- [Fusion Errors]               Errors (folds), try / catch, the null guard (folds)
|   +-- [Fusion Ownership]            Ownership (folds): moving, borrowing, readonly, a readonly result, one writer,
|   |                                 moving strings
|   +-- [Fusion Programs]             Modules and imports, Namespaces, Scripts, Files, The files of a folder, Running programs, Settings in
|   |                                 the code (folds: seeing the settings, how deep code may go), DSLs (notation / sugar, import dsl),
|   |                                 Notation variations (places, typed / optional / repeated holes, a block),
|   |                                 DSL errors and tests (a notation's error in its words, @deprecated, --expand,
|   |                                 --expect and // expect error:),
|   |                                 State machines and decision tables (Fusion.StateMachine, Fusion.Rules - the methods
|   |                                 in normal code, then the DSL; enums, hit rules), Units (double<Units.Distance<m>>,
|   |                                 12.5<m>; km/h, m2, degC), Versions (Tax.Version.getVersion())
|   +-- [Fusion Examples]             a page per topic folder of examples/ (Basics ... Projects), and a page per
|                                     program - its code, output and the lessons it uses (Section B, 65.2b)
|
+-- Reference Sheets      the big ideas in detail, and reference cards          special/reference.html
|   +-- About the sheets
|   +-- [Ownership]              One owner / Moving / Borrowing / One writer / Settings     special/ownership.html
|   +-- [Services]               The problem / What a service is / Using one / Why    (designed - Task 42)
|   +-- [Events]                 What an event is / A complete example / Step by step / Without events (designed - 68.4)
|   +-- [HIDL]                   What HIDL will be / Ideas                             (an idea - Task 41)
|   +-- [Cross Compiler]         Other languages through Fusion / How it is named      (an idea - Task 49)
|   +-- [Reference sheets]       Array Cube / Data Structures / Fusion grammar / Fusion Types / Fusion Library   special/
|
+-- GitHub                the project's repository - opens in a new tab
```
`[...]` a group heading - never folds. `(folds)` an item with items of its own - several may be open at once.

**Built so far (2026-11-22) - a first version to work with, completed later:** `index.html` (Home), `learn/learn.html`
(the Learn index and its first page), `special/ownership.html`, `special/services.html`, `special/hidl.html`, `special/cross-compiler.html` (a
first page each, with its own index), `site.css`, `fusion-code.css`, `tutorial.json`. **2026-11-28 (Task 64):** the top bar is Home, Learn, Reference Sheets, GitHub; Ownership, Services, HIDL and Cross Compiler share the Reference Sheets index (`special/reference.html`), their own group open; a heading opens its page, a sheet opens on the right of the Reference Sheets page (`site.js`). **Next:** the JS - it
builds the bar and each part's index from `tutorial.json`; then a page per lesson.
