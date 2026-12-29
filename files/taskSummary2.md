# Fusion - Working File (the active plan only)

Only the plan being worked on now and the next action - nothing done, nothing waiting (user,
2026-11-13). Keep it small.
- Status of every task: `files/FEATURES.md` - `[ ]` open, `[DONE]`, `[POSTPONED to X]` with a one-line why
- Finished plans and old sessions: `task/taskSummaryArchive.md` (verbatim)
- Tasks not started: `task/taskBacklog.md`

---

## 35.15 listFiles and 35.16 the stack and large values (plan - waiting for the user's approval, 2026-12-28)

#### 35.15 `listFiles(folder)` on every system (D.404 - Q.256 A)

**Settings:** none. Every system-dependent line gets its `[OS]` note (CLAUDE.md Rule 0b).

| Step | What | Tests |
|---|---|---|
| 35.15a | The runtime: `fusion_string* fusion_listFiles(fusion_string folder, int* count, const char* where)` - a plain array, so each compiler wraps it in its own List type; the names sorted (byte order), folders left out; a missing folder a FileError. `[OS]` windows: FindFirstFileW / FindNextFileW, the names UTF-16 -> UTF-8 (as the program's arguments are); linux / macos / other Unix: opendir / readdir, `stat` to tell a file from a folder (d_type isn't on every file system) | a C-level test through a program: files a, b, c and a folder - three names, in order |
| 35.15b | The Python compiler: `listFiles(folder)` -> `List<string>`, can fail (FileError); files/SYNTAX_REFERENCE.md "Files" an example; Builtins.md | the example program; a missing folder captured, and uncaught (its trace) |
| 35.15c | The self-hosted compiler: in the built-ins table, and on list A (tools/selfhost_subset.py, task/selfhost_subset.md) | both compilers on the same program: the same output |
| 35.15d | A module a folder again: the self-hosted driver reads every `.fusion` file in `<folder>/<name>/`, sorted, as one module - as the Python compiler does; parser/ast.fusion back in its own file | a module of two files; the bootstrap (35.2) still the same C |
| 35.15e | Linux: the tests above run under WSL or Docker once one is installed (the user) | the same output on both systems |

#### 35.16 The stack and large values (D.405 - Q.255; research files/Research/Memory/Stack_and_enum_layout.md)

**Settings:** `[build] stackSize` (in fusionSettings.xml, designed - default 8MB); **proposed:** `[memory] boxLargerThan`
(bytes, default 128) - a variant bigger than this is kept on the heap. Both added to the settings files once approved.

| Step | What | Tests |
|---|---|---|
| 35.16a | `[build] stackSize` built in main.py and the self-hosted driver. `[OS]` windows: `-Wl,--stack,N`; macos: `-Wl,-stack_size,0xN`; linux / other: the program raises its own limit at start (`setrlimit`, as GCC does) - the system's own is 8 MB already | a program recursing deeper than 1 MB allows runs; one past the setting is a StackOverflowError |
| 35.16b | An enum with data a C union - the tag, then each variant's fields in a struct of their own inside the union - in the Python compiler (its enum code, every field read) and in codegen.fusion's `enumStruct` | every enum example and test as before; `sizeof` of the self-hosted compiler's Node from about 1.5 KB to under 128 bytes |
| 35.16c | Large on the heap: a variant whose fields take more than `boxLargerThan` boxed, as the enum inside itself already is (35.13d) | an enum with one big variant: the value small, the big one copied and freed right (the leak check) |
| 35.16d | Measured: the parser's frames (`-fstack-usage`), how deep an expression can go, the bootstrap time; the 8 MB stack kept or lowered | the numbers in the research file |

**Order:** 35.15 first (the user: as soon as self-hosting is done), then 35.16 - before list B (35.1).

## 35.17b Linux runs and 35.18 the debug monitor (plan - waiting for the user's approval, 2026-12-29)

#### 35.17b The tests run on Linux (CLAUDE.md Rule 0b)

The first Docker run (`linux_check.py --quick`) never ended: on Linux main.py writes `main`, not `main.exe`
(main.py:225), and the self-host fixture waits for `main.exe` (tests/test_selfhost.py:80), so it rebuilt the
compiler again and again. About 60 test and tool files (150 places) name `.exe` themselves.

