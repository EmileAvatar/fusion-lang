# Fusion Syntax Reference - what works today

A showcase: one short example per **implemented** feature. Every ` ```fusion ` block is a
complete program that `python check.py` compiles and runs, so this file can't drift from the
compiler. The marker above each block (`<!-- example: name | task: N | folder: X -->`) names the program
`python check.py --build-examples` writes to `examples/X/` (a numbered topic folder, such as `01_basics`). Planned features are listed in `files/FEATURES.md`; the full design is in
`files/fusion-language-spec.md`.

When a feature ships, add its example here (Auto-Update Policy in `CLAUDE.md`).

---

#### Hello, functions and the three block styles

<!-- example: syntax_functions_and_blocks | task: 01-04 | folder: 01_basics -->
```fusion
// Return type first. One-line functions use ':'
int function add(int a, int b) : a + b

// 1. Indentation
int function bigger(int a, int b)
    if a > b
        return a
    return b

// 2. Braces
int function smaller(int a, int b) {
    if a < b {
        return a
    }
    return b
}

// 3. End keywords
void function main()
    print("Hello, Fusion!")
    print("{@1} {@2} {@3}", add(2, 3), bigger(4, 9), smaller(4, 9))
End function
```

`print` always ends the line it prints (there is no separate `println` yet).

#### Variables, constants, control flow

<!-- example: syntax_variables_and_control_flow | task: 08 | folder: 01_basics -->
```fusion
void function main()
    int count = 0
    float price = 2.5
    bool ready = true
    char grade = 'A'
    const int LIMIT = 3

    while count < LIMIT
        count = count + 1
    for i in range(0, 10, 2)
        if i == 4
            continue
        if i == 8
            break
        print("i = {i}")
    if ready and not (price > 5.0)
        print("count {count}, grade {grade}, ready {ready}")   // a bool prints as true / false
```

#### Loop checks and labels (Task 56)

<!-- example: syntax_loop_checks | task: 56 | folder: 01_basics -->
```fusion
bool function healthy(int load) : load < 70

void function main()
    // a label: break or continue an outer loop (D.219)
    outer: for row in 1...3
        for col in 1...3
            if col == row
                continue outer
            print("{row},{col}")

    // the with part: checks after each pass, in order (D.214)
    int load = 0
    while true
        load = load + 9
    with
        check 3                         // no condition: every 3rd pass - the loop carries on
            print("pass {loopCounter}: load {load}")
        check 2 not healthy(load)       // a condition, tested every 2nd pass: true - its block, then the end
            print("overloaded at {load}")
        check >= 100                    // the passes so far - a limit of its own

    // a check can leave an outer loop too
    found: for x in 1...5
        for y in 1...5
            int product = x * y
        with
            check x * y == 12
                print("12 = {x} x {y}")
                exit loop found
```
A check with a condition (or `>= N` / `> N` / `== N` on the passes so far) runs its block, then the loop ends -
`break` and `continue` aren't allowed in it, `return` is. Without a condition it is a hook - every pass, or every Nth -
and the loop carries on. `loopCounter` is the pass count (below). In braces: `} with { check ... { } }`; in End style:
`end loop with`. `[safety] maxIterations = N` (default 0 - no limit) stops a `while` past N passes with a
LoopLimitError a `catch` can handle; a `for` over a range or a collection has no limit, and a loop with its own
`check >= N` uses that (D.218).

#### `loop`: no condition of its own (Task 61.2)

<!-- example: syntax_loop | task: 61.2 | folder: 01_basics -->
```fusion
int function firstSquareOver(int limit)
    int n = 0
    loop
        n = n + 1
        if n * n > limit
            return n                        // a return ends it

void function main()
    int total = 0
    loop
        total = total + 7
        if total > 30
            break                           // a break only: [safety] loopLimit is added, just in case
    print("total {total}")
    loop
        total = total - 3
    with
        check >= 4                          // a sure end - nothing added
            print("after {loopCounter} passes: {total}")
    int n = firstSquareOver(50)
    print("first square over 50: {n}")
```
A `loop` needs a way out - a break, return, exit loop, exit(n) or a check - else it is a compile error. Without a
sure end (`check >= N`, or a check on its `loopCounter`) the compiler adds `[safety] loopLimit` (default 1,000,000 -
a LoopLimitError past it; 0 turns it off); a check on another value gets a warning, as it may never be true
(D.230, D.233, D.234). A check reading only variables the loop never changes is an error in any loop.

#### do-while: the body runs at least once (Task 61.3)

<!-- example: syntax_do_while | task: 61.3 | folder: 01_basics -->
```fusion
void function main()
    int n = 10
    do
        print("runs once: {n}")             // the condition is tested after the body
    while n < 5

    int k = 0
    do
        k = k + 1
        if k == 2
            continue                        // goes to the condition
        print("k {k}")
    while k < 4
    with
        check 2                             // the with part comes after the condition, its checks before it
            print("pass {loopCounter}")

    int b = 0
    do {
        b = b + 1
    } while b < 3
    print("b {b}")
```
`do` body `while cond` (D.231): the body runs once, then the condition decides each next pass. `break`, labels
(`outer: do`), `loopCounter` and the `with` part as in any loop; `[safety] maxIterations` counts it as a `while`.

#### `elif`: another way to write `else if` (Task 66.4)

<!-- example: syntax_elif | task: 66.4 | folder: 01_basics -->
```fusion
void function main()
    for n in [3, 7, 20]
        if n < 5
            print("{n} is small")
        elif n < 10                         // the same as else if
            print("{n} is middle")
        else
            print("{n} is big")
    int k = 7
    if k == 1 {
        print("one")
    } elif k == 7 {                         // in braces too, and before End if
        print("seven")
    }
```
`elif` is `else if` in every block style (D.248) - use whichever reads better; `match` / `switch` for a list of values.

#### `loopCounter`: every loop's pass count (Task 61.1b)

<!-- example: syntax_loop_counter | task: 61.1b | folder: 01_basics -->
```fusion
long function lastPass()
    long last = 0
    for i in 0...2
        last = loopCounter                  // this function's own loops: its [0]
    return last

void function main()
    for row in 1...2
        for col in 1...3
            long r = loopCounter[0]         // the outermost loop
            long c = loopCounter[1]         // the one inside it
            print("pass {r}.{c}")
        with
            check >= 2                      // a check's >= N counts its own loop
                print("row {row} stops at col {col}")
    long n = lastPass()
    print("lastPass {n}")
```
Every loop has `loopCounter`, made by the compiler: 1 in the first pass, read only, a name nothing else may use.
With loops nested, `loopCounter[0]` is the outermost in the function and `loopCounter` alone is `[0]`; each function
call has its own (D.235). A loop gets a counter only when something reads it (D.220).

#### Ranges: `1...10` in a loop and in a match

<!-- example: syntax_ranges | task: 33.2f | folder: 01_basics -->
```fusion
string function grade(int score)
    match score
        case 90...100                       // both ends included
            return "A"
        case 80...89, 79
            return "B"
        else
            return "C"

void function main()
    int total = 0
    for i in 1...10                         // 1 to 10 - the same as range(1, 11)
        total = total + i
    print("{total}")                        // 55
    int n = 3
    for i in 0...n - 1                      // any whole-number values
        print("{i}")                        // 0 1 2
    for i in 10...0 step -5                 // a step; a negative one counts down
        print("{i}")                        // 10 5 0
    char c = 'q'
    string kind = match c
        'a'...'z' : "lower"                 // characters too
        'A'...'Z' : "upper"
        else : "other"
    print("{@1} {@2}", grade(95), kind)     // A lower
    // Decimals and money (47.6) - [ranges] decimals = true in settings.toml
    double last = 0.0
    for x in 0.0...1.0 step 0.1             // each value start + n * step - nothing drifts
        last = x
    print("{@1}", last == 1.0)              // true - adding 0.1 ten times gives 0.9999999999999999
    decimal price = 1.50
    for d in price...2.50 step 0.25         // exact
        print("{d}")                        // 1.50 1.75 2.00 2.25 2.50
    money lo = money(0.00, "ZAR", "R")
    money hi = money(1.00, "ZAR", "R")
    for m in lo...hi step 0.50
        print("{m}")                        // R0.00 R0.50 R1.00
    double t = 0.72
    match t                                 // ranges in a match on a double - a test, never ==
        case 0.0...0.49
            print("low")
        case 0.5...1.0
            print("high")                   // high
        else
            print("out of range")
```
`a...b` counts from a to b, both ends included - `range(a, b + 1)`; the end and the step are worked out once,
before the first turn. `step` (D.170) - a word only after a range, so a variable may still be called step: only the
values within the range run - `0...13 step 5` gives 0 5 10, with a warning that 5 doesn't land on 13
(`[ranges] strictStep = true` makes it an error); a negative step counts down (`10...0 step -2`). A step of 0 is a
compile error when written, a RangeError while running when it comes from a value - a loop that never ends can't be
made. Numbers written against the step's way (`10...1`, `1...10 step -2`) are an error that says what to write;
from values such a range runs no turns, as `range` does. `range(a, b, step)` leaves b out and counts down with a
negative step. A case `0...9` matches whole numbers or characters from its first end to its last; it may not
overlap another case.

Ranges over a float, double, decimal or money (Task 47.6) are turned on by `[ranges] decimals = true` - off, such a
range is an error saying how. The range takes the widest kind of its parts (money, decimal, double, float); each
value is start + n * step, worked out from its count, so `0.0...1.0 step 0.1` ends on 1.0 exactly; decimal and money
ranges are exact, and money's currencies must agree (a CurrencyError). The step must be written (`[ranges]
stepRequired`; false uses `defaultStep`, 0.1), and may be no finer than `[ranges] rangeMaxStep` places (3 - 0.001):
written, finer is a compile error, from a value a RangeError. A step that misses the end warns, as above. In a match
on a float or double, cases are ranges only (`case 0.0...0.49`) - a test, never `==`; they may not overlap, and an
else is required.

#### Arithmetic: + - * / and %

<!-- example: syntax_arithmetic | task: 65 | folder: 01_basics -->
```fusion
void function main()
    int a = 17
    int b = 5
    int sum = a + b                         // 22
    int difference = a - b                  // 12
    int product = a * b                     // 85
    int quotient = a / b                    // 3 - two whole numbers give a whole number
    int remainder = a % b                   // 2 - what is left over
    print("{sum} {difference} {product} {quotient} {remainder}")

    int down = -17 / 5                      // -3: division rounds toward zero
    int left = -17 % 5                      // -2: the remainder has the sign of the left side
    int order = 2 + 3 * 4 - 8 / 2           // 10: * / % first, then + -
    print("{down} {left} {order}")

    double exact = 17.0 / 5.0               // 3.4 - a double keeps the fraction
    double part = 7.5 % 2.0                 // 1.5 - % works on doubles too
    print("{exact} {part}")

    int zero = 0
    try
        int never = a / zero                // dividing a whole number by 0
    catch DivideByZeroError e
        print("{e}")
    try
        int big = 2147483647
        int tooBig = big * 2                // too big for an int
    catch OverflowError e
        print("{e}")
```
`/` on two whole numbers gives a whole number, rounded toward zero, and `%` gives what is left over, with the sign of
the left side - as in C, Java and C#. A `double` keeps the fraction, and `%` works on it too. Whole-number arithmetic is
checked: dividing by 0 is a DivideByZeroError, and a result too big for its type is an OverflowError - both errors a
`catch` can handle, never a wrong number (`[numbers] overflowWrap = true` makes + - * wrap around instead).

#### Compound assignment, `++` / `--` and `**` power (Task 66.1-66.3)

<!-- example: syntax_compound_power | task: 66.1 | folder: 01_basics -->
```fusion
void function main()
    int count = 10
    count += 5                              // count = count + 5: 15
    count -= 3                              // 12
    count *= 2                              // 24
    count /= 5                              // 4 - whole numbers stay whole
    count %= 3                              // 1
    count++                                 // 2 - a statement on its own line, never inside an expression
    count--                                 // 1
    print("count {count}")

    string name = "Ann"
    name += "!"                             // a string appends
    int[3] scores = [1, 2, 3]
    scores[1] += 10                         // an element, a field or a Map entry too
    print("{name} {@1}", scores[1])

    int kilo = 2 ** 10                      // 1024 - power, whole numbers give a whole number
    int tower = 2 ** 3 ** 2                 // 512 - right to left: 2 ** 9
    int minus = -2 ** 2                     // -4 - ** before the minus
    double root = 2.0 ** 0.5                // a double on either side gives a double
    kilo **= 2                              // 1048576
    print("{kilo} {tower} {minus} {root}")

    int big = 2147483647
    try
        big += 1                            // checked as big = big + 1
    catch OverflowError e
        print("{e}")
    int ten = 10
    try
        int never = ten ** 20               // too big for an int
    catch OverflowError e
        print("{e}")
```
Each compound form is the long one - `count += 5` is `count = count + 5` - checked the same way: an OverflowError when
the result doesn't fit, a DivideByZeroError for `/= 0` and `%= 0`; on a `short` or `byte` the result goes back to its
type, checked (D.247). `++` / `--` work on whole numbers only, as statements. The target is read twice, so one that
calls a function (`a[next()] += 1`) is an error - written in full. `**` is above `*` and unary minus and groups right to
left, as in maths and Python; a whole number to a negative power is a fraction - a compile error when written, an
ArithmeticError while running; write a double (`2.0 ** -1`) (D.245).

#### Module variables and constants: shared by a module's functions

<!-- example: syntax_module_variables | task: 44.1 | folder: 01_basics -->
```fusion
const int LIMIT = 3                       // a module constant
int count = 0                             // a module variable - every function sees it
List<string> log = []                     // freed when the program ends

void function note(string what)
    count = count + 1
    log.add(what)

void function main()
    for i in range(0, LIMIT)
        note("step {i}")
    print("{count} steps: {@1}", log.join(", "))
```
They are set in the order written, before `main`'s own code; an initializer may use the
functions and the module variables above it. `public` lets other modules use one
(`stats.total`). A name inside a function can't hide a module variable. `[modules] variables =
false` in `settings.toml` turns module variables off (constants stay allowed).

#### Constants worked out while compiling, and `assert` (Task 62)

<!-- example: syntax_constants | task: 62 | folder: 01_basics -->
```fusion
const int KB = 1024
const int BUFFER = 4 * KB                   // worked out while compiling: 4096
const int ROWS = 2
const int COLS = ROWS + 1

int function half(int n)
    assert n % 2 == 0, "an even number"     // checked while running (a debug build)
    return n / 2

void function main()
    assert BUFFER <= 65536, "the buffer must fit a page"   // all constants: checked while compiling
    int[BUFFER] data                        // an array's size may name a const
    int[ROWS][COLS] grid
    data[4095] = 1
    grid[1][2] = 5
    int size = data.length
    print("buffer {BUFFER}, data holds {size}")
    int h = half(8)
    print("half of 8 is {h}")
    try
        int odd = half(3)
        print("{odd}")
    catch AssertionError e
        print("caught: {e}")
```
A `const` made only of written values and other consts is worked out by the compiler (D.237) - a value past its
type (`const byte B = 200 + 100`) or a division by 0 is a compile error. A const made by a call is still worked out
when the program starts. `assert cond, "message"` (D.238): when everything in it is a constant (consts, settings,
written values) the compiler checks it - a false one is a compile error; otherwise it is checked while the program
runs, an AssertionError a `catch` can handle. `[build] mode = "release"` leaves the running asserts out - their
condition isn't run at all, so an assert never does the program's work.

#### Shadowing: a name already used further out

With `[source] shadowing = true` in settings.toml (tests/test_shadowing.py runs it):

```text
int total = 10                          // a module variable

class Orders
    public int total = 100              // a field

    public int function sum(int[] numbers)
        int total = 0                   // [source] shadowing = true: hides the field and the module's
        for num in numbers
            total = total + num         // the nearest - this local
            this.total = this.total + num   // the object's field
            ::total = ::total + num     // the module's variable
        return total
```
A variable, parameter or loop variable with the name of one further out - an outer block, a parameter, a field, a
module variable or constant - is a compile error by default, naming where the other is (D.200). With `[source]
shadowing = true` it is allowed: a name means the nearest - this block, the blocks around it, the parameters, the
fields, the module. `this.total` reaches the object's field and `::total` the module's variable; a hidden outer
local can't be reached (rename one), as in Java and C#.

#### Default parameters and named arguments

<!-- example: syntax_defaults_and_named_args | task: 18.2.2 | folder: 02_functions -->
```fusion
void function greet(string name = "World", int times = 1)
    for i in range(0, times)
        print("Hello, {name}!")

int function sub(int a, int b) : a - b

void function main()
    greet()                      // defaults filled in
    greet("Fusion", 2)
    greet(times = 1)             // named: skip any parameter with a default
    print("{@1}", sub(b = 5, a = 3))   // any order, unnamed ones first
```

#### Interpolation and `{@N}` placeholders

<!-- example: syntax_interpolation | task: 18.2.2b | folder: 03_strings -->
```fusion
void function main()
    string name = "Ada"
    int age = 36
    print("{name} is {age}")                       // a name or a field path inside {}
    print("{@2}, {@1}!", "World", "Hello")          // any order, repeatable
    print("100% sure")                              // % is printed as-is
    string line = "{name} is {age}"                // a {...} string is a value anywhere
    string greeting = format("{@2}, {@1}!", "World", "Hello")   // format = print's text
    print(line + " / " + greeting)
    print("\{name\} is written as \{name\}")      // \{ \} - a brace as text: {name} is written as {name}
```

#### Documentation comments and regions: `/** ... */`, `#Region`

<!-- example: syntax_doc_comments | task: 69.2 | folder: 02_functions -->
```fusion
#Region Maths
/**
 * Adds two numbers.
 * @param a the first
 * @param b the second
 * @return the sum
 * @example
 *   int s = add(1, 2)     // 3
 */
int function add(int a, int b) : a + b

/** The larger of two numbers. */
int function larger(int a, int b) : (a > b) ? a : b

/** WHY: a loop, not recursion - a large n would overflow the stack. */
int function total(int n)
    int sum = 0
    for i in 1...n
        sum += i
    return sum
#End Region

void function main()
    // TODO: read the numbers from a file
    int s = add(1, 2)
    int big = larger(4, 9)
    int t = total(4)
    print("{s} {big} {t}")
```
A documentation comment `/** ... */` goes right above a declaration - a function, class, field, property or
method (D.281); its text, then `@param name what`, `@return what`, `@example` (the lines after it). An editor shows
it; where a parameter has no `@param`, its type and name are shown. `python main.py prog.fusion --docs` writes
`prog.docs.md` from them, `--interface` lists them; an `@param` naming no parameter is a warning (`[docs]
checkParams = false` turns it off). `#Region <name>` / `#End Region` mark a section an editor can fold - any case
(`#region`, `#endregion`; Fusion writes Region), nested; one never closed is a warning; nothing else changes (D.282).
Comment levels (D.284): a doc comment starting `WHY:` - a decision - goes in a "Why" part of `--docs`;
`python main.py prog.fusion --todo` lists every `// TODO`, `@todo` and `@deprecated` with file and line.

#### String templates: `template string greet = "Hello {@1}"`

<!-- example: syntax_templates | task: 29.3 | folder: 02_functions -->
```fusion
const string SHOP = "Ann's Cafe"
template string welcome = "Welcome to {SHOP}, {@1}!"     // works like a function

void function show((string) -> string line, string who)
    print(line(who))

void function main()
    string city = "Paris"
    template string greet = "Hello {@1}, you are {@2} - {city}"
    print(greet("Ann", 30))             // {@1} {@2} filled; {city} read when called
    city = "Rome"
    print(greet("Bob", 2))
    print(welcome("Cy"))
    show(welcome, "Di")                 // passed where a function type is written
```

#### Numbers as conditions: `if count` (`[conditions] numbers`)

<!-- example: syntax_number_conditions | task: 30.9 | folder: 01_basics -->
```fusion
void function main()
    int count = 3
    int errors = 0
    int found = -1                       // "not found"
    bool ready = true
    if count and ready                   // count > 0 - the default, "positive"
        print("go")
    if not errors
        print("no errors")
    if found                             // -1 is false with "positive" (true with "nonzero")
        print("found")
    else
        print("not found")
    int left = 3
    while left                           // while left > 0
        left = left - 1
    print("{left}")                      // bool b = count stays an error: write count > 0
```

#### The conditional operator: `(condition) ? a : b`

<!-- example: syntax_conditional | task: 30.7 | folder: 01_basics -->
```fusion
void function main()
    int count = 7
    string size = (count > 5) ? "big" : "small"      // one line, gives a value
    int band = (count > 100) ? 3 : (count > 5) ? 2 : 1
    print("{size} {band}")
    print((count % 2 == 0) ? "even" : "odd")          // only the chosen value runs
```

#### Long lines: a line break inside `( )` or `[ ]` continues the line

<!-- example: syntax_long_lines | task: 44.3 | folder: 01_basics -->
```fusion
int function total(int a, int b, int c) : a + b + c

void function main()
    int[] scores = [10,
                    20,
                    30]
    print("{@1} + {@2} + {@3} = {@4}",
          scores[0],
          scores[1],
          scores[2],
          total(scores[0],
                scores[1],
                scores[2]))
```

#### A call chain over lines: a line starting with `.` continues the one before

One call per line is the preferred style (D.250). A line that starts with `.name` or `?.name` continues the line
before it - no brackets needed (Q.138 A, D.271); `...` and `.5` never do.

<!-- example: syntax_chain_lines | task: 70.8 | folder: 01_basics -->
```fusion
void function main()
    string text = "  ann lee  "
    string name = text.trim()              // one call per line
        .toUpper()
        .replace("ANN", "Ann")
    print(name)                            // Ann LEE
```

#### Generic functions: one function for many types

<!-- example: syntax_generics | task: 33.2a | folder: 09_generics -->
```fusion
T function first<T>(List<T> items) : items[0]               // the type parameters after the name
T function last(List<T> items) : items[items.len() - 1]     // also accepted: T, K, V (and T1, K2) in a signature
V function valueOf<K, V>(Map<K, V> m, K key) : m[key]       // Key and Value
T1 function second<T, T1>(List<T> a, List<T1> b) : b[0]    // several types - the result may be any of them

struct Pair<A, B>                                           // a generic struct (33.2b)
    A first
    B second
    A function left() : first                               // methods too (33.2c)

class Box<T>                                                // a generic class (33.2c)
    T item
    constructor(T item)
        this.item = item
    T function take() : item
    void function put(T x)
        item = x

class Named
    public string name

class Tag<T> inherits Named                                 // a parent and interfaces too (33.3a)
    T value
    constructor(string name, T value)
        this.name = name
        this.value = value

class Garage<T>                                             // no constructor: a List starts empty
    List<T> items
    void function park(T item)
        items.add(item)
    int function count() : items.len()

void function main()
    List<int> numbers = [3, 1, 2]
    List<string> names = ["Ada", "Bo"]
    print("{@1} {@2} {@3}", first(numbers), first(names), last(names))    // 3 Ada Bo - types from the arguments
    print("{@1}", first<int>(numbers))                                    // 3 - or written
    Map<string, int> ages
    ages["Ada"] = 36
    print("{@1} {@2}", valueOf(ages, "Ada"), second(numbers, names))      // 36 Ada
    Pair<int, string> p = Pair(1, "one")                                  // types from the values, or Pair<int, string>(...)
    print("{@1} {@2}", p.first, p.second)                                 // 1 one
    Box<string> b = Box("hat")                                            // T from the constructor's values
    b.put("cap")
    print("{@1} {@2}", b.take(), p.left())                                // cap 1
    Garage<string> g = Garage()                                           // T from the left - written once (33.5)
    g.park("van")
    print("{@1}", g.count())                                              // 1
    Named n = Tag("size", 42)                                             // a Tag<int> where a Named is expected
    print(n.name)                                                         // size
```
A generic function names its types in `<...>` after its name, or uses T, K, V (Type, Key, Value - and T1, K2 ...)
in its signature (D.166); a struct, class or enum can't be named T, K or V. At a call the types come from the
arguments, or are written - `first<int>(numbers)`; where they can't be worked out the error says to write them.
One C function is made for each set of types used (`first__int`, `first__string`) - no run-time cost. Without a
condition a T can be stored, passed, returned, compared with `==` and printed. A generic struct (`struct Pair<A, B>`)
is made once per set of types used too - `Pair<int, string>`; its types come from the values given, or are written;
it works as any struct (copies, `==`, a field of another struct, `List<Pair<int, string>>`). A generic class
(`class Box<T>`) and a generic struct's methods are copied with it - `Box<int>` gets its own `take`, `put` and
constructors; the types come from the constructor's values, or are written (`Box<string>("hat")`); inside its own
methods `Box(...)` and `Box<T>` mean this copy. A generic class may have a parent and interfaces that don't name T
(`class Tag<T> inherits Named implements Printable`) - each copy builds on them; one naming T (`inherits Box<T>`) -
the next section; statics come later (33.3c).
Stored where its type is written - a variable, a field, a parameter, a result - a generic class or struct takes its
types from there: `Garage<string> g = Garage()` (D.171); the arguments are then checked against them
(`Box<Car> b = Box("hat")` - expected Car, got string). With `var` / `let` there is no type on the left: write it.

