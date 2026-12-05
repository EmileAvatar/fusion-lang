# Fusion - Working File (the active plan only)

Only the plan being worked on now and the next action - nothing done, nothing waiting (user,
2026-11-13). Keep it small.
- Status of every task: `files/FEATURES.md` - `[ ]` open, `[DONE]`, `[POSTPONED to X]` with a one-line why
- Finished plans and old sessions: `task/taskSummaryArchive.md` (verbatim)
- Tasks not started: `task/taskBacklog.md`

---

## Next

- Task 33 (generics) complete 2026-11-22 - its plan in task/taskSummaryArchive.md
- Done 2026-11-22: 45.10 an array as a Collection<T> (D.090) - its plan in task/taskSummaryArchive.md
- Done 2026-11-23: 36.0 a simple highlighter for VS Code and Sublime Text (tools/editors/, installed in VS Code)
- Done 2026-11-24: 47.1 `long` / `short` (tests/test_long_short.py, syntax_long) - its plan in task/taskSummaryArchive.md
- Done 2026-11-24: 36.8 Fusion's colours (tools/editors/colors.json, four themes) - its plan in task/taskSummaryArchive.md
- Done 2026-11-24: research R10 written - files/Research/Money/Money.md
- Done 2026-11-25: files/fusion.ebnf synced with the compiler (no version until self-hosting - 35.7), the "ebnf" check;
  the memory tiers note to R11.8, Vale to R11.6, flash wear 41.11e
- Done 2026-11-25: 47.7 `int128` / `int256` (tests/test_wide_numbers.py, syntax_wide_numbers) - its plan in task/taskSummaryArchive.md
- Done 2026-11-25: 47.8 `decimal` (tests/test_decimal.py, syntax_decimal) - its plan in task/taskSummaryArchive.md
- Done 2026-11-25: 47.2a `money` - the type (tests/test_money.py, syntax_money)
- Done 2026-11-25: 47.2b the Currency module (tests/test_currency.py, syntax_currency) - 47.2 complete, its plan in task/taskSummaryArchive.md
- Done 2026-11-25: 47.6 ranges over decimals and money (tests/test_decimal_ranges.py, syntax_ranges) - its plan in
  task/taskSummaryArchive.md
- Done 2026-11-25: 47.3 an enum as a built-in value struct (tests/test_enum_fields.py, syntax_enum_planets) - its plan
  in task/taskSummaryArchive.md
- Done 2026-11-27: 47.10 an enum value alone anywhere (tests/test_bare_enum.py) - its plan in task/taskSummaryArchive.md
- Done 2026-11-27: 47.11 enum values written with their enum (tests/test_bare_enum.py) - its plan in task/taskSummaryArchive.md
- Done 2026-11-27: 47.12 `[source] shadowing` (tests/test_shadowing.py) - its plan in task/taskSummaryArchive.md
- Done 2026-11-27: 47.9 number notations (tests/test_number_notations.py) - its plan in task/taskSummaryArchive.md
- Done 2026-11-27: 47.4 FusionType (tests/test_fusion_type.py) - its plan in task/taskSummaryArchive.md
- Done 2026-11-27: 47.5 `fixed(n)` (tests/test_fixed.py) - Task 47 complete, its plans in task/taskSummaryArchive.md
- Done 2026-11-24: R11 FSMA set up (files/Research/Memory/FSMA/, FEATURES R11, R3.9-R3.11) - its plan in task/taskSummaryArchive.md
- Done 2026-11-27: Tasks 33, 45, 47 closed - their postponed items moved (L6.9, 42.19, L8.11)
- Done 2026-11-28: Task 57 namespaces and modules (tests/test_namespaces.py, examples/13_projects/suppliers) - its plan
  in task/taskSummaryArchive.md
- Done 2026-11-28: Task 56 loop safety (tests/test_loop_checks.py, syntax_loop_checks) - its plan in
  task/taskSummaryArchive.md
- Done 2026-11-28: Task 58 script mode (tests/test_scripts.py, syntax_script) - its plan in
  task/taskSummaryArchive.md
- Done 2026-11-28: Task 61 loopCounter, loop, do-while, settings in code, tests split (tests/test_one_slot_array.py,
  test_loop_counter.py, test_loop_statement.py, test_do_while.py, test_settings_in_code.py) - its plan in
  task/taskSummaryArchive.md; 61.5c moved to L2.5 (waits for approval)
