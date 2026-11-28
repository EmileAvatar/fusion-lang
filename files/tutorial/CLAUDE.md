# files/tutorial/ - the Fusion site (user, 2026-11-22)

A site in the style of w3schools. The top bar holds the site's parts - Home, Learn, Reference Sheets, GitHub (Task 64)
- not the tutorial itself; each part may have its own index on the left. Plain HTML, no build step.

The main folder holds only the site's frame (user, 2026-11-28): this file, the CSS, the JS (`site.js`), `main.md`, the
home page and `tutorial.json`; every other page is in one of four folders.

| File / folder | What it is |
|---|---|
| `index.html` | Home: what Fusion is, why, its major features (with Home's own index) |
| `site.css` | The whole site's look - bar, index, pages, examples, notes; one file for every page |
| `fusion-code.css` | The colours of Fusion code blocks (`<pre class="fusion">`, spans kw / type / fn / str / num / com / op) - written by `tools/editors/build_grammar.py` from `tools/editors/colors.json` (the editors' colours, 36.8); `class="colour-safe"` on a page gives the colour-blind safe palette |
| `site.js` | The site's one script (rule 3): so far, a reference sheet shown on the right of the Reference Sheets page - `special/reference.html#sheet=ArrayCube.html` (Task 64); the bar and indexes from `tutorial.json` and the code colouring come later |
| `tutorial.json` | The structure: the bar's parts, each part's page and index, each lesson's example program (`examples/<topic>/<name>`) - the data the JS will read |
| `main.md` | The plan in words: the site as a simple text hierarchy - what will be built |
| `learn/` | The learning pages: `learn.html` (the tutorial's index, as w3schools' C# one, and its first page), `ownership.html` (one owner, moving, borrowing, one writer), `services.html` (the problem, what a service is - designed) |
| `special/` | `reference.html` - Reference Sheets: what each sheet is; its index (shared by the Ownership, Services, HIDL and Cross Compiler pages) a folding group per page. Pages made for a topic, and the reference cards (more to come - L15.4, each added to reference.html and its index): `FusionTypes.html` (every type: default, range, size, status), `DataStructures.html` (every data structure, Fusion's and other languages'), `ArrayCube.html` (an array of 3 dimensions as a cube), `fusion.ebnf.html` (the grammar - written by `tools/ebnf_html.py`, never by hand) |
| `hidl/` | HIDL - `hidl.html` (an idea - a first page); its pages once HIDL exists (Task 41) |
| `cross-compiler/` | The cross compiler - `cross-compiler.html` (an idea - a first page); its pages once Fusion loads other languages (Task 49) |

## Rules
0. A page in a folder links up: `../site.css`, `../index.html`, `../learn/learn.html` - the same top bar on every page, its links from that page's folder
1. An index as w3schools' C# one (user, 2026-11-22): the main items always visible; only an item with items of its own
   folds (a caret on the right); a group heading never folds
2. Two CSS files only: `site.css` for the site, `fusion-code.css` for Fusion code - never styles in a page
3. One JS file (`site.js` - started in Task 64) for all interactivity - the bar and the indexes built from `tutorial.json`, and the colouring
   of every `<pre class="fusion">` block (keywords, types - a capitalised name too -, function names, strings,
   numbers, comments); until then a page's code is coloured by hand with fusion-code.css's spans
4. Every example is a real program from `examples/` (built and run by the test suite) - copy it, don't invent code the
   compiler hasn't seen; a part not built yet is marked designed / idea (Services, HIDL, Cross Compiler)
5. ASCII in the files (Rule 2) - HTML entities where a character needs it (the icon: `&#127959;&#65039;`)
6. `tutorial.json` and `main.md` change together - the same parts, indexes and lessons
7. The same top bar on every page (Home, Learn, Reference Sheets, GitHub - GitHub opens in a new tab); a page made by hand copies it exactly until the JS builds it
8. The Reference Sheets index (user, 2026-11-28): each page (Ownership, Services, HIDL, Cross Compiler) and the sheets are a section heading - never folding, as Learn's `Fusion Functions` - its parts listed under it; the heading opens its page at the top; a part with parts of its own may still fold; a reference sheet opens on the right of the Reference Sheets page (`reference.html#sheet=...`)
