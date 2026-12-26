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

Next question: Q.248 (Q.245 is in `files/FEATURES.md` - 42.51; Q.241, Q.242 and Q.247 answered - D.393, D.391, D.392).

#### Q.243 May a decision table's rows use the field names directly? (Task 72.8, MOD.015)

From Claude Opus 5.6's review (`files/Research/Languages/Fusion_Review_and_Suggestions.md` S1): an accountant reads
`when total > 100m` more easily than `when func(Order o) : o.total > 100m`.

```fusion
// A: as today
table "Shipping" {
    when func(Order o) : o.total > 100m give 50m
    otherwise give 300m
}

// B: the table names its type, and its rows use the fields - as a builder block uses an object's names
table "Shipping" for Order {
    when total > 100m give 50m
    otherwise give 300m
}
```

Suggested: B, with A kept for a row that needs more.

#### Q.244 What if a DSL's word is already a name in the file? (Task 72, D.332)

Today a word of an imported pattern that is also a name declared in the file is a compile error naming both, so a
package that adds a word in a new version can break a project that worked.

```fusion
import dsl com.myshop.Pricing             // its pattern: {percent}% over {over}
int over = 3                              // today: an error naming both

// A: as today - rename the variable
// B: still an error, but the import can leave a notation out
import dsl com.myshop.Pricing without over
```

Suggested: B - nothing picked silently, and a way out without renaming. Either way: a pattern word added to a package
is a breaking change (a new MAJOR version, 72.13).

[< Decisions](Decisions.md) | [Main](Main.md) | [Spec](files/spec/index.md) | [README >](README.md) <!-- nav -->
