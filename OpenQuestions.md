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

Next question: Q.256.

#### Q.255 The stack the self-hosted compiler needs (35.14a - found 2026-12-28)

The Python-built self-hosted compiler couldn't parse its own source: "parsePrimary() went too deep - the stack is
full". An enum with data is one C struct holding every variant's fields (Task 25.4), so a `Node` is about 1.5 KB (107
fields), and the parser's functions hold dozens of temporaries of it - `parsePrimary` 86 KB of stack, about 340 KB
per nested expression. Windows gives a program 1 MB (Linux and macOS 8 MB); `-O2` only halves the frames.

```text
A (done for now, so 35.14 goes on): Windows programs get an 8 MB stack too - one link flag in main.py
   (-Wl,--stack,8388608); the compiler's own source parses, about 24 nested expressions fit
B: as A, and the size a setting - [build] stackSize = "8MB" (a new setting, after the freeze)
C: the lasting fix - an enum with data as a C union in both compilers: a value as big as its biggest variant
   (Node about 1.5 KB -> about 100 bytes), frames about 10x smaller, and far less memory for every tree
   (the small-footprint goal); a bigger change to the Python compiler's enum code (every field read)
```

Suggested: **A now, and C before 35.2** - A is enough for 35.14; C is what Fusion's memory goals need, and the
self-hosted compiler's own code generator would use the same layout.

[< Decisions](Decisions.md) | [Main](Main.md) | [Spec](files/spec/index.md) | [README >](README.md) <!-- nav -->
