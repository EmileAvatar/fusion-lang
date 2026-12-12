# Strings - a string's own settings (Task 71)

The design of a string's settings: its limit (`name.maxLength`, 71.1), its size unit (`name.unit`, 71.1d), its encoding
(`name.encoding`, 71.2). The rules of strings in general are in `files/spec/032-Strings.md`; the decisions D.285-D.314
(`Decisions.md`, STR.012).

## Contents

- [The idea](#the-idea)
- [The struct](#the-struct)
- [Sizes - characters and bytes](#sizes---characters-and-bytes)
- [maxLength - the truth table](#maxlength---the-truth-table)
- [Setting maxLength - the truth table](#setting-maxlength---the-truth-table)
- [encoding - the truth table](#encoding---the-truth-table)
- [Where the settings go - the truth table](#where-the-settings-go---the-truth-table)
- [Size unit - the truth table](#size-unit---the-truth-table)
- [Not built yet](#not-built-yet)
- [Ideas - not for implementation](#ideas---not-for-implementation)

## The idea

- A string stays a string - no new words (D.285); its settings are properties on it (D.291):
  - `string name = "" { maxLength = 50 }` - in its set-up block, settings separated by `,` or a new line
  - `name.maxLength = 50` - later; read back by the same name
- Sizes in characters by default (D.312): `maxLength = 10` is 10 characters, as `len` counts them; bytes when a strict
  size is needed - `unit = SizeUnit.Bytes`; `fixed(n) string` and settings.toml's `[strings] maxLength` count in the
  project's `[strings] sizeUnit` (characters unless set); inside, the compiler works in bytes
- A size may have its unit, right after the number: `8KB`, `64MB`, `1GB` - 1024 based (D.286, D.297)
- Widening free, narrowing checked (D.288); the limit is the variable's (D.292); never cut
- settings.toml's `[strings] maxLength` is the ceiling - code never goes past it (D.294)
- A string is never null (D.138, D.308): an empty string `""` still holds the struct's fields - its size (0), its
  settings - plus the text itself, however long
- The struct is Fusion's own (D.308): it represents the string inside the compiler and run-time - a developer uses
  the string, never edits the struct; the compiler checks the size matches the text, so nothing overflows

## The struct

One struct for every string (D.293, D.294 - built in 71.1a; `unit` 71.1d), 24 bytes:

```c
typedef struct {
    int      len;        // the text's size in bytes
    int      chars;      // how many characters
    int      maxSize;    // the limit on the text in its unit, 0 none
    uint8_t  owned;      // 1 when this string frees its text
    uint8_t  encoding;   // 0 the project's, else an Encoding value + 1
    uint8_t  unit;       // 0 the project's, else a SizeUnit value + 1 - Characters, Bytes
    char*    data;       // the text itself - always last
} fusion_string;
```

- `maxSize` - the limit on the text in its unit, 0 none; trusted only in a variable the compiler marked (one whose
  maxLength is set)
- `encoding` - 0 the project's (`[strings] encoding`), else an `Encoding` value + 1 (71.2)
- `unit` - 0 the project's (`[strings] sizeUnit`), else a `SizeUnit` value + 1 (71.1d); fits in the space after
  `encoding`, so the struct stays 24 bytes

## Sizes - characters and bytes

The most bytes one character takes (D.313 - the user, 2026-12-12) - a character is a code point, as `len` counts:

| Encoding | Fewest bytes | Most bytes |
|---|---|---|
| ASCII | 1 | 1 |
| UTF-8 (the default) | 1 | 4 |
| UTF-16 (reserved) | 2 | 4 |
| UTF-32 (reserved) | 4 | 4 |

- A limit in characters may take up to limit x the most: 10 characters - ASCII 10 bytes, UTF-8 40 (`name.maxBytes`)
- A limit in bytes surely holds bytes / the most: 10 bytes - ASCII 10 characters, UTF-8 2 (`name.maxChars`); smaller
  characters fit more - the check is in bytes
- What a reader sees as one character can be several code points (a family emoji is 5) - counted as 5
- Research: `files/Research/Strings/String_size_and_limits.md`

## maxLength - the truth table

Each row a test in `tests/test_string_limits.py`.

| # | The string | What is stored | Where | Result |
|---|---|---|---|---|
| 1 | `{ maxLength = 5 }` | `"Bobby"` (5 characters) | anywhere | stored |
| 2 | `{ maxLength = 5 }` | written `"Hello!"` (6) | in the declaration or later | compile error |
| 3 | `{ maxLength = 5 }` | a value of 7 characters | while running | CapacityError; the text before stays |
| 4 | `{ maxLength = 4 }` | `s + t` made here, 5 characters | while running | CapacityError; the new text freed |
| 5 | `{ maxLength = 3 }` | `"ééé"` - 3 characters, 6 bytes | while running | stored - characters by default (D.312) |
| 5b | `{ maxLength = 5, unit = SizeUnit.Bytes }` | `"ééé"` - 6 bytes | while running | CapacityError |
| 6 | `{ maxLength = 3, unit = SizeUnit.Bytes }` | `s[0] = 'é'` - 4 bytes after | while running | CapacityError; the text before stays |
| 6b | `{ maxLength = 3 }` | `s[0] = 'é'` | while running | stored - one character for one |
| 7 | `fixed(3) string` | `s[0] = 'é'` | while running | stored in characters; in a bytes project a CapacityError |
| 8 | no limit | anything | - | stored - nothing checked, nothing paid |
| 9 | `string copy = name` (name limited) | anything | - | copy has no limit; `copy.maxLength` is 0 (D.292) |
| 10 | `b` limited 10, `a` limited 3 | `b = a` | - | b keeps 10 |
| 11 | uncaught | past the limit | while running | the program stops, naming the file and line |

## Setting maxLength - the truth table

| # | Set to | Written / from a value | Result |
|---|---|---|---|
| 1 | 50, `8KB` | either | the limit |
| 2 | 0 | either | no limit of its own (reads 0) |
| 3 | below 0 | written | compile error |
| 4 | below 0 | from a value | RangeError |
| 5 | below the text it holds | while running | CapacityError; the limit before stays |
| 6 | above settings.toml's `[strings] maxLength` | written | compile error (D.294) |
| 7 | above settings.toml's `[strings] maxLength` | from a value | CapacityError |
| 8 | above 2,147,483,647 (`4GB`) | written | compile error |
| 9 | not a whole number | written | compile error |
| 10 | with `+=` | - | compile error - set with `=` |
| 11 | on a parameter in the function's body | - | compile error - written in its signature (D.311) |
| 11b | on a struct's field | - | compile error - a class's field has its own (D.310) |

## encoding - the truth table

Each row a test in `tests/test_string_encoding.py`.

| # | The string | What happens | Result |
|---|---|---|---|
| 1 | no encoding of its own | read `name.encoding` | the project's (`[strings] encoding`) - UTF8 by default |
| 2 | `{ encoding = Encoding.ASCII }` | read | ASCII |
| 3 | ASCII | written text with `\u00eb` stored | compile error |
| 4 | ASCII | a value with `\u00eb` stored | EncodingError; the text before stays |
| 5 | ASCII | `s[0] = '\u00e9'` | EncodingError; the text before stays |
| 6 | holds `\u00eb` | `s.encoding = Encoding.ASCII` | EncodingError; it keeps its encoding |
| 7 | any | `= Encoding.UTF16` written | compile error - reserved |
| 8 | any | `= e`, e UTF16 while running | EncodingError |
| 9 | any | `= null`, `= 1` | compile error |
| 10 | ASCII, then `= Encoding.UTF8` | `\u00e9` stored | stored |
| 11 | `string copy = code` (code ASCII) | read copy's | the project's - the encoding is the variable's |
| 12 | an ascii project | `= Encoding.UTF8` written | compile error (D.294) |
| 13 | caught | `catch TextEncodingError` | catches an EncodingError too |

## byteSize, toBytes, toText - the truth table

Each row a test in `tests/test_string_encoding.py`.

| # | Call | ASCII | UTF8 | UTF16 |
|---|---|---|---|---|
| 1 | `'a'.byteSize(e)` | 1 | 1 | 2 |
| 2 | `'\u00e9'.byteSize(e)` | EncodingError | 2 | 2 |
| 3 | `'\u20ac'.byteSize(e)` | EncodingError | 3 | 2 |
| 4 | an emoji `.byteSize(e)` | EncodingError | 4 | 4 (a pair) |
| 5 | `"h\u00e9llo".byteSize(e)` | EncodingError | 6 | 10 |
| 6 | `.byteSize()` | the string's own encoding, else the project's | | |
| 7 | `"h\u00e9llo".toBytes(e)` | EncodingError | 6 bytes | 10 bytes, little-endian |
| 8 | `toText(bytes, e)` | a byte past 0x7F: EncodingError | invalid UTF-8: EncodingError | odd count / half a pair: EncodingError |

## leftBytes, charsThatFit - the truth table

`"caf\u00e9 au lait"` - 13 bytes, 12 characters; the e-acute is bytes 4-5.

| # | n | `leftBytes(n)` | `charsThatFit(n)` |
|---|---|---|---|
| 1 | 0 | `""` | 0 |
| 2 | 3 | `"caf"` | 3 |
| 3 | 4 | `"caf"` - half the e-acute would fit: left out | 3 |
| 4 | 5 | `"caf\u00e9"` | 4 |
| 5 | 13 or more | the whole text | 12 |
| 6 | -1 | RangeError | RangeError |

## toEncoding, asciiOnly with pairs - the truth table

`s = "Crème æon™"` - the target ASCII.

| # | Call | Result |
|---|---|---|
| 1 | `s.toEncoding(Encoding.ASCII)` | EncodingError - U+00E8 has no ASCII form |
| 2 | `s.toEncoding(Encoding.ASCII, 'è':'e', 'æ':"ae", '™':"")` | `"Creme aeon"` |
| 3 | `s.toEncoding(Encoding.ASCII, 'æ':"ae")` | EncodingError - U+00E8 left without a pair |
| 4 | `s.toEncoding(Encoding.UTF8)` | the same text |
| 5 | `s.toEncoding(Encoding.UTF16)` | a compile error (reserved); from a variable an EncodingError |
| 6 | `asciiOnly(s, 'æ':"ae")` | `"Cr?me aeon?"` - the rest `'?'` (D.307) |
| 7 | `asciiOnly(s, '_', 'æ':"ae")` | `"Cr_me aeon_"` |
| 8 | `'æ':"æ"` with ASCII | a compile error - the replacement must be ASCII |
| 9 | `'a':"b", 'a':"c"` | a compile error - listed twice |
| 10 | `CharacterReplace p = 'è':'e'`, `asciiOnly(s, p)` | `"Creme ?on?"` - held pairs too (71.2d2) |
| 11 | `List<CharacterReplace> l = ['è':'e', 'æ':"ae", '™':""]`, `s.toEncoding(Encoding.ASCII, l)` | `"Creme aeon"` |
| 12 | a held pair `'æ':"æ"` with ASCII | an EncodingError while running - the replacement must be ASCII |
| 13 | a held pair and another for the same character | an EncodingError while running - listed twice |
| 14 | a List of pairs and another pair in the same call | a compile error - a List of pairs goes alone |
| 15 | a pair from a call, `asciiOnly(s, rule())` | as a written one, checked while running (71.2d3) |
| 16 | a List held in an object that is null, no check | a NullError, caught as usual |
| 17 | `"Crème".toEncoding(Encoding.ASCII, "Crè":"Cre")` | `"Creme"` - any text replaced (71.2d3, D.315) |
| 18 | `asciiOnly("aeon", "ae":"E", "a":"A")` | `"Eon"` - the first listed wins |
| 19 | `asciiOnly("aeon", "a":"A", "ae":"E")` | `"Aeon"` - and a warning: `"ae"` never replaced |
| 20 | `"":"y"` | a compile error written; held, an EncodingError - nothing to replace |
| 21 | `CharacterReplace[] a`, `s.toEncoding(Encoding.ASCII, a)` | an array as a List - alone in the call |
| 22 | `clean(s, 'x':'y', p)` - `string function clean(string s, CharacterReplace... rules)` | a function of your own takes them the variadic way |

## fitsIn, isText - the truth table

| # | Value | ASCII | UTF8 | UTF16 |
|---|---|---|---|---|
| 1 | `'a'.fitsIn(e)`, `"plain".fitsIn(e)` | true | true | true |
| 2 | `'\u00e9'.fitsIn(e)`, `"caf\u00e9".fitsIn(e)` | false | true | true |
| 3 | bytes `41 42 43` `.isText(e)` | true | true | false - an odd count |
| 4 | bytes `41 c3 a9` | false | true | false |
| 5 | bytes `41 c3` | false | false - half a character | true - one unit |
| 6 | bytes `3d d8 00 de` (an emoji) | false | false | true |
| 7 | bytes `00 d8` / `00 dc 41 00` | false | false | false - half a pair |

## Single quotes - the truth table

| # | Written | Is | Notes |
|---|---|---|---|
| 1 | `'x'`, `'\n'`, an emoji in `'...'` | a char | one character or one escape |
| 2 | `'ab'`, `''`, `'hi {name}'` | a string | interpolation and escapes as in `"..."` |
| 3 | `string s = 'x'`, `print('x')`, `f('x')`, `return 'x'` | a string | where a string is expected |
| 4 | `char c = 'ab'` / `char c = "ab"` | a compile error | a char holds one character |
| 5 | `'it\'s'`, `"a \"word\""` | each escapes its own quote | `'say "hi"'` needs none |
| 6 | `'abc` with no closing quote | a compile error | names both, a char or text |

## Where the settings go - the truth table

71.1c (D.310, D.311): maxLength and encoding, written or set later; tests/test_string_limits_held.py.

| # | On | Written | Text past the limit | Read back |
|---|---|---|---|---|
| 1 | a local | `string s = "" { maxLength = 8 }`, or `s.maxLength = 8` | written: compile error; else CapacityError | its own |
| 2 | a module variable | `string code = "" { maxLength = 8 }` (applied as main starts), or later | written: compile error; else CapacityError | its own |
| 3 | a class field | `public string name = "" { maxLength = 10 }` - every new object starts with it | CapacityError (stored in a method too) | each object's own |
| 4 | one object's field | `c.name.maxLength = 20` - that object only | CapacityError | 20 for it, 10 for the rest |
| 5 | a copied object | `copy(c)` | - | the copy keeps its fields' limits |
| 6 | a null object | `c.name = "x"` with c null | NullError (catchable); `if c is not null` runs on | - |
| 7 | a parameter | `void save(string tag { maxLength = 4 })` - written values only | written argument: compile error; else CapacityError as it arrives | its own |
| 8 | a parameter given a new value | `tag = t` inside | CapacityError | its own |
| 9 | the caller's variable | `save(mine)` | - | unchanged - the text moves freely (D.292) |
| 10 | a readonly / let parameter | `readonly string tag { maxLength = 4 }` | as 7 | the setting is the signature's, not a change |
| 11 | an ASCII parameter | `string s { encoding = Encoding.ASCII }` | written non-ASCII: compile error; else EncodingError | ASCII |
| 12 | settings on another type | `int n { maxLength = 4 }` | compile error | - |
| 13 | a size from a variable | `string s { maxLength = size }` | compile error - part of the signature | - |
| 14 | in the body | `tag.maxLength = 9` on a parameter | compile error (D.311) | - |
| 15 | a struct's field | `p.name.maxLength = 5` | compile error | - |

## Size unit - the truth table

71.1d (D.312-D.314); each row a test in `tests/test_string_size_unit.py`. `E3` is `"ééé"` - 3 characters, 6 bytes.

| # | The string | What happens | Result |
|---|---|---|---|
| 1 | `{ maxLength = 3 }` | `s = E3` | stored - 3 characters; `s.unit` Characters |
| 2 | `{ maxLength = 2 }` | `s = E3` while running | CapacityError - 3 characters |
| 3 | `= E3 { maxLength = 2 }` | written | compile error - 3 characters |
| 4 | `{ maxLength = 6, unit = SizeUnit.Bytes }` | `s = E3`, then 7 bytes | stored; then CapacityError - 7 bytes |
| 5 | `= E3 { maxLength = 5, unit = SizeUnit.Bytes }` | written, in either order | compile error - 6 bytes (unit applied first) |
| 6 | `= E3 { maxLength = 5 }` | `s.unit = SizeUnit.Bytes` later | CapacityError - 6 bytes; the unit before stays |
| 7 | `{ maxLength = 10 }` (UTF-8) | `maxChars`, `maxBytes` | 10, 40 |
| 8 | `{ maxLength = 10, unit = SizeUnit.Bytes }` (UTF-8) | `maxChars`, `maxBytes` | 2, 10 |
| 9 | `{ maxLength = 10, encoding = Encoding.ASCII }` | `maxChars`, `maxBytes` | 10, 10 |
| 10 | no settings | `maxLength`, `unit`, `maxChars`, `maxBytes` | 0, the project's unit, 0, 0 |
| 11 | any | `s.maxChars = 3` / `s.maxBytes = 3` | compile error - read only |
| 12 | any | `unit = null`, `unit = 1` | compile error - a SizeUnit, never null |
| 13 | `{ maxLength = 600MB }` (characters) | written | compile error - x 4 bytes is more than a string holds |
| 14 | a parameter `{ maxLength = 4, unit = SizeUnit.Bytes }` | `"éé"`; written `E3` | stored; compile error - 6 bytes |
| 15 | a class field `{ maxLength = 4, unit = SizeUnit.Bytes }` | `t.text = E3` | CapacityError - 6 bytes |
| 16 | `[strings] sizeUnit = "bytes"` | `{ maxLength = 5 }`, `s = E3` | CapacityError - 6 bytes; `s.unit` Bytes |
| 17 | `[strings] sizeUnit = "bytes"` | `{ maxLength = 3, unit = SizeUnit.Characters }` | its own unit - stored |
| 18 | `[strings] sizeUnit = "bytes"` | `fixed(5) string`, `s = E3` | CapacityError - 6 bytes |
| 19 | `fixed(3) string` (characters) | `s = E3` | stored |
| 20 | project maxLength 10 (characters, UTF-8: 40 bytes) | `{ maxLength = 41, unit = SizeUnit.Bytes }` / 40 | compile error / allowed - compared as bytes |
| 21 | the same, an ascii project | `{ maxLength = 11, unit = SizeUnit.Bytes }` | compile error - 10 bytes |
| 22 | settings.toml | `sizeUnit = "words"` | an error - characters or bytes |
| 23 | `Encoding.UTF32` | a string's encoding, `byteSize` written | compile error - reserved |
| 24 | `Encoding.UTF32` | from a variable, given to a helper | EncodingError - reserved |

## Not built yet

- A text longer than an int holds, kept as pieces (D.293 - STR.010, FSMA)

## Ideas - not for implementation

The user's notes (2026-12-12) - ideas only, kept for later:
- A string by the size of its length - the smallest header that holds it:
  - `stringbyte { byte size, char[] }` - for memory-constrained devices (up to 255 bytes)
  - `stringint { int size, char[] }` - the string as it is now (up to 2 GB)
  - `stringlong { long size, char[] }` - for ultra-large text
  - Today's rule already points there: the compiler picks the length header that holds a size (D.286 - with FSMA, R11)
- A smaller string keeps the struct and only its size; its encoding set elsewhere - another variable or the project's
  `[strings] encoding`
- A text too large for one string split as an array, each piece its own section (71.5)
- Never a terminator to scan for: the size is in the struct (D.293) - the C video's Heartbleed (R9.8)