- Done 2026-11-28: 59.4 the `comptime` review - D.237-D.240 (levels 1, 2 now; 3 after self-hosting; 4 rejected)
- Done 2026-11-28: Task 62 comptime levels 1 and 2 (tests/test_comptime.py, syntax_constants) - its plan in
  task/taskSummaryArchive.md
- Done 2026-11-28: Task 63 import only some names (tests/test_import_names.py, examples/13_projects/shapes) - its plan in
  task/taskSummaryArchive.md
- Done 2026-11-28: the site's pages into four folders (learn/, special/, hidl/, cross-compiler/)
- Done 2026-11-28: Task 64 the site's top bar (Home, Learn, Reference Sheets, GitHub) and
  files/tutorial/special/reference.html - a folding group per page
- **Next Action:** Task 65 - 65.3 Ownership and Services sections, 65.4 Reference Sheets, 65.5b tags, 65.6 JS

---

## Task 65 - The site up to date (user, 2026-12-01 - FEATURES 65; L15.3, L15.4)

**Settings:** none. **Goal:** a reader of files/tutorial/ sees what Fusion has today, and the site stays up to date
by itself as Fusion grows.

Today: 46 Learn lessons listed (37 with an example program), none written - learn.html has their links but no
sections; `fusion.toml` on 3 pages (now settings.toml - D.229); the home page's features and "what works today" from
2026-11-22; every page's bar and index copied by hand.

#### The user's answers (2026-12-01)
- **The two settings files** (D.227): `fusion.toml` holds every setting at its default - strictly for the compiler:
  used inside it, by the IDE to show which options exist, and by a product's settings view to show the defaults;
  `settings.toml` is the developer's app, storing only what it changes. The pages say so
- **Two sections:**
  - **Section A - Learn:** one page per item of the index - Fusion Intro, Fusion Get Started, Fusion Variables, and
    one each for Declaring, let and var, const ... - no large page
  - **Section B - Examples:** one page per example program, each linking to the Section A pages it uses
- Still to confirm: the pages made by a tool (`tools/site_lessons.py`) from the example programs, their output,
  SYNTAX_REFERENCE's explanations and tutorial.json - so the site keeps up as Fusion grows; then site.js keeps only
  what must happen in the browser

#### 65.1 Small fixes first - DONE 2026-12-01
- The pages say `settings.toml` for an app's changes, and `fusion.toml` for the full list of settings and their
  defaults (index.html, learn/learn.html, learn/ownership.html)
- The home page: its features as README's six (Code as Infrastructure, Syntax, One Owner, FSMA, Services, the C
  generator) - built / designed / research tags; "What works today" pointing at the two sections

#### 65.5a A check that the site holds together (before the big part, so nothing breaks unseen) - DONE 2026-12-01
- check.py `site`: every local link and every `#anchor` in files/tutorial/ exists; every example a page names exists
  in examples/; tutorial.json is valid and names only pages that exist

#### 65.2 Section A - Learn: a page per index item - DONE 2026-12-01
- learn/<name>.html for each item: what it is, the example, its output, a note, previous / next, the Learn index on
  the left (the page's own item marked); a group with items (Fusion Variables) has its own page too, leading to its
  items
- New items for what was built since 2026-11-22 (tutorial.json and main.md first - the site's rule 6): loop checks
  and loopCounter, `loop`, do-while, constants and `assert`, importing names, namespaces, scripts, settings in the code
- A chapter at a time (Basics, Variables, Operators, Strings, Control flow, Arrays, Functions, Classes, Collections,
  Errors, the new ones), each shipped when its pages pass the check

#### 65.2b Section B - Examples: a page per example program - DONE 2026-12-05 (in Learn, user)
- examples/<topic>/<name>.fusion -> a page: the program, its output, what it shows, and links to every Section A page
  it uses (from tutorial.json, and the features the program uses)
- A top-bar part of its own - "Examples" - beside Learn, or under Learn (to ask when it is built)

#### 65.3 Ownership and Services
- Ownership: the readonly section (the example syntax_readonly)
- Services: how a service runs - a plain variable, atomics, a mailbox - marked designed (Task 42), from Service.md

#### 65.4 Reference Sheets
- The top bar on the four sheets (the grammar through tools/ebnf_html.py); each sheet's statuses checked against
  the compiler (Fusion Types, Data Structures); reference.html in step

#### 65.5b Tags
- Built / designed / idea / research tags on every page match FeatureTree.md - part of the `site` check where it
  can be (a page tag against a FeatureTree line)

#### 65.6 The JS (after C)
- site.js: what is left for the browser - the sheet on the right; anything else the tool can't do
