# A string's size and its limits - how other languages do it (Q.167, 71.1d)

> Research for Q.167 (the user, 2026-12-12): a limit in characters as well as bytes, and one consistent way to see
> a string's size and limit. Written by Claude from each language's and database's own documentation as known to it
> (June 2026) - input for the decision, not a decision.

## Contents

- [Three ways to count one text](#three-ways-to-count-one-text)
- [Reading a string's size](#reading-a-strings-size)
- [Limits on a string](#limits-on-a-string)
- [Databases](#databases)
- [Schemas and forms](#schemas-and-forms)
- [What goes wrong](#what-goes-wrong)
- [Best practice](#best-practice)
- [What it means for Fusion](#what-it-means-for-fusion)

## Three ways to count one text

Unicode text can be counted in three units - and they differ for the same text:

| Text | Bytes (UTF-8) | Code units (UTF-16) | Code points | Graphemes (what a reader sees) |
|---|---|---|---|---|
| `Zoe` | 3 | 3 | 3 | 3 |
| `Zoë` (e with dots, one code point) | 4 | 3 | 3 | 3 |
| `Zoë` (e + a combining dots mark) | 5 | 4 | 4 | 3 |
| a thumbs-up emoji | 4 | 2 | 1 | 1 |
| a family emoji (man, woman, girl, joined) | 18 | 8 | 5 | 1 |
| 10 Chinese characters | 30 | 10 | 10 | 10 |

- **Bytes** - what memory, files, networks and C buffers hold
- **Code points** - what most databases and schemas mean by "characters"
- **Graphemes** - what a person counts on screen; finding them needs the Unicode segmentation tables (large,
  changing with each Unicode version)

Fusion's string struct keeps `len` (bytes) and `chars` (code points - each UTF-8 character's first byte counted).

## Reading a string's size

| Language | The short name | What it counts | The other counts |
|---|---|---|---|
| C | `strlen(s)` | bytes | none built in |
| C++ | `s.size()` / `s.length()` (the same) | bytes (code units) | none built in |
| Go | `len(s)` | bytes | `utf8.RuneCountInString(s)` - code points |
| Rust | `s.len()` | bytes - its documentation warns it is not characters | `s.chars().count()` code points; graphemes in a library |
| Zig | `s.len` | bytes | `std.unicode.utf8CountCodepoints` |
| Python 3 | `len(s)` | code points | `len(s.encode("utf-8"))` bytes |
| Java / Kotlin | `s.length()` | UTF-16 code units | `codePointCount(...)`, `getBytes(UTF_8).length` |
| C# | `s.Length` | UTF-16 code units | `Encoding.UTF8.GetByteCount(s)`, `StringInfo` graphemes |
| JavaScript | `s.length` | UTF-16 code units | `[...s].length` code points, `TextEncoder` bytes, `Intl.Segmenter` graphemes |
| Swift | `s.count` | graphemes | a view per unit: `s.utf8.count`, `s.utf16.count`, `s.unicodeScalars.count` |

Two camps: the systems languages (C, C++, Go, Rust, Zig) make the short name bytes; the application languages make
it "characters" - each with its own meaning of one. Only Swift names every count by its unit, as a view.

## Limits on a string

Few languages have a limit on a string type itself; it comes from a library, a schema or the database:

| Where | Written | Counts |
|---|---|---|
| C | `char name[32]` | bytes (the end mark included) |
| Pascal / Delphi | `string[20]` (ShortString) | bytes |
| Ada | `Bounded_String` of a maximum | characters of its type |
| C# (validation) | `[MaxLength(50)]`, `[StringLength(50)]` | UTF-16 code units |
| Java (Bean Validation) | `@Size(max = 50)` | UTF-16 code units |
| Python (Pydantic) | `constr(max_length=50)` / `Field(max_length=50)` | code points |
| Entity Framework | `.HasMaxLength(50)` - the database column's size | the column's unit |

## Databases

| Database | Column | Counts | Functions |
|---|---|---|---|
| PostgreSQL | `varchar(10)` | characters (code points) | `char_length` / `octet_length` |
| MySQL (utf8mb4) | `VARCHAR(10)` | characters; a row and an index limited in bytes | `CHAR_LENGTH` / `LENGTH` (bytes - a well-known trap) |
| SQL Server | `varchar(10)` / `nvarchar(10)` | bytes / byte-pairs (UTF-16 code units) | `LEN` (characters) / `DATALENGTH` (bytes) |
| Oracle | `VARCHAR2(10 BYTE)` / `VARCHAR2(10 CHAR)` | as written - the unit chosen per column | `LENGTH` / `LENGTHB` |
| SQLite | `TEXT` | no limit kept | `length` (characters) |

Oracle is the one that writes the unit in the declaration itself - `10 BYTE` or `10 CHAR` - after years of
confusion with a session setting (`NLS_LENGTH_SEMANTICS`) deciding it.

## Schemas and forms

| Standard | Written | Counts |
|---|---|---|
| JSON Schema | `"maxLength": 10` | characters (code points) |
| XML Schema | `<xs:maxLength value="10"/>` | characters (code points) |
| HTML forms | `<input maxlength="10">` | UTF-16 code units |
| OpenAPI | `maxLength` (from JSON Schema) | characters |
| SMS | 160 per message | 7-bit characters; 70 with any non-GSM character |

## What goes wrong

- **"length" means different units in different places.** Java's `length()` and JavaScript's `.length` count UTF-16
  units, so an emoji is 2; MySQL's `LENGTH` is bytes and `CHAR_LENGTH` characters; a developer moving between them
  guesses wrong. The most reported string bug across languages
- **A limit in one unit, the store in another.** A form allows 10 characters (`maxlength`), the database column
  10 bytes - "Zoë" fits one and not the other
- **Cutting text to a byte limit** splits a character in half - Fusion never cuts (D.288, `leftBytes` whole
  characters only, D.300)
- **Code points as "what a person sees".** A family emoji counts 5, a reader sees 1; an "e" with a combining mark
  counts 2. For a UI limit (a name on a badge) only graphemes are right
- **A session or project setting choosing the unit** (Oracle's `NLS_LENGTH_SEMANTICS`) - the same code means
  different things in two projects; Oracle now advises writing the unit on each column

## Best practice

1. **Name the unit.** Swift (views), Oracle (`BYTE` / `CHAR`), Rust's documentation, Go's `RuneCount` - the clear
   designs say what they count; the unclear ones say "length"
2. **Bytes for memory, files, networks, C** - the store's real size; checked where text lands
3. **Characters (code points) for data rules** - databases, JSON / XML Schema, Pydantic: the unit a column or a
   schema means; cheap to count (Fusion keeps it in the struct already)
4. **Graphemes for what a person sees** - a UI field, a badge; costly (Unicode tables), so separate and later
5. **Both limits may hold at once** - a database column: 50 characters and, for the index, at most 200 bytes
6. **Never a project-wide switch for the unit** (Oracle's lesson) - the unit belongs on each limit, readable in the
   code

## What it means for Fusion

How Q.167's options measure against it:

| | Names the unit | Matches databases / schemas | Keeps what is built | Familiar |
|---|---|---|---|---|
| A - `maxBytes` / `maxChars`, `byteCount()` / `charCount()`; `maxLength`, `len`, `lenb` short names | yes, everywhere | yes (`maxChars`) | yes - `maxLength` stays as bytes | short names kept |
| B - `maxLength` bytes, add `maxChars` | half - `maxLength` says no unit | yes | yes | yes |
| C - `maxLength` characters, `maxBytes` bytes | yes | yes (JSON Schema's `maxLength` is characters) | no - D.290, `[strings] maxLength`, `fixed(n)` change | yes |

- A follows best practice 1 and keeps everything built; its one weak point: `maxLength` (bytes) beside JSON Schema's
  `maxLength` (characters) - a reason to show `maxBytes` in Fusion's own documents and keep `maxLength` only as
  quick typing, or to retire it before 1.0
- "Characters" in Fusion should mean code points, as `len` and `s[i]` already do, as databases and schemas do;
  graphemes a separate, later count (`graphemeCount()`, with the Unicode work - FEATURES L-items)
- Best practice 5: `maxBytes` and `maxChars` both settable on one string - text must meet both
- Best practice 6 agrees with D.294: settings.toml gives a ceiling, never the unit's meaning
