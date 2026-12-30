# FEATURES.md - finished tasks and items (archived)

Every task and item marked [DONE] in FEATURES.md, moved here verbatim on 2026-10-27
(user: "only the open and POSTPONED will be kept"). Task numbers never change, so
commits, code comments and task/taskSummaryArchive.md (the plans and notes) still match.
New finished items are added here when a task is complete.

---

#### 01-04 MVP compiler: lexer, parser, semantic analysis, C codegen [DONE]

#### 05 Cleanup & organization [DONE]

#### 06 Verification & bug fixes (incl. FizzBuzz) [DONE]

#### 07 Git & GitHub [DONE]

#### 08 const keyword [DONE]

#### 09 Fixed-size arrays v1 [DONE]

#### 12 Compiler architecture hardening (typed AST, codegen split, block scoping, memory-model ADR, config) [DONE]

#### 18 Core language foundation ("a simple working language first") [DONE]
	(every part's detail: task/taskSummaryArchive.md, "Task 18 - FEATURES.md detail")
	[DONE] 18.1 Functions: default values, array parameters, lambdas v1 and function types
	[DONE] 18.2 Structs: fields, named arguments, nesting, arrays of structs, arrays as return values
	[DONE] 18.3 Proper strings: values with cleanup, Unicode, interpolation, equality, the string
		library, raw bytes, type classes and method syntax
	[DONE] 18.4 `import` and multi-file projects: modules, `public`, aliases, `--interface`
	[DONE] 18.5 Minimal standard library: List, Map, text helpers, program arguments, console input,
		files, layers core / alloc / std, the word-counter example

#### 23 Examples folder as a showcase [DONE]
	[DONE] 23.1-23.6 One example per SYNTAX_REFERENCE.md section, #list.csv, #run.bat, examples/CLAUDE.md
	[DONE] 23.7 A compiled program waits for a key before its window closes; `--headless` closes it at
		once; no wait when output is redirected (user request 2026-10-11) - #run.bat passes --headless
	[DONE] 23.8 Windows Explorer preview of .fusion files: tools/windows/fusion-file-preview.reg (user request)
	[DONE] 23.9 files/showcase/: Fusion_showcase.fusion + fusion.toml - the whole language, built and
		future, each feature tagged [built] / [designed] / [idea] / [rejected] (user request 2026-10-23)

#### 22 Project tracking restructure (FEATURES.md, SYNTAX_REFERENCE.md, slim CLAUDE.md, check.py) [DONE]
	[DONE] 22.1-22.6 FEATURES.md, SYNTAX_REFERENCE.md, slim CLAUDE.md, working file / archive /
		backlog split, nothing lost, check.py
	[DONE] 22.7 Reliable markers for files that lack them (see task/automation.md)
		[DONE] 22.7a README reduced to goals + pointers to FEATURES.md / SYNTAX_REFERENCE.md
		[DONE] 22.7b A `**Status:**` line under each major section of the language spec (31),
			matching FEATURES.md; the spec's old task numbers changed to the new ones; a duplicate
			"Reserved Words and Operators" heading removed
		(FutureFeatures.md: a task link is added only when an item becomes a task - a standing rule)
	[DONE] 22.8 `check.py --fix-ascii`: non-ASCII characters -> \uXXXX escapes, only where meaning is unchanged
	[DONE] 22.9 `check.py --ship "message"`: every check, then commit + push only if all pass
	[DONE] 22.10 `check.py --example NAME`: build, run and compare one example
	[DONE] 22.11 `tools/patch.py`: apply a list of exact edits, all or nothing
	[DONE] 22.12 FEATURES.md reorganized into phases, open tasks renumbered from 25 (2026-10-11)

#### 25 Enums and tagged unions [DONE]
	[DONE] 25.1 Detailed plan - approved 2026-10-12 (data inside enum; Color.Red, bare names in match cases; else; data only through match)
	[DONE] 25.2 Plain enums: one line / block / braces / End enum, commas optional, explicit values;
		Color.Red, ==, printing, toString / toInt, values(), fromString; as fields, elements, Map
		keys; across modules and in --interface
	[DONE] 25.3 `match` on enums (bare names, every value covered or an else) and on int / byte /
		char / string (constants, else required); several values per case; three block styles;
		break / continue act on the loop
	[DONE] 25.4 Enums with data (tagged unions): Token.Number(42) / named arguments, read through
		`case Number(n)` (copies; `_` skips), ==, copies and cleanup like structs; prints the name
	[DONE] 25.5 Enums holding themselves: Add(Expr left, Expr right) on the heap, or List<Expr>;
		deep copies, ==, cleanup; first value can't hold itself; loops through other types are errors
	[DONE] 25.6 Example examples/expressions (tokenize -> parse into an Expr tree -> evaluate) + docs

#### 26 Error handling: Go-style error returns + try/catch, both on by default, switchable in config [DONE]
	[DONE] 26.1 Detailed plan - approved 2026-10-16 (errors bubble up, capture optional on any call,
		every built-in failure catchable, one catch-all)
	[DONE] 26.2 `Error` and error returns: `T, Error function`, `return Error(...)`, capture on any
		call, `if err`, bubbling (explicit, leak-free), stop at main
	[DONE] 26.3 try / catch err / finally / throw: one catch-all, finally on every exit (return,
		break, continue, errors passing through), rethrow, nesting, three block styles
	[DONE] 26.4 Every built-in failure catchable: index out of range, missing key, conversions,
		files, patterns, fromString, max_length, ... - uncaught still stops ("Runtime error at")
	[DONE] 26.5 Config: `[errors] returns / exceptions` in fusion.toml (both on by default) - turning
		one off makes that syntax a compile error
	[DONE] 26.6 Example examples/errors_demo (capture, bubbling, try / catch / finally, built-in
		failures; the argument "uncaught" shows one nobody catches) + docs
	(part 2 - user request 2026-10-16)
	[DONE] 26.7 Implicit errors: `return Error(...)` in any function; `T, Error function` an optional
		marker (shown by --interface; marked but can't fail: a warning)
	[DONE] 26.8 Capture without a type: `Ship s, err = f()` (`Error err` still works)
	[DONE] 26.9 Custom error types: `error FileError` + fields, `error FileNotFound : FileError`, a
		default message / code, made like a struct, across modules
	[DONE] 26.10 Typed capture `Ship s, FileError err = f()` (captures any error); `err.kind`; `match err`
		with error type names as cases (subtype-aware, the type's own fields inside)
	[DONE] 26.11 Typed catch: `catch FileError e` ... `catch e` - first match, subtypes, unmatched goes on
	[DONE] 26.12 Built-in error types - every one is an Error, a parent catches its children
		(full list with examples: taskSummary2.md "Built-in error types"):
		[DONE] ArithmeticError: DivideByZeroError - NEW check: 7 / 0 and 7 % 0 no longer crash
		[DONE] FormatError: NumberFormatError (toInt("12x")), PatternError (formatNumber),
			HexFormatError (hexToBytes), TextEncodingError (bytes that aren't text)
		[DONE] ValueError: RangeError (toByte(300), negative counts, base), UnknownValueError
			(Color.fromString("Pink"))
		[DONE] LookupError: IndexError (s[9], xs[9], b[9], slice ...), KeyError (m["missing"])
		[DONE] FileError (path): FileNotFoundError, PermissionError, FileReadError, FileWriteError,
			FileTooLargeError, DeleteError
		[DONE] LimitError: StringTooLongError (max_length), ResultTooLargeError (over 2 GB)
		(not catchable by design: out of memory, a List past 536,870,911 elements)
	[DONE] 26.13 Docs + examples: examples/errors_demo with a custom error type, match on error
		types, typed catch, built-in types (FileNotFoundError, DivideByZeroError)
	[DONE] Error handling example (was 16.5) - examples/errors_demo (26.6)

#### 27 Semantic contract and safety (from the ChatGPT review, 2026-10-11; notes.md step 2) [DONE]
	[DONE] 27.1 Bounds checks for fixed arrays: `a[5]` on an `int[3]` crashes today (segmentation
		fault, found 2026-10-11) or, worse, silently overwrites other memory. Every out-of-range
		index must be a clear run-time error, never missed (user: "so we don't miss out-of-range
		errors any more") - reading and writing, array parameters, arrays in structs, arrays of
		structs. Lists, strings and bytes are checked already
	[DONE] 27.1b Indexing an array literal directly - `[1, 2][5]` - generates invalid C (found
		2026-10-16 while testing 26.10)
	[DONE] 27.2 The contract, written in the spec in one place: copying (deep - every copy is
		independent, nested lists too), the equality table (which types `==` / `===` compare),
		`=` in conditions with its ambiguous cases tested, Unicode indexing (code points, not
		what a reader sees as one symbol), integer conversions and overflow, changing a
		collection while looping over it, cleanup on every path (early return, break, exit)
	[DONE] 27.2e Changing a List / Map while a for loop goes over it is a ModifiedWhileLoopingError
		(user decision 2026-10-17: an error, never a skipped element); `=` outside a condition
		says to write `==`
	[DONE] 27.2f int to float: `[numbers] auto_widening` (user decision 2026-10-17) - false (default):
		an int used as a float must fit exactly (a written number that doesn't: compile error;
		a value: PrecisionError); true: widens automatically, with a warning at every place
	[DONE] 27.2b OverflowError: whole-number arithmetic that doesn't fit (2147483647 + 1 wraps
		silently today - against "never change values silently"). User decision 2026-10-17:
		**checked by default** (+ - * unary -, / of -2147483648 by -1, number conversions that
		don't fit) - an OverflowError, subtype of ArithmeticError; **turned off in unsafe mode**
		([safety] mode = "unsafe" - wraps, still never C undefined behaviour). Checks the
		compiler can prove unneeded are left out (constants, range loop counters)
	[DONE] 27.2c Endless recursion: a stack overflow crashes today - a catchable StackOverflowError.
		User decision 2026-10-17: stack use by default (a limit from the real stack size);
		`[safety] max_call_depth` = "max" (default) or a number - a call counter for
		memory-constrained devices
	[DONE] 27.2d Wrapping on purpose: wrapAdd(a, b), wrapSub, wrapMul (hashes, checksums); an
		`unchecked` block turns overflow checks off inside it (user, 2026-10-17) - bounds checks
		are never turned off
	[DONE] 27.3 Interaction tests: features together - a struct holding lists, copied, passed
		through functions and across modules; nested collections; early returns - tests/test_safety.py
	[DONE] 27.4 Block-style equivalence: the same app written 3 times - indentation, braces,
		`End` keywords - 3 .fusion files that must compile to identical C (user request);
		kept as examples and checked by check.py - examples/style_indent, style_braces,
		style_end; tests/test_safety.py compares their C
	[DONE] 27.5 Doc fix: the equality heading in SYNTAX_REFERENCE.md names `!==` too

#### 28 Self-hosting phase 1 - the test run (was 10) [DONE]
	[DONE] 28.0 Prerequisites: analysis (was 10.1) and language features (was 10.2, by Task 18)
	[DONE] 28.1 The subset: exactly what the programs in examples/ need - measured by
		tools/example_subset.py: three tiers (18 / 12 / 14 programs), and gaps A-C (calling GCC,
		shared state, the C run-time) - task/selfhost_subset.md. Target: tier 1 (user)
		[DONE] 28.1.1 `run(command)`: run another program through the shell, wait, return its
			exit code; ProcessError if the shell can't start; std layer; on Windows the command
			goes to cmd exactly as written. Tested: exit codes, output order, a failing
			command, compiling + running a Fusion program from Fusion (a folder with a space),
			an example's exe, Notepad
		[DONE] 28.1.2 Shared state (gap B), measured with three lexer prototypes
			(selfhost/prototype/): a read-only source over `bytes` + one token returned per call
			is fast (20,000 lines in 0.05 s) - no compiler change needed. A struct copied per
			step is slow (5,000 lines: 7.5 s); `text[i]` on a non-ASCII string is very slow
			(52 s) - task/selfhost_subset.md "28.1.2 results"
		[DONE] 28.1.3 The C run-time as a shared file `runtime/fusion_runtime.h` (gap C): the
			includes + run-time every program shares (1,666 lines), written by
			`check.py --runtime` and checked; CCodeGenerator(runtime_include=...) writes a C file
			that only #includes it. All 45 examples print the same both ways (tier 1 is a test)
		[DONE] 28.1.5 `\{` and `\}` escapes: a literal brace in a string or char (found
			2026-10-24 - `"{ "` is an error, and the only way was "\u007B"; the self-hosted
			compiler writes C full of braces)
		[DONE] 28.1.4 `files/Builtins.md`: every built-in function (94), type class and List / Map
			method, generated from the compiler (`check.py --builtins`, tools/builtins_doc.py);
			the "builtins" check fails when it is out of date
	[DONE] 28.2 Lexer in Fusion (selfhost/lexer/lexer.fusion, about 600 lines): every token
		kind, the three block styles, string parts, escapes, numbers in every base; `--tokens`
		matches the Python lexer token for token on all 53 example files (tests/test_selfhost.py).
		Found: a bare `return` in `void main` gave invalid C (fixed in the Python compiler)
	[DONE] 28.3 Parser in Fusion (selfhost/parser/, about 800 lines; `--ast` prints the tree)
	[DONE] 28.4 Checker in Fusion - types checked in the same walk as generating (user decision:
		one walk), in selfhost/codegen/
	[DONE] 28.5 C code generator in Fusion (selfhost/codegen/, about 1,900 lines): all 18 tier 1
		programs print exactly what the Python-built ones print, same exit codes, leak-free
		(tests/test_selfhost.py); built in 5 slices
	[DONE] 28.6 Driver (selfhost/main.fusion): reads the file, writes C, calls GCC with run();
		--tokens, --ast, --runtime DIR, --leak-check
	[DONE] 28.7 Verify: `check.py --selfhost` - 18/18 tier 1 programs the same (output, exit
		code, leak check); also in tests/test_selfhost.py. (Originally:) the Fusion-built
		compiler.exe compiles every example, and those programs
		print the same as the Python-built ones
	[DONE] 28.8 Report: task/selfhost_report.md - what worked, what was awkward (12 entries),
		six suggestions for Phase 2

#### 44 Lessons from the self-hosting test run (task/selfhost_report.md, user 2026-10-26) [DONE]
	The six suggestions of the Task 28 report, most useful first - each makes the next
	self-hosting stage (Task 35) smoother. Plan first; each may become a fusion.toml setting
	where that makes sense (FEATURES.md, top).
	[DONE] 44.1 Module-level variables and constants (`int count = 0`, `const int LIMIT = 3`,
		`public ...` for other modules): set in order before main, freed when main ends, can't
		be hidden by a local name; `[modules] variables` (default true) turns variables off
	[DONE] 44.2 Any function can be called as a method on its first argument: p.moved(1, 2) is
		moved(p, 1, 2) - structs, built-in values, lists, maps, enums; list / map / enum methods
		come first; the method gets a copy. Functions inside structs: 32.1, a fusion.toml
		option, off by default
	[DONE] 44.3 A line break inside ( ) or [ ] continues the line - in both lexers (Python and
		selfhost/); braces still open blocks
	[POSTPONED - user, 2026-10-26: option A, keep the workaround] 44.4 An `Error` return type
		distinct from "can fail" (`Error function f()` means "returns nothing, can fail" - a
		function can't return an Error value; workaround: return the message, `Error(at(...))`)
	[DONE] 44.5 `_` for an unused `match` field (already built in Task 25 - now documented and
		tested); `end` and `var` are ordinary names (lowercase `end` closes a block only before a
		block word) - in both lexers
	[DONE] 44.6 Fast `text[i]` for any string: the run-time remembers the last position found in
		an owned non-ASCII string (forgotten when its memory is freed); the 28.1.2 prototype:
		52 s -> 0.03 s (5,000 lines), over 60 s -> 0.12 s (20,000)

From 34 Example program coverage (was 16) [ ]:
	[DONE] 34.0 Control flow (was 16.1, examples/control_flow) and modules (was 16.7, examples/shop)

From 39 Library trust, isolation & security (was 19) [ ]:
	[DONE] 39.0 Source-level attack defenses: Trojan Source, homoglyphs, ASCII identifiers (was 19.6)

From 40 IR layer and LLVM backend (was 11, 15.1) [ ]:
	[DONE] 40.0 Research & design (was 11.1)

From Later / advanced (after MVP):
	[DONE] Masking functions in the core string library: formatMask, digitsOnly, mask, maskEmail
		(design and all 9 decisions: spec "Masking", Task 18.3.6f; built 2026-10-10)

	[DONE] Fast `text[i]` for any string (found in 28.1.2, 2026-10-24) - done as 44.6

	[DONE] Bounds checks for fixed arrays - Task 27.1

#### 29 Mutable vs. fixed strings, templated strings, string pooling (was 17) [DONE]
	[DONE] 29.0 Prefixes decided (user, 2026-10-27): no `m"` (a plain string can change), no `f"`
		(`const string` is fixed), no `p"` (literals are already stored once); `a"` (ASCII) -
		with `extern` calls (Later); templates: `template string greet = "..."` (29.3)
	[DONE] 29.1 Changing a character in place: `s[i] = c` - that variable's text only, index
		checked, a wider character moves the rest (tests/test_string_put.py)
	[DONE] 29.2 Fixed strings = `const string` (no new type): `s[i] = c` on one - or on a string
		inside a const struct / array - is a compile error; a copy can change (spec "Constants")
	[DONE] 29.3 String templates: `template string greet = "Hello {@1} - {city}"`, then
		`greet("Ann")` - a fixed text that works as a function (no `t"` prefix, user
		2026-10-27); values counted at compile time; {name} read when called (a local template
		is expanded where it is called); passed where a function type is written (4b); private
		to its module (tests/test_templates.py)
	[DONE] 29.6 Examples (syntax_string_put, syntax_templates), spec "String Implementation" / "Constants", no new built-ins

#### 30 Nulls, empty values, number conditions, the conditional operator (was 14) [DONE]
	Design: Nullable_Values.md and spec "Null Handling" (user decisions 2026-10-27). Only class
	objects can be null, so the null guard itself waits for classes (Task 32); what doesn't
	need classes is built now.
	[DONE] 30.0 Bug (found 2026-10-27): `int numbers[]` was read silently as a plain int and an
		empty list, and `int x = 5 print(x)` as two statements - a statement must now end its
		line (or block); the C-style array form gives a clear error until 30.10
		(tests/test_statement_end.py)
	[DONE] 30.1 The model decided (user, 2026-10-27): only class objects can be null; strings,
		arrays, List, Map never null (empty by default); `?.` guard, `??`, checks, number
		conditions - Nullable_Values.md, spec "Null Handling"
	[DONE] 30.8 `.len` and `.length`, with or without brackets, on strings, bytes, arrays, lists
		and maps - the same as len(x); a struct field or the program's own function of that
		name comes first (tests/test_length_sugar.py)
	[DONE] 30.7 The conditional operator `(condition) ? a : b` - one line, gives a value; only
		the chosen value runs; strings always fresh (tests/test_conditional_operator.py)
	[DONE] 30.9 Numbers as conditions: `[conditions] numbers` = "positive" (default - zero and
		negatives false) / "nonzero" / "off" (user, 2026-10-27). Only in `if` / `while`
		conditions (and / or / not inside them); `count == true` follows the setting,
		`count === true` is false, `bool b = count` is always an error
		(tests/test_number_conditions.py)
	[DONE] 30.6 Docs & examples - shipped with each part: SYNTAX_REFERENCE (syntax_length, syntax_conditional, syntax_number_conditions), spec, Nullable_Values.md, Arrays.md

From #### 30 (reopened 2026-10-28 - null enums, case null, fall match):
	[DONE] 30.11 Enums can be null (tests/test_null_enums.py) - user, 2026-10-27/28: an enum is treated as a reference type
		like a class - `Status s` with no value is null, not the first value (today: the first
		value, Task 25). `s = null`, `== null` / `!= null` / `=== null` / `is null`,
		`s?.null` / `!s?.null`; using a null enum (toString, toInt, its data) is a NullError
		(a new built-in error type); the "first value can't hold the enum" rule (25.5) goes.
		`s?.toString() ?? x` waits for 30.2
	[DONE] 30.12 `case null` in a `match` (tests/test_case_null.py) - user, 2026-10-28: at most one, on any type (a library may
		send a null). A null never equals a case value: it goes to `case null`, else to
		`else`, else nothing runs - never a NullError. `break` inside any `match` ends the
		match; `continue` acts on the loop (it used to leave the loop)
	[DONE] 30.13 `fall match` (tests/test_fall_match.py) - user, 2026-10-28: falls through - after the matching case, the next
		cases' code runs too, until a `break` (as C / Java / C# `switch` do). A plain `match`
		never falls through

#### 31 Config file in any format: fusion.toml / .yaml / .json / .ini (was 20) [DONE]
	fusion.toml stays the default; the others are alternatives (a company that uses YAML,
	INI for legacy hardware / software). User decisions 2026-10-28: taskSummary2.md
	[DONE] 31.1 One reader per format, one set of checks (PyYAML for YAML while the compiler is
		Python; INI true / false only) - src/config/settings_files.py
	[DONE] 31.2 Finding the file: TOML first, then YAML, JSON, INI; none - a fusion.toml is
		written from the master template files/fusionSettings.xml (--no-new-config /
		FUSION_NO_NEW_CONFIG=1 turn it off). `[project] fusionSettingFormat` names the
		format; changing it rewrites the file and keeps the old one as .bak
	[DONE] 31.3 Tests (tests/test_settings_formats.py)
	[DONE] 31.4 Docs: spec "Project Configuration", SYNTAX_REFERENCE, CLAUDE.md, requirements

#### 46 `let` / `var`, `match` as a value, `write` (user, 2026-10-29) [DONE 2026-10-29]
	[DONE] 46.1 `let` (set once, may be later; never changes) and `var` (can change) - the type
		comes from the value; as parameters with a written type
	[DONE] 46.2 `match` gives a value: `match n { 6, 7 : "Weekend", _ : "Weekday" }`; no fall through
	[DONE] 46.3 `write(...)` - print without ending the line (console only, flushed)
	tests/test_let_var_match.py

#### 49 Decisions.md - every feature and decision in one place (user, 2026-10-31) [DONE 2026-10-31]
	Before 32.5 (it keeps later work from contradicting earlier decisions)
	Rule: CLAUDE.md Rule 3b
	[DONE] 49.0 First version of Decisions.md: section 1 features, section 2 decisions, 4 clashes found
	[DONE] 49.1 The design documents' decisions logs: Object_Lifetime, Classes, Arrays, Nullable_Values, Ownership
		D.029-D.056 added; MEM.008, COL.011, COL.012 added; clashes C.005, C.006 for the user
	[DONE] 49.2 FEATURES.md, task/featuresArchive.md (built features), SYNTAX_REFERENCE.md
		39 feature lines added (the showcase ideas, built settings, postponed items); D.059-D.063
		Old Later lines marked: money as a decimal and string(255) replaced, namespaces built
		Clashes C.007 (the word "fixed"), C.008 (`switch` preferred, `match` used) - settled: D.064, D.065
	[DONE] 49.3 The spec and the grammar (files/fusion-language-spec.md, files/fusion.ebnf)
		17 feature lines added (comments, `<>`, `unchecked`, `...`, properties, casts, interop, ...)
		D.060 corrected: an int is used as a float when it fits exactly (27.2f)
		The spec summary fixed where it went against decisions: GC default, nullable strings,
			immutable strings, implicit widening, fields-only structs, locks, one class per file
	[DONE] 49.4 Concurrency.md, Concurrency_Traps.md, files/Service.md
		7 feature lines (version one, settings, the hierarchy, trap checks); D.066-D.075
		Clash C.009 settled 2026-10-31: a group service (D.077)
	[DONE] 49.5 Settings: files/fusionSettings.xml, files/showcase/fusion.toml (built / designed / idea / rejected)
		9 feature lines (the built settings missing, [project], [build], [threads], stack traces); D.076
	[DONE] 49.6 Notes/, FutureFeatures.md, FutureFeaturesCaution.md, task/taskSummaryArchive.md (decisions only)
		11 feature lines (comment blocks, bit type, decimal, arenas, tools, IDE module); D.078, D.079
		Fixed against decisions: Currency live rates (D.022), GC default (D.027), `Shared<T>?` (D.063)
		Marked as replaced in FutureFeatures: decimal money, string prefixes, `type()` arrays
		Clash C.010 settled 2026-10-31: no `.move()`, assigning moves (D.080)
	[DONE] 49.7 The code: what the compiler does that no document records (src/)
		4 feature lines: and / or / not and `func` lambdas, the built-ins, the error tree, reserved inheritance words; D.081
		fusion-summary.md (GC default) and fusion-strict.md (Unique<T>) brought in line; `Unique` keyword: 48.8
	[DONE] 49.8 The user settles each CLASH row; the losing side is fixed in its document
		C.001-C.010 all settled 2026-10-31
		C.001-C.004 settled 2026-10-31 -> D.025-D.028; documents fixed
	[DONE] 49.9 A check in check.py: every feature line has a known area and status; IDs unique and in order
		`decisions` in check.py (tests/test_decisions_file.py): lines under their own area, numbered in
		order, decision rows in order naming a feature that exists, C rows marked CLASH

#### 32 Methods on structs, then classes and interfaces (user, 2026-10-11) [DONE 2026-11-01]
	[DONE] 32.0 Settings housekeeping (tests/test_settings_formats.py) - user, 2026-10-28: names in camelCase, read case-insensitively,
		`_` ignored (`tab_width` = `tabWidth`); `[numbers] overflowWrap` (default false) takes
		over arithmetic wrapping from `[safety] mode = "unsafe"`; `[safety] mode` = safe
		(default; `normal` accepted) / strict (every warning is an error) / unsafe
	[DONE] 32.1 Methods on the program's own structs (`[structs] functions = true`;
		tests/test_struct_methods.py) - (`p.move(1, 2)`) - built-in types have them (18.3.7);
		also 44.2
	[DONE] 32.2 Classes, the rest (plan: taskSummary2.md; truth tables: Classes.md - user, 2026-10-30)
		[DONE] 32.2a Visibility (tests/test_visibility.py): class fields private, functions /
			constructors public by default; module level: structs, classes, enums public,
			functions / variables private; fixed: classes and struct methods in modules
		[DONE] 32.2b Several constructors, chosen by the values given; `this(...)` on the first
			line; a circle, two alike, no match or two matches: compile errors
			(tests/test_classes.py)
		[DONE] 32.2c `static` (tests/test_statics.py): fields, const static, static methods; set-up
			forms A (direct), B (self set-up), C (`static { }`) in that order before main;
			classes by dependency; a circle is an error showing the whole chain; freed last
		[DONE] 32.2d Form B on any variable (tests/test_setup_blocks.py) - `Car c = new Car() {
			c.setEngine("V6") }`: locals, let / const, Lists, class fields (any value, set by each
			constructor first); the block changes its own variable only
		[DONE] 32.2e `readonly` parameters (tests/test_readonly.py) - never changed, deeply;
			passing on is an error only when the other function changes it (calls followed); a
			variable sharing it is readonly; keeping it is an error; a set-up block may change
			the const / let it sets up
		[DONE] 32.2f Printing an object (tests/test_object_text.py): the class name (null:
			`null`) in print / format / "{x}" / toString, one warning per class until ToString (32.5)
		[DONE] 32.2g The `null == null` bug - gave false (the null had no type); now true, as
			`null is null` (tests/test_classes.py)
		[DONE] 32.2h Visibility levels (tests/test_visibility_levels.py): private (the class) /
			internal (the namespace; without one, the module) / public; `namespace A.B` the
			file's first line; module functions public by default; private on a top-level item
			is an error; [visibility] required (default false)
		[DONE] 32.10a Lists and Maps are references with a count (tests/test_shared_collections.py):
			shared in normal code, copied in a struct; `byVal` copies, a `byRef` field shares
			(user, 2026-10-29 - truth table in Arrays.md section 1)
		[DONE] 32.10a.1 `toList(copy = true)` on a List (false: shared) and a one-dimensional
			array (a copy); null on an array / List / Map names the planned nullable setting
		[DONE] 32.10b Minimal classes (tests/test_classes.py): fields, methods, one constructor
			(or none), `new` optional, objects by reference with a count, null, NullError on
			`.`, `==` is the same object; a failing constructor frees its object
		[DONE] 32.10c The catalogue (tests/test_object_lifetime.py): U1-U5, U8, U9, D1-D9,
			R1-R5, C1-C4, T1-T3, O1, O2 - each checks the moment its object is freed
			(-DFUSION_TRACE_OBJECTS); fixed: `for x in [A(), A()]` made new objects every pass
		[DONE] 32.10d Cycles (tests/test_object_lifetime.py): a warning where a class can hold
			itself (directly, through other classes, Lists, Maps, arrays) - once per circle;
			the leak check stops a program that keeps one (exit 5)
		[DONE] 32.10e No counting where one owner is proven (tests/test_object_lifetime.py): a
			local returned is moved - no copy, no counting, not freed (every constructor's
			`return this`, a returned string or List); not through a finally
	[DONE] 32.8 Structs building on structs (tests/test_struct_parents.py): `implements`
		(`extends` / `includes`); an Employee goes where a Person is expected (a copy of its
		Person part); Person's methods work on it; same-name fields warn, `e.Person.tel`;
		`"{e}"` prints every field
	[DONE] 32.13 A struct as text (tests/test_struct_parents.py): `"{e}"` gives
		`name : "Jeff",age : 30`; `x.toCSV(delimiter = ",")` on a struct, a one-dimensional
		array or a List of structs - one heading row (`Person.name`, ...), one row per struct
	[DONE] 32.7 Inheritance (tests/test_inheritance.py, Classes.md section 8): one parent - `inherits` / `extends`
		fields, functions and interfaces inherited; override (required), sealed, abstract, protected
		a call through a parent runs the object's own function (the class table)
		super(...) runs the parent's constructor code; super.f() the parent's own code
		typeOf(x): Person.Employee.Manager; casts down checked while running; favour composition (D.083)
	[DONE] 32.5 Interfaces - also the built-in ones (Classes.md sections 5, 6): `ToString`
		[DONE] 32.5a Interfaces (tests/test_interfaces.py, Classes.md section 7): `interface`, `implements` (several)
			an interface building on several; as a type (variables, parameters, Lists); the object's own function runs
			`x is Circle`; casts written in front, a CastError when wrong; readonly followed through
			default methods behind `[interfaces] defaultMethods` (default false)
			Later: a cast between numbers `(int)d` (TYP.016)
		[DONE] 32.5b ToString, Default, Cloneable; copies of objects; nocopy / noshare
			[DONE] ToString (tests/test_object_text.py): print / format / "{x}" / toString(x) use it,
				also through an interface value; added to a program only when a class implements it
			[DONE] Copies of objects (tests/test_object_copies.py): `byVal` - a new object, each field byVal (D.088)
				Lists / Maps of objects and interface values too; Cloneable with its own clone()
				nocopy (set only in a constructor or clone()); noshare (handed out only as byVal)
			[DONE] Default (tests/test_default_interface.py): a local, field or static of the type is made
				when declared; `= null` makes a new one; a constructor without arguments (may be private)
		(how an object prints; without it the class name and a warning), `Default` (a
		constructor with no arguments, may be private - a variable of the type is never null,
		the object made when declared; `s = null` lets the old object go and makes a new
		default one (user, 2026-10-30); arrays / Lists / Maps implement it), `Cloneable`
		(`clone()` - copies of objects, byVal / toList on a List of objects, nocopy / noshare)
	[DONE] 32.14 List / Map options in the set-up block (tests/test_collection_options.py)
		noDuplicates(), noNull(), readOnly() (after the block) - a DuplicateError / NullError / ReadOnlyError
		a compile error where it can be seen, else while running (D.086); a refused value is freed
	[DONE] 32.4 `Collection<T>`, `Iterator<T>`, `foreach` (tests/test_foreach.py, Arrays.md section 6)
		`foreach (T x in c)` / `foreach x in c` over arrays, Lists, Maps and a Collection<T> class
		a collection gives a new Iterator<T> from iterator() per loop - nested loops work (D.089)
		the looped collection never changes inside a loop - a compile error (D.058); your own class
			only with `[collections] allowChangeWhileLooping` (default false)
	[DONE] 32.6 `List<T>` as an interface with a default implementation - never null
		[DONE] A List as a Collection<T> value (tests/test_list_collection.py): `Collection<int> c = xs`
			its class table answers every Collection function; c.iterator() an Iterator<T> object
		[POSTPONED to 45.10] An array as a Collection<T> value - arrays on the heap first; removing blocked
		[DONE] A Map as a Collection<Entry<K, V>> (tests/test_map_collection.py): Entry<K, V> (key, value)
			`keys()` / `values()` borrowed views (D.095); `.toList()` copies; typed foreach gives entries (D.096)
		[DONE] next() past the end (D.094): null for a string, List, Map, object or enum; a primitive:
			an IndexError "check hasNext() first"; a null string prints null, `s is null` works
		[POSTPONED to 33] Another implementation behind `List<T>` - needs generic classes of your own
	[DONE] 32.11 `[source] caseSensitive` (default true) (tests/test_case_sensitive.py)
		false: names that differ only in case are an error, each pair listed once
	[DONE] 32.12 Commas between struct fields (tests/test_structs.py): needed on one line, not on new lines (D.093)
	[DONE] 32.3 Example (was 16.2): examples/classes_demo.fusion - classes, interfaces, inheritance,
		casts, structs building on structs, a struct holding an object, enums with match, List options

#### Moved out of files/FEATURES.md 2026-11-13 (user): Task 34, and the finished / replaced / rejected
#### items of "Later / advanced"
#### 34 Example program coverage (was 16) [ ] - its two examples are now FEATURES "Later" L14.1 / L14.2
	[DONE - 32.1, `[structs] functions`] Methods on structs (`p.move(1, 2)`) - user-defined classes; methods on
		built-in types are done (18.3.7)
	[REPLACED by 47.2 - a long of minor units, never a decimal] money type (user, 2026-10-24 / 10-27): strict decimal for currency, default 0, written-out
		conversions, rounding half away from zero + a rounding-mode enum (files/Literals.md
		"Money", spec "Complete Type Specifications")
	[REJECTED 2026-10-31, D.058] Changing a List / Map while looping, allowed by a setting -
		the collection being looped over is never changed; build a new one
	[DONE - 32.2h] Namespaces: group related modules (several folders / libraries) under one name
	[DONE] Open: `int?` - decided with Task 30 (user, 2026-10-27): no `T?` types at all; `?` is
		used on a variable (`x?.method()`), and only class objects and enums can be null
		(files/Nullable_Values.md)
	[DONE] fusion.toml: `[build] waitAtExit` - default false (user, 2026-10-28: for development,
		examples and testing; examples/fusion.toml turns it on); --headless never waits
	[DONE] `[structs] holdCollections` (default true) - the struct setting decided 2026-10-24
	[REPLACED by 47.5 - `fixed(255) string name`] Per-field string sizes (`string(255) name`) to match database columns
	[DONE - 32; generics: Task 33, threading: Task 42] Classes, interfaces, inheritance (32), generics (33); enums: Task 25;
		threading: no task yet

#### 51 Documentation clean-up: folders and Markdown files (user, 2026-11-07) [DONE 2026-11-14]
	Markdown stays the format (no HTML pages for now); Decisions.md keeps its format
	Proposal: files/DocumentationSystemProposal.md (from the Mac) - plan: task/taskSummaryArchive.md Task 51
	[DONE] 51.1 Root files moved to files/ (debug scripts to debug/); the root keeps CLAUDE.md, README.md,
		Decisions.md, main.py, check.py, pytest.ini; paths in code and docs updated
	[DONE] 51.2 Decisions.md: a short "Why" column for all 112 decisions (none invented - blanks listed for
		the user); a PROPOSED status (only the user makes it ACTIVE); no superseded rows
	[DONE] 51.3 OpenQuestions.md next to Decisions.md - one line per open question
	[DONE] 51.4 Main.md in the root - what Fusion is for + the map of every file (from CLAUDE.md)
	[DONE] 51.5 Split the spec into files/spec/NNN-Topic.md (then files/FutureFeatures.md) - file list shown first;
		no front matter for now - plain Markdown first (user, 2026-11-07)
		[ ] Navigation (user, 2026-11-08 - mockup Notes/showcase): each file starts and ends with
			`[< previous](..) | [Main](../../Main.md) | [next >](..)` - the first has no previous, the last no next;
			files/spec/index.md lists every spec file as a link; Main.md's paths become clickable links;
			a long file gets a contents list of links to its own sections; a script writes the nav lines
			from the index order, so they never drift (tools/doc_nav.py, the "nav" check)
		Root navigation (user): Main -> Decisions -> OpenQuestions -> README, each linking to the spec index;
			spec files link only to each other and their index - never back to the root
		[DONE] index.md, 010-Philosophy, 020-SemanticContract, 030-Types, 031-Arrays, 032-Strings, 033-TypeCasting,
			040-Functions, 041-Lambdas, 042-MultipleReturns,
			050-Classes, 051-Inheritance, 052-Interfaces,
			060-Structs, 061-Enums, 070-ControlFlow,
			080-Null, 081-Autoboxing, 090-Memory,
			100-Concurrency, 110-Generics, 120-Errors (2026-11-10), 130-Comments, 131-AutoDocs,
			140-Collections (2026-11-11), 150-Modules, 160-GameExample, 170-Build (2026-11-12),
			180-StandardLibrary, 181-fusionlib-Core, 182-fusionlib-Extended, 183-fusionlib-IDE,
			190-Callbacks, 191-Interop, 200-ReservedWords, 210-FeaturesSummary,
			220-Comparison (2026-11-12) - every section moved
		[DONE] 001-TomlSettings (user, 2026-11-08): every project setting; 000-009 kept for high-level files;
			"Built" generated from files/fusionSettings.xml (tools/settings_doc.py, the "settings" check)
		[DONE] 001 part 2: every setting decided so far - go through Decisions.md, the design docs, FEATURES,
			files/showcase/fusion.toml - into "Decided, not built"
	[DONE] 51.5a Bring files/spec/100-Concurrency.md up to date (user, 2026-11-10) - detail in task/taskSummaryArchive.md
		[DONE] 1 Gather (2026-11-10): the inventory in task/taskSummaryArchive.md (51.5a) - 7 clashes / gaps found;
			no line limit on the file for now (user)
			was: go through every concurrency source; one list of what is built, decided, designed, an idea,
			rejected or replaced - with where each comes from
		[DONE] 1b Reorganised (user, 2026-11-10): Index; 1 summary and comparison; 2 traps (what solves each);
			3 the service model (primary); 4 other models - mutex, channels, async ... (for Lang.<language>.Fusion,
			Task 49); 5 built; 6 to settle (9 items); 7 the earlier text kept for review - tables throughout
		[DONE] 2 Clashes and gaps (2026-11-10): the user's provisional answers in spec 100 section 6;
			PROPOSED D.125-D.131; new 3.14-3.17 (channels, kinds of threads, sleep and wake,
			no thread state); 42.34-42.40; the 5 follow-up questions answered too (D.132, 3.18 baselines)
		[DONE] 3 Shown (2026-11-11): D.125-D.132 stay PROPOSED for now; `parallel for` kept as an idea
			(42.41); one file for now, split later; the showcase left for 42.40 (user)
		[DONE] 4 Rewritten (2026-11-11): the earlier spec text removed - the levels to 3.11, a counter
			with a Mutex and with a service in 1.2, an error return in 4.8, `unsafe` in the 4.2 example
		[DONE] 5 Decisions.md in step (CON.021-026, D.125-D.132 PROPOSED); showcase -> 42.40; checked, shipped
	[DONE] 51.5b Split files/FutureFeatures.md into files/future/ (index.md + NNN-Topic.md, 31 files) - plan in
		task/taskSummaryArchive.md, approved 2026-11-13 (6 files per step - user)
		[DONE] 010-IDEModule, 011-IDEProjects, 012-IDEOverlays, 013-IDEOverlays2, 014-IDEOverlaySettings,
			015-WebServers (2026-11-13)
		[DONE] 000-Overview, 020-Settings, 030-LibraryLayout, 031-Regex, 032-DomainPackages, 033-Currency (2026-11-13)
		[DONE] 034-DataFormats, 035-HIDL, 040-CrossLanguage, 050-Imports, 060-Comments, 061-CommentHighlighting (2026-11-13)
		[DONE] 062-CommentLevels, 070-NamingRules, 071-NamingExceptions, 080-Arrays, 081-Strings, 090-Unsafe (2026-11-13)
		[DONE] 100-CLI, 101-CLICommands, 110-SymbolIDs, 111-Identity, 120-Threads, 130-FarFuture (2026-11-13) -
			FutureFeatures.md is now a table of where each section went
	[DONE] 51.6 A link check in check.py (2026-11-14): tools/doc_links.py, the `links` check (also in --docs),
		tests/test_doc_links.py - every relative link in the .md documents leads to a file and a heading
	[DONE] 51.8 FEATURES.md reorganised (user, 2026-11-13): a Preface (the rules, the counts, what is done,
		the old task numbers), an Index of every task in working order, then the phases

#### 59 Faster checks: run only the tests the change needs (user, 2026-11-13) [DONE 2026-11-14]
	The full suite took ~4 minutes (2,710 tests; the end-to-end ones compile with GCC under the leak check)
	[DONE] 59.1 Documents only changed: `--ship` runs only the document checks; `--full` forces every check;
		`check.py --docs` (CLAUDE.md Rule 7)
	[DONE] 59.2 What takes long (2026-11-14): 522 end-to-end tests at 0.3-0.5 s each = 208 of 238 s (GCC once
		per test); no single slow test; 12 cores, the suite used one
	[DONE] 59.4 (its parallel part) The tests on every core (2026-11-14): pytest-xdist, `-n auto --dist loadfile`
		in check.py (one after another when xdist is missing) - 238 s -> 50 s, the same 2,714 passed / 8 skipped
	59.3 and the rest of 59.4: not needed now - FEATURES Later L2.4 / L2.5

#### 48 Ownership: move, borrow, share (user, 2026-10-31) [DONE 2026-11-14]
	After all of Task 32 (user)
	Design and truth tables: files/Ownership.md
	Decisions D1-D49: Notes/Ownership_Decisions_2026-10-31.md
	Settings: [memory] assignment = "move" (default) | "share"
	[DONE] 48.0 The rules (from Rust's borrow checker) - written (files/Ownership.md) and built by 48.1-48.3
		R1 One owner: every object, List and Map has one owner at a time
		R2 Assigning moves: `Car b = a` - using `a` afterwards is a compile error
		R3 Passing borrows: `f(a)` lends it for the call; `a` is back afterwards
		R4 Many readers or one writer, never both at the same time
		R5 A borrow never outlives its owner: never stored, returned or captured (no lifetimes)
		R6 `shared`: counted, read only except to the holder that made it shared
		R7 The thread boundary: two or more threads using a value - one writer, a service (42.19)
		R8 Copies are written: `byVal x` (objects: `clone()`, 32.5)
	[DONE] 48.1 Moving (tests/test_ownership_moves.py) - `[memory] assignment = "move"`, the default since 48.9 (D.102)
		Assignment, `x.f = a`, `list.add(a)` / insert, `m[k] = a`, `[a, b]`, `return a` move
		Use after a move: a compile error; a new value brings the name back
		A move in one branch of an `if` / `match`: maybe moved after it; in a `try`: maybe moved in the `catch`
		A move inside a loop: an error unless each pass gives a new value
		Lists, Maps, objects, interface values and structs holding them move; strings and plain structs copy
		A struct's fields can't be moved out - only borrowed (D.026): done in 48.2
	[DONE] 48.2 Borrowing (tests/test_ownership_borrows.py)
		Passing to a function borrows; a function that keeps a parameter (stores, adds, returns it) takes it -
			the call moves it, followed through the calls (D.100); a method's `this` is always borrowed
		An element, a field or a for loop's variable is a local borrow - the owner is frozen until its last use (D.101);
			while the borrow changes it, the owner can't be read either (R4)
		A borrow can't be stored or returned; a field or an element can't be moved out (D.026) - `byVal` copies
		A struct made with a List / object moves it; a for loop's collection can't change (beyond D.058's method calls)
		[POSTPONED to 33] Taking an element out as a move: `removeAt` returns nothing today - needs a method
			that returns the element (`removeAt` / `removeLast` giving it back)
		[POSTPONED to closures] A function value can't capture a borrow - ready, but lambdas can't capture yet
		Not followed yet: the classes answering an interface / virtual function, a function value that keeps a value
		A cast moves, back to the class too; `byVal` copies, `byRef` borrows (D.104, user)
		[POSTPONED to working programs] Review: a method's `this` is always borrowed (D.103, user) - recheck once
			working programs can verify it independently
	[DONE] 48.3 At the call: `byVal`, `byRef`, `readonly` (tests/test_ownership_at_the_call.py)
		`log(readonly acc)`: the caller's demand - an error if log changes or keeps it, through every call; every mode
		The same project: errors at the call and at the line that changes it
		`byRef` on an object too (was List / Map only); with "move" byRef / readonly only lend - an error given to
			a function that keeps it, or stored; `Car b = byRef a` is a local borrow
		Found with it: a NullError inside a called function skipped the caller's catch (the '.' check didn't
			count as failing) - fixed
		[POSTPONED to 39.3] A Fusion library: only its signature counts - the caller is responsible
		[POSTPONED to 39.3] A library not written in Fusion: a warning when a borrowed value is passed (user) -
			Fusion has no libraries / extern functions yet
	[DONE] 48.7 Examples and files/SYNTAX_REFERENCE.md, tests with and without null checks (Rule 4b) -
		syntax_one_writer (R4 relaxed, storing this, null with and without a check); tests/test_ownership_this.py
	[DONE] 48.8 Release the `Unique` keyword - no `Unique<T>` or `.move()` (D.080) - an ordinary name now;
		the self-hosted lexer too; `Shared` / `Weak` stay reserved (Task 38)
	[DONE] 48.9 Migrate, then make "move" the default (D.102)
	[DONE] 48.10 R4 changed (D.123): while a borrow changes a value its owner may still be read - only changing it
		another way is an error (today reading is an error too - 48.2)
	[DONE] 48.11 `[memory] ownership = "strict" | "relaxed"` (D.124, user 2026-11-14): every ownership rule at once,
		replaces `assignment` (old values read with a warning); files/fusionSettings.xml; the before / after table
		in files/Ownership.md 1 and spec 090
	[DONE] 48.12 Storing `this` shares the object, counted (D.103): `cars.add(this)` - one car in several
		collections; freed when the last holder lets go - it already worked; tests/test_ownership_this.py keeps it
		so (leak check, with and without a null check)
		[DONE] The examples: byRef where sharing is meant, byVal where a copy (6 SYNTAX_REFERENCE, classes_demo)
		[DONE] The self-hosted compiler pinned to "share" (selfhost/fusion.toml, D.107) - its context handling
			is reworked for "move" with Task 35
		[DONE] `[memory] moveFieldOut` (default false, D.108): fields only borrowed; true = as Rust, a field may
			leave a struct the function owns and the struct is gone
		[DONE] `byVal` on a struct clones its objects too (D.097 - was shared); a case's names are new variables
		[DONE] A getter lends - its result borrows from the object; an iterator made with its collection too (D.109)
		[DONE] The tests: written for "move" (byRef / byVal), or `@pytest.mark.share` where "share" itself is tested
		[DONE] A for loop may set an element's value (27.2e) - unless the elements move
		[DONE] "move" the default
	48.4 -> 50.5, 48.6 -> 38.5, 48.5 -> FEATURES Later L4.4 (2026-11-14)

#### 50 readonly results and a deep const (user, 2026-11-03) [DONE 2026-11-14]
	Rules shown: files/showcase/Ownership.fusion; the skill .claude/skills/fusion-ownership
	[DONE] 50.1 A readonly result, part of the signature (D.110): `public readonly Engine function getEngine()`
		The caller gets a read-only borrow: `e.kind = ...`, passing e to a function that changes it - errors
		No `readonly` in that function's body - `return readonly this.engine` is an error (the signature says it)
		`Engine e = byRef car.getEngine()`: an error - byRef asks to change what is readonly
		`byVal car.getEngine()`: a copy the caller may change
		Open (user): what such a function may return - a member of the class, a new object - decided while building
	[DONE] 50.2 `const` on an object is deep (D.112): `const Car c` - no field set, no method that changes it;
		a `byVal` copy (or a function returning one) may change (today only Lists, Maps and structs are deep)
	[DONE] 50.3 Tests - every allowed / not allowed case of D.110-D.113 (Rule 4c); Ownership.fusion tags [built]
	[DONE] 50.4 `readonly` on a copy is a warning, not an error (D.113): a number result, and `f(readonly n)` on an
		int / string (an error since 48.3)
	[DONE] 50.5 `--interface` shows the readonly result of each public and internal function - never private
		(D.115) - was 48.4

#### 52 Classes, value types and null - follow-ups from the open questions (user, 2026-11-07) [DONE 2026-11-14]
	From the "why" of D.008, D.009, D.010, D.055 - some to build, some to recheck first
	[DONE - it held in every case; 4 more tests] 52.2 Recheck `implements Default` (CLS.014, D.010): a variable of the type is never null in every
		case (fields, statics, Lists, after a move); the developer writes the default values - tests per case
	[DONE - designed in files/Classes.md 5b; built later, with Task 33] 52.4 A `Length` interface (TYP.017): strings and arrays (value types) carry `length()` as if they
		were objects - made internal to the type by Fusion, so `s.length()` works on null and "" alike;
		later more built-in methods the same way - design first
	[DONE - nothing to build, D.138 (2026-11-14)] 52.5 Build D.055 (decided 2026-11-07): `length()` never null - 0 empty, -1 null (string, array, List,
		Map with `nullable` on); the -1 only in a comparison (`if` / `while`), elsewhere a NullError (a compile
		error where it can be seen); tests with and without a null check (Rule 4b)
	[DONE] 52.6 An interface's functions are public or internal - `private` on one a compile error (D.114, CLS.019)
	[DONE] 52.8 The null guard (was 30.2 - postponed to 32 and never built, found 2026-11-14): `c?.name`,
		`c?.rename("x")` not run on null, false in an `if`; `c ?? Car()` - files/Nullable_Values.md; NUL.003
	[REJECTED 2026-11-14 - D.138] 52.9 The nullable settings (was 30.3): a string, array, List or Map is never null,
		whatever the settings
	[DONE] 52.10 A List or Map never holds null (D.139): `add(null)`, `m[k] = null`, `[car1, null]` as a List - errors;
		a null variable added at run time - a NullError; `[car1, car2]` adds each item
	[DONE] 52.11 Arrays of objects (D.140): a null slot allowed (in a literal too - today refused); `arr[i] = null`
		frees the object; an element of the wrong type stays an error
	[DONE - default false] 52.12 `[strings] nullBecomesEmpty` (user, 2026-11-14): `s = null` - an error, or ""; default asked (D.003)
	[DONE] 52.13 `?.` / `??` on a string, array, List or Map - never null, so the guard does nothing: a warning
	[DONE - a Default is never null by construction (52.2)] 52.7 Null checks at compile time (D.116, D.117): a `?.` comparison warns; `!` around one an error (a
		`[conditions]` setting allows it, then a warning); an object surely null when passed - an error; a
		`?` parameter without a null check - a warning; a `Default` left null - an error
	52.1 -> FEATURES Later L5.8, 52.3 -> Later L10.4 (2026-11-14)

#### 61 Reserved words: `end` a keyword, words reserved for a feature or for the future (user, 2026-11-21 - D.162, SYN.041) [DONE 2026-11-21]
	[DONE] 61.1 `end` a keyword everywhere, like `End` (replaces 44.5's "an ordinary name") - both lexers
	[DONE] 61.2 RESERVED_WORDS: 16 for a planned feature, 25 for future use - an error as a name that says what each
		is kept for; a member name after `.` - both lexers
	[DONE] 61.3 Names renamed: examples (sum_array `end`, syntax_module_variables `record`), selfhost (`base`, `out`,
		`where`), test programs
	[DONE] 61.4 files/spec/200-ReservedWords.md in four lists; Q.039 (a keyword as a name in translated code) deferred to Task 49

#### 45 Arrays: plain, fixed, growable, up to 3 dimensions (user, 2026-11-14 - D.141-D.145) [DONE 2026-11-22] [index](#index)
	Three forms (D.141): plain `int[] a` - a new size only by replacing; `fixed int[10] c` - never another
	size; growable `int:[] g` / `int[[]] g` - grows and shrinks at its end, on the heap.
	[DONE] 45.1 The built-in `Array` class: `a.length` is `Array.length(a)`; `toList`, `toCSV` behind it (D.142) - tests/test_array_class.py, example syntax_array_class
	[DONE] 45.2 `int[] e` - valid, size 0 (was 30.10); a struct field still needs a size until 45.10; C-style `int e[]` / `int e[10]` - the same array, kept (user, 2026-11-15)
	[DONE] 45.14 `fixed int[10] c`, `fixed int[] d = [5, 2, 3]`, `fixed int[] d = f()` - never another size; `fixed` a keyword (the self-hosted lexer too); `fixed int[] d` alone and `fixed` on a non-array are errors
		[DONE - 45.10] Its own message: "'d' is fixed - its size never changes"
		[DONE - 45.3] `fixed int:[]` an error
		[POSTPONED - see FEATURES 45] A struct field / module variable `fixed` - when needed
	[DONE] 45.10 Replacing a plain array with another size: `a = [1, 2]`, `int[] function make(int n)` - a run-time
		length, on the heap (a counted block, like a List - src/semantic/heap_arrays.py); passed to an `int[]`
		parameter as its items and length; an unsized struct field too; the ownership rules stay (D.025) -
		tests/test_heap_arrays.py, example syntax_array_resize
		[POSTPONED - see FEATURES 45] An array as a Collection<T> value (from 32.6) - removing blocked
		Normal code: an array moves (`int[] b = a`); `byVal` copies; inside a struct only borrowed
	[DONE] 45.3 Growable `int:[]` / `int[[]]` (and `int xs[[]]`): `add`, `removeLast` (`pop`); empty `removeLast` an IndexError; an object slot may be null (D.140); `fixed` with it an error - tests/test_growable_arrays.py, example syntax_growable_array
		[DONE] `removeLast()` / `pop()` give the item back (user, 2026-11-15) - the caller owns it
		[DONE] Arguments left to right also when a call sits beside a length, a field or a module variable (spec 181)
	[DONE] 45.4 Combine arrays: `a + b + c` - a new array, all of the same type; Lists the same; on the heap, parts read once left to right; a string copied, an object shared - tests/test_combine.py, example syntax_array_combine
	[DONE] 45.5 Copying a part: `copyPart(start, count)` / `copyPartAt(start, end)` (`slice` / `sliceAt`) - files/Arrays.md 8; Lists the same; a List's slice past the end now stops there - tests/test_copy_part.py, example syntax_array_copy_part
	[DONE - 32.4] 45.9 `foreach (string item in names)` over arrays, lists and maps
	[DONE] 45.7 The array being looped over can't be changed inside the loop (D.058) - a compile error where seen, else ModifiedWhileLoopingError ("the array changed"); `removeLast` / `pop` now count as a change everywhere (readonly, borrowing, set-up blocks) - tests/test_loop_no_change.py
	[DONE] 45.13 `[arrays] stackWarn = "16KB"` (a warning), `stackLimit = "64KB"` (an error) - in bytes (D.145); `setBufferType` / `setSize` an error "not built yet" (buffers: L16.3, D.146) - a new setting type `bytes` ("512B" / "16KB" / "1MB"); src/semantic/stack_arrays.py; tests/test_stack_arrays.py
	[DONE] 45.12 Up to 3 dimensions: `int[10][5][7]` rows x columns x depth (D.143, D.148-D.150) - the plan: files/taskSummary2.md
		[DONE] 45.12a Declaring, reading, writing - on the stack, laid out in `[arrays] order`; `rows` / `columns` / `depth`; `m[1],[2]` joins only outside ( ) and [POSTPONED - see FEATURES 45] - src/semantic/many_dims.py, tests/test_many_dims.py, example syntax_many_dims
		[DONE] 45.12b Views `cube[1]`, `cube[][2][1]`; `length` the outer first, -1 when none; `foreach` the outer first; a view to a variable a copy (byVal copies objects) - tests/test_many_dims_views.py, example syntax_many_dims_views
			[DONE] An index error naming its dimension: "row 5 is outside (rows 2)", "column ... (columns 3)", "sheet ... (depth 4)" - tests/test_many_dims.py
		[DONE] 45.12c Functions: `int[2][3]` / `int[][]` parameters (any size: hidden sizes), a part passed as a copy (numbers), returning `int[2][3]`, `==` on the same shape - tests/test_many_dims_functions.py, example syntax_many_dims_functions
			[POSTPONED - see FEATURES 45] Later: a part of strings / objects passed; returning any size (heap); copying a part of an any-size parameter; `==` on parts
		[DONE] 45.12d Growable `int:[2][3][4]` / `int[[2],[3],[4]]` / `int:[][] g = [...]` on the heap; `expand(ROWS / COLUMNS / DEPTH, n)` with a warning; the built-in enum `Dimension`; no expand inside a loop over it - tests/test_many_dims_growable.py, example syntax_many_dims_growable
		[DONE] 45.12e Copying or replacing a whole array (D.025, D.141)
			[DONE] Parts 1-2: `int[3] b = a` / `int[2][3] n = m` - the slots copied, `a` moved (can't be used after);
				`byVal a` a deep copy; sizes taken from the source when left out, else they must agree - tests/test_array_whole_copy.py
			[DONE] Part 3a: replacing with the same shape - `m = [[...]]`, `m = n` / `byVal n`, `m = f()`: the new slots made
				first, then the old freed and replaced (`m = m` safe); a fixed one an error - tests/test_array_whole_copy.py
			[DONE] Part 3b: another shape - a plain local array given values of another shape lives on the heap (as a
				growable one, never expands); a growable one takes values or a stack array of any shape - tests/test_array_whole_copy.py
			[POSTPONED - see FEATURES 45] Later: a heap array (growable, or plain given another shape) given whole to a new array or replaced from
				another heap array or a function; a parameter of any size replaced as a whole
			[DONE 2026-11-21] A local 3D array (plain / fixed) on the heap, not the stack (D.154): its sizes still known while
				compiling, its slots in one block freed when its scope ends; not measured by stackLimit - tests/test_many_dims.py
			[POSTPONED - see FEATURES 45] Later: a 3D array as a struct field (inside a struct on the stack) - on the heap too (D.154)
		[DONE] 45.11 `toList` on them: a List of Lists, the outer dimension first (D.148 - user, 2026-11-15); a null object slot a NullError, nothing leaked - tests/test_many_dims_to_list.py, example syntax_many_dims_to_list
			[DONE] 45.11b `toCSV(",", "#", "\n")` on every array of plain values (D.151): a line per row; 3 dimensions and up the sheets
				side by side split by "#"; CSV quoting; a null slot an empty field (`1,2,,4`); `[arrays] csvManyDimensions` (default true)
			[DONE] 45.11c `toList()` skips null slots (D.152) - on every array; a column all null an empty List; replaces 45.11's NullError
			[POSTPONED - a class of its own, later] An Excel file, several files, a custom CSV or a binary file for many dimensions (D.151)
	[DONE] 45.15 Storage FLAT (default) / RECT / JAGG: `[arrays] storage` = "flat" / "rect", `a.setStorage(...)` - right after the declaration or in its set-up block (D.147); JAGG only on a growable array of 2 or 3 dimensions, on the heap (D.153); RECT not built yet - an error "comes later" (D.164); one row's `add` only on JAGG (D.144); `j[r].columns` per row, `j.columns` with no row 0, `j.rows` 0 when empty; IndexError only on `j[x][y]`; walking skips a row too short (D.163)
		[DONE 2026-11-21] Part 1: `[arrays] storage = "flat"` ("rect" an error - later, "jagg" per array only); the
			`Storage` enum (FLAT, RECT, JAGG) added when used; `setStorage(...)` only right after the declaration or in
			its set-up block (D.147), on 2 or 3 dimensions; FLAT / null work; RECT an error (D.164) - tests/test_array_storage.py
		[DONE 2026-11-21] Part 2: JAGG on a growable array of 2 dimensions (D.153, D.163) - a block of rows, each an
			`int:[]`; `j.rows`, `j[r].columns`, `j.columns` 0; `j[r].add`, `j.add(row)`; an IndexError only on `j[x][y]`;
			foreach by `[arrays] order` - columns first (short rows skipped) or rows; a row passed to `int[]` -
			tests/test_array_storage.py, example syntax_jagged
		[POSTPONED - see FEATURES 45] Later: JAGG on 3 dimensions; passing a whole jagged array, copying it (byVal / move), toList, toCSV, `==`,
			`j[][1]` - each an error "comes later" today
		[DONE 2026-11-21] Part 3: `[arrays] order = "depthRows"` - depth -> rows -> columns (D.148); loops, length,
			the memory layout and expand follow it - tests/test_array_storage.py
	[DONE] 45.17 A bare enum value where the enum type is known: parameters, declarations, assignments, returns, comparisons, `case` - every enum; a variable of the same name an error (D.150) - tests/test_bare_enum.py, example syntax_enum_bare
	[DONE] 45.3b `int:[10] g` / `int[[10]] g` - a growable array with 10 slots of the default value, length 10 (D.141); `int:[3] g = [1, 2, 3]` sizes agree - tests/test_growable_arrays.py
	[DONE] 45.16 files/ArrayCube.html - A cube visualiser (user, 2026-11-15): an HTML page showing a 3-dimension array as a cube and which
		slots `cube[1]`, `cube[][2][1]`, `foreach` and `expand` reach - how data is fetched (OpenQuestions Q.022-Q.025)
	[POSTPONED to 42] 45.8 An array used by two or more threads gets a temporary service (D.057, 42.19)
	[DONE 2026-11-22] 45.6 Docs and examples: files/Arrays.md 8c (the truth table, every cell compiled and run - it found
		toList freed twice and a poor add message, both fixed), spec 031 rewritten, spec 140, the showcase

#### Later / advanced - done by Task 45 (2026-11-22)
	[DONE - Task 45.12 / 45.15] L6.8 Multi-dimensional arrays (growable lists: done, 18.5.1) - 2 and 3 dimensions, growable, jagged

#### 33 Generics: the program's own generic functions and types (user, 2026-10-11) [ ] [index](#index)
	[DONE 2026-11-22] 33.1 Plan (List<T> / Map<K, V> are built in since 18.5) - files/taskSummary2.md; D.166-D.168
	[DONE 2026-11-22] 33.2a Generic functions: `T function first<T>(...)`, T / K / V (and digits) without <...>, several
		types (<K, V>, <T, T1>); types from the arguments or written `first<int>(...)`; one copy per set of types
		(`first__int`); a struct / class / enum named T, K, V an error; `[generics] enabled` - src/semantic/generics.py,
		tests/test_generics.py, example syntax_generics
		[ ] Later: a generic never called is not checked (only its copies are); named arguments to a generic; a Map's
			entries / keys looped inside a generic for a Map type written nowhere else in the program
	[DONE 2026-11-22] 33.2b Generic structs `struct Pair<A, B>`: `Pair<int, string>` as a type (a copy per set of
		types, `Pair__int__string`), `Pair(1, "a")` - the types from the values - or `Pair<int, string>(...)`; copies,
		`==`, a field of another struct, nested, in a List, holding an object; `Pair<T, T1>` in a generic function's
		signature - tests/test_generics.py, example syntax_generics
		[DONE 2026-11-22] (33.2c) methods on a generic struct - copied with it
	[DONE 2026-11-22] 33.2c Generic classes `class Box<T>`: fields, methods, constructors (several, `this(...)`), copied
		with the class per set of types (`Box__int.take`); T from the constructor's values or written `Box<string>(...)`;
		`Box(...)` / `Box<T>` inside its own methods mean the copy; objects in it, in a List, a class field; messages
		name a copy as written (`Box<int>`) - tests/test_generics.py, example syntax_generics
		[DONE 2026-11-22 - 33.3a, 33.3b, 33.3c] a generic class with a parent and interfaces, plain or naming T;
			statics
	[DONE 2026-11-22] 33.2d Conditions (D.167): `<T extends Vehicle>` / `<T : Vehicle>` (a class or struct and its
		children), `extends Number` (any number), `extends int` (only int), `implements A, B`, both at once; on
		functions, structs and classes; an unmet one a compile error at the use (a call or a type written), naming
		the type and the condition; a condition naming nothing / the wrong kind an error - tests/test_generics.py,
		example syntax_generic_conditions
		[ ] Later (with "a generic never called is not checked"): the generic code itself checked against its
			conditions - today each copy is checked with its real type, so a T without a condition can use what its
			type happens to have
	[DONE 2026-11-22] 33.2e `T...` and `int... numbers` - an array, a List or values (D.166)
		[DONE 2026-11-22] 33.2e1 `int... numbers` / `T... items` of one type: the last parameter, a List inside;
			values one by one (none - an empty List), an array or a List; the values lent (an object still usable);
			on methods too; T from the values, or a condition's type for its children - tests/test_generics.py,
			example syntax_variadic
		[DONE 2026-11-22] 33.2e2 A pack: `show(1, "two", car)` - values of any type each, the function made per
			combination (one parameter per value); `for x in items` written out per value, `items.len()`, `items[1]`;
			anything else with the pack an error saying why - tests/test_generics.py, example syntax_variadic_pack
			[ ] Later: break / continue in a loop over a pack; T as the result of a pack function
	[DONE 2026-11-22] 33.2f Ranges `1...100` in a `for` / `foreach` (SYN.034, D.169 proposed): both ends included,
		no step, `10...1` in numbers an error suggesting `range(10, 0, -1)`; `total` in syntax_generic_conditions shown
		both ways; L7.7 `case 0...9` / `'a'...'z'` in a match with it (no overlap); fixed on the way: a line starting
		with a character literal was taken for a VB comment by the indentation reader - tests/test_ranges.py,
		example syntax_ranges
		[ ] Later: the self-hosted lexer (selfhost/lexer) reads `1...10` the same way - with Task 35
	[DONE 2026-11-22] 33.2g A step on a whole-number range (D.170): `for i in 0...13 step 5` gives 0 5 10 - only the
		values within the range; a warning when the step doesn't land on the end (numbers written), a compile error
		with `[ranges] strictStep = true` (default false); a negative step counts down (`10...0 step -2`); the step
		never 0 - written, a compile error; from a value, a RangeError while running (no endless range); `step` a
		word only after a range; the end and step worked out once; fixed on the way: `range(10, 0, -1)` ran no turns
		(the loop always tested `<`) - tests/test_ranges.py, example syntax_ranges
		[DONE 2026-11-22] The error for `0.5...2.5` says a range counts whole numbers (it named range's arguments)
	[DONE] 33.4 Features tested together (user, 2026-11-22 - from the ChatGPT review): one program combining generics,
		ownership, collections, structs and classes (a generic class holding objects in a List, a pack, a condition,
		a range with a step), run under the leak check and in strict and relaxed ownership; the open rows of
		files/Ownership.md truth table 3b (`T x = item` of a class under strict; a generic returning an object from
		a List) - done 2026-11-22: tests/test_generics.py (both ownership modes, leak-clean); every 3b row tested;
		found: `Garage<Car> g = Garage()` - its hint named `<int>` and a second error followed (fixed); Q.042
		(the declared type supplying T) and Q.043 (a local taken from a parameter) open
	[DONE] 33.5 A generic's types from the variable it is stored in (Q.042 -> D.171): `Garage<Car> g = Garage()` - T from
		the left when the arguments don't give it; `var` / `let` still an error; arguments that give T must agree
	[DONE] 33.6 A local taken from a parameter, by `[memory] ownership` (Q.043 -> D.172): relaxed borrows; strict moves it -
		`item` after it an error, the function keeps its parameter so the call moves the argument (B1, for now);
		readonly changed through it an error (built)
	[DONE 2026-11-22] 33.7 `--interface` shows a parameter the function keeps - `Car c (kept)`; readonly ones and a
		class shown too, flags after --interface no longer taken for a module (D.100 says so; never built - found with 33.6):
		the interface comes from the parsed modules, before the ownership pass - run it, then mark `Car c` kept
	[DONE 2026-11-22] 33.2 Example (was 16.3): examples/09_generics/generics_demo.fusion - a parts store using generic
		functions, structs and classes, a condition, T... and a pack, a generic parent, statics per copy, a List of your own
	[DONE 2026-11-22] 33.3 A generic class with a parent, interfaces or statics; another implementation behind `List<T>` (from 32.6)
		[DONE 2026-11-22] 33.3a A plain parent and plain interfaces - each copy builds on them (`Tag<int>` as a `Named`,
			virtual functions, `is`); fixed on the way: an object held as its parent class (`Vehicle v = Holder(...)`, a
			`List<Vehicle>`) was freed and copied as the parent - the child's own object fields leaked (32.7)
		[DONE 2026-11-22] 33.3b A generic parent or interface - `inherits Box<T>`, `inherits Box<int>`, `implements
			Collection<T>` / `Iterator<T>`: copied before inheritance, from the types written (a call alone says to write
			them); fixed on the way: `e is Person` for an Employee was taken for "never"; Collection<T> written in a
			generic's copy kept its old name
		[DONE 2026-11-22] 33.3c Statics - one set per copy (`Box<int>.made`, `static T` allowed), made early as in
			33.3b; `[generics] sharedStatics = true` one set for all (`Box.made`, a static of type T an error) (D.173)
		[DONE 2026-11-22] 33.3d Another implementation behind `List<T>` (D.174, D.175)
			[DONE 2026-11-22] 33.3d1 `class Ring<T> implements List<T>` writes the core five; Fusion adds add, contains,
				indexOf, remove, clear, toList, copyPart / copyPartAt / slice / sliceAt, filter, sortBy (written in Fusion,
				src/parser/list_methods.py); `get` / `set` allowed as method names; map / reduce / sort / join not added
			[DONE 2026-11-22] 33.3d2 A `List<int>` value holding any implementation (D.175): `List<int> xs = Ring()` (T
				from the List), every List operation; changes through the core five, one read held a while, many at
				once over a copy; `xs[i] = v` / `xs[i].x = 5` set back after the statement; Fusion's own List as fast
				(-O2: 60 / 61 ms on a List-heavy loop); a loop's copy freed however the loop ends (error, throw, return,
				break); changing it while looping a ModifiedWhileLoopingError, as for Fusion's own (the List given is
				watched, not the copy)

#### 45 Arrays - 45.10 done after the task closed (2026-11-22)
	[DONE 2026-11-22] 45.10 An array as a Collection<T> value (D.090): reading works, removing a ReadOnlyError; a growable
		array as itself (adding grows it), a plain / fixed one as a copy (adding refused too); fixed on the way: a growable
		array as a Collection used the List's table, so removing through it worked - tests/test_array_collection.py,
		example syntax_array_collection

#### 47 Types: long, money, enums with fixed data (user, 2026-10-29) [DONE 2026-11-27] [index](#index)
	After Task 32 and 36.0 (Q.050: 36.0 first - user, 2026-11-23). The type table: files/FusionTypes.html. 47.3, 47.4 and
	47.5 stay in this task, after the number types (Q.049, user 2026-11-23). Money (47.2) and its ranges (47.6) wait for
	the research R10 (COBOL and other languages) - no money code before it
	[DONE] 47.1 `long` (64-bit; overflow checked like int) and `short` (16-bit) - every place a type goes; a literal past
		int a long; int -> long widens, back only by toInt / toShort (checked); short arithmetic gives an int; a long as a
		float / double must fit exactly; Map keys, sort, match, CSV; toLong(text); tests/test_long_short.py, syntax_long
	[DONE 2026-11-25] 47.7 `int128`, `int256` - signed wide whole numbers, used like any number (D.179): __int128 and
		C23 _BitInt(256) (src/codegen/c_wide.py); literals past a long; widening, checked narrowing (toInt / toLong /
		toShort / toInt128); arithmetic in the widest kind, overflow checked; never mixed with a float; text, Map keys,
		sort, match, CSV; tests/test_wide_numbers.py, syntax_wide_numbers. Found with it: a number declared without a
		value held whatever was in memory - now 0 / false
	[DONE 2026-11-25] 47.8 `decimal` - exact base-10: an int128 and its scale (0-18), 38 digits (D.182): a written
		number keeps its places; + - * exact, a division that doesn't end rounded once to 18 places; every step in
		int256 (D.178); round / divide with the built-in enum Rounding or `[numbers] rounding` (halfEven - D.177), exact
		a RoundingError; toDecimal(text / whole number), toDouble; never from a float by itself; in structs, Lists,
		Maps, arrays, generics, text, CSV (src/codegen/c_decimal.py); tests/test_decimal.py, syntax_decimal
	[DONE 2026-11-25] 47.2a `money` built (D.180-D.187): a sealed 16-byte value struct - value (a long), scale,
		currency (3 letters), symbol (display only); written amounts keep their places; money(amount, currency,
		symbol); the fields read and set, checked; + - * (a whole number or a decimal) and comparing by the compiler -
		the currencies the same or one empty, else a CurrencyError; printing R100.05; toDecimal / money(d); in
		structs, Lists, Maps, arrays, text, CSV (src/codegen/c_money.py); tests/test_money.py, syntax_money
	[DONE 2026-11-25] 47.2b The Currency module (src/stdlib/Currency.fusion, written in Fusion - D.186): added to a
		program that uses money (src/semantic/currency.py); every active ISO 4217 currency (166 - places and symbol,
		at most 4 bytes, a longer one kept as the code); divide (`m / n`), split / splitBy (the parts add up), percent,
		round / roundWith / settle, convert (the developer's rate), format; `m.convert(...)` and the other methods
		on money are its statics; tests/test_currency.py, syntax_currency
	[DONE - replaced by 47.2a, 47.2b, 47.8] 47.2 (the notes below, from the first plan, kept for reference) `money` (replanned 2026-11-24 - files/taskSummary2.md, D.180-D.187): a sealed 16-byte value struct - value,
		scale, currency, symbol; + - * by the compiler, the rest by the Currency module's statics - after 47.8. The
		earlier notes below stay for reference: a `long` counting a currency's minor units - kind value, default 0, min /
		max as long, 8 bytes, never null; exact whole-number arithmetic with overflow checking -
		not a decimal, never a float. Plan the literal / printing form first
		[DONE - replaced by 47.2a, 47.2b, 47.8] 47.2.1 Minor units (user, 2026-10-29): `money` is a signed 64-bit whole number -
			always cents, or the currency's own minor unit where it has a smaller one; what a
			unit means is the Currency module's (43.3). USD / ZAR (2 decimal places): $1 is 100,
			12345 is R123.45. JPY (0 decimal places): stored the same way, ¥1 is 100 - always a
			whole multiple of 100 (100, 200 ... 900), so it never has a fraction: the smallest
			amount above zero is 100 (¥1), then 0, and the largest below zero is -100 (-¥1).
			KWD (3 decimal places): 1 KWD is 1000. `money` itself is just a long, whatever the
			currency - the Currency module's code enforces each currency's steps (user,
			2026-10-29). The core stays small; the currency system can change on its own
		[DONE - replaced by 47.2a, 47.2b, 47.8] 47.2.2 Exact on every device: rules for everything that makes a fraction - rounding,
			percentages (deals, discounts), tax, splitting an amount (R100 / 3) - so a
			calculation gives the same result on any CPU, OS or platform. Whole-number steps
			only (no floating point); the rounding mode written out (half-up, half-even /
			banker's, down, ...) with a project default; where a split's remainder goes
			(R33.34 + R33.33 + R33.33); the order of steps (discount before or after tax)
			stays the program's - Fusion only makes each step exact
		[DONE - replaced by 47.2a, 47.2b, 47.8] 47.2.3 Later option: a decimal or arbitrary-precision number type - for amounts past
			a long's range or more fractional precision than the minor unit gives
	[DONE 2026-11-25] 47.6 Ranges over decimals and money (D.170; src/semantic/ranges.py, src/codegen/c_ranges.py;
		tests/test_decimal_ranges.py, syntax_ranges)
		[DONE 2026-11-25] 47.6a Whole numbers by default: `[ranges] decimals = false` - a range with a float, double,
			decimal or money part is an error saying how to turn it on
		[DONE 2026-11-25] 47.6b A step: `for x in 0.0...1.0 step 0.1` - the widest kind of its parts (money, decimal,
			double, float); each value start + n * step from its count, never added up (ends on 1.0 exactly);
			`stepRequired` / `defaultStep` 0.1; `rangeMaxStep` 3 - finer a compile error written, a RangeError from a
			value; a step of 0 the same; written against the step's way an error, from values no turns
		[DONE 2026-11-25] 47.6d A step that misses the end: only the values within the range, a warning (worked out
			exactly from the digits written), `strictStep = true` an error
		[DONE 2026-11-25] 47.6e Decimal and money ranges exact (lined up at one scale, in an int256); money's
			currencies must agree - a CurrencyError; `%` on a money range left to L7.9 (`step %5`)
		[DONE 2026-11-25] 47.6f Ranges in a match on a float or double (`case 0.0...0.49`) - ranges only (a test,
			never ==), no overlap, an else required; found with it: a written number used as a double was the float
			0.49f (0.49000000953674316) - now the number written
	[DONE 2026-11-25] 47.3 An enum as a built-in value struct (D.188-D.194, files/Value_Structs.md; src/semantic/
		enum_fields.py; tests/test_enum_fields.py, syntax_enum_planets)
		[DONE 2026-11-25] 47.3a `[enums] upperCaseNames` - false / true (a warning) / strict (an error)
		[DONE 2026-11-25] 47.3b Parsing: values, then fields, `private Enum(...)` and functions; ids at the front or
			back; `const static enum` accepted
		[DONE 2026-11-25] 47.3c Ids counted (the next not used) or written; a clash an error; id / value(); fromValue
		[DONE 2026-11-25] 47.3d Fields: primitive types and string; public const read from anywhere (EARTH.mass, a
			bare value before . or [), private only inside; never set
		[DONE 2026-11-25] 47.3e Each value's data worked out when compiling: constants and arithmetic, by position,
			name or default, through the constructor; no fields - a const array per value (SMALL[1])
		[DONE 2026-11-25] 47.3f Methods (Planet.gravity(this)); toString() worked out per value - printing uses it
		[DONE 2026-11-25] 47.3g-h One static const table per enum - a value is its id, a field read a lookup (a null
			value a NullError); nothing on the heap
		[DONE 2026-11-25] 47.3i Capitals in the examples, SYNTAX_REFERENCE and the showcase
	[DONE 2026-11-27] 47.9 Number notations (D.195, D.196; tests/test_number_notations.py, syntax_number_notations)
		[DONE 2026-11-27] 47.9a Exponents: 6.67e-11, 5.976E24, 1e6, with _ and f / d; the smallest type that holds it (a
			float, a double past a float's range); for a decimal or money the places written kept, a negative exponent
			adding places (1.25e2 is 125.00, 1.5e-3 is 0.0015); past a double's range or too small a compile error
		[DONE 2026-11-27] 47.9b Hex / binary / octal past 32 bits - their value, a long, int128 or int256; up to 32 bits
			the 32-bit pattern as before (0xFFFFFFFF is -1); past 255 bits an error
		[DONE 2026-11-27] 47.9c A digit on both sides of the point (D.195): .5 and 5. errors saying what to write
		[DONE 2026-11-27] 47.9d Suffixes (D.196): 19.99m money, 0.155dec decimal, on any number (5m); d gives a double
		[DONE 2026-11-27] 47.9e Double / Float .MAX .MIN (the most negative) .EPSILON .INFINITY .NAN
		[DONE 2026-11-27] 47.9f The editors' grammar, the Markdown preview, the self-hosted lexer, fusion.ebnf + page
	[DONE 2026-11-27, replaced by 47.11] 47.10 An enum value alone anywhere (D.197)
	[DONE 2026-11-27] 47.11 An enum value is written with its enum (D.199 - replaces D.150, D.197): `Status.OK`
		everywhere; a match's case `case OK` or `case Status.OK` (the subject decides); a value alone an error saying
		what to write; a variable named like a value is that variable; the built-in enums in full (Rounding.halfUp,
		Storage.FLAT, Dimension.ROWS); tests/test_bare_enum.py, syntax_enum_bare
	[DONE 2026-11-27] 47.12 `[source] shadowing` (D.200): off (default) - a variable, parameter, loop variable or
		case name with the name of one further out (an outer block, a parameter, a field, a module variable or
		constant) an error naming it; on - the nearest wins; `this.total` the field, `::total` the module's;
		tests/test_shadowing.py
	[DONE 2026-11-27] 47.5 `fixed(n)` (D.020, D.064, D.202, D.203; src/semantic/fixed_sizes.py; tests/test_fixed.py,
		syntax_fixed): at most n on a string, List or Map - a variable, struct field, parameter, List element or Map value;
		n a number or a const; written past n a compile error, while running a CapacityError (a new built-in error) and
		the old value kept - never cut; a List's / Map's n reserved once; a fixed string checked now, inline later (FSMA)
	[DONE 2026-11-27] 47.4 The built-in enum `FusionType` (D.201; src/semantic/fusion_type.py; tests/test_fusion_type.py,
		syntax_fusion_type): a value per type (INT ... ERROR) with type, kind, size, canBeNull; min / max / default in
		the type itself (FusionType.INT.max an int) - the value written; added when used

#### Tasks 33, 45, 47 closed (2026-11-27)
	Their postponed items moved: 33's were already L5.9, L8.7, L8.8 and 35.0; 45's to L6.9, 45.8 under 42.19,
	the buffers already L16.3; 47.12b to L8.11

#### 57 Namespaces and modules (user, 2026-11-12 - D.136, files/spec/150-Modules.md) [DONE 2026-11-28] [index](#index)
	A namespace is a supplier's group of modules, and a folder holding them; a module is one logical unit
		(one file or several); a name in full is `Namespace.Module.Name`
	[DONE 2026-11-27] 57.1 The lines and the folder (D.204, D.207; tests/test_namespaces.py): the folder gives the
		namespace and module (SQL/Database/ - namespace SQL, module Database); `namespace` / `module` lines optional, one
		not matching the folder an error naming both; `internal` shared by the folder's namespace; the main file in none
	[DONE 2026-11-27] 57.2 A structured module (D.211, D.212; tests/test_namespaces.py): a module in a namespace;
		`static` at the top of a file; a function or variable without it static all the same, with a warning; a top-level
		type may be private (its module); a private function still an error; a module's interface, `implements` and
		its classes' private fields work by full name (they failed in any module before)
	[DONE 2026-11-27] 57.3 Finding libraries (D.206, D.213; tests/test_namespaces.py): `[libraries]` in fusion.toml -
		a namespace and its folder (`SQL = "C:/vendor/SQL"`, `"com.example.SQL" = ...`), relative to the settings file;
		`import "C:/vendor".SQL.Database`; the program's folder first, then the libraries; a module in two places, or
		from two folders, an error naming both
	[DONE 2026-11-28] 57.4 Importing (D.208, D.209; tests/test_namespaces.py): `import SQL as Q` / `import SQL` - a
		namespace, `Q.Database.name()`, `Q.Database.Conn c`; only the modules used are loaded; the full name
		`SQL.Database.x` once imported (with an alias too); two modules with one name an error until one has an alias;
		`com.example.SQL` a longer namespace (57.3)
	[DONE 2026-11-28] 57.5 Fusion's own (D.208, D.210; tests/test_namespaces.py): the namespace `Fusion` reserved (a
		folder, a `[libraries]` name); `Fusion.Core` always there - `import Fusion.Core` accepted, `Fusion.Core.print(...)`
		its full name; Currency.fusion moved to src/stdlib/Fusion/Currency/ - module Fusion.Currency, added with money or
		`import Fusion.Currency`, `Fusion.Currency.Currency.places(...)`; FusionTemplate.md and the showcase
	[DONE 2026-11-28] 57.6 `--interface` (tests/test_namespaces.py): a module inside a namespace shows `namespace SQL` /
		`module Database` and its functions and variables `static`; `--interface SQL` - every imported module of the
		namespace; libraries found through `[libraries]`
	[DONE 2026-11-28] 57.7 The `suppliers` example (examples/13_projects/suppliers/ - Acme's library through [libraries],
		the program's own Shop/Database, an alias, a namespace, full names, a factory, internal across Acme) and the
		documents: SYNTAX_REFERENCE, spec 150, FeatureTree, the showcase, MOD.012 BUILT, MOD.005 PARTIAL
	57.8 (one module, one library) moved to L2.2 - the same feature, waits for extern (60.1)

#### 56 Loop safety: the `check` keyword (user, 2026-11-09 - SYN.033, files/spec/070-ControlFlow.md) [DONE 2026-11-28] [index](#index)
	A loop's `end loop with {N}` part holds `check` blocks - a health / limit check, run every Nth pass -
	and `check interrupt(signal, data)`, the loop's safe point for Shutdown / Pause / Stop (42.26, 42.27 build on it)
	[DONE 2026-11-28] 56.1 The questions (Q.084-Q.090 - A in each): Decisions.md D.214-D.220
	[DONE 2026-11-28] 56.2 files/spec/070-ControlFlow.md in line with them - the `with` part, the forms, the truth
		table; the old 1,000,000 default, the `#[...]` attributes and the RAM / CPU monitoring removed
	[DONE 2026-11-28] 56.3 Loop labels (D.219; tests/test_loop_checks.py): `outer:` before `for` / `while`; `break outer` /
		`continue outer` free what the scopes inside own and run their finally; an unknown, unused or repeated label an error
	[DONE 2026-11-28] 56.4 The `with` part and `check` (D.214-D.217; tests/test_loop_checks.py): `check` a keyword; the
		three block styles (`with`, `} with {`, `end loop with`); a condition or `>= N` runs its block, then ends the
		loop; none - a hook every pass / every Nth; `loop.count`; `exit loop [outer]`; break / continue in a check an
		error; a `continue` in the body still runs the checks; each check an `if` after the pass (the parser)
	[DONE 2026-11-28] 56.5 `[safety] maxIterations` (D.218; tests/test_loop_checks.py): a whole number, 0 = no limit and
		nothing added; a `while` past it a LoopLimitError (a new built-in error under LimitError) naming its line; a `for`
		no limit; a loop with its own `check >= N` / `> N` / `== N` uses that
	[DONE 2026-11-28] 56.6 The example syntax_loop_checks (SYNTAX_REFERENCE) and the documents: the showcase, FeatureTree,
		SYN.033 PARTIAL (the interrupts wait for Task 42)
	56.7 (check interrupt) moved to 42.27 - it needs Task 42's interrupt signals

#### 58 Script mode: Fusion written and run like a Python script (user, 2026-11-12 - SET.013, files/spec/170-Build.md) [DONE 2026-11-28] [index](#index)
	For a quick script (or a few): write it and run it, without setting up a whole compiled app
	[DONE 2026-11-28] 58.1 A script (D.222, D.225; tests/test_scripts.py): statements at the top of a file without
		`main` - run in order as its main; its variables the script's (functions see them; one declared after a statement
		set where its line is); types, functions and imports as in any file; `args` (none or many); a `#!` first line
		skipped; `main` and statements at the top - an error; statements at the top of an imported module - an error
	[DONE 2026-11-28] 58.2 `Fusion.Settings { ... }` (D.224, D.226, D.228; tests/test_scripts.py; src/config/settings_block.py):
		first in the file (after a `#!`, blank and comment lines), braces or indented; the name alone or section.name -
		an unclear or unknown name, a bad value an error naming the line; used instead of the settings file; in a
		program with main too; only the starting file's - another's ignored with a warning; later in a file an error
	[DONE 2026-11-28] 58.2b The settings file (D.227, D.229; tests/test_settings_formats.py): none written any more -
		none means the defaults (31.2's new file and `--no-new-config` gone); its name `settings.toml` (/ .yaml / .yml /
		.json / .ini) - every fusion.toml in examples/, selfhost/, the tests and the documents renamed; a fusion.toml is
		not read; files/showcase/fusion.toml the reference
	[DONE 2026-11-28] 58.3 `python main.py run tidy.fusion [arguments]` (D.221, D.223; tests/test_scripts.py): built into
		the user's cache folder (%LOCALAPPDATA%\Fusion\cache, ~/.cache/fusion; FUSION_CACHE overrides it) - or
		.fusion-cache next to the script where that can't be written; kept with a record of what it was built from (the
		compiler, the script, its module files, its settings file) and built again when any changes; run at once with
		the arguments, its exit code passed back; only the script's own output - the build's messages only on a failure
	[DONE 2026-11-28] 58.4 Start-up times (spec 170): a first run about 0.55 s, an unchanged script 0.25 s -> 0.09 s - the
		compiler loaded only when something is built, the compiler's files checked by size and time, the settings files
		looked for without the settings code
	[DONE 2026-11-28] 58.6 The example syntax_script (SYNTAX_REFERENCE, 12_files_and_programs) - a function using the
		script's variable, a struct, args (#! and Fusion.Settings in the text - the self-hosted lexer reads them later, 35.0b);
		spec 170, SET.013 PARTIAL, FeatureTree
	[DONE - is Task 60.7, 60.8] 58.5 Idea (user, 2026-11-17): a running Fusion program runs other Fusion code or apps (plugins, hot reload) - the same engine as
		`comptime` (Research R4.4); the loaded code is untrusted (Task 39) - becomes Task 60 (60.7, 60.8)

#### 61 `loopCounter`, `loop`, do-while, settings read in code, the tests split across cores (user, 2026-11-28) [DONE 2026-11-28] [index](#index)
	The plan: files/taskSummary2.md; D.230-D.236. From Later: L7.2, L7.5, L13.1, L2.5 (part); L13.4 closed.
	[DONE 2026-11-28] 61.1a A one-slot array read as a value (D.236) - tests/test_one_slot_array.py, syntax_one_slot_array
	[DONE 2026-11-28] 61.1b `loopCounter` - every loop's pass count, read only, a kept name; nested `[0]` the outermost (D.235) - tests/test_loop_counter.py, syntax_loop_counter; `loop.count` gone
	[DONE 2026-11-28] 61.2 The `loop` statement: no way out an error; without a sure end `[safety] loopLimit` added (D.230, D.233, D.234) - tests/test_loop_statement.py, syntax_loop; a check that never changes an error
	[DONE 2026-11-28] 61.3 do-while: `do` body `while cond` (D.231) - tests/test_do_while.py, syntax_do_while; `do` a keyword (75), the editors' grammar, the self-hosted lexer
	[DONE 2026-11-28] 61.4 Settings read in code: `Fusion.Settings.name`, read only, built into the exe (D.232) - tests/test_settings_in_code.py, syntax_settings_in_code; an if on settings builds one branch
	[DONE 2026-11-28] 61.5 The tests themselves split across cores - measured (the 30 slowest) and split: the
		self-hosted compiler's tests on every worker (built once into a shared folder under a lock, kept between runs
		while nothing changes - 31 s on one worker -> 14 s, 8 s reused), the library programs one case each, the
		script rebuild test in three. The whole suite: 133 s before, 137 s after - no change: it is held by the
		total work (CPU), not a slow tail
	[MOVED to L2.5] 61.5c The C run-time built once per run instead of in every program's GCC call - waits for the
		user's approval
	[DONE 2026-11-28] 61.6 Closing - L13.4 closed, the documents (showcase fusion.toml loopLimit, the template's loop
		shapes), Later checked again - nothing more it makes possible

#### 62 comptime levels 1 and 2: constants worked out while compiling, `assert`, `[build] mode` (user, 2026-11-28) [DONE 2026-11-28] [index](#index)
	The plan: files/taskSummary2.md; D.237, D.238 (Q.107, Q.108). From Later: L7.8 (assert).
	[DONE 2026-11-28] 62.1 Constants worked out while compiling - `int[BUFFER]`, a value past its type a compile error (D.237) - src/semantic/comptime.py, tests/test_comptime.py, syntax_constants
	[DONE 2026-11-28] 62.2 `assert cond, "message"` - all constants: while compiling; else while running, an AssertionError (D.238) - `assert` a keyword (76), the editors' grammar, the self-hosted lexer
	[DONE 2026-11-28] 62.3 `[build] mode` - debug (default) / release: a release build leaves the running asserts out (D.238)

#### 63 Import only some names: `import geometry { square, circle }` (L10.1, MOD.005 - user, 2026-11-28) [DONE 2026-11-28] [index](#index)
	The plan: files/taskSummary2.md; questions Q.111-Q.113.
	[DONE 2026-11-28] 63.1 Several names in one import - `import geometry { a, b }` and `from geometry import a, b` (D.241) - tests/test_import_names.py, examples/13_projects/shapes
	[DONE 2026-11-28] 63.2 Renaming as it is imported - `{ square as sq }` (D.242)
	[DONE 2026-11-28] 63.3 Grouped import blocks - indented or in { } (MOD.008, D.243)
	[DONE 2026-11-28] 63.4 Closing - tests, the shapes example, spec 150 truth table, ebnf, the documents; Later checked again

#### 64 The site: the top bar and a Reference Sheets page (user, 2026-11-28 - L15.3, L15.4) [DONE 2026-11-28] [index](#index)
	Get the HTML up to date first, then go on with the site (L15.3: one JS file, a page per lesson).
	[DONE 2026-11-28] 64.1 The top bar on every page: Home, Learn, Reference Sheets, GitHub (Ownership, Services, HIDL and Cross
		Compiler move under Reference Sheets)
	[DONE 2026-11-28] 64.2 special/reference.html - Reference Sheets: a page explaining each sheet; its left index one folding group
		per page with sections of its own (Ownership, Services, HIDL, Cross Compiler - their sections), and a
		Reference sheets group (Array Cube, Data Structures, Fusion grammar, Fusion Types); several groups open at once
	[DONE 2026-11-28] 64.3 The Ownership, Services, HIDL and Cross Compiler pages share that index - their own group open
	[DONE 2026-11-28] 64.4 tutorial.json, main.md and the site's CLAUDE.md in step; no broken link

#### 65 The site up to date: what is built, shown to the people reading it (user, 2026-11-28 - L15.3, L15.4) [DONE 2026-12-05] [index](#index)
	So a reader of files/tutorial/ sees what Fusion has today - each page matched to the compiler, FeatureTree.md and
	Decisions.md; every example a real program from examples/ (the site's rule 4). Its plan in files/taskSummary2.md
	when it starts.
	[DONE 2026-12-01] 65.1 Outdated words: `fusion.toml` -> `settings.toml` (D.229) on index.html, learn.html, ownership.html; the
		home page's "What works today" and its features (scripts, namespaces, loop safety, comptime) as built
	[DONE 2026-12-05] 65.2 Learn: the lessons its index names but don't exist yet (47 links, no section) - one section per lesson,
		each with its example program; the newer features as lessons: loop checks and `loopCounter`, `loop`,
		do-while, `assert` and constants, importing names, namespaces, scripts (`python main.py run`), settings
		in the code
		[DONE 2026-12-01] 65.2a Section A: a page per Learn item (61 pages) - tools/site_lessons.py writes them from tutorial.json,
			the example programs, their output and SYNTAX_REFERENCE; the newer features added (constants and assert,
			do-while, loop, loop checks, loopCounter, modules and imports, namespaces, scripts, settings in the code)
		[DONE 2026-12-01] 65.2c Arithmetic (user): the lesson had no division - syntax_arithmetic (+ - * / %, negatives,
			doubles, the errors); tests/test_arithmetic.py (36); `%` on a float / double fixed (it wrote C's % - a GCC
			error - now fmod); compound assignment found missing - L7.10
		[DONE 2026-12-05] 65.2b Section B - Examples, in Learn (user): a page per topic folder (13) and per program (130 -
			a project with every file), each with its output and "Lessons it uses" linking to Section A; the same tool
	[DONE 2026-12-05] 65.3 Ownership and Services: the sections their old indexes named (readonly; how a service runs - a plain
		variable, atomics, a mailbox) - Services marked designed
	[DONE 2026-12-05] 65.4 Reference Sheets: each sheet's status checked against the compiler (Fusion Types, Data Structures); the
		top bar on the sheets (Fusion grammar through tools/ebnf_html.py); new cards as they come (L15.4)
	[DONE 2026-12-05] 65.5 Built / designed / idea tags on every page match FeatureTree.md - and a check (check.py) that every
		link and anchor in the site exists, so it stays up to date
		[DONE 2026-12-01] 65.5a The `site` check (tools/site_links.py, tests/test_site_links.py): every link,
			anchor, `#sheet=`, tutorial.json page and example - the 47 lessons learn.html names counted apart until 65.2
	[DONE 2026-12-05 - the tools write the bar, indexes and colours; site.js keeps the sheet on the right] 65.6 The JS (site.js): the bar and the indexes from tutorial.json, the colouring of Fusion code (the site's
		rule 3) - so a page is written once, not its bar and index by hand

<a id="task-66"></a>
#### 66 Small syntax gaps (user, 2026-12-06) [DONE 2026-12-06] [index](#index)
	Everyday forms other languages have, each decided already - parser and checker work, each with tests and an example
	[DONE 2026-12-06] 66.1 Compound assignment `+= -= *= /= %=` (was L7.10) - the same as `c = c + 5`: overflow and division by 0
		checked the same way; README's and Service.md's examples use it
	[DONE 2026-12-06] 66.2 `++` / `--` as statements only, never inside an expression (was L7.3, SYN.020)
	[DONE 2026-12-06] 66.3 `**` power (SYN.035) - the lexer reads it already
	[DONE 2026-12-06] 66.4 `switch` an alias of `match`, `elif` of `else if` (was L7.1, SYN.018, D.065) - `match` stays the form in
		docs and examples
	[DONE 2026-12-06] 66.5 Guards in match cases: `case x if x < 0` (was L7.6, SYN.022)
	[DONE 2026-12-06] 66.6 The documents: SYNTAX_REFERENCE, spec, fusion.ebnf, the editors' grammar, the site's lessons, Decisions,
		FeatureTree, the showcase

<a id="task-59"></a>
#### 59 Review the research points: Rust, Zig, `comptime`, the service gaps (user, 2026-11-17) [DONE 2026-12-06] [index](#index)
	Before self-hosting: every point is gone through with the user and decided - take, a setting, or rejected.
	Each one taken is then marked: built **before self-hosting**, or **after a working self-host** (a task or an L item).
	Decisions go to Decisions.md; open ones to OpenQuestions.md.
	[DONE 2026-12-06 - D.249-D.251, D.255] 59.1 Rust's issues R1-R11 - Research R4.1, [files/Research/RustZig/Points.md](Research/RustZig/Points.md) section 1
	[DONE 2026-12-06 - D.252, D.253] 59.2 Zig's points Z1-Z10 - Research R4.2, Points.md section 2
	[DONE 2026-12-06 - D.254, D.256] 59.3 The ChatGPT comparison C1-C6 (an arena per service, `defer`) - Research R4.3, Points.md section 3
	[DONE 2026-11-28] 59.4 `comptime` - Research R4.4, Points.md section 4 - four levels decided (D.237-D.240): 1 and 2 built in Task 62, 3 after self-hosting (60.7), 4 rejected
	[MOVED to 60.9] 59.5 Running other Fusion code while a program runs - Research R4.5, Points.md section 5, with Task 58.5
	[DONE 2026-12-06 - D.261-D.266, 42.45] 59.6 The service gaps R3.1-R3.8 - [Research R3](#research), [files/Research/Services/Service_Review_Notes.md](Research/Services/Service_Review_Notes.md);
		decided here, built with Task 42
	[DONE 2026-12-06 - D.257-D.260; R9 and R4.7 stay research] 59.7 Rust's rewrite pitfalls P1-P15 - Research R4.6, Points.md section 6; and other languages' pitfalls - Research R9

<a id="task-67"></a>
#### 67 Errors you can follow (user, 2026-12-06) [DONE 2026-12-10] [index](#index)
	[DONE 2026-12-07] 67.1 Every error carries a stack trace (FUN.013, D.268 proposed): `err.trace` / `err.stackTrace`, printed under
		an uncaught error, `[errors] stackTraces` - tests/test_stack_trace.py, syntax_stack_trace
	[DONE 2026-12-08] 67.2 Errors for tools and AI agents: every error in one form (line, what failed, a `fix:` hint), and
		`--errors json` (was L2.1, SET.009) - src/utils/diagnostics.py, tests/test_diagnostics.py; only the first
		error at a place shown (a second pass or a follow-on left out); more hints added as errors come in
	[DONE 2026-12-08] 67.3 `?` after a call (FUN.010, D.269, D.270 - was L9.1): `f()?` marks where an error can
		leave (`[errors] markFailing` makes it required); `T v, Error e = f() ? default` - v sure to have a
		value, the error kept (`[errors] fallback`, off; the default a value, never a call) - tests/test_fail_mark.py,
		syntax_question_mark
	[DONE 2026-12-07] 67.4 Debug logs (user, 2026-12-07 - for debugging, not production): `check.py` and compiling write the last
		run's full output to `logs/last/` (git-ignored), with each stage's timing, so a failure is read, not run again;
		each failure also saved in `logs/failures/` with a short note why it failed, kept until resolved - fixed as it
		comes in, or a sub-task when big; `check.py --failures` shows the kinds, to prevent them; a failure with no
		log is itself a bug to find (no silent errors); a program's run-time failure written with its stack trace
		(67.1) - what failed, where, when, and the fix - the trace part with 67.1; tools/debug_log.py, tests/test_debug_log.py;
		`logs/debug_log.toml` (git-ignored) `[ignore] programs` - a program's failures not kept, only its newest
		log in `logs/ignored/` (user, 2026-12-08)

#### 70 Copying and settings (user, 2026-12-06) [DONE 2026-12-11] [index](#index)
	[DONE 2026-12-10] 70.0 Stack traces: the cap a setting (D.268, user 2026-12-10): repeated lines folded; `[errors] maxTraceLines`
		64 by default for now, raised as needed, `max` no cap - tests/test_stack_trace.py
	[DONE 2026-12-10] 70.1 `copy(x)` follows `[memory] copy` (deep by default); `copyDeep(x)` always deep (MEM.008) -
		shallow shares the Lists, Maps and objects inside (a struct inside copied the same shallow way); `byVal` stays deep
	[DONE 2026-12-11] 70.2 `[strings] assignment = "copy" | "move"` (was 29.7 - D.244): copy the default (as today); move - a string
		owned as a List is (`string b = a` hands it over, `byVal a` copies, passing lends it) - for when memory is
		restricted or strict ownership is wanted; with Task 48's ownership checks; a truth table row in Ownership.md - Ownership.md truth table 1b;
		move needs strict ownership; a local handed over isn't copied; a lambda reading a local waits for closures
		for each case, tests both ways
	[DONE 2026-12-10] 70.3 `[project]` name, version, the file that holds main (SET.019) - `--version` answered only
		when a version is set (else it stays the program's own argument)
	[POSTPONED to 42] 70.4 `[threads] enabled` - threads off for small devices (SET.021) - nothing makes a thread yet:
		it is built with the first thing that does (Task 42)
	[DONE 2026-12-11 - the null checks; Weak and callbacks below] 70.5 Strict mode extras: null checks forced, `Weak<T>` an error, callbacks limited (SET.022) - the null
		checks here; `Weak<T>` with Task 38 and callbacks with 68.4 (neither built yet)
	[DONE 2026-12-10] 70.6 A minimum variable-name length in strict mode (default 3; loop counters and type parameters excepted) (SYN.038)
		- `[source] minNameLength`; constants, lambda parameters and `_` excepted too - tests/test_source_rules.py
	[DONE 2026-12-10] 70.7 `[source] strictTypes` (default false): `let` / `var` an error - every type written (D.249, Task 59)
	[DONE 2026-12-10 - default 0, off (user)] 70.8 `[source] maxChainOnLine` (e.g. 5): a warning for more chained calls than that on one line - one call per
		line is the preferred style, and never warned (D.250, Task 59); a line starting with `.` / `?.` continues the one
		before (Q.138 A, D.271 - built, both lexers)

#### 68 Classes completed (user, 2026-12-06) [DONE 2026-12-11]
	[DONE] 68.1 Properties (CLS.011, D.273, D.274, D.278): `public string Name { get; private set; }` and `property Name: string { get; set; }`; auto (a hidden field, `= 10`), `{ get; }` set in the constructor, bodies with `value`, computed, indexed (one or more indexes; plain and indexed of one name); private / protected / internal set; interfaces, override, readonly, strict null checks; `;` between accessors only. Files/Classes.md 8b (26 rows), tests/test_properties.py, example syntax_properties
	[DONE] 68.2 A constant in a class is always static (CLS.012): `static` optional; `Ship.MAX_CREW`, bare inside, `ship.MAX_CREW` (any static, through a child too); folded while compiling when made of constants (`int[Ship.MAX_CREW]`); changed - an error. tests/test_class_consts.py, example syntax_class_consts
	[DONE] 68.3 `virtual` (CLS.018, D.276): a reserved word with no job - one message wherever it is written (a method, a property, an interface, a function, a name). tests/test_virtual.py
	[DONE] 68.4 Events (MOD.007, D.277, D.279): `public event (Button) : void clicked`, `+=` / `-=` handlers, only the class
	  fires it (over a copy - a handler taken off while it runs is safe); a List of a function type now allowed.
	  Files/Classes.md 8c (13 rows), tests/test_events.py (14); example syntax_events (= files/showcase/Events.fusion),
	  Learn lessons Fusion Properties and Fusion Events; special/events.html built
		- strict mode: no limit on callbacks (D.277 - a hot-path matter, 42.23)
	[DONE] 68.5 Static and abstract properties (CLS.011, D.278): `public static int Count { get; private set; }` - `Ship.Count`,
	  bare inside, through an object; `{ get; }` set in the static set-up (statics.py `_static_properties`);
	  `abstract property Area: int { get; }` - each child `override property`, a missing one named. tests/test_properties.py 22, 22b

#### 69 Annotations and documentation (user, 2026-12-06) [DONE 2026-12-11]
	[DONE] 69.1 Annotations (SYN.035, D.280): `@deprecated("why")` - a warning at each use (a call, a constructor, a
		field, a property, a const, a type written), never inside its own class; `@todo("what")`; built-in ones only -
		an unknown one, or one before a statement, an error. tests/test_annotations.py (17), spec 130 truth table;
		example syntax_annotations (Learn: Fusion Annotations)
	[DONE] 69.2 Documentation comments (D.281): `/** */` right above a declaration - text, @param, @return, @example;
		`[docs] checkParams` (an @param naming no parameter a warning); `--interface` lists them; `--docs` writes
		prog.docs.md. `#Region` / `#End Region` (D.282) - any case, nested, not closed a warning, folded by the VS Code
		extension. tests/test_doc_comments.py (16), spec 130 / 131 truth tables; example syntax_doc_comments (Learn: Fusion
		Doc Comments)
	[DONE] 69.3 Comment levels (SYN.036, D.284): `--todo` lists level 4 (`// TODO`, a `/* */` line starting TODO,
		`@todo`) and 5 (`@deprecated`) with file and line, the program and its modules; level 3 (`WHY:`) the Why part
		of --docs. `'''` stays a block of text (D.283). tests/test_todo.py (5), spec 130 truth table. Coding hints: 43.11

#### 71 String settings - a string's settings on the string itself (user, 2026-12-05; designed 2026-12-11) [DONE 2026-12-12]
	[DONE] 71.1a One struct for every string (D.293, D.294): `fusion_string` - len, chars, maxBytes, owned and encoding a
		byte each, the text last - 24 bytes, as before; every string the run-time makes fully set. `[strings] maxLength`
		and `fixed(n) string` count bytes (D.290) - the messages say bytes; a written text past either a compile error
	[DONE] 71.1b `name.maxLength` (D.291, D.292): a property in bytes - in the set-up block (`{ maxLength = 50 }`, a
		list) or later, read back (0 none, 0 takes it away); checked where text lands (written: a compile error;
		running: a CapacityError, the old text stays) - `s[i] = c` too (and for fixed(n)); never above settings.toml's
		maxLength (D.294); only a marked local pays; sizes with KB / MB / GB, 1024 based (D.286, D.297);
		files/Strings.md truth tables, tests/test_string_limits.py
	[DONE] 71.1c Settings where text is held (D.310, D.311): a class field - its set-up block gives every new object the
		limit, `c.name.maxLength = 20` one object's, a copy keeps them; a module variable - its set-up block (applied as
		main starts) or later; a parameter - in its signature `string tag { maxLength = 4 }` (written values; a written
		argument too long a compile error, else checked as it arrives; --interface / --docs show it); a struct's field has
		none; a function with a string limit can fail (its callers check); tests/test_string_limits_held.py
	[DONE] 71.1d A string's size in characters by default (Q.167, D.312-D.314): `default enum SizeUnit { default
		Characters, Bytes }`, a `unit` byte in the struct (still 24 bytes; `maxBytes` now `maxSize`); `maxLength = 10`
		10 characters, `unit = SizeUnit.Bytes` for strict sizes (written beside it, applied first; set later, the text
		rechecked); `name.maxChars` / `name.maxBytes` read only - the most bytes a character takes ASCII 1, UTF-8 4
		(D.313); `[strings] sizeUnit = "characters"` - its maxLength and `fixed(n) string` count in it, a string's own
		limit compared with it as bytes; Encoding.UTF32 reserved; a class field's set-up takes `,` as a local's;
		tests/test_string_size_unit.py
	[DONE] 71.2 `default enum` (D.295): one value marked default - the value when none is given (a variable, a field, an
		array slot); null written a compile error, a null test a warning. The built-in `default enum Encoding { ASCII,
		default UTF8, UTF16 }` (added when used) and `name.encoding` - in the set-up block or later, read back (the
		project's when none of its own); text it can't hold - stored, set, a character changed - an EncodingError (a
		TextEncodingError), written a compile error; UTF16 reserved; an ascii project's strings stay ASCII (D.294);
		tests/test_string_encoding.py, files/Strings.md truth table
	[DONE] 71.2b A character's size (D.299): `byteSize(encoding)` on a char and a string (the encoding optional - the
		string's own, else the project's); `toBytes(encoding)` (UTF-16 little-endian, D.306), `toText(bytes, encoding)` /
		`Bytes.toText`; what an encoding can't hold an EncodingError, going up when not caught
	[DONE] 71.2c Whole characters only (D.300): `leftBytes(n)`, `charsThatFit(n)` - never half a character
	[DONE] 71.2d A converter (D.301): `toEncoding(Encoding.ASCII)` (an EncodingError), with replacements written
		`toEncoding(Encoding.ASCII, 'ë':'e', 'æ':"ae", '™':"")` (one the target can't hold a compile error);
		`asciiOnly` takes the pairs; each pair the built-in struct CharacterReplace (D.303, D.304)
	[DONE] 71.2d2 A replacement pair held in a variable or a List and passed to toEncoding / asciiOnly - checked while
		running, an EncodingError (D.315); a List of pairs alone; a pair from a call held first
	[DONE] 71.2d3 Replacement pairs reworked (D.315 - Q.170, Q.171): any text replaced (`"--":"-"`), the first listed
		wins; the parameter `CharacterReplace... pairs` - the variadic rule (one by one, a call too, or one List /
		array alone); a developer's own function takes them the same way
	[DONE] 71.2e Checking (D.302): `fitsIn(encoding)` on a char and a string, `isText(encoding)` on bytes
	[DONE] 71.2f A string in single quotes too (D.305): `'some text'` as `"some text"`; one character a char, two or more a
		string, `'x'` a string where one is expected; more than one character into a char an error
	[DONE] 71.3 Extending an enum (D.296): `enum B extends A`, `ownValues()`, `sealed enum`
	[DONE] 71.4 Enums for a few allowed values (D.289): an example - outside data checked with `values()` / `fromString`
	[DONE] 71.7 Core types - how each type is built under the hood (user, 2026-12-12): developers see the type classes
		(`String`, `Money` ...); this section shows the structure behind each core type - its fields, size and why it
		is built that way - so future developers know how and why; written from the compiler, so a new core struct,
		enum or error shows up by itself
		[DONE] 71.7a A section "Core types" in files/Builtins.md (written by tools/builtins_doc.py), each row its fields or
			values, size, why, and the task that built it:
			- structs behind a type: string (len, chars, maxBytes, owned, encoding, data - 24 bytes), bytes (the same
			  struct), decimal (an int128 and its scale), money (value, scale, currency, symbol - 16 bytes),
			  CharacterReplace (71.2d - planned until built)
			- types made from C ones: char (4 bytes, 1 in an ascii project), int128 / int256, bool, byte
			- collections: List<T>, Map<K, V> and a heap array - a pointer to a counted block; a plain array
			- enums: how an enum is kept (an int; one with fields a const struct per value), and the built-in ones -
			  Encoding, FusionType, Rounding, Dimension, Storage - each value, the default one marked
			- interfaces: the built-in ones (Collection, Number ...)
			- errors: how an error is kept (its kind, message, trace) and the built-in Error tree
		[DONE] 71.7b The same section in files/tutorial/special/FusionTypes.html, below the types table
		[DONE] 71.7c Classes and libraries in their own document: files/Library.md and a Library.html page - Fusion's own
			modules (Fusion.Currency now; later Fusion.Lang and the string library, L3.12) and their classes; the
			builtins check keeps the three in step

#### 53 Check the Core language (user, 2026-11-07) [DONE 2026-12-12]
	[DONE] 53.1 Read its design principles - compare with Fusion's (Decisions.md GOL) - files/Research/Languages/Core_lang.md;
		ideas scheduled: Q.168 (few roles per symbol), Q.169 (breaking changes after 1.0), 39.7 (a library's version)
	[DONE] 53.2 The name: CoreFusion / FusionCore next to Core - no clash with Core; FusionCore used by other software
		(Photon's Fusion Core SDK the closest), no language; CoreFusion unused (D.317)
	[DONE] 53.3 Every symbol's roles in one table (D.318, Q.168 A): files/spec/200-ReservedWords.md "Symbols and their
		roles" - each symbol, every role, an example, its task; a new role asked first (Q.NNN); `:` preferred to `=>` / `->`

#### 55 Review the ChatGPT notes: features, domains, DSLs (user, 2026-11-09) [DONE 2026-12-13]
	[DONE] 55.1 Notes/06/Fusion_Language_Feature_Analysis.md - each idea built, decided, scheduled, a question or discarded
		(files/Research/Languages/ChatGPT_features_and_domains.md)
	[DONE] 55.2 Notes/06/Fusion_Application_Domains_and_Targets.md - domains as library input (43.6), profiles,
		units, a requirements toolchain - Q.173, Q.175, Q.176
	[DONE] 55.3 DSLs: Fowler's talk (a summary only), his DSL guide and language workbenches - Fusion's stance Q.177

#### R3 Services: atomicity explained, and a second review's gaps - for Task 42 (42.00), decided in Task 59.6 [DONE 2026-12-06 - D.261-D.266, built with 42.45] [index](#index)
	Files: [files/Research/Services/Fusion_Concurrency_Atomicity_and_Group_Services.md](Research/Services/Fusion_Concurrency_Atomicity_and_Group_Services.md)
	(ChatGPT: why the CPU can pause a thread mid-check, locks vs a service's `run`; corrected to Service.md 2026-11-17) and
	[files/Research/Services/Service_Review_Notes.md](Research/Services/Service_Review_Notes.md) (a second Claude review; its Part 1 is done)
	[DONE 2026-12-06 - Task 59, 42.45] R3.1 Rollback by "the opposite operation" fails for `x = x * 2` or a plain assignment - snapshot the members at the start of `run`, restore on failure (group rule 7)
	[DONE 2026-12-06 - Task 59, 42.45] R3.2 A timed-out request may still run - the caller can't tell if it happened: a request id, or its final state (done / failed / timed out / cancelled)
	[DONE 2026-12-06 - Task 59, 42.45] R3.3 A group released while child threads still use it - children finish before the scope ends, or release waits for the queue
	[DONE 2026-12-06 - Task 59, 42.45] R3.4 Self-deadlock: a request calling its own service, or sending to itself with WAIT and a full mailbox - a compile-time check and a rule
	[DONE 2026-12-06 - Task 59, 42.45] R3.5 The compiler's own groups (S7) against a developer's group for the same variable - an error "extend your group"
	[DONE 2026-12-06 - Task 59, 42.45] R3.6 Hidden cost: `person.name` quietly becomes a queued request that can block - a warning, or a mark in the editor
	[DONE 2026-12-06 - Task 59, 42.45] R3.7 `Scheduler`, `Priority` and `Rule` all affect order - a worked example in Service.md
	[DONE 2026-12-06 - Task 59, 42.45] R3.8 Service.md tidy-ups: `Readers` missing from the settings tables; the default `Timeout` of a plain service vs `missingTimeout = "error"`;
		AUTO switching SHARED to SINGLE while running; `max_unit` / `file_lock` in the text vs camelCase in settings.toml
	Gemini's review (2026-11-24): [files/Research/Services/Gemini_Service_Review.md](Research/Services/Gemini_Service_Review.md) - its edge
	case 1 answers R3.4 (plus cycles across several services: A -> B -> A), 4 answers R3.2 (PENDING, then CLAIMED or CANCELLED), 5 answers R3.3
	[DONE 2026-12-06 - Task 59, 42.45] R3.9 What a `run` block may capture from the caller: a copy, a move or another service - a borrowed changeable local an error (S6)
	[DONE 2026-12-06 - Task 59, 42.45] R3.10 A `[blocking]` mark (I/O, sleep), carried through calls: AUTO gives such a service its own worker; SHARED a warning
	[DONE 2026-12-06 - Task 59, 42.45] R3.11 The lowering tiers 0-4 (plain, atomic, shared pool, own worker, hot path) against Service.md rule 2

#### R4 Rust and Zig: the points for Fusion, and `comptime` (user, 2026-11-17) - reviewed in Task 59 [DONE 2026-12-13] [index](#index)
	File: [files/Research/RustZig/Points.md](Research/RustZig/Points.md) - Claude's list from two YouTube transcripts and a ChatGPT comparison (same folder);
	each point marked have / take / discuss / skip - to go through together
	[DONE 2026-12-06 - 59.1] R4.1 From "Why I Don't Like Rust": R1-R11 (section 1) - to take: every type can be written (R3); a `const` array never on the stack (R8)
	[DONE 2026-12-06 - 59.2] R4.2 From "Why Zig": Z1-Z10 (section 2) - to take: cross-compiling (Z4)
	[DONE 2026-12-13 - Points.md section 7: R11.17, R11.18, 42.48, Q.178] R4.7 Gemini: C++, Goose, Rust and Zig compared for designing Fusion (Systems Language Design Comparison.docx,
		same folder): common ground, what makes each unique, ease of use, concurrency, benchmarks, pain points and
		"actionable design lessons for Fusion" - each lesson marked have / take / discuss / skip (with R4, R9)
	[DONE 2026-12-06 - 59.3] R4.3 From the ChatGPT comparison: C1-C6 (section 3) - an allocator / arena per service, `defer`
	[DONE - 59.4, D.237-D.240] R4.4 `comptime` - suggested: after self-hosting, a setting, default off, functions with no side effects only (section 4)
	[DONE 2026-12-06 - 59.7] R4.6 "18 months of Rust and regret" P1-P15 (section 6, RustPitfalls.md) - to take: async types kept simple, a retry helper
		over async as a test, stack traces on by default, `?` recording where an error passed, "the pit of success" as a design rule

<a id="task-73"></a>
#### 73 The tutorial catches up - every built feature in Learn (user, 2026-12-14) [DONE 2026-12-14] [index](#index)
	88 of 135 SYNTAX_REFERENCE examples have no lesson; DSLs none. Plan: task/taskSummaryArchive.md
	[DONE 2026-12-14] 73.1 The lessons added (89) to tutorial.json's Learn index, each under its item (a dropdown); new: Fusion Numbers,
		Fusion Ownership, Fusion DSLs (notations, import dsl)
	[DONE 2026-12-14] 73.2 Short plain titles, from the SYNTAX_REFERENCE headings
	[DONE 2026-12-14] 73.3 (tools/site_links.py) The site check fails when a SYNTAX_REFERENCE example has no lesson - every task's NN.T kept (Rule 1.7)
	[DONE 2026-12-14] 73.4 The pages written, checked; FEATURES, Main.md, the tutorial's CLAUDE.md

<a id="task-31"></a>
#### HP High Priority List - finished items
	[DONE 2026-12-25] HP.1 GCC 13 can't compile any Fusion program (review C6): `runtime/fusion_runtime.h` declares `_BitInt(256)`
		(int256) unguarded, and GCC before 14 has no `_BitInt` - Q.246 A, D.390: the runtime stops at one line on a GCC without `_BitInt`, the build shows it naming the GCC found
	[DONE 2026-12-26] HP.8 Every setting in `files/fusionSettings.xml` (the user, 2026-12-26): 141 - the 66 built, and 75
		decided or ideas marked `status="designed"` / `"idea"` (49 from the sample, the rest from Service.md, Object_Lifetime.md
		and spec 001); the compiler leaves those out, one written in a settings file is an error naming its task; spec 001's
		"Decided, not built - and ideas" generated from the xml; the settings check holds the sample to it (21 differences
		fixed on the way); CLAUDE.md: both kept up to date when a setting is decided
	From Claude Opus 5.6's review (2026-12-25): [files/Research/Languages/Fusion_Review_and_Suggestions.md](Research/Languages/Fusion_Review_and_Suggestions.md)
	[DONE 2026-12-25] HP.2 README (review C2, C3, C8): "no data races" (a check and a change sent as two requests can
		still race - `run` joins them); a circle of objects warned about until `Weak<T>` (38.3); DSLs among the features
	[DONE 2026-12-27] HP.3 README Feature 5 (review C1): rewritten to the prototype - it runs as shown, the parent waiting
		where it reads the balance (D.397); tests/test_services_suite.py facet 14 runs it from README
	[DONE 2026-12-25] HP.4 `files/Service.md` (review C4, C7): group rule 7 by D.261 (copied at `run`, put back if it
		fails); its settings named in camelCase (`maxUnitWarn`, `maxUnit`, `workerThreadType`, `fileLock`)
	[DONE 2026-12-25] HP.5 The review's questions and larger ideas filed: Q.243, Q.244 in `OpenQuestions.md` (Task 72);
		Q.241, Q.242 back in `OpenQuestions.md` for HP.6.3; Q.245 -> 42.51 (D.161); four kinds of setting -> 54.6; who may hold what (owned / GC
		/ manual) -> 38.13; a reading test and a word against overuse -> 72.17
	[DONE 2026-12-28 - all but HP.6.7, still open in files/FEATURES.md] HP.6 The review's order of work (its section 10 - the user, 2026-12-26: "as in order"), each step closed in turn
		[DONE 2026-12-25] HP.6.1 Finish Task 72.16 (72.16d, 72.16e and its lesson; 72.16f postponed for a recheck)
		[DONE 2026-12-26] HP.6.2 The documents of its section 8: C2, C3, C8 (HP.2), C4, C7 (HP.4), C6 (HP.1 - GCC 14, D.390);
			C1 waits for Q.245 (HP.3); C5 left out - README states goals, not status (Rule 6); loopLimit's message
			already names the setting, a game Precept sets it to 0 (54.6)
		[DONE 2026-12-26] HP.6.3 Q.241 and Q.242 answered - they affect every library written later: Q.242 A -> D.391 (a
			library's settings manifest, 39.8); Q.241 B -> D.393 (parameters by the signature - strict takes, relaxed
			borrows, byRef / readonly / byVal in the signature and at the call; Ownership.md truth table 1c; built in 38.14)
		[DONE 2026-12-26] HP.6.4 Freeze new language features until self-hosting (Q.247 B "for now", D.392): gaps in what
			is built may still be closed (72.12j, 72.8i, 72.12i), no new syntax or keywords; ideas recorded, not built
		[DONE 2026-12-27] HP.6.5 A `service` prototype - one int, one object, `run` and waiting - 42.52; it tests Fusion's boldest claim
			early, the one exception to the freeze
		[DONE 2026-12-28] HP.6.6 Self-host on a fixed list of features - 35.12 (Task 35): the self-hosted compiler builds itself, twice to the same C (35.2); 35.15 next (the user: as soon as self-hosting is done)
	[DONE 2026-12-26] HP.7 The sample `files/showcase/fusion.toml` parses again - 72.11 had put `[units]` inside a
		two-line comment (since 2026-12-17), and `[build] mode` was written twice; nothing checked it
	[DONE 2026-12-26] HP.9 The service prototype's real test - classes, Lists, strings and arrays as services and shared
		with threads, not only an int, which can be an atomic (the user, 2026-12-26) - 42.52h; two gaps found and fixed
	[DONE 2026-12-30] HP.10 How deep code may go - never a hard limit (Q.262, D.413; files/Research/Memory/Nesting_depth.md
		section 4): `[source] nestingBytes` / `maxNesting` built in both compilers - one count of brackets, arguments
		and blocks, one past it an error naming the setting, the same place in both; a flat chain counts nothing
		[DONE 2026-12-30] HP.10a The settings read and checked (`SourceConfig.nesting_limit`); fusionSettings.xml built
		[DONE 2026-12-30] HP.10b The Python parser counts (`parse_expression` / `parse_statement`, `set_nesting`)
		[DONE 2026-12-30] HP.10c The Python compiler's own limits gone: the compile on a 250 MB thread (src/utils/deep.py
			`run_deep`); 105 walks no longer recurse through `any(...)` (Python 3.13's C limit, about 1,000 levels);
			three slow spots found by deep code - a constant check O(n^3) (minutes for 3,000 terms), a notation's hole
			parsing every call twice (2^n - 20 nested calls 100 s), `resolved_arguments` walked twice (2^n), a bracket
			scan O(n^2): 255 levels under 1 s, 10,000 brackets 156 s -> under 30 s
		[DONE 2026-12-30] HP.10d The self-hosted compiler: the same count over its tokens (`nestingCheck`, 255 - it reads
			no settings yet: 35.20), its own stack 256 MB (selfhost/settings.toml - about 54 KB a level)
		[DONE 2026-12-30] HP.10e Measured: GCC takes the C of 6,000 nested calls; at 10,000 it stops with no message
			(its own fixed stack on Windows) - now a clear error, the C written flat is 35.19; GCC's 30 s timeout 600 s
		[DONE 2026-12-30] HP.10f tests/test_nesting.py (23), tests/test_selfhost.py (8 - both compilers agree)
		[DONE 2026-12-30] HP.10.T The lesson "How deep code may go" (Fusion Settings in the Code), syntax_nesting

#### 31 Settings file formats - the rest (31.1-31.4 done 2026-10-28: task/featuresArchive.md) [DONE 2026-12-15] [index](#index)
	[DONE 2026-12-15 - settings_report.py, tests/test_settings_report.py] 31.7 `--settings` - every setting in force and where it came from; `--diff` - only those changed from
		their default (D.322, SET.030)
	[DONE] 31.5 Enforce settings.toml [safety] / [backend] (was 15.6) - checked 2026-12-13, built already: strict makes every
		warning an error (32.0, main.py; null checks 70.5, minNameLength 70.6 - test_null_checks_strict, test_source_rules);
		[backend] target checked, only "c" accepted, llvm a clear error (test_project_config); left: unsafe mode with its
		features (38.4, MEM.006, CON.025), a second backend with Task 40
	[DONE 2026-12-15 - a lesson: Seeing the settings] 31.T The tutorial updated - every feature of this task added, changed or fixed shown in Learn (user, 2026-12-14)
