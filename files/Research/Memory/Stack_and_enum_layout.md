# The stack and big values - how other languages do it (R26, for Q.255 - 2026-12-28)

Written for Q.255: the self-hosted compiler ran out of stack on Windows because an enum with data is one flat C struct
(a `Node` about 1.5 KB, 107 fields), and the parser's frames hold many of them. The user's direction (2026-12-28): the
stack size configurable; small (primary) types on the stack, larger types on the heap; A now, C (the union layout)
next. This file looks at how other languages handle both before the plan is written. From what is known of each
language and compiler; the version numbers and defaults are the documented ones as of 2025-2026.

## 1. How big a stack a program gets

| Language / system | Main thread | Other threads | Set by |
|---|---|---|---|
| Windows (any language) | 1 MB, from the .exe header | 1 MB | the linker: MSVC `/STACK:n`, MinGW `-Wl,--stack,n`; `CreateThread`'s size |
| Linux | 8 MB (`ulimit -s`) | 8 MB (glibc takes the ulimit) | `ulimit -s`; `setrlimit` at start; `pthread_attr_setstacksize` |
| macOS | 8 MB | 512 KB | the linker `-stack_size` (main); `pthread_attr_setstacksize` |
| C / C++ | the system's | the system's | the linker flags above - nothing in the language |
| Rust | the system's | 2 MB | `thread::Builder::stack_size`; the `RUST_MIN_STACK` variable |
| Go | grows | every goroutine starts at 2 KB and grows (copied) up to 1 GB | `debug.SetMaxStack` |
| Java | 1 MB on 64-bit (system default) | 1 MB | `-Xss` for all; `new Thread(group, task, name, stackSize)` |
| C# / .NET | 1 MB on Windows (the header) | 1 MB / 1.5 MB | `new Thread(task, maxStackSize)` |
| Zig | the system's | 16 MB | `std.Thread.SpawnConfig.stack_size`; the build's `stack_size` |
| Swift | 8 MB (Apple) | 512 KB | `Thread.stackSize` |

What it shows:
- **Only Go makes the problem go away** - small stacks that grow; it costs a check in every function and moving
  stacks, and needs a run-time Fusion doesn't have
- **Everyone else: a fixed size, set when linking (the main thread) or when a thread starts.** The size is a
  build or a program setting, never a language feature
- **Windows is the odd one out:** 1 MB where Linux and macOS give 8 MB - so a program that works on Linux can fail on
  Windows, which is what happened to us

## 2. How compilers survive deep recursion (their own problem, the same as ours)

