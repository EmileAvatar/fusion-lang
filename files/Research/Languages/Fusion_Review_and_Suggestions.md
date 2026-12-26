# Fusion - Review and Suggestions

**Reviewer:** Claude Opus 5.6 (model ID `claude-opus-5-6`), in a chat with the user
**Date:** 2026-12-25
**Reviewed at commit:** `8cce98d`
**Suggested place in the repo:** `files/Research/Languages/Fusion_Review_and_Suggestions.md`

**Status: input, not decisions** (CLAUDE.md Rule 3c). Nothing here is approved.

Contents:

- [1. For Claude Code - how to use this file](#1-for-claude-code---how-to-use-this-file)
- [2. What the user is building](#2-what-the-user-is-building)
- [3. The tickbox idea - four kinds of option](#3-the-tickbox-idea---four-kinds-of-option)
- [4. The best idea from each language](#4-the-best-idea-from-each-language)
- [5. Memory - ownership first, GC and manual as options](#5-memory---ownership-first-gc-and-manual-as-options)
- [6. DSLs](#6-dsls)
- [7. Toolchain](#7-toolchain)
- [8. Corrections to existing documents](#8-corrections-to-existing-documents)
- [9. Questions for the user](#9-questions-for-the-user)
- [10. Suggested order of work](#10-suggested-order-of-work)
- [11. Limits of this review](#11-limits-of-this-review)

---

## 1. For Claude Code - how to use this file

Description: This review saw only part of the project, so check each point before acting on it.

* **Do not implement from this file.** Plan first and get the user's approval (Rule 1).
* **Check `Decisions.md` first.** Where a suggestion goes against an ACTIVE decision, tell the user. Two are known:
    * Q.241 changes D.100.
    * Q.244 adds to D.332 (importing a DSL).
* **Section 9 is ready for `OpenQuestions.md`.** The numbers start at Q.241, the next free number on 2026-12-25.
  Renumber them if that has moved.
* **Section 8 is the quickest win.** It is mostly document fixes.
* **Task 72.16 stays the active task.** Nothing here should interrupt it.

---

## 2. What the user is building

Description: The goal in the user's own terms, so later work can be measured against it.

* **One language, assembled per project:** take the good ideas from each language and offer them as options a
  project ticks, instead of switching languages.
* **Safe by default:** ownership comes first. GC and manual memory are still supported for projects that need them.
* **DSLs, for two reasons:**
    * **Independence:** developers add their own syntactic sugar without asking the language's developers for it.
    * **Shared meaning:** a problem is written in the words of its domain, so what the developer reads matches what
      the customer or the specialist means.
* **Pain points as the source:** `files/Programming Languages Pain points.md` and
  `files/Research/Ecosystem/Tooling_review.md` show what to take and what to avoid.

**Suggested one-line pitch:** Fusion lets a project choose its rules, and lets a developer choose its words.

---

## 3. The tickbox idea - four kinds of option

Description: The pain points document already names the main danger, "the dialect trap": a library written under one
set of settings may not work under another. Sorting every option into one of four kinds avoids most of it.

| Kind | What it does | Safe to tick for a whole project? | Examples |
|---|---|---|---|
| **1. Restriction** | Forbids something | Yes | `strictTypes`, `exceptions = false`, `minNameLength` |
| **2. Strategy** | Changes how code runs, not its result | Yes | GC threads, FSMA stacks, `[backend] target`, string pooling |
| **3. Vocabulary** | Adds words | Yes, per file through `import dsl` | `notation`, builder blocks |
| **4. Meaning** | Changes what the same code does | **No** - fix it per module | `[conditions] numbers`, `overflowWrap`, `[memory] copy`, `[arrays] order` |

* **Why kind 4 matters:** with `numbers = "positive"`, `if -1` is false. With `"nonzero"` it is true. The same library
  line gives two results in two projects.
* **Suggested rule:** each module is compiled under its own kind 4 settings, wherever it is imported. The project's
  settings apply to the project's own code. See Q.242.
* **Kinds 1 and 2 stay with the project,** which matches the plan in `FutureFeaturesCaution.md` section 3: a library
  records what it needs, and the project supplies the strategy.
    * A restriction applied to a library should give a clear compile error, never a silent change.
* **Suggested bookkeeping:** add a `kind` field to every setting in `files/fusionSettings.xml`, so each new setting
  has to be classified when it is added.
* **Precepts:** test the named bundles (Task 54) rather than every combination of single settings. No project can test
  every combination.

---

## 4. The best idea from each language

Description: What to take, what to leave behind, and what kind of option it becomes. "Fixed" means always on, with
no tickbox.

| Language | Take | Leave behind | In Fusion | Kind | Status |
|---|---|---|---|---|---|
| **Rust** | Ownership, moves, borrows | Lifetime annotations | `[memory] ownership` | Kind 4 across modules | Built |
| **Java / C#** | GC for tangled object graphs | GC as the only choice | GC as a strategy | 2, with a capability | Design |
| **C** | Full control of memory and devices | Unsafe by default | `unsafe`, `free`, `deallocate` | 1 - can be forbidden | Design |
| **Zig** | Visible cost, compile-time work | Memory safety left to you | Constants worked out while compiling | Fixed | Built in part |
| **Goose** | Freeing a whole region at once | Awkward long-lived data | FSMA | 2 | Research |
| **Erlang** | One owner of shared state, supervisors | Unfamiliar syntax | `service` | Fixed | Design - supervisors not designed |
| **Go** | Simple concurrency, one tool | Threads nobody waits for | `go`, `console` | Fixed | Design |
| **Kotlin / Swift** | Null safety | - | `?.`, `??`, strict null checks | 1 | Built |
| **Ada** | Project-wide restrictions, contracts | Long-winded code | `[restrictions]`, contracts | 1 | Planned |
| **COBOL** | Exact decimals, readable by business | Very wordy code | `money`, `decimal`, DSLs | Fixed, and 3 | Built |
| **Python** | Readable code, scripts that just run | Type errors found late | Indentation style, `run` | Fixed | Built |
| **F#** | Units of measure | - | `double<Units.Distance>` | Fixed | Built, toy units |
| **Lisp / Ruby** | Developers extend the language | Hidden magic, late errors | `notation`, builder blocks | 3 | Built |
| **SQL** | Say what you want, not how | Text built by hand (injection) | Checked text (72.4) | 3 | Planned |

* **A suggested test for each new idea.** Take it only when all four answers are yes:
    1. Does it remove a pain point listed in the document?
    2. Can it be sorted into one of the four kinds?
    3. Can a library that uses it still be imported by a project that does not?
    4. Is it impossible to do well with a notation or a library?
* **Question 4 is the useful one.** The DSL system means many sugar requests never need to reach the core language.

---

## 5. Memory - ownership first, GC and manual as options

Description: `Object_Lifetime.md` already allows all three strategies in one program (D.013). What I did not find is a
table of what happens where they meet. That is where most of the bugs would be.

#### Suggested truth table: who may hold what

| Holder | Holds an owned object | Holds a GC object | Holds a manual object |
|---|---|---|---|
| **Owned** | As today | Allowed - the holder is a GC root while it lives | Allowed - the holder becomes its owner (D.134) |
| **GC** | Allowed, freed late - an error for files, sockets and locks | Allowed, circles included | Error outside `unsafe` |
| **Manual** | Moved in; `deallocate` frees it too | Allowed only if registered as a root | `unsafe` only |

* **Why files are an error in a GC object:** the collector decides when it runs, so a file could stay open for a long
  time. This protects the planned `autoClose` rule.
* **Between threads:** none of this changes the service rule. Shared state still has one writer.
* **In a library's signature:** `gc` and `unsafe` belong in the capability signatures (39.1), so a project with no GC
  finds out at compile time.

#### Suggested order

1. **`Weak<T>` (38.3) first.** Circles of objects are the main leak ownership leaves open, and `Weak<T>` closes many of
   them for far less work than a GC.
2. **`unsafe` with `deallocate` and `free`.** `extern "C"` needs it too.
3. **GC last.** It affects every other part, FSMA included (rule A10).

---

## 6. DSLs

Description: The most complete of Fusion's distinctive ideas, and the README's six main features leave it out.

#### What works well

* Every notation becomes ordinary Fusion and is checked as such.
* Short forms reach only the files that import them.
* `--expand` shows what each notation became.
* Fusion's own `'x':'y'` pairs are written as a notation, which proves the mechanism.

#### Suggested README text

> **Your own words.** Need a short form Fusion does not have? Add it yourself, without waiting for the language's
> developers. A DSL package gives your project the words of its domain, so an accountant, an engineer or a game
> designer can recognise their own rules in the code. Underneath, it is ordinary Fusion, checked like any other.

```fusion
notation {percent}% over {over} : Discount(percent, over)

Discount loyal = 10% over 1000m
```

#### Suggested changes

* **S1. Make decision tables readable to the customer.** A row is written `when func(Order o) : ...` today. An
  accountant would read `when total > 100m` more easily. See Q.243.
* **S2. Plan for word clashes.** A pattern word that is also a name in the file is a compile error, so a package that
  adds a word can break a working project. See Q.244.
    * Also state in the versioning rules that adding a pattern word is a breaking change (a new MAJOR version).
* **S3. Recommend enums for state machines.** With `StateMachine<DoorState, DoorEvent>` a typo is a compile error.
  With strings it is found only while running. Show strings as the quick form and enums as the normal one.
* **S4. Add a reading test.** For each example DSL, show it to someone from that domain who does not program and ask
  what it does. That tests the real goal, which no compiler check can.
* **S5. Warn against overuse in the tutorial.** A notation that only saves typing makes code harder for the next
  developer. Suggested guideline: add one when it matches words the domain already uses.

#### A showcase that suits the user

A small factory game would use most of Fusion's own ideas together:

```fusion
import dsl com.emile.Factory

craft 2 "gear" from 4 "iron"
craft 1 "engine" from 3 "gear", 2 "pipe"
```

* Recipes use a notation, machines use `Fusion.StateMachine`, and item stores later become services.
* The package and its notations are invented for this example. They have not been compiled.

---

## 7. Toolchain

Description: `Tooling_review.md` is sound. Its best points are that no code runs while building a package, that
packages declare what they may touch, and that a lock file with hashes is always written.

* **T1. Bring `extern "C"` forward.** The video's lesson is that people pick the language that already has the parts.
  Fusion compiles to C, so calling C libraries is its shortest route to thousands of parts. The pain points document
  calls it the feature that opens the most doors.
* **T2. Keep the first console small.** `new`, `run`, `build`, `test` and `check` can wrap what `main.py` and
  `check.py` do now. Packages come later.
* **T3. Wait with swappable parts (R22.1).** Define an interface when a second implementation exists. This is the
  reasoning already used to defer the IR layer.
* **T4. State a minimum GCC version.** See section 8, C6.

---

## 8. Corrections to existing documents

Description: Places where a document is wrong, out of date or promises too much.

| # | Where | Problem | Suggested fix |
|---|---|---|---|
| C1 | `README.md`, Feature 5 | Two `go withdraw(...)` threads start, then the balance prints as 200. Nothing waits for them, so 1000 is possible | Show the wait, once Q.245 is answered |
| C2 | `README.md`, Feature 5 | "No race conditions" - a check and a change sent as two requests can still race | Say "no data races", and explain that `run` joins steps |
| C3 | `README.md`, Feature 3 | Leaking is called a compile error. `Object_Lifetime.md` (O3, O4) says circles leak, with a warning | Say circles are warned about until `Weak<T>` exists |
| C4 | `files/Service.md`, group rule 7 | Still says a change is undone "by its opposite". D.261 replaced that, and the same file says so further down | Rewrite rule 7 to match D.261 |
| C5 | `README.md`, section 2 | Services and FSMA sit beside working features | Tag each feature Built, Designed or Research |
| C6 | `README.md`, Requirements | Only "GCC" is asked for. `int256` uses `_BitInt(256)`, which GCC 13 on x86-64 rejects | State a tested minimum version, or add `int256` only to programs that use it |
| C7 | `files/Service.md` | `max_unit_warn`, `worker_thread_type` and `file_lock` beside `maxUnitWarn`, `workerThreadType` and `fileLock` | Use the camelCase names throughout |
| C8 | `README.md` | DSLs are missing from the features | Add the text in section 6 |

* **On C6:** on Ubuntu 24.04 with GCC 13.3, `check.py` gave 1771 failed, 216 errors and 2966 passed. The compile errors
  I looked at came from `int256`. I did not check every failure or test a newer GCC.
* **One default to reconsider:** `[safety] loopLimit` is 1,000,000. A game loop that ends only by `break` would stop
  after about 4.6 hours at 60 frames a second. `0` turns the limit off, so a game Precept should set it, and the error
  message should name the setting.

---

## 9. Questions for the user

Description: In the format of `OpenQuestions.md`. The syntax in the options is a proposal, not existing Fusion.

#### Q.241 Should a public function say that it keeps a parameter? (Task 48, D.100, D.016)

Today the compiler works it out from the body (D.100). Changing a body can then break callers, although the signature
stayed the same. D.016 says the signature is the contract and "a body may change".

```fusion
// A: as today - worked out from the body, shown by --interface
public void function park(Car c)

// B: public functions say it; private ones are still worked out
public void function park(takes Car c)

// C: every function says it
```

**Suggested:** B. Small programs stay simple, and libraries get a stable contract.

#### Q.242 Which settings apply inside an imported library? (Tasks 39, 54)

```toml
# the project                      # the library was written for
[conditions]                       [conditions]
numbers = "nonzero"                numbers = "positive"
```

* **A:** the library keeps its own meaning settings (kind 4); the project's restrictions and strategies still apply
* **B:** the project's settings win everywhere
* **C:** a difference is a compile error

**Suggested:** A. A library's tested behaviour never changes because of who imports it.

#### Q.243 May a decision table's rows use the field names directly? (Task 72)

```fusion
// A: as today
table "Shipping" {
    when func(Order o) : o.total > 100m give 50m
    otherwise give 300m
}

// B: the table names its type, and rows use its fields, as builder blocks use an object's names
table "Shipping" for Order {
    when total > 100m give 50m
    otherwise give 300m
}
```

**Suggested:** B, with A kept for complicated rows.

#### Q.244 What if a DSL's word is already a name in the file? (Task 72, D.332)

```fusion
// A: as today - a compile error naming both

// B: still an error, but the import can leave one notation out
import dsl com.myshop.Pricing without over
```

**Suggested:** B. Nothing is picked silently, and the user of a package has a way out without renaming variables.

#### Q.245 How does code wait for threads started with `go`? (Task 42, D.263, D.326)

`await` covers a task that gives a value. I found no form for several `go` calls that return nothing.

```fusion
// A: a block that ends only when every thread started in it has finished
together {
    go withdraw(account, 800)
    go withdraw(account, 800)
}
print(account.balance)             // 200

// B: go gives a handle to await
```

**Suggested:** A. It cannot be forgotten, and it fits D.263, where threads finish before their group's scope ends.

---

## 10. Suggested order of work

Description: Meant to protect self-hosting, which every new feature makes larger.

1. **Finish Task 72.16.**
2. **Fix the documents** in section 8.
3. **Answer Q.241 and Q.242.** They affect every library written later, so they are cheapest now.
4. **Freeze new language features** until self-hosting. Record ideas, but do not build them.
5. **Prototype `service`** with one `int`, one object, `run` and waiting. It tests Fusion's boldest claim early.
6. **Self-host** on a fixed list of features (Task 35).
7. **Then:** `extern "C"`, `Weak<T>`, the small console, checked text and grammar modules, GC.

* **Step 5 is an exception to the freeze.** If the prototype changes the design, it is better to know before the
  compiler is rewritten.

---

## 11. Limits of this review

Description: What was and was not checked.

* **Read:** the main Markdown documents. The largest (`Decisions.md`, `FEATURES.md`, `SYNTAX_REFERENCE.md`,
  `Concurrency.md`) were searched and sampled, not read in full.
* **Not reviewed:** the compiler's source code.
* **Not run:** the code examples in this file.
* **"I did not find" means just that.** The answer may be in a part that was not read, or in `Notes/`, which is not in
  the public repository.
