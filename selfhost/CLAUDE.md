# selfhost/ - the Fusion compiler written in Fusion (Task 28)

Built by the Python compiler (`python main.py ...`). The Python compiler stays the real one
until self-hosting is fully independent (Task 35).

- `main.fusion` - the driver: `main.exe program.fusion [--tokens] [--runtime DIR]
  [--leak-check]` - writes program.c next to the source and calls GCC (28.6); reads each imported module once - its folder `<folder>/<name>/` next to the program, every `.fusion` file in it, sorted, each its own entry (35.15d; codegen `moduleDecls` gives them one scope); asks GCC its target (`gcc -dumpmachine`) - a Windows program gets an 8 MB stack (35.14d, Q.255)
- `lexer/lexer.fusion` - source bytes -> tokens, the same tokens as the Python lexer (28.2)
- `parser/parser.fusion` - the parser (the tree it builds in ast.fusion - 28.3; enums, match, List / Map types, `byVal` -
  35.13a; variant names can't be keywords, case-insensitive: EnumDecl, MatchStmt, CaseArm; `import`, `public`, `T, Error`
  results `TypeRef.Fails`, captures - 35.14a), then tokens -> tree; each function returns {node, pos} (28.3); `nestingCheck` - how deep brackets and blocks go, counted over the tokens first (HP.10, 255); `--ast`
  prints the tree, one line per declaration (tests/test_selfhost.py AST_CASES)
- `parser/ast.fusion` - the syntax tree: enum Node, enum TypeRef (28.3) - a file of module parser (35.15d)
- `parser/guards.fusion` - the null guard (35.1e), as the Python compiler's null_guards.py: the parser calls it as it
  reads - `c?.f()` a statement becomes an `if`, `c?.x ?? d` a `Node.Choice`, a guarded test in a condition
  `(c != null) and (...)`; `!` around one, `?.` / `??` after a call - errors
- `codegen/settingsTable.fusion` - every built setting and its default (35.1f4), written by tools/selfhost_settings.py
  from files/fusionSettings.xml - never edited by hand
