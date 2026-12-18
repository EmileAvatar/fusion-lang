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

#### Q.223 Fusion's own libraries - a version each, or Fusion's? (72.13i)
Today (D.319) Fusion has no version numbers until the compiler is fully self-hosted (0.25); until then
`Fusion.IO.Version.getVersion()` is `""`. The mechanism (72.13) already lets any library have its own - a
`package.toml` in its folder. The question is what Fusion's own do from 0.25:
```text
A  every Fusion library its own version, independent of the language
     Fusion.Core      0.25.0         (the compiler / language)
     Fusion.IO        1.3.0
     Fusion.Database  0.8.2          - released when it changes, as NuGet / npm packages

B  every Fusion library the language's version - one number for all (as Python, Go, Rust's std)
     Fusion.Core      0.25.0
     Fusion.IO        0.25.0
     Fusion.Database  0.25.0

C  what ships with the compiler (Fusion.Core, IO, strings, collections) takes the language's version (B);
   a library installed on its own (Fusion.Database, the fusionlib modules) has its own (A) and states the
   lowest Fusion version it needs (72.13g)
     Fusion.Core      0.25.0
     Fusion.IO        0.25.0         - ships with 0.25
     Fusion.Database  0.8.2          - its own; needs Fusion 0.25 or later
```
**Suggestion:** C - what most languages do (.NET: the runtime's libraries with the runtime, the rest as packages);
the core always matches the compiler it came with, and a large library such as Database moves at its own pace.
Decided now or when the first Fusion library ships on its own (D.161 - defer until built).

Next question: Q.224.

[< Decisions](Decisions.md) | [Main](Main.md) | [Spec](files/spec/index.md) | [README >](README.md) <!-- nav -->