| Compiler | What it does |
|---|---|
| GCC | at start, raises its own stack limit (`setrlimit`, up to 64 MB) where the system allows it |
| Clang | runs the compile on a thread with an 8 MB stack, and `runWithSufficientStackSpace` - when a deep function finds the stack nearly full, it carries on on a fresh thread with a new stack |
| rustc | `ensure_sufficient_stack` (the `stacker` library): before a deep step, if less than about 100 KB is left, it carries on on a new 1 MB segment |
| Roslyn (C#) | `StackGuard` - checks the depth, and moves deep work to a new thread |
| Go's compiler | nothing needed - its stacks grow |

What it shows:
- **The big compilers don't trust one fixed stack:** they check what is left, and when it runs low, carry on on more
- Fusion already checks (`fusion_stack_low()` - endless recursion is a StackOverflowError, as in the Python
  compiler); carrying on on a new stack is the same check with a different answer

## 3. Values with several shapes (enums with data) - where they live

| Language | Layout | A big or recursive variant |
|---|---|---|
| Rust | a tagged union: the size of the biggest variant plus the tag | a recursive one must be `Box<T>` (the heap); Clippy's `large_enum_variant` warns when one variant is far bigger than the rest (200 bytes by default) and suggests boxing it |
| Swift | a tagged union | `indirect case` - that case on the heap |
| Zig | `union(enum)` - a tagged union | a pointer, by hand |
| C++ | `std::variant` - a tagged union | `std::unique_ptr`, by hand |
| OCaml, Haskell | every value with data on the heap; the variable holds a pointer | always |
| Java, Kotlin, C# | sealed classes / records - objects on the heap | always |
| Fusion today | one struct with every variant's fields side by side (Task 25.4) | the enum inside itself boxed (35.13d) |

What it shows:
- **The systems languages (Rust, Swift, Zig, C++) agree:** a union, as big as the biggest variant, on the stack;
  the big or recursive case on the heap. That is the user's rule exactly - small values on the stack, large ones on
  the heap
- **Rust's Clippy puts a number on "large":** a variant much bigger than the others is moved to the heap, so every
  value of the enum stays small - the size of the small variants plus a pointer
- **Fusion's flat struct is the one layout nobody uses:** its size is the sum of all variants, not the biggest

## 4. Best practice for Fusion (proposed - the plan in files/taskSummary2.md)

1. **The stack a setting** - `[build] stackSize`, default `"8MB"` on every system (what Linux and macOS give), so a
   program behaves the same on Windows; the build passes it on (MinGW `-Wl,--stack`, macOS `-stack_size`; on Linux the
   main thread's size is the system's - raised at start with `setrlimit`, as GCC does) - each such place marked `[OS]` (CLAUDE.md Rule 0b)
2. **An enum with data a C union** - the tag, then one struct per variant inside a union: as big as the biggest
   variant, not all of them together (both compilers: Python's enum code and codegen.fusion's `enumStruct`)
3. **Large on the heap** - a variant whose data is bigger than a limit (suggested 128 bytes - between a cache line and
   Clippy's 200) is boxed, as the enum inside itself already is; so every enum value stays small. The limit a
   setting too (`[memory] boxLargerThan`), so a project can tune it
4. **Later, not now:** carrying on on a fresh stack when it runs low (Clang's / rustc's way) - with the
   self-hosted compiler's own needs measured first; Go's growing stacks are not for Fusion (a run-time cost in every
   call)

Expected effect: a `Node` from about 1.5 KB to well under 128 bytes; the parser's frames roughly ten times smaller;
far less memory for every syntax tree (the small-footprint goal).

## 5. The stack in FSMA (user, 2026-12-28)

- The primary (call) stack is **one of FSMA's kinds of Data Stack**, `<Call>` (`FSMA/FSMA.md` section 2), not
  something apart: small values there, larger ones in the heap's Data Stacks
- FSMA creates more call stacks when needed: a thread's or a service worker's own, a fresh one for deep recursion
  (item 4 above, R26.1), a small fixed one for a hot-path service - each sized by a setting, `[build] stackSize` the
  main thread's
- Scheduled as FEATURES R11.20, with 35.16 (the first step) and Task 42 (threads and services)

## 6. Measured after 35.16 (35.16d - 2026-12-30)

The self-hosted compiler built from commit 368c933 (before the union, 35.16b) and from 5ba7a81 (the union and
`boxLargerThan`, 35.16c), both by the Python compiler, on this PC (Windows, GCC 14, `-O0` as main.py builds), with
the 8 MB stack of 35.16a in both.

| What | Before (368c933) | After (5ba7a81) | |
|---|---|---|---|
| `sizeof(Node)` - the syntax tree's node | about 1.5 KB | 104 bytes | 15 x smaller |
| The compiler's own functions' frames, all added up (`-fstack-usage`) | 2.64 MB | 0.60 MB | 4.4 x |
| The largest frame | 201 KB (`resolveNode`) | 27.5 KB (`genStatementCode`) | 7.3 x |
| Functions with a frame over 4 KB | 114 of 367 | 34 of 378 | |
| One level of brackets in an expression - parseExpression ... parsePrimary, 9 frames | 341 KB | 17 KB | 20 x |
| The deepest `((((1) + 1) + 1) ...)` that compiles and runs | 19 | 148 | 7.8 x |
| Stage 1 - the Python compiler builds it (GCC included) | 12.8 s | 10.7 s | |
| Stage 2 - it builds itself (GCC included) | 13.5 s | 4.8 s | 2.8 x |

What it shows:
- **The parser is no longer the limit:** 17 KB a level would allow about 480 levels in 8 MB; the code generator's frames
  are the limit now (`genExpr` 26 KB + `genBinary` 22 KB a level - about 160 levels), as each holds several `Gen` /
  `Ctx` values. 148 levels is far past any real program; a smaller frame there comes with list B (35.1), when those
  functions are rewritten anyway
- **Past the limit it is a StackOverflowError, never a crash:** at 160 levels the compiler stops with
  "genBinary() went too deep - the stack is full (does it call itself without end?)" - right, though the hint fits a
  program better than a compiler given a deep expression; R26.1 (carrying on on a fresh stack) answers that properly
- **Stage 2 is 2.8 times faster:** a small Node means far less copied at every step - the memory-footprint goal shows
  in the time too

**Decision (35.16d): keep the 8 MB stack.** On 1 MB - Windows' own - the compiler would manage about 18 levels, as
before; 8 MB is what Linux and macOS give, so every system behaves the same (D.405), and it is reserved, not used -
the pages are taken only as the stack grows. Nothing lowered.

## 7. How deep code may go

Moved to its own file: [Nesting_depth.md](Nesting_depth.md) (Q.262, user 2026-12-30).
