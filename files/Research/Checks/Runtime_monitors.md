# Checks at compile time and at run time - prove or check (R28, 2026-12-30)

Written for the user's question (2026-12-30): what is the difference between checking a value at compile time and at
run time, and where a value can't be checked while compiling, can a helper or monitor watch where it goes while the
program runs - for recursion (files/Recursion.md, L17) and for Fusion's other checks. Planned as FEATURES L18; the
user's decisions: the flight recorder on in debug builds only; filed as this research and L18 (D.415).

## Contents
- [1. Compile time and run time](#1-compile-time-and-run-time)
- [2. How others do it](#2-how-others-do-it)
- [3. The design - prove or check](#3-the-design---prove-or-check)
- [4. Truth table - what each check becomes](#4-truth-table---what-each-check-becomes)
- [5. Where it is used](#5-where-it-is-used)
- [6. Settings](#6-settings)

## 1. Compile time and run time

| | Compile time | Run time |
|---|---|---|
| When | while compiling - before anything runs | while the program runs |
| What it knows | the code, the types, constants (`down(5)`), ranges it can prove (`if n < 0 return` - after it `n >= 0`) | every real value - input, files, the network, the clock |
| What it can't know | a value from outside (`down(readInt())`), anything that depends on data | nothing unknown - but only the values that happen this time |
| Its cost | none for the running program | a compare or two at each check |
| Its answer | an error before anything runs | an error the moment it goes wrong, naming where |

Fusion already checks at run time where compiling can't decide: arithmetic past its type (OverflowError), an index
past an array (bounds), null, the stack (`fusion_stack_low` - StackOverflowError), `[safety] maxCallDepth`, a string's
`maxLength`, `loopLimit`.

## 2. How others do it

| Language / tool | What it does |
|---|---|
| Ada / SPARK | SPARK proves the absence of run-time errors where it can; a check it can't prove stays a run-time check in Ada |
| Rust (with LLVM) | every index checked; the optimiser removes a bounds check it can prove never fails |
| Dafny, Frama-C | prove the program's conditions while compiling - code that can't be proven doesn't pass |
| AddressSanitizer, UBSan (Clang, GCC) | run-time checks put in for testing builds - memory errors, undefined behaviour - left out of releases |
| JDK Flight Recorder (Java) | a recorder of the program's events, cheap enough to keep running; read after a problem |
| rr (Linux) | records a run so it can be replayed exactly, backwards too - for debugging |
| An aircraft's flight recorder | keeps the last hours of data, read only after something went wrong |

What it shows:
- **Prove what can be proven, check the rest** (Ada / SPARK, Rust) is the way that is both safe and fast: the checks
  that remain are only where they are needed
- **A record of the last values** (a flight recorder) answers "how did it get here?" - the question an error message
  alone can't

## 3. The design - prove or check

#### 3.1 Every check has one of three answers while compiling

- **Proven** - it can never fail: nothing is put into the program, no cost
- **Disproven** - it always fails: a compile error, naming the check and the values
- **Unknown** - it depends on values only known when the program runs: a run-time check is put in at exactly that place

#### 3.2 A progress monitor - where a value goes

For a recursion (L17.2) or a loop whose end depends on a value known only when it runs: each round the monitor works
out the distance to the end (for `n == 0`, `|n|`) - it must shrink. When it grows, or stays the same, the program
stops at once with the value's path, instead of running until the stack or the limit is reached:

```text
down() isn't heading for n == 0 - n went 5, 6, 7 (main.fusion:4, round 3)
```

- One compare a round; the values in the message come from the flight recorder (3.3) in a debug build - in a
  release build only the last two (now and before)

#### 3.3 The flight recorder - debug builds only (the user, 2026-12-30)

- The last values of each checked variable kept in a small ring buffer (8 by default) - overwritten in turn, never
  growing
- When any check fails, the error shows them: where the value went, not only where it ended
- **On in debug builds only** (`[build] mode = "debug"`, the default while developing); never in a release build - no
  cost there (D.406: nothing added to a program unasked)

#### 3.4 A report of the checks

- `python main.py app.fusion --checks` - each check, where it is, and its answer: proven / disproven / left to run
  time; like `--expand`
- A developer can make code faster from it: a guard written (`if n < 0 return`) turns a run-time check into a
  proven one

#### 3.5 The Dev Admin

- The monitors' stops and the flight recorder's values shown in its log view, beside the memory trail it already
  keeps (files/spec/171-DevAdmin.md)

#### 3.6 Later

- A helper a developer writes, `watch(x)` - the flight recorder for any variable they choose; a new built-in, so after
  the feature freeze (D.392)

## 4. Truth table - what each check becomes

| # | Answer while compiling | `[build] mode` | `runtimeChecks` | In the program | When it fails |
|---|---|---|---|---|---|
| T1 | proven | any | auto | nothing - no cost | - (it can't) |
| T2 | proven | any | all | the check (for testing that the proof was right) | an error - a bug in the compiler's proof |
| T3 | disproven | any | any | - | a compile error |
| T4 | unknown | debug | auto | the check, and the flight recorder for its values | an error with the last values (8 by default) |
| T5 | unknown | release | auto | the check only | an error with the value now (and the one before, for a monitor) |
| T6 | unknown | any | none | nothing - only with `[safety] mode = "unsafe"`; otherwise an error in settings.toml | - (undefined - the developer's choice) |
| T7 | unknown, a recursion or loop | debug | auto | a progress monitor, the flight recorder | "isn't heading for n == 0 - n went 5, 6, 7" |
| T8 | unknown, a recursion or loop | release | auto | a progress monitor | "isn't heading for n == 0 - n went 6, 7" |

## 5. Where it is used

| Check | Proven while compiling when | At run time otherwise |
|---|---|---|
| A recursion ends (L17.2) | its start value and operation are known | the progress monitor |
| A loop ends (`loopLimit`) | its end is fixed and the counter moves toward it | the progress monitor, not only a count |
| An array index | `for i in range(0, a.length)` | the bounds check (today) |
| Null | `if x is not null` before the use | the null check (today) |
| Arithmetic past its type | constants, or small ranges proven | checked arithmetic (today) |
| Dividing by zero | the divisor a constant other than 0 | the check (today) |
| Contracts - `requires` / `ensures` (FUN.018) | proven from the caller's values | checked at the call |
| Units, a string's `maxLength` | constants | the check (today) |

## 6. Settings

In `[diagnostics]` (files/fusionSettings.xml - designed, L18):

| Setting | Default | Values |
|---|---|---|
| `runtimeChecks` | "auto" | auto: a check wherever not proven; all: every check, proven too (testing); none: only with `[safety] mode = "unsafe"` |
| `flightRecorder` | 8 | how many last values each checked variable keeps - debug builds only (a release build none, whatever is set); 0: off |
| `checkReport` | false | true: the `--checks` report written with every build |

Sources: [SPARK (AdaCore)](https://learn.adacore.com/courses/intro-to-spark/index.html),
[Rust bounds checks](https://doc.rust-lang.org/book/ch08-01-vectors.html),
[Dafny](https://dafny.org/), [AddressSanitizer](https://clang.llvm.org/docs/AddressSanitizer.html),
[JDK Flight Recorder (JEP 328)](https://openjdk.org/jeps/328),
[rr](https://rr-project.org/)
