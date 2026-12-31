# tools/ - helper scripts (not part of the compiler)

- `patch.py` - applies a list of exact (file, old, new) edits, all or nothing (Task 22.11)
- `debug_log.py` - the debug logs (Task 67.4 - for debugging, not production): `logs/last/<name>.log` the last run
  (check.py's `check`, main.py's `compile`, `--example`'s `example`), `logs/failures/` every failure with a short
  note (stage, kind, when, seconds, status) kept until resolved; `check.py --failures` / `--resolve`;
  FUSION_NO_LOG=1 (the tests, check.py's own compiler runs) writes nothing; `logs/debug_log.toml` (git-ignored, written
  from a template) `[ignore] programs` - those programs' failures not kept, only the newest log in `logs/ignored/`
- `example_files.py` - where the examples live: the topic folders of `examples/`, finding a program
  by name, the folder of each hand-written demo; used by check.py, verify_examples and the tests
- `example_subset.py` - lists every construct, type, operator and builtin the examples use (28.1); `features_of(path)` -
  one program's, used by selfhost_subset.py
- `builtins_doc.py` - makes files/Builtins.md from the compiler's built-ins (28.1.4); used by
  `check.py --builtins` and the "builtins" check
- `core_types.py` - the "Core types" section of files/Builtins.md (71.7a): the structure behind each core type - a
  sample program compiled by the compiler, each struct read from its C (fields, size, a note per field, why); the
  built-in enums, interfaces and the error tree from the compiler's tables; tests/test_core_types.py checks the sizes
  against GCC's sizeof; the same section on files/tutorial/special/FusionTypes.html between its `core-types` markers
  (71.7b) - both written by `check.py --builtins`, held by the builtins check
- `library_doc.py` - files/Library.md and files/tutorial/special/Library.html (71.7c): Fusion's own library modules
  (src/stdlib/), each public class with its statics and methods, from the module's source (its // comments too);
  written by `check.py --builtins`, held by the builtins check
- `doc_nav.py` - writes the navigation line at the top and bottom of the root documents and of
  files/spec/ and files/future/ (order: each folder's index.md); the "nav" check in check.py (51.5)
- `doc_links.py` - checks every relative link in the .md documents leads to a file and a heading
  (or `<a id>`); the "links" check in check.py (51.6)
- `site_links.py` - the site holds together (Task 65.5a): every link, anchor and `#sheet=` in files/tutorial/,
  tutorial.json's pages and example programs, and the tags (65.5b - one of built / planned / designed / research /
  idea; a status in tutorial.json shown on its page), every SYNTAX_REFERENCE example a lesson in Learn (73.3 - so each
  task's `NN.T` keeps the tutorial up); the "site" check in check.py
- `site_lessons.py` - writes the tutorial's Learn pages (Task 65.2): one page per item of tutorial.json's Learn
  index - its text, the real example program coloured, its output, SYNTAX_REFERENCE's heading and explanation, the
  bar, the index, previous / next; and the Examples section (65.2b) - a page per topic folder and per program, with
  "Lessons it uses" worked out from tutorial.json and what the program's code uses (`USES`); `--check` (part of the
  "site" check) says when they are out of date
- `site_reference.py` - keeps the site's hand-written pages in step (Tasks 64, 65): the top bar on every page, the
  Reference Sheets index on the pages it covers, `special/reference.html` itself, a slim bar back to the site on each
  reference sheet (the grammar's through `ebnf_html.py`); `--check` is part of the "site" check
- `settings_doc.py` - writes the "Built" and the "Decided, not built - and ideas" parts of
  files/spec/001-TomlSettings.md from files/fusionSettings.xml, and holds files/showcase/fusion.toml to it - it parses,
  every setting at its default, tagged as the xml says, none missing or extra (HP.8); the "settings" check (51.5)
- `editors/build_grammar.py` - the syntax highlighting for editors (Task 36): one TextMate grammar written from the
  lexer's keywords - `editors/vscode-fusion/` (VS Code, `--vsix` packs it) and `editors/sublime/` (Sublime Text,
  TextMate); `--check` is the "editors" check in check.py (see editors/README.md); from `editors/colors.json` (Fusion's
  colours, 36.8) also the four colour themes / schemes and the site's `files/tutorial/fusion-code.css`; and the Markdown
  preview's highlighter for ```fusion blocks (`vscode-fusion/preview/` - 36.9)
- `ebnf_html.py` - writes files/tutorial/special/fusion.ebnf.html from files/fusion.ebnf: one card per entry - its task (linked to
  FEATURES / Decisions), its status in colour (built green, planned orange, rejected red, not built blue), the comment
  in a grey box, the rules coloured - with an index; `--check` is part of the "ebnf" check in check.py
- `claude_status/` - usage and task progress in VS Code's status bar (CLAUDE.md Rule 9): `usage_status.py` (the
  ccusage estimate), `task_status.py` (sets the task; check.py writes it too, to tools/local/ - git ignored),
  `vscode-extension/` (install: its README)
