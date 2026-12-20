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

#### Q.229 The enum machine and today's string machine - one name for both (72.8f, D.368)
Fusion allows one class per name, generic or not - `StateMachine` (strings, built) and
`StateMachine<DoorState, DoorEvent>` (D.368) can't both be declared. (Found on the way and fixed: a class of your
own could not take an enum as its type - `Box<DoorState>` was "Unknown type".)
```fusion
// A - default type arguments (as TypeScript, C++, Rust): one generic class
public class StateMachine<S = string, E = string>
StateMachine door = machine "Door" start "Closed" { ... }                    // StateMachine<string, string>
StateMachine<DoorState, DoorEvent> lift = machine "Lift" start Closed { ... }

// B - a name declared once plain and once generic (as C#'s Action / Action<T>)
public class StateMachine                    // strings
public class StateMachine<S, E>              // enums

// C - the enum machine under a name of its own
EnumMachine<DoorState, DoorEvent> lift = machine "Lift" start Closed { ... }
```
**Suggestion:** A - one class, today's code unchanged, and a small general feature (`DecisionTable<I, O = bool>` could
use it too); a default written after every parameter without one.

Next question: Q.230.

[< Decisions](Decisions.md) | [Main](Main.md) | [Spec](files/spec/index.md) | [README >](README.md) <!-- nav -->
