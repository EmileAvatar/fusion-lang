# Classes: visibility, constructors, static set-up, Default

A design document for Task 32.2 and 32.5 (user decisions 2026-10-30). Status: built -
visibility (32.2a), constructors (32.2b), statics (32.2c: tests/test_statics.py), form B on
any variable (32.2d: tests/test_setup_blocks.py); the rest designed. Every permutation is in a truth table,
so each rule can be checked at a glance and turned into a test.

---

## 1. Visibility - what is public when nothing is written

| Where | Thing | Default | Written out | Notes |
|---|---|---|---|---|
| Inside a class | field | **private** | `public string name` | the class's own code only |
| Inside a class | function (method) | **public** | `private void function helper()` | |
| Inside a class | constructor | **public** | `private constructor()` | a class with none still gets the default `Car()` |
| Inside a class | static field / method | as a field / function | | private static fields, public static methods |
| Inside a class | any member | | `internal int stock` | the namespace (without one, the module) |
| Module level | struct | **public** | `internal struct Helper` | internal: its namespace / module |
| Module level | class | **public** | `internal class Helper` | a helper class strictly for the module |
| Module level | enum | **public** | `internal enum Mode` | |
| Module level | function | **public** (from 32.2h; private before) | `internal void function run()` | |
| Module level | module variable / constant | **private** - its module | `public int rate = 5` | Task 44.1 |
| Module level | `private` on a struct, class, enum, error type or function | **an error** | | nothing could use it - write `internal` |

**Built (32.2h, tests/test_visibility_levels.py):** three levels - `private` (the class),
`internal` (the namespace; a file without one: its module), `public`. `namespace Shop` is the
file's first line, before the imports: modules whose files share it see each other's internal
names and members. `[visibility] required = true` makes writing the level mandatory (main and
what the compiler makes need none).

| Used from | public | internal | private (a member) |
|---|---|---|---|
| the class's own functions | yes | yes | yes |
| another class in the same module | yes | yes | **no** |
| another module, same namespace | yes | yes | **no** |
| another module, another / no namespace | yes | **no** | **no** |

**Rule of thumb:** types are public, helpers are private. A thing is made private when it is
internal to the module and not useful outside it.

---

## 2. Constructors - who may call them

| Constructor | Form A (`= new Car()`) in its class | Form B (`= new Car() { }`) in its class | Form C (`static { }`) in its class | A method of the class | Another class / module |
|---|---|---|---|---|---|
| public (the default) | yes | yes | yes | yes | yes |
| private | **yes** | **yes** | yes | yes | **no - a compile error** |

- A private constructor is how a class makes a fixed set of objects or acts as a factory:
  `public const static Car HONDA = new Car("Honda")` (form A) works, `new Car("x")` in
  another class doesn't
- **Several constructors:** chosen by the number and types of the arguments; two that can't be
  told apart are a compile error. `this(...)` on a constructor's first line calls another;
  constructors calling each other in a circle are a compile error

---

## 3. Static set-up - three forms

```fusion
class Garage
    // Form A - direct
    public const static Car CAR = new Car()

    // Form B - self set-up: the block works on CAR3
    public const static Car CAR3 = new Car() {
        CAR3.setEngine("V6")
        CAR3.speed = 4
    }

    // Form C - the static block: any static of the class
    public const static Car CAR2
    static {
        CAR2 = new Car()
        CAR2.setEngine("V8")
        CAR3.setMake("Honda")
    }
```

| Form | Runs | May read | May change | Notes |
|---|---|---|---|---|
| A - direct | 1st, top to bottom | statics already set up | its own field (the value) | |
| B - self set-up | 2nd, top to bottom | statics already set up (form A, B above it) | **its own field only** | |
| C - `static { }` | 3rd, top to bottom | any static of the class | **any static of the class** | gives a `const static` declared without a value its one value |

| Question | Answer |
|---|---|
| Does public / private / const change the order? | No - A, then B, then C, whatever they are |
| When can another class use the statics? | Only once form C has finished |
| In which order are classes set up? | By dependency - Engine before Car when Car's set-up uses Engine |
| How does the compiler find a dependency? | What forms A, B and C name - classes, statics, constructors, methods - then what those constructors and methods name, until nothing new is found |
| Two classes whose set-up uses each other? | A compile error that shows the whole circle, e.g. `Car -> Engine -> Parts -> Factory -> Car`: "Factory can't use Car - Car is still being set up (Car -> Engine -> Parts -> Factory -> Car)" |
| Something the compiler can't see in advance (a call through a function value)? | A clear run-time error: "Car's statics aren't set up yet" |
| When does it all run? | Before `main` |
| When are statics freed? | Last, when the program ends (files/Object_Lifetime.md U10) - after module variables |
| Static methods | No `this`: `Car.make("x")` |
| Plain statics | `static int count` - set up like form A (0 when no value is given) |