- `codegen/codegen.fusion` - tree -> C, checking types in the same walk (28.4 + 28.5); `List<T>` (35.13b) - a counted block
  per element type, its C functions written once per type (`listSection`), shared when passed, deep-copied by `byVal`;
  `Map<K, V>` (35.13c) - the same, keys in the order added plus a hash index; enums (35.13d) - a plain one an int, one
  with data a struct - its tag, then a union of each value's fields (`enumStruct`; 35.16b: `fieldTags`, copy / free / == by the tag), a field holding the enum itself boxed
  (`TypeRef.Boxed`, code generator only), a value over 128 bytes its own struct and one box (35.16c - `valueBytes`, `largeStruct`, "#large:"); `match` (`genMatch`) on an enum and on values, `break` in a case ending the match (35.13e); errors (35.14b) - every failure travels: a check jumps to `unwind()`, each expression puts its own label there (freeing its temporaries so far), the statement its failure block (trace line, frees, return), a capture takes the error;
  modules (35.14c) - before the code is written each name gets its full name (`m__f`, C `fu_m__f`: `resolveNode`, scopes
  followed so a local hides a module's name), the program and its modules one list of declarations;
  built-ins (35.14d) - `builtin(name)` is the table: each one's C function, parameters, result, whether it can fail;
  numbers (35.1b) - `wholeRank` (byte/short/int, long, int128, int256), a literal's type from its value
  (`wholeLiteral`), `**`, `%` on decimals (`fmod`), number casts, numbers as conditions (`numbersAsBool`);
  classes (35.1c) - `TypeRef.Object` (set when names are resolved), each class split by `classParts` into its fields
  and functions (`Car__drive(this, ...)`, constructors `Car__new`, `Car__new_2`), `classSection` the C (make, retain,
  release, set, clone); inheritance (35.1c2) - a parent's fields first, `C__m__virtual` dispatchers; statics and properties (35.1c3) -
  a const its value (`#const:`), a static a global `fusion_g_C__X` set up by `C____setup`, a property get_X / set_X; interfaces and events (35.1c4) - an
  interface an empty class (`interfaceDispatch` - its methods by the object's class record), `#implements:C`,
  `fusion_sh_is` / `fusion_sh_cast`; an event (parser `parseEvent`) a hidden List and add_ / remove_ / fire_; errors (35.1d) - `genTry`: a failure
  inside a try goes to its catch (`Ctx.failTo`), the finally copied before a return / break / continue (`finallyCopies`);
  error types Named("Error.X") - `genErrorMake`, `errorSection` (each type's data), `errorKindSetup` (main's kind table);
  null (35.1e) - `nullOf` (null where an object or enum goes), `genChoice` (a Choice), `case null`, a Default class
  (`#default:C` - `madeByDefault`); the smaller syntax (35.1f1) - `? :` a Choice, `unchecked` a Passing("unchecked", block)
  (`Ctx.wraps` - fusion_wrap_*), `fall match` its subject a Passing("fall", x) (`caseTest`, the case number first);
  loops (35.1f2) - the parser makes `do` / `loop` while-true loops, a `with` part Block([Passing("pass", body), checks]),
  labels Passing("label:x", loop), `loop` without its own limit Passing("limited", loop); `genLoopStmt` adds each loop's
  `LoopInfo` (`Ctx.loopInfos` - its label, `continue` target, pass counter), `genLoopBody` the counter, the limit and
  the label after the pass block, `genLabelledJump`, `loopCount` (`loopCounter`); module variables and consts (35.1f3) - registered in
  `combined` as a class's statics (`#static:` / `#const:` by full name, `moduleGlobal`), set up by `<mod>____vars__setup`;
  `assert` a Passing("assert", Call(#assert, ...)) - `genAssert`; `let` / `var` without a type Prim("#infer") - the
  value's type, or (`let x` alone) the value `firstAssigned` finds; a const as an array size (35.1f3b) - the parser's
  TypeRef.Sized, made an Array by `resolveType` from `Scope.sizes` (`knownSizes` folds every whole-number const first);
  settings in the code (35.1f4) - `readSettings` (the defaults, then the block's lines - the lexer's `settingsBlock`,
  passed by main) into "#setting:section.name", `genSetting` a literal, `f()?` a Passing("marked", call), `f() ? d` a
  Passing("fallback", ...) - only a capture's value (`genCapture`, `fallbackProblem`); `byVal` on a parameter (35.1f5) - the parser's
  "#byVal:x", made a copy first by `byValParams`; `return err` of a held Error - `genReturn`; generics (35.1g) - a
  generic function a Passing("generic:T,K", function), `first<int>` a Node.Generic; `genGenericCall` binds the types
  (`bindTypes`) and calls the copy, or notes it ("#wants") - `generate` runs `generateAll` again with the copies
  made (`genericCopies` - the function resolved again with `Scope.bindings`), until none is new (a round that fails
  for want of a copy goes again); struct methods (35.1g2) - `structParts`: each method `S__m(S* this, ...)`, `this`
  the caller's struct (never copied), "#structmethod:"; generic structs - the parser's Passing("generic:A,B", Struct)
  and TypeRef.Applied (`Pair<int, string>`), named by `resolveType` (`Pair__int__string`, noted in the module list
  `namedCopies`) or worked out from the values by `genGenericCall` ("#genericstruct:"); `combined` makes each copy
  (`structCopy`, "#copyof:" its types) at its end; a generic's own signature keeps Applied (`signatureScope`)
- `settings.toml` - `[build] stackSize = "256MB"` (HP.10 - the compiler's own stack, about 54 KB a level); `[memory] ownership = "relaxed"` (was `assignment = "share"`): pinned until the code generator's context
  handling is reworked for "move" (Task 35, D.107)

Tests: tests/test_selfhost.py builds this with the Python compiler, then compares the tokens
on every example and, for each program in SLICES, what the built program prints.
Language gaps found while writing it: task/selfhost_report.md (28.8).
- `prototype/` - measurements for 28.1.2 (task/selfhost_subset.md, "28.1.2 results")
  - `lex_bytes.fusion` - pattern B over `bytes`: the source is read-only, a function returns
    one token, the caller collects them. The pattern the compiler uses
  - `lex_string.fusion` - the same over `string` characters (`text[i]`)
  - `lex_struct.fusion` - pattern A: one struct copied at every step (what not to do)

The C it writes: the settings' #defines, `#include "fusion_runtime.h"` (`runtime/`, the
run-time shared with the Python compiler - 28.1.3), then the program's own code. Build with
`gcc -I runtime ...`.

Rules for the compiler's code (from 28.1.2):
- read the source as `bytes` (`readBytes`), never index a `string` in a loop
- never return a struct holding a big list from a function called per token or node; keep
  big lists read-only parameters or the caller's local variables