**Settings:** none.

| Step | What | Tests |
|---|---|---|
| 35.17b1 | One helper for a program's executable - `exe_path(path)`: `.exe` on windows, none on linux / macos / other (`[OS]`, one place) - in a small shared module the tests, check.py and tools import; every `.exe` they write themselves replaced by it (`.gitignore`-style patterns and Windows-only branches kept, each with its `[OS]` note) | the Windows suite as before |
| 35.17b2 | The full Linux run in Docker: `python tools/linux/linux_check.py`; each failure fixed, or scheduled with its reason | every check `[OK]` on Linux too |
| 35.17b3 | WSL's Ubuntu (once its user is made): `--setup-wsl`, then `--wsl` - the same result | the same |

#### 35.18 The Debugger Admin - what is running, the logs, the commands as buttons (user, 2026-12-29 - debugging only)

A desktop window (Python's Tkinter - not Fusion yet), designed first as an HTML page the user reviews. The user
does not want to read logs by hand or type Python commands: every command is a button, every log is read in the
window. It runs on any PC and system - nothing names this PC, its user, its drives or a particular container or
distro (they are found, or set in the git-ignored `tools/local/` - user, 2026-12-29).

**Settings:** none in Fusion's settings (a tool). Its own: `tools/local/debugger.toml` (git-ignored, made on first
start, changed from the window) - the refresh time, the work folder, the WSL distro.

**Security (Rule 0):** the buttons run a fixed list of commands only (check.py's and linux_check.py's options) - no
box to type a shell command into; test names picked from the failures list, checked against `tests/` before they
are passed on; listens on no port; shows no secrets.

| Step | What | Tests |
|---|---|---|
| 35.18a | The HTML mockup `tools/debugger/mockup.html` (static, sample data) for the user to review. **Top bar:** last updated, pause, refresh every N s. **Running:** each run started from the window (what, where - Windows / Docker / WSL, time, its stage), each Docker container (up, CPU, memory) with its busiest processes and command lines, WSL's distros and state - a **Stop** button on each run (the runner's stop, never the container). **Commands (buttons):** on Windows - all checks, quick, docs, selfhost, one example; on Linux - Docker all / quick, WSL all / quick, re-run the failed tests (picked from the list), rebuild the image, set up WSL; **Logs:** tabs for check / compile / linux / example and each open failure (logs/failures), followed live or held, a search box, the failed tests listed with their reason (click: the detail) | the user's review - the layout changed until approved |
| 35.18b | The data and the commands, in `tools/debugger/debugger_data.py` (no window code): each source a function returning plain values - logs' tails, check.py's stage, `docker ps` / `stats` / `images` / `exec ps`, `wsl -l -v`, the failed tests out of a log; each command a named entry in one table (its arguments fixed); runs started as child processes, their output to a log, stoppable; a missing tool (no Docker, no WSL) shown as "not installed", never a crash; `[OS]` notes (WSL only on windows; linux / macos: Docker, or the checks run directly) | tests with sample command output; the command table (no free text reaches a shell); a run started and stopped |
| 35.18c | The window, `tools/debugger/debugger.py`: the approved layout in Tkinter; the data read in a background thread (the window never freezes); a log followed live or scrolled back and held; the buttons greyed while their tool is missing or a run of theirs is going | started and closed by a test where a display exists; by hand on Windows, and in WSL (`python3-tk`) |
| 35.18d | `tools/debugger/README.md` - how to use it: start it, each panel and button, what Stop does, the local settings file, first-time set-up on a new PC (Docker Desktop / WSL / Linux / macOS); tools/CLAUDE.md, CLAUDE.md "How to run", Main.md | the docs checks |

**Order:** 35.17b first (the Linux run shows what still breaks), then 35.18a - the mockup reviewed before the
window is built.

## Next
- **Next Action:** the user approves the plans above (35.15 / 35.16 with the proposed `[memory] boxLargerThan`, and
  35.17b / 35.18) - then 35.17b1 (the Linux run is blocked on it), 35.18a, 35.15a