---

## 4. Form B for any variable - not only statics

Form B (a block right after the value) works on any variable, field or static:

```fusion
Car mine = new Car() {
    mine.setEngine("V6")
}
List<string> names = List<string>() {
    names.noDuplicates()          // planned list options (Task 32.14)
    names.readOnlyAfterSetup()
}
```

| Where | Form B allowed | The block may change |
|---|---|---|
| A static field | yes | that field only |
| A local variable | yes | that variable only |
| A field of a class (its default) | yes | that field only |
| An array / List / Map | yes | that collection only - e.g. no duplicates, no null, read only (planned options) |

A set-up block may change the variable it sets up even when it is `const` or `let` - the
object is still being set up (user, 2026-10-30; built with 32.2e).

Built (32.2d): a class field's value may be any expression - each constructor sets the field
and runs its block first, in field order, before its own body (once, also when it hands over
with `this(...)`). Changing another variable in the block is a compile error.

**Builder blocks (72.2, D.329 - built):** inside a form B block, or `with obj { }` on an object that exists, the
object's own fields and methods are used without its name. Each row is a test (tests/test_builder_blocks.py):

| # | Name in the block | Found on the object | Found outside | Result |
|---|---|---|---|---|
| 1 | `title("x")` | a method | no | `p.title("x")` |
| 2 | `speed = 4` | a field | no | `p.speed = 4` |
| 3 | `print("x")` | no | a function | the outside one, as before |
| 4 | `title("x")` | a method | a function `title` | compile error naming both |
| 5 | `speed = 4` | a field | a local `speed` | compile error naming both |
| 6 | `total = 0` | no | a local `total` | error - the block changes only its own object |
| 7 | `int n = 3` | - | - | the block's own variable |
| 8 | `p.title("x")` | written in full | - | as written |
| 9 | `with q { title("x") }` | a method of q's class | no | `q.title("x")` - q a local, a parameter, a field or `this` |
| 10 | `with q { }`, q null | - | - | a NullError at the first call, a catch handles it |
| 11 | `if q is not null` first | - | - | skipped when null |
| 12 | `let p = Page() { title("x") }` | a method | no | the class from the constructor - `p.title("x")` |
| 13 | `Page p = page { }` | - | - | `page()` - a function with no parameters is called |
| 14 | `section("A") { para("x") }` | - | - | builds the object section(...) returns; a struct result an error |

The class's parents' members count as its own. A method's own class members count as outside names - except in
`with this`, the same object. Lambdas in the block keep their names as written.

**Not the builder pattern:** form B sets up one variable right where it is made. A builder (a
separate object that collects settings, then `build()` makes the result) is a different idea,
noted for later (files/FEATURES.md Later).

---

## 5. `Default` - an object that is never null

```fusion
interface Default
    constructor()                 // a constructor with no arguments

class Settings implements Default
    private constructor()         // may be private - the compiler calls it
        ...
```

| Class implements `Default`? | `Settings s` (no value) | `Settings s = null` | Form B on it |
|---|---|---|---|
| no | **null** | allowed | yes, when a value is given |
| yes | **an object is made** - the compiler calls `Settings()` | **never null:** the old object is let go (freed if nothing else holds it) and a new default object made in its place | yes - sets it up further |

- The same idea as an array, List or Map: never null, empty when declared - they implement
  `Default` themselves
