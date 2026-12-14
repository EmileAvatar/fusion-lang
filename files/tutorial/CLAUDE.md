# files/tutorial/ - the Fusion site (user, 2026-11-22)

A site in the style of w3schools. The top bar holds the site's parts - Home, Learn, Reference Sheets, GitHub (Task 64)
- not the tutorial itself; each part may have its own index on the left. Plain HTML, no build step.

The main folder holds only the site's frame (user, 2026-11-28): this file, the CSS, the JS (`site.js`), `main.md`, the
home page and `tutorial.json`; every other page is in a folder - `learn/` or `special/`.

| File / folder | What it is |
|---|---|
| `index.html` | Home: what Fusion is, why, its major features (with Home's own index) |
| `site.css` | The whole site's look - bar, index, pages, examples, notes; one file for every page |
| `fusion-code.css` | The colours of Fusion code blocks (`<pre class="fusion">`, spans kw / type / fn / str / num / com / op) - written by `tools/editors/build_grammar.py` from `tools/editors/colors.json` (the editors' colours, 36.8); `class="colour-safe"` on a page gives the colour-blind safe palette |
| `site.js` | The site's one script (rule 3), loaded by every page with an index: a reference sheet shown on the right of the Reference Sheets page - `special/reference.html#sheet=ArrayCube.html` (Task 64); the index on the left keeps its scroll when another page opens (its own scroll - site.css; user, 2026-12-14); the bar, the indexes and the code colours are written by the tools, so nothing else needs the browser (65.6) |
| `tutorial.json` | The structure: the bar's parts, each part's page and index, each lesson's text and example program (`examples/<topic>/<name>`), a status where a part isn't built (checked against the pages' tags) - read by the tools |
| `main.md` | The plan in words: the site as a simple text hierarchy - what will be built |
| `learn/` | The tutorial (Section A, Task 65.2): `learn.html` - its first page (written by hand; its index by the tool); one page per item of the Learn index - `intro.html`, `variables.html`, `variables-declaring.html` ... - **written by `tools/site_lessons.py`, never by hand**: each from tutorial.json (its text), the real example program (coloured), its output (from running it) and SYNTAX_REFERENCE's heading and explanation. **The Examples section (Section B, 65.2b - user, 2026-12-05: in Learn):** a page per topic folder of examples/ (`examples-strings.html` ...) and a page per program (`examples/<topic>/<name>.html` - every file of a project) with its output and "Lessons it uses" linking back to the lessons; the same tool. `python tools/site_lessons.py` after a change - the `site` check says when they are out of date |
| `special/` | **The holding place for special pages until they have a proper place in the top bar (user, 2026-12-01).** `reference.html` - Reference Sheets (written by `tools/site_reference.py`, as is every hand-written page's top bar and this index, and each sheet's slim bar back to the site): what each page is; its index (shared by the pages below) a section heading per page. `ownership.html`, `services.html`, `events.html` (built - Task 68.4: a complete sample, from files/showcase/Events.fusion), `hidl.html` (an idea - Task 41), `cross-compiler.html` (an idea - Task 49); the reference cards (L15.4 - each added to reference.html and its index): `FusionTypes.html` (its Core types section written by `tools/core_types.py`), `DataStructures.html`, `ArrayCube.html`, `fusion.ebnf.html` (written by `tools/ebnf_html.py`, never by hand), `Library.html` (written by `tools/library_doc.py`, never by hand) |

The site is checked by `python check.py` (the `site` check - `tools/site_links.py`, Task 65.5): every link and
anchor, the sheets, tutorial.json's pages and example programs, the tags, every SYNTAX_REFERENCE example a lesson
(Task 73.3 - a new one goes under the item it belongs to) - and the pages up to date with
`tools/site_lessons.py` and `tools/site_reference.py`.

## Rules
0. A page in a folder links up: `../site.css`, `../index.html`, `../learn/learn.html` - the same top bar on every page, its links from that page's folder
1. An index as w3schools' C# one (user, 2026-11-22): the main items always visible; only an item with items of its own
   folds (a caret on the right); a group heading never folds
2. Two CSS files only: `site.css` for the site, `fusion-code.css` for Fusion code - never styles in a page
3. Pages are written by tools where they can be (user, 2026-12-01 - Task 65): the Learn pages, their bar, index and
   code colours by `tools/site_lessons.py`; one JS file (`site.js`) only for what must happen in the browser (a sheet
   on the right); a page written by hand colours its code with fusion-code.css's spans
4. Every example is a real program from `examples/` (built and run by the test suite) - copy it, don't invent code the
   compiler hasn't seen; a part not built yet is marked designed / idea (Services, HIDL, Cross Compiler)
5. ASCII in the files (Rule 2) - HTML entities where a character needs it (the icon: `&#127959;&#65039;`)
6. `tutorial.json` and `main.md` change together - the same parts, indexes and lessons
7. The same top bar on every page (Home, Learn, Reference Sheets, GitHub - GitHub opens in a new tab) - written by the tools (`site_lessons.py`, `site_reference.py`); a reference sheet - a page of its own, shown in a frame - has a slim bar back to the site instead
8. The Reference Sheets index (user, 2026-11-28): each page (Ownership, Services, HIDL, Cross Compiler) and the sheets are a section heading - never folding, as Learn's `Fusion Functions` - its parts listed under it; the heading opens its page at the top; a part with parts of its own may still fold; a reference sheet opens on the right of the Reference Sheets page (`reference.html#sheet=...`)
9. Tags say one of built / planned / designed / research / idea, as FeatureTree.md; a status in tutorial.json is the page's tag - the `site` check holds both (65.5b)
