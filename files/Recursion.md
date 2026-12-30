# Recursion - a function calling itself

**How Fusion will handle recursion (designed, the user 2026-12-30 - not built yet, FEATURES L17):** a function that
calls itself runs in **one stack frame**, however deep it goes - a thousand calls or a billion. Its values are worked
on in that frame and replaced by the new ones each time round, until its return check is met; before each round a
**guard check** makes sure the values still head for that return check, so a recursion that can never end is a
compile error (or, for a value only known when the program runs, an error at once - never stuck); and a **maximum
sized in bytes** (1 byte, 255 rounds, by default) stretches to fit the value it starts from.

The graphs are in section 1, the design in section 2; what happens **today** is in sections 3-7 - each row run on
2026-12-30 (both compilers, the leak check on), so each becomes a test. Background: [Research/Memory/Nesting_depth.md](Research/Memory/Nesting_depth.md) section 3 -
nesting (how deep the code is written) and recursion (how deep it calls itself as it runs) are two different things;
[Research/Memory/Stack_and_enum_layout.md](Research/Memory/Stack_and_enum_layout.md) - the stack.

## Contents
- [1. Graphs](#1-graphs)
- [2. The design - one stack frame (not built)](#2-the-design---one-stack-frame-not-built)
- [3. How a call uses the stack today](#3-how-a-call-uses-the-stack-today)
- [4. Truth table A - each kind of recursion](#4-truth-table-a---each-kind-of-recursion)
- [5. Truth table B - the settings and the depth](#5-truth-table-b---the-settings-and-the-depth)
- [6. Truth table C - what is freed, what goes on](#6-truth-table-c---what-is-freed-what-goes-on)
- [7. Gaps found](#7-gaps-found)

## 1. Graphs

#### 1.1 How Fusion will handle recursion - one stack frame

The template: each part of a recursion in its own colour, the guard check Fusion adds, and the new value going round
in the same frame - no frame added per call, nothing to unwind (after a diagram by Gemini - Credits.md).

![Recursion in Fusion - one stack frame: the initial value, the guard check, the return check, the return value and the operation, the new value going round in the same frame](Recursion_template.svg)

#### 1.2 The same, step by step

```mermaid
flowchart TD
    call["down(n) is called<br/>n: the initial value (or several values)"] --> frame["one stack frame<br/>holds n - nothing more is added"]
    frame --> guard{"guard check<br/>does n still head for the return check?<br/>(and within maxRecursion)"}
    guard -- "no: it can never end" --> err["error - at compile time where the values are known,<br/>else at once when it runs: never stuck"]
    guard -- yes --> check{"return check<br/>n == ? (each ? its own value)"}
    check -- "met" --> ret["return the value<br/>the frame is given back"]
    check -- "not yet" --> op["the operation<br/>n - 1, n + 1, n * 2, n / 2 ..."]
    op --> replace["the new value replaces n<br/>in the same frame"]
    replace --> guard
```

#### 1.3 Later: a recursion split among a thread pool (L17.6)

A million items divided into parts - each part given its **start index**, its **end index** and the **base** (the
value its result starts from) - each run by a thread of the pool in one stack frame, the results put together at the
end. Future work, with Task 42 (threads and services).

![A recursion over a million items split among four threads of a pool: each part with its start index, end index and base, each thread in one stack frame, the results put together](Recursion_split_threads.svg)

## 2. The design - one stack frame (not built)

The user's direction (2026-12-30); scheduled in FEATURES L17 (after self-hosting). The points marked **open** are
decided when it is built (D.161).

#### 2.1 The parts of a recursion

```fusion
int function down(int n)          // the initial value: n - there may be several (gcd(a, b))
    if n == 0                     // the return check: n == ? - each ? its own value, not always the same
        return 0                  //   the return value at that point
    return down(n - 1)            // the operation: n - 1, n + 1, n * 2, n / 2 ... - then round again
```

- **The initial value** - what is worked on; one or several
- **The return check** - `if n == ? then return ?`; a function may have several, each with its own values
- **The operation** - how the value changes each round: `+ - * / **`
- **The return value** - what comes back once a return check is met
- **The `?` values may be passed in** as parameters, not only written in the code - `down(n, stopAt)`

#### 2.2 One stack frame, reused

- **The new value replaces the initial value in the same frame** - a thousand rounds or a million use one frame
  (72 bytes for `down`), not one each (72 MB for a million)
- **`[safety] reuseRecursionFrame = true`** (the default): the compiler turns the recursion into a loop over one
  frame; false: a frame per call, as today
- **Each round:** the guard check, the return check, the operation, the new value into the frame - until a return
  check is met (the graph above)
- Scheme, Haskell, Erlang and Kotlin's `tailrec` do the same for a call made last; Fusion makes it the default
- **Open:** a call that is not the last thing - `return n + sum(n - 1)` adds after the inner call returns: for `+`
  and `*` the compiler can carry a running total (`sum(n, total)`) and still use one frame; a function calling itself
  twice (`fib(n - 1) + fib(n - 2)`, a tree's left and right) can't run in one frame - suggested: a frame per call
  there, and a note from the compiler saying why

#### 2.3 The guard check

The compiler checks that the operation moves the value toward the return check:

| Return check | Operation | Starts at | It ends? | Result |
|---|---|---|---|---|
| `n == 0` | `n - 1` | 5 | yes | compiles |
| `n == 0` | `n + 1` | 5 | never - moves away | compile error |
| `n == 1000` | `n - 1` | below 1000 | never - already past it | compile error |
| `n == 0` | `n - 2` | odd | never - jumps over 0 | compile error, suggesting `n <= 0` |
| `n == 0` | `n / 2` | any | yes - a whole number halves to 0 | compiles |
| `n == 1` | `n * 2` | 5 | never - moves away | compile error |
| any | any | known only when it runs (input, a file) | - | the same check once at the start, on the real value: an error at once, never stuck |

- **Open:** several values (`gcd(a, b)` calling `gcd(b, a % b)`) - the guard needs the one that shrinks each round
  (`b`); where the compiler can't tell which, the run-time check and the maximum guard it

#### 2.4 The maximum, sized in bytes

| `[safety] recursionBytes` | Rounds at most | For |
|---|---|---|
| 1 (the default) | 255 | most programs |
| 2 | 65,535 | |
| 4 | 4,294,967,295 | very large data - space astronomy's billions of pixels |
| 8 | 18,446,744,073,709,551,615 | |

- **It stretches to fit the initial value:** a recursion starting at 13,000 needs more than 255 rounds, so its limit
  is 2 bytes (65,535) for that call - a real recursion is never cut short, a stuck one still is
- **A project working on huge data** sets 4 or 8 bytes as its own default
- **`[safety] maxRecursion`** - a specific number below what the bytes hold; "max" (the default): the most they hold
- **Open:** the existing `[safety] maxCallDepth` (every call, not only recursion) - suggested: kept as it is, these
  for recursion only

#### 2.5 The trace from one frame

- One frame, so not 114,000 trace lines: one, with the round and the value -
  `at down (main.fusion:4) - round 500,123 of the recursion, n = -1`
- Mutual recursion (`isEven` / `isOdd`) folded the same way - one line for the cycle (gap G2)

#### 2.6 Later: the work split over threads

- A recursion over a range divided among threads - thread 1 takes 0-4,999, thread 2 5,000-9,999, ... - each in its
  own single frame, the results put together at the end; the `?` values (the start and end of each part) passed in
- Only where the rounds don't depend on each other (a sum, a count, a search) - with Task 42 (threads and services)

#### 2.7 More complex recursion - to check before it is built (the user, 2026-12-30)

One frame works when each round only needs the new value. Where a round needs more, the compiler must see it and
choose another way - never get it wrong silently. To work through, each with its own rows in the truth tables (L17.8):

| # | The case | Example | Why one frame isn't enough | The likely way |
|---|---|---|---|---|
| X1 | Other calls in the round, not only `+ - * /` | `return f(g(n) - 1)`, `return f(trim(s))` | `g` may fail, take time, or itself recurse - the guard check can't see where the value goes | one frame if `g` gives a plain value and the guard can still be checked at run time; else a frame per call |
| X2 | The initial value needed after the call | `return n * f(n - 1)`; `f(n - 1)` then `print(n)` | the frame's `n` would be overwritten before it is used | a running total for `+` / `*` (2.2); else the values kept on a stack in the heap (one call frame, the heap growing within `recursionBytes`) or a frame per call |
| X3 | Calls changing another object | `list.add(n)`, `tree.count += 1` inside the round | the changes must happen in the same order as the calls would make them - after the call (X2) they would come in reverse | in order before the call: one frame; after it: as X2; split over threads (L17.6): the object a `service` (Task 42) |
| X4 | Work on the GPU | a round handing pixels to a GPU kernel | a GPU runs many items at once, not one round after another - it is a different shape of work | not a recursion to rewrite: the data split into GPU work (L16.5), with the range split of L17.6 as its model |
| X5 | Two or more calls in a round (a tree) | `fib(n - 1) + fib(n - 2)`, a tree's left and right | the second call needs the first one's frame still there | a frame per call, or a heap stack of what is left to do (X2); a note says which |
| X6 | Recursion the compiler can't see | through a function value, a lambda, an interface's method, another module | it doesn't know it is a recursion | a frame per call, as today - the stack check and `maxCallDepth` still guard it |
| X7 | A round that opens or holds something | a file, a lock, a `try` / `finally` in the round | each round's must be closed or given back before the next starts | one frame if closed within the round; else a frame per call |

- **The rule for all of them:** one frame only where the compiler can prove each round needs nothing from the one
  before but the new value; otherwise the safe way, and a note saying why (`--expand` could show what it chose)

## 3. How a call uses the stack today

- **Every call takes a new slot (a stack frame)** on top of the stack: its parameters, its locals, where to go back
  to - 72 bytes for `int function down(int n)` (64 + the return address), more with more locals
- **The slot is given back when the call returns** - nothing left behind, nothing on the heap
- **No slot is reused, not even for a call that is the last thing done** (`return down(n - 1)`): Fusion's C checks
  the error and adds the trace line after every call that can fail, so GCC can't make it a jump - at `-O0` (as
  main.py builds) or `-O2`
- **Each function checks the stack as it starts** (`fusion_stack_low()`): when the stack is nearly full the call is a
  StackOverflowError instead of a crash
- **About 114,700 small calls fit in the default 8 MB** (`[build] stackSize`); about 65,500 when each call holds a
  string and a List; a loop uses one slot however long it runs

## 4. Truth table A - each kind of recursion

Default settings (8 MB stack, `maxCallDepth = "max"`). "Python" - the Python compiler (the main one); "Self-hosted" -
the Fusion-written compiler, built from 5ba7a81.

| # | Kind | Code (the shape) | Depth | Python | Self-hosted | Test |
|---|---|---|---|---|---|---|
| A1 | Direct, with an end | `if n == 0 return 0; return down(n - 1)` | 1,000 | runs - 0 | runs - 0 | direct_small |
| A2 | Direct, never ends | `return up(n + 1)` | endless | StackOverflowError at about 114,700: "up() went too deep - the stack is full (does it call itself without end?)", the trace "at up ... repeated 114686 more times", exit 1 | the same | no_base_case |
| A3 | The call last (a tail call) | `return down(n - 1)` | 1,000,000 | StackOverflowError at about 114,700 - the slot is not reused | the same | tail_million |
| A4 | The call inside a sum (not last) | `return n + sum(n - 1)` | 1,000 | runs - 500500 | runs - 500500 | not_tail_small |
| A5 | Mutual - two functions calling each other | `isEven` calls `isOdd` calls `isEven` | 1,000 | runs - true | runs - true | mutual_small |
| A6 | Mutual, too deep | the same | 10,000,000 | StackOverflowError; the trace 66 lines: isOdd / isEven turn about, then "... 114624 more" - not folded as one cycle (gap G2) | the same | mutual_deep |
| A7 | A method calling itself | `this.down(n - 1)` in a class | 1,000 | runs - 0 | not yet - classes come with list B (35.1) | method_on_a_class |
| A8 | In a thread (`go`) | `go run(1000)`, run recursing | 1,000 | runs - 0 | not yet - `go` with list B | in_a_thread_small |
| A9 | In a thread, never ends | `go run(0)`, run calling up() | endless | the thread's StackOverflowError (its own stack, the same 8 MB), main goes on ("main goes on" printed) and the error is thrown where main waits for the thread (D.396), exit 1 | not yet | in_a_thread_overflow |
| A10 | Calling itself while compiling (comptime) | - | - | none - a `const` is worked out from constants and arithmetic only, no calls (comptime levels 1-2, Task 62 - from the design, not run) | none | - |

## 5. Truth table B - the settings and the depth

| # | `[build] stackSize` | `[safety] maxCallDepth` | Depth | Python | Self-hosted | Test |
|---|---|---|---|---|---|---|
| B1 | 8MB (default) | max (default) | within the stack | runs | runs | direct_small |
| B2 | 8MB | max | past the stack (about 114,700) | StackOverflowError "went too deep - the stack is full" | the same | no_base_case |
| B3 | 8MB | 100 | 50 | runs | runs | max_call_depth_under |
| B4 | 8MB | 100 | 200 | StackOverflowError "down() went past [safety] maxCallDepth = 100 calls", "repeated 99 more times" | **runs - 0**: the self-hosted driver reads no settings yet (gap G3) | max_call_depth_over |
| B5 | 64MB | max | 500,000 | runs | **StackOverflowError** - its stack stays 8 MB (G3) | bigger_stack |
| B6 | 64MB | max | past 64 MB (about 917,000) | StackOverflowError | - | (to add) |
| B7 | any | a number | past the stack before the count | StackOverflowError - the stack is always checked, the count is a second guard | - | (to add) |

## 6. Truth table C - what is freed, what goes on

| # | What happens | Strings, Lists, objects made by the calls | The program after it | Test |
|---|---|---|---|---|
| C1 | Returns normally | each call's freed as it returns | goes on | direct_small |
| C2 | StackOverflowError, not caught | freed as the error passes back through each call (failure blocks); the program then stops, exit 1, the trace on stderr | stops | strings_per_call_overflow |
| C3 | StackOverflowError caught (`try ... catch StackOverflowError e`) | every one freed on the way back - 65,534 calls each holding a string and a List, the leak check clean (exit 0) | goes on: a new recursion afterwards runs, the stack is whole again | strings_caught_freed, caught_then_go_on |
| C4 | StackOverflowError in a thread | the thread's freed as it unwinds | main goes on until it waits for the thread, then gets the error | in_a_thread_overflow |
| C5 | maxCallDepth passed | freed as C2 / C3 - the same error kind | as C2 / C3 | max_call_depth_over |

## 7. Gaps found

| # | Gap | Where it goes |
|---|---|---|
| G1 | **No warning for a function that can never stop** - `int function up(int n) { return up(n + 1) }` compiles without a word; every path calls itself, none returns | the guard check (2.3, L17.2) |
| G2 | **Mutual recursion's trace isn't folded:** isOdd / isEven turn about for 64 lines, then "... 114624 more" - a cycle of 2 or more could be one line ("isEven -> isOdd repeated 57,000 times") | the trace from one frame (2.5, L17.5) |
| G3 | **The self-hosted compiler reads no settings yet** - `maxCallDepth` and `stackSize` are ignored there (B4, B5) | list B (35.1) - its driver reads settings.toml |
| G4 | **No slot reuse for a tail call** (A3) - by design today | one stack frame (2.2, L17.1) - the default once built |
| G5 | The self-hosted compiler has no `try`, `go` or classes yet (A7-A9, C3, C4) | list B (35.1) |

The test programs: one per row, run by a script kept with the session's work (tests/test_recursion.py to be written
from this table with the settings to come).