- Elsewhere this is called a non-nullable reference type (C#, Kotlin); Rust names the "has a
  ready value" part the `Default` trait
- **Built (Task 32.5b, tests/test_default_interface.py):** a local, a field or a static of the
  type is made when declared; `= null` makes a new one; `is null` is always false (a
  warning); the class needs a constructor without arguments and can't hold itself

---

## 5b. Built-in methods on value types - the `Length` interface (design - Task 52.4, TYP.017)

A string, array, List and Map carry `length()` as if they were objects - Fusion gives them an internal
interface, so any of them can be passed where a length is all that is needed:

```fusion
interface Length                         // made by Fusion, internal to the types (not written by you)
    int function length()

int function sizeOf(Length x)            // a string, an array, a List or a Map
    return x.length()

print("{@1}", sizeOf("hello"))           // 5
print("{@1}", sizeOf([1, 2, 3]))         // 3
```

- None of them is ever null (D.138), so `length()` is always 0 or more (D.055) - no null case
- `len(x)`, `x.len`, `x.length` stay the quick forms (Task 30.8)
- **Built for arrays (Task 45.1, D.142):** every array acts as an object of a built-in `Array` class -
  `Array.length(a)` is `a.length`; `toList`, `toCSV` the same; later `copyPart`, `+`, and on a growable
  array `add`, `removeLast`, `expand`, `setStorage`. Every value type the same way: `String.toUpper(s)`
  is `s.toUpper()` (built, 18.3.7), `Int.parseInt("7")`, ... - the class holds the methods, the value
  calls them as its own
- Later, more built-in methods the same way (`Comparable` on numbers and strings, ...)
- Not built: it needs a value type to answer an interface - with generics (Task 33) or a later task

## 6. Printing an object - `ToString`

| The class implements `ToString { string toString() }`? | `print("{car}")`, a struct's field, a collection's element, `toCSV` |
|---|---|
| yes | its `toString()` |
| no | the class name only (`Car`) - and a **warning**: it doesn't implement ToString |

A struct keeps its built-in text (`name : value,...`). **Built (32.5b, tests/test_object_text.py):**
`class Car implements ToString` with `string function toString()` - print, format, `"{car}"`
and `toString(car)` use it, also through an interface value (the object's own text); a class
without it prints its name, with the warning. Built before (32.2f,
tests/test_object_text.py): `print`, `format`, `"{car}"`, `toString(car)`; one warning per
class; a null object prints `null` (as in most languages - no NullError). Lists of objects
and `toCSV` of objects can't be printed whole yet (no List prints whole today).

---

## 7. Interfaces (built - Task 32.5a, tests/test_interfaces.py)

```fusion
interface Shape                          // function signatures only - what, not how
    float function area()

class Circle implements Shape, Named     // several
Shape s = Circle(2.0)                    // the object's own area() runs
if s is Circle                           // what it is while running
    Circle c = (Circle)s                 // a cast written in front (D.082)
```

| Case | Result |
|---|---|
| a class gives every function of every interface it implements, public, same parameters and result | compiles; it can be used as each interface |
| a function missing, different, or private | a compile error naming the interface's signature |
| `interface D implements A, B, C` | D has every function of A, B and C; a D value is also an A, B and C (D.087) |
| interfaces building on each other in a circle, or on a class / struct | a compile error |
| a struct `implements` an interface | a compile error - a struct only holds values (STC.005) |
| `Shape()` | a compile error - an interface can't be made |
| an interface as a variable, parameter, result, List / Map element | holds any object of a class that implements it; counted and freed like any object |
| a call through it | the object's own function - found in its class's table while running |
| `(Shape)aCircle` - to what it always is | no check |
| `(Circle)shape` - to what it may be | checked while running: a CastError when it isn't; a null stays null |
| `(Square)aCircle` - to what it never is | a compile error (D.086) |
| `x is Circle` / `x is not Shape` | the object's type while running; a null is false; never true: a compile error |
| a cast between numbers `(int)d` | later - `toInt(d)` for now |
| a function with code in an interface | a compile error, unless `[interfaces] defaultMethods = true`: then a class without its own uses it |
| a readonly value called through an interface | an error when any class's function changes it (32.2e) |
| printing an interface value | its object's own class name (`Square`) - ToString with 32.5b |

---

## 8. Inheritance (built - Task 32.7, tests/test_inheritance.py)

Fusion favours composition - holding an object - over inheritance (D.083); inheritance is there
for a true "is a" with one parent.

```fusion
class Employee inherits Person           // `extends` as quick typing
    constructor(string name)
        super(name)                      // the parent's constructor - the first line
    override string function greet() : super.greet() + " and I work"
```

| Case | Result |
|---|---|
| `class B inherits A` (`extends`) | B gets A's fields (first, in order), functions and interfaces; a B is used where an A is expected |
| a second parent | a compile error - one parent only (hold an object instead) |
| A is an interface, a struct, sealed, missing, or in a circle | a compile error |
| B has a function of A's name | needs `override`, the same signature; A's `sealed` or private one: an error |
| `override` with nothing to replace | a compile error |
| a call through an A that holds a B | B's function runs (looked up in the object's class table) |
| `super.f()` | A's own code for f |
| `super(...)` on the first line of B's constructor | A's constructor code on this object; without it, A's constructor without arguments |
| `abstract class A` / `abstract float function area()` | A can't be made; a class below must give every abstract function |
| `protected` field / function | A and the classes below it; private: A only |
| `virtual` anywhere | an error: a reserved word with no job - every function can be overridden already (68.3, D.276) |
| `(B)a`, `a is B` | checked while running: a CastError when it isn't; a null stays null |
| `typeOf(x)` | the chain, top first: `Person.Employee.Manager`; a null: `null`; any other value: its type |
| `byVal a` holding a B | a copy of the whole B |

---

## 8b. Properties (built - Task 68.1, D.273, D.274, tests/test_properties.py)

A property reads and writes like a field, but runs code: two forms, the same thing (D.273).

```fusion
class Ship
    public string Name { get; private set; }         // implicit - written as a field
    property Speed: int { get; set; } = 10           // explicit - says plainly it is a property
    property Id: int { get; }                        // read only - set in the constructor
    private int fuel = 50
    property Fuel: int                               // with bodies: `value` is what set is given
        get
            return fuel
        set
            fuel = (value < 0) ? 0 : value
    property IsReady: bool { get: fuel > 0 }         // computed - never stored

class Inventory
    private List<string> items = ["a", "b"]
    property Items[int index]: string { get { return items[index] } set { items[index] = value } }   // D.274
```

Each property is a pair of methods, `get_Name()` and `set_Name(value)` (an indexed one takes the index first);
`{ get; set; }` with no bodies also gets a hidden field, `__Name`. A property is public when nothing is
written (as a function); `private set` / `protected set` / `internal set` narrows one accessor.

| # | Property | Where | What | Result |
|---|---|---|---|---|
| 1 | `{ get; set; }` | outside | read `s.Speed` | its value (get) |
| 2 | `{ get; set; }` | outside | write `s.Speed = 5` | set |
| 3 | `{ get; set; }` | outside | `s.Speed += 5`, `s.Speed++` | get, then set |
| 4 | `{ get; set; } = 10` | - | a new object | starts at 10 (the hidden field's value) |
| 5 | `{ get; private set; }` | inside (method, constructor) | write | set |
| 6 | `{ get; private set; }` | outside | write | an error: can be set only inside Ship (private set) |
| 7 | `{ get; private set; }` | outside | read | its value |
| 8 | `{ get; protected set; }` | a child class / outside | write | set / an error (protected set) |
| 9 | `{ get; }` | its constructor, or the parent's through `super(...)` | write | sets the hidden field |
| 10 | `{ get; }` | a method, outside | write | an error: read only (set in its constructor) |
| 11 | `get` / `set` bodies | anywhere allowed | write | set's code runs, `value` the new value |
| 12 | computed (`get` only, a body) | anywhere | read / write | its code / an error: read only - never stored |
| 13 | indexed | outside | `inv.Items[0]` / `inv.Items[1] = x` | get / set with the index |
| 13b | indexed by two (`Cell[int x, int y]`) | outside | `g.Cell[1, 2] = 42`, `+=` | get / set with both indexes |
| 13c | `Items` and `Items[int index]` both | outside | `inv.Items` / `inv.Items[0]` | the plain one (a List) / the indexed one |
| 14 | indexed | outside | no index, or too few / many; `a[1, 2]` on an array | an error |
| 15 | in an interface, `{ get; }` | a value of the interface | read | the class's get (auto or bodies) |
| 16 | `override property` | through the parent's type | read | the child's get |
| 17 | any | inside the class or a child class | its bare name | `this.Name` |
| 18 | any | a call `f(s.Name)` | passed | the value get gives |
| 19 | any | a `readonly` parameter | read / write | its value / an error: sets property Name of s |
| 20 | any | a null object | `s.Name` / `s?.Name ?? "none"` | NullError (a `catch` takes it) / "none" (Rule 4b) |
| 21 | holds an object | strict mode | `car.Motor.power` unchecked / checked | an error naming car.Motor / runs |
| 22 | `static` property (68.5) | outside / inside / through an object | `Fleet.Limit`, `Fleet.Limit += 5`, bare `Limit`, `f.Limit` | its static get / set; `{ get; }` set in the static set-up; `private set` outside - an error |
| 22b | `abstract property` (68.5) | through the parent's type | read | the child's `override property`; a child without it - an error naming the property |
| 23 | `set` with no `get`; one body and one without | - | declared | an error |
| 24 | `;` | anywhere but between accessors | - | an error: one statement per line |

---

## 8c. Events (built - Task 68.4, D.277, tests/test_events.py)

An event lets a class say "something happened" without knowing who cares (files/showcase/Events.fusion, the
site's special/events.html):

```fusion
class Button
    public string label = "OK"
    public event (Button) : void clicked         // or (Button) -> void - a list of handlers

    public void function press()
        clicked(this)                            // fire it: each handler, in the order added

void function main()
    Button ok = Button()
    ok.clicked += sayHello                       // add a handler - a named function or a lambda
    ok.clicked -= sayHello                       // take it off
```

Each event is a hidden List of handlers the class owns, with `add_clicked` / `remove_clicked` (the event's
visibility) and a private `fire_clicked`, which calls each handler over a copy of the List.

| # | What | Where | Result |
|---|---|---|---|
| 1 | `ok.clicked += f` - a named function or a lambda | outside, inside | added, in order |
| 2 | `clicked(this)` with no handlers | inside the class | nothing happens |
| 3 | `clicked(this)` with several | inside the class | each called, in the order added |
| 4 | `ok.clicked -= f` | anywhere `+=` may | the first match taken off; not there - nothing happens |
| 5 | the same handler added twice | - | called twice; `-=` takes one off |
| 6 | a handler takes itself (or another) off while the event runs | - | safe: this firing goes on over the copy; the next firing without it |
| 7 | `ok.clicked(ok)` | outside, or a child class | an error: only Button fires its event |
| 8 | `ok.clicked = f`, reading `ok.clicked` | anywhere | an error: += / -= only; not a value |
| 9 | a handler of another type | `+=` / `-=` | an error naming both types |
| 10 | a `private` / `protected` / `internal` event | outside its reach | an error - only the class (and children) add handlers |
| 11 | handlers that return a value, `= ...` on the event, `static` | declared | an error |
| 12 | `+=` on a null object | outside | NullError (a `catch` takes it) - Rule 4b |
| 13 | a lambda that reads a local | - | waits for closures (as everywhere) |

---

## 9. Decisions log

| Date | Decision |
|---|---|
| 2026-10-30 | Class fields private, functions public, constructors public by default; a class always has a default constructor |
| 2026-10-30 | Module level: structs, classes, enums public by default; functions and module variables private (unchanged) |
| 2026-10-30 | A private constructor may be used by forms A and B (and C, and the class's methods) - never from outside |
| 2026-10-30 | Static set-up forms A, B, C - in that order; B changes only its own field and reads statics already set up; C changes any static; classes set up by dependency; a circle is a compile error that shows the whole chain |
| 2026-10-30 | Form B works on any variable, field or static - including arrays / Lists / Maps (options like no duplicates, read only) |
| 2026-10-30 | `Default` interface - a constructor with no arguments (may be private); a variable of the type is never null, the object made automatically |
| 2026-10-30 | `Default` and null: `s = null` on a Default type lets the old object go and makes a new default one - the variable is never null, even right after `= null` |
| 2026-10-30 | Printing an object: `ToString` interface; without it the class name only, with a warning |
| 2026-10-30 | The builder pattern - noted for later, a different idea from form B |
| 2026-10-31 | Inheritance built (32.7): one parent, override / sealed / abstract / protected, super, typeOf; favour composition (D.083, D.084) |
| 2026-10-31 | The built-in interfaces built (32.5b): ToString, Cloneable (with nocopy / noshare), Default; byVal copies objects |
| 2026-10-31 | Interfaces built (32.5a): several per class, an interface building on several, casts written in front, `is`, default methods behind `[interfaces] defaultMethods` (D.082, D.087) |
| 2026-10-31 | Planned (Task 48, files/Ownership.md): `Car b = a` moves - `a` can't be used after it; `byVal` copies (`clone()`), passing borrows; `shared Car c = a` is read only except to the holder that made it shared, `byRef` from it lends change; `[memory] assignment = "move"` (default) / `"share"` |
