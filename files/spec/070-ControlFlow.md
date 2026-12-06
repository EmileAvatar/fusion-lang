[< 061 Enums](061-Enums.md) | [Index](index.md) | [080 Null >](080-Null.md) <!-- nav -->

# 070 ControlFlow

**Contents**

- [Conditionals](#conditionals)
- [Loops with Safety Checks](#loops-with-safety-checks)
- [Loop Labels](#loop-labels)

## Control Flow

**Status:** [PARTLY] if / else if / else, while, for over ranges, arrays, lists and maps, break, continue, return are built (01-04, 18.5.1); `=` compares inside a condition (18.3.5); `match` built (25.3); `switch`, `default`, `elif` and guards in match cases built (66.4, 66.5); compound assignment, `++` / `--` and `**` built (66.1-66.3); the conditional operator `(c) ? a : b` built (30.7); numbers as conditions built (30.9); loop labels and loop safety limits: no task yet

Description: Natural language constructs for program flow with safety features.

---

### Conditionals

Description: Clear and readable branching with multiple comparison operators.

* **Preferred forms** (user, 2026-10-24; D.248): `else if` and `elif` are the same, in every block style;
  `match` / `switch` are interchangeable (built 66.4). In a match, `case` and `default` are the preferred
  words - `else` and `_` still mean the rest, one of them, once
* **Guards** (66.5, D.246): `case x if x < 0` - a name that isn't an enum value takes the matched value; a guard may
  follow any case (`case 1...9 if bonus`, `case Number(v) if v > 9`); the case is chosen when its values match and
  the guard holds, else the next case is tried; a guarded case never makes the match complete. A guard in a match
  that gives a value comes later
* **Compound assignment, `++` / `--`, `**`** (66.1-66.3, D.245, D.247): `c += 5` is `c = c + 5` (`-= *= /= %= **=`
  too; `+=` on a string appends) - checked the same way; on a `short` / `byte` the result goes back to its type,
  checked. `i++` / `i--` on whole numbers only, a statement only. A target that calls a function
  (`a[next()] += 1`) is an error. `**` is above `*` and unary minus, right to left (`2 ** 3 ** 2` = 512,
  `-2 ** 2` = -4); whole numbers give a whole number (an OverflowError when it doesn't fit), a double on either
  side a double; a whole number to a negative power is a compile error when written, an ArithmeticError while
  running
* **A condition** is a bool - or a number, by the project's setting (Task 30.9, built; see
  "Null Handling"): `[conditions] numbers = "positive"` by default, so `if count` means
  `if count > 0`
* **The conditional operator** (Task 30.7, built) - one line, gives a value:
  `string size = (count > 5) ? "big" : "small"`
  * Only the chosen value runs
  * Both values have one type (not an array, for now)
  * Nests to the right (`(a) ? 1 : (b) ? 2 : 3`)
  * The condition is a bool (numbers as conditions: Task 30.9)

* **Comparison Operators**

Operator | Meaning | Example
---|---|---
`==` | Equal to | `if x == 10`
`!=` | Not equal to | `if x != 0`
`<>` | Not equal to (alternative) | `if x <> 0`
`<` | Less than | `if x < 10`
`>` | Greater than | `if x > 5`
`<=` | Less than or equal | `if x <= 10`
`>=` | Greater than or equal | `if x >= 5`

```
// If statements with comparisons
if ship.fuelLevel > 50
    ship.engageWarpDrive()
elif ship.fuelLevel <> 0
    ship.startEngine()
else
    print("No fuel!")

// Using <> operator
int x = 10
int y = 20

if x <> y
    print("Values are not equal")

// Both work the same
if x != y
    print("Values are not equal")

// Pattern matching
match ship.type
    case ShipType.Fighter:
        ship.activateWeapons()
    case ShipType.Cargo:
        ship.openCargoBay()
    case ShipType.Explorer:
        ship.deploySensors()
    else:
        print("Unknown ship type")
```

---

### Loops with Safety Checks

Description: Explicit loop termination with multiple safety mechanisms.

* **Basic Loop Syntax**

```
// While loop
while condition
    // body
end loop

// For loop with range function
for i in range(0, 10)
    print("Count: {i}")
end loop

// For loop with ... range operator
for i in 1...10
    print("Number: {i}")  // 1, 2, 3, ..., 10
end loop

// Range with step
for i in 0...100...10
    print(i)  // 0, 10, 20, 30, ..., 100
end loop

// For-each loop
for ship in fleet
    ship.update(deltaTime)
end loop
```

* **`loop`** (Task 61.2, D.230, D.233, D.234) - no condition of its own

```fusion
loop                                 // runs until a break, return, exit loop, exit(n) or a check ends it
    line = readLine()
    if line == "quit"
        break                        // a break or return only: [safety] loopLimit is added, just in case
with
    check >= 100000                  // a sure end (the passes so far): nothing added
```

* A `loop` with no way out at all is a compile error. A break inside a loop or a `match` within it ends that, not
  this loop; a labelled `break outer` / `continue outer` leaves it
* A sure end: a check's `>= N` / `> N` / `== N`, or a check that reads this loop's `loopCounter`. Without one the
  compiler adds `[safety] loopLimit` (default 1,000,000; 0 - none; with maxIterations above 0 the smaller wins) -
  past it a LoopLimitError a `catch` can handle. Each check on another value (`check total >= 100`) is a warning:
  it may never be true, so the limit stays
* A check (in any loop) whose condition reads only local variables the loop never changes - not assigned, not the
  loop variable, not passed to a call or a method called on - is an error: it is true at the first pass or never.
  A condition with a call, a field or a module's variable can't be told, so it is allowed
* A `loop` that ends only by `return` counts as returning on every path

| How it ends | A check | `[safety] loopLimit` | Result |
|---|---|---|---|
| nothing | none | any | a compile error - no way out |
| a break inside a nested loop / a match only | none | any | a compile error - that break ends the inner one |
| break / return / exit(n) / `break outer` | none | 1,000,000 (default) | runs; stops with a LoopLimitError past 1,000,000 |
| break / return | none | 0 | runs; nothing added |
| break / return | none | 50, maxIterations 30 | the smaller: past 30 passes |
| - | `check >= N` / `check loopCounter >= N` | any | ends at N; nothing added |
| - | `check total >= 100` | 1,000,000 | a warning; ends when true, or a LoopLimitError |
| - | `check limit < 3`, `limit` never changed | any | a compile error (any loop) |
| - | `check xs[0] == 9`, `xs` passed to a call | any | allowed - the call may change it |

* **do-while** (Task 61.3, D.231) - the body runs at least once

```fusion
do
    guess = ask()
while guess != secret
with
    check >= 10                      // the with part after the condition - its checks run before it
```

* `continue` goes to the condition (after the checks); `break`, `outer: do`, `loopCounter` as in any loop
* Braces: `do { ... } while cond`. A `do` without its `while` is a parse error
* The condition can't see the body's own variables (as in C and Java) - it reads what is declared before the loop

* **The `...` Operator**

Description: Multi-purpose operator for ranges, spreads, and variadic arguments.

**Use 1: Range in Loops**
```
// Simple range
for i in 1...100
    processItem(i)
end loop

// Range with step
for x in 0...360...45
    drawAngle(x)  // 0, 45, 90, 135, 180, 225, 270, 315, 360
end loop

// Create array from range
int[] numbers = [1...10]  // [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
```

**Use 2: Variadic Functions**
```
int function sum(int... numbers)
    int total = 0
    for num in numbers
        total += num
    end loop
    return total

// Call with any number of arguments
int result = sum(1, 2, 3, 4, 5)  // 15
int result2 = sum(10, 20)         // 30
```

**Use 3: Array Spread**
```
int[] arr1 = [1, 2, 3]
int[] arr2 = [4, 5, 6]

// Spread into new array
int[] combined = [...arr1, ...arr2]  // [1, 2, 3, 4, 5, 6]

// Spread in function call
int total = sum(...combined)
```

**Use 4: Rest Parameters**
```
void function logMessage(string level, string... messages)
    for msg in messages
        print("[{level}] {msg}")
    end loop

// Usage
logMessage("INFO", "Starting", "Loading", "Complete")
```

* **Loop checks** (Task 56, D.214-D.220)

A loop's checks are written in a `with` part after its body, and run after each pass, in order. A check is not for
normal program control - only for what may affect the loop: a limit reached, an unhealthy system, a shutdown. It can
also serve as a debug or progress tool.

```fusion
while processing                     // indent style
    doWork()
with
    check 100                        // no condition: every 100th pass - a hook, the loop carries on
        print("{loopCounter} passes")
    check 50 not isHealthy()         // a condition, tested every 50th pass: true - the block, then the loop ends
        print("unhealthy")
    check >= 100000                  // the passes so far
        print("too many passes")

while processing {                   // braces
    doWork()
} with {
    check >= 100000 { print("too many passes") }
}

while processing                     // End style
    doWork()
end loop with
    check >= 100000
        print("too many passes")
```

| Form | Runs | When it fires |
|---|---|---|
| `check` | every pass | its block runs; the loop carries on |
| `check 20` | every 20th pass | its block runs; the loop carries on |
| `check not isHealthy()` | every pass | true: its block runs, then the loop ends |
| `check 50 not isHealthy()` | every 50th pass | true: its block runs, then the loop ends |
| `check >= 10000` (`>`, `==`) | every pass | the passes so far reach it: its block runs, then the loop ends |
| `check InterruptSignal.Stop`, `check interrupt(signal, data)` | at the loop's safe point | with Task 42's interrupts (42.26, 42.27) |

* Inside a check's block: `break` and `continue` are errors (the check ends the loop by itself); `return` leaves the
  function; `exit loop outer` leaves an outer loop too (D.215, D.219)
* `loopCounter` - the pass count (1 in the first pass), in the body and the checks; read only, a name kept by the
  compiler; nested loops `loopCounter[0]` the outermost in the function, `[1]` the next - alone it is `[0]`; each
  function call its own (D.235, Task 61.1b - was `loop.count`, D.217)
* `[safety] maxIterations` (default 0 = no limit - D.218): a `while` or `loop` that passes it stops with a
  LoopLimitError (a built-in error a `catch` can handle) naming its line and the limit - never a silent stop; a `for`
  over a range or a collection ends by itself and has no limit; a loop with its own `check >= N` uses that instead
* Nothing is added by itself (D.220): a loop gets a pass counter only when it has checks, or when maxIterations is
  above 0. There is no RAM / CPU monitoring and no `#[...]` attribute; Ctrl+C and a shutdown come with the
  interrupts (Task 42)

**The truth table (Rule 4c)** - each row a test in tests/test_loop_checks.py:

| Case | Result |
|---|---|
| `check` / `check N`, any block style | the block every pass / every Nth; the loop carries on |
| `check cond` true / false | the block, then the loop ends / nothing |
| `check N cond` - on an Nth pass true / not an Nth pass | the block, then the end / not tested |
| `check >= N` / `> N` / `== N` | ends when the passes so far reach it |
| a condition that reads a null (Rule 4b) | a NullError a `catch` handles; with `?.` / `??` it runs on |
| `break` / `continue` in a check | a compile error |
| `return` in a check | leaves the function |
| `exit loop` / `exit loop outer` in a check | leaves this loop / the outer one |
| `break outer` / `continue outer` in the body | leaves / continues the outer loop |
| an unknown label | a compile error |
| maxIterations 0 / above 0 - a `while` past it | nothing / a LoopLimitError |
| maxIterations above 0 - a `for` over a range | no limit |
| maxIterations above 0 - a loop with `check >= N` | its own check, not the limit |

**`loopCounter` (D.235) - each row a test in tests/test_loop_counter.py:**

| Loops nested | Written | In | Reads |
|---|---|---|---|
| 1 | `loopCounter` | the body / a check | the loop's passes |
| 2 | `loopCounter[0]` / `loopCounter` | the inner body | the outer loop's passes |
| 2 | `loopCounter[1]` | the inner body | the inner loop's passes |
| 3 | `loopCounter[2]` | the innermost body | the innermost loop's |
| 2 | `check >= N` | the inner loop's check | the inner loop's own passes |
| 2, one after another | `loopCounter` | each body | each counts from 1 |
| a function called in a loop | `loopCounter` | its own loop | its own passes - [0] its own outermost |
| recursion | `loopCounter` | each call | each call's own |
| a lambda in a loop | `loopCounter` | the lambda | an error - a frame of its own, no loop around |
| 1 | `loopCounter[1]` / `loopCounter[j]` | the body | an error - past the loops / not a written number |
| none | `loopCounter` | anywhere | an error - use it inside a loop |
| - | `int loopCounter`, a parameter, field, function, loop variable | - | an error - a kept name |
| - | `loopCounter = 1` | - | an error - read only |

---

### Worked out while compiling: constants and `assert` (Task 62, D.237, D.238)

comptime in Fusion (Task 59.4, D.237-D.240) - four levels: 1 constants and 2 `assert` built; 3 your own functions run
while compiling - after self-hosting, behind `[compile] comptime` (D.239, Task 60.7); 4 making types or code -
rejected (D.240).

* **Constants** - a module `const` of a whole-number or bool type made only of written values and other consts is
  worked out by the compiler (the C gets the value). An array's size may name one: `int[BUFFER]`, `int[ROWS][COLS]`
* **`assert cond, "message"`** - the message is optional, written text

| Case | Result |
|---|---|
| `const int B = 4 * KB` | 4096 in the C |
| `const byte B = 200 + 100`, `const int Z = 5 / 0` | a compile error - past the type / divided by 0 |
| `const int S = seven()` | worked out when the program starts (as before) |
| `int[N]` with `N` a const 1 or more / 0 / a variable / unknown | the size / an error / an error / an error |
| `assert` of constants, true | nothing in the C |
| `assert` of constants (a setting too), false | a compile error with its message - in every build mode |
| `assert` reading a variable, `[build] mode = "debug"` (default) | checked while running - an AssertionError |
| the same in a function | the error passes to its caller, as any error |
| the same, `[build] mode = "release"` | left out - its condition is not run |
| `assert "yes"` / a message that isn't written text | a compile error |

---

### Loop Labels

Description: Named loops for nested break / continue (D.219).

```fusion
outer: for x in 0...9
    for y in 0...9
        if grid[x][y] == target
            print("Found at ({x}, {y})")
            break outer
```

[< 061 Enums](061-Enums.md) | [Index](index.md) | [080 Null >](080-Null.md) <!-- nav -->
