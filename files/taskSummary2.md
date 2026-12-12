# Fusion - Working File (the active plan only)

Only the plan being worked on now and the next action - nothing done, nothing waiting (user,
2026-11-13). Keep it small.
- Status of every task: `files/FEATURES.md` - `[ ]` open, `[DONE]`, `[POSTPONED to X]` with a one-line why
- Finished plans and old sessions: `task/taskSummaryArchive.md` (verbatim)
- Tasks not started: `task/taskBacklog.md`

---

## Next

- **71.7 Core types (user, 2026-12-12)** - **Settings:** none
  - Builtins.md gets a "Core types" section: the structure behind each core type (string, bytes, decimal, money,
    char, int128 / int256, List / Map / arrays), the enums, the interfaces and the errors - fields, size, why
  - written by tools/builtins_doc.py from the compiler's own tables, so it can't drift; the builtins check covers it
  - FusionTypes.html shows the same section; classes and library modules go to Library.md / Library.html (71.7c)
- **Next Action:** 71.2d-f the encoding helpers (toEncoding, fitsIn, '...' strings); then 71.7, 71.3,
  71.4 (71.1c - maxLength / encoding on a field, module variable, parameter - after them or when asked)

---

## Tasks 70, 68, 69, 71 - the plan (2026-12-07, the user: "then task 67-71"; 67 done 2026-12-10, 70, 68 and 69 done 2026-12-11)

Order: 70 (copying and settings - mostly small, settings already decided) -> 68 (classes) -> 69 (annotations,
comments) -> 71 (string kinds - design first). Each task shipped on its own (Rule 7, `--full` at the end
of each). Open details are asked when that sub-task starts (D.161), as Q.137 on.

- **71 String settings:** designed with the user (D.285-D.296); now built. Settings: `[strings] maxLength` in bytes -
  the ceiling; a string's own settings written on it

#### Task 71 String settings - the plan (2026-12-11, approved - the user's answers D.285-D.296)

A string stays a string - no new words (D.285); one struct for every string (D.293). Settings: `[strings]
maxLength` counts bytes (D.290 - fusionSettings.xml's description) and is the ceiling: a string's own maxLength
above it is an error - code never overrides settings.toml (D.294); `[strings] encoding` stays the project's default:
- **71.1 The string struct and its limit:** the run-time's `fusion_string` in the new order - len, chars, maxBytes,
  owned, encoding, data last (D.294 - still 24 bytes; every literal macro and the self-hosted compiler's C
  follow); `name.maxLength` a property (D.291), in bytes, set in the set-up block or later; checked where text
  lands - written, a compile error; while running, a CapacityError (D.288); never above settings.toml's
  maxLength (D.294); the variable's limit (D.292);
  `[strings] maxLength` and `fixed(n) string` in bytes (D.290); sizes with KB / MB / GB (D.286)
- **71.2 Encoding:** the built-in `default enum Encoding { ASCII, default UTF8, UTF16 }` (D.295 - never null, `= null` an
  error; UTF8 unless set; UTF16 reserved until a need); `name.encoding = Encoding.ASCII` - UTF-8 text into an ASCII string
  checked; the project's `[strings] encoding` the default
- **71.2b-e Encoding helpers (D.299-D.302):** `byteSize(encoding)` and `toBytes(encoding)` / `Bytes.toText`;
  `leftBytes` / `charsThatFit`; `toEncoding` - an EncodingError, or replacements written `'ë':'e'` (asciiOnly too);
  `fitsIn`, `isText(encoding)`
- **71.3 Extending an enum:** `enum MyEncoding extends Encoding { ... }` for any enum (D.296) - a parameter of the
  parent takes the child's values, `ownValues()` for the parent's own; `sealed enum`
- **71.4 Enums for a few allowed values:** an example - outside data checked with `values()` / `fromString` (D.289)
- **Later:** a text longer than an int holds, kept as pieces (D.293 - with STR.010 and FSMA); extending string
  itself (form C by the developer - D.293)
- Each: tests both ways (Rule 4b), a truth table (Rule 4c) in a new files/Strings.md, SYNTAX_REFERENCE example,
  spec 032-Strings, fusion.ebnf, showcase, FeatureTree, Decisions STR.012

