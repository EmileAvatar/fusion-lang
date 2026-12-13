[< 042 MultipleReturns](042-MultipleReturns.md) | [Index](index.md) | [051 Inheritance >](051-Inheritance.md) <!-- nav -->

# 050 Classes

**Contents**

- [Class Definition](#class-definition)
- [Static vs Instance Members](#static-vs-instance-members)
- [Properties](#properties)

## Classes and Objects

**Status:** a minimal class is built (Task 32.10b) - the rest [PLANNED 32].

**Visibility (Task 32.2a, built - files/Classes.md section 1):**
- In a class, fields are **private**; functions and constructors **public** - unless `public` / `private` is written
- A private member is used only by the class's own functions (another object of the same class included)
- A private constructor means only the class makes its objects
- At module level, structs, classes and enums are public by default; functions and module variables private
  (`private struct Helper`, `public int function api()`)

**Statics (Task 32.2c, built - files/Classes.md section 3):**
- `static` fields belong to the class - one for the whole program, read as `Car.count` (or `count` inside Car)
- `const static` ones are set only in the class's set-up
- A `const` in a class is static by itself - `static` optional (68.2, D.275); one made only of written values and
  other such constants is worked out while compiling, as a module const (`int[Ship.MAX_CREW]`)
- Any static may also be read through an object of its class or a child class (`ship.MAX_CREW`)
- Three set-up forms, run in this order before `main`:
  - **A** `public const static Car CAR = new Car()`
  - **B** `= new Car() { CAR3.speed = 4 }` - a block that changes only its own field and reads statics already set up
  - **C** `static { }` - may set and change any static of the class (and gives a `const static` declared without
    a value its value)
- Classes are set up in the order they depend on each other, found by following what each set-up uses and what
  that calls; another class using a class still being set up is a compile error showing the chain
- `static` methods have no `this` (`Car.make()`)
- A static field is private unless written public
- Statics are freed last, when the program ends
- In C: a static is a module variable (`fusion_g_Car__count`); a class's set-up is the function `Car.__setup`,
  called first in main

**Printing an object (Task 32.2f, built - files/Classes.md section 6):**
- In `print` / `format`, `"{car}"` and `toString(car)` an object shows its class name (`Car`; a null one `null`)
- With a warning once per class until it can implement ToString (Task 32.5) - then its `toString()`

**readonly parameters (Task 32.2e, built - files/Object_Lifetime.md section 3):**
- `void function show(readonly Account a)` - the function reads `a` but never changes it, deeply:
  - not assigned, not through a field or element
  - not by a List / Map method or a method that changes its object
  - not passed to a parameter another function changes (worked out by following the calls - `readonly` needn't
    be written all the way down)
  - not handed to a function value
- A variable that shares it (`Account b = a`) is readonly too
- Keeping it (a field, a List, a module variable, `return a`) is an error; `byVal a` is a copy
- A set-up block (form B, C) may still change the const / let it sets up

**readonly, byVal, byRef at the call (Task 48.3, built - files/Ownership.md section 4):**
- `show(readonly acc)` is the caller's demand: the call must not change or keep `acc`, checked through every call
  `show` makes (truth table 4)
- When it does: an error at the call, naming the line that changes it, and one at that line, naming the call
- A value that is copied anyway (an int, a string) can't be passed readonly
- `readonly` stands only at a call or on a parameter; through a function value it can't be checked - an error
- `log(byVal acc)` gives a copy; `log(byRef acc)` lends it, changeable (a List, a Map or an object)
- With `[memory] assignment = "move"`, `byRef` and `readonly` only lend: given to a function that keeps its
  parameter (D.100), stored or returned, they are an error
- `Car b = byRef a` is a local borrow of `a`

**Form B on any variable (Task 32.2d, built - files/Classes.md section 4):**
- A block right after a declaration's value sets that variable up further:
  - a local (`Car c = new Car() { c.speed = 4 }`, also `let` / `const`, Lists and Maps)
  - a class field
  - a static (32.2c)
- The block may change only its own variable (an assignment to, or a method call on, another variable is a
  compile error); variables declared in it are its own
- A class field's value may be any expression: each constructor sets the field and runs its block first, in
  field order, before its own body - not again when it hands over with `this(...)`

**Builder blocks (72.2, D.329, built - files/Classes.md section 4):**
- Inside a form B block, the object's own fields and methods without its name - `Page p = Page() { title("x") }`
- `with obj { ... }` - the same on an object that exists (a local, a parameter, a field, `this`)
- A name that is the object's and also a name outside the block - a compile error naming both
- `Page p = page { }` calls `page()`; `section("A") { ... }` builds the object of a class that call returns

**Constructors (Task 32.2b, built - files/Classes.md section 2):**
- A class may have several
- A call picks the one whose parameters take the values given - by their number, then their types, and when
  several fit, the one whose types match exactly
- Two that can't be told apart, or a call that fits none or two equally: a compile error
- `this(...)` on a constructor's first line lets another constructor make the object; this one's body then goes on
  - it can't use the object's fields (the object isn't made yet)
  - constructors calling each other in a circle are a compile error
- Named values with several constructors come later

**Built (Task 32.10b, user decisions 2026-10-28 / 29):**
- `class Car` with fields (defaults allowed), methods (`this`; a field's bare name means `this.field`) and an
  optional constructor - `constructor(...)`, or `Car(...)` named like the class
- No constructor written: `Car()` with every value field at its default and every object null
- `Car("x")` and `new Car("x")` are the same
- An object lives on the heap with a **count** (files/Object_Lifetime.md):
  - a variable holds a reference (null until set)
  - `b = a` shares it, passing borrows it
  - it is freed when its last holder lets go - with what it holds
- `.` on null is a NullError; `== null` / `is null`; `==` on two objects asks whether they are the same object
- A `let` object can't be replaced, but the object can still change
- A constructor that fails frees its half-made object
- In C: an object is `fu_Car*` with `fusion_count` first and helpers `__make`, `__retain`, `__release`, `__set`;
  the constructor is the function `Car.new`
- Not yet: several constructors, inheritance, interfaces, private / static, `?.`, copies of objects (clone),
  printing a whole object (since built: a struct holding an object - D.097)

**Decided in the showcase review (user, 2026-10-23/24, FEATURES Later):**
- Operator overloading off by default (`[language] operatorOverloading`)
- Several return values only with `[functions] multiple_returns = true`
- Class objects are the only values that can be null (Task 30)

Description: Object-oriented programming with modern features and clear syntax.

---

### Class Definition

Description: Java-style structure with Python simplicity.

```
class Spaceship
    // Properties - auto-implementation
    property Name: string { get; private set; }
    property Speed: float { get; set; }
    property Position: Vector3 { get; private set; }
    
    // Constants - automatically static, can be private/public
    public const MAX_SPEED: float = 1000.0
    private const DEFAULT_FUEL: float = 100.0
    
    // Static fields - belong to class, not instance
    private static int shipCount = 0
    public static int TotalShips
        get
            return shipCount
    
    // Private fields - instance-specific
    private float fuelLevel
    private bool isEngineActive
    
    // Constructor - explicit keyword, no return type
    constructor(string name, float initialSpeed)
        this.Name = name
        this.Speed = initialSpeed
        this.Position = Vector3(0, 0, 0)
        this.fuelLevel = DEFAULT_FUEL
        this.isEngineActive = false
        shipCount += 1  // Increment static counter
    
    // Instance methods - return type first
    void function start()
        if fuelLevel > 0
            isEngineActive = true
            print("Engine started: {Name}")
    
    void function move(Vector3 direction, float deltaTime)
        if isEngineActive and fuelLevel > 0
            Position = Position + (direction * Speed * deltaTime)
            fuelLevel -= 0.1 * deltaTime
    
    // Static methods - belong to class itself
    public static Spaceship function createDefault()
        return Spaceship("Default Ship", 100.0)
    
    private static void function resetShipCount()
        shipCount = 0
    
    // Computed property
    property IsOperational: bool
        get
            return isEngineActive and fuelLevel > 0

// Using static members
Spaceship ship1 = Spaceship("Enterprise", 200.0)
Spaceship ship2 = Spaceship.createDefault()  // Call static method
int total = Spaceship.TotalShips             // Access static property
float maxSpeed = Spaceship.MAX_SPEED         // Access const (automatically static)
```

---

### Static vs Instance Members

Description: Understanding class-level vs object-level members.

**Static Members**

* Belong to the class itself, not instances
* Shared across all instances
* Access via class name: `ClassName.staticMember`
* Cannot access instance members (no `this`)
* Use for: Factory methods, counters, utilities, configuration

**Instance Members**

* Belong to each object instance
* Each instance has its own copy
* Access via object: `objectName.instanceMember`
* Can access both static and instance members
* Use for: Object state and behavior

**Constants (const)**

* Automatically static (belong to class)
* Immutable after initialization
* Can be public or private
* Access via class name: `ClassName.CONSTANT_NAME`
* Use for: Configuration values, mathematical constants

```
class MathUtils
    // Constants - automatically static
    public const PI: double = 3.14159265359
    public const E: double = 2.71828182846
    
    // Static method - utility function
    public static float function degreesToRadians(float degrees)
        return degrees * (PI / 180.0)
    
    // Static method - factory
    public static MathUtils function getInstance()
        return MathUtils()

// Usage
float radians = MathUtils.degreesToRadians(90.0)
double pi = MathUtils.PI
```

---

### Properties

Description: VB.NET-inspired properties with enhanced features.

**Built (Task 68.1, D.273, D.274, D.278 - files/Classes.md section 8b, the truth table):**
- Two forms, the same thing: `public string Name { get; private set; }` (written as a field) and
  `property Name: string { get; set; }`; public when nothing is written
- Read and written as a field - `ship.Name`, `ship.Name = x`, `ship.Speed += 1` (get, then set); inside the class by
  its bare name
- `{ get; set; }` with no bodies - Fusion keeps the value and may start it (`= 10`); `{ get; }` - set in the constructor
- `get` / `set` bodies (`{ }`, indented lines, or `get: expression`); `value` in `set` is the new value; with `get`
  only and a body it is computed, never stored
- `private set` / `protected set` / `internal set` narrow one accessor
- Indexed: `property Items[int index]: string` - `inv.Items[0]`; several indexes `grid.Cell[5, 3]`; a plain and an
  indexed property may share a name (below)
- In an interface (`{ get; }`, no bodies), `override` in a child class, a `readonly` parameter reads but can't set
- `;` is only for between accessors
- `public static int Count { get; private set; }` - read as `Ship.Count` (or bare inside, or through an object);
  `{ get; }` given its value in the static set-up; `abstract property Area: int { get; }` - each child class gives it
  with `override property` (68.5)

* **Simple Auto-Property**

```
class Spaceship
    property Name: string { get; set; }
    property Speed: float { get; set; }
    property Health: float { get; private set; }  // Read-only outside class
```

* **Property with Validation**

```
class Spaceship
    private float _speed
    
    property Speed: float
        get
            return _speed
        set
            if value < 0
                _speed = 0
            else
                _speed = value
```

* **Computed Property**

```
class Spaceship
    float fuel
    float maxFuel
    
    property FuelPercent: float
        get
            return (fuel / maxFuel) * 100.0
```

* **Array Property with Indexed Access**

```
class Inventory
    private List<Item> items
    
    // Normal property - returns entire list
    property Items: List<Item>
        get
            return items
        set
            items = value
    
    // Indexed property - access specific item
    property Items[int index]: Item
        get
            return items[index]
        set
            items[index] = value

// Usage
Inventory inv = Inventory()
List<Item> allItems = inv.Items      // Get entire list
Item firstItem = inv.Items[0]        // Get by index
inv.Items[1] = newItem               // Set by index
```

* **Indexed-Only Property** (No array replacement)

```
class Inventory
    private List<Item> items
    
    // Only indexed access - cannot replace entire list
    property Items[int index]: Item
        get
            return items[index]
        set
            items[index] = value
    
    // Helper methods for array management
    void function addItem(Item item)
        items.add(item)
    
    property ItemCount: int
        get
            return items.length

// Usage
Inventory inv = Inventory()
// List<Item> all = inv.Items  // ERROR: Cannot access entire list
Item item = inv.Items[0]       // OK: Access by index
inv.addItem(newItem)           // OK: Use method
```

* **Multi-Dimensional Indexer**

```
class Grid
    private int[10][10] cells
    
    property Cell[int x, int y]: int
        get
            return cells[x][y]
        set
            cells[x][y] = value

// Usage
Grid grid = Grid()
grid.Cell[5, 3] = 42
int value = grid.Cell[5, 3]
```

[< 042 MultipleReturns](042-MultipleReturns.md) | [Index](index.md) | [051 Inheritance >](051-Inheritance.md) <!-- nav -->
