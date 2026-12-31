# Fusion - Working File (the active plan only)

Only the plan being worked on now and the next action - nothing done, nothing waiting (user,
2026-11-13). Keep it small.
- Status of every task: `files/FEATURES.md` - `[ ]` open, `[DONE]`, `[POSTPONED to X]` with a one-line why
- Finished plans and old sessions: `task/taskSummaryArchive.md` (verbatim)
- Tasks not started: `task/taskBacklog.md`

---

## HP.6.7 After HP.10 - each item a task of its own, planned in turn (the review's order)
- 35.1 first (the user, 2026-12-30), then `extern "C"` (FUN.011) -> `Weak<T>` (38.3) -> the small console (R22: `new`, `run`, `build`, `test`, `check`) ->
  checked text (72.4) -> grammar modules (72.5) -> GC (38.10); each gets a full plan here before it starts

## 35.1 List B - the self-hosted compiler covers the whole language - approved 2026-12-30
- **Scoreboard now:** 72 of 179 the same, none different, 107 not built yet (`python tools/selfhost_compare.py`)
- **Why first** (the user, 2026-12-30): every feature after it is then built in Fusion, Python only the check and the
  backup (D.418) - not twice; Extern C and the rest of HP.6.7 wait (task/taskBacklog.md "TASK 60.1")
- **Covers:** everything built on the freeze date (D.401) - every example and SYNTAX_REFERENCE program; types checked
  on the way, the other checks last (D.402)
- **Measured 2026-12-30** (179 examples): 30 build with the self-hosted compiler (their output not yet compared);
  the first thing stopping the rest - `class` 33, `try` 10, `interface` 5, `const` 5, `Fusion.Settings` in the code 4;
  over all programs - making an object 55, try / catch 38, float literals 28, `/` 25, `char` 20, `throw` 19
- **Settings:** none new - 35.1l makes the self-hosted compiler read the existing ones
- **How each part is done:** the Python compiler's output is the reference - each program built by both, run, its
  stdout, stderr and exit code compared; a program that matches joins the scoreboard and may never drop off; leak
  check; the bootstrap (35.2) still the same C twice; Linux in Docker at the end of each part
- **Parts** (in this order - by the programs each one unlocks):
	- 35.1b Numbers: `double` `float` `char` `long` `short` `byte`, `/` `%` `**`, literals, conversions, `round`
	- 35.1c Classes: fields, methods, constructors, making an object, `this`, inheritance, properties, events
	- 35.1d `try` / `catch` / `throw`, error types
		- 35.1d1 try / catch / finally / throw - the Python compiler's C shape: a failure in the try jumps to
		  `fusion_catch_N` (its locals freed), typed catches by `fusion_error_is`, `fusion_finerr_N` runs the finally for
		  an error passing through, a copy of the finally before return / break / continue; the context gets where a
		  failure goes (`failTo`, `failOwned`) and the finallies being left
		- 35.1d2 error types: `error X : Parent` - a kind number after Fusion's own, its fields on the heap (`extra`),
		  the program's kind table set as main starts
	- 35.1e Null: `null`, `?.`, `??`, `is null`, `case null` (both ways - Rule 4b); `T?` types were rejected (NUL.004)
		- the guards rewritten as they are read (parser/guards.fusion - as null_guards.py), `Node.Choice` for `??`
		  (35.1f's `? :` uses it), a `Default` class never null (a field of one waits)
	- 35.1f Smaller syntax: `const`, `Fusion.Settings { }`, named and default arguments, `? :`, `elif`, `loop`,
	  `do`, `+=` on a target that calls a function (the rest built in 35.1c4), passing (`byVal` ...), widening - done
	  2026-12-31 (its slices: task/taskSummaryArchive.md)
	- 35.1g Interfaces, generics, function types and lambdas as values - lambdas and function types pass already
	  (syntax_lambdas, functions_demo); the rest is generics, as the Python compiler's generics.py: a copy per set of
	  types, made when the code generator meets a use (only then are the arguments' types known)
		- 35.1g1 generic functions: `T function first<T>(List<T> xs)`, T / K / V / T1 alone in a signature, the types
		  from the arguments or written (`first<int>(xs)`); a copy per set (`first__int`), generated after the
		  functions written in the program, until no new copy is needed - syntax_generics' functions
		- 35.1g2 generic structs, and struct methods: `struct Pair<A, B>`, `Pair<int, string>`, `Pair(1, "one")`
		- 35.1g3 generic classes: `class Box<T>`, T from the constructor's values or from the left (`Garage<string> g =
		  Garage()`), a parent (`Tag<T> inherits Named`), defaults (`<T = string>`), statics per copy -
		  syntax_generics, syntax_generic_defaults, syntax_generic_statics, syntax_generic_parents
		- 35.1g4 conditions (`<T extends Number>`, `implements`), `Collection<T>`, a class implementing `List<T>`,
		  `T... items` packs - syntax_generic_conditions, syntax_array_collection, syntax_list_collection,
		  syntax_list_implementation, syntax_variadic_pack, generics_demo
		- each slice: a test program in SYNTAX_PROGRAMS, the scoreboard, `check.py --no-site`; the full check at the end
		- Settings: none
	- 35.1h The library: the string, List, Map and file functions the examples use
	- 35.1i `decimal`, `money`, units, ranges with `step`, `int128` / `int256`
	- 35.1j Notations and DSLs
	- 35.1k Services and threads
	- 35.1l Settings: reads settings.toml (35.20 with it - nestingBytes, stackSize)
	- 35.1m The checks ported: ownership, readonly, null, services (D.402) - then every example's errors compared too
	- 35.1.T The tutorial: a lesson on the two compilers and how they are compared
- **Size:** the self-hosted compiler is about 7,000 lines, the Python one 47,000 - many sessions; each part
  committed on its own, the scoreboard's number in FEATURES after each

## 35.17b3 the WSL run (waits for the user)

#### 35.17b3 The same in WSL's Ubuntu - once its user is made (the user opens the Ubuntu app once), `--setup-wsl`, then `--wsl`

## Next
- **Next Action:** 35.1g2 (generic structs and struct methods); 35.17b3
  once Ubuntu is set up