- `selfhost_build.py` - the self-hosted compiler built once per version of the sources, in a shared temp folder under a
  lock (`selfhost_exe()`; FUSION_SELFHOST_STAGE=2 the stage-2 one) - for tests/test_selfhost.py and the scoreboard
- `selfhost_compare.py` - the scoreboard (35.1a, D.418): every example built by both compilers (a single file with its
  topic's settings, a project's whole folder), both run, stdout / stderr / exit code compared, the self-hosted one
  under its leak check; what stops the rest, counted; `--update` adds new matches to tests/selfhost_scoreboard.txt
  (never removes); `check.py --selfhost` runs it, then the bootstrap
- `selfhost_settings.py` - writes selfhost/codegen/settingsTable.fusion (every built setting and its default, 35.1f4)
  from files/fusionSettings.xml; `--check` - whether it is current (tests/test_selfhost.py)
- `selfhost_subset.py` - list A (35.12a, D.401): the features the self-hosted compiler's own source may use; `--check`
  (the "subset" check in check.py) fails when `selfhost/` uses one off it, or a name that is a C keyword (`C_KEYWORDS`,
  `c_keyword_names` - 35.1n: a name goes into the C as it is)
- `service_cost.py` - what a service costs (42.52e): a plain int, a `service int` by lock and by atomic, one thread
  and four, at GCC's default and -O2 - the results in files/Research/Services/Prototype_cost.md
- `linux/linux_check.py` - the checks on Linux (CLAUDE.md Rule 0b, 35.17) - our own test bench only: compiling never
  depends on it, Docker or WSL (user, 2026-12-29): `python check.py` (any arguments passed on)
  in the Docker image (default) or in WSL's Ubuntu (`--wsl`), on a copy of the repo (the files git sees), never the
  folder itself; its work folder (the build folder, the copy) out of the repo - `work_dir` in the git-ignored
  `tools/local/linux.toml` (a PC's own choice), else `~/.fusion-linux/work` (`FUSION_LINUX_DIR` overrides both); the
  WSL distro found (`distro` there to choose); the output also in `logs/last/linux.log`, written line by line as it runs, with a progress line after 30 quiet
  seconds (`--every N`) - the time so far and the busiest processes inside Linux, so a stuck run shows where; stopped
  (the run, never the container) by Ctrl+C, `--stop` from another window (`--force` at once) or `--timeout N` minutes
  (default 60); `--rebuild` the image, `--shell` a prompt in it,
  `--setup-wsl` once for WSL
- `linux/Dockerfile` - the image: GCC 14, Python 3.11 and files/requirements.txt in a venv, on Debian
- `linux/setup_wsl.sh` - WSL's one-time set-up (GCC 14 as `gcc` in ~/.fusion-linux/bin, a venv), run by `--setup-wsl`
- `debugger/` - the Dev Admin (35.18, files/spec/171-DevAdmin.md - how to use it: its README.md): `admin.py` starts
  it (a pywebview window, `--browser`, `--no-window`); `server.py` the backend - HTTP on 127.0.0.1, a token each start,
  the Host checked; `runs.py` the fixed command table, runs started / stopped (the runner's own stop for Linux) and
  kept (records in the data folder, old ones moved); `sources.py` logs, failures, check.py's stage, Docker, WSL;
  `footprint.py` CPU and memory (psutil), `run_measured` a finished child's peak, the memory trail - written by
  check.py's selfhost and verify_examples only when FUSION_MEMORY_TRAIL is set; `config.py` the git-ignored
  `tools/local/debugger.toml` and the data folder (never inside the repo); `page/` the pages; `mockup.html` the
  approved layout (35.18a)
- `system_names.py` - what differs by system, in one place for the tests, check.py and the tools (35.17b1, `[OS]`):
  `EXE` and `built_program(path)` - the name of the program main.py builds (`.exe` on Windows, none elsewhere)
- `windows/fusion-file-preview.reg` - Explorer preview pane shows `.fusion` files as text (23.8)
- `windows/fusion-file-preview-undo.reg` - removes that again
- `windows/text-file-preview.reg` - Explorer preview pane shows .json .jsonl .toml .yaml .yml .ini .cfg .conf .log .ebnf
  .c .h .fusion as text - Windows' own text preview handler, current user only (user, 2026-12-29)
- `windows/text-file-preview-undo.reg` - removes only what that added (.toml left as it was)
