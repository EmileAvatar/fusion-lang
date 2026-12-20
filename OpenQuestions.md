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

#### Q.230 Where the toy kinds live - Time, Speed, Area, Temperature (72.11g, 72.11h; D.346, D.369, D.370)
72.11g / 72.11h put the toy kinds Time, Speed, Area, Temperature and TemperatureChange beside Distance in
`src/stdlib/Fusion/Units/Units.fusion` - Fusion's own units file, read whenever a program uses units, no import.
D.346 says the real kinds come in libraries after 1.0. The compiler already reads `per`, `times`, `changeOf` and an
offset in a program's or a library's own `enum X extends Units`, so the kinds can live anywhere.
```fusion
// A - keep them in the built-in file as toys, as Distance is (today): every program has them
double<Units.Speed> v = 90.0<km/h>

// B - the built-in file keeps only Distance; the others in a toy library imported by hand
import Fusion.Units.Toy                // Time, Speed, Area, Temperature, TemperatureChange
double<Units.Speed> v = 90.0<km/h>

// C - the built-in file keeps only Distance; each example and lesson declares what it needs
enum Time extends Units
    s(1.0)
    h(3600.0)
enum Speed extends Units
    per(Distance, Time)
```
**Suggestion:** B - the built-in file stays the scaffolding (one kind, Distance), the toys sit in a library that is
plainly a toy and is imported, so nothing looks like the real catalogue; C shows how a library adds a kind, but every
lesson repeats the same lines.

Next question: Q.231.

[< Decisions](Decisions.md) | [Main](Main.md) | [Spec](files/spec/index.md) | [README >](README.md) <!-- nav -->
