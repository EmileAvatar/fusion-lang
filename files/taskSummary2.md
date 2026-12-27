# Fusion - Working File (the active plan only)

Only the plan being worked on now and the next action - nothing done, nothing waiting (user,
2026-11-13). Keep it small.
- Status of every task: `files/FEATURES.md` - `[ ]` open, `[DONE]`, `[POSTPONED to X]` with a one-line why
- Finished plans and old sessions: `task/taskSummaryArchive.md` (verbatim)
- Tasks not started: `task/taskBacklog.md`

---

## HP.6.6 / 35.12 Self-host on a fixed list of features (plan - approved 2026-12-27: Q.252 A -> D.401, Q.253 B -> D.402)

**Settings:** none (`selfhost/settings.toml` keeps `[memory] ownership = "relaxed"` until Q.253's checks are
ported - D.107).

**Why:** the review's step 6 - the compiler being rewritten stops growing; a feature off the list waits until
after self-hosting (the freeze, D.392). **Where it stands:** `selfhost/` (3,918 lines of Fusion: lexer, parser,
codegen with type checks) compiles the 18 tier-1 programs, each matching the Python compiler's output
(tests/test_selfhost.py); it can't compile itself - its source uses tier 2 and 3 features (task/selfhost_report.md).

#### List A - what the compiler's own source uses (measured 2026-12-27 with example_subset.py's walk)

| Area | Beyond tier 1 |
|---|---|
| Collections | `List<T>`, `Map<string, T>`; `.add .has .indexOf .join .len .removeAt`; `for x in list` |
| Enums | enums with data, holding themselves (`enum Node { Program(List<Node> decls) ... }`); `match` on them |
| Errors | `T, Error function`, capturing an error (`Ship s, err = load()`), error types, `Error("...")` |
| Modules | `import`, `public`, a module's name before a struct (`codegen.Ctx`) |
| Program | `main(string... args)`, `exit`, `run` (calls GCC), `readBytes`, `writeText` |
| Bytes and text | `bytes`, `lenb`, `toBytes`, `charCode`, `fromCharCode`, `split`, `slice`, `left`, `right`, `startsWith`, `endsWith`, `lastIndexOf`, `replace`, `repeat`, `toUpper`, `toHex`, `toInt`, `toString`, `format` |
| Numbers | `wrapAdd`, `wrapMul` |

Already in tier 1 and used: functions, structs, arrays, strings, interpolation, lambdas, `if` / `while` / `for`,
`break` / `continue`, `+ - * < <= > >= == != and or not`. **Not used** (and not needed to self-host): classes,
generics, interfaces, `try` / `catch`, ownership checks, DSLs, services, money / decimal.

#### Steps (each a sub-task: FEATURES line, `python check.py`, a commit)

1. **35.12a** The list written down - `task/selfhost_subset.md` "35.12 The fixed list" (list A, then list B as
   Q.252 decides); a check (`tools/selfhost_subset.py`, in check.py) that the compiler's own source uses nothing off
   list A - so it can't grow by accident
2. **35.0c** The CRLF column (small, open since 72.3) - the lexer first, as everything reads through it
3. **35.13** Tier 2 in the self-hosted compiler: List, Map, enums with data, `match` - tests: syntax_lists,
   syntax_maps, syntax_enums, syntax_enum_data, syntax_match added to SLICES, each matching the Python compiler
4. **35.14** The rest of list A: errors (`T, Error`, capture, error types), modules and `import`, `bytes`, files,
   `run`, `string... args`, the library functions listed - tests: the tier-3 programs that use them
5. **35.2** It compiles itself, twice: the Python-built compiler builds `selfhost/` (stage 2), stage 2 builds it
   again (stage 3); stage 2's and stage 3's C must be the same, byte for byte - a test, and `check.py --selfhost`
   runs it
6. **Then** list B (D.401): tiers 2 and 3, then the rest of what was built on 2026-12-27, one topic a sub-task; the
   other checks ported with their features (D.402). The Python compiler is kept afterwards - a backup and for
   maintenance (D.401)

**Size:** steps 3-4 are the bulk - the codegen grows by perhaps 1,500-2,500 lines. A step a session or two;
each ends with the suite green. **Done when:** step 5's test passes - HP.6.6 closes there; list B goes on under
Task 35.

#### 35.13 Tier 2 in the self-hosted compiler - the detailed plan (approved 2026-12-27)

**Settings:** none. **Target:** list A's tier-2 part - `List<T>`, `Map<string, T>`, enums (plain and with data,
holding themselves), `match` - plus the few extras the five tier-2 examples use, so each of them builds:
`syntax_lists` (`.sort .filter .reduce .contains .insert`, `lines`, `words`, `byVal`), `syntax_maps` (`.get .keys
.toList`), `syntax_enums`, `syntax_enum_data` (`double`, `formatNumber`), `syntax_match` (nothing extra). The
compiler's own source stays on list A (the "subset" check).

**The C it writes - the same design as the Python compiler's**, ported as text: each List / Map type its own
functions, written on demand (a counted block - retain shares, clone copies deeply, free lets go at 0 -
src/codegen/c_collections.py); an enum with data lowered to a struct with a kind and each variant's fields, boxed on
the heap when it holds itself (c_enums.py `lower_data_enums`); `match` a chain of tests on the kind, binding the
fields. Only the functions a program uses are written. Not byte-identical C - the tests compare what the programs
print, and the leak check (`--leak-check`) on each. *Not chosen:* moving List / Map into `runtime/fusion_runtime.h`
as macros both compilers use - less code here, but it changes the Python compiler's output; a later idea.

| Step | What | Tests (each added to SLICES: built by both, the same output, leak-free) |
|---|---|---|
| 35.13a | Parser: `List<T>` / `Map<K, V>` types, `List<T>()`, a method call on a value (`xs.add(1)`), `enum` declarations (plain, with data), `Enum.Value` / `Enum.Variant(...)`, `match` with cases, bindings and `else` | the tree printed for each form (`--tree`, like `--tokens`) against the expected text |
| 35.13b | `List<T>`: a literal, `.add .len .removeAt .indexOf .has .join`, `xs[i]` read and set (checked), `for x in xs`, passed, returned, freed; then the extras | small programs per method; `syntax_lists` |
| 35.13c | `Map<string, T>`: `m[k] = v`, `.has .len .get .keys .toList`, `for k in m.keys()` | small programs; `syntax_maps` |
| 35.13d | Enums: plain (an int and its name), with data, holding themselves (boxed), a static call | `syntax_enums`, `syntax_enum_data` |
| 35.13e | `match`: on an enum with bindings, on a value, `else` | `syntax_match`; an enum tree like the compiler's own `Node` |

**Size:** about 1,500 lines of Fusion in the parser and code generator; a commit per step. **Risk:** the
compiler's code follows its rules (28.1.2 - big lists as read-only parameters, never returned per node); the
selfhost build time is watched.

## Next
- **Next Action:** 35.13e - `match` in the self-hosted code generator: what syntax_match adds beyond 35.13d's (enums and values done), `break` in a case
