# Fusion - Working File (the active plan only)

Only the plan being worked on now and the next action - nothing done, nothing waiting (user,
2026-11-13). Keep it small.
- Status of every task: `files/FEATURES.md` - `[ ]` open, `[DONE]`, `[POSTPONED to X]` with a one-line why
- Finished plans and old sessions: `task/taskSummaryArchive.md` (verbatim)
- Tasks not started: `task/taskBacklog.md`

---

## HP.6.5 / 42.52 The `service` prototype - the design (approved 2026-12-26: D.396-D.398)

**Settings:** none (`[threads] enabled`, `[concurrency] autoService` and the rest stay designed - HP.8; the prototype
acts as autoService "on").

**Why:** Fusion's boldest claim - shared state with no data races and no hand-written locks - tested before the
compiler is rewritten (the review's step 5, the one exception to the freeze D.392). Built on what is decided:
version one's five rules (Concurrency.md 3.11), the temporary service (Ownership.md section 6, truth tables 5-7,
42.19), D.263, D.393, D.396 (a thread that fails), D.397 (where the parent waits), D.398 (a service given to threads).
Nothing about threads exists yet: `go`, `service`, `async` are reserved words only.

#### In the prototype

- `go f(args)` and `go x.method(args)` - a thread runs the call
- the wait placed by the compiler (Q.245): where a value a thread was given is next used, or the scope's end
- `service int` / `service long` - a whole number several threads change (explicit)
- `service Account account = Account(...)` - a class object as a service (explicit)
- a plain object given to threads - promoted to a service for the time (implicit, 42.19), then plain again
- `f(service Account a)` - a service parameter (Q.248 A); `service(a).run { }` - several statements as one step
- a thread that fails (D.396); the cost measured - a request against a plain variable (3.11 "Roadmap")

#### Left out - each a compile error naming its task, never silently accepted

- a service of any other type (double, string, List, Map, struct) - 42.1; a service as a class field or at module
  level, threads at class level - 42.1; `service(x).X = ...` settings, mailbox, timeouts - 42.2, 42.14; `await`,
  `async` - 42.49
- one thread given two services or promoted values, a statement or `run` touching two - groups 42.3 / 42.20
- a worker pool (each `go` one OS thread for now) - 42.0 phase 3; snapshots; a deterministic test mode

#### The design - what the developer writes

```fusion
class Account
    public int balance = 0
    constructor(int balance)
        this.balance = balance
    public void function withdraw(int amount)
        if balance >= amount
            balance -= amount

void function withdrawChecked(service Account account, int amount)    // a service parameter (Q.248 A)
    service(account).run                                              // the check and the change: one step
        if account.balance >= amount
            account.balance -= amount

void function count(service int hits, int times)
    for i in range(0, times)
        hits += 1                                                     // one step - never a lost update

void function main()
    service int hits = 0                    // explicit
    Account account = Account(1000)         // plain - main alone uses it: normal calls
    account.withdraw(10)                    // 990
    go count(hits, 10000)
    go count(hits, 10000)
    go account.withdraw(800)                // promoted to a service for the time - one service for all three
    go account.withdraw(800)
    go withdrawChecked(account, 100)
    print("started")                        // needs neither - runs at once
    print(hits)                             // waits for the two threads given hits: 20000
    print(account.balance)                  // waits for the three given account: 90 in any order -
                                            // one 800 and the 100 pass, the second 800 is refused
```

#### Truth table A - a statement on an explicit service, by a thread (or the parent with no thread running)

| # | Statement | `service int hits` | `service Account account` |
|---|---|---|---|
| 1 | read: `print(hits)`, `int n = account.balance` | one step: the value copied out | one step: copied out (an object field: a deep copy - nothing escapes) |
| 2 | change: `hits += 1`, `hits = hits * 2`, `account.balance -= 5` | one step - no lost update | one step |
| 3 | a method: `account.withdraw(50)` | - | one step - the whole method |
| 4 | a statement naming two services | compile error - groups 42.3 | the same |
| 5 | an explicit service never given to a thread | a warning (3.11): no other thread uses it | the same |
| 6 | `service Account a = null` / no value | compile error - a service always holds a value | the same |
| 7 | taken out: `Account b = account`, `return account`, `list.add(account)` | - | compile error - nothing escapes; `byVal account` copies it |

