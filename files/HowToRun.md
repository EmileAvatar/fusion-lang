# How to run Fusion

The commands, the debug logs, what `check.py` runs, and setting up a new machine - moved from CLAUDE.md
(user, 2026-12-30), which keeps only the rules and the few commands used most.

## Commands

```text
python main.py program.fusion        # compile -> program.c and program.exe (settings.toml optional - none is written)
python main.py main.fusion --interface [module]   # public interface of the modules it imports
python main.py program.fusion --errors json       # errors and warnings as JSON Lines on stdout (67.2)
python main.py program.fusion --docs              # program.docs.md from its /** */ doc comments (69.2)
python main.py program.fusion --todo              # every TODO comment, @todo and @deprecated, with file and line (69.3)
python main.py program.fusion --settings          # every setting in force and where from; --diff only those changed (31.7)
python main.py program.fusion --expand            # each notation and builder block used, and the Fusion it became (72.16b)
python main.py tests.fusion --expand --expect expected.txt   # a DSL's tests: the expansion and // expect error: lines (72.16e)
python main.py run tidy.fusion [arguments]        # a script: built once (into the cache folder), then run
python check.py                      # all checks, short summary (about 1 min - tests on every core)
python check.py --quick              # unit tests only
python check.py --no-site            # every check but the tutorial site's links (between slices of code work)
python check.py --status             # open items + next action, no build
python check.py --failures           # the failures logged (logs/failures/), by kind - open / resolved (67.4)
python check.py --resolve <log> "how" # mark a failure resolved: fixed, or the task that will
python check.py --ship "msg" --claude # all checks; commit + push only if all pass (Rule 7) - skipped
                                     # when every check just passed on the same files
python check.py --ship "msg" --claude --full  # every check, even when only documents changed
python check.py --docs               # the document checks only (a few seconds)
python check.py --example wordcount  # build, run, compare one example
python check.py --builtins           # rewrite files/Builtins.md after adding a built-in
python tools/editors/build_grammar.py --vsix   # rewrite the editors' grammar after a keyword change (+ VS Code package)
python check.py --runtime            # rewrite runtime/fusion_runtime.h after changing the C run-time
python tools/ebnf_html.py            # rewrite files/tutorial/special/fusion.ebnf.html after changing files/fusion.ebnf
python check.py --selfhost           # the scoreboard - every example, both compilers compared (35.1a); the bootstrap
python tools/selfhost_compare.py [NAME ...]   # the scoreboard alone, or a few programs (--update adds new matches)
python tools/linux/linux_check.py [--wsl] [check.py args]   # the checks on Linux - Docker (default) or WSL (Rule 0b)
python tools/debugger/admin.py [--browser] [--no-window]   # the Dev Admin - runs, logs, buttons, memory (tools/debugger/README.md)
python check.py --fix-ascii          # non-ASCII -> \uXXXX where the meaning is unchanged
python tools/patch.py edits.py       # exact (file, old, new) edits, all or nothing
python -m pytest tests/ -q           # tests directly
python tests/verify_examples.py      # examples directly
```

Debug logs (67.4, git-ignored `logs/`): a failure is read in `logs/last/check.log` / `compile.log` (the last run, with
timings), not run again; each failure also kept in `logs/failures/` until resolved - a small one fixed as it comes
in, a big one a sub-task. A program listed in `logs/debug_log.toml` `[ignore] programs` (a test program broken on
purpose) keeps only its newest log, in `logs/ignored/` (user, 2026-12-08).

`check.py` runs: the test suite (end-to-end tests compile with `-DFUSION_LEAK_CHECK`), the
examples, a leak check of every example and every `files/SYNTAX_REFERENCE.md` program (exit 3 =
string never freed, 4 = freed twice), that `files/Builtins.md` and `runtime/fusion_runtime.h`
match the compiler, that the editors' grammar matches the lexer (`tools/editors/`), that the self-hosted compiler's
source keeps to list A (`subset` - 35.12a, D.401), that `Decisions.md` is in shape
(Rule 3b), and the ASCII rule.

## Setting up a new machine
1. Python 3.11+ (`tomllib`), and GCC 14 or newer on PATH (D.390) (Windows: MinGW-w64, e.g.
   `winget install BrechtSanders.WinLibs.POSIX.UCRT`, then restart the editor)
2. `pip install -r files/requirements.txt`
3. `python check.py` - every line should say `[OK]`
4. Optional (Windows): double-click `tools/windows/text-file-preview.reg` so Explorer's
   preview pane shows `.fusion`, `.json`, `.toml`, `.yaml`, `.ini`, `.log` and other text files (undo:
   `text-file-preview-undo.reg`)

On a Dropbox copy of the repo, git may need `git config windows.appendAtomically false`
(already set locally). Use one PC at a time and let Dropbox finish syncing before switching.
