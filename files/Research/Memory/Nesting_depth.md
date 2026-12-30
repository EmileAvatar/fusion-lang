# How deep code may go - nesting without a hard limit (Q.262, R26 - 2026-12-30)

Written for Q.262, after 35.16d measured how deep an expression the self-hosted compiler takes. The user: very
complex software - enterprise systems, rockets, spacecraft, aircraft - may go past any fixed number; it must not be a
hard limit. Section 1 is what was measured and what other languages do; section 2 the user's answer and the design;
section 3 how recursion fits in.

## 1. The question, and what was measured

The user: some very complex software - enterprise systems, rockets, spacecraft, aircraft - may go past 160 levels;
it must not be a hard limit, a project can extend it in settings.toml.

**Measured on both compilers (2026-12-30), the deepest that compiles and runs:**

| Shape | The Python compiler (the main one today) | The self-hosted compiler (8 MB stack) |
|---|---|---|
| Nested brackets `((((1) + 1) + 1) ...)` | **74** | 148 |
| A flat chain `1 + 1 + 1 + ...` (one line, many terms) | 489 terms | **148 terms** |

- **The Python compiler's limit is Python's own** - its recursion limit (1,000 calls) and the thread's stack, never
  raised; about 13 Python calls a bracket level, 2 a chain term. 74 is only just above the 63 C guarantees, and
  far below what generated code needs
- **The self-hosted compiler's flat chain is the real risk:** `a + b + c + ...` is a tree as deep as it has terms
  (left-leaning), and the code generator walks it by recursion - 150 terms of a string built with `+`, a long
  condition `x == 1 or x == 2 or ...`, a table written as one sum, all fail today
