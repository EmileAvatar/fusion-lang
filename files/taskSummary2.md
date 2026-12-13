# Fusion - Working File (the active plan only)

Only the plan being worked on now and the next action - nothing done, nothing waiting (user,
2026-11-13). Keep it small.
- Status of every task: `files/FEATURES.md` - `[ ]` open, `[DONE]`, `[POSTPONED to X]` with a one-line why
- Finished plans and old sessions: `task/taskSummaryArchive.md` (verbatim)
- Tasks not started: `task/taskBacklog.md`

---

## 72.3 Sugar declarations and `import dsl` (D.328, D.332, MOD.014) - the plan (waits for the user's approval)

**Settings:** none - a DSL package that only declares sugar runs nothing while compiling (`[dsl] allowed` is 72.6).

What it is: a DSL package declares short forms; a file that imports it writes them as if they were Fusion's own:
```fusion
// com/myshop/Pricing/Pricing.fusion - an ordinary module folder
public struct Discount { decimal percent; money over }
sugar {percent}% over {over} : Discount(percent, over)

// main.fusion
import dsl com.myshop.Pricing
Discount d = 10% over 100m          // Discount(10, 100m)
```

Why a pre-scan: today a file is parsed whole, then its imports are loaded (src/modules/loader.py). `10% over 100m` is
not Fusion, so the file's parser must know the sugar first.

#### Steps
- **72.3a `import dsl <name>`** - ImportDecl marked dsl; found and loaded like any module (folders, `[libraries]`,
  57.3); the reverse-org name is its path (`com.myshop.Pricing`)
- **72.3b `sugar pattern : replacement`** - a top-level declaration in any module (`sugar` a word only there):
  the pattern - words, symbols and holes `{name}`; after the first `:` the replacement - an expression using every
  hole; checked: a hole named twice or never used, a pattern of holes only, a replacement that doesn't parse - errors
- **72.3c The pre-scan** - before a file is parsed, its `import dsl` lines are read from its tokens, those packages
  parsed first and their sugar handed to the file's parser - only that file's (D.332); a package's own files see
  their own sugar too
- **72.3d Matching** - where a value starts (a variable's value, an argument, an element, a return, an assignment),
  each pattern is tried; a hole takes one simple value - a literal (with its suffix or `<unit>`), a name, a call, a
  member, or anything in brackets - so `10% over 100m` never reads `%` as the remainder; the match becomes the
  replacement with the holes filled in, then checked as ordinary Fusion
- **72.3e Statement sugar** - a pattern matched at the start of a statement becomes a statement - so in a builder
  block, `debit cash 100m` with `sugar debit {account} {amount} : debit(account, amount)` calls the builder's method
- **72.3f Clashes - never a silent pick** - two patterns matching the same text: a compile error naming both
  packages; a pattern's word that is also a name declared in the file: an error naming both; a file that doesn't
  import the package: the text is an error as before
- **72.3g Documents** - spec (modules, 150), fusion.ebnf (`import dsl`, `sugar`), SYNTAX_REFERENCE (a multi-file
  block), a two-file example in 13_projects, DSL.md, showcase, FeatureTree, Decisions MOD.014 [PARTIAL]

#### Truth table (Rule 4c - each row a test)
| # | Written | Imported | Result |
|---|---|---|---|
| 1 | `Discount d = 10% over 100m` | yes | `Discount(10, 100m)` |
| 2 | `cart.apply(10% over 100m)` - an argument | yes | the same, as the argument |
| 3 | `[10% over 100m, 15% over 250m]` - elements | yes | two Discounts |
| 4 | `(a + 5)% over limit` - brackets in a hole | yes | `Discount(a + 5, limit)` |
| 5 | `debit cash 100m` - a statement in a builder block | yes | `j.debit(cash, 100m)` |
| 6 | `10% over 100m` | no | an error, as before |
| 7 | two packages, both match the text | yes | compile error naming both |
| 8 | a variable named `over` in the file | yes | compile error naming both |
| 9 | `sugar {a} {b} : f(a, b)` - holes only | - | error in the package |
| 10 | a hole never used in the replacement | - | error in the package |
| 11 | the replacement's value null (`Discount` from a function giving null) | yes | as ordinary Fusion - a NullError a catch handles; `?.` / `if x is not null` runs on (Rule 4b) |

#### Open point, from 72.2
A builder method that keeps a child and returns it (`parts.add(s); return s`) is a move under strict ownership - the
example returns `parts[parts.length() - 1]` instead. A convention for builders is needed by 72.10 - asked as a Q then.

---

## Next

- **Next Action:** the user approves the 72.3 plan above; then 72.3a. 12 older PROPOSED rows to ask as Q.NNN if the
  user wants
