# What a service costs - the prototype measured (Task 42.52e)

The service prototype (HP.6.5) keeps a `service int` behind a lock, or - when every use of every number service in
the program is one step - an atomic (Concurrency.md 3.11 rule 2: the compiler chooses). This page measures both
against a plain `int`.

#### How it was measured

- `python tools/service_cost.py` - each program adds 1 ten million times and prints the total (checked: 10,000,000
  every run); four threads add 2.5 million each
- The time is the whole run (process start included), the best of three; at GCC's default - what `python main.py`
  builds - and at `-O2`
- One PC, 12 cores, Windows 11, GCC 16.2; three runs of the script, each giving the same picture (the table is the
  last run)

#### Results (2026-12-27)

| Program | default (ms) | ns per add | -O2 (ms) | ns per add |
|---|---|---|---|---|
| plain int | 141 | 14.1 | 247 | 24.7 |
| service int, lock, 1 thread | 522 | 52.2 | 263 | 26.3 |
| service int, atomic, 1 thread | 478 | 47.8 | 222 | 22.2 |
| service int, lock, 4 threads | 583 | 58.3 | 421 | 42.1 |
| service int, atomic, 4 threads | 423 | 42.3 | 489 | 48.9 |

#### What it says

- **A service costs about 30-40 ns per change at the default build**, against 14 ns for a plain int - most of it the
  thread's loop (a safe point each pass, 42.52g) and the call, not the lock itself
- **At -O2 one thread pays almost nothing**: 22-26 ns against the plain int's 25 - the lock or atomic is a few ns
  when nobody else wants it
- **Atomic beats lock by 10-25% at the default build**, one thread or four
- **Under contention at -O2 the lock wins** (42 ns against 49): four threads hammering one value make the
  compare-and-swap loop retry. The loop is there because `+=` keeps its overflow check (an atomic add can't check
  first); an add that may wrap could be one `lock xadd`
- **Four threads are no faster than one on one value** - every change still goes through one place. That is the point
  of 42.3 (groups), R15 (a resource split among workers) and batching changes: a million requests scale by not all
  changing the same value
- The plain int is slower at -O2 than at the default in every run - odd, to look at with the performance work (L16)

#### What follows

- Keep both: atomic when every use is one step (the default now), a lock otherwise; the choice stays the compiler's
- Later, with L16 and 42.1: an add that may wrap (`[numbers] overflowWrap`) as one atomic add; under heavy contention
  the lock, or a counter per thread summed at the wait (R15) - measured again with the real service runtime (Task 42)