#### Truth table B - a `service(x).run` block

| # | Case | Result |
|---|---|---|
| 1 | `service(account).run` - `account` an explicit service or a service parameter | one step: no other thread touches it until the block ends |
| 2 | inside it, `account.withdraw(5)` | in the same step - no second wait |
| 3 | `go` inside it, or a second service used in it | compile error - 42.3 |
| 4 | `return` / `break` / an error leaving the block | the service released on the way out |
| 5 | `service(n).run` where `n` isn't a service | compile error naming it |
| 6 | a null field inside it: `account.owner.name` | a NullError, the service released, a `catch` handles it; `account.owner?.name` runs on (Rule 4b) |

#### Truth table C - what a thread is given (`go f(...)` / `go x.m(...)`)

| # | Given | Result |
|---|---|---|
| 1 | int, double, bool, a plain struct, a string | copied |
| 2 | an explicit service | the same service - another handle (3.11 rule 1) |
| 3 | a plain object, List or Map - `go f(x)`, `go x.m()` | promoted: a service until the parent waits for the threads; each thread's whole call one request (truth table 7); then `x` plain again |
| 4 | the same plain `x` to several threads, by either form | one service for all of them (Q.248) |
| 5 | `byVal x` | a deep copy - the thread's own, nothing shared |
| 6 | `byRef x` / `readonly x` | compile error - 42.22 |
| 7 | `go f(...)` where f gives a value | compile error - "go runs a call that gives nothing; a value: async (42.49)" |
| 8 | two services or promoted values to one thread | compile error - groups 42.3 / 42.20 |

#### Truth table D - where the parent waits (Q.245) and errors (D.396)

| # | Case | Result |
|---|---|---|
| 1 | the parent uses a variable a running thread was given (reads, changes, calls) | waits there for every thread given it - a change or a call too |
| 2 | a thread no later statement needs | waited for at the end of the scope that started it (D.263) |
| 3 | threads started in a loop | waited for after the loop, or where a value is needed - never at each pass |
| 4 | one thread fails | the others run on; its error thrown where the parent waits - a `catch` there handles it |
| 5 | two or more fail | one Error: "2 threads failed:" and a line each, in the order started (D.387) |
| 6 | `main` ends | every thread waited for first - none outlives it |

#### The design - the C it becomes

- **Threads:** a small layer in the runtime - Windows: `CreateThread`, `WaitForSingleObject`, `SRWLOCK`;
  elsewhere POSIX threads (main.py adds `-pthread` off Windows); no new DLL on Windows
- **A service:** a heap block `{ lock, handles (atomic), value }`, freed with its last handle. Step one: every
  service a lock. Step two (42.52e): a `service int` whose every use is a single read or `+=` / `-=` / `=` becomes a
  C11 atomic - the compiler's choice (3.11 rule 2), so the two can be measured
- **A promoted variable:** at its first `go`, the variable's value moves into a service block (the threads and the
  parent share the handle); at the wait, the value moves back into the variable and the block is freed
- **A statement on a service:** lock; the statement; unlock on every way out. A `run` block: lock at its start,
  unlock at every exit. A thread's whole call on a promoted value: lock around the call
- **`go`:** the arguments copied / moved into a small struct; a generated starter unpacks them, calls the function,
  keeps an uncaught error. Each scope with a `go` keeps its threads in a list; the compiler writes a wait (join those
  given variable v; gather their errors) before each first use found by a walk of the following statements, and at
  the scope's end
- **The runtime made safe for threads:** the current error, the trace, the call-depth base, `fusion_at` and the hint
  state become `_Thread_local`; the leak-check list and the live-object count take a lock / an atomic. Strings are
  already safe (each owns its text); a List / Map / object's count stays plain - one thread holds it at a time

