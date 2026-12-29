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

## 35.17b3 the WSL run (waits for the user)

#### 35.17b3 The same in WSL's Ubuntu - once its user is made (the user opens the Ubuntu app once), `--setup-wsl`, then `--wsl`

## Next
- **Next Action:** the user tries the Dev Admin (`python tools/debugger/admin.py`); 35.17b3 once Ubuntu is set up;
  35.15 / 35.16 (with the proposed `[memory] boxLargerThan`) still wait for approval
