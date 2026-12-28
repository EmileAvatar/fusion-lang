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

#### 35.14 The rest of list A in the self-hosted compiler - the detailed plan (approved 2026-12-28 - Q.254: D.403)

**Settings:** none. **Target:** everything else list A holds (task/selfhost_subset.md "35.12 The fixed list"), so
the self-hosted compiler can build its own source - 35.2 then checks it does so twice, the same. The compiler's
source uses plain `Error` only (no error types of its own), no `try` / `catch`.

**Errors as the Python compiler's (checked 2026-12-27):** every failure travels - an Error returned and a run-time
one (an index outside a List, a missing key) alike; a caller captures either (`string s, Error err = pick(xs, 5)`),
nothing leaks on the way, and one nobody captures ends the program with the call trace (`at pick (...)`,
`at main (...)`). Today the self-hosted compiler stops at once (FUSION_CHECK). *The hard part:* a failure inside an
expression leaves the temporaries in flight (`name(1) + pick(xs, i)` - `name(1)`'s new string) inside a GCC
statement expression that never finishes. So each statement's temporaries move out to the statement: declared
(empty) at its start, freed after it and on its failure path, from where the function's failure path frees what it
owns, adds its trace line and returns - the Python compiler's way.

| Step | What | Tests (built by both compilers: the same output and exit code, leak-free) |
|---|---|---|
| 35.14a | Parser: `import a` / `import a.Name`, `public`, `T, Error function` (the result type marked as one that can fail), `T x, Error err = f()` (a capture), `string... args`, `Error(...)` | `--ast` for each form (AST_CASES) |
| 35.14b | Errors: the `Error` type (`.message`, `if err`), `return Error(...)`, every failure travelling (statements' temporaries freed on the way), a capture, an uncaught one with its call trace - closing the gap 35.13d noted | small programs: returned and run-time errors, captured and not, with strings / Lists / enums in flight |
| 35.14c | Modules - one file a module (D.403): selfhost/parser/ast.fusion moves into parser.fusion, `<folder>/<folder>.fusion` read; each imported module read and parsed once, its names `fu_<module>__<name>` (as the Python compiler's), `mod.f()`, `mod.Struct(...)`, `import mod.Name` then `Name` alone; `public` read, not checked (D.402) | a program of three modules (an enum, a struct and functions shared) |
| 35.14d | Program and library: `main(string... args)`, `exit`, `run`, `readBytes`, `writeText`, `bytes` (`len`, `data[i]`), `lenb`, `toBytes`, `charCode`, `fromCharCode`, `slice`, `left`, `right`, `startsWith`, `endsWith`, `lastIndexOf`, `replace`, `repeat`, `toUpper`, `toHex`, `toInt`, `toString`, `wrapAdd`, `wrapMul` - a table of name, runtime C function and types, as the Python compiler's | small programs per group; the arguments and a file written then read |
| 35.14e | It builds itself: the Python-built compiler builds `selfhost/` (stage 2) and stage 2 passes tests/test_selfhost.py's programs; each gap found fixed here | stage 2 run on the slices |

**Size:** about 2,000 lines of Fusion, 35.14b the biggest (the temporaries touch every expression); a commit per
step. **Risk:** the compiler's own source is about 5,400 lines today (more after 35.14) - its build time and memory under stage 2 are watched
(28.1.2's rules: big lists read-only parameters, never returned per node).

## Next
- **Next Action:** 35.14b - errors in the self-hosted code generator (every failure travels; statements' temporaries freed on the way)