- Past the limit both stop with a clear error (Python's RecursionError, our StackOverflowError) - never a crash

**Other languages and compilers - their limits:**

| Language / compiler | Expression nesting limit | Can a project raise it |
|---|---|---|
| C standard (C99 5.2.4.1) | at least 63 levels of brackets, 127 of blocks guaranteed - a floor, compilers go further | - |
| C++ standard (Annex B, a guideline) | 256 levels of brackets, 256 of blocks; 1,024 nested templates | - |
| GCC | none set - its own stack (it raises its limit at start); `-ftemplate-depth=900`, `-fconstexpr-depth=512` | the flags |
| Clang | `-fbracket-depth`: 256 for years, raised to 2,048 in 2025 (a first try at 1,024 in 2024 was reverted - it overflowed the compiler's stack) | `-fbracket-depth=N` |
| MSVC | fatal error C1026 "parser stack overflow, program too complex" | no - simplify the code |
| C# (Roslyn) | CS8078 "An expression is too long or complex to compile" - seen in generated code (Unity's AI package) | no |
| Python (CPython) | 200 levels of brackets (MAXLEVEL), "too many nested parentheses" | no |
| Rust | the parser grows its stack (`ensure_sufficient_stack`) - no fixed limit; `recursion_limit` 128 for macros and similar compile-time recursion | `#![recursion_limit = "256"]` in the crate |
| Go | 100,000 levels (`maxNestLev`, added 2022 against a stack-exhaustion CVE) - counted in the loops too, so a long chain counts | no |
| Java (javac) | none set - its stack; deep code a StackOverflowError in javac | `-J-Xss` (javac's stack) |

**Where the deep code comes from:** almost never a person - **generated code**: model-based tools (MATLAB / Simulink
Embedded Coder, SCADE - used for flight software), parser generators, big constant tables, a long `else if` chain
from a state machine. The reported cases match: Clang's 256 broken by `std::array` longer than 256 and by generated
if / else chains, coreboot and CERN's LHCb raising `-fbracket-depth`, Unity's CS8078 in a generated file. Safety
standards (MISRA C, JPL's Power of Ten) keep hand-written code simple, but the generated code still has to compile.

**What it shows:**
- The best compilers have **no fixed limit** - Rust grows its stack, Go's 100,000 is only a guard against an attack;
  a fixed small number (Clang's 256, Python's 200) is the one that hurt real users, and Clang has raised its twice
- A flat chain must not cost depth at all: Go counts it, Roslyn and Clang have special code for long `+` chains
- Where a limit exists, it is a setting with a clear error that names it (Clang's note says `-fbracket-depth=N`)

Sources: [Clang 2024 (reverted)](https://lists.llvm.org/pipermail/cfe-commits/Week-of-Mon-20240819/612628.html),
[Clang 2025 - 2,048](https://lists.llvm.org/pipermail/cfe-commits/Week-of-Mon-20250317/686183.html),
[Clang std::array bug](https://lists.llvm.org/pipermail/llvm-bugs/2021-April/091875.html),
[Go maxNestLev](https://go.googlesource.com/go/+/695be961d57508da5a82217f7415200a11845879),
[C99 translation limits](https://rgambord.github.io/c99-doc/sections/5/2/4/1/index.html),
[C++ Annex B](https://ece.uvic.ca/~frodo/cppdraft/n4659/html/implimits),
[CPython MAXLEVEL](https://chromium.googlesource.com/external/github.com/python/cpython/+/6da701511e70fb26ad4710153d8d5a82b809919c/Parser/tokenizer.h),
[Rust recursion_limit](https://doc.rust-lang.org/reference/attributes/limits.html),
[Unity CS8078](https://issuetracker.unity3d.com/issues/error-cs8078-an-expression-is-too-long-or-complex-to-compile-is-displayed-in-the-console-after-the-ai-installation),
[coreboot](https://review.coreboot.org/plugins/gitiles/coreboot/+/a0595759f62a704b32e484627a84eee136548f7d%5E%21),
[CERN LHCb Allen](https://gitlab.cern.ch/lhcb/Allen/-/merge_requests/654)

## 2. The answer (user, 2026-12-30 - Q.262 C) and the design

Confirmed (user, 2026-12-30): the names `nestingBytes` and `maxNesting` in `[source]`; one limit for brackets and
blocks together - the deepest of either. Decisions.md D.413, SET.034; built in HP.10.

**Answer:** C - a flat chain costs no depth; the limit by byte size: 1 byte the default (255 levels), 2 bytes
65,535, a developer may take 4 or 8 bytes as the most; a `maxNesting` kept too, for a specific number, as far as the
hardware can support it.

| `[source] nestingBytes` | The deepest code may go | For |
|---|---|---|
| 1 (the default) | 255 | almost every program - C++ suggests 256, Clang had 256 for years |
| 2 | 65,535 | very large generated code - model-based flight code, big state machines |
| 4 | 4,294,967,295 | as deep as memory allows, in practice |
| 8 | 18,446,744,073,709,551,615 | the same - the largest there is |

- **`[source] maxNesting`** - a specific number below the byte size's most (e.g. 64 for a safety-critical project,
  close to C's guaranteed 63; or 1,000); "max" (the default): the byte size's most. More than the byte size holds is
  an error in settings.toml naming both
- **Past it a compile error naming the setting:** `main.fusion:12: nested 256 deep - [source] nestingBytes = 1 allows
  255; set nestingBytes = 2 in settings.toml`
- **A flat chain costs no depth:** `a + b + c + ...` and `x == 1 or x == 2 or ...` are one list of terms in the
  parser and the code generator, not a tree as deep as it has terms - 3,000 terms in one sum compile at any setting
- **The compiler always has what the setting allows:** its stack no longer decides it. The Python compiler runs its
  work on a thread with a large stack and a raised recursion limit; the self-hosted one sizes its stack from the
  setting, later carrying on on a fresh stack when it runs low (R26.1, as Rust). At 4 or 8 bytes the limit is the
  machine's memory - running out is a clear error ("not enough memory to compile code nested this deep"), never a
  crash - "as far as the hardware can support it"
- **The C it writes stays flat:** a deeply nested expression is written as a run of temporaries (`t1 = ...; t2 = t1
  + ...`), so GCC never sees the depth - GCC has no fixed limit, but its own stack would
- Like D.286 (a string's length header by the size it needs) - a size chosen in bytes, the numbers it allows follow

## 3. How recursion fits in - two different things

| | Nesting (this setting) | Recursion (a function calling itself) |
|---|---|---|
| What it is | how deep the **source code** is written: brackets in brackets, blocks in blocks | how deep the **running program** calls itself |
| When it counts | while compiling - the compiler walks the code | while the program runs |
| What limits it | `[source] nestingBytes` / `maxNesting` (Q.262) | the program's stack - `[build] stackSize` (35.16a, 8 MB); optionally `[safety] maxCallDepth` counts the calls |
| Past the limit | a compile error naming the setting | a StackOverflowError at run time, with where it happened ("went too deep - the stack is full") |

- **They don't affect each other:** a program written 3 levels deep can recurse a million times at run time; one
  nested 1,000 deep may never recurse at all. Raising `nestingBytes` changes nothing about the running program's
  stack, and `stackSize` changes nothing about what compiles
- **Why the compiler hit both today:** the compiler is itself a program - it reads nested code with recursive
  functions (parseExpression calls parsePrimary, which calls parseExpression for a bracket), so deep nesting became
  deep recursion *inside the compiler*, and its own stack ran out. The design above takes that away: the compiler's
  stack follows the setting, and flat chains don't recurse
- **Deep recursion in a program** stays as it is: as deep as its stack (`stackSize` - raise it for very deep
  recursion), caught as a StackOverflowError, never a crash; R26.1 (a fresh stack when one runs low) could serve
  programs too, later, where a project wants it

### Measured (2026-12-30): does each call take a new slot, or reuse one?

A new slot every time - checked on Fusion's own C (`int function down(int n) { ... return down(n - 1) }`):

| | As main.py builds it (`-O0`) | GCC `-O2` |
|---|---|---|
| One call's slot (`-fstack-usage`, plus 8 bytes for the return address) | 64 + 8 = 72 bytes | 96 + 8 = 104 bytes |
| The deepest it goes in 8 MB | about 114,700 calls | about 76,500 calls |
| A million calls | StackOverflowError - caught, with "repeated 114686 more times" | the same |

- **Every call adds a slot (a stack frame) on top:** its parameters, its locals, where to go back to. The memory grows
  with the depth - 72 bytes a call here, more for a function with more locals - and is given back, slot by slot, as
  each call returns; nothing is left behind, and nothing is on the heap
- **No slot is reused, even when the call is the last thing a function does** (`return down(n - 1)`): reusing it is
  tail-call optimisation, which GCC does at `-O2` only when nothing happens after the call - and Fusion's C does
  something after every call that can fail: it checks the error (`if (fusion_failed) goto ...`) and adds the trace
  line ("at down (rec.fusion:6)"); a value that must be freed after the call does the same. C, C++, Rust and Go
  don't promise the reuse either; Scheme, Haskell and Erlang do (a loop there is written as recursion)
- **What that means for a program:** recursion as deep as `[build] stackSize` allows - about 114,000 small calls in
  the default 8 MB, a 64 MB stack about 900,000; past it a StackOverflowError, never a crash. A loop uses one slot,
  however many times it runs - the way for a million steps
- **Decided since (the user, 2026-12-30 - D.414):** a recursion runs in one stack frame by default, with a guard
  check and a maximum by byte size - files/Recursion.md section 2, FEATURES L17

## 4. Built (HP.10, 2026-12-30) - what deep code found

| Shape (default, 255 / a flat chain) | Python compiler before | Python compiler now | Self-hosted now |
|---|---|---|---|
| Nested brackets | 74 | 255 (2 bytes: 10,000 in under 30 s) | 255 |
| Nested calls `f(f(...))` | 20 levels 100 s - doubling a level | 255 under 1 s (2 bytes: 6,000) | 255 |
| Nested blocks | - | 255 (2 bytes: 1,000) | 255 |
| A flat chain `1 + 1 + ...` | 489 terms, 400 terms 27 s | 3,000 terms 2 s | 3,000 terms 25 s |
| One past the limit | Python's RecursionError | `nested 256 deep - [source] nestingBytes = 1 allows 255; set nestingBytes = 2 in settings.toml` | the same, the same line and column |

- **Python 3.13 has two limits, not one:** its recursion limit (raised for the compile) and a fixed C limit for
  recursion through a C built-in - `any(walk(x) for x in ...)` stops at about 1,000 levels on Windows whatever the
  recursion limit. A plain Python loop has no such limit (200,000 levels measured), so 105 walks use `any_of` /
  `all_of` and lists before `join` (src/utils/deep.py); the compile runs on a 250 MB thread (Windows' most is 256 MB)
- **Deep code showed four slow spots, not only depth:** a constant check worked out again at every step (O(n^3));
  the built-in notation `'x':'y'` parsing each call's argument before seeing no `:` follows (2^n); walks following
  both `arguments` and `resolved_arguments` (2^n); a scan to the closing bracket at every `(` (O(n^2))
- **GCC's own limit:** the C of each level is a statement expression inside the one above; GCC on Windows takes
  6,000 nested calls and stops without a message before 10,000 (its stack is fixed when GCC is built; Linux GCC
  raises its own) - a clear error now, the C written flat is FEATURES 35.19
- **The self-hosted compiler** counts over its tokens before parsing (no recursion) and has a 256 MB stack of its
  own (about 54 KB a level); reading the settings and a chain walked without recursion are FEATURES 35.20