#### A generic class on a generic parent or interface: `inherits Box<T>`, `implements Collection<T>`

<!-- example: syntax_generic_parents | task: 33.3b | folder: 09_generics -->
```fusion
class Box<T>
    public T item
    constructor(T item)
        this.item = item
    string function kind() : "box"

class Special<T> inherits Box<T>                       // Special<int> builds on Box<int>
    constructor(T item)
        super(item)
    override string function kind() : "special"

class IntBox inherits Box<int>                         // a plain class on a generic parent
    constructor(int n)
        super(n)

class BagIterator<T> implements Iterator<T>
    List<T> items
    int at = 0
    constructor(List<T> items)
        this.items = items
    bool function hasNext() : at < items.len()
    T function next()
        at = at + 1
        return items[at - 1]

class Bag<T> implements Collection<T>                  // a generic collection of your own
    List<T> items
    Iterator<T> function iterator() : BagIterator<T>(items)
    bool function add(T x)
        items.add(x)
        return true
    bool function remove(T x) : false
    int function length() : items.len()
    bool function isEmpty() : items.len() == 0
    bool function contains(T x) : false
    bool function addAll(Collection<T> xs) : false
    bool function removeAll(Collection<T> xs) : false
    bool function keepOnly(Collection<T> xs) : false
    void function clear()
        items.clear()

string function describe(Box<int> b) : format("{@1} {@2}", b.kind(), b.item)

void function main()
    Special<int> s = Special(5)                       // the types written once - on the left
    print(describe(s))                                // special 5 - a Special<int> is a Box<int>
    print(describe(IntBox(9)))                        // box 9
    Bag<string> names = Bag()
    names.add("Ada")
    names.add("Bo")
    foreach (string n in names)
        print(n)                                      // Ada / Bo
```
A generic class may build on a generic one - `inherits Box<T>` (`Special<int>` builds on `Box<int>`, and is one), or
`inherits Box<int>` from a plain class - and answer an interface with its types - `implements Collection<T>`, so a
generic collection of your own works in `foreach` and where a `Collection<int>` is expected. Such a class is copied
before inheritance is worked out, from the types written in the program: write its types where it is used, on the left
is enough (`Special<int> s = Special(5)`); a call alone (`print(Special(5).kind())`) says to write them (33.3b).

#### Statics on a generic class: one set per copy

<!-- example: syntax_generic_statics | task: 33.3c | folder: 09_generics -->
```fusion
class Box<T>
    public static int made = 0                        // one per copy: Box<int>.made, Box<string>.made
    public static T last                              // of the copy's type - an int in Box<int>
    T item
    constructor(T item)
        this.item = item
        made = made + 1                               // inside the class: this copy's own
        last = item
    public static int function count() : made

void function main()
    Box<int> a = Box(1)
    Box<int> b = Box(2)
    Box<string> c = Box("hat")
    print("{@1} {@2}", Box<int>.made, Box<string>.made)       // 2 1
    print("{@1} {@2}", Box<int>.last, Box<string>.last)       // 2 hat
    print("{@1}", Box<int>.count())                           // 2
```
Each copy of a generic class has its own statics (D.173) - written with the types outside the class
(`Box<int>.made`; `Box.made` alone says to write them), by name inside it. `[generics] sharedStatics = true` gives
one set for all copies instead, written `Box.made` - then a static of type T is an error, since one value can't be of
each copy's type.

#### Generic conditions: what a type parameter may be

<!-- example: syntax_generic_conditions | task: 33.2d | folder: 09_generics -->
```fusion
interface Printable
    string function label()

class Vehicle
    public string name
    constructor(string name)
        this.name = name

class Car inherits Vehicle implements Printable
    constructor(string name)
        super(name)
    string function label() : "car {name}"

T function total<T extends Number>(List<T> xs)             // any number type
    T sum = xs[0]                                           // the first item starts it (0 is an int, T may not be)
    for i in 1...xs.len() - 1                               // then the rest: 1 to the last index, both ends included
        sum = sum + xs[i]
    return sum

T function totalToo<T extends Number>(List<T> xs)          // the same with range(start, end) - end left out
    T sum = xs[0]
    for i in range(1, xs.len())                             // 1 to len - 1: range leaves its end out
        sum = sum + xs[i]
    return sum

int function count<T extends int>(List<T> xs) : xs.len()   // only int
string function park<T : Vehicle>(T v) : v.name            // Vehicle or a child of it (':' = extends)
string function show<T extends Vehicle implements Printable>(T v) : v.label()   // both

class Box<T implements Printable>                           // on classes and structs too
    T item
    constructor(T item)
        this.item = item
    string function shown() : item.label()

void function main()
    List<int> ns = [1, 2, 3]
    print("{@1} {@2} {@3}", total(ns), totalToo(ns), count(ns))   // 6 6 3
    print(park(Vehicle("van")))                             // van
    print(show(Car("mini")))                                // car mini
    Box<Car> b = Box(Car("cab"))
    print(b.shown())                                        // car cab
```
A condition sits where the type parameter is named (D.167): `T extends Vehicle` (or `T : Vehicle`) - Vehicle or a
child of it; `T extends Number` - any number type; `T extends int` - only int; `T implements Printable` - only a type
that implements it; several interfaces `<T implements Comparable, Printable>`; both, extends first
`<T extends Vehicle implements Comparable>`. A type that doesn't meet one is a compile error at the use, naming the
type and the condition - `park(Aircraft("x"))`: "'park' <T extends Vehicle>: Aircraft is not Vehicle or a child of it";
`Box<Aircraft>` the same. After `implements`, a name after a comma is one more interface unless it is one capital
letter (with digits) - `<T implements Comparable, K>` starts K. `where` stays reserved.
`[generics] enabled = false` turns them off (D.168).

#### Default type arguments: `class Box<T = string, U = int>`

<!-- example: syntax_generic_defaults | task: 72.8f | folder: 09_generics -->
```fusion
class Box<T = string, U = int>                  // a default after every parameter without one
    public T first
    public U count
    public Box(T f, U c)
        first = f
        count = c

void function main()
    Box b = Box("a", 2)                         // Box alone is Box<string, int>
    print(b.first)
    Box<bool> c = Box<bool>(true, 3)            // T written, U its default - Box<bool, int>
    print("{c.first} {c.count}")
```
- A type parameter may name its default (D.372); one without a default may not follow one with - a parse error
- The class written with fewer types takes the defaults for the rest; a call works its types out as before, and one it
  can't takes its default - so `StateMachine` (strings) and `StateMachine<DoorState, DoorEvent>` are one class

#### Any number of values: `int... numbers`, `T... items`

<!-- example: syntax_variadic | task: 33.2e | folder: 02_functions -->
```fusion
int function sum(int... numbers)                    // the last parameter; a List<int> inside
    int total = 0
    for n in numbers
        total = total + n
    return total

string function joinAll(string sep, string... parts)
    string text = ""
    for p in parts
        if text != ""
            text = text + sep
        text = text + p
    return text

T function firstOf(T... items) : items[0]            // generic - T from the values

void function main()
    int[3] a = [4, 5, 6]
    List<int> xs = [7, 8]
    print("{@1} {@2} {@3} {@4}", sum(1, 2, 3), sum(), sum(a), sum(xs))   // 6 0 15 15
    print(joinAll(", ", "x", "y", "z"))              // x, y, z
    print(firstOf("p", "q"))                         // p
```
A parameter written `int... numbers` takes the values left over at the call: written one by one (none gives an
empty List), one array, or one List - inside the function it is a `List<int>`. It must be the last parameter and
has no default. The values are lent to the call (an object passed this way is still usable after it).
`T... items` works the same in a generic: T comes from the values (all of one type), or the List / array's element;
values of several types that all meet a condition (`<T extends Vehicle>(T... vs)` - a Car and a Bus) make T the
condition's type. `main`'s `string... args` stays an array.

