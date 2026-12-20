[< Decisions](Decisions.md) | [Main](Main.md) | [Spec](files/spec/index.md) | [README >](README.md) <!-- nav -->

# Fusion - Open Questions

Questions not decided yet. Next to `Decisions.md`: when the user answers one, the answer goes
into `Decisions.md` (and the design document named) and the question is removed here. A new
question gets the next number (never reused). Claude adds a question here instead of guessing
(CLAUDE.md Rule 3b).

**How a question is written (user, 2026-11-07):**
- A heading `#### Q.NNN` with a short title and where it belongs (task, document)
- One or two lines: the question
- **An example code block** wherever code can show it - Claude's understanding of today's
  rule and the options, marked `A:` / `B:` / `C:`, so the user can see it and answer by letter.
  Only a question code can't show (a review, a name) goes without one
- Claude's suggestion, if it has one, marked "suggested"
- Once the user answers: **Answer** (the user's words, short), **Understood as** (a code block
  of the rule as Claude now reads it) and **To confirm** (anything still unclear). After the
  user confirms, it moves to `Decisions.md`

**Only active questions (user, 2026-12-13):** an answered question is removed - its answer is in
`Decisions.md` (or `files/FEATURES.md` for task order); no list of past answers is kept here. A question
postponed until its section is built (D.161) moves to `files/FEATURES.md`, under the task it waits for,
and comes back here as a Q.NNN when that task starts; until then Fusion plans a simple implementation by
default, which a project can change by settings.

Ideas not scheduled yet keep their own open questions in `files/FutureFeatures.md`
("Open Questions" sections) until they become a task.

---

## Open

**Task 72's smaller items (2026-12-20)** - the plan: files/taskSummary2.md. 72.15g needs no question (built).

#### Q.224 A decision table's other hit rules - how a "collect" table is read (72.8g)
D.340 already says the rule is a setting on the table (`hit = Hit.Unique`, written in its block as a builder block
sets any property). The open part is what a collect table gives back:
```fusion
DecisionTable<Order, money> fees = table "Fees" {
    hit = Hit.Collect                     // every matching row
    when func(Order o) : o.weight > 10 give 50m
    when func(Order o) : o.country != "ZA" give 120m
    otherwise give 0m
}
List<money> all = fees.decideAll(order)   // A - its own method: every match; none - [otherwise's value]
money one = fees.decide(order)            //     on a collect table an Error (use decideAll)
List<money> all = fees.decide(order)      // B - a separate class CollectTable<I, O> whose decide gives a List
```
- Unique (both): two rows true - `decide` throws an Error naming both rows (no way to tell while compiling - a test is
  a function of the input)
**Suggestion:** A - one class, one notation; `decideAll` works on any table (the first table gives every match too).

#### Q.225 States and events as enums - how they are written in the machine (72.8f)
D.199: an enum value is written with its enum (`Status.OK`), except a match's case. A machine names its states often:
```fusion
enum DoorState { Closed, Open, Locked }
enum DoorEvent { Open, Close, Lock }

// A - full names (D.199 as it is)
StateMachine<DoorState, DoorEvent> door = machine "Door" start DoorState.Closed {
    state DoorState.Closed {
        on DoorEvent.Open go DoorState.Open
    }
}

// B - short names inside the machine's block, as a match's case (an exception to D.199 for a DSL's block)
StateMachine<DoorState, DoorEvent> door = machine "Door" start Closed {
    state Closed {
        on Open go Open                 // the event's Open, then the state's Open - each from its place
    }
}
door.fire(DoorEvent.Open)              // both: outside the block, full names (D.199)
```
- Both: a name that isn't the enum's a compile error; today's string machine stays as it is (`StateMachine` alone)
**Suggestion:** B - a machine is read most, and its types are written once at the top; the same reason D.199 gives
a match's case.

#### Q.226 Combined units - how a speed or an area is written (72.11g)
```fusion
double<Units.Distance> d = 120.0<km>
double<Units.Time> t = 2.0<h>

double<Units.Speed> v = d / t            // A - named kinds: Speed = Distance / Time declared in the units library;
double<Units.Speed<km/h>> f = d / t      //     a result no kind names (d * t) a compile error
print(v)                                 //     60 km/h

double<Units.Distance / Units.Time> v = d / t     // B - any combination, the kind written as the sum
double<Units.Area> a = 3.0<m> * 4.0<m>           // C - both: a named kind is a short name for its combination
```
- Units in `<>` combine too: `90.0<km/h>`, `12.0<m2>` (ASCII - D.352)
**Suggestion:** A - readable names, a short toy list (Speed, Area) now; the real catalogue after 1.0 (D.346).

#### Q.227 Temperatures - a point and a difference (72.11h)
```fusion
double<Units.Temperature> today = 20.0<degC>
double<Units.Temperature> f = today.to(degF)          // 68 degF - an offset, not only a factor
double<Units.TemperatureChange> rise = 5.0<degC>      // a difference: degC and K the same size
double<Units.Temperature> later = today + rise        // 25 degC
double<Units.TemperatureChange> gap = later - today   // 5 degC
today + later                                         // a compile error - two points can't be added
```
- **A** Two kinds, as above (as the brief's section 7, and as F# / Boost.Units do)
- **B** One kind - adding two temperatures allowed (simpler, but 20 degC + 20 degC = 40 degC is wrong in K)
- Months and years: not units (no fixed length) - left to dates (43.1); logarithmic units (dB, pH) after 1.0
**Suggestion:** A.

#### Q.228 One dimension with two meanings, and a unit in interpolation (72.11i, 72.11j)
```fusion
// 72.11i - a meaning of its own over the same units
enum Height extends Units.Distance as a meaning       // (the wording to be settled)
double<Height> h = 3.0<m>
double<Units.Distance> cable = 10.0<m>
h + cable                     // A - a compile error: a height and a distance; h.value + ... by hand
                              // B - not now: after 1.0 with the catalogue (D.346), with uncertainty (R17.6)

// 72.11j - a unit chosen where the value is printed
print("{d:km}")               // A - d shown in km: "120 km" (a new role for ':' in interpolation - D.318 asks)
print("{d.to(km)}")           // B - wait for method calls in interpolation
```
**Suggestion:** 72.11i B (postpone - it is domain work); 72.11j A.

Next question: Q.229.

[< Decisions](Decisions.md) | [Main](Main.md) | [Spec](files/spec/index.md) | [README >](README.md) <!-- nav -->
