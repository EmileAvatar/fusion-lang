# Loops

Every kind of loop Fusion has, what each may do, and how other languages handle the same things. Written
2026-12-21 from the user's loop rules (D.374-D.379) - the base for re-planning the loop work.

Contents:
- [1. Introduction](#1-introduction)
- [2. Truth table - every loop and what it may do](#2-truth-table---every-loop-and-what-it-may-do)
- [3. Each loop with sample code](#3-each-loop-with-sample-code)
- [4. How other languages deal with loops](#4-how-other-languages-deal-with-loops)

---

## 1. Introduction

A loop repeats a block. Fusion has three families:
- **Counting loops** - over a range of numbers: `for i in 0...9`, `for i in xs.length()`, `range(a, b, step)`
- **For-each loops** - over the items of something: a List, an array, a Map, a string, a Ring, a view of an array,
  a class of your own that gives an Iterator
- **Condition loops** - `while`, `do ... while`, and `loop` (no condition of its own - it needs a way out)

What every loop shares: `break`, `continue`, labels (`outer: for ...`, `continue outer`, `exit loop outer`), the
`with` part and its checks (`check 3`, `check >= 100`), and `loopCounter` - the pass count, read only.

**The rules (the user, 2026-12-21):**
1. **No loop goes past the last slot.** `xs.length()` gives the count (10 for 10 slots); a range that ends at the
   length stops at the last slot by itself - `0...xs.length()` and `0...xs.length() - 1` both count 0 to 9, and the
   short form `for i in xs.length()` does too (D.376)
2. **Every index is checked.** An index outside is an IndexError naming the place and the length - never a read of
   another value's memory; it can't be turned off (COL.001, COL.010)
3. **A loop's index is read only.** Only the loop changes `i` (D.374)
4. **An index loop never adds or removes.** The length it counts to stays true (D.375); it may give an item a new
   value - `prices[i] = prices[i] * 2` (D.378)
5. **Only a for-each loop removes, and only the current item** - `xs.remove(item)`, the loop going on with the next
   (D.377) - any limited collection: an array, a List, a Map (below, D.384)
6. **No loop adds** - the one exception a **Ring**: its items are added and removed as they are processed, its
   number of slots never changes (D.377)
7. **A loop over a collection that threads share is a service.** A loop that only reads goes over a snapshot taken
   as it starts - nobody waits; a loop that changes items is one call to the service - the others wait (D.379, D.057)
8. **A range written backwards counts down.** `10...1` is 10, 9 ... 1; `8...5` is 8, 7, 6, 5 (D.381); from values
   a start above the end gives no passes - an empty List never an index of -1 (D.383); a step is a size - `step 2`
   and `step -2` are both a step of 2, the direction comes from the ends (D.383)
9. **Every condition loop needs a way out** - `while`, `do ... while`, `loop`: a condition that can change, a break,
   return, exit loop or a check (D.382)
10. **A pass limit catches a runaway loop - except in a program built to run without stopping.** `[safety]
   maxIterations` (a `while`) and `loopLimit` (a `loop` with no sure end) can each be set or turned off (0) in the
   toml; `[safety] runsContinuously = true` turns every pass limit off for a system that runs 24 hours a day, 365
   days a year (D.380 - below)

#### Limited and unlimited (the user, 2026-12-21 - D.384)
Rule of thumb: **a loop that needs `len()` / `length()` is over a limited collection.**

| Collection | Limited? | Why |
|---|---|---|
| An array with a set number of slots - fixed (`int[10]`) or not | limited | its slots are counted by `length()` |
| An array that grows by 1 (where allowed - D.141) | limited | as above - `length()` tells how many now |
| An array of written values (`[7, 8, 9]`), a range (`0...9`) | limited | the count is known |
| A List, a Map | limited | they grow as needed, but `len()` / `length()` still says how many |
| A Ring | limited | a fixed number of slots it loops around - for hot-path loops, and a constrained resource whose loop must run on and process data in real time, where a limit would hinder it |
| A class of your own that implements Iterable / `Iterator<T>` - a view of an SQL query | unlimited | how it loops can't be guaranteed - more data may lie behind the view; the developer decides how it is looped, added to and removed from |

A limited collection may have its current item removed in a for-each loop (rule 5); an unlimited one follows its
own iterator's rules (D.058's `[collections] allowChangeWhileLooping`).

#### Programs that never stop - servers, power stations, factory lines (the user, 2026-12-21)
A server, a coal or nuclear power station's control program, a factory line - each runs 24 hours a day, 365 days a
year. A pass limit that stops a runaway loop would stop them too, so:
- `[safety] runsContinuously = true` (default false - planned, D.380) - no pass limit is added to any loop; the limits
  can also be set or turned off one by one: `[safety] loopLimit = 0`, `[safety] maxIterations = 0`
- The main loop still has its way out (rule 9) - a stop signal: an operator's shut-down, a safe-stop
- Its checks watch it while it runs, instead of a limit - a health check every N passes, a stop when something is
  wrong
- `loopCounter` is a long - at a billion passes a second it lasts about 292 years
```fusion
// settings.toml
//   [safety]
//   runsContinuously = true             // no pass limit on any loop (D.380)

void function main()
    loop
        Reading r = sensors.read()
        controls.adjust(r)
        if operator.shutDownRequested()
            break                           // the way out - a stop signal (D.382)
    with
        check 1000                          // every 1000th pass: a health report
            log.write("pass {loopCounter}: {r}")
        check not r.safe()                  // unsafe: its block runs, then the loop ends
            controls.safeStop()
```

**Status (checked in the compiler, 2026-12-21):** rule 2 is built - every loop form below stops past the end with
a clear IndexError; rules 1, 3, 4 (adding / removing), 5-10 are planned (10's settings `loopLimit` and
`maxIterations` are built, `runsContinuously` is not; `loop` already needs a way out, `while` and `do` don't yet); today an index can be assigned, an
index loop can remove (then fails while running), and a for-each can't remove at all (a compile error for a List,
an error while running for a Map). A written index past a size the compiler knows (`xs[3]` on 3 items) is still
found only while running.

---

## 2. Truth table - every loop and what it may do

Rows are loops; "now" is what the compiler does today, the rest is the rule decided (planned until built).

| # | Loop | Goes over | Its variable | New value in an item | Remove | Add | Past the end | Explained |
|---|---|---|---|---|---|---|---|---|
| 1 | `for i in 0...9` / `for i in 10...1` | the numbers 0 to 9 / 10 down to 1 | read only (D.374; now assignable) | - | - | - | - | numbers: both ends included (D.169); backwards counts down (D.381; now an error asking for `step -1`) |
| 1b | `for i in 0...xs.length() - 2` | slots 0 to length - 2 | read only | yes | no | no | - | an end below the length - both ends included: 10 slots give 0 to 8 |
| 2 | `for i in 0...xs.length()` | the slots of xs | read only | yes (D.378) | no (D.375; now allowed, then an IndexError) | no | stops at the last slot (D.376; now one past - an IndexError) | the length's end left out by itself |
| 3 | `for i in 0...xs.length() - 1` | the slots of xs | read only | yes | no | no | stops at the last slot | `- 1` written - nothing taken off twice |
| 4 | `for i in xs.length()` | the slots of xs | read only | yes | no | no | stops at the last slot | the short form (D.376; planned) |
| 5 | `int n = xs.length()` then `for i in 0...n` | the slots of xs | read only | yes | no | no | n followed back to the length - stops at the last slot; can't be told - a compile error (D.376) | the trap a variable makes |
| 6 | `for i in range(a, b, step)` | a to b - 1 by step | read only | yes | no | no | every index checked (built) | the end left out, as Python; for steps and counting down |
| 7 | `for x in xs` (List) | each item | a copy for a number or string, the object itself for an object | yes, through the object | the current item only (D.377; now a compile error) | no | can't - no index | the loop knows its place |
| 8 | `for x in arr` (array - limited) | each slot | as 7 | yes | the current item (D.377, D.384) | no | can't | an array is limited, fixed or growing |
| 9 | `for x in xs` (a `fixed(n) List<int>`) | each item | as 7 | yes | the current item only (D.377) | no | can't | limited, as every List |
| 10 | `for e in m` (Map) | each entry: `e.key`, `e.value` | as 7 | yes, `m[e.key] = ...` | the current entry only (D.377; now an error while running) | no (now an error while running) | can't | |
| 11 | `for c in text` (string) | each character | a copy | - (a string's characters are its own value) | no | no | can't | planned (72.12j); now `for i in 0...s.length() - 1` |
| 12 | `for item in ring` (Ring - limited) | each item as it is processed | as 7 | yes | yes - as processed | yes - as processed, up to its slots | can't | the one loop that adds (D.377) |
| 13 | `foreach (int v in m[1])` (a view of an array) | a row, column or sheet | borrowed - writing to it writes the array | yes | no | no | can't | 45.12b, D.149 |
| 14 | `for x in mine` (a class of your own, `Iterator<T>` - unlimited, D.384) | what its iterator gives | as 7 | its own rules | its own rules, with `[collections] allowChangeWhileLooping = true`; else no (D.058) | as remove - beware adding without end: memory runs out | its iterator's `hasNext()` | D.089 |
| 15 | `while cond` / `do ... while cond` | until cond is false | - (its variables are the code's own) | yes | yes - no index is held | yes | every index checked (built) | needs a way out (D.382; now `while true` compiles); `[safety] maxIterations` stops a runaway one - off for a 24/7 program (D.380) |
| 16 | `loop` | until a break / return / check | - | yes | yes | yes | every index checked | no way out - a compile error; no sure end - `[safety] loopLimit` added (D.233) - off for a 24/7 program (D.380) |
| 17 | an Iterator by hand: `while it.hasNext()` | what `next()` gives | - | yes | its own rules | its own rules | `next()` past the end - null, never an error (D.091) | |
| 18 | any loop over a collection threads share | as its kind | as its kind | as its kind - one service call | as its kind - one service call | as its kind | as its kind | only reading - a snapshot, nobody waits; changing - the others wait (D.379) |

A `while` loop that walks an index by hand (`while i <= xs.length()`) gets no help from rule 1 - its index is the
code's own variable; every read is still checked (rule 2), so it stops with an IndexError, never past the memory.

---

## 3. Each loop with sample code

Code marked *planned* shows a rule decided but not built yet; the rest compiles today.

#### 3.1 A range of numbers - both ends included, either way
```fusion
for i in 1...5
    print("{i}")                        // 1 2 3 4 5
for i in 10...1                         // planned (D.381): 10 9 8 7 6 5 4 3 2 1 - today an error asking for step -1
    print("{i}")
for i in 8...5
    print("{i}")                        // 8 7 6 5
```
- From values a start above the end gives no passes (D.383): `for i in 0...n - 1` with n = 0 runs no times -
  never an index of -1; to count down from values, write the numbers' way round in `range(from, to, -1)`
- A step is a size, its sign ignored (D.383) - the direction comes from the ends:
```fusion
for i in 0...10 step 2
    print("{i}")                        // 0 2 4 6 8 10
for i in 10...0 step -2                 // the same as step 2 - counting down from the ends
    print("{i}")                        // 10 8 6 4 2 0
```

#### 3.2 A range that ends at a length - stops at the last slot *(planned, D.376)*
```fusion
int[] slots = int[10]
print("{slots.length()}")               // 10 - the count
for i in 0...slots.length()             // 0 to 9 - the length's end left out by itself
    slots[i] = i * i
for i in 0...slots.length() - 1         // 0 to 9 as well - nothing taken off twice
    print("{slots[i]}")
for i in 0...slots.length() - 2         // 0 to 8 - an end below the length: both ends included
for i in slots.length()                 // the short form: 0 to 9
    slots[i] = 0
int n = slots.length()
for i in 0...n                          // n is the length - 0 to 9
    slots[i] = 1
```

#### 3.3 The index is read only *(planned, D.374)*
```fusion
for i in 0...prices.length() - 1
    prices[i] = prices[i] * 2           // allowed - a new value in the slot (D.378)
    i = i + 1                           // compile error - only the loop changes i
```

#### 3.4 An index loop never adds or removes *(planned, D.375)*
```fusion
for i in 0...orders.length() - 1
    orders.removeLast()                 // compile error - the loop counts on the length
    orders.add(Order())                 // compile error
```

#### 3.5 `range(a, b, step)` - steps and counting down
```fusion
for i in range(0, 10, 2)
    print("{i}")                        // 0 2 4 6 8 - the end left out
for i in range(scores.length() - 1, -1, -1)
    int s = scores[i]                   // the last slot first
    print("{s}")
for i in 10...1                         // counting down without range - planned (D.381)
    print("{i}")
```

#### 3.6 For-each over a List - the current item may be removed *(the removing planned, D.377)*
```fusion
for item in orders
    if item.cancelled
        orders.remove(item)             // the current item - the loop goes on with the next
    else
        item.total = item.total * 2     // an object: changed in the List
    orders.add(Order())                 // compile error - no loop adds
```
- `orders.remove(item)` gives nothing back (void) - the item is removed completely and its memory reclaimed
- To keep it, put it somewhere outside the loop first - a variable or another List:
```fusion
List<Order> cancelled = []
for item in orders
    if item.cancelled
        cancelled.add(item)             // kept outside the loop
        orders.remove(item)             // then removed from orders
```

#### 3.7 For-each over an array, and over a fixed List - both limited *(removing planned, D.377, D.384)*
```fusion
int[] marks = [7, 8, 9]
for m in marks
    if m == 8
        marks.remove(m)                 // allowed - an array is limited: the current item
fixed(5) List<int> queue = [1, 2, 3]    // at most 5
for q in queue
    if q == 2
        queue.remove(q)                 // allowed - the current item
```

#### 3.8 For-each over a Map
```fusion
Map<string, int> stock = Map<string, int>()
stock["apples"] = 3
stock["pears"] = 0
for e in stock
    print("{e.key} {@1}", e.value)
    if e.value == 0
        stock.remove(e.key)             // planned (D.377) - the current entry
```

#### 3.9 A string's characters
```fusion
string word = "loop"
for i in 0...word.length() - 1
    print("{word[i]}")                  // today
for c in word                           // planned (72.12j)
    print("{c}")
```

#### 3.10 A Ring - the one loop that adds *(planned, D.377)*
```fusion
Ring<Job> jobs = Ring<Job>(8)           // 8 slots - never more, never fewer
for job in jobs
    job.run()
    jobs.remove(job)                    // done - its slot is free
    if job.followUp is not null
        jobs.add(job.followUp)          // added as it is processed, into a free slot
```
Designed in more detail with the hot-path services (FEATURES 41.11d, Task 42).

#### 3.11 A view of an array
```fusion
int[][] m = [[1, 2, 3], [4, 5, 6]]
foreach (int v in m[1])                 // row 1
    write("{v} ")                       // 4 5 6
foreach (int v in m[][2])               // column 2
    write("{v} ")                       // 3 6
```

#### 3.12 A class of your own - `Iterator<T>`
```fusion
class Countdown implements Collection<int>
    public int from = 3
    public Iterator<int> function iterator() : CountdownIterator(from)

for n in Countdown()
    print("{n}")                        // 3 2 1 - its iterator decides
```
- A class's own iterator decides whether its collection may be added to or removed from while it is looped over
  (with `[collections] allowChangeWhileLooping = true` - D.058)
- **The trap: adding without end.** A loop that adds an item on every pass never reaches the end - it adds until the
  memory runs out (an out-of-memory failure, the whole program down). An iterator that allows adding must also stop
  it - a limit on its size (`fixed(n)`), or no adding past the items there when the loop started

#### 3.13 `while`, `do ... while` and `loop`
```fusion
int load = 0
while load < 100
    load = load + 9
do
    print("runs once")
while load < 5
loop
    load = load - 7
    if load < 0
        break                           // a loop needs a way out
while true                              // planned: a compile error - no way out (D.382)
    load = load + 1
```
- Each of `while`, `do ... while` and `loop` must have a way out (D.382) - a condition that can change, a break,
  return, exit loop or a check; this is also where checks are added to watch a loop as it runs
- A pass limit catches a runaway loop: `[safety] maxIterations` for a `while`, `loopLimit` for a `loop` without a
  sure end - both settable, 0 turns one off; a program built never to stop (a server, a power station) turns every
  limit off with `[safety] runsContinuously = true` and keeps its way out as a stop signal (D.380, section 1)

#### 3.14 Labels, checks and `loopCounter` - in any loop
```fusion
outer: for row in 1...3
    for col in 1...3
        if col == row
            continue outer
while true
    load = load + 9
with
    check 3                             // every 3rd pass
        print("pass {loopCounter}")
    check >= 100                        // a sure end
```

#### 3.15 A collection threads share *(planned, D.379)*
```fusion
// orders is used by two threads - it has a service (D.057)
for item in orders                      // only reads: a snapshot - the other thread goes on
    total = total + item.price
for item in orders                      // removes: one service call - the other thread waits
    if item.cancelled
        orders.remove(item)
```

---

## 4. How other languages deal with loops

What each does about the three things Fusion's rules settle: going past the end, changing the index, and changing
the collection while looping over it.

| Language | Past the end | The index | Changing while looping |
|---|---|---|---|
| C | not checked - reads other memory (undefined behaviour) | a plain variable - may be changed | anything - nothing checks |
| C++ | `v[i]` not checked, `v.at(i)` checked (an exception) | may be changed | erasing breaks the iterator - `it = v.erase(it)` is the safe way |
| C# | checked - IndexOutOfRangeException | a `for` index may be changed; a `foreach` variable is read only | a `foreach` - InvalidOperationException; `RemoveAll` instead |
| Java | checked - ArrayIndexOutOfBoundsException | a `for` index may be changed | ConcurrentModificationException; `Iterator.remove()` removes the current item |
| Python | checked - IndexError | the loop variable may be assigned, the next pass resets it | allowed - items are skipped silently |
| Rust | checked - a panic | `for i in 0..n` - `i` can't be assigned (immutable) | the borrow checker refuses it while compiling; `retain` instead |
| Go | checked - a panic | may be changed | `range` reads the length once - added items aren't seen |
| Swift | checked - a crash | `for i in 0..<n` - `i` is a constant | `for x in xs` loops over a copy - changes not seen |
| Kotlin | checked - an exception | `for (i in xs.indices)` - read only | ConcurrentModificationException; `removeIf`, `MutableIterator.remove()` |
| Fusion | checked - an IndexError; a range to the length stops at the last slot (D.376) | read only (D.374) | a for-each removes the current item; no loop adds - a Ring excepted (D.377) |

#### 4.1 C - nothing checked
```c
int xs[3] = {7, 8, 9};
for (int i = 0; i <= 3; i++)            /* <= instead of < : reads xs[3] - memory that isn't xs */
    printf("%d\n", xs[i]);
```
The classic off-by-one: no error, a wrong value or a crash later. CrowdStrike's 2024 crash was this kind of read.

#### 4.2 C++ - a checked way and an unchecked one
```cpp
std::vector<int> xs = {7, 8, 9};
for (size_t i = 0; i <= xs.size(); i++) std::cout << xs.at(i);   // at(): std::out_of_range on 3
for (auto it = xs.begin(); it != xs.end(); )
    it = (*it == 8) ? xs.erase(it) : it + 1;                       // erase gives the next iterator
```

#### 4.3 C# - the for-each variable is read only
```csharp
var xs = new List<int> { 7, 8, 9 };
foreach (var x in xs) { x = 0; }            // compile error - x is read only
foreach (var x in xs) { xs.Remove(x); }     // InvalidOperationException: collection was modified
xs.RemoveAll(x => x == 8);                  // the way to remove
```

#### 4.4 Java - an iterator may remove the current item
```java
List<Integer> xs = new ArrayList<>(List.of(7, 8, 9));
for (int x : xs) xs.remove(Integer.valueOf(x));   // ConcurrentModificationException
Iterator<Integer> it = xs.iterator();
while (it.hasNext()) if (it.next() == 8) it.remove();   // allowed - the current item
```
Fusion's D.377 is this rule, written as `xs.remove(item)` inside the for-each.

#### 4.5 Python - changing while looping skips items
```python
xs = [7, 8, 8, 9]
for x in xs:
    if x == 8:
        xs.remove(x)        # the second 8 is skipped - xs is [7, 8, 9], no error
for i in range(len(xs)):    # range's end left out: 0 to len - 1
    print(xs[i])
```

#### 4.6 Rust - the compiler refuses a change while looping
```rust
let mut xs = vec![7, 8, 9];
for x in &xs { xs.push(*x); }       // compile error: xs is borrowed by the loop
for i in 0..xs.len() { }            // .. leaves the end out; 0..=n includes it
xs.retain(|&x| x != 8);             // the way to remove
```

#### 4.7 Go - the length is read once
```go
xs := []int{7, 8, 9}
for i, x := range xs {
    xs = append(xs, x)              // allowed - the loop still runs 3 times
    fmt.Println(i, x)
}
```

#### 4.8 Swift and Kotlin - a read-only index, the end spelled out
```swift
for i in 0..<xs.count { print(xs[i]) }      // ..< leaves the end out; 0...n includes it
```
```kotlin
for (i in xs.indices) println(xs[i])        // 0 to size - 1, read only
xs.removeIf { it == 8 }
```

**What Fusion takes from them:** Rust's and Swift's read-only index; Java's and Kotlin's "remove the current item
through the loop"; Go's "the length read once" (Fusion already works the end out once); Kotlin's `indices` as the
short form `for i in xs.length()`. What it doesn't: C's unchecked reads, Python's silent skipping.