<!-- example: syntax_variadic_pack | task: 33.2e2 | folder: 09_generics -->
```fusion
void function show(T... items)                      // no condition: values of any type each - a pack
    print("{@1} values", items.len())
    for x in items                                   // written out once per value, x of that value's type
        print("{@1}", x)

void function main()
    show(1, "two", 3.5)                              // 3 values / 1 / two / 3.500000
    show(true, 'c')                                  // 2 values / true / c
```
Values of different types with no condition on T make a pack (as C++'s variadic templates): the function is made
once for each combination of types used (`show<int, string, double>`), each value keeping its own type. Inside,
the pack can be looped (`for x in items` - the body written out per value, T that value's type there), counted
(`items.len()`, `len(items)`) or read by a written number (`items[1]`); passing it whole, a computed index, T
outside the loop, T as the result, and `break` / `continue` in that loop are errors that say why. With a condition
(`<T extends int>`) the values must all meet it instead.

#### Lambdas and function values

<!-- example: syntax_lambdas | task: 18.1.3 | folder: 02_functions -->
```fusion
int function apply((int) : int f, int v) : f(v)
int function triple(int x) : x * 3

void function main()
    (int) : int twice = func(int x) : x * 2
    print("{@1} {@2}", apply(twice, 5), apply(triple, 5))   // named functions are values too
```

#### Arrays

<!-- example: syntax_arrays | task: 18.2.4 | folder: 04_arrays -->
```fusion
int function sum(int[] values)          // any size, passed by reference
    int total = 0
    for i in range(0, len(values))
        total = total + values[i]
    return total

int[3] function podium() : [3, 1, 2]    // returned arrays need a size

void function main()
    int[] scores = [10, 20, 30]         // size from the literal
    float[3] buffer                     // zero-filled
    int[] none                          // empty - size 0
    int also[] = [4, 5]                 // the same as int[] also - brackets after the name
    fixed int[3] top = [3, 2, 1]        // fixed: never another size (top = [1, 2] is an error)
    scores[0] = 99
    int[3] p = podium()
    print("{@1} {@2} {@3} {@4} {@5} {@6}", sum(scores), len(scores), buffer[0], p[0], none.length, top[0])
    try
        scores[5] = 1                       // every index is checked: an IndexError
    catch IndexError e
        print("{e}")
```

#### A one-slot array read as a value (Task 61.1a)

<!-- example: syntax_one_slot_array | task: 61.1a | folder: 04_arrays -->
```fusion
int function twice(int n) : n * 2

void function main()
    int[1] best = [7]                       // one slot, written int[1]
    int next = best + 1                     // read as best[0] wherever one value is expected
    print("best {best}, next {next}, twice {@1}", twice(best))
    best[0] = 10                            // a write names the slot - `best = 10` is an error
    if best > 9
        print("now {best}")
```
Only an array of one dimension whose size is written as 1; reading only (D.236). An `int[]` that happens to hold one
value, a growable `int:[1]` and an `int[1][1]` still need `[0]`; an array parameter (`int[] a`) takes the array itself.
`loopCounter` uses the same rule (Task 61.1b).

#### The `Array` class: every array acts as an object

<!-- example: syntax_array_class | task: 45.1 | folder: 04_arrays -->
```fusion
struct Point
    int x
    int y

void function main()
    int[] scores = [10, 20, 30]
    print("{@1}", Array.length(scores))     // 3 - through the Array class
    print("{@1}", scores.length)            // 3 - the same, as a method of the array
    List<int> copy = Array.toList(scores)   // the same as scores.toList()
    copy.add(40)
    print("{@1} {@2}", copy.len(), scores.length)   // 4 3 - the array is unchanged
    Point[] pts = [Point(1, 2), Point(3, 4)]
    print(Array.toCSV(pts, ";"))            // the same as pts.toCSV(";")
```
Every array acts as if it were an object of the built-in `Array` class (D.142): `Array.length(a)`,
`a.length`, `a.length()`, `a.len()` and `len(a)` are one call. Its methods today: `length` (`len`),
`toList`, `toCSV`. `Array` is a built-in name - a struct, class or enum can't take it.

#### Copying a part: `copyPart` / `copyPartAt`

<!-- example: syntax_array_copy_part | task: 45.5 | folder: 04_arrays -->
```fusion
void function show(int[] xs)
    foreach (int x in xs)
        write("{x} ")
    print("|")

void function main()
    int[] some = [20, 30, 40]
    show(some.copyPart(1, 2))           // 30 40 |    - start, count
    show(some.copyPart(1, 9))           // 30 40 |    - a count past the end stops there
    show(some.copyPartAt(0, 1))         // 20 30 |    - start, end - the end included
    show(some.sliceAt(2, 0))            // 40 30 20 | - start after end: reversed
    try
        show(some.slice(3, 1))          // a start outside: an IndexError
    catch IndexError e
        print("{e}")
    List<string> names = ["a", "b", "c"]
    List<string> last = names.copyPart(1, 2)      // Lists the same: a new List
    print("{@1}", last.len())           // 2
```
Both copy and leave the original unchanged (D.046); `slice` / `sliceAt` are quick typing for them.
Positions count from 0. An array gives a new array (on the heap - `int:[] g = a.copyPart(0, 2)` makes it
growable), a List a new List; a string is copied, an object shared.

#### Arrays of 2 and 3 dimensions

<!-- example: syntax_many_dims | task: 45.12a | folder: 04_arrays -->
```fusion
void function main()
    int[2][3][4] cube                   // 2 rows x 3 columns x 4 depth - also int[2],[3],[4] cube
    cube[1][2][3] = 5                   // row 1, column 2, sheet 3 (from 0)
    cube[0],[1],[2] = 7                 // the same as cube[0][1][2]
    print("{@1} {@2}", cube[1][2][3], cube[0][1][2])            // 5 7
    print("{@1} {@2} {@3}", cube.rows, cube.columns, cube.depth)  // 2 3 4
    print("{@1}", cube.length)          // 4 - the outer dimension first: depth
    int[][] m = [[1, 2, 3], [4, 5, 6]]  // the sizes from the values: 2 rows x 3 columns
    m[1][2] = 60
    print("{@1} {@2} {@3}", m[0][2], m[1][2], m.length)         // 3 60 3
    try
        int r = 5
        print("{@1}", m[r][0])          // each index is checked against its own size
    catch IndexError e
        print("{e}")
```
Up to 3 dimensions in the core - rows x columns x depth (D.143); every row the same length. `length`
gives the outer dimension first - depth, then columns, then rows (`[arrays] order`, D.148); `rows` and
`columns` on 2 and 3 dimensions, `depth` on 3. The array is one block on the stack, laid out in that
order. Views (`cube[1]`, `cube[][2]`), loops over it, passing and copying it come with Task 45.12b-c.

#### Parts of an array - views, and foreach over many dimensions

<!-- example: syntax_many_dims_views | task: 45.12b | folder: 04_arrays -->
```fusion
void function main()
    int[][] m = [[1, 2, 3], [4, 5, 6]]  // 2 rows x 3 columns
    foreach (int[] column in m)         // the outer dimension first: its 3 columns
        foreach (int v in column)       // each column's 2 values, one per row
            write("{v} ")               // 1 4 2 5 3 6
    print("")
    foreach (int v in m[1])             // row 1 - an index left out means all of it
        write("{v} ")                   // 4 5 6
    print("")
    foreach (int v in m[][2])           // column 2 - one value per row
        write("{v} ")                   // 3 6
    print("")
    int[] row = m[0]                    // a copy - numbers and strings copied, objects shared
    row[0] = 9
    print("{@1} {@2} {@3}", row[0], m[0][0], m[1].length)    // 9 1 3
    print("{@1}", m[1][2].length)       // -1 - one slot has no length
```
A part of an array is a **view** (D.149): `cube[1]` (row 1), `cube[][2][1]` (column 2 of sheet 1),
`cube[][][3]` (sheet 3). In a `foreach` it is borrowed - nothing is copied, and writing to it writes
the array; given to a variable it is a copy (`byVal` copies its objects too). `foreach` and `length`
take the outer dimension first: depth, then columns, then rows (`[arrays] order = "rows"`: rows first).

#### toList on arrays of 2 and 3 dimensions

<!-- example: syntax_many_dims_to_list | task: 45.11 | folder: 04_arrays -->
```fusion
void function main()
    int[][] m = [[1, 2, 3], [4, 5, 6]]  // 2 rows x 3 columns
    List<List<int>> columns = m.toList()            // the outer dimension first, as foreach
    print("{@1} {@2}", columns.len(), columns[2][1])        // 3 6 - its 3 columns, 2 values each
    List<int> row = m[1].toList()       // a part: row 1
    print("{@1}", row.len())            // 3
```
`toList()` gives a List of Lists in the loop's order - depth, then columns, then rows (`[arrays] order =
"rows"`: rows first). It is a copy. A List never holds null (D.139): an object or enum slot that is
null is skipped - a column whose slots are all null is an empty List (D.152).

#### A whole array given to a new one

<!-- example: syntax_array_whole_copy | task: 45.12e | folder: 04_arrays -->
```fusion
void function main()
    int[2][3] m = [[1, 2, 3], [4, 5, 6]]
    int[][] copy = byVal m              // a copy - m stays usable
    copy[0][0] = 9
    print("{@1} {@2}", m[0][0], copy[0][0])     // 1 9
    int[2][3] n = m                     // m moves to n - m can't be used after
    print("{@1}", n[1][2])              // 6
    string[3] a = ["x", "y", "z"]
    string[] b = a                      // one dimension the same
    print("{@1}", b[2])                 // z
    n = [[7, 8, 9], [1, 2, 3]]          // replaced - the same shape
    print("{@1}", n[0][0])              // 7
    int[2][2] g = [[1, 2], [3, 4]]
    g = [[5, 6, 7]]                     // another shape - g lives on the heap
    print("{@1} {@2}", g.rows, g.columns)       // 1 3
```
A whole array given to a new one moves, as a List does (D.025): its slots are copied and the old name
can't be used after - use `byVal` for a copy that leaves it usable (objects copied too). The sizes are
taken from the source when left out (`int[][] n = m`); written, they must agree. A whole array of 2 or
3 dimensions is replaced by values, another array or a function's result of the same shape
(`n = [[...]]`, `n = m`, `n = make()`). Given values of another shape, a plain array lives on the heap
(as one-dimension arrays do, 45.10) - it still never grows by itself (`expand` is for `int:[][]`); a
growable array takes any shape. A fixed array is never replaced.

#### toCSV on arrays of plain values

<!-- example: syntax_array_csv | task: 45.11b | folder: 04_arrays -->
```fusion
void function main()
    int[] a = [1, 2, 3]
    print(a.toCSV())                    // 1,2,3 - one line
    int[][] m = [[1, 2, 3], [4, 5, 6]]
    print(m.toCSV())                    // a line per row: 1,2,3 then 4,5,6
    print(m.toCSV(";", "#", " | "))     // 1;2;3 | 4;5;6
    print(m.toCSV(lineDelimiter = "/")) // 1,2,3/4,5,6
    int[2][2][2] c                      // rows x columns x sheets
    c[0][0][1] = 5
    print(c.toCSV())                    // 0,0#5,0 then 0,0#0,0 - the sheets side by side
    string[] s = ["a", "b,c", "say \"hi\""]
    print(s.toCSV())                    // a,"b,c","say ""hi""" - the CSV rules
```
`toCSV(primaryDelimiter = ",", secondaryDelimiter = "#", lineDelimiter = "\n")` works on any array of
numbers, strings, bools, chars or enums - one dimension, two, three, a part (`m[1].toCSV()`) or a
growable one (D.151). A line per row, the values split by the primary delimiter; on 3 dimensions each
line holds that row of every sheet, the sheets split by the secondary delimiter
(`[arrays] csvManyDimensions = false` makes that a compile error). A value holding a delimiter, a quote
or a line break is wrapped in quotes, a quote inside doubled; a null slot is an empty field (`1,,3`).
A float is written as short as it can be (`1.5`, `2`). Arrays of structs keep the heading-row form below.

#### Growable arrays of 2 and 3 dimensions: `expand`

<!-- example: syntax_many_dims_growable | task: 45.12d | folder: 04_arrays -->
```fusion
void function main()
    int:[][] g = [                      // growable - also int:[2][3] g or int[[2],[3]] g
        [1, 2, 3],
        [4, 5, 6]]
    g.expand(Dimension.ROWS, 1)                   // a warning: every slot is copied - now 3 x 3
    print("{@1} {@2} {@3}", g.rows, g[2][0], g[1][2])          // 3 0 6
    g.expand(Dimension.COLUMNS, 2)                // 3 x 5 - two new columns at the right of every row
    g[2][4] = 9
    print("{@1} {@2}", g.columns, g[2][4])                      // 5 9
    int[[2],[2],[2]] cube
    cube[1][1][1] = 7
    cube.expand(Dimension.DEPTH, 1)               // a new sheet at the back - it stays a cube
    print("{@1} {@2}", cube.depth, cube[1][1][1])               // 3 7
```
Only a growable array expands (D.141, D.143) - `int:[2][3]`, `int[[2],[3]]` or `int:[][] g = [...]` (best over
several lines). `expand(Dimension.ROWS / COLUMNS / DEPTH, n)` - the built-in enum `Dimension` - adds n at the end of that
dimension; new slots get the default value (0, "", null). It lives on the heap; slots, parts, `foreach` and
passing it to an `int[][]` parameter work as on any array. Not inside a loop over it; `expand(0, 1)` and a
fourth dimension come with the Collections library.

#### Jagged arrays: each row its own length (`setStorage(Storage.JAGG)`)

<!-- example: syntax_jagged | task: 45.15 | folder: 04_arrays -->
```fusion
void function main()
    int:[][] j = [[1], [2, 3, 4], [5, 6]]
    j.setStorage(Storage.JAGG)                  // right after the declaration (or in its set-up block)
    print("{@1} {@2} {@3}", j.rows, j.columns, j[1].columns)   // 3 0 3 - no row given: 0 columns
    j[0].add(9)                         // one row grows on its own
    j.add([7, 8])                       // a new row
    foreach (int[] column in j)         // columns first (the default order): rows too short skipped
        print("{@1} slots, first {@2}", column.length, column[0])
    int:[][] empty
    empty.setStorage(Storage.JAGG)
    print("{@1} {@2}", empty.rows, empty.columns)              // 0 0 - an array is empty by default
```
A jagged array is a growable array of 2 dimensions whose rows each have their own length (D.144, D.153). It
says so right after it is made - `j.setStorage(Storage.JAGG)`, the next line or in its set-up block (D.147); on a plain
array that is an error. `j.rows` is how many rows, `j[r].columns` one row's length, and `j.columns` - no row
given - is 0 (D.163); `j.length` is an error that says which to use. Only `j[x][y]` outside a row is an
IndexError. `foreach` follows `[arrays] order`: columns first by default (each column a new array from the rows
long enough for it), `order = "rows"` gives each row as it is. A row passes to an `int[]` parameter. Passing
the whole, copying, `toList`, `toCSV`, `==`, `j[][1]` and 3 dimensions come later; `setStorage(Storage.FLAT)` /
`null` is the default (one block), `RECT` comes later (D.164).

#### Functions with arrays of 2 and 3 dimensions

<!-- example: syntax_many_dims_functions | task: 45.12c | folder: 04_arrays -->
```fusion
int function total(int[] values)
    int t = 0
    foreach (int v in values)
        t = t + v
    return t

int function sumAll(int[][] m)          // any size - its sizes come with it
    int t = 0
    foreach (int[] column in m)
        foreach (int v in column)
            t = t + v
    return t

void function setCorner(int[2][3] m)    // exactly 2 x 3 - the caller's array itself
    m[0][0] = 99

int[2][2] function identity()           // returns one of that shape
    int[][] i = [[1, 0], [0, 1]]
    return i

void function main()
    int[][] m = [[1, 2, 3], [4, 5, 6]]
    print("{@1} {@2} {@3}", sumAll(m), total(m[1]), total(m[][2]))   // 21 15 9
    setCorner(m)
    print("{@1}", m[0][0])              // 99
    int[2][2] id = identity()
    int[][] same = [[1, 0], [0, 1]]
    print("{@1}", id == same)           // true - slot by slot, the same shape
```
A parameter `int[2][3] m` takes that shape - the caller's array, by reference; `int[][] m` takes any
size. A part (`m[1]`, `m[][2]`) passed to a parameter is a copy (D.149) - of numbers for now; for
strings or objects copy it into a variable first. `==` needs the same shape (2 x 3 is not 3 x 2).

#### Combining arrays: `a + b + c`

<!-- example: syntax_array_combine | task: 45.4 | folder: 04_arrays -->
```fusion
void function main()
    int[] a = [1, 2]
    int[3] b = [3, 4, 5]
    int[] all = a + b + [6]             // a new array: [1, 2, 3, 4, 5, 6]
    print("{@1} {@2}", all.length, all[5])      // 6 6
    string[] s = ["x", "y"]
    string[] twice = s + s              // the strings are copied
    print("{@1}", twice.length)         // 4
    int:[] grows = a + [7]              // a growable one from it
    grows.add(8)
    print("{@1}", grows.length)         // 4
    List<int> la = [1, 2]
    List<int> lb = la + [3]             // Lists the same: a new List
    print("{@1}", lb.len())             // 3
```
`+` makes a new array from the parts, left to right, all of one type (D.047); the parts are unchanged.
Its size is only known while running, so it lives on the heap (45.10). Items are copied as `slice`
copies them: a string copied, an object shared. An array and a List don't mix - `toList()` first.

#### Replacing an array with another size

<!-- example: syntax_array_resize | task: 45.10 | folder: 04_arrays -->
```fusion
int function total(int[] values)        // any size
    int t = 0
    foreach (int v in values)
        t = t + v
    return t

int[] function firstN(int n)            // int[] - an array of any size
    if n > 2
        return [1, 2, 3]
    return [1]

void function main()
    int[] a = [5, 2, 3]
    a = [7, 8]                          // replaced - another size is fine
    print("{@1} {@2}", a.length, total(a))      // 2 15
    a = firstN(5)
    print("{@1} {@2}", a.length, total(firstN(1)))   // 3 1
    fixed int[2] pair = [1, 2]
    // pair = [1, 2, 3] here: 'pair' is fixed - its size never changes
```
A plain array gets a new size only by being replaced (D.141). Such an array lives on the heap - a
counted block, like a List - and still acts as an array: it is passed to an `int[]` parameter, every
index is checked, and it doesn't grow with `add` (that is `int:[]`, Task 45.3). An array of objects may
hold null in a slot (D.140). `fixed` keeps the size it was made with.

#### A growable array: `int:[]` or `int[[]]`

<!-- example: syntax_growable_array | task: 45.3 | folder: 04_arrays -->
```fusion
class Car
    public string color
    constructor(string c)
        this.color = c

void function main()
    int:[] readings                 // empty, can grow - also written int[[]] readings
    readings.add(4)
    readings.add(6)
    readings.add(9)
    int last = readings.removeLast()     // 9 - given back; [4, 6] left - pop() is the same
    print("{@1} {@2} {@3}", last, readings.length, readings[1])     // 9 2 6
    int:[3] slots                   // 3 slots made ahead: [0, 0, 0] - also int[[3]] slots
    slots.add(5)                    // [0, 0, 0, 5]
    print("{@1}", slots.length)     // 4
    Car:[] cars
    cars.add(Car("red"))
    cars.add(null)                  // an array of objects may hold null (D.140)
    foreach (Car c in cars)
        if c is not null
            print(c.color)          // red
        // cars.add(...) or cars.pop() here: a compile error - it is being looped over (D.058)
    try
        int:[] none
        none.removeLast()           // nothing to remove: an IndexError
    catch IndexError e
        print("{e}")
```
A growable array grows and shrinks only at its end (D.141): `add`, `removeLast` (`pop`), which gives
the removed item back - the caller owns it (a string or object lives on). Nothing is
inserted in the middle, so an item never moves - a List does that. It lives on the heap; it is passed
to an `int[]` parameter like any array. `fixed` can't go with it.

#### An array as a `Collection<T>`

<!-- example: syntax_array_collection | task: 45.10 | folder: 04_arrays -->
```fusion
int function total(Collection<int> c)
    int sum = 0
    foreach n in c
        sum = sum + n
    return sum

void function main()
    int[3] a = [1, 2, 3]
    print("{@1}", total(a))                           // 6 - an array where a Collection<int> is expected
    Collection<int> c = a                             // a copy of its values
    print("{@1} {@2}", c.length(), c.contains(2))     // 3 true
    try
        c.remove(1)                                   // an array keeps its items (D.090)
    catch ReadOnlyError e
        print(e.message)
    int:[] g = [5, 6]
    Collection<int> grows = byRef g                   // a growable array: the array itself
    grows.add(7)                                      // adding grows it
    print("{@1}", g.len())                            // 3
```
An array is a `Collection<T>` (D.090) with an implementation of its own: reading works - `iterator()`, `length()`,
`isEmpty()`, `contains()`, `foreach` - and removing is a ReadOnlyError (`remove`, `removeAll`, `keepOnly`, `clear`). A
growable array (`int:[]`) is given as itself, so `add` grows it; a plain or fixed one (`int[3]`) is given as a copy of its
values - a stack array can't outlive its function - so `add` is refused too (an array keeps its size). Strings in the
copy are copied, objects shared. An array of 2 or 3 dimensions: give its `toList()`.

#### Structs (fields only, copied by value)

<!-- example: syntax_structs | task: 18.2 | folder: 07_structs -->
```fusion
struct Point
    int x
    int y

struct Player {
    string name
    float health = 100.0
    int[3] scores
}

struct Line
    Point a
    Point b
End struct

Point function add(Point p, Point q) : Point(p.x + q.x, p.y + q.y)

void function main()
    Point a = Point(3, 4)
    Point b = a                         // a copy
    b.x = 10
    Point n = Point(y = 2, x = 1)       // named construction
    Player ada = Player("Ada", scores = [5, 6, 7])
    Line l = Line(a, n)
    l.b.y = 9
    Point[] pts = [Point(1, 1), add(a, n)]
    print("{@1} {@2} {@3} {@4} {@5}", a.x, b.x, ada.health, l.b.y, pts[1].x)
```

#### Enums

<!-- example: syntax_enums | task: 25.2 | folder: 06_match_and_enums -->
```fusion
enum Color: RED GREEN BLUE                // one line - commas are optional

enum Status                               // a block (braces and End enum work too)
    OK = 200                              // values count up from 0 unless given
    NOT_FOUND = 404

struct Pixel
    int x
    Color color = Color.BLUE              // an enum field, with a default

void function main()
    Color c = Color.GREEN
    Status s                              // no value given: its first one, OK
    print("{c} {s} {@1} {@2}", c.toInt(), Status.NOT_FOUND.toInt())
    if c == Color.GREEN and c != Color.RED    // only values of the same enum compare
        print("green, " + c.toString())
    for each in Color.values()            // every value, in order
        print("{each}")
    Map<Color, int> votes                 // an enum as a Map key, a List element, ...
    votes[Color.fromString("RED")] = 3    // text to value - an unknown name stops the program
    print("{@1} {@2}", votes[Color.RED], Pixel(1).color)
```

#### An enum value is written with its enum

<!-- example: syntax_enum_bare | task: 47.11 | folder: 06_match_and_enums -->
```fusion
enum Months: JANUARY FEBRUARY MARCH JUNE         // an example - a Month enum comes with the date and time library

void function show(Months m)
    print("{m}")

void function main()
    show(Months.JUNE)                   // a value is written with its enum - everywhere
    Months m = Months.FEBRUARY
    print("{@1} {Months.MARCH}", m == Months.FEBRUARY)       // true MARCH
    match m                             // in a match on a Months: either form
        case JANUARY: print("january")
        case Months.FEBRUARY: print("february")
        else: print("other")
    int JUNE = 6                        // a variable named like a value is just that variable
    print("{@1} {@2}", JUNE, Months.JUNE)                    // 6 JUNE
```
A value is always written with its enum - `Months.JUNE` - so it never looks like a variable (D.199). In a match on an
enum a case may be `case JUNE` or `case Months.JUNE`: the subject's enum decides, even when another enum has a JUNE.
A value alone anywhere else is a compile error saying what to write. The built-in enums too:
`round(x, 2, Rounding.halfUp)`, `m.setStorage(Storage.FLAT)`, `g.expand(Dimension.ROWS, 1)`.

#### Enums can be null: an unset enum is `null`

<!-- example: syntax_null_enums | task: 30.11 | folder: 10_errors_and_null -->
```fusion
enum Status
    OK
    NOT_FOUND

void function main()
    Status s                                   // no value given: null, not OK
    print("{s} {@1} {@2}", s == null, s?.null)  // also: s is null, s === null
    s = Status.NOT_FOUND
    if s is not null                           // also: s != null, !s?.null
        print("set: {s}")
    s = null
    match s
        case null: print("not set")            // at most one; without it, null goes to else
        case OK: print("ok")
        else: print("something else")
    try
        int n = s.toInt()                      // null has no number
    catch NullError e
        print("{e}")
```

#### A default enum: never null

<!-- example: syntax_default_enum | task: 71.2 | folder: 10_errors_and_null -->
```fusion
default enum Speed { SLOW, default NORMAL, FAST }   // never null - NORMAL when not given

class Car
    public Speed speed

void function main()
    Speed s                                     // NORMAL, not null
    Car c = new Car()                           // its field too: NORMAL
    print("{s} {c.speed}")
    s = Speed.FAST
    print("{s}")                                // s = null would be a compile error
```
`default enum` marks one value `default` - the value when none is given: a variable, a field, an array slot (D.295). It
is never null: `null` written where one is stored, passed or returned is a compile error; `s == null` is always false (a
warning). Fusion's own `Encoding` is one: `default enum Encoding { ASCII, default UTF8, UTF16 }`.

#### Extending an enum: `extends`, `ownValues()`, `sealed enum`

<!-- example: syntax_enum_extends | task: 71.3 | folder: 06_match_and_enums -->
```fusion
enum Color { RED, GREEN }
enum Shade extends Color { DARK, LIGHT }       // RED, GREEN, then its own
sealed enum Light { ON, OFF }                  // can't be extended

void function paint(Color c)                   // takes a Shade too
    if Color.ownValues().contains(c)
        print("a plain {c}")
    else
        print("a shade: {c}")

void function main()
    paint(Color.RED)
    paint(Shade.DARK)
    foreach s in Shade.values()
        print("{s}")
    match Shade.LIGHT
        case DARK
            print("dark")
        else
            print("not dark")
```
`enum B extends A` has A's values first, then its own (D.296). A value of B goes where an A is expected - a variable,
a parameter, a comparison - never the other way. `values()` gives them all, `ownValues()` only the enum's own; code
that wants only A's own checks `A.ownValues().contains(x)`. A match on an enum that is extended needs an else. A child
of a default enum is one too, with the same default; a child of `Encoding` may add values, but a string is only held
in Fusion's own (an EncodingError otherwise). `sealed enum` can't be extended. Its values are numbered after the
parent's - write the names only; an enum whose values carry data can't be extended yet.

#### Enums with data

<!-- example: syntax_enum_data | task: 25.4 | folder: 06_match_and_enums -->
```fusion
enum Shape                                // a value may carry data
    CIRCLE(double radius)
    RECT(double width, double height)
    EMPTY

bool function isWide(Shape s)
    match s
        case RECT(w, _): return w > 2.0   // _ skips a value you don't need
        else: return false

double function area(Shape s)
    match s                               // the data is read only through match
        case CIRCLE(r): return 3.14159 * r * r
        case RECT(w, h): return w * h
        case EMPTY: return 0.0

void function main()
    List<Shape> shapes = [Shape.CIRCLE(1.0), Shape.RECT(height = 3.0, width = 2.0), Shape.EMPTY]
    for s in shapes
        print("{s}: {@1}", formatNumber(area(s), "0.00"))   // prints the value's name
    print("{@1} {@2}", Shape.RECT(2.0, 3.0) == shapes[1], isWide(shapes[1]))   // compares the value and its data
```

#### An enum with fields: each value a fixed struct

<!-- example: syntax_enum_planets | task: 47.3 | folder: 06_match_and_enums -->
```fusion
const double G = 0.0000000000667

enum Planet
    MERCURY(0.3303, 2439.7, "Mercury")          // id 0 - mass in 10^24 kg, radius in km
    VENUS(4.869, 6051.8, "Venus")               // id 1
    EARTH(5.976, 6378.14, "Earth"), 200         // an id written at the back
    201, MARS(0.6421, 3397.2, "Mars")           // or at the front

    public const double mass                    // read from anywhere - never set
    public const double radius
    public const string name

    double function gravity()                   // a method - reads the fields
        return G * mass * 1000000000000000000.0 / (radius * radius)

    string function toString()                  // printing shows the name; without it, EARTH
        return name

enum Status                                     // no fields - just ids
    200, OK
    403, FORBIDDEN

void function main()
    print("{@1} {@2}", Planet.EARTH.mass, Planet.EARTH.radius)    // 5.976000 6378.140000 - no variable needed
    Planet p = Planet.MARS                      // p borrows MARS - nothing copied, nothing freed
    print("{p} {@1} {@2}", p.enumTypeName, p.value())     // Mars MARS 201
    print("{@1}", formatNumber(p.gravity(), "0.00"))      // 3.71
    for each in Planet.values()
        print("{each}: {@1}", each.id)          // Mercury: 0, Venus: 1, Earth: 200, Mars: 201
    print("{@1} {@2}", Status.fromValue(403), Status.fromString("OK").value())   // FORBIDDEN 200
```
An enum is a built-in value struct (files/Value_Structs.md, D.188-D.194): the compiler makes each value once - its
`id` (counted from 0, or written `200, OK` / `EARTH(...), 200`), `enumTypeName`, its fields, `toString()` and `value()`
- in one static table, never on the heap; a variable only borrows it. A field is bool, char, byte, short, int, long,
int128, int256, float, double or string (never null); `public const` reads it from anywhere, without `public` only the
enum's own functions read it, and nothing sets it. A value's data is worked out when compiling: written values,
constants and arithmetic on them - by position, by name (`VENUS(radius = 6051.8, mass = 4.869)`) or a field's default.
An optional `private Enum(double m, ...)` constructor may calculate (`this.mass = m * 1000.0`); `toString()` gives
its text in one line from the fields. An enum without fields whose values are given data holds a const array per
value - `SMALL(2, 3, 5)` then `Primes.SMALL[1]`. `[enums] upperCaseNames = true` warns on a value name not in capitals
(`strict` an error) - capitals show a reader the name is a fixed value.

#### `match`

<!-- example: syntax_match | task: 25.3 | folder: 06_match_and_enums -->
```fusion
enum Light: RED YELLOW GREEN

string function action(Light l)
    match l                               // every value needs a case (or an else)
        case RED, YELLOW                  // several values share a case
            return "stop"
        case GREEN: return "go"           // one statement after ':'

void function main()
    for l in Light.values()
        print("{l}: {@1}", action(l))
    for ch in ['+', 'x', '7']
        match ch {                        // braces work too, and End match
            case '+', '-' {
                print("operator")
            }
            case '7': continue            // continue acts on the loop; break ends the match
            default: print("other")       // on an int, char or string: default is required
        }
```

#### `switch`, `default` and guards (Task 66.4, 66.5)

<!-- example: syntax_switch_guards | task: 66.4 | folder: 06_match_and_enums -->
```fusion
enum Token
    Number(int value)
    Word(string text)
    Stop

string function describe(int n)
    switch n                              // another word for match
        case 0: return "zero"
        case x if x < 0: return "negative {x}"   // a new name takes the value, then the guard
        case 1...9 if n % 2 == 0: return "small even"
        case 1...9: return "small odd"
        default: return "big"             // a guarded case never covers its values

void function main()
    for n in [-4, 0, 6, 7, 42]
        print(describe(n))
    for t in [Token.Number(12), Token.Number(3), Token.Word("go"), Token.Stop]
        match t
            case Number(v) if v > 9: print("big number {v}")
            case Number(v): print("number {v}")
            case Word(w): print("word {w}")
            case Stop: print("stop")
    string size = switch 7 { 7 : "lucky", default : "plain" }
    print(size)
```
`switch` is `match` under a familiar name - every form the same (D.248). `case` and `default` are the preferred words;
`else` and `_` still mean the rest - one of them, once. A guard (`case ... if condition`) follows any case: the case is
chosen when its values match and the guard holds, else the next case is tried. A name that isn't an enum value
(`case x if x < 0`) takes the matched value, for its guard and body. A guarded case never makes the match complete - an
enum value with only a guarded case still needs another case or a `default` (D.246). A guard in a match that gives a
value comes later.

#### `fall match`: falls through until `break`

<!-- example: syntax_fall_match | task: 30.13 | folder: 06_match_and_enums -->
```fusion
enum Level
    LOW
    MID
    HIGH

void function main()
    Level level = Level.MID
    fall match level                     // like a switch: the next cases run too
        case HIGH: print("check the roof")
        case MID: print("check the windows")
        case LOW
            print("check the door")
            break                        // stop falling
    match level                          // a plain match never falls through
        case HIGH: print("high")
        default: print("not high")
```

#### `let` and `var`: the type comes from the value

<!-- example: syntax_let_var | task: 46.1 | folder: 01_basics -->
```fusion
struct Point
    int x
    int y

int function grow(let int start, var int step)   // let: can't change in here; var: can
    step = step * 2
    return start + step

void function main()
    let name = "Ann"                    // string - set once, never changes
    var count = 0                       // int - can change, stays an int
    count = count + 2
    let home = Point(1, 2)              // nothing inside a let can change: home.x = 5 is an error
    let size                            // no value yet: set exactly once, on every path
    if count > 1
        size = "big"
    else
        size = "small"
    print("{name} {count} {home.x} {size} {@1}", grow(1, 3))   // Ann 2 1 big 7
```

#### `match` that gives a value

<!-- example: syntax_match_value | task: 46.2 | folder: 06_match_and_enums -->
```fusion
enum Light: RED YELLOW GREEN

void function main()
    int n = 7
    string day = match n { 6, 7 : "Weekend", _ : "Weekday" }
    let size = match n
        0 : "none"
        1, 2, 3 : "few"
        _ : "many"
    Light l = Light.GREEN
    let action = match l { RED, YELLOW : "stop", GREEN : "go" }   // every value: no _ needed
    print("{day} {size} {action}")      // Weekend many go
```
One value per case - no code, though a function call may fetch it; every possible value
covered; it never falls through. `default`, `_` and `else` all mean "anything else" - `default`
preferred in a match statement, `_` or `default` here (D.248).

#### `write`: print without ending the line

<!-- example: syntax_write | task: 46.3 | folder: 12_files_and_programs -->
```fusion
void function main()
    write("1 + 2 = ")                   // the line stays open
    write("{@1}", 1 + 2)
    print("")                           // ends it
```
`print` and `write` are for the console only - files have `writeText`, `appendText`.

#### Strings (values, freed automatically)

<!-- example: syntax_strings | task: 18.3.1 | folder: 03_strings -->
```fusion
string function shout(string word)
    word = "LOUD"                       // works on its own copy
    return word

void function main()
    string a = "apple"
    string b = a                        // an independent copy
    b = "banana"
    string loud = shout(a)
    print("{@1} {@2} {@3}", a, b, loud)
    print("{@1} {@2}", a == "apple", a < b)   // compares text; < > alphabetical
```

#### Changing a character: `s[i] = c`

<!-- example: syntax_string_put | task: 29.1 | folder: 03_strings -->
```fusion
void function main()
    string a = "Andrew"
    string b = a                        // an independent copy
    b[0] = 'X'                          // changes b's own text only
    string word = "cafe"
    word[3] = '\u00e9'                  // a wider character: the rest moves along
    print("{a} {b} {word}")
    const string name = "Ann"           // a const string never changes: name[0] = 'X' is an error
    try
        b[10] = 'z'                     // every index is checked: an IndexError
    catch IndexError e
        print("{e}")
```

#### A string's own encoding: `name.encoding`

<!-- example: syntax_string_encoding | task: 71.2 | folder: 03_strings -->
```fusion
void function main()
    string code = "ABC" { maxLength = 8, encoding = Encoding.ASCII }
    string name = "Zo\u00eb"
    print("{code.encoding} {name.encoding}")     // ASCII UTF8 - name has the project's
    try
        code = name                             // \u00eb has no ASCII form: an EncodingError
    catch EncodingError e
        print("{e}")
    print(code)                                 // ABC - the text before stays
    string note = "plain"
    note.encoding = Encoding.ASCII              // set later - its text is checked
    print("{note.encoding}")
```
A string's encoding is a property on it, as maxLength is (D.291): in its set-up block or later, read back by the same
name. `Encoding` is a built-in `default enum` - `ASCII`, `UTF8` (its default), `UTF16` (reserved). A string with no
encoding of its own has the project's (`[strings] encoding`); text it can't hold, stored or set, is an EncodingError
(a TextEncodingError) - never changed; written in the source, a compile error. An ascii project's strings stay ASCII
(D.294). For now on a local string; a field, module variable or parameter is 71.1c.

#### Bytes in an encoding: `byteSize`, `toBytes(encoding)`, `toText`

<!-- example: syntax_byte_size | task: 71.2b | folder: 03_strings -->
```fusion
void function main()
    char e = '\u00e9'
    print("{@1} {@2}", e.byteSize(Encoding.UTF8), e.byteSize(Encoding.UTF16))   // 2 2
    char smile = fromCharCode(0x1F600)
    string room = "" { maxLength = 20 * smile.byteSize() }   // 20 emoji: 80 bytes
    print("{room.maxLength}")
    string word = "h\u00e9llo"
    bytes raw = word.toBytes(Encoding.UTF16)                  // 10 bytes
    print("{@1} {@2}", raw.len(), Bytes.toText(raw, Encoding.UTF16) == word)  // 10 true
    try
        int n = word.byteSize(Encoding.ASCII)                 // \u00e9 has no ASCII form
    catch EncodingError err
        print("{err}")
```
`byteSize(encoding)` on a char or a string - how many bytes it takes in that encoding (D.299): ASCII 1 a character,
UTF-8 1 to 4, UTF-16 2 or 4. Given no encoding: the string's own (`name.encoding`), else the project's. `toBytes(e)`
gives the bytes themselves - UTF-16 little-endian, no byte-order mark (D.306) - and `toText(bytes, e)` (also
`Bytes.toText`) turns bytes back into text, checked. A character the encoding can't hold, or bytes that aren't text in
it, are an EncodingError (a TextEncodingError) - never changed or dropped; not caught, it goes up as any error.

#### Whole characters only: `leftBytes`, `charsThatFit`

<!-- example: syntax_whole_chars | task: 71.2c | folder: 03_strings -->
```fusion
void function main()
    string name = "Ren\u00e9e Dubois"                 // the e-acute takes 2 bytes
    string column = name.leftBytes(4)                  // "Ren" - half the e-acute won't fit
    int count = name.charsThatFit(5)                   // 4 - "Ren" and the e-acute
    print("[{column}] {count}")
    print("[{@1}]", name.leftBytes(100))               // the whole text: it all fits
```
A text cut to a size in bytes - a fixed column, a packet - never ends in half a character (D.300). `leftBytes(n)` gives
the most whole characters that fit in n bytes, `charsThatFit(n)` how many that is. The bytes are the string's own,
UTF-8 - the bytes `maxLength` counts. A negative n is a RangeError.

#### A converter: `toEncoding` and replacement pairs

<!-- example: syntax_to_encoding | task: 71.2d | folder: 03_strings -->
```fusion
void function main()
    string dish = "Cr\u00e8me br\u00fbl\u00e9e"
    string plain = dish.toEncoding(Encoding.ASCII, '\u00e8':'e', '\u00fb':'u', '\u00e9':'e')
    print(plain)                                             // Creme brulee
    string word = "\u00e6on\u2122"
    print(asciiOnly(word, '\u00e6':"ae", '\u2122':""))       // aeon - "" removes it
    print(asciiOnly(dish, '\u00e8':'e'))                     // Creme br?l?e - the rest '?'
    try
        string half = dish.toEncoding(Encoding.ASCII, '\u00e8':'e')
    catch EncodingError err
        print("{err}")                                       // U+00FB has no ASCII form
```
`s.toEncoding(encoding)` gives the text in that encoding: a character it can't hold is an EncodingError - never changed
silently (D.301). The replacements are written as pairs, `'x':'y'` - a character or a text (`"--":"-"`), then what
replaces it: a character, a text (`"ae"`) or nothing (`""` removes it); each pair is the built-in struct
`CharacterReplace { string textToReplace, string textReplacing }` (D.303, D.315), also written `CharacterReplace('x',
"y")`. Where several pairs could match, the first listed wins. A replacement the target can't hold, or a text listed
twice, is a compile error; a pair hidden by an earlier one (`"a"` before `"ae"`) a warning.
`asciiOnly(s, pairs...)` takes them too - any character not listed becomes `'?'`, or the character given first:
`asciiOnly(s, '_', 'x':'y')` (D.307).

<!-- example: syntax_replace_pairs_held | task: 71.2d2 | folder: 03_strings -->
```fusion
void function main()
    string dish = "Cr\u00e8me br\u00fbl\u00e9e"
    List<CharacterReplace> french = ['\u00e8':'e', '\u00fb':'u', '\u00e9':'e']
    print(dish.toEncoding(Encoding.ASCII, french))           // Creme brulee
    CharacterReplace grave = '\u00e8':'e'
    print(asciiOnly(dish, '_', grave))                       // Creme br_l_e
    french.add('\u00e6':"ae")                                // a List grows as any List
    print(asciiOnly("\u00e6on", french))                     // aeon
    List<CharacterReplace> wrong = ['\u00e8':"\u00e9"]
    try
        string s = dish.toEncoding(Encoding.ASCII, wrong)
    catch EncodingError err
        print("{err}")                                       // U+00E8 ... the replacement must be ASCII
```
Pairs can be held: a `CharacterReplace` variable, or a `List<CharacterReplace>` built once and used many times
(71.2d2, D.315). Held pairs are checked as the call runs - a replacement the target can't hold, or a text listed
twice, is an EncodingError.

<!-- example: syntax_replace_pairs_text | task: 71.2d3 | folder: 03_strings -->
```fusion
string function clean(string s, CharacterReplace... rules)
    return asciiOnly(s, rules)

CharacterReplace function dash()
    return "--":"-"

void function main()
    print("a--b---c".toEncoding(Encoding.ASCII, "--":"-"))  // a-b--c - any text, not only a character
    print(asciiOnly("aeon ae", "ae":"E", "a":"A"))         // Eon E - the first listed wins
    print(asciiOnly("aeon ae", "a":"A", "ae":"E"))         // Aeon Ae - a warning: "ae" never replaced
    print(clean("caf\u00e9 cr\u00e8me", '\u00e9':'e', '\u00e8':'e'))   // cafe creme
    print(asciiOnly("x--y", dash()))                        // x-y - a pair from a call
```
Where pairs are taken the parameter is `CharacterReplace... pairs` - the variadic rule (D.315): pairs one by one
(written, a variable, a call) or one List or array alone. A function of your own takes them the same way. The order
matters - the first pair that matches at a place wins, so the result is always predictable.

#### Checking an encoding: `fitsIn`, `isText(encoding)`

<!-- example: syntax_fits_in | task: 71.2e | folder: 03_strings -->
```fusion
void function main()
    string city = "Z\u00fcrich"
    if city.fitsIn(Encoding.ASCII)
        print(city)
    else
        print(city.toEncoding(Encoding.ASCII, '\u00fc':"ue"))   // Zuerich
    bool plain = 'A'.fitsIn(Encoding.ASCII)                     // true
    bytes raw = hexToRaw("41c3")                                 // half a UTF-8 character
    bool text8 = raw.isText(Encoding.UTF8)                      // false
    bool text16 = raw.isText(Encoding.UTF16)                    // true - one UTF-16 unit
    print("{plain} {text8} {text16}")
```
A question before a conversion (D.302): `fitsIn(encoding)` on a char or a string - can that encoding hold it (`isAscii`
stays); `isText(encoding)` on bytes - are they text in it (`isText()` alone is UTF-8, as before). Both answer true or
false - never an error. No guessing an encoding from bytes for now.

#### A string in either quotes: `'...'` and `"..."`

<!-- example: syntax_single_quotes | task: 71.2f | folder: 03_strings -->
```fusion
string function shout(string word)
    return word.toUpper() + '!'
End function

void function main()
    string name = 'Ada'                      // text in single quotes
    string said = 'she said "hi" to {name}'  // a " needs no escape inside '...'
    string its = 'it\'s'                     // each quote escapes its own
    char first = 'A'                         // one character: a char
    string one = 'x'                         // a string is expected: 'x' is a string
    print(said)
    print(its + ' ' + one + ' ' + shout('go'))
    print('{@1} is {@2}', first, 'fine')
```
Text goes in either quotes (D.305) - `"..."` or `'...'`, with the same interpolation and escapes; each escapes its own
quote (`'it\'s'`, `"a \"word\""`). One character in `'...'` - a letter, any Unicode character, an emoji - is a char;
two or more, or `''`, a string. Where a string is expected, `'x'` is a string. Text of two or more characters given
to a char is an error.

#### A string's own limit: `name.maxLength`

<!-- example: syntax_string_limit | task: 71.1b | folder: 03_strings -->
```fusion
void function main()
    string name = "Ann" { maxLength = 5 }   // at most 5 bytes - this variable's limit
    name = "Bobby"
    string copy = name                      // a copy has no limit of its own
    copy = copy + " Tables"
    print("{name} {name.maxLength} - {copy} {copy.maxLength}")   // Bobby 5 - Bobby Tables 0
    try
        name = copy                         // 12 bytes: a CapacityError - nothing cut
    catch CapacityError e
        print("{e}")
    print(name)                             // Bobby - the text before stays
    string note = ""
    note.maxLength = 8KB                    // set later; a size with its unit (8192 bytes)
    print("{note.maxLength}")
```
A string's settings are properties on the string itself (D.285, D.291): in its set-up block (`{ maxLength = 50 }`,
settings separated by `,` or a new line) or later (`name.maxLength = 50`); read back by the same name - 0 when it has no
limit of its own; 0 takes it away. In characters, as `len` counts (D.312 - next section); a size may have its unit: `8KB`, `64MB`, `1GB`
(1024 based). The limit is the variable's (D.292); the text is checked where it lands - written past a limit set in
the set-up block a compile error, else a CapacityError while running (D.288). Never above settings.toml's `[strings]
maxLength` (D.294).

#### On a field, a module variable and a parameter

<!-- example: syntax_string_limit_held | task: 71.1c | folder: 03_strings -->
```fusion
string code = "" { maxLength = 8 }              // a module variable - set as main starts

class Customer
    public string name = "" { maxLength = 10 }  // every new Customer starts with it
End class

void function save(string tag { maxLength = 4 })   // the caller sees the limit
    print("saved {tag}")
End function

void function main()
    code = "AB12"
    Customer ann = Customer()
    Customer bob = Customer()
    bob.name.maxLength = 20                     // this object only
    bob.name = "Robert Tables"
    print("{code} {ann.name.maxLength} {bob.name.maxLength} {bob.name}")   // AB12 10 20 Robert Tables
    save("AB")
    string tooLong = "ABCDEFG"
    try
        save(tooLong)                              // 7 bytes: a CapacityError as it arrives
    catch CapacityError e
        print("{e}")
```
The same settings on a module variable, a class field and a parameter (D.310, D.311). A field's set-up block gives
every new object its limit; `bob.name.maxLength = 20` changes one object's; a copied object keeps them. A parameter's
are written in its signature - numbers and `Encoding.X` only, shown by `--interface` and `--docs`; a written argument
too long is a compile error, any other is checked as it arrives. A struct's field has no settings of its own.

#### Characters or bytes: `name.unit`

<!-- example: syntax_string_size_unit | task: 71.1d | folder: 03_strings -->
```fusion
void function main()
    string name = "" { maxLength = 5 }      // 5 characters - the bytes grow as the text needs
    name = "Zo\u00eb"                       // 3 characters, 4 bytes
    print("{name}: {name.maxLength} {name.unit} - up to {name.maxBytes} bytes")   // Zo\u00eb: 5 Characters - up to 20 bytes
    string code = "" { maxLength = 6, unit = SizeUnit.Bytes }   // 6 bytes - a strict size
    code = "\u00e9\u00e9\u00e9"                 // 3 characters, 6 bytes - fits
    print("{code}: {code.maxLength} {code.unit} - surely holds {code.maxChars}")   // 6 Bytes - surely holds 1
    string more = code + "!"
    try
        code = more                         // 7 bytes: a CapacityError
    catch CapacityError e
        print("{e}")
```
A string's size counts characters by default (D.312) - `maxLength = 5` is 5 characters, as `len` counts them; the
bytes grow as the text needs. `unit = SizeUnit.Bytes` counts bytes instead - for strict sizes (memory, files,
protocols, databases, C). `name.maxChars` and `name.maxBytes` (read only, D.314) show the limit in both units: the
most bytes a character takes is 1 in ASCII, 4 in UTF-8 (D.313) - so 5 characters may take 20 bytes, and 6 bytes
surely hold 1 character (more when they are smaller). `[strings] sizeUnit = "bytes"` makes bytes the project's
default; `[strings] maxLength` and `fixed(n) string` count in it.

#### String operations (each returns a new string)

<!-- example: syntax_string_operations | task: 18.3.2 | folder: 03_strings -->
```fusion
void function main()
    string name = "Ada"
    string full = name + " " + "Lovelace" + '!'   // join strings (and chars) with +
    print("{full}: {@1} characters, first {@2}", len(full), full[0])   // s[i] is bounds-checked
    print("[{@1}] [{@2}] [{@3}]", substring(full, 4, 8), toUpper(name), trim("  x  "))
    print("{@1} {@2} {@3} {@4}", contains(full, "Love"), indexOf(full, "Love"), startsWith(full, "Ada"), endsWith(full, "!"))

    string input = "42"
    if isInt(input)                                // check before converting
        int n = toInt(input)
        string text = toString(n * 2) + " / " + toString(2.5) + " / " + toString(true)
        print(text)
    // toInt("12x") would stop the program: Runtime error at file:line: '12x' is not a whole number
```

#### Unicode text (characters vs bytes)

<!-- example: syntax_unicode | task: 18.3.2b | folder: 03_strings -->
```fusion
void function main()
    string word = "caf\u00e9"          // the same as writing the accented letter directly
    string jp = "\u65e5\u672c"           // two Japanese characters
    print("{word}: {@1} characters, {@2} bytes", len(word), lenb(word))
    print("{jp}: {@1} characters, {@2} bytes", len(jp), lenb(jp))
    char e = word[3]                    // indexing counts characters
    print("{e} has code {@1}; {@2}", charCode(e), fromCharCode(65))
    print("{@1} [{@2}]", isAscii(word), asciiOnly(word, '?'))
    string joined = jp + '!' + e        // a char can be any character
    print(joined)
```

#### String library: inspect, search, extract, change, pad, number bases, formatting, compare, mask

<!-- example: syntax_string_library | task: 18.3.6 | folder: 03_strings -->
```fusion
void function main()
    string s = "caf\u00e9 au lait"
    print("{@1} {@2} {@3}", isEmpty(s), isBlank("  "), isDigits("2026"))
    print("{@1} {@2}", isLetters("Caf\u00e9"), countOf(s, "a"))         // letters: ASCII + Latin-1
    print("{@1} {@2} {@3}", indexOf(s, "a"), indexOf(s, "a", 2), lastIndexOf(s, "a"))
    print("{@1}", containsAny(s, "xyz!"))
    print("[{@1}] [{@2}] [{@3}]", left(s, 4), right(s, 4), left(s, 99))   // up to n: clamps
    print(replace("a-b-c", "-", " + "))                 // every match; replaceFirst for one
    print("{@1} {@2}", insert("Ada", 3, "!"), remove("Ada Lovelace", 3, 9))
    print("{@1} {@2}", repeat("ab", 3), reverse(s))
    print("[{@1}] [{@2}]", trimStart("  x  "), trimEnd("  x  "))
    print("{@1} / {@2} / {@3}", toUpper(s), capitalize("hello world"), toTitle("hello world"))
    print("[{@1}] [{@2}] [{@3}]", padLeft("7", 3, '0'), padRight("ab", 5), center("ab", 6, '*'))
    print("[{@1}]", truncate("Hello world", 8))       // the first 8 characters, nothing added

    int flags = 0xFF                                   // also 0b1010, 0o17, 1_000_000
    print("{@1} {@2} {@3}", toHex(flags), toHex("255", 4), toBinary(5, 8))
    print("{@1} {@2} {@3}", toHex(-1), fromHex("ffffffff"), fromHex("0x1F"))   // two's complement
    print("{@1} {@2} {@3}", toOctal(8), toBase(-255, 16), parseInt("z", 36))
    print("{@1} {@2}", bytesToHex("Hi"), hexToBytes("4869"))

    // formatNumber: Excel/.NET style, or printf style when the pattern starts with %
    print("{@1} {@2} {@3}", formatNumber(1234.5, "$#,##0.00"), formatNumber(7, "000"), formatNumber(0.256, "0.0%"))
    print("{@1} {@2} {@3}", formatNumber(3.14159, "%.2f"), formatNumber(42, "%05d"), formatNumber(3.5, "%.1f kg"))

    print("{@1} {@2}", equalsIgnoreCase("Hello", "hELLO"), compareIgnoreCase("apple", "BANANA"))
    print("{@1} {@2}", compareNatural("file2", "file10"), "file2" < "file10")   // -1 false

    print(formatMask("5551234567", "(###) ###-####"))   // # digit, A letter, ? any
    print("{@1} {@2}", mask("4111111111111111", 6, 4), maskEmail("alice@example.com"))
```

#### Files

<!-- example: syntax_files | task: 18.5.5 | folder: 12_files_and_programs -->
```fusion
void function main()
    string path = "fusion_example.txt"             // relative to the folder the program runs in
    writeText(path, "first line\n")               // creates or replaces the file
    appendText(path, "second line\n")
    print("{@1} line(s)", readLines(path).len())
    print(readText(path).trim())

    bytes raw = [0x00, 0xFF, 0x41]
    writeBytes("fusion_example.bin", raw)          // any bytes - for binary files
    print("{@1}", readBytes("fusion_example.bin").rawToHex())

    if fileExists(path)                            // a missing file is a run-time error,
        deleteFile(path)                           // so check first
    deleteFile("fusion_example.bin")
    print("{@1}", fileExists(path))
```

#### The files of a folder - `listFiles` (Task 35.15)

The names of the files in a folder, its folders left out, sorted by their bytes - the same order on every system
(D.404). A missing folder is a FileNotFoundError, a file in its place a FileError.

<!-- example: syntax_list_files | task: 35.15 | folder: 12_files_and_programs -->
```fusion
void function main()
    writeText("fusion_list_b.txt", "b")
    writeText("fusion_list_a.txt", "a")
    for name in listFiles(".")                     // this folder: every file in it, sorted
        if name.startsWith("fusion_list_")
            print(name)                            // fusion_list_a.txt, then fusion_list_b.txt
    deleteFile("fusion_list_a.txt")
    deleteFile("fusion_list_b.txt")
    try
        List<string> none = listFiles("no_such_folder")
        print("{@1}", none.len())
    catch FileNotFoundError e
        print(e.message)                           // listFiles: no folder 'no_such_folder'
```

#### Program arguments, console input, exit

<!-- example: syntax_program_io | task: 18.5.4 | folder: 12_files_and_programs -->
```fusion
void function main(string... args)                // or main() with no parameters
    print("{@1} argument(s)", len(args))          // the program's name and --headless aren't in it
    for a in args
        print("[{a}]")
    print("Type lines, then end the input (Ctrl+Z, Enter on Windows):")
    int count = 0
    while not isEndOfInput()
        string line = readLine()                  // without its line ending
        count = count + 1
    print("{count} line(s)")
    if len(args) > 0 and args[0] == "stop"
        exit(2)                                   // end now, with an exit code
```

#### A script: run like Python (Task 58)

<!-- example: syntax_script | task: 58 | folder: 12_files_and_programs -->
```fusion
// no main: the statements at the top run in order
int wordCount = 0

void function count(string line)            // a function sees the script's variables
    for part in line.split(" ")
        if part != ""
            wordCount = wordCount + 1

struct Line
    string text

List<Line> notes = [Line("the quick brown fox"), Line("jumps over"), Line("the lazy dog")]
for line in notes
    count(line.text)
int lineCount = notes.length
print("{wordCount} words in {lineCount} lines")
if args.length > 0                          // its arguments - none here
    string first = args[0]
    print("first argument: {first}")
```
A script may start with a `#!/usr/bin/env fusion run` line (Linux / macOS), then a `Fusion.Settings { ... }` block
(its settings - see Project settings below). `python main.py run tidy.fusion [arguments]` builds a script once into the cache folder and runs it at once - an
unchanged script starts in about 0.1 s; it is built again when it, a module it imports, its settings or the compiler
change. Only its own output is shown (the build's messages when it fails), and its exit code is passed back. A file
with `main` can't have statements at the top too; an imported module can't have them at all (D.221-D.229).

#### Running another program: `run`

<!-- example: syntax_run | task: 28.1.1 | folder: 12_files_and_programs -->
```fusion
void function main()
    print("before")
    int code = run("echo Hello from the shell")    // waits; its output appears here
    print("echo gave {code}")
    print("{@1}", run("exit 3"))                  // the program's exit code comes back
    if run("nosuchprogram_xyz") != 0              // a failing command is not an error
        print("that command failed")
    // run("notepad") opens Notepad and waits until it is closed (run("start notepad") doesn't wait)
    // run("python main.py hello.fusion") compiles a Fusion program; run("hello.exe") runs it
```

#### Lists: `List<T>`

<!-- example: syntax_lists | task: 18.5.1 | folder: 05_collections -->
```fusion
struct Team
    string name
    List<string> members

void function main()
    List<int> numbers = [3, 1, 2]                 // or List<int>() for an empty one
    numbers.add(10)
    numbers.insert(0, 7)
    numbers[1] = 5                                // bounds-checked
    numbers.sort()
    for n in numbers                              // each element in turn
        print("{n}")
    print("{@1} {@2} {@3}", numbers.len(), numbers.contains(5), numbers.indexOf(10))

    List<int> big = numbers.filter((int x) : x > 2)
    int total = numbers.reduce(0, (int sum, int x) : sum + x)
    print("{@1} {@2}", big.len(), total)

    List<string> names = ["Ada", "Grace"]
    List<string> copy = byVal names               // a copy - `copy = names` would move it
    copy.add("Linus")
    Team t = Team("core", byVal names)            // a copy - names alone would move into it
    t.members.add("Ken")
    print("{@1} {@2} {@3}", names.len(), copy.len(), t.members[2])

    List<List<int>> grid = [[1, 2], [3, 4]]
    grid[1][0] = 9
    print("{@1}", grid == [[1, 2], [9, 4]])

    List<string> parts = "a,b,,c".split(",")      // every piece, empty ones too
    print("{@1} {@2}", parts.len(), parts.join(" + "))   // also join(parts, " + ")
    print("{@1} {@2}", lines("one\ntwo\n").len(), words("  the quick  fox ").join("|"))
```

#### Shared or copied: `byVal` and `byRef`

<!-- example: syntax_shared_lists | task: 32.10a | folder: 05_collections -->
```fusion
struct Order
    List<string> items                  // copied when the Order is copied
    byRef List<string> log              // shared by the copies

void function addTo(List<int> xs)       // shared - the caller's list changes
    xs.add(9)

void function tryOut(byVal List<int> xs) // a copy - the caller's list stays as it was
    xs.add(100)

void function main()
    List<int> a = [1]
    List<int> b = byRef a               // the same list, borrowed (b = a would move it)
    b.add(2)
    print("{@1}", b.len())              // 2 - the borrow's last use
    List<int> c = byVal a               // a copy
    c.add(3)
    c.add(4)
    addTo(a)
    tryOut(a)
    print("{@1} {@2}", a.len(), c.len())   // 3 4

    Order first = Order(["tea"], ["opened"])
    Order second = byVal first          // a copy - its items too, not its log
    second.items.add("cake")
    second.log.add("copied")
    print("{@1} {@2} {@3}", first.items.len(), second.items.len(), first.log.len())   // 1 2 2
```
Rule of thumb: assigning a List / Map moves it (`[memory] ownership = "strict"`); `byVal`
copies it and `byRef` borrows it; passing it to a function lends it for the call. In a struct
copied with `byVal`, a `byRef` field stays shared (with `"share"`, assigning shares a List and
copies a struct). Never null - just empty
(`xs = null` is an error). Maps work the same way. Arrays follow once they can grow (Task 45).

`xs.toList()` gives a copy of a List (`xs.toList(false)`: the same list, shared), and
`scores.toList()` a new List from a one-dimensional array.

#### List options: `noDuplicates()`, `noNull()`, `readOnly()` in the set-up block

<!-- example: syntax_list_options | task: 32.14 | folder: 05_collections -->
```fusion
void function main()
    List<string> tags = ["a"] {
        tags.noDuplicates()               // a value it has can't be added again
        tags.add("b")
        tags.readOnly()                   // after this block, no more changes
    }
    print("{@1}", tags.len())             // 2
    // tags.add("c") here would be a compile error: read only after its set-up
```

#### Maps: `Map<K, V>` (also written `Dictionary<K, V>`)

<!-- example: syntax_map_entries | task: 32.6 | folder: 05_collections -->
```fusion
void function main()
    Map<string, int> ages
    ages["ann"] = 30
    ages["bob"] = 40
    foreach (Entry<string, int> e in ages)    // each key and value
        print("{e.key} {@1}", e.value)
    foreach name in ages.keys()              // borrowed - a view of the Map, no copy
        write("{name} ")
    print("")
    List<string> names = ages.keys().toList()   // a copy
    print(names[0])
```

<!-- example: syntax_maps | task: 18.5.2 | folder: 05_collections -->
```fusion
void function main()
    Map<string, int> ages = Map<string, int>()   // or just: Map<string, int> ages
    ages["Alice"] = 30                            // adds the key
    ages["Bob"] = 25
    ages["Alice"] = 31                            // replaces the value
    print("{@1} {@2} {@3}", ages["Alice"], ages.len(), ages.has("Bob"))
    print("{@1}", ages.get("Zed", 0))             // a default instead of an error
    for name in ages                              // the keys, in the order they were added
        print(name)

    Map<char, int> counts
    string text = "banana"
    for i in range(0, len(text))
        counts[text[i]] = counts.get(text[i], 0) + 1
    print("a: {@1}, n: {@2}", counts['a'], counts['n'])

    Dictionary<string, List<string>> groups       // the same type as Map
    groups["admins"] = ["ann"]
    groups["admins"].add("ben")
    print("{@1} {@2}", groups["admins"].len(), groups.keys().toList()[0])
```

#### A List of your own: `implements List<T>` - the core five, the rest added

<!-- example: syntax_list_implementation | task: 33.3d1 | folder: 05_collections -->
```fusion
class Ring<T> implements List<T>                      // writes the core five ...
    List<T> items
    int function len() : items.len()
    T function get(int i) : items[i]
    void function set(int i, T value)
        items[i] = value
    void function insert(int i, T value)
        items.insert(i, value)
    void function removeAt(int i)
        items.removeAt(i)

void function main()
    Ring<int> r = Ring()
    r.add(5)                                          // ... and Fusion adds the rest from them
    r.add(3)
    r.add(9)
    print("{@1} {@2} {@3}", r.len(), r.contains(3), r.indexOf(9))      // 3 true 2
    r.sortBy(func(int a, int b) : a - b)
    List<int> sorted = r.toList()
    print("{@1} {@2} {@3}", sorted[0], sorted[1], sorted[2])            // 3 5 9
    print("{@1}", r.filter(func(int x) : x > 4).len())                 // 2
    List<int> xs = Ring()                             // a List<int> holding one (33.3d2): T from the List
    xs.add(4)
    xs[0] = 6                                         // set back through Ring's set
    for x in xs
        print("{@1}", x)                              // 6
    print("{@1}", len(xs))                            // 1
```
A class implementing `List<T>` writes the core five - `len()`, `get(i)`, `set(i, v)`, `insert(i, v)`, `removeAt(i)`
(D.174); Fusion adds every other List method it doesn't write, built from them: `add`, `contains`, `indexOf`,
`remove`, `clear`, `toList`, `copyPart` / `copyPartAt` / `slice` / `sliceAt`, `filter`, `sortBy`. A class may write
any of them itself to do better (a faster `contains`). `map`, `reduce`, `sort` and `join` aren't added - the class
writes them if it needs them. Inside the class, `get` and `set` are called `this.get(i)` / `this.set(i, v)` (they are
words of `property`). A `List<int>` variable, parameter or field may hold one (D.175) - `List<int> xs = Ring()`, its
type from the List - and then everything a List does works on it: `xs[i]`, `xs[i] = v`, `foreach`, `len(xs)`, `==`,
`+`, `map`, `join` ... Each List operation checks which List it is - Fusion's own goes the direct way as before;
reading many at once from a List of your own works on a copy.

#### Raw bytes: `byte` and `bytes`

<!-- example: syntax_bytes | task: 18.3.8 | folder: 03_strings -->
```fusion
void function main()
    bytes data = toBytes("kkkkk")                 // a string's raw (UTF-8) bytes
    data[2] = 0x69                                // edit one byte in place: kkikk
    data[3] = toByte(fromHex("6A"))               // toByte checks 0-255: kkijk
    print("{data} = {@1}, {@2} bytes", toString(data), len(data))   // plain hex, nothing added

    bytes n = toBytes(258)                        // an int's 4 bytes, little-endian
    print("{n} {@1} {@2}", getInt(n, 0), rawToHex(toBytes(258, true)))   // true = big-endian
    bytes raw = [0x00, 0xFF]                      // a literal stored as bytes
    raw = raw + 0x41                              // append one byte
    setInt16(raw, 0, 513)                         // write a number inside the bytes
    print("{raw} {@1} {@2}", getUInt16(raw, 0), isText(raw))
    print("{@1} {@2}", rawToHex(slice(data, 1, 3)), indexOf(data, toBytes("ij")))
```

#### Methods: `name.toUpper()`, `String.toUpper(name)`

<!-- example: syntax_methods | task: 18.3.7 | folder: 08_classes -->
```fusion
struct Person
    string name
    int age

void function main()
    string name = "  ada lovelace  "
    print(toUpper(name))                              // the plain function still works
    print(name.trim().toTitle())                      // a method - and methods chain
    print("Claude".toUpper())                         // on text written in the source
    print(String.replace("a-b-c", "-", "+"))          // through the class
    Person p = Person("grace", 85)
    print("{@1} {@2}", p.name.capitalize(), p.age.toString().padLeft(5, '0'))
    print("{@1} {@2} {@3}", 255.toHex(), Int.parseInt("ff", 16), 'A'.charCode())
    bytes data = "kkkkk".toBytes()
    data[2] = 0x69
    print("{@1} {@2}", data.rawToHex(), data.toString())
```

#### Length: `len` and `length`, with or without brackets

<!-- example: syntax_length | task: 30.8 | folder: 04_arrays -->
```fusion
void function main()
    string name = "Ada"
    int[] scores = [90, 75, 60]
    List<string> tags = ["new", "sale"]
    Map<string, int> stock
    stock["apples"] = 3
    print("{@1} {@2} {@3} {@4}", len(name), name.len(), name.length(), name.length)
    print("{@1} {@2} {@3}", scores.length, tags.len, stock.length())   // all the same as len(x)
    if name.length > 2
        print("long name")
```

#### Classes: objects shared by reference

<!-- example: syntax_classes | task: 32.10b | folder: 08_classes -->
```fusion
class Engine
    public string kind                  // fields are private unless written public
    constructor(string kind)            // or Engine(string kind) - the same
        this.kind = kind

class Car
    public string name
    public int speed = 10
    public Engine engine                // an object: null until set
    int trips                           // private - only Car's own functions use it

    constructor(string name)
        this.name = name
        engine = Engine("V8")           // a field's bare name means this.engine

    constructor(string name, int speed) // several constructors - chosen by the values given
        this(name)                      // first line: another constructor makes the object
        this.speed = speed

    void function drive()               // functions are public unless written private
        speed = speed + 5
        count()

    private void function count()
        trips = trips + 1

class Note                              // no constructor: Note() - every field at its default
    public string text

void function main()
    Car mine = Car("Honda")             // new Car("Honda") is the same
    Car fast = Car("BMW", 90)           // the second constructor
    print("{fast.name} {fast.speed}")   // BMW 90
    Car same = byRef mine               // the same car, borrowed (Car b = mine hands it over)
    same.drive()
    print("{@1}", same == mine)         // true - the same object
    print("{mine.name} {mine.speed} {mine.engine.kind}")   // Honda 15 V8
    Car none                            // null
    if none is null
        print("no car")
    Note n = Note()
    print("[{n.text}]")                 // []
```
In a class, fields are private and functions and constructors public unless written
otherwise (`mine.trips` outside Car is an error); at module level, structs, classes and enums
are public, functions and module variables private (files/Classes.md section 1). An object is
freed when the last place holding it lets go (files/Object_Lifetime.md). `.` on null is a NullError
that `catch` handles. Two objects that hold each other (`a.friend = b` and
`b.friend = a`) are never freed: a class that can hold itself gets a warning, and setting
one of the fields to null breaks the circle (Weak references come with Task 38).

#### Statics: set up in three forms, before main

<!-- example: syntax_statics | task: 32.2c | folder: 08_classes -->
```fusion
class Car
    public string name
    public int speed
    public static int made                              // one for the whole program
    public const static Car BASIC = new Car("Basic")    // form A - direct
    public const static Car FAST = new Car("Fast") {    // form B - sets up FAST only
        FAST.speed = 200
    }
    public const static Car SPECIAL                     // given its value in form C
    static {                                            // form C - any static of Car
        SPECIAL = new Car("Special")
        BASIC.speed = 50
    }

    constructor(string name)
        this.name = name
        made = made + 1                                 // a static's bare name inside Car

    static string function summary() : format("{@1} cars made", made)   // no `this`

void function main()
    print("{Car.BASIC.name} {Car.BASIC.speed} / {Car.FAST.speed} / {Car.SPECIAL.name}")
    print(Car.summary())                                // 3 cars made
```
Form A runs first, then B, then C - each top to bottom - before `main`; a class whose set-up
uses another class is set up after it, and two that need each other are a compile error that
shows the chain (`Factory can't use Car - Car is still being set up (Car -> Engine -> Factory
-> Car)`). A const static is set only in its class's set-up. Statics are freed last.

#### A constant in a class: one value, static by itself

<!-- example: syntax_class_consts | task: 68.2 | folder: 08_classes -->
```fusion
class Ship
    public const int MAX_CREW = 100                     // the same as static const - `static` optional
    public const int CREW_AND_GUESTS = MAX_CREW * 2     // known while compiling
    public const string KIND = "ship"
    public int crew = 5

    public int function room() : MAX_CREW - crew        // its bare name inside the class

void function main()
    Ship s = Ship()
    int[Ship.MAX_CREW] seats                            // a size, as a module const
    seats[0] = 1
    print("{@1} {@2} {@3}", Ship.MAX_CREW, Ship.CREW_AND_GUESTS, Ship.KIND)   // 100 200 ship
    print("{@1} {@2} {@3}", s.room(), s.MAX_CREW, seats.length)               // 95 100 100
```
A `const` in a class belongs to the class, never to one object (D.275): read it as `Ship.MAX_CREW`, by its bare
name inside the class, or through an object (`s.MAX_CREW` - any static can be read so, even through a child
class's object). Made only of written values and other such constants, it is worked out while compiling (62.1);
otherwise it is set in the class's set-up (forms A, B, C above). Changing it is a compile error.

#### Properties: read and written as a field, code behind them

<!-- example: syntax_properties | task: 68.1 | folder: 08_classes -->
```fusion
class Ship
    public string Name { get; private set; }            // implicit - written as a field
    property Speed: int { get; set; } = 10              // explicit - says it is a property
    property Id: int { get; }                           // read only - set in the constructor
    private int fuel = 50
    property Fuel: int                                  // bodies: `value` is the new value
        get
            return fuel
        set
            fuel = (value < 0) ? 0 : value
    property IsReady: bool { get: fuel > 0 }            // computed - never stored

    constructor(string name)
        Name = name                                     // a bare name inside the class
        Id = 7

class Inventory
    private List<string> items = ["sword", "shield"]
    property Items[int index]: string { get { return items[index] } set { items[index] = value } }

void function main()
    Ship s = Ship("Ada")
    s.Speed += 5                                        // get, then set
    s.Fuel = -3                                         // set's code keeps it at 0
    print("{@1} {@2} {@3} {@4} {@5}", s.Name, s.Id, s.Speed, s.Fuel, s.IsReady)   // Ada 7 15 0 false
    Inventory bag = Inventory()
    bag.Items[1] = "bow"                                // an indexed property
    print(bag.Items[0] + " and " + bag.Items[1])        // sword and bow
```
A property is a pair of methods - `get` and `set` - used as a field (D.273): `{ get; set; }` with no bodies keeps
the value itself and may start with one (`= 10`); `private set` (or `protected` / `internal`) lets only the class
set it; with no `set` it is read only - `{ get; }` set in the constructor. Public when nothing is written. An
interface may list one (`property Name: string { get; }`), a child class may `override` it, and a `readonly`
parameter can read it but not set it. A `static` property belongs to the class (`Fleet.Count`, its `{ get; }` set in
the static set-up); an `abstract property X: int { get; }` is given by each child class with `override property`.

#### Events: a class says "something happened"

<!-- example: syntax_events | task: 68.4 | folder: 08_classes -->
```fusion
class Button
    public string label = "OK"
    public event (Button) : void clicked                // a list of handlers - (Button) -> void too

    public void function press()
        print("[{label} pressed]")
        clicked(this)                                   // fire it: each handler, in the order added

void function sayHello(Button source)
    print("hello from {source.label}")

void function logPress(Button source)
    print("log: {source.label} was pressed")

void function main()
    Button ok = Button()
    ok.press()                                          // [OK pressed] - no handlers, nothing else
    ok.clicked += sayHello                              // add a handler
    ok.clicked += logPress
    ok.clicked += func(Button b) : print("a lambda sees {b.label}")
    ok.press()                                          // hello from OK, log: ..., a lambda sees OK
    ok.clicked -= sayHello                              // take one off
    ok.press()
```
An event is a list of functions the class owns (D.277): code outside signs one up with `+=` and takes it off with
`-=`; only the class fires it - `ok.clicked(ok)` from outside is an error, as is `ok.clicked = f`. With no handlers
firing does nothing; a handler that takes itself off while the event runs is safe. The handlers return nothing; a
lambda that reads a local waits for closures.

#### Annotations: `@deprecated` and `@todo`

<!-- example: syntax_annotations | task: 69.1 | folder: 08_classes -->
```fusion
@deprecated("use area() instead")
int function oldArea(int w, int h)
    return w * h

int function area(int w, int h) : w * h

class Ship
    @deprecated("use crewCount")
    public int crew = 3
    public int crewCount = 3

    @todo("make it faster")
    public void function sail()
        print("sailing")

void function main()
    int a = oldArea(2, 3)          // warning: 'oldArea' is deprecated: use area() instead
    int b = area(2, 3)
    print("{a} {b}")
    Ship s = Ship()
    print("{s.crew}")              // warning: 'Ship.crew' is deprecated: use crewCount
    s.sail()                       // @todo warns nothing - python main.py prog.fusion --todo lists it
```
An annotation goes right before a declaration - a function, class, struct, enum, field, method, constructor,
property or constant (D.280); `@deprecated` also before a notation (72.16d - see Notations). `@deprecated("why")` (the text optional) gives a warning at each use, naming why -
never inside the deprecated thing itself or its own class; `@todo("what")` marks work still to do. Built-in ones
only for now: any other `@name`, or one before a statement, is an error that lists the known ones.

#### Form B on any variable: a block right after the value

<!-- example: syntax_setup_blocks | task: 32.2d | folder: 08_classes -->
```fusion
class Engine
    public string kind = "none"
    public int power

class Car
    public int speed = 5
    public Engine engine = new Engine() {      // a field: every constructor runs this first
        engine.kind = "V6"
        engine.power = 300
    }

void function main()
    Car mine = new Car() {                     // a local
        mine.speed = 99
        mine.engine.power = 320
    }
    List<string> names = List<string>() {      // a List
        names.add("Ann")
        names.add("Bob")
    }
    print("{mine.speed} {mine.engine.kind} {mine.engine.power}")
    print(format("{@1} names", names.length()))
```
The block sets up that variable only - changing another variable in it is a compile error
(`The set-up block of 'mine' can only change 'mine' - change 'other' after the block`). A
class field's value may be any expression; each constructor sets it, then runs its block,
before its own body.

#### Builder blocks: the object's own names without its name

<!-- example: syntax_builder_blocks | task: 72.2 | folder: 08_classes -->
```fusion
class Section
    public string text = ""
    public void function para(string t)
        text = text + "  " + t + "\n"

class Page
    public string text = ""
    public int width = 40
    public List<Section> parts = []
    public void function title(string t)
        text = text + "# " + t + "\n"
    public Section function section(string name)
        Section s = Section()
        s.text = name + ":\n"
        parts.add(s)
        return parts[parts.length() - 1]
    public string function render()
        string all = text
        for s in parts
            all = all + s.text
        return all

Page function page()
    return Page()

void function main()
    Page report = page {                  // page without brackets - called: page()
        title("Sales report")             // report.title(...)
        width = 80                        // report.width = 80
        section("North") {                // builds the Section that section(...) returns
            para("Up 10%")                // that Section's para
        }
    }
    with report {                         // an object that already exists
        section("South") { para("Down 2%") }
    }
    print(report.render())
    print("width {report.width}")
```
Inside a set-up block or a `with` block, the object's own fields and methods are used without its name (D.329). A
name that is the object's and also a variable, parameter or function outside the block is a compile error naming
both - write `report.title(...)` or rename the other. A function with no parameters, written alone as the value of a
variable with a block, is called (`page { }`). `call(...) { }` builds the object of a class that call returns - a
struct is a value, so it is an error there. Lambdas inside the block keep their names as written.
A builder method that keeps a child returns it from where it keeps it - `parts.add(s)` then
`return parts[parts.length() - 1]` - since `s` has moved into the List (D.345).

#### Builders that check themselves: `implements Built`

<!-- example: syntax_builder_check | task: 72.10 | folder: 08_classes -->
```fusion
class Journal implements Built
    public int debits = 0
    public int credits = 0
    public void function debit(int n)
        debits = debits + n
    public void function credit(int n)
        credits = credits + n
    public Error function validate()                 // Built's one method - run as each builder block ends
        if debits != credits
            return Error("the journal does not balance: {debits} against {credits}")

void function main()
    Journal day = Journal() {
        debit(100)
        credit(100)
    }                                                // checked here - it balances
    print("day: {day.debits}")
    try
        Journal wrong = Journal() {
            debit(250)
        }                                            // checked here - thrown
        print("not reached")
    catch Error e
        print("{e}")
    try
        with day {                                   // a with block is checked as it ends too
            credit(5)
        }
    catch Error e
        print("{e}")
```
A class that implements the built-in interface `Built` gives `Error function validate()` (D.342). Every builder
block that builds it - a declaration's set-up block, a nested `call(...) { }` block (the inner one first), a `with`
block - ends with `validate()`; an Error it gives is thrown there (D.343, D.344), so `try` / `catch` handles it and,
uncaught, the program stops with its text. A class that does not implement Built is never checked, even with a
`validate` of its own. Checking written values while compiling comes later (72.10f), and so does the Error into a
second variable instead of a throw (with 72.8i).

#### Every problem at once: `problems()`

<!-- example: syntax_builder_problems | task: 72.16c | folder: 08_classes -->
```fusion
class Order implements Built
    public string customer = ""
    public int lines = 0
    public void function line(int count)
        lines = lines + count
    public List<Error> function problems()           // every problem, in the order found - empty when all is well
        List<Error> found = []
        if customer == ""
            found.add(Error("an order needs its customer"))
        if lines == 0
            found.add(Error("an order needs a line"))
        return found
    public Error function validate()                 // Built's own - the first problem, for a call by hand
        List<Error> all = problems()
        if all.length() > 0
            return all[0]

void function main()
    Order good = Order() {
        customer = "Ann"
        line(2)
    }                                                // checked - no problems
    print("{good.customer}: {good.lines}")
    try
        Order empty = Order() {
        }                                            // both problems, in one Error
    catch Error e
        print("{e}")
    try
        Order half = Order() {
            customer = "Bob"
        }                                            // one problem - thrown as it is
    catch Error e
        print("{e}")
```
A Built class may also give `List<Error> function problems()` (72.16c, D.387). When it does, the end of its builder
block calls `problems()` instead of `validate()`: an empty List is valid, one problem is thrown as it is, and several
are thrown in one Error listing them all in the order given (`2 problems:` and a line each). A `problems()` that gives
something other than a `List<Error>` is a compile error; a field named `problems` doesn't count.

#### Values in a DSL: the type checked, the value the developer's own - `exact`

<!-- example: syntax_dsl_values | task: 72.12 | folder: 08_classes -->
```fusion
interface Valid                                      // the developer's own - Fusion has none built in
    bool function validate(string value)

class BasesCheck implements Valid
    public bool function validate(string value)
        for i in range(0, value.length())
            char c = value[i]
            if c != 'A' and c != 'C' and c != 'G' and c != 'T'
                return false
        return value != ""

class Strand
    public exact long id = 0                         // only a long - an int variable is a compile error
    public money cost = 0.00
    private string bases = ""
    property Bases: string
        get
            return bases
        set                                          // the developer's check - every set goes through it
            if bases != ""
                throw Error("a strand's bases are never changed")
            BasesCheck rule = BasesCheck()
            if not rule.validate(value)
                throw Error("'{value}' is not a strand - only A, C, G and T")
            bases = value

void function main()
    int price = 12
    long code = 4711
    Strand s = Strand() {
        id = code                                    // a long into exact long
        cost = price                                 // an int into money - widened, nothing lost
        Bases = "TCCG"                               // the builder block sets through the property
    }
    string b = s.Bases
    print("{s.id} {s.cost} {b}")
    try
        s.Bases = "AAAA"                             // the property's own rule
    catch Error e
        print("{e}")
    try
        Strand bad = Strand() {
            Bases = "TXCG"
        }
    catch Error e
        print("{e}")
```
The compiler checks a value's type before the program runs, in a builder block as anywhere: a string into money, a
float into an int or a long into an int (narrowing) is a compile error; widening - an int into a long or into money -
is allowed, since nothing is lost (D.357). Whether the value itself is right is the developer's own code: a builder
block sets through the class's own property, so its setter runs, and calls the class's own functions - Fusion forces
no check of its own (D.358); a failure is thrown where the value is set (D.359). `exact` before a field's, a
parameter's or a variable's type takes only that type - an int variable into `exact long id` is a compile error,
fixed with `toLong(n)` (`money(n)` for money); a number as written still goes in (D.360). `exact` is not a reserved
word - only before a type.

#### readonly parameters: read, never changed

<!-- example: syntax_readonly | task: 32.2e | folder: 11_ownership -->
```fusion
class Account
    public int balance
    void function deposit(int amount)
        balance = balance + amount

void function report(readonly Account a, readonly List<int> moves)
    print(format("balance {@1}, {@2} moves", a.balance, moves.length()))
    List<int> sorted = byVal moves              // a copy may change
    sorted.sort()
    // a.balance = 0      - error: 'a' is readonly - report may read it but not change it
    // a.deposit(5)       - error: report calls deposit, which changes a

void function main()
    Account acc = Account()
    acc.deposit(40)
    List<int> moves = List<int>()
    moves.add(40)
    report(acc, moves)
```
A readonly parameter can't be changed in any way: assigned, through a field or element, by a
List / Map method or a method that changes its object, or by passing it to a function that
changes it (the compiler follows the calls). A variable that shares it is readonly too;
keeping it in a field or List, or returning it, is an error. A const or let may still be
changed by its own set-up block (`const Point p = Point(1, 2) { p.x = 5 }`).

#### Printing an object: its class name (until ToString)

<!-- example: syntax_object_text | task: 32.2f | folder: 08_classes -->
```fusion
class Car
    public string name = "Honda"

void function main()
    Car mine = Car()
    Car none = null
    print("{mine} / {none}")                  // Car / null
    print(toString(mine))                     // Car
    print(mine.name)                          // Honda - its fields print as usual
```
A class that doesn't implement ToString prints as its class name, and the compiler warns once
per class: `Car doesn't implement ToString - it prints as its class name 'Car'`. A null object
prints `null`. With ToString (Task 32.5b) it prints its own text:

<!-- example: syntax_to_string | task: 32.5b | folder: 03_strings -->
```fusion
class Car implements ToString
    string name
    constructor(string name)
        this.name = name
    string function toString() : "Car " + name

void function main()
    Car mine = Car("Honda")
    print("{mine}")                            // Car Honda
    print(toString(mine))                     // Car Honda
```

#### Interfaces: `interface`, `implements`, `is`, a cast in front

<!-- example: syntax_interfaces | task: 32.5a | folder: 08_classes -->
```fusion
interface Shape
    float function area()
    string function name()

class Circle implements Shape
    public float r
    constructor(float r)
        this.r = r
    float function area() : 3.0 * r * r
    string function name() : "circle"

class Square implements Shape
    float side
    constructor(float side)
        this.side = side
    float function area() : side * side
    string function name() : "square"

void function main()
    List<Shape> shapes = [Circle(1.0), Square(2.0)]
    for s in shapes
        print("{@1} {@2}", s.name(), s.area())  // each object's own function
    Shape first = shapes[0]
    if first is Circle
        Circle c = (Circle)first                 // back to the class - checked while running
        print("radius {@1}", c.r)
    try
        Square q = (Square)first                 // not a Square: a CastError
    catch CastError e
        print(e.message)                         // a Circle is not a Square
```
A class may implement several interfaces (`implements Shape, Named`), and an interface may build
on several (`interface Item implements Sized, Named`). A function with code in an interface is a
default method - only with `[interfaces] defaultMethods = true`.

#### Copies of objects: `byVal`, `Cloneable`, `nocopy`, `noshare`

<!-- example: syntax_object_copies | task: 32.5b | folder: 08_classes -->
```fusion
class Engine
    public string kind = "V8"

class Car
    public string name
    public Engine engine
    constructor(string name)
        this.name = name
        engine = Engine()

void function main()
    Car a = Car("Honda")
    Car b = byVal a                       // a new Car - and a new Engine
    b.engine.kind = "V6"
    print("{a.engine.kind} {b.engine.kind}")   // V8 V6
    Car c = byRef a                       // the same car, borrowed (Car c = a moves it)
    c.engine.kind = "V12"
    print(a.engine.kind)                  // V12
```
A class with a `nocopy` field (a connection, a lock) can't be copied unless it implements
`Cloneable` with its own `Car function clone()`, which `byVal` then calls; a `nocopy` field is set
only in a constructor or `clone()`. A `noshare` field is never handed out - `return byVal log`.

#### `copy(x)` and `copyDeep(x)`

<!-- example: syntax_copy | task: 70.1 | folder: 08_classes -->
```fusion
Fusion.Settings {
    memory.copy = "shallow"                  // what copy(x) makes - "deep" by default
}

class Engine
    public int power = 100

class Car
    public string name = "car"
    public Engine engine = Engine()

void function main()
    Car a = Car()
    Car deep = copyDeep(a)                   // always deep, as byVal a: a new Car and a new Engine
    Car flat = copy(a)                       // shallow here: a new Car, the same Engine (counted)
    flat.name = "flat"
    flat.engine.power = 200
    print("{a.name} {a.engine.power}")       // car 200 - the engine is shared
    print("{deep.name} {deep.engine.power}") // car 100
```
`copy(x)` follows `[memory] copy`: `deep` (the default) copies everything inside too; `shallow` makes a new object,
List, Map or struct whose Lists, Maps and objects inside are the original's, shared. Strings and numbers are always
copied; on a number `copy(5)` is the value. A copy never moves the original (D.033, MEM.008).

#### Moving: `[memory] ownership = "strict"`

<!-- example: syntax_moving | task: 48.1 | folder: 11_ownership -->
```fusion
class Car
    public string color
    constructor(string color)
        this.color = color

void function main()
    Car a = Car("red")
    Car b = a                     // with "move": b owns the car now
    // print(a.color) here: 'a' was moved to 'b' on line 8 - use byVal a for a copy
    a = Car("blue")               // a new value brings a back
    Car c = byVal b               // a copy: two cars
    c.color = "green"
    print("{a.color} {b.color} {c.color}")   // blue red green
```

#### Moving strings: `[strings] assignment = "move"`

<!-- example: syntax_string_moves | task: 70.2 | folder: 11_ownership -->
```fusion
Fusion.Settings {
    strings.assignment = "move"              // "copy" by default - a string acts as a value
}

void function main()
    string a = "Ann" + " Lee"
    string b = a                             // b owns the text now - nothing copied
    // print(a) here: 'a' was moved to 'b' on line 7 - use byVal a for a copy
    string c = byVal b                       // a copy: two strings
    a = "new"                                // a new value brings a back
    print("{a} {b} {c}")                     // new Ann Lee Ann Lee
```
With `"move"` a string is owned as a List is: assigning or storing it hands it over, passing it to a function lends
it, `byVal` copies. It needs `[memory] ownership = "strict"` (the default) - for restricted memory or strict
ownership (D.244; every case: Ownership.md truth table 1b).
A List, a Map, an object and a struct holding one move; numbers, strings and plain structs
are copied. Moving in only one branch of an `if`, or in a loop without a new value each
pass, is an error where the name is used next. "move" is the default (D.102); `"share"`
keeps two names on one object.

#### Borrowing: passing, elements, for loops

<!-- example: syntax_borrowing | task: 48.2 | folder: 11_ownership -->
```fusion
class Car
    public string color
    constructor(string color)
        this.color = color

class Garage
    public Car car
    void function park(Car c)          // keeps c in a field: park takes it (D.100)
        this.car = c

void function paint(Car c)             // only changes c: a borrow
    c.color = "blue"

string function colourOf(readonly Car c)
    Car seen = c                       // readonly: a local borrows it (Car c: colourOf would keep c - D.172)
    return seen.color

void function main()
    List<Car> fleet = [Car("red"), Car("white")]
    Car first = fleet[0]               // a borrow: fleet is frozen while 'first' is used
    paint(first)                       // passing borrows: first is back after the call
    print(first.color)                 // blue - the last use of 'first'
    fleet.add(Car("black"))            // fine: the borrow has ended
    Garage g = Garage()
    Car mine = Car("green")
    g.park(mine)                       // with "move": mine is moved into the garage
    // print(mine.color) here: 'mine' was moved to 'park' (which keeps it) on line 26
    for c in fleet
        print(c.color)                 // c borrows each car; g.car = c would be an error
    print("{@1} cars, {g.car.color} parked", fleet.len())
    print(colourOf(fleet[1]))          // white - lent, fleet unchanged
```
With `"strict"`: passing a value lends it for the call, unless the function keeps it (stores,
adds or returns it, or gives it to a local: `Car x = c` - D.172) - then the call moves it, and `c` after
`Car x = c` is an error. A `readonly` parameter, `byRef c` and `byVal c` stay a borrow or a copy. An element or a field read into a local, and a
for loop's variable, borrow: the owner can't change until the borrow's last use, and a borrow
can't be stored or returned (`byVal` copies it). A field or an element can't be moved out.

#### One writer, and storing `this`

<!-- example: syntax_one_writer | task: 48.7 | folder: 11_ownership -->
```fusion
class Car
    public string name
    constructor(string n)
        this.name = n

    void function register(List<Car> a, List<Car> b)
        a.add(this)                    // storing this shares the car - one car in both (D.103)
        b.add(this)

void function main()
    List<Car> fleet = [Car("Mini"), Car("Golf")]
    Car first = fleet[0]               // first borrows from fleet
    first.name = "Cooper"              // first is the one writer
    print("{@1} cars", fleet.len())    // reading fleet meanwhile is fine (D.123)
    // fleet.removeAt(0) here: 'fleet' can't change while 'first' borrows from it
    print(first.name)                  // Cooper - the last use of 'first'

    List<Car> forSale = List<Car>()
    List<Car> sold = List<Car>()
    Car c = Car("Polo")
    c.register(forSale, sold)
    sold[0].name = "Polo GTI"
    print(forSale[0].name)             // Polo GTI - the same car
    Car none = null
    if none is null                    // a null check: nothing registered
        print("no car")
    try
        none.register(forSale, sold)   // no check: a NullError, caught
    catch e
        print("caught")
```
With `[memory] ownership = "strict"`: while a borrow changes a value, the owner may still be
read, but changing it another way is an error until the borrow's last use. A method that
stores `this` shares the object: every collection holds the same one, and it is freed when the
last holder lets go. With `"relaxed"` neither rule applies - the before / after table:
[files/Ownership.md](Ownership.md) section 1.

#### At the call: `readonly`, `byVal`, `byRef`

<!-- example: syntax_at_the_call | task: 48.3 | folder: 02_functions -->
```fusion
class Account
    public int balance = 5
    public int logged = 0

void function show(Account a)          // only reads a
    print("balance {a.balance}")

void function log(Account a)           // changes a
    a.logged = a.logged + 1

void function main()
    Account acc = Account()
    show(readonly acc)                 // the caller's demand: show must not change acc
    // log(readonly acc) here: log changes 'a' (line 9) - 'acc' is passed readonly; pass byVal acc for a copy
    log(byVal acc)                     // log changes a copy
    print("logged {acc.logged}")       // logged 0
    log(acc)                           // a borrow: log may change it, then hands it back
    log(byRef acc)                     // the same, written out
    print("logged {acc.logged}")       // logged 2
```
`readonly` at a call is checked through every call the function makes; when it changes or
keeps the value there are two errors - at the call, and at the line that changes it, naming
the call. `byRef` works on a List, a Map and an object. With `[memory] ownership = "strict"`,
`byRef` / `readonly` only lend: given to a function that keeps its parameter, they are an
error, and `Car b = byRef a` is a local borrow.

#### A getter lends: its result borrows from the object

<!-- example: syntax_getters | task: 48.9 | folder: 08_classes -->
```fusion
class Engine
    public string kind
    constructor(string kind)
        this.kind = kind

class Car
    public Engine engine = Engine("V8")
    Engine function getEngine() : this.engine     // returns its own field: a borrow of the car

void function main()
    Car car = Car()
    Engine e = car.getEngine()         // e borrows from car - car is frozen while e is used
    e.kind = "V6"                      // a change through the borrow reaches the car
    print(car.engine.kind)             // V6 - e's last use is over, car may be used again
    Engine spare = byVal car.getEngine()   // a copy, to keep
    car.engine = Engine("V12")
    print("{spare.kind} {car.engine.kind}")    // V6 V12
```
A function returning a part of its object (or of a parameter it borrows) lends from it - so
does one returning a new object made with such a part, like an iterator holding its
collection (D.109). The result can't be stored or returned elsewhere; `byVal` copies it.

#### A readonly result, and a deep `const`

<!-- example: syntax_readonly_result | task: 50 | folder: 11_ownership -->
```fusion
class Engine
    public int power = 90
    void function tune()
        this.power = 100

class Car
    public string name = "Mini"
    public Engine engine = Engine()
    public readonly Engine function getEngine()   // the caller may read it, not change it
        return this.engine
    void function rename(string n)
        this.name = n

void function main()
    Car car = Car()
    Engine e = car.getEngine()           // a read-only borrow of car's engine
    print("{@1}", e.power)               // 90 - reading is fine
    // e.tune() here: 'e' holds the readonly result of getEngine - tune changes it
    Engine mine = byVal car.getEngine()  // a copy - it may change
    mine.tune()
    print("{@1}", mine.power)            // 100
    const Car frozen = Car()
    print(frozen.name)                   // Mini - reading is fine
    // frozen.rename("Golf") here: 'frozen' is const - rename changes it
    Car other = byVal frozen             // a copy may change
    other.rename("Golf")
    print(other.name)                    // Golf
```
`readonly` before a function's result type is part of its signature: the caller gets a read-only
borrow and follows the readonly rules - no field set, no method or function that changes it, not
kept; `byVal` gives a copy that may change, `byRef` is an error. A readonly number or string result
is a copy, so `readonly` does nothing there (a warning). `const` on an object is deep: nothing in it
may change, except in its own set-up block. Every case: files/Ownership.md "Truth table 4b".

#### Threads and services: `go`, `service`

<!-- example: syntax_services | task: 42.52 | folder: 11_ownership -->
```fusion
class Account
    public int balance = 0
    constructor(int balance)
        this.balance = balance
    public void function withdraw(int amount)
        if balance >= amount
            balance -= amount

void function count(service int hits, int times)     // a service parameter: the caller's service itself
    for i in range(0, times)
        hits += 1                                    // one step - never a lost update

void function main()
    service int hits = 0                 // several threads change it: a service
    go count(hits, 10000)                // a thread runs the call
    go count(hits, 10000)
    print("hits: {hits}")                // waits here for both threads given hits: 20000

    service Account bank = Account(1000)
    go bank.withdraw(800)                // a method on a service: the whole method one step
    go bank.withdraw(800)
    print("bank: {bank.balance}")        // 200 - one 800 passes, never -600

    Account shop = Account(500)          // a plain object
    go shop.withdraw(300)                // given to threads: a service for the time
    go shop.withdraw(300)
    print("shop: {shop.balance}")        // 200 - then plain again
    shop.withdraw(50)
    print("shop: {shop.balance}")        // 150
```
`go f(x)` / `go x.method()` runs a call that gives nothing on a thread of its own. Values are copied into it; a
`service` - an `int`, a `long` or a class's object, always with a value - is shared: each statement on it is one
step under the compiler's lock (or one atomic for a number service whose every use is a single step). A plain object,
List or Map given to threads becomes a service for the time (D.398). The parent waits where it next uses a value a
thread was given, and at the end of the block that started it (D.397) - never a lost thread. The rules and their
truth tables: files/Service.md "The prototype (42.52)".

#### Several steps as one: `service(x).run`, and a thread's error

<!-- example: syntax_service_run | task: 42.52 | folder: 11_ownership -->
```fusion
class Person
    public string name = ""
    constructor(string name)
        this.name = name

class Account
    public int balance = 0
    public Person owner
    constructor(int balance)
        this.balance = balance

void function takeOut(service Account account, int amount)
    service(account).run                         // the check and the change: one step
        if account.balance >= amount
            account.balance -= amount

void function overdraw(service Account account, int amount)
    service(account).run
        if account.balance < amount
            throw Error("only {account.balance}, not {amount}")
        account.balance -= amount

void function main()
    service Account account = Account(1000)
    for i in range(0, 5)
        go takeOut(account, 300)                 // five threads race for 1000
    print("left: {account.balance}")             // 100 - exactly three pass, every run

    try
        go overdraw(account, 500)                // the thread fails ...
        print("started")                         // needs nothing from it: runs at once
    catch Error e                                // ... its error thrown at the wait, the end of try
        print("caught: {e.message}")

    service(account).run                         // the owner is null: with a check it runs on
        string owner = account.owner?.name ?? "none"
        print("owner: {owner}")
    try
        service(account).run
            print(account.owner.name)            // no check: a NullError - the service given back
    catch NullError e
        print("caught a NullError")
    print("left: {account.balance}")             // the service is free again
```
Inside `service(x).run` no other thread touches `x` until the block ends - a `return`, `break` or error leaving it
gives the service back. A thread's error is thrown where the parent waits for it (D.396); several failing are one
Error with a line each. An error leaving the parent stops its threads safely, at their next loop pass or call, with a
CancelledError (D.399, D.400). Not in the prototype - each a compile error: a service of another type, a service as a
field, one statement or thread with two services (groups, 42.3), `go` or a second service inside `run`.

#### The null guard: `?.` and `??`

<!-- example: syntax_null_guard | task: 52.8 | folder: 10_errors_and_null -->
```fusion
class Person
    public string name
    public int age
    public Person spouse
    constructor(string n, int a)
        this.name = n
        this.age = a
    void function greet()
        print("hi {name}")

void function main()
    Person nobody = null
    Person ann = Person("Ann", 30)
    ann.spouse = Person("Bob", 31)
    nobody?.greet()                          // skipped - nobody is null
    ann?.greet()                             // hi Ann
    int age = nobody?.age ?? -1              // -1 - ?? gives the default
    print("{@1}", age)
    if ann?.age >= 18                        // a guarded test is false on null (a warning: D.116)
        print("adult")
    if nobody is null                        // null on its own path - never !(nobody?.age >= 18)
        print("ask for ID")
    string partner = ann?.spouse?.name ?? "none"   // every link checked
    print(partner)                           // Bob
    Person someone = nobody ?? Person("New", 1)    // the object, or the default
    print(someone.name)                      // New
```
`?.` reads through an object that may be null: a call is skipped, a test in a condition is false,
and a value needs a default you write with `??` - `int a = nobody?.age` alone is an error (nothing
changes silently). `!` around a `?.` test is an error - it would turn "unknown" into "yes"; test null
on its own (D.116; `[conditions] notAroundGuard = true` allows it with a warning). An object surely
null when passed (`Car c = null` then `drive(c)`) is an error too (D.117). Before `?.` stands a variable or a field path - after a call, store the result
first. A string, array, List or Map is never null, so `?.` on one does nothing (a warning).

#### Strict mode: null checks forced

<!-- example: syntax_strict_null_checks | task: 70.5 | folder: 10_errors_and_null -->
```fusion
Fusion.Settings {
    safety.mode = "strict"                   // every warning an error - and null checks forced
}

class Engine
    public int power = 100

class Car
    public Engine engine

int function powerOf(Car car)
    if car is null                           // a parameter may be null: checked first
        return 0
    Engine motor = car.engine
    if motor is not null
        return motor.power                   // ok - checked
    return motor?.power ?? 0                 // ok - the guard is a check too

void function main()
    Car car = Car()                          // a new object is never null
    car.engine = Engine()
    print("{@1}", powerOf(car))              // 100
    // Engine motor = car.engine, then motor.power: 'motor' may be null here
```
In strict mode `.` on an object that may be null - a parameter, a field, a call's result, a loop value - needs a
check first: `if x is not null`, `x?.name`, `case null`, or `if x is null` that leaves. A new object and `this` never
need one (70.5, D.272; every case: Nullable_Values.md Table 3).

#### `Default`: an object that is never null

<!-- example: syntax_default | task: 32.5b | folder: 08_classes -->
```fusion
class Settings implements Default
    public int size = 3
    private constructor()                 // may be private - the compiler calls it
        size = 5

void function main()
    Settings s                            // made when declared: Settings()
    s.size = 9
    s = null                              // the old one goes, a new default one comes
    print("{@1}", s.size)                 // 5
```

#### Inheritance: `inherits`, `override`, `super`, `typeOf`

<!-- example: syntax_inheritance | task: 32.7 | folder: 08_classes -->
```fusion
class Person
    public string name
    constructor(string name)
        this.name = name
    string function greet() : "Hi, I am " + name

class Employee inherits Person           // `extends` too - one parent only
    constructor(string name)
        super(name)                      // the parent's constructor, first
    override string function greet() : super.greet() + " and I work"

void function main()
    Person p = Employee("Bob")
    print(p.greet())                     // Hi, I am Bob and I work - the object's own
    print(typeOf(p))                     // Person.Employee
```
`abstract class` can't be made and `abstract` functions must be given below; `sealed` stops a
class being inherited or a function overridden; `protected` is for the class and the classes
below it. Fusion favours holding an object (composition) over inheritance. Every function can be
overridden already, so `virtual` has no job: a reserved word, an error that says so (68.3, D.276).

#### `foreach`, and a collection of your own: `Collection<T>`, `Iterator<T>`

<!-- example: syntax_foreach | task: 32.4 | folder: 05_collections -->
```fusion
void function main()
    List<string> names = ["Ann", "Bob"]
    foreach (string n in names)           // or: foreach n in names
        print(n)
    int[3] scores = [7, 8, 9]
    foreach s in scores
        write("{s} ")
    print("")
    // names.add("Cy") inside the loop would be a compile error - build a new List instead
```
A List is a `Collection<T>` value too (Task 32.6) - its own functions answer:

<!-- example: syntax_list_collection | task: 32.6 | folder: 05_collections -->
```fusion
int function total(Collection<int> c)       // any Collection<int> - a List, or a class of your own
    int sum = 0
    foreach n in c
        sum = sum + n
    return sum

void function main()
    List<int> xs = [1, 2, 3]
    Collection<int> c = byRef xs            // the same List, borrowed
    c.add(4)
    print("{@1} {@2}", total(xs), xs.len())  // 10 4
```

A class of your own can be looped over: `class Team implements Collection<Person>` gives
`Iterator<Person> function iterator()` (a new one each time) and the other Collection functions
(add, remove, length, isEmpty, contains, addAll, removeAll, keepOnly, clear); the iterator
`implements Iterator<Person>` with `bool function hasNext()` and `Person function next()`.

#### A struct holding an object

<!-- example: syntax_struct_objects | task: 32.6 | folder: 07_structs -->
```fusion
class Person
    public string name
    constructor(string name)
        this.name = name

struct Record
    int id
    Person person                         // an object: null until set
    List<int> scores                      // never null - empty

void function main()
    Record r
    if r.person is null
        r.person = Person("Ann")
    Record copy = byVal r                 // a copy: its own Person and List (r alone would move)
    copy.person.name = "Bo"
    print("{r.person.name} {copy.person.name} {@1}", r.scores.len())   // Ann Bo 0
```

#### Commas between struct fields

<!-- example: syntax_struct_commas | task: 32.12 | folder: 07_structs -->
```fusion
struct Point { int x, int y }             // on one line: commas between the fields

struct Size
    int w                                 // on new lines: no comma needed
    int h

void function main()
    Point p = Point(1, 2)
    Size s = Size(3, 4)
    print("{@1} {@2} {@3}", p.x + p.y, s.w, s.h)
```

#### Methods inside a struct (`[structs] functions = true`)

<!-- example: syntax_struct_methods | task: 32.1 | folder: 07_structs -->
```fusion
struct Counter
    string name
    int count

    void function add(int n)            // this is the struct itself - the caller's one
        count = count + n               // a field by its bare name (or this.count)

    void function reset()
        count = 0

    string function show() : format("{@1}: {@2}", name, count)

void function main()
    Counter c = Counter("clicks", 0)
    c.add(3)
    c.add(2)
    print(c.show())                     // clicks: 5
    c.reset()
    print(c.show())                     // clicks: 0
```
Off by default (structs hold values); `examples/07_structs/fusion.toml` turns it on for this example.

#### A struct building on a struct: `implements` (or `extends` / `includes`)

<!-- example: syntax_struct_parents | task: 32.8 | folder: 07_structs -->
```fusion
struct Person
    string name
    string tel

    void function greet()
        print("Hi {name}")

struct Employee implements Person       // Person's fields first, then its own
    string employeeID
    string tel                          // Person has tel too: a warning, both kept

void function welcome(Person p)         // an Employee can go here - its Person part
    p.greet()

void function main()
    Employee e = Employee("Jeff", "082", "E7", "011")
    e.name = "Jeffrey"                  // Person's field
    e.Employee.tel = "012"              // a name both have needs the struct's name
    e.greet()                           // Person's method
    welcome(e)
    print("{e.Person.tel} {e.Employee.tel}")
```
`welcome` gets a copy of the Person part only. The method `greet` needs `[structs] functions`.

#### A whole struct as text, and `toCSV`

<!-- example: syntax_struct_text | task: 32.13 | folder: 07_structs -->
```fusion
struct Point
    int x
    int y

struct Person
    string name
    int age
    Point home

void function main()
    Person ann = Person("Ann", 30, Point(1, 2))
    print("{ann}")                      // name : "Ann",age : 30,home : {x : 1,y : 2}
    print(ann.toCSV())                  // a heading row, then a row of values
    Person[] team = [ann, Person("Bo", 41, Point(3, 4))]
    print(team.toCSV(";"))              // one heading row, one row per person
```
Prints:
```
name : "Ann",age : 30,home : {x : 1,y : 2}
Person.name,Person.age,Person.home.x,Person.home.y
"Ann",30,1,2
Person.name;Person.age;Person.home.x;Person.home.y
"Ann";30;1;2
"Bo";41;3;4
```
`toCSV` works on any struct, a one-dimensional array or a `List` of structs; the delimiter is
`","` when left out. A field both a struct and the one it builds on have is printed with its
struct's name (`Person.tel : "082",...,Employee.tel : "011"`).

#### Your own functions as methods: `p.moved(1, 2)` is `moved(p, 1, 2)`

<!-- example: syntax_functions_as_methods | task: 44.2 | folder: 02_functions -->
```fusion
struct Point
    int x
    int y

Point function moved(Point p, int dx, int dy) : Point(p.x + dx, p.y + dy)
int function twice(int n) : n * 2

void function main()
    Point p = Point(1, 2)
    Point q = p.moved(10, 20).moved(1, 1)     // any function, on its first argument - chained
    print("{p.x} {p.y} -> {q.x} {q.y}")       // p is unchanged: the function got a copy
    print("{@1}", 21.twice())                 // on built-in values too
```
List / Map methods (`xs.add`) and an enum's `toString` / `toInt` come first. A struct holds
values only - a function inside a struct is a later `settings.toml` option (off by default).

#### Modules and `import` (several files - not built as a single example)

```text
shop/
  main.fusion          <- the program
  money/price.fusion   <- module money: every .fusion file in the folder
  money/format.fusion
  geometry/shapes/area.fusion   <- module geometry.shapes
```
```fusion multi-file
import money                    // money.make(5), money.Price
import money.Price              // Price, without a prefix
import geometry.shapes          // the last part of the path: shapes.square(4)
import lib.utils as libutils    // an alias
import geometry { square, circle as c }   // some names, one renamed (Task 63) - from geometry import square works too

void function main()
    money.Price p = money.make(1999)
    print("{@1} {@2}", money.show(p), shapes.square(4))
```
```fusion multi-file
// money/price.fusion - only `public` names can be used by other modules
public struct Price
    int cents
public Price function make(int cents) : Price(cents + fee())
internal int function fee() : 50 // only module money (or its namespace) sees it
```
Some names at once (Task 63, D.241-D.243): `import geometry { square, circle }` or Python's `from geometry import
square, circle` - each as `import geometry.square`; `as` renames one (`{ square as sq }`). Imports may also be
written as a block - `import` alone, then one import per indented line, or `import { ... }` - though one per line is
the usual style. The project examples/13_projects/shapes uses each form.

Who can use what (Task 32.2h): `public` - everyone; `internal` - the namespace (a file
without one: its module); `private` - the class, and on a top-level class, struct, enum or interface its module
(D.212); on a top-level function it is an error. Nothing written: fields and module variables private, everything
else public.

#### Namespaces, libraries and full names (Task 57)

```text
app/
  main.fusion
  settings.toml                    <- [libraries] Acme = "../vendor/Acme"
  Shop/Database/store.fusion     <- namespace Shop, module Database - the folder says so
vendor/Acme/Database/conn.fusion <- namespace Acme, module Database - a supplier's library
vendor/Acme/Pool/pool.fusion
```
```fusion multi-file
// vendor/Acme/Database/conn.fusion - in a namespace: a structured module (D.205, D.212)
namespace Acme                   // optional - must match the folder (D.204)
module Database                  // optional - must match the folder

public class Connection
    public string url

private static int made = 0                                 // its module only
public static Connection function connect(string url)      // a static function: a factory, used sparingly
    made = made + 1
    return Connection(url)
internal static int function retries() : 3                 // every module of Acme sees it (D.207)
```
```fusion multi-file
import Acme.Database as AcmeDB        // two Database modules: an alias for one (D.209)
import Acme as A                      // a whole namespace: A.Pool.size()
import Shop.Database                  // used as Database
import "../vendor".Acme.Pool          // not in [libraries]: the folder holding the namespace (D.213)
import Fusion.Currency                // Fusion's own (D.210); Fusion.Core - print, write ... - is always there

void function main()
    AcmeDB.Connection c = AcmeDB.connect("db://stock")
    print(Database.name())
    print(Acme.Database.connect("db://x").url)     // the full name, once imported (D.208)
    Fusion.Core.print("print's full name")
```
A function or variable at the top of a module in a namespace without `static` is static all the same - the
compiler adds it, with a warning asking for it to be written. A module folder without a namespace (`money/`) and
the main file are free, as before; the main file has no `namespace` or `module` line. A whole project to try:
`examples/13_projects/suppliers/`.

Each file imports what it uses; files of one module share all their names; each module is
loaded once, so modules may import each other. A whole project to try: `examples/13_projects/shop/`.
`python main.py main.fusion --interface` prints the public names of every module it imports - a parameter the
function keeps marked `Car c (kept)` (a call moves the argument, D.100), a readonly one `readonly Car c`;
`--interface Acme` every module of a namespace.

#### A DSL package: `notation` and `import dsl`

A module may declare notations - short forms - `notation pattern : replacement` (Task 72.3, D.332): words, symbols
and holes `{name}`, then after the first `:` an expression using every hole. `sugar` is the same declaration, the
quick word (D.334): `notation` for libraries and professional code, `sugar` for small projects. Preferred at the top of
the file, after its imports - but it works wherever it is written. A file that imports the module with `import dsl`
writes them as if they were Fusion's own - only that file; it also gets the package's public names without the prefix.
```fusion multi-file
// com/myshop/Pricing/Pricing.fusion
notation {percent}% over {over} : Discount(percent, over)

public struct Discount
    int percent
    money over
```
```fusion multi-file
// Ledger/Journal.fusion - sugar, the quick word, then classes with debit / credit methods
sugar debit {account} {amount} : debit(account, amount)
```
```fusion multi-file
// main.fusion
import dsl com.myshop.Pricing
import dsl Ledger

void function main()
    Discount loyal = 10% over 1000m              // Discount(10, 1000m) - % is not the remainder here
    List<Discount> deals = [5% over 200m, 15% over 5000m]
    Journal sale = Journal() {
        debit "cash" 1350m                       // a statement: sale.debit("cash", 1350m) (72.2's builder block)
    }
```
A pattern is tried where a value starts and at the start of a statement; a hole takes one simple value - a literal,
a name, a call, a member, or anything in brackets (`(a + 5)% over limit`). Never a silent pick: two packages whose
patterns match the same text, or a pattern's word (`over`) that is also a name declared in the file, is a compile
error naming both. A whole project to try: `examples/13_projects/pricing/`.

#### Notation variations: places, typed, optional, repeated, block and whole-expression holes

A notation may say where it applies and what its holes take (72.15, D.335-D.337). The longest match wins; two that
still both fit are an error naming both.
```fusion multi-file
// Ledger/Ledger.fusion
notation debit {account: string} {amount: money} [memo {note}] in Journal : debit(account, amount, memo = note)
notation debit {account: string} {count: int} of {item: string} in Journal : debitStock(account, count, item)
sugar charge {amount...} to {account} as a statement : charge(account, amount)
notation route {stop: string} (, {stop})... : Route(stop)
notation machine {name} {block} : StateMachine(name) {block}
notation state {name} {block} in StateMachine : state(name) {block}
notation on {event} go {target} in State : on(event, target)
notation {a} '::' {b} in a List : Ratio(a, b)
```
```fusion multi-file
// main.fusion
import dsl Ledger

void function main()
    Journal sale = Journal() {
        debit "cash" 1350m                       // money - the first; only inside a Journal block
        debit "cash" 20m memo "invoice 42"       // the optional part given
        debit "stock" 12 of "chairs"             // an int and `of` - the second
    }
    charge price * qty + delivery to "sales"     // {amount...} - the whole expression, up to `to`
    Route r = route "Cape Town", "Worcester", "Beaufort West"   // stop: a List of three
    List<Route> trips = [route "A", "B", route "C"]             // two Routes - the list stops before `route`
    StateMachine door = machine "Door" {
        state "Closed" {
            on "open" go "Open"
        }
    }
    List<Ratio> rs = [1 :: 2, 3 :: 4]
```
- Places: `in arguments`, `in a List`, `as a statement`, `as a value` (a declaration's, an assignment's or a return's
  value), `in <Type>` (inside that class's builder block, or a class building on it); several with commas; none -
  anywhere. An unknown place is an error listing them
- A typed hole: `{amount: money}` - a value of another type doesn't match (`debit "cash" 12` - an error saying which
  hole took what); `{from: literal}` - text written in the source only, never a variable
- `[memo {note}]` - may be left out; its holes passed straight to a call's arguments, dropped when it is missing
  (the parameter's default is used)
- `(, {stop})...` or `(then {stop})...` - repeats, none or more times; the hole is a List of every value. A list by
  commas (72.16g, D.389) - in a call or a List it stops before a comma whose next item doesn't fit: a word starting
  another notation, or a value of the wrong type for a typed hole (`plan(route "A", "B", 5)` with `{stop: string}` -
  5 is plan's own); untyped, it takes every comma - brackets end it early: `plan((route "A", "B"), 5)`
- `{block}` - last in the pattern and the replacement: the block after it builds what the replacement makes
- `{amount...}` - a whole expression, read up to the pattern's next word
- `'::'` - a quoted symbol is a pattern symbol, `:` too; the first `:` not quoted ends the pattern
- Fusion's own `'é':'e'` pairs (71.2d) are a notation of its own (`src/stdlib/Fusion/notations.fusion`) -
  `ok ? 'x' : 'y'` stays the conditional
- A wrong type in a hole is said in the notation's words (72.16a, D.385) - the notation, its package and the hole, at
  the value; the Fusion it became on a second line:
```text
Discount d = "ten"% over 100m
main.fusion:4:18: the sugar '{percent} % over {over}' (com.myshop.Pricing): {percent} takes an int - got string
    it became: Discount("ten", 100m)
```
- `python main.py main.fusion --expand` lists each notation and builder block the program uses and the Fusion it
  became, by file and line - nothing is built (72.16b, D.386):
```text
main.fusion:6    10% over 1000m                         ->  Discount(10, 1000m)
main.fusion:13   block building sale (Ledger.Journal)   ->  sale.debit, sale.credit
main.fusion:14   debit "cash" 1350m                     ->  debit("cash", 1350m)
```
- `@deprecated("use ...")` on the line above a notation (72.16d, 69.1's annotation) - a warning at each use, naming the
  notation, its package and why; one per notation per line; never inside its own module, which may still use it; the
  program builds and runs as before. Only `@deprecated` goes on a notation - `@todo` there is an error:
```text
// Shop/Shop.fusion
@deprecated("use ship ... to ... instead")
notation send {box...} to {place} as a statement : send(box, place)
notation ship {box...} to {place} as a statement : send(box, place)

// main.fusion
send b to "Paris"
main.fusion:5:5: warning: the notation 'send {box} to {place}' from Shop is deprecated: use ship ... to ... instead
```
- Tests for a DSL's author (72.16e, D.388) - `python main.py tests.fusion --expand --expect expected.txt` checks the
  program as a build does (nothing is built - a test never reaches the program shipped), compares its expansion with
  the file (written once with `--expand > expected.txt`; spaces between the columns don't count), and checks each
  `// expect error: text` - that line must have an error containing the text, and every error must be expected.
  Without a file after `--expect`, only the errors; 0 when all is as expected, else each difference and 1:
```text
// tests.fusion
Discount d = 10% over 100m
Discount bad = "ten"% over 100m      // expect error: {percent} takes an int

> python main.py tests.fusion --expand --expect expected.txt
[OK] tests.fusion: the expansion matches expected.txt, 1 expected error(s) found
```

#### State machines and decision tables: `Fusion.StateMachine`, `Fusion.Rules`

Fusion's first domain DSL packages, in its own library (72.8, D.338-D.341) - `import dsl Fusion.X`, nothing to copy.
```fusion multi-file
// main.fusion - Orders/ holds struct Order (weight, country), int stock and bool function inStock()
import dsl Fusion.StateMachine
import dsl Fusion.Rules
import Orders

void function main()
    StateMachine life = machine "Order" start "New" {
        state "New" {
            on "pay" go "Paid"
        }
        state "Paid" {
            on "ship" go "Shipped" when Orders.inStock   // a guard: a function of no parameters giving bool
        }
        state "Shipped" {
        }
    }
    Error err = life.fire("ship")              // an Error - "Order: no move on 'ship' from 'New'"; the state stays
    life.fire("pay")                           // life.current is "Paid"; life.history ["New", "Paid"]
    DecisionTable<Orders.Order, money> shipping = table "Shipping" {
        when func(Orders.Order o) : o.weight < 1 and o.country == "ZA" give 50m
        when func(Orders.Order o) : o.weight < 1 give 120m
        otherwise give 300m
    }
    money cost = shipping.decide(Orders.Order(0, "ZA"))   // 50 - the first matching row wins
```
- A machine: states and events are strings, or enums - below (D.338, D.368); `fire(event)` returns an Error when the current
  state has no move for it, or its guard is false - the state stays (D.339); `canFire`, `current`, `history`. A move
  to no state, a start naming none, a state named twice - an Error thrown as the machine's block ends (72.10)
- A table: rows `when <test on the input> give <value>`, the first true one wins; `otherwise` required - without it
  an Error thrown as its block ends (D.340, 72.10); `rowFor(input)` - which row, -1 for otherwise. `hit` - how many
  rows may be true (D.367, below)
- A row's test is a lambda of the input - lambdas can't capture locals yet; a guard is a named function. A whole
  project to try: `examples/13_projects/rules/`

#### A table's hit rule: `hit = Hit.Unique`, `decideAll`

<!-- example: syntax_rules_hit | task: 72.8g | folder: 01_basics -->
```fusion
import dsl Fusion.Rules

void function main()
    DecisionTable<int, string> fees = table "Fees" {     // the default: Hit.First - the first true row wins
        hit = Hit.Collect                                 // every true row, in order
        when func(int kg) : kg > 10 give "heavy"
        when func(int kg) : kg > 20 give "oversize"
        otherwise give "standard"
    }
    for fee in fees.decideAll(25)                         // heavy, oversize
        print(fee)
    for fee in fees.decideAll(2)                          // standard - none true: the otherwise
        print(fee)
    DecisionTable<int, string> band = table "Band" {
        hit = Hit.Unique                                  // at most one row may be true
        when func(int age) : age < 18 give "child"
        when func(int age) : age >= 18 give "adult"
        otherwise give "?"
    }
    print(band.decide(30))                                // adult
```
- `hit` (D.367): `Hit.First` (the default) - the first true row wins; `Hit.Unique` - two true rows an Error thrown,
  naming both ("rows 1 and 2 are both true"); `Hit.Collect` - `decideAll(input)` gives every match in order, the
  otherwise when none; `decide` on a Collect table is an Error - it has many answers
- `decideAll` works on any table - on a First or Unique table it lists the rows that are true

#### A state machine of enums - the methods first, then the DSL

The DSL is a short way to call a class's own methods. First the methods, in normal code - each line one call:

<!-- example: syntax_machine_methods | task: 72.8f | folder: 01_basics -->
```fusion
import dsl Fusion.StateMachine                  // a plain import gives the full names: Fusion.StateMachine.State
import dsl Fusion.Rules

enum DoorState
    Closed
    Open
    Locked

enum DoorEvent
    Open
    Close
    Lock

bool function isHeavy(int kg) : kg > 10

void function main()
    StateMachine<DoorState, DoorEvent> door = StateMachine<DoorState, DoorEvent>("Door", DoorState.Closed)
    State<DoorState, DoorEvent> closed = door.state(DoorState.Closed)    // a state, and the moves out of it
    closed.on(DoorEvent.Open, DoorState.Open)
    closed.on(DoorEvent.Lock, DoorState.Locked)
    State<DoorState, DoorEvent> open = door.state(DoorState.Open)
    open.on(DoorEvent.Close, DoorState.Closed)
    door.state(DoorState.Locked)
    door.fire(DoorEvent.Open)
    print("{door.current}")                     // Open
    DecisionTable<int, string> fees = DecisionTable<int, string>("Fees")
    fees.hit = Hit.Collect
    fees.row(isHeavy, "heavy")                  // a row: a test of the input, and its value
    fees.row(func(int kg) : kg > 20, "oversize")
    fees.otherwise("standard")
    for fee in fees.decideAll(25)               // heavy, oversize
        print(fee)
```
The same machine with the DSL on top - `machine`, `state`, `on ... go` call those methods; inside the machine's
block a state or event is written short:

<!-- example: syntax_machine_enums | task: 72.8f | folder: 01_basics -->
```fusion
import dsl Fusion.StateMachine

enum DoorState
    Closed
    Open
    Locked

enum DoorEvent
    Open
    Close
    Lock

bool function hasKey() : true

void function main()
    StateMachine<DoorState, DoorEvent> door = machine "Door" start Closed {
        state Closed {
            on DoorEvent.Open go DoorState.Open           // Open is a state and an event - written in full
            on Lock go Locked when hasKey
        }
        state DoorState.Open {
            on Close go Closed
        }
        state Locked {
        }
    }
    door.fire(DoorEvent.Open)                   // outside the block: full names
    print("{door.current}")                     // Open
    Error e = door.fire(DoorEvent.Lock)
    if e
        print("{e}")                            // Door: no move on 'Lock' from 'Open'
```
- `StateMachine<S = string, E = string>` (D.372): `StateMachine` alone is the string machine; with enums a typo or an
  event where a state goes is a compile error (D.368)
- Short names inside the declaration's block only; a name in both enums (`Open`) must be written in full - a compile
  error says which; a local, a parameter or a function of that name keeps it

#### Units of measure: `double<Units.Distance>`, `12.5<m>`

<!-- example: syntax_units | task: 72.11 | folder: 01_basics -->
```fusion
// The unit is explicit, so nobody guesses: the Mars Climate Orbiter was lost to pound-force seconds read as
// newton-seconds, the Gimli Glider ran out of fuel when litres, pounds and kilograms were mixed up.
enum Imperial extends Units.Distance              // a library adds units to a kind (a toy set)
    ft(0.3048)
    mi(1609.344)

void function main()
    double<Units.Distance> trip = 12.5<km>        // any Distance unit - the value keeps the unit written
    trip = trip + 800.0<m>                        // the right in the left's unit: 13.3 km
    print(trip)
    double<Units.Distance<m>> rope = 30.0<m>      // the unit part of the type - always metres
    rope = trip.to(m)                             // converted by hand; `rope = trip` won't compile
    print(rope)
    double<Units.Distance> road = 3.0<mi>
    print("{road} - its unit is {road.unit}")
    if road < trip
        print("the road is shorter")
    int<Units.Distance<mm>> bolt = 4<cm>.to(mm)   // 40 mm - an int never loses a part
    print(bolt)
```
Units are the scaffolding for science and engineering libraries, shown with a toy kind, `Units.Distance` (um, mm, cm,
m, km - D.346: the real catalogue comes after 1.0, with experts). `double<Units.Distance>` holds any Distance unit and
keeps the one written (D.350); `double<Units.Distance<m>>` has its unit in its type (D.355). A value is written
`12.5<m>` - no space before `<` (D.349). `+` `-` and comparisons work within a kind, the right converted to the left's
unit; `* number`, `/ number`; `.value`, `.unit`, `.to(km)`; printed `13.3 km`. Another unit into a fixed one is a
compile error - `.to(m)` converts by hand - unless settings.toml has `[units] convert = "auto"`; another kind
(`5<s>` into a Distance) is always an error. `enum Imperial extends Units.Distance` adds units; `enum Mass extends
Units` a new kind; a name in two kinds (`g` - gram, g-force) is decided by where it goes, else written `<Mass.g>`
(D.353). An int never loses a part - `int<Units.Distance<m>> x = 50<cm>` is an error. Units multiplied by units:
below. Why: `files/Research/Units/Why_explicit_units.md`; a project: `examples/13_projects/units/`.

#### Combined units and temperatures: `90.0<km/h>`, `d / t`, `20.0<degC>`

<!-- example: syntax_units_combined | task: 72.11g | folder: 01_basics -->
```fusion
// Toy kinds - Fusion holds only Distance; the code that uses a kind declares it (D.373)
enum Time extends Units
    s(1.0)                                                // the base unit - factor 1.0
    min(60.0)
    h(3600.0)

enum Speed extends Units                                  // a combined kind: its units made from its parts
    per(Distance, Time)

enum Area extends Units
    times(Distance, Distance)

enum Temperature extends Units                            // a point: a factor and an offset to kelvin
    K(1.0)
    degC(1.0, 273.15)
    degF(0.5555555555555556, 255.3722222222222)

enum TemperatureChange extends Units                      // the difference of two points - no offset
    changeOf(Temperature)

void function main()
    double<Units.Distance<km>> d = 150.0<km>
    double<Units.Time<h>> t = 2.0<h>
    double<Units.Speed<km/h>> v = d / t                   // Distance / Time is a Speed: 75 km/h
    print(v)
    double<Units.Speed> any = v
    print(any.to(m/s))                                    // 20.8333 m/s
    double<Units.Distance> half = v * 30.0<min>           // Speed * Time is a Distance: 37.5 km
    print(half.to(km))
    double<Units.Area<m2>> room = 4.0<m> * 5.0<m>         // Distance * Distance is an Area: 20 m2
    print(room)
    double<Units.Temperature> boil = 100.0<degC>          // a temperature is a point - with an offset
    print(boil.to(degF))                                  // 212 degF
    double<Units.Temperature<degC>> today = 20.0<degC>
    double<Units.Temperature<degC>> later = today + 5.0<degC>   // a point plus a change: 25 degC
    double<Units.TemperatureChange<degC>> rise = later - today  // two points make a change: 5 degC
    print(rise.to(degF))                                  // 9 degF - a change has no offset
```
- Combined kinds are declared by the code that uses them (D.369, D.373): `enum Speed` `per(Distance, Time)`, `enum Area`
  `times(Distance, Distance)` - their units made from the parts (`km/h`, `m/s`, `mi/h` once a library adds `mi`,
  `m2`, `km2`), written in `<>` and in `.to(km/h)`
- Distance / Time a Speed; Speed * Time, and Area / Distance, a Distance; Distance / Speed a Time; Distance *
  Distance an Area - the units fixed in the type: `km / h` gives `km/h`; any unit: worked in the base units (m/s, m2)
- A result no kind names (`t * t`, `v * v`) is a compile error listing the kinds; combined units take double
- `Units.Temperature` (K, degC, degF) is a point with an offset (D.370), `Units.TemperatureChange` the difference: a
  point + a change a point, a point - a point a change, a point + a point a compile error ("20 degC + 20 degC isn't
  40 degC"); a written value added to a temperature is a change
- Toy conversions: a scientifically tested Temperature library comes later; months and years belong to dates;
  logarithmic units (dB, pH) after 1.0

#### Versions: `Tax.Version.getVersion()`, `package.toml`, `[libraries]`

```fusion multi-file
// vendor/Acme/package.toml - a library's version beside its code
//   [package]
//   name = "Acme"
//   version = "1.4.2"
// Shop/Ledger/ledger.fusion - or on the module line
namespace Shop
module Ledger version "0.3.0-beta"

// settings.toml - the program's own version, and the version of a library the build uses
//   [project]
//   version = "2.0.1"
//   versionLibraries = true                              // --version lists the libraries too
//   [libraries]
//   Acme = { folder = "vendor/Acme", version = "1.4.2" }  // another version: a compile error

// main.fusion
import Acme.Tax
import Shop.Ledger

void function main()
    print("Shop " + Version.getVersion())                 // the program's own - Help -> About
    print("Tax " + Tax.Version.getVersion())              // a library's - "1.4.2"
    if Tax.Version.getVersion() != "1.4.2"                // the developer's own check - Fusion adds none
        print("built and tested with Tax 1.4.2")
    Version held = Ledger.Version                         // interface Version { string function getVersion() }
```
A version tells the developer which one they work with (D.361). A library states it in a `package.toml` beside its
code, or on its module line - both written must agree; the form is at least three numbers, major.minor.patch, then
anything after - `1.4.2.0`, `1.4.2-beta`, `1.4.2.alpha`, `1.4.2+145` (semantic versioning where it can - D.363); it
stays a string, as written - the program's own `[project] version` too (`"1.0"` an error, fix `"1.0.0"`). Fusion gives each library one `Version` - `Tax.Version.getVersion()` - and the program its
own, `Version.getVersion()` from `[project] version` (D.362, D.364); `""` when none is stated, never null. Fusion adds
no ordering or matching rules - the developer's own code checks what it needs. `[libraries]` may name the version the
build uses; another one is a compile error naming both. The built program answers `--version` with its own version,
and with `[project] versionLibraries = true` each library's too (D.365). A project: `examples/13_projects/versions/`.

#### Errors: `T, Error function`, capturing an error

<!-- example: syntax_errors | task: 26.2 | folder: 10_errors_and_null -->
```fusion
struct Ship
    string name
    int crew

Ship, Error function loadShip(string name)   // `, Error` marks it as able to fail -
    if name == ""                            // optional: any function may return an Error
        return Error("No name given", 400)   // a message, and optionally a code
    return Ship(name, 3)

Error function save(Ship s)                  // can fail, returns no value
    if s.crew > 2
        return Error("Too many crew on {s.name}")

void function main()
    Ship s, err = loadShip("")               // capture the error (`Error err` also works)
    if err                                   // true when there is one
        print("{err} (code {@1}, at {@2})", err.code, err.where)
    Ship ok, Error none = loadShip("Dawn")
    print("{ok.name}, no error: {@1}", not none)
    Error e = save(ok)                       // capture works on any call
    print("save: {e}")
    Ship last = loadShip("Last")             // not captured: an error would bubble up -
    print(last.name)                         // at main the program stops with its message
```

#### Whole numbers: overflow and wrapping

<!-- example: syntax_overflow | task: 27.2b | folder: 01_basics -->
```fusion
int function hash(string text)
    int h = 17
    unchecked                                // + - * inside wrap around on purpose
        for c in [1, 2, 3]
            h = h * 1000003 + c
    return h

void function main()
    int big = 2147483647
    try
        print("{@1}", big + 1)               // doesn't fit in an int: an OverflowError
    catch OverflowError e                    // (an ArithmeticError) - never a changed value
        print("{e}")
    print("{@1} {@2}", wrapAdd(big, 1), big.wrapMul(2))   // wrapping on purpose
    print("{@1} {@2}", hash("x"), 60 * 60 * 24)            // written numbers: no check
```
`[numbers] overflowWrap = true` in settings.toml makes all `+ - *` wrap (array bounds stay checked).

#### Whole numbers of other sizes: `long` and `short`

<!-- example: syntax_long | task: 47.1 | folder: 01_basics -->
```fusion
void function main()
    long population = 8100000000             // past an int's range: a long (64 bits)
    int perCity = 2000000
    long twice = population * 2              // an int with a long gives a long
    long fromInt = perCity                   // int -> long widens by itself
    short year = 2026                        // 16 bits: a written number -32768...32767
    int next = year + 1                      // a short's arithmetic gives an int
    print("{population} {twice} {fromInt} {year} {next}")
    int back = toInt(population / 10000)     // long -> int is written, and checked
    short small = toShort(back / 1000)
    print("{back} {small} {@1}", toLong("-9223372036854775808"))
    try
        print("{@1}", toInt(population))     // doesn't fit in an int: an OverflowError
    catch OverflowError e
        print("{e}")
    Map<long, string> ids                    // a long or short as a Map key, in a List, sorted
    ids[9000000000] = "nine billion"
    List<long> sizes = [population, 5, perCity]
    sizes.sort()
    print("{@1} {@2}", ids[9000000000], sizes[0])
```
A long is checked for overflow as an int is; a long stored as a `float` or `double` must fit exactly (a double
holds whole numbers up to 2^53). `toInt`, `toShort` and `toLong` take a whole number or text.

#### Wide whole numbers: `int128` and `int256`

<!-- example: syntax_wide_numbers | task: 47.7 | folder: 01_basics -->
```fusion
void function main()
    int128 big = 170141183460469231731687303715884105727   // past a long's range: an int128
    long perDay = 9000000000000000000
    int128 total = toInt128(perDay) + perDay      // widen one side first - long + long stays a long
    int256 huge = toInt256(big) * big            // arithmetic in the widest kind, checked
    print("{big}")
    print("{total}")
    print("{huge}")
    long back = toLong(total / 1000)             // narrowing is written and checked
    int128 read = toInt128("-12345678901234567890123")
    print("{back} {read}")
    try
        int128 over = big + 1                    // doesn't fit: an OverflowError
        print("{over}")
    catch OverflowError e
        print("{e}")
    List<int128> sizes = [big, 7, -3]             // in Lists, Maps, structs, sorted, matched
    sizes.sort()
    print("{@1} {@2}", sizes[0], sizes[2])
```
`int128` and `int256` are signed (negative values too). They never mix with a `float` or `double` - they hold more
digits than a double keeps. `toInt128` / `toInt256` take text or any whole number.

#### Writing numbers: exponents, suffixes, hex past 32 bits

<!-- example: syntax_number_notations | task: 47.9 | folder: 01_basics -->
```fusion
void function main()
    double g = 6.67e-11                 // an exponent - 1e6, 5.976E24, 1.5e3f too
    print("{@1}", g * 1e11 > 6.6)       // true
    decimal d = 1.25e2                  // exact: the places written are kept - 125.00
    print("{d}")
    long big = 0xFFFF_FFFF_FFFF         // hex past 32 bits: a long (int128, int256 as needed)
    print("{big}")                      // 281474976710655
    let price = 19.99m                  // m: money - the type is in the value
    let rate = 0.155dec                 // dec: decimal
    print("{price} {rate}")             // 19.99 0.155
    print("{@1}", Double.MAX > 1e308)   // the special values by name: MAX MIN EPSILON INFINITY NAN
```
A number has a digit on both sides of its point - `.5` and `5.` are errors that say "write 0.5" / "write 5.0" (D.195).
An exponent (`e` or `E`, a sign, digits) works with or without a point; past a double's range (`1e400`) it is a compile
error, never infinity. A written number takes the smallest type that holds it - a float, a double past a float's range
(D.196); stored as a decimal or money its digits are kept exactly, and a negative exponent adds places (`1.5e-3` is
0.0015). `m` (money) and `dec` (decimal) go on any number (`5m`); `f` / `d` give a float / double. Hex, binary and octal
up to 32 bits are a 32-bit pattern (`0xFFFFFFFF` is -1); past it they are their value. `Double.INFINITY` and
`Double.NAN` (and `Float.*`) are the only way to write those values.

#### Every type described: `FusionType`

<!-- example: syntax_fusion_type | task: 47.4 | folder: 01_basics -->
```fusion
void function main()
    int top = FusionType.INT.max                // min / max / default are the type itself - an int here
    print("{top} {@1}", FusionType.BYTE.max)    // 2147483647 255
    print("{@1} {@2}", FusionType.DOUBLE.size, FusionType.CLASS.canBeNull)   // 8 true
    for t in FusionType.values()                // every type: type, kind, size, canBeNull
        if t.size == 16
            print("{t}: {@1}", t.type)          // INT128: int128, MONEY: money
```
`FusionType` is a built-in enum - one value per type (INT, BYTE, SHORT, LONG, INT128, INT256, FLOAT, DOUBLE, DECIMAL,
MONEY, BOOL, CHAR, STRING, BYTES, LIST, MAP, STRUCT, CLASS, ENUM, ERROR), the numbers of files/tutorial/special/FusionTypes.html.
`type`, `kind`, `size` (bytes; -1 when it grows) and `canBeNull` are its fields; `min`, `max` and `default` have the
type the value describes, so the value is written: `FusionType.INT.max`. A type without them (`FusionType.STRING.max`)
is a compile error. Added to a program only when it uses FusionType.

#### At most n: `fixed(n)`

<!-- example: syntax_fixed | task: 47.5 | folder: 01_basics -->
```fusion
const int CODE_SIZE = 6

struct Item
    fixed(CODE_SIZE) string code                // at most 6 bytes - n a number or a constant

void function main()
    fixed(10) string name = "Ada"               // at most 10 bytes; the text may change
    name = "Ada Byron"
    fixed(3) List<int> scores = [90, 85]        // at most 3 - the 3 slots reserved at once
    scores.add(77)
    try
        scores.add(64)                          // a 4th: a CapacityError - nothing cut, nothing added
    catch CapacityError e
        print("{e}")                            // the List holds at most 3 (fixed(3))
    fixed(2) Map<string, fixed(4) string> codes // at most 2 keys, each value at most 4 bytes
    codes["a"] = "AB"
    Item it = Item("AB-123")
    print("{name} {@1} {@2} {it.code}", scores.len(), codes["a"])    // Ada Byron 3 AB AB-123
```
`fixed(n)` limits only the size - at most n characters of text (in `[strings] sizeUnit` - D.312), elements or keys; the values may change (`const`: nothing
changes - D.064). On a string, a List or a Map; anywhere a type is written - a variable, a struct field, a parameter, a
List's element or a Map's value. Written past n it is a compile error (`fixed(10) string s = "TOO-LONG-CODE"`); while
running a CapacityError, and the value stored before stays - never cut (D.020, D.202). A List's or Map's n slots are
reserved when it is made. An array that never changes size is `fixed int[10] a` (D.141). For now a fixed string is an
ordinary string whose length is checked; kept inline, without the heap, later with FSMA (D.203).

#### Exact numbers: `decimal`

<!-- example: syntax_decimal | task: 47.8 | folder: 01_basics -->
```fusion
void function main()
    decimal a = 0.1
    decimal b = 0.2
    print("{@1} {@2}", a + b, a + b == 0.3)        // 0.3 true - exact, never a double's 0.30000000000000004
    decimal price = 100.05                         // a written number keeps its places
    decimal sum = price + 200.125                  // + - exact, the larger scale kept: 300.175
    decimal vat = price * 1.155                    // * exact, the scales added: 115.55775
    decimal third = 1.00 / 3                       // doesn't end: 18 places, rounded once
    decimal quarter = 10.00 / 4                    // ends: exact, 2.50
    print("{sum} {vat} {third} {quarter}")
    print("{@1} {@2}", round(vat, 2), vat.round(2, Rounding.halfUp))       // halfEven unless a mode is named
    print("{@1}", divide(10.00, 3, 4, Rounding.down))       // places and mode written: 3.3333
    decimal read = toDecimal("-12.50")             // from text exactly - never from a float
    print("{read} {@1}", toDouble(quarter))
    try
        decimal cents = round(third, 2, Rounding.exact)     // the mode exact: rounding needed is an error
        print("{cents}")
    catch RoundingError e
        print("{e}")
```
A decimal is a whole number and its scale - the value an int128 (38 digits), up to 18 places; every step in between
is done in 256 bits and rounded once. A float or double never becomes a decimal by itself (write the number, or
`toDecimal(text)`). `[numbers] rounding` - halfEven (default), halfUp, down, up or exact - is the project's mode.

#### Money: `money`

<!-- example: syntax_money | task: 47.2 | folder: 01_basics -->
```fusion
void function main()
    money price = 123.45                        // its value 12345, scale 2 - the places written
    money rand = money(100.05, "ZAR", "R")      // a currency (3 letters) and a symbol (display only)
    print("{price} {rand}")                     // 123.45 R100.05
    print("{@1} {@2} {@3} {@4}", rand.value, rand.scale, rand.currency, rand.symbol)
    money total = rand + 200.125                // + - exact, the larger scale kept: R300.175
    money three = rand * 3                      // * by a whole number or a decimal - exact
    money vat = rand * 1.155
    print("{total} {three} {vat} {@1}", rand > 100)
    money yen = money(500, "JPY", "Y")
    try
        money mixed = rand + yen                // two currencies - convert one first
        print("{mixed}")
    catch CurrencyError e
        print("{e}")
    decimal amount = toDecimal(rand)            // the number alone, as a decimal
    money twice = money(amount * 2, "ZAR")      // and back
    print("{amount} {twice}")
```
`money` is 16 bytes - value (a long), scale, currency, symbol - never on the heap. Two amounts add when their
currencies are the same or one is empty. Dividing, rounding, converting and formatting are the Currency module's.

#### The Currency module: dividing, splitting, rounding, converting

<!-- example: syntax_currency | task: 47.2b | folder: 01_basics -->
```fusion
void function main()
    money bill = money(100.00, "ZAR", "R")
    print("{@1}", bill / 3)                        // R33.33 - the money's own places, rounded once
    List<money> shares = bill.split(3)            // parts that add up exactly: R33.34 R33.33 R33.33
    print("{@1} {@2} {@3}", shares[0], shares[1], shares[2])
    List<money> owners = bill.splitBy([70, 30])   // by ratios: R70.00 R30.00
    print("{@1} {@2}", owners[0], owners[1])
    print("{@1}", bill.percent(15.5))             // R15.50
    money raw = money(12.345, "ZAR", "R")
    print("{@1} {@2}", raw.settle(), raw.roundWith(2, Rounding.halfUp))   // R12.34 (Rounding.halfEven) R12.35
    money yen = bill.convert("ZAR", "JPY", 8.4211)   // your rate - never fetched; JPY has 0 places
    print("{yen} {@1} {@2}", Currency.places("KWD"), Currency.symbol("EUR"))
    print(money(1234567.891, "USD", "$").format())   // $1,234,567.891
```
The Currency module (`src/stdlib/Fusion/Currency/Currency.fusion` - module `Fusion.Currency`) is written in Fusion and added to a program that uses money. It
knows every ISO 4217 currency - its places and its symbol (at most 4 bytes; a longer one is kept as the code).

#### Custom error types

<!-- example: syntax_error_types | task: 26.9 | folder: 10_errors_and_null -->
```fusion
error ConfigError : FileError                // a custom error, extending Fusion's FileError:
    int line                                 // every Error field, FileError's path, its own
    int attempts = 1

error MissingConfig : ConfigError            // extends another error type
    message = "Config file not found"        // a default message (code = ... works too)

int function load(string path)
    if path == ""
        throw MissingConfig(path = "app.cfg", line = 0)   // message, code, then fields
    return 1

void function main()
    int n, ConfigError err = load("")        // a MissingConfig is a ConfigError too
    print("{err}: {err.path} line {err.line} (attempt {err.attempts}, n = {n})")
    ConfigError made = ConfigError("Bad value", 5, "app.cfg", 12)
    Error any = made                         // every error type is an Error
    print("{any} / {made.path} / code {@1}", made.code)
    match any                                // match on error types (a typo is a compile error)
        case MissingConfig: print("gone: {any.path}")   // inside, any is a MissingConfig
        case ConfigError: print("{any.kind}: line {any.line}")   // kind: the type's name
        else: print("something else")
    try
        load("")
    catch MissingConfig e                    // the first catch whose type matches takes it
        print("missing: {e.path}")
    catch e                                  // any other error - an untyped catch goes last
        print("{e.kind}: {e}")
    List<int> xs = [1, 2]
    try
        print("{@1}", xs[5] / 0)             // Fusion's own failures have types too
    catch LookupError e                      // IndexError, KeyError
        print("{e.kind}: {e}")
    catch ArithmeticError e                  // DivideByZeroError
        print("{e.kind}: {e}")
```

#### `try` / `catch` / `finally` / `throw`

<!-- example: syntax_try | task: 26.3 | folder: 10_errors_and_null -->
```fusion
int, Error function half(int n)
    if n % 2 == 1
        return Error("odd: {n}", 7)
    return n / 2

void function main()
    for n in [4, 3, 8]
        try                                  // an error in here goes to the catch
            print("{n} / 2 = {@1}", half(n))
        catch err                            // err: the Error
            print("caught: {err} (code {@1})", err.code)
            if err.code == 7
                continue                     // the finally still runs first
        finally                              // always runs
            print("done with {n}")
    try
        throw Error("stop here")             // throw works in any function
    catch err
        print("caught: {err}")
    int n, Error bad = toInt("12x")          // a built-in's failure is an Error too
    List<int> xs = [1, 2]
    try
        print("{@1}", xs[5])                 // index out of range, a missing file, ...
    catch err
        print("{bad} / {err}")
```

#### Stack traces: `err.trace` (Task 67.1)

Every error carries the functions it passed, innermost first - each one's line. An error nobody catches prints it
under its message. A rethrown error keeps its first trace and adds the new lines. The same line again is folded
(`at down (x.fusion:5) - repeated 999 more times`); at most `[errors] maxTraceLines` lines (64 by default, `max` no
cap), then `... N more`. `[errors] stackTraces = false` keeps none (no cost) - for small devices.

<!-- example: syntax_stack_trace | task: 67.1 | folder: 10_errors_and_null -->
```fusion
int function divide(int a, int b)
    return a / b                             // 10 / 0: a DivideByZeroError

int function average(int total, int count)
    return divide(total, count)

void function main()
    try
        print("{@1}", average(10, 0))
    catch err
        print(err.message)
        print(err.trace)                     // at divide (syntax_stack_trace.fusion:2)
                                             // at average (syntax_stack_trace.fusion:5)
                                             // at main (syntax_stack_trace.fusion:9)
```

#### `?` after a call: a mark, or a default (Task 67.3)

An error nobody captures already leaves the function (D.062); `f()?` marks where - the reader sees it, nothing else
changes. `[errors] markFailing = true` makes the mark required (an unmarked call that can fail is a warning). `T v,
Error err = f() ? value` makes sure v has a value - the default when the call failed - for something that must always
be there; the error is kept in err (never lost), and the default is a value or an object, never a call. Off by
default: `[errors] fallback = true`. `(c) ? a : b` is still the conditional, `?.` the null-safe dot.

<!-- example: syntax_question_mark | task: 67.3 | folder: 10_errors_and_null -->
```fusion
Fusion.Settings {
    errors.fallback = true                   // allow f() ? default (off by default)
}

int, Error function parsePort(string text)
    if text == ""
        return Error("no port given")
    return toInt(text)?                      // marked: its error leaves here too

string, Error function address(string host, string port)
    int p = parsePort(port)?                 // marked: an error goes on to the caller
    return "{host}:{p}"

void function main()
    print(address("local", "8080")?)
    int p, Error err = parsePort("") ? 80    // failed: p is 80, the error kept in err
    print("{p} ({err})")
    string a, Error bad = address("local", "x1")
    print("captured: {bad.message}")
```

#### Equality: `=`, `==`, `!=`, `===`, `!==`

<!-- example: syntax_equality | task: 18.3.5 | folder: 01_basics -->
```fusion
struct Point
    int x
    int y

void function main()
    int x = 2
    if x = 2                            // inside a condition `=` compares, like `==`
        print("x is 2")
    if x == "2" and 'a' == "a" and x == 2.0
        print("== compares values across a few types")
    if x !== "2"                        // === and !== also compare the type
        print("2 and \"2\" are different types")
    Point a = Point(1, 2)
    if a == Point(1, 2)
        print("structs compare field by field")
    int[3] n = [1, 2, 3]
    if n == [1, 2, 3] and n != [3, 2, 1]
        print("arrays compare element by element")
```

#### Project settings - `settings.toml` (optional, next to the source file)

`settings.toml` is the default; `settings.yaml`, `settings.json` or `settings.ini` work too (Task 31).
With no settings file, every setting keeps its default - nothing is written (D.227).
Every setting and its values: `files/fusionSettings.xml`.

Or in the code (Task 58.2, D.224, D.226) - first in the file that starts the program, used instead of the settings
file; the name alone when one section has it, `section.name` otherwise; braces or indented:
```text
Fusion.Settings {
    maxIterations = 100000
    numbers.rounding = "halfUp"
}
```
A block in another file (one it imports) is ignored, with a warning naming the file whose settings are used (D.228).

The settings a build really uses (Task 31.7, D.322) - nothing is built:
```text
python main.py main.fusion --settings   # every setting, its value, and where from: default, the file, Fusion.Settings
python main.py main.fusion --diff       # only those changed from their default, each with its default
```

#### Settings read in the code: `Fusion.Settings.name` (Task 61.4)

<!-- example: syntax_settings_in_code | task: 61.4 | folder: 12_files_and_programs -->
```fusion
void function main()
    int limit = Fusion.Settings.maxIterations           // the name alone when one section has it
    string mode = Fusion.Settings.safety.mode           // section.name otherwise
    long loops = Fusion.Settings.loopLimit              // each one's default - no settings file here
    print("maxIterations {limit}, mode {mode}, loopLimit {loops}")
    if Fusion.Settings.safety.mode == "fast"            // decided while compiling
        print("built for speed")                        // not built at all here
    else
        print("built to be safe")
```
With a `Fusion.Settings { }` block or a settings file, their values come from there. Every setting can be read, its value fixed when the program is built - it is inside the exe, so no settings file
is needed beside it; read only (D.232). These say how the app is built and runs; an app's own settings, loaded and
saved while it runs, are its own code's job.

#### How deep code may go: `nestingBytes` and `maxNesting` (HP.10)

<!-- example: syntax_nesting | task: HP.10 | folder: 12_files_and_programs -->
```fusion
Fusion.Settings {
    source.maxNesting = 8                    // this project's own limit - nestingBytes = 1 allows 255
}

int function twice(int n) : n * 2

void function main()
    int total = ((((1 + 2) * 3) + 4) * 5)    // 4 brackets deep - fine
    int doubled = twice(twice(twice(1)))     // a call inside a call - 2 levels
    int sum = 1 + 2 + 3 + 4 + 5 + 6 + 7 + 8 + 9 + 10 + 11 + 12   // a flat chain counts nothing
    print("{total} {doubled} {sum}")
```
Brackets, a call's arguments and blocks count together; one past the limit is a compile error naming the setting -
with `maxNesting = 3` the first line of `main` gives
`syntax_nesting.fusion:8:21: error: nested 4 deep - [source] maxNesting = 3 allows 3; set maxNesting larger in settings.toml`.
`[source] nestingBytes` sets the most: 1 byte 255 levels (the default), 2 bytes 65,535, 4 or 8 as deep as memory
allows - for generated code (flight software, big state machines). Never the compiler's own limit (D.413).

```toml
[project]
fusionSettingFormat = "TOML"     # TOML / YAML / JSON / INI - change it and the next compile
                                 # rewrites the file in that format (the old one kept as .bak)
name = ""                        # the program's file (greeter -> greeter.exe); "" the source file's name
version = ""                     # "1.2.0" - at least major.minor.patch; read as Version.getVersion(); set, `program --version` prints "name version"
main = ""                        # the file holding main ("src/app.fusion"): `python main.py` alone builds it

[indentation]
tabWidth = 4
allowMixed = true

[source]
allowUnicodeIdentifiers = false
caseSensitive = true            # false: names that differ only in case (count / Count) are an error
shadowing = false               # a name already used further out: an error; true: the nearest wins (::name, this.name)
strictTypes = false             # true: let / var an error - every type written, the fix names it (70.7)
maxChainOnLine = 0              # a warning for more calls chained on one line; 0: off (70.8)
minNameLength = 3               # strict mode: a shorter variable or parameter name is an error; 0: off (70.6)
nestingBytes = 1                # how deep brackets, arguments and blocks may go: 1 = 255 | 2 = 65,535 | 4 | 8 (HP.10)
maxNesting = "max"              # a specific limit below it (64 for a safety-critical project); a flat chain counts nothing

[strings]
encoding = "utf-8"               # utf-8 (default) | ascii - also named: utf-16, utf-32 (future)
maxLength = "max"               # no limit (default); a number (in sizeUnit) = longer strings are an error
sizeUnit = "characters"          # what a size counts: characters (default) | bytes - for strict sizes (71.1d)
nullBecomesEmpty = false         # a string is never null: s = null is an error | true: s becomes ""
assignment = "copy"              # string b = a copies | "move": handed over as a List is (needs strict ownership)

[stdlib]
layer = "std"                    # std (default) | alloc (no OS: no print, files) | core (no heap)

[memory]
ownership = "strict"             # strict (default): Car b = a hands it over, every rule | relaxed: shares
                                 # (was assignment = "move" | "share" - still read, with a warning)
moveFieldOut = false             # true: a field may leave a struct you own; the struct is then gone
copy = "deep"                    # what copy(x) makes - "shallow": the Lists, Maps and objects inside shared
boxLargerThan = "128B"           # an enum value whose data takes more bytes is kept on the heap - the enum
                                 # holds a pointer, so every value stays small (35.16c); at least 16

[modules]
variables = true                 # module-level variables (constants are always allowed)

[visibility]
required = false                 # true: public / internal / private written everywhere

[interfaces]
defaultMethods = false           # true: an interface's function may have code (a default)

[collections]
allowChangeWhileLooping = false  # true: a collection class of your own may change inside a loop over it

[arrays]
stackWarn = "16KB"               # an array on the stack larger than this: a warning (bytes - "512B", "1MB")
stackLimit = "64KB"              # larger than this: a compile error - use int:[] or a List (heap)
order = "columns"                # m[r][c][d]: loops and length go depth -> columns -> rows; "rows": as C;
                                 # "depthRows": depth -> rows -> columns
storage = "flat"                 # 2 or 3 dimensions in one block; "rect" comes later; JAGG per array (setStorage)

[conditions]
numbers = "positive"             # if / while count: count > 0 (default); "nonzero": count != 0;
                                 # "off": a condition must be a bool

[numbers]
overflowWrap = false             # true: whole-number + - * wraps (255 + 1 in a byte is 0)
autoWidening = false            # an int used as a float must fit exactly (else an error);
                                 # true: it widens automatically, with a warning

[errors]
returns = true                   # T, Error function / capturing errors (default on)
exceptions = true                # try / catch / finally / throw (default on)

[structs]
maxNestingDepth  = 3
warnNestingDepth = 3
stringStorage     = "owned"
stringMutable     = true
stringWarnLength = 64
holdCollections   = true        # a struct field may be a List / Map; false: an error

[build]
waitAtExit = false             # true: wait for a key before the window closes (development,
                                 # examples, testing) - each examples/ topic folder's settings.toml turns it on
stackSize = "8MB"                # the main thread's stack, the same on every system (35.16a) - Windows' own is
                                 # 1 MB; deep recursion past it is a StackOverflowError

[safety]
mode = "safe"                    # safe (default) | strict (every warning is an error) | unsafe
maxCallDepth = "max"           # endless recursion: caught by stack use; a number also counts
                                 # calls (memory-constrained devices) - a StackOverflowError

[generics]
enabled = true                  # generic functions, structs and classes of your own; false: an error
sharedStatics = false           # a generic class's statics: one set per copy; true: one for all

[ranges]
strictStep = false              # a step that misses the end: a warning; true: a compile error
decimals = false                # ranges over float, double, decimal, money; false: an error saying how to turn on
stepRequired = true             # a range of decimals writes its step; false: defaultStep
defaultStep = 0.1               # the step when not written (stepRequired = false)
rangeMaxStep = 3                # the finest step's places: 0.001; finer is an error

[enums]
upperCaseNames = false          # a value name not in capitals: allowed; true a warning; "strict" an error

[backend]
target = "c"
```

#### Running

```text
python main.py program.fusion     # -> program.c and program.exe
python main.py run tidy.fusion    # a script: built once (into the cache folder), then run - arguments after it
python check.py                   # tests, examples, leak check, ASCII, this file
```

#### Reserved words

```text
if else for while loop End break continue return match case
function func async await
class struct interface enum inherits implements property get set
public private protected static virtual override abstract sealed
const   true false null this   and or not is in
int float double string bool char byte short long void
Unique Shared Weak   go   try catch finally throw Error
```
`end` and `var` are ordinary names (Task 44.5): a lowercase `end` closes a block only right
before a block word (`end function`), and `var` is free until type inference exists.
`template` (Task 29.3) is special only before `string` and a name; otherwise it is a name too.
