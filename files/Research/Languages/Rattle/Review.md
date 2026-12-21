# Review - Rattle, Anthropic's verified systems language (2026-12-20)

Source: <https://github.com/anthropics/rattle> - released 2026-12-17 as one commit ("Initial release"), Apache-2.0,
Copyright 2026 Anthropic PBC. A research preview: "not maintained and not accepting contributions", "not security
audited". Read from the repository itself (its README, `rattle/README.md`, `rattle/docs/GUIDE.md`,
`rattle/docs/THREAT_MODEL.md`, `antt/README.md`, `x86-model/README.md`, `rattle/tests/dialect/README.md`, the `exprc`
example, `skills/rattle/SKILL.md`); nothing of it was run - it needs x86-64 Linux, 32 GiB and a 4-6 hour build.
A copy to review again later: `C:\Programming Projects\rattle` (research only - CLAUDE.md "Where things are").
Written by Claude, which Anthropic also makes - weigh it as you would any review (CLAUDE.md Rule 3c).

**Contents**
- [1. What it is](#1-what-it-is)
- [2. How it works](#2-how-it-works)
- [3. Its strengths](#3-its-strengths)
- [4. Its limits](#4-its-limits)
- [5. Rattle against Fusion](#5-rattle-against-fusion)
- [6. What Fusion can take](#6-what-fusion-can-take)
- [7. What Fusion should not take](#7-what-fusion-should-not-take)
- [8. Verdict](#8-verdict)

---

#### 1. What it is
- A Rust-like language whose programs can be **proved correct** - down to the bytes of the executable running on an
  x86 processor, not only the source
- Three goals: correctness (memory safety by default, full proofs where wanted), fast compiling (10x Rust's debug
  builds, under 100 ms from an edit to a binary when incremental), fast programs (a verified, self-hosted O3 backend
  said to be competitive with LLVM O3)
- Its stated reason: when AI models write most code, formal verification is how that code can be trusted - and
  smarter models can write the proofs for larger programs
- Three projects in one repository (about 59,000 files):
  - **Rattle** - the language: compiler (about 4,900 `.rt` files, written in Rattle), standard library, logic, examples
  - **AnTT** - a new proof assistant (cubical type theory, like Agda) in which contracts and proofs are written;
    it checked a translation of nearly all of Lean's Mathlib (230,000 theorems) and a proof of the Generalized
    Riemann Hypothesis (not yet peer reviewed)
  - **x86-model** - a formal model of x86 processors and Linux processes, in Lean and AnTT; Linux boots on it, and
    GCC, Python, Java, nginx and Doom run on it
- Demos: a verified compiler for a small expression language; a verified zlib about 1.5x as fast as libdeflate; a
  verified ray tracer, proved from the physics down to floating point, SIMD and threads

#### 2. How it works
- **Contracts** on each function: `requires { P }` (every caller must prove P - never checked while running),
  `ensures { Q }` (true when it returns); marks `#[never_panics]`, `#[total]` (never panics, always ends),
  `#[unconfined]` (may do any IO). A function with no contract still has no undefined behaviour
- Contracts are written in **AnTT**, not in Rattle: a `Vec` is a list, a `u8` a natural number; `x.old` / `x.new` for
  a value before and after a `&mut` borrow. A function a contract needs gets a **twin** written again in AnTT (the
  authors call that duplication "a little ugly")
- **Proofs**: the compiler turns each function into goals, proves the routine ones itself (from the borrow checker),
  and prints the rest with what is known there; the developer answers them in AnTT, or a tactic (`grind_qf`, `auto`)
  does. Loops need an invariant, termination a decreasing measure
- **Operators need proofs**, not run-time checks: `a + b` must be proved not to overflow, `a[i]` in bounds, `a / b` not
  by zero, float arithmetic not NaN - `wrapping_add` and `MaybeNan<f64>` when that is wanted
- **Types are linear by default** - a value must be used exactly once; `#[derive(Drop)]` makes it droppable (as Rust's
  types are); `Copy` for plain values
- **Panics abort** - no unwinding, no destructors run; a stack overflow kills the process
- **Generics**: one compiled copy with sizes passed while running (as Swift), or one per type (as Rust) - only an
  optimisation; verified once for every type
- **Threads**: a plain `Mutex` may deadlock; `Mutex<T, Leveled>` gives each lock a level, and the proof that locks are
  taken from high to low and all released rules deadlocks out
- **The Rust dialect** (`#![dialect(Rust)]` or a `.rs` file): overflow and bad indexes panic, floats may be NaN,
  types drop - ordinary Rust code proved memory-safe with no contracts written. A dialect is a record of settings,
  as an edition is; the passes see only the settings
- **Pipeline**: source -> MIR (an intermediate form with fully defined semantics - the proofs are about it) ->
  verified backends -> an x86-64 Linux executable; each backend proves it keeps the program's meaning. The front end
  (source -> MIR) is trusted, not proved
- **Self-hosting**: built from AnTT (which runs a small Rattle compiler written in AnTT), then the compiler rebuilds
  itself four times - the last two O3 builds must match byte for byte
- **A threat model** - what a verified build guarantees, what is trusted, the known holes, how it was tested (fuzzing,
  an independent compiler, AI agents attacking it)
- **AI skills** - two skills (Rattle, AnTT) in the Agent Skills format, so a model learns to write and prove it

#### 3. Its strengths
- Correctness carried to the executable, not stopping at the source - the deepest guarantee of any systems language
  so far, and stated honestly with its assumptions
- Proved code that is fast: verified zlib faster than the fastest unverified one; unchecked indexing where a proof
  shows it in bounds - a proof removes the run-time check instead of adding one
- An easy start: plain Rust in the dialect gets memory-safety proofs with nothing written
- Deadlock freedom by lock levels, proved
- A remarkably frank threat model: known holes and front-end miscompiles listed
- Built for AI from the start: skills, predictable proof solvers, goals printed with the text to paste

#### 4. Its limits
- A research preview, unmaintained, no contributions; not for production (its own words)
- x86-64 Linux only (no glibc, AVX2); the toolchain needs 32 GiB and 4-6 hours to build, and Bazel; no package manager
- Contracts in a second language (AnTT) - every function a contract mentions written twice; contracts hard to read
  for anyone not trained in type theory (its open question: "contract legibility")
- The front end is trusted and known to miscompile some programs silently - the proof then covers the wrong program
- No checks while running: an unproved build (`--unproved`) guarantees nothing, "even safe code can corrupt memory"
- Out of stack or heap still aborts, and nothing yet proves it can't; nothing about timing or side channels
- A foreign (C) function's contract is an axiom - one false one voids everything
- An incomplete language and library: no `union`, `static mut`, procedural macros, build scripts; few functional
  contracts in the library yet

#### 5. Rattle against Fusion

| Subject | Rattle | Fusion |
|---|---|---|
| Aim | proved correct programs, for code AI writes | simple to read and use, fast as C, safe by default; settings per project |
| Ownership | Rust's: one owner, `&` / `&mut`, Polonius borrow checker | ownership first (OWNERSHIP), moves and borrows, `shared` (Task 48) |
| Types going out of scope | linear by default, `Drop` opted into | dropped and freed automatically |
| Overflow, bad index | a proof that it can't happen; the Rust dialect panics | a catchable error (D.038, OverflowError); `[numbers] overflowWrap` |
| Errors | panics abort, no unwinding; `Result` | try / catch / finally, an error tree (FUN.015), undo (D.120) |
| Contracts | `requires` / `ensures` in AnTT, proved, never checked while running | `requires` / `ensures` / `invariant` planned (D.320) - in Fusion itself, proved where it can be, else checked while building, left out of a release |
| Concurrency | threads, `Mutex` with levels, `async` | services first, locks off by default (D.125), no deadlocks by rules (GOL.004) |
| Generics | one copy or one per type, verified once | generics with conditions (TYP.007, partly built) |
| Dialects / settings | a dialect = a record of settings, per module | features as settings (`settings.toml`), Precepts per language (SET.025) |
| Backend | its own, verified, x86-64 only | C through GCC - every platform GCC has; an IR later (Task 40) |
| Self-hosting | from AnTT, four rebuilds, the last two byte for byte | the Python compiler first, Fusion-written next (Task 35) |
| Hardware | a formal x86 model | HIDL describes hardware (Task 41, R20) |
| For AI | two Agent Skills | a Fusion skill per task (Task 74, NN.S) |

The two share a surprising amount of thinking - ownership, contracts with the same two words, settings that change the
language per module, a skill that teaches an AI - but aim differently: Rattle proves, Fusion makes simple and checks.

#### 6. What Fusion can take
Ideas only - each settled when its task is built (D.161); scheduled in FEATURES R21.
- **Contracts (D.320, L5.11)** - Rattle's marks are a good model for Fusion's: `total` / `neverFails` on a function as
  a short contract; `old` / `new` for a value a function changes; a contract that lets the compiler remove a check
  when it is proved (an index in bounds - no check needed). Keep Fusion's contracts in Fusion - Rattle's own open
  question ("contract legibility") is the cost of a second language - R21.1
- **Deadlock freedom by lock levels** - where `[concurrency] locks = true` (D.125), each lock given a level and the
  compiler checking the order: a rule, not a hope (GOL.004, Task 42) - R21.2
- **A dialect is a record of settings** - the same design as Fusion's settings and Precepts (SET.025, D.321): the
  passes read only the settings, never the dialect's name - a confirmation, and a pattern for Task 54 - R21.3
- **A threat model document** - what Fusion guarantees, what it trusts (GCC, the C run-time), its known holes - the
  security report of R13.6 - R21.4
- **A byte-for-byte self-build** - the Fusion-written compiler builds itself twice and the two must match (Task 35) -
  R21.5
- **A formal processor model** - for R20.6 / 41.13: the x86 model shows what describing a processor fully takes
  (decoder, encoder, each instruction, memory order); HIDL's description of a custom chip could follow its shape -
  R21.6
- **Linear values as an option** - a type that must be used exactly once (a file to close, a transaction to commit)
  - a `must use` mark, not the default - with Task 48 / D.120 - R21.7
- **Named implementations** - a type sorted two ways (`impl Ord for Point as ByX`) - compare with Fusion's
  interfaces - R21.8
- **Prove instead of check** - in a release build, a check the compiler proves can't fail is left out; Fusion's
  checks stay where it can't - R21.1

#### 7. What Fusion should not take
- Proofs as a requirement - Fusion's aim is a simple language first (FutureFeaturesCaution.md); proofs at most an
  advanced, optional layer
- A second language for contracts - the twin duplication Rattle itself calls ugly
- Panics that abort with no clean-up - Fusion undoes and lets the caller handle (D.120)
- Bazel, a 32 GiB build, one platform - Fusion builds in a minute with GCC everywhere
- Linear types by default - unfamiliar to most developers (familiar defaults)

#### 8. Verdict
An impressive research release - the first language to carry proofs from source to the processor, with a frank
account of its own holes. Not a rival to Fusion: it is for code where a proof is worth hours of work (crypto,
compression, kernels), Fusion for code that should be easy to write and read. Its most useful lessons for Fusion are
deadlock freedom by lock levels, contracts that let the compiler remove checks, and the confirmation that a
language's variants are best a record of settings. Worth watching - and the x86 model is worth reading when HIDL
reaches custom processors.

#### 9. The video "Rattle vs Rust" - the user's two notes (2026-12-21)

The video, its summary and transcript: [Rattle_vs_Rust.md](Rattle_vs_Rust.md). It adds nothing new about Rattle
itself (sections 1-4 hold); two notes of the user's are answered here.

**Note 1 - "the contract sounds interesting, but to me the function signature is the contract."**
- Fusion already says so: D.016 - the called function's signature is the contract; a caller (and a library) counts
  on the signature only, never the body
- What a signature says today: each parameter's and the result's type, `readonly`, `exact` (D.360), null or not, a
  unit (`double<Units.Distance<m>>`), `T, Error` for a failure
- What it can't say yet: a relation between values - "index is smaller than items.length()". Rattle writes that as
  `requires` above the function; Fusion has the same planned (D.320, L5.11, R21.1): proved while compiling where it
  can be, else checked while running in a debug build, left out of a release
- The two views meet if the condition is written in the signature itself - a parameter's type that carries its
  range, so the signature stays the whole contract. A sketch only, for when L5.11 is built (D.161):
```fusion
T function at(List<T> items, int index requires index < items.length())   // the condition on the parameter
int function percent(int value in 0...100)                                // a range in the signature
```

**Note 2 - "how does Fusion handle index loops? how is the size calculated when we do somearray.len() in a loop?"**
Checked in the generated C (2026-12-21) for this program:
```fusion
List<int> scores = [7, 8, 9]
for i in 0...scores.length() - 1        // an index loop
    total = total + scores[i]
for s in scores                         // a for-each loop
    total = total + s
```
- **The size is never counted.** A List, an array and a string each keep their length in their own struct (`len`),
  so `length()` / `len()` reads one number - no walk to a terminator, as in C (R9.8)
- **The end is worked out once.** `0...scores.length() - 1` reads the length one time, before the loop starts
  (`int fusion_end_1 = len - 1`), not on every turn - the same for `range(a, b)` and a step
- **Every index is checked, every time.** `scores[i]` checks `0 <= i < len` on each access; outside, an IndexError
  with the place: "index 3 is outside the array (length 3)" - a `catch IndexError` handles it. Bounds checks can't be
  turned off, even in unsafe code (COL.001, COL.010)
- **A for-each loop needs no index check** - it reads the elements directly; instead it checks the List wasn't
  changed while the loop went over it (a ModifiedWhileLoopingError)
- **The off-by-one in the video happens in Fusion too** - `...` includes its end, so `for i in 0...scores.length()`
  (without `- 1`) reads one past the end; Fusion stops it while running, as Rust does - a test of that input finds
  it, a user may meet it first
- So today Fusion is where Rust is: safe, but the bug is found while running. Rattle's step is to find it while
  compiling and then drop the check. Two things Fusion could do without proofs written by hand:
  - **A loop whose end is the length, `...`, and an index of the same List** (`for i in 0...xs.length()` reading
    `xs[i]`) - always one past the end: a compile error naming the fix (`- 1`, `..<`, or `for x in xs`)
  - **An index the compiler knows is in range** - `i` from `0...xs.length() - 1`, the List not changed in the loop -
    needs no check: the check left out, faster, the same safety (the step towards contracts, R21.1)

The rest of the video: the zlib speed (1.9x zlib-rs) is Anthropic's own preliminary benchmark, not checked by anyone
else; compile time and memory have no numbers; the proofs cost 2.5 to 9 lines per line of code - why Fusion keeps
proof optional and the checks automatic (section 7).
