# Transactions - a rough draft (research)

> **NOT DESIGNED - A ROUGH DRAFT ONLY (Claude, 2026-12-01).**
> Nothing in this file is decided. It shows roughly what a `Transaction` interface could look like, so the design
> has something to start from. Every name, enum, method and rule below may change or go when the design is done
> properly (FEATURES 42.29, 42.43, Research R11.13). Nothing here is in Decisions.md as a decision.

**Contents**

- [1. Why an interface](#1-why-an-interface)
- [2. A rough Transaction interface](#2-a-rough-transaction-interface)
- [3. Using it](#3-using-it)
- [4. What happens, in order](#4-what-happens-in-order)
- [5. How other languages handle transactions](#5-how-other-languages-handle-transactions)
- [6. What Fusion could take from them](#6-what-fusion-could-take-from-them)
- [7. Open questions for the design](#7-open-questions-for-the-design)

---

## 1. Why an interface

- The user's aim (2026-12-01): `transaction(...).run { ... }` must be given an object that implements a `Transaction`
  interface, so every developer has to answer the same questions in code - what happens when it fails, and how it is
  rolled back - instead of leaving them to chance
- It follows the shape of `service(account).run` (files/Service.md)
- As a service too: `service transaction(t).run { ... }` - when several transactions run at once, only one updates at
  a time (FEATURES 42.43)
- A transaction keeps things consistent; a service controls who gets access - each usable alone or together
- Its data - the undo journal and the snapshot - lives in a Data Stack<Transactional> (Research R11.13)

**Who implements it (user, 2026-12-01):**
- Often the developer can't - or shouldn't - write the transaction handling themselves. A database, a service, a
  file, an app or a library object has its own `Transaction` implementation built in
- The developer then only supplies *what* needs to be done (the changes in the block); the object handles the
  transaction itself - beginning, committing, rolling back, retrying - not the developer
- A transaction can only (or should only) be run on an object that implements / uses the `Transaction` interface:
  `transaction(database).run { ... }` - it is the database that handles it
- The developer writes their own implementation only for their own objects (as `Transfer` in section 3); an object
  without one can't be given to `transaction(...)` - a compile error naming the interface

```fusion
// Rough draft - not designed. The database brings its own transaction handling:
transaction(ordersDb).run                     // ordersDb implements Transaction - it commits or rolls back
    ordersDb.insert(order)
    ordersDb.update(stock, -1)
```

---

## 2. A rough Transaction interface

**Rough draft - not designed.**

```fusion
enum TxResult                 // how a transaction ended
    OK                        // every change committed together
    FAILED                    // an error - everything rolled back
    CONFLICT                  // another transaction changed the same data - rolled back
    TIMED_OUT                 // took too long - rolled back

enum TxIsolation              // what it may see of other transactions running at the same time
    READ_COMMITTED            // only what others have committed
    SNAPSHOT                  // the data as it was when it began
    SERIALIZABLE              // as if transactions ran one after another

interface Transaction
    // The questions every transaction must answer:
    string function name()                    // what it is - shown in errors and logs
    TxIsolation function isolation()          // what it may see of other transactions
    int function timeoutMs()                  // how long before it gives up
    int function retries()                    // how often to try again after a conflict

    bool function validate()                  // the rule that must hold to commit: no balance below 0
    void function onRollback(Error reason)    // what to do after everything was undone - and why it failed
    void function afterCommit()               // steps that can't be undone: send the email, write the log
```

---

## 3. Using it

**Rough draft - not designed.**

```fusion
class Transfer implements Transaction
    Account from
    Account to
    money amount

    string function name() : "transfer {amount}"
    TxIsolation function isolation() : TxIsolation.SERIALIZABLE
    int function timeoutMs() : 2000
    int function retries() : 3
    bool function validate() : from.balance >= 0
    void function onRollback(Error reason)
        log("transfer failed: {reason}")
    void function afterCommit()
        sendReceipt(from, amount)             // only once the money has really moved

void function main()
    Transfer t = Transfer(accountA, accountB, 500m)
    TxResult result = transaction(t).run      // or: service transaction(t).run - one at a time
        accountA.balance -= 500m
        accountB.balance += 500m
    if result != TxResult.OK
        print("nothing changed: {result}")
```

---

## 4. What happens, in order

**Rough draft - not designed.**

1. A snapshot is taken
2. The block runs; every change goes into the undo journal (the Data Stack<Transactional>)
3. `validate()` is checked
4. It holds: every change is published at once, then `afterCommit()` runs
5. Anything fails - an error, `validate()` false, a conflict, the timeout: every change is undone, then
   `onRollback(reason)` runs; on a conflict it tries again up to `retries()` times

---

## 5. How other languages handle transactions

From Claude's knowledge (2026-12-01) - to be checked properly in the research.

**SQL databases** - the model the others follow:
- `BEGIN` ... `COMMIT` / `ROLLBACK`: every change between them commits together or not at all ("ACID")
- Isolation levels: `READ UNCOMMITTED`, `READ COMMITTED`, `REPEATABLE READ`, `SERIALIZABLE` - the stricter, the
  safer, but the more conflicts
- Savepoints: `SAVEPOINT x` / `ROLLBACK TO x` undo part of a transaction - how nesting works
- On an error: PostgreSQL marks the whole transaction failed - it must be rolled back; SQL Server has a setting
  (`XACT_ABORT`) choosing between that and carrying on
- Deadlocks and conflicts: the database picks a "victim", rolls it back and gives an error meaning "try again" - the
  application is expected to retry

**C# / .NET:**
- `using (var scope = new TransactionScope()) { ...; scope.Complete(); }` - if `Complete()` isn't reached (an
  exception, an early return), it rolls back by itself
- Rollback is the default unless you say "done" - close to Fusion's D.120

**Java (Spring):**
- An annotation, `@Transactional`, on a method - isolation, timeout, propagation (`REQUIRED` joins an outer
  transaction, `REQUIRES_NEW` starts its own) and `rollbackFor` (which errors roll back)
- A known trap: by default only some exceptions roll back - Fusion should make it every error

**Python:**
- `with connection:` commits when the block ends normally and rolls back on an exception - simple, hard to get wrong

**Go:**
- `tx, _ := db.BeginTx(...)`, `defer tx.Rollback()`, then `tx.Commit()` - a rollback after a commit does nothing,
  so the `defer` is a safety net; it works, but the developer must remember the pattern

**Rust:**
- `conn.transaction(|tx| { ... })` - returning an error rolls back; a transaction dropped without being committed
  rolls back too. Fusion's ownership could do the same: a transaction that leaves its scope uncommitted is undone

**In-memory transactions** - the closest to Fusion's idea:
- Haskell STM (`atomically`): transactions on ordinary variables in memory, no database; conflicts retry by
  themselves. The key lesson: the type system forbids I/O inside a transaction - an email can't be sent and then
  "rolled back". Fusion's compiler could make that an error too (FEATURES 42.29)
- Clojure (`dosync`): the same idea; conflicts retry by themselves

**Across several systems:**
- Two-phase commit: "prepare" then "commit" across several databases - correct but slow
- Sagas (microservices): each step has a *compensating* step (a refund for a payment) - when something can't be
  rolled back, it is undone by a new action; what `onRollback` is for

---

## 6. What Fusion could take from them

Proposals only - each to be decided by the user (Decisions.md, Rule 3b).

- Rollback by default on any error or early exit (C#, Python, Rust) - and no "only some exceptions" trap (Java)
- No step that can't be undone inside a transaction, checked by the compiler (Haskell) - such steps go in
  `afterCommit()`
- Retry on a conflict by itself, with a limit - `retries()` (Haskell, Clojure)
- The isolation said out loud (SQL)
- Savepoints for nested transactions (SQL)
- Compensation for what truly can't be undone (sagas)
- Ownership: a transaction that leaves its scope uncommitted is rolled back (Rust)

---

## 7. Open questions for the design

To go into OpenQuestions.md when the design starts (D.161 - settled when the section is built):

- Must every `transaction(...).run` be given an object implementing `Transaction` (the user, 2026-12-01: only or
  should only), or may a simple one use a default (D.161: Fusion provides a simple default)? Which of Fusion's own
  objects bring one built in (a database module, files, a service, a List / Map)?
- How it sits beside group services (FEATURES 42.3 / 42.20) - both change several resources in one step
- `service transaction(t).run`: is "one at a time" a queue (as a service's mailbox), or a lock held for the block?
- Nesting: a transaction inside a transaction - joins it, or a savepoint?
- What may be inside one: calls to functions that write files or send messages - an error, a warning, or allowed in
  `afterCommit()` only?
- The timeout and the retries: settings in `settings.toml`, on the object, or both?
- Its storage: the undo journal and the snapshot in a Data Stack<Transactional> (R11.13) - copy-on-write, or a log of
  old values?

---

Linked from: files/FEATURES.md 42.29, 42.43, Research R11.13; Main.md.