#### Steps (each a sub-task, `python check.py` and a commit after each)

1. **42.52a** The runtime for threads: the layer, the thread-local state, the leak list - a C-level test
2. **42.52b** `go f(...)` with copied values, and the waits (table D): parser (`GoStmt`), the checks (table C rows 1,
   6-8), the C, errors gathered (D.396); tests: threads run, the waits fall where table D says, errors, a loop of `go`
3. **42.52c** `service int` / `long` (table A) and service parameters; tests: 4 threads x 10,000 increments = 40,000
   every time (3.11 first test 1), under the leak check
4. **42.52d** service objects, `service(x).run` (tables A, B), promotion of a plain object (table C rows 3-5),
   `go x.method()`; tests: concurrent withdrawals never break the balance (first test 2), null both ways, nothing
   escapes, one service for several threads
5. **42.52e** Atomics for a simple `service int`; a benchmark - a plain int, a service by lock, by atomic; one thread
   and four - `files/Research/Services/Prototype_cost.md`
6. **42.52f** README Feature 5 runnable (HP.3); an example `examples/13_projects/bank_services/`; SYNTAX_REFERENCE,
   spec 100, Service.md and Ownership.md section 6 (the tables, the wait), Decisions (CON lines [PARTIAL]),
   FeatureTree, showcase, fusion.ebnf; 42.T's part: a lesson "Fusion Services: a First Look"

About 2 days of work, a commit at each step.

#### 42.52g A parent's error stops its children safely (the user, 2026-12-26 - approved: D.399, D.400)

**The rule (the user):** a parent waits while its children finish; a parent that gets an error stops its children -
safely if possible; its error shows the parent's error, each child's error, and whether each child stopped safely;
files and connections are closed by autoClose as a child stops. Already the design: Concurrency.md "Cancellation /
interrupt" (cooperative - "killing a thread from outside can leave locks held and data half-written") and its
"structured concurrency" (a parent cancels its children, ends only after them).

**Settings:** none now (a time limit on stopping - `[concurrency] timeouts`, designed, 42.14).

| # | Case | Result |
|---|---|---|
| 1 | the parent's error leaves the block that started the threads (D.399) | each child asked to stop; the parent waits for all of them, then its error goes on |
| 2 | the parent's error is caught inside that block (D.399) | nothing stops - the children run on |
| 3 | a child asked to stop | stops at its next safe point: a loop's pass, a function call, a service's lock; a `CancelledError` raised there - it unwinds as any error: finally blocks, values freed, services given back, autoClose (once 43.10 is built) |
| 4 | a child in a long call (a file read, a C function) | stops when the call returns - never killed from outside (that leaves locks held); the parent waits |
| 5 | a child that catches the `CancelledError` | it may clean up; it is not asked twice; the parent still waits for it |
| 6 | the parent's error, shown (D.400) | its own type and message, then "while stopping N threads:" and a line per child - stopped safely / failed: its message / had already finished |
| 7 | a child fails while the parent is fine | D.396 as now - unchanged |

**In C:** each thread's record gets an atomic stop flag; `fusion_go_quiet` becomes `fusion_go_stop`: set every flag,
join, gather each child's result into the parent's error. Safe points: a check of the thread's own flag (a
`_Thread_local` pointer, NULL in main) at each loop pass, each function entry and each service lock - one load and
a branch. `CancelledError` a built-in error type (FUN.012 lists it).

**Steps:** the runtime (flag, stop, the report); the checks at safe points; the error text; tests - a child stopped
in a loop, in a called function, in a run block (the service given back), a finally running, a child failing as
it stops, a caught parent error (nothing stops), leaks; FEATURES 42.52b1 closed; Decisions D.396 extended; the lesson
part in 42.52f.

## Next
- **Next Action:** 42.52f - README Feature 5 (HP.3), an example, SYNTAX_REFERENCE, spec, Service.md, Ownership.md, the showcase, fusion.ebnf and the 42.T lesson
