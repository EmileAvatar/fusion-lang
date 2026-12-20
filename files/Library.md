# Fusion library - modules and classes

**Generated from src/stdlib/** by `python check.py --builtins` (Task 71.7c, tools/library_doc.py) - do not edit by hand.

Fusion's own library modules, each written in Fusion, and their classes. The core - every built-in function, the type classes and how each core type is built - is in [Builtins.md](Builtins.md).

Modules: `Fusion.Currency`, `Fusion.Rules`, `Fusion.StateMachine`, `Fusion.Units`

## Module Fusion.Currency

`src/stdlib/Fusion/Currency/Currency.fusion`

The Currency module (Task 47.2b, D.186) - written in Fusion; the compiler adds it to a program that uses money. money is only a container of its four values (D.186): what a currency means - its places, its symbol - and every rule that rounds, divides or converts is here. m / n, m.convert(...), m.split(3) ... are calls of these statics. No rate is ever fetched (the hard rule): a conversion takes the rate the developer passes in. Every active ISO 4217 currency: its code, its places (minor units) and its symbol - at most 4 bytes (D.184): a longer symbol is kept as the code (AED, OMR). Not money: XAU, XAG, XPD, XPT, XDR and the other units without places.

### class Currency

#### constructor()

#### static bool function known(string code)

Parameters:
- `code` (string)

Returns: bool

#### static int function places(string code)

Its places (minor units): ZAR 2, JPY 0, KWD 3 - an unknown code is a CurrencyError

Parameters:
- `code` (string)

Returns: int

#### static string function symbol(string code)

Parameters:
- `code` (string)

Returns: string

#### static money function of(decimal amount, string code)

An amount in a currency: its places and symbol from the table, rounded once by [numbers] rounding

Parameters:
- `amount` (decimal)
- `code` (string)

Returns: money

#### static money function round(money m, int digits)

Parameters:
- `m` (money)
- `digits` (int)

Returns: money

#### static money function roundWith(money m, int digits, Rounding mode)

Parameters:
- `m` (money)
- `digits` (int)
- `mode` (Rounding)

Returns: money

#### static money function settle(money m)

To its currency's places - an amount that can be paid: R12.345 -> R12.34 (Rounding.halfEven)

Parameters:
- `m` (money)

Returns: money

#### static money function divide(money m, int n)

m / n keeps the money's own places, rounded once by [numbers] rounding; split(m, n) when the parts must add up

Parameters:
- `m` (money)
- `n` (int)

Returns: money

#### static money function percent(money m, decimal rate)

A percentage, rounded to the money's own places: percent(R200.00, 15.5) is R31.00

Parameters:
- `m` (money)
- `rate` (decimal)

Returns: money

#### static List<money> function split(money m, int n)

n parts that add up exactly (Fowler): R100.00 / 3 is R33.34 + R33.33 + R33.33 - the left-over smallest steps go to the first parts, one each

Parameters:
- `m` (money)
- `n` (int)

Returns: List<money>

#### static List<money> function splitBy(money m, List<int> ratios)

Parts by ratios - splitBy(R100.00, [70, 30]) is R70.00 + R30.00; they add up exactly

Parameters:
- `m` (money)
- `ratios` (List<int>)

Returns: List<money>

#### static money function convert(money m, string from, string to, decimal rate)

From one currency to another with the developer's rate - never fetched (the hard rule); rounded once to the new currency's places

Parameters:
- `m` (money)
- `from` (string)
- `to` (string)
- `rate` (decimal)

Returns: money

#### static string function format(money m)

The symbol and the amount with its thousands grouped: R1,234,567.89, -$5.00

Parameters:
- `m` (money)

Returns: string

## Module Fusion.Rules

`src/stdlib/Fusion/Rules/Rules.fusion`

Fusion.Rules (Task 72.8c, D.340, D.341) - a decision table as a DSL package: import dsl Fusion.Rules DecisionTable<Order, money> shipping = table "Shipping" { when func(Order o) : o.weight < 1 and o.country == "ZA" give 50m when func(Order o) : o.weight < 1 give 120m otherwise give 300m } money cost = shipping.decide(order)          // the first row whose test is true; none - otherwise's value A row's test is a function of the input. The first matching row wins (DMN "first") unless the table's block says otherwise (72.8g, D.367): `hit = Hit.Unique` - two rows true an Error; `hit = Hit.Collect` - every match, read with decideAll. A table without `otherwise` is thrown as its block ends - DecisionTable implements Built (72.10, D.342); one made without a block throws at its first decide.

### class DecisionTable

A decision table: rows of a test on the input and the value it gives, and the value when none is true

Fields:
- `string name`
- `Hit hit`
- `List<(I) : bool> tests`
- `List<O> values`

#### void function row((I) : bool test, O value)

A row: when the test is true for the input, the table gives the value

Parameters:
- `test` ((I) : bool)
- `value` (O)

#### void function otherwise(O value)

The value when no row's test is true - required

Parameters:
- `value` (O)

#### bool function complete()

Whether the table has its `otherwise` value

Returns: bool

#### Error function validate()

The table checked as its block ends (72.10): its `otherwise` value given

Returns: Error

#### int function rowFor(I input)

The row that decides the input: the first whose test is true (from 0), or -1 - otherwise's

Parameters:
- `input` (I)

Returns: int

#### O function decide(I input)

The value for the input - the first matching row's; none - otherwise's; a table without it throws an Error;
a unique table throws when two rows are true, a collect table always (its answer is decideAll's)

Parameters:
- `input` (I)

Returns: O

#### List<O> function decideAll(I input)

Every matching row's value, in order; none - otherwise's value alone (any table - D.367)

Parameters:
- `input` (I)

Returns: List<O>

#### constructor(string n)

Parameters:
- `n` (string)

## Module Fusion.StateMachine

`src/stdlib/Fusion/StateMachine/StateMachine.fusion`

Fusion.StateMachine (Task 72.8b, D.338, D.339, D.341) - a state machine as a DSL package: import dsl Fusion.StateMachine StateMachine door = machine "Door" start "Closed" { state "Closed" { on "open" go "Open" on "lock" go "Locked" when hasKey      // a guard: a function of no parameters giving bool } } Error err = door.fire("open")                  // an Error when the state has no move for it - the state stays States and events are strings, or enums (72.8f, D.368, D.372) - one class with default type arguments: StateMachine<DoorState, DoorEvent> lift = machine "Lift" start Closed { state Closed { on Lock go Locked                      // short names inside the machine's block; full names where a }                                          // name is in both enums (DoorEvent.Open) and outside the block } A mistake in the machine (a move to no state, a state named twice, a start naming no state) is thrown as its block ends - StateMachine implements Built (72.10, D.342); a machine made without a block is checked at its first fire.

### class Move

One move out of a state: an event, the state it goes to, and its guard's place in the state's tests (-1: none)

Fields:
- `E event`
- `S target`
- `int test`

#### constructor()

### class State

A state of a machine and the moves out of it

Fields:
- `S name`
- `List<Move<S, E>> moves`
- `List<() : bool> tests`

#### void function on(E event, S target)

A move on an event to the state named

Parameters:
- `event` (E)
- `target` (S)

#### void function onWhen(E event, S target, () : bool test)

A move that is taken only when its test gives true

Parameters:
- `event` (E)
- `target` (S)
- `test` (() : bool)

#### int function moveFor(E event)

The move this state takes on the event now (its guard true), or -1

Parameters:
- `event` (E)

Returns: int

#### constructor()

### class StateMachine

A state machine: its states, the one it is in, and the states it has been in

Fields:
- `string name`
- `S current`
- `List<State<S, E>> states`
- `List<S> history`

#### State<S, E> function state(S n)

A new state of this machine - its moves written in its block

Parameters:
- `n` (S)

Returns: State<S, E>

#### bool function hasState(S n)

Whether the machine has a state of this name

Parameters:
- `n` (S)

Returns: bool

#### bool function canFire(E event)

Whether the current state has a move for the event now

Parameters:
- `event` (E)

Returns: bool

#### Error function validate()

The machine checked once: every move goes to a state, the start is one

Returns: Error

#### Error function fire(E event)

Take the move the current state has for the event - an Error when it has none; the state stays

Parameters:
- `event` (E)

Returns: Error

#### constructor(string n, S start)

Parameters:
- `n` (string)
- `start` (S)

## Module Fusion.Units

`src/stdlib/Fusion/Units/Units.fusion`

Units (Task 72.11, D.347-D.356, D.369, D.370) - the scaffolding for units of measure, with toy kinds: Distance, Time, Speed and Area (made of them), Temperature and TemperatureChange.  Why a value's unit is explicit: two systems that each "knew" their unit, and nobody checked the hand-off between them - NASA's Mars Climate Orbiter (1999) was lost when one program gave impulse in pound-force seconds and the other read newton-seconds; Air Canada 143, the Gimli Glider (1983), ran out of fuel in flight when litres, pounds and kilograms were mixed up. So the unit is written where the data is declared, and a value in another unit is never converted unless the code (.to(m)) or the project ([units] convert = "auto") says so. files/Research/Units/Why_explicit_units.md  double<Units.Distance> a = 12.5<m>          any Distance unit - the value keeps the unit written double<Units.Distance<m>> b = 12.5<m>       the unit part of the type b = a.to(m)                                 converted by hand  A kind is an enum in namespace Units, each unit with its factor to the kind's base unit (D.354). This file is read for its kinds and units only - the compiler (src/semantic/units.py) does the rest. A library adds units to a kind with `enum Imperial extends Units.Distance` (D.356), or a new kind with `enum Pressure extends Units`. A toy: the real catalogue (files/Research/Units/) comes after 1.0, with subject-matter experts (D.346). Names are ASCII (D.352): um is the micrometre.  A combined kind (72.11g, D.369) is made of two others - `per(Distance, Time)` (Speed: d / t), `times(Distance, Distance)` (Area: w * l). Its units are made from theirs: km/h (1000 / 3600), m/s, m2 (1), km2 (1000000) - a unit a library adds to Distance (mi) gives mi/h too. A result no kind names (d * t) is a compile error. A temperature (72.11h, D.370) is a point - converted with a factor and an offset to kelvin: degC(1.0, 273.15). Its change is a kind of its own, `changeOf(Temperature)` - the same unit names, no offset: a point minus a point is a change, a point plus a change a point, two points added a compile error. These conversions are a toy - a future temperature library gives scientifically tested ones (D.370).
