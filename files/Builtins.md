# Built-in functions and methods

**Generated from the compiler** by `python check.py --builtins` (Task 28.1.4) - do not edit by hand.
`python check.py` fails when this file no longer matches the compiler.

113 functions, 24 List methods, 9 Map methods. Examples of each are in `files/SYNTAX_REFERENCE.md`. The library modules and their classes are in [Library.md](Library.md); how each core type is built, at the end.

- **Layer:** the lowest `[stdlib] layer` that allows it - `core` (no heap), `alloc` (no operating system), `std` (everything)
- **Fails:** it can raise an error (catch it with `try`, or capture it); any function that makes text can also fail with StringTooLongError when `[strings] max_length` is set
- **Methods:** a function can also be called as a method on its first argument - `name.trim()` is `trim(name)` - and through its type class - `String.trim(name)` (not `format`, `print`, `range`, `write`)

#### Program, output and input

| Function | Returns | Layer | Fails |
|---|---|---|---|
| `print(string text, any...)` | `void` | std |  |
| `write(string text, any...)` | `void` | std |  |
| `format(string text, any...)` | `string` | alloc |  |
| `exit(int)` | `void` | std |  |
| `readLine()` | `string` | std |  |
| `isEndOfInput()` | `bool` | std |  |
| `run(string)` | `int` | std | yes |

#### Files

| Function | Returns | Layer | Fails |
|---|---|---|---|
| `readText(string)` | `string` | std | yes |
| `readLines(string)` | `List<string>` | std | yes |
| `writeText(string, string)` | `void` | std | yes |
| `appendText(string, string)` | `void` | std | yes |
| `readBytes(string)` | `bytes` | std | yes |
| `writeBytes(string, bytes)` | `void` | std | yes |
| `fileExists(string)` | `bool` | std |  |
| `deleteFile(string)` | `void` | std | yes |
| `listFiles(string)` | `List<string>` | std | yes |

#### Core

| Function | Returns | Layer | Fails |
|---|---|---|---|
| `len(string \| array \| bytes)` | `int` | core |  |
| `range(int from, int to, int step = 1)` | `the numbers, for a loop` | core |  |
| `charCode(char)` | `int` | core |  |
| `fromCharCode(int)` | `char` | core | yes |
| `toByte(int)` | `byte` | core | yes |
| `toShort(int \| long \| string \| int128 \| int256)` | `short` | core | yes |
| `wrapAdd(int, int)` | `int` | core |  |
| `wrapSub(int, int)` | `int` | core |  |
| `wrapMul(int, int)` | `int` | core |  |

#### Text - inspect and search

| Function | Returns | Layer | Fails |
|---|---|---|---|
| `isEmpty(string)` | `bool` | alloc |  |
| `isBlank(string)` | `bool` | alloc |  |
| `isDigits(string)` | `bool` | alloc |  |
| `isLetters(string)` | `bool` | alloc |  |
| `isAscii(string)` | `bool` | alloc |  |
| `isInt(string, int = 10)` | `bool` | alloc | yes |
| `isFloat(string)` | `bool` | alloc |  |
| `contains(string, string)` | `bool` | alloc |  |
| `containsAny(string, string)` | `bool` | alloc |  |
| `startsWith(string, string)` | `bool` | alloc |  |
| `endsWith(string, string)` | `bool` | alloc |  |
| `indexOf(string, string, int = 0)` | `int` | alloc |  |
| `lastIndexOf(string, string)` | `int` | alloc |  |
| `countOf(string, string)` | `int` | alloc |  |
| `lenb(string)` | `int` | alloc |  |
| `byteSize(string \| char)` | `int` | alloc | yes |
| `charsThatFit(string, int)` | `int` | alloc | yes |
| `fitsIn(string \| char)` | `bool` | alloc | yes |

#### Text - compare

| Function | Returns | Layer | Fails |
|---|---|---|---|
| `equalsIgnoreCase(string, string)` | `bool` | alloc |  |
| `compareIgnoreCase(string, string)` | `int` | alloc |  |
| `compareNatural(string, string, bool = false)` | `int` | alloc |  |

#### Text - extract and change

| Function | Returns | Layer | Fails |
|---|---|---|---|
| `substring(string, int, int)` | `string` | alloc | yes |
| `left(string, int)` | `string` | alloc | yes |
| `right(string, int)` | `string` | alloc | yes |
| `leftBytes(string, int)` | `string` | alloc | yes |
| `insert(string, int, string)` | `string` | alloc | yes |
| `remove(string, int, int)` | `string` | alloc | yes |
| `replace(string, string, string)` | `string` | alloc | yes |
| `replaceFirst(string, string, string)` | `string` | alloc | yes |
| `repeat(string, int)` | `string` | alloc | yes |
| `reverse(string)` | `string` | alloc |  |
| `truncate(string, int)` | `string` | alloc | yes |
| `trim(string)` | `string` | alloc |  |
| `trimStart(string)` | `string` | alloc |  |
| `trimEnd(string)` | `string` | alloc |  |
| `toUpper(string)` | `string` | alloc |  |
| `toLower(string)` | `string` | alloc |  |
| `capitalize(string)` | `string` | alloc |  |
| `toTitle(string)` | `string` | alloc |  |
| `padLeft(string, int, char = ' ')` | `string` | alloc | yes |
| `padRight(string, int, char = ' ')` | `string` | alloc | yes |
| `center(string, int, char = ' ')` | `string` | alloc | yes |
| `asciiOnly(string, char)` | `string` | alloc |  |
| `toEncoding(string)` | `string` | alloc | yes |
| `digitsOnly(string)` | `string` | alloc |  |

#### Text - split and join

| Function | Returns | Layer | Fails |
|---|---|---|---|
| `split(string, string)` | `List<string>` | alloc |  |
| `join(List<string>, string)` | `string` | alloc | yes |
| `lines(string)` | `List<string>` | alloc |  |
| `words(string)` | `List<string>` | alloc |  |

#### Text - masks

| Function | Returns | Layer | Fails |
|---|---|---|---|
| `mask(string, int, int, char = '*')` | `string` | alloc | yes |
| `maskEmail(string, int = 1, char = '*')` | `string` | alloc | yes |
| `formatMask(string, string)` | `string` | alloc |  |

#### Conversions and formatting

| Function | Returns | Layer | Fails |
|---|---|---|---|
| `toString(int \| float \| double \| bool \| char \| byte \| bytes)` | `string` | alloc |  |
| `typeOf(any)` | `string` | alloc |  |
| `toInt(string \| long \| int128 \| int256)` | `int` | alloc | yes |
| `toLong(string \| int \| long \| int128 \| int256)` | `long` | alloc | yes |
| `toInt128(string \| int \| long \| int128 \| int256)` | `int128` | alloc | yes |
| `toInt256(string \| int \| long \| int128 \| int256)` | `int256` | alloc | yes |
| `toFloat(string)` | `float` | alloc | yes |
| `parseInt(string, int)` | `int` | alloc | yes |
| `formatNumber(double, string)` | `string` | alloc | yes |

#### Decimals and money

| Function | Returns | Layer | Fails |
|---|---|---|---|
| `toDecimal(string \| int \| long \| int128 \| decimal \| money)` | `decimal` | alloc | yes |
| `toDouble(decimal)` | `double` | alloc |  |
| `round(decimal, int)` | `decimal` | alloc | yes |
| `divide(decimal, decimal, int)` | `decimal` | alloc | yes |
| `money(decimal, string, string)` | `money` | alloc | yes |

#### Number bases

| Function | Returns | Layer | Fails |
|---|---|---|---|
| `toHex(int \| string, int = 0)` | `string` | alloc | yes |
| `toBinary(int \| string, int = 0)` | `string` | alloc | yes |
| `toOctal(int \| string, int = 0)` | `string` | alloc | yes |
| `toBase(int \| string, int, int = 0)` | `string` | alloc | yes |
| `fromHex(string)` | `int` | alloc | yes |
| `fromBinary(string)` | `int` | alloc | yes |
| `fromOctal(string)` | `int` | alloc | yes |

#### Raw bytes

| Function | Returns | Layer | Fails |
|---|---|---|---|
| `toBytes(string \| char \| int \| byte, bool = false)` | `bytes` | alloc |  |
| `newBytes(int, byte = 0)` | `bytes` | alloc | yes |
| `byteAt(string, int)` | `int` | alloc | yes |
| `getInt(bytes, int, bool = false)` | `int` | alloc | yes |
| `getInt16(bytes, int, bool = false)` | `int` | alloc | yes |
| `getUInt16(bytes, int, bool = false)` | `int` | alloc | yes |
| `setInt(bytes, int, int, bool = false)` | `void` | alloc | yes |
| `setInt16(bytes, int, int, bool = false)` | `void` | alloc | yes |
| `slice(bytes, int, int)` | `bytes` | alloc | yes |
| `isText(bytes)` | `bool` | alloc |  |
| `rawToHex(bytes)` | `string` | alloc | yes |
| `hexToRaw(string)` | `bytes` | alloc | yes |
| `bytesToHex(string)` | `string` | alloc | yes |
| `hexToBytes(string)` | `string` | alloc | yes |
| `toText(bytes)` | `string` | alloc | yes |

#### Type classes

Each built-in type has a class holding its functions as methods (Task 18.3.7):

| Class | Type | Also (not taking the type first) |
|---|---|---|
| `String` | `string` |  |
| `Bytes` | `bytes` | `Bytes.hexToRaw`, `Bytes.newBytes`, `Bytes.toBytes` |
| `Int` | `int` | `Int.fromBinary`, `Int.fromHex`, `Int.fromOctal`, `Int.parseInt` |
| `Char` | `char` | `Char.fromCharCode` |
| `Float` | `float` |  |
| `Double` | `double` |  |
| `Byte` | `byte` |  |
| `Bool` | `bool` |  |
| `Decimal` | `decimal` |  |
| `Money` | `money` |  |

#### List<T> methods

| Method | Returns | Fails | What it does |
|---|---|---|---|
| `.add(T x)` | `void` |  | add at the end |
| `.toList(bool copy = true)` | `List<T>` |  | a copy (deep, as byVal); toList(false): the same list, shared |
| `.insert(int at, T x)` | `void` | yes | insert before position at (IndexError) |
| `.removeAt(int at)` | `void` | yes | remove the element at a position (IndexError) |
| `.removeLast()` | `T` | yes | a growable array (int:[]) only: remove the last item and give it back (IndexError when empty) - Task 45.3 |
| `.pop()` | `T` | yes | the same as removeLast() - quick typing |
| `.remove(T x)` | `bool` |  | remove the first element equal to x; false if none |
| `.clear()` | `void` |  | remove every element |
| `.noDuplicates()` | `void` |  | in its set-up block only: adding a value it has is a DuplicateError (32.14) |
| `.noNull()` | `void` |  | in its set-up block only: adding null is a NullError (32.14) |
| `.readOnly()` | `void` |  | in its set-up block only: after the block, a change is a ReadOnlyError (32.14) |
| `.len()` | `int` |  | the number of elements |
| `.contains(T x)` | `bool` |  | whether an element equals x |
| `.indexOf(T x)` | `int` |  | the first position of x, or -1 |
| `.join(string separator)` | `string` |  | List<string> only: the elements joined |
| `.copyPart(int start, int count)` | `List<T>` | yes | a copy of count items from start; a count past the end stops there; a start outside: IndexError (also on arrays - 45.5) |
| `.slice(int start, int count)` | `List<T>` | yes | the same as copyPart - quick typing |
| `.copyPartAt(int start, int end)` | `List<T>` | yes | a copy from start to end, both included; past the end stops there; start after end: reversed; a start outside: IndexError |
| `.sliceAt(int start, int end)` | `List<T>` | yes | the same as copyPartAt - quick typing |
| `.sort()` | `void` |  | sort in place (numbers, chars, text, bools) |
| `.sortBy((T, T) : int compare)` | `void` |  | sort in place by a function |
| `.filter((T) : bool keep)` | `List<T>` |  | the elements the function keeps |
| `.map((T) : U f)` | `List<U>` |  | the function applied to each element |
| `.reduce(U start, (U, T) : U f)` | `U` |  | combine every element into one value |

#### Map<K, V> methods

| Method | Returns | Fails | What it does |
|---|---|---|---|
| `.has(K key)` | `bool` |  | whether the key is there |
| `.get(K key, V default)` | `V` |  | the value, or the default when the key is missing |
| `.remove(K key)` | `bool` |  | remove the key; false if it was not there |
| `.keys()` | `Collection<K>` |  | the keys, in the order they were added - borrowed: a view of the Map, no copy (`.toList()` copies) |
| `.values()` | `Collection<V>` |  | the values, in the same order - borrowed: a view of the Map (`.toList()` copies) |
| `.len()` | `int` |  | the number of keys |
| `.clear()` | `void` |  | remove every key |
| `.noNull()` | `void` |  | in its set-up block only: m[k] = null written in the code is a compile error (32.14) |
| `.readOnly()` | `void` |  | in its set-up block only: after the block, a change is a ReadOnlyError (32.14) |

## Core types - how each type is built

Developers use the types and their type classes (`String`, `Money` ...); this is what is underneath - the structure behind each core type, its size and why it is built that way (Task 71.7, D.308). These structs are Fusion's own: the compiler and run-time use them to represent the type, a developer never edits them. Read from the C the compiler writes; sizes on x86-64.

#### Structs behind a type

**string** - `fusion_string`, 24 bytes (Task 71.1a)

One struct for every string (D.293, D.308): the size in bytes and characters kept, so nothing scans for an end; the limit and encoding a string may carry (71.1b, 71.2); `owned` says who frees the text; the text last. Never null - an empty string still has the struct. Internal: a developer uses the string, never the struct

```c
typedef struct {
    int      len;       // the text's size in bytes
    int      chars;     // how many characters
    int      maxSize;   // the limit on the text in its unit, 0 none (71.1b, 71.1d)
    uint8_t  owned;     // 1 when this string frees its text
    uint8_t  encoding;  // 0 the project's, else an Encoding value + 1 (71.2)
    uint8_t  unit;      // 0 the project's size unit, else a SizeUnit value + 1 - Characters, Bytes (71.1d)
    char*    data;      // the text itself - always last
} fusion_string;
```

**bytes** - `fusion_bytes`, 24 bytes (Task 18.3.8)

Raw bytes are the string struct above (`typedef fusion_string fusion_bytes`): the same fields, size and copying rules, any byte value allowed

**decimal** - `fusion_decimal`, 32 bytes (Task 47.8)

An exact number: a whole number in an int128 and how many of its digits are after the point - no rounding from binary fractions, every step worked in int256

```c
typedef struct {
    fusion_int128  value;  // every digit, as a whole number
    int            scale;  // how many of them are after the point
} fusion_decimal;
```

**money** - `fusion_money`, 16 bytes (Task 47.2)

An amount in cents (or the currency's smallest unit) in 64 bits, its scale, the 3-letter currency and its symbol - 16 bytes, passed by value, adding two currencies an error

```c
typedef struct {
    int64_t  value;        // the amount in the currency's smallest unit
    uint8_t  scale;        // digits after the point
    char     currency[3];  // the ISO code, ZAR
    char     symbol[4];    // what it prints with, R
} fusion_money;
```

**CharacterReplace** - `fusion_char_replace`, 48 bytes (Task 71.2d3)

A replacement pair, `'x':"y"` or `"ab":"c"` (D.303, D.304, D.315): the text to replace and the text that replaces it - any text either side; where several match, the first listed wins

```c
typedef struct {
    fusion_string  from;  // textToReplace - the text
    fusion_string  to;    // textReplacing - its replacement
} fusion_char_replace;
```

**Error** - `fusion_error`, 104 bytes (Task 26)

The error travelling up while `fusion_failed` is set: its code, message, where it happened, the trace of functions it passed, its kind (a custom error type's number) and that type's own fields

```c
typedef struct {
    int            active;   // 1 while it is raised
    int            code;     // a built-in error's number
    fusion_string  message;  // what went wrong
    fusion_string  where;    // file:line
    int            runtime;  // 1 when the run-time raised it
    fusion_string  trace;    // the functions it passed, innermost first (67.1)
    int            kind;     // 0 Error, else a custom error type's number (26.9)
    void*          extra;    // a custom error type's own fields, on the heap - or NULL
} fusion_error;
```

#### Types made from a C type

| Fusion | C | Size | Why | Task |
|---|---|---|---|---|
| `char` | `fusion_char` | 4 | `uint32_t` - any Unicode character, an emoji too; `unsigned char` (1 byte) in a project whose [strings] encoding is ascii | 18.3.2b |
| `int128` | `fusion_int128` | 16 | GCC's `__int128`, checked + - * / | 47.7 |
| `int256` | `fusion_int256` | 32 | C23's `_BitInt(256)` | 47.7 |
| `bool` | `bool` | 1 |  |  |
| `byte` | `uint8_t` | 1 | one raw byte, 0-255 | 18.3.8 |
| `short` | `short` | 2 |  | 47.1 |
| `int` | `int` | 4 |  |  |
| `long` | `long long` | 8 | 64 bits | 47.1 |
| `float` | `float` | 4 |  |  |
| `double` | `double` | 8 |  |  |

#### Collections

A List or Map variable is one pointer (8 bytes) to its block; a plain array is a C array with its length kept beside it; an array that gets a new size (a heap array, 45.10) is a List block marked `array_form`.

**List<T>** - the block `fusion_list_int_s`, 96 bytes (Task 18.5.1)

A pointer to a counted block (32.10a): `count` how many places hold it, `fusion_class` first so a List is a Collection<T> value; the elements, length and room; `changes` checked by a loop going over it; `ext` / `ops` a List of your own behind it (33.3d2). Shown for List<int> - one is made for each element type

```c
typedef struct {
    int                         count;         // how many places hold it - freed at 0 (32.10a)
    const void*                 fusion_class;  // first, laid out like an object: a List is a Collection<T> (32.6)
    int*                        data;          // the elements
    int                         len;           // how many
    int                         cap;           // room for how many
    int                         changes;       // elements added / removed - a loop going over it checks it (27.2e)
    int                         flags;         // 1 noDuplicates, 2 noNull, 4 readOnly, 8 a shallow copy
    int                         max;           // fixed(n) - the most it holds, 0 none (47.5)
    void*                       ext;           // a List of your own behind it (33.3d2)
    const fusion_list_int_ops*  ops;           // that List's core five
    int*                        held;          // what get gave - a borrowed read
    int                         heldAt;        // its place
    int                         pending;       // an element changed in place, set back by flush
    int                         pendingSlot;   // its place
    struct fusion_list_int_s*   snap;          // a copy for reading many at once
} fusion_list_int_s;
```

**Map<K, V>** - the block `fusion_map_string__int_s`, 64 bytes (Task 18.5.2)

A pointer to a counted block: the keys and values side by side, the hash slots, `changes` as a List. Shown for Map<string, int> - one is made for each key and value type

```c
typedef struct {
    int             count;         // how many places hold it - freed at 0
    const void*     fusion_class;  // as a List
    fusion_string*  keys;          // the keys, in the order added
    int*            vals;          // their values, side by side
    int             len;           // how many
    int             cap;           // room for how many
    int*            slots;         // the hash table - a key's place in keys
    int             nslots;        // its size
    int             changes;       // as a List
    int             flags;         // as a List
    int             max;           // as a List
} fusion_map_string__int_s;
```

#### Enums

An enum is an `int` (its value's number, 4 bytes); one with fields (47.3) also has a const struct for each value, worked out while compiling. A `default enum` is never null - the value marked default when none is given (D.295). The built-in ones, each added to a program that uses it:

| Enum | Values | For | Task |
|---|---|---|---|
| `default enum Encoding` | ASCII, **default UTF8**, UTF16, UTF32 | a string's encoding, byteSize, toBytes, toEncoding | 71.2 |
| `Rounding` | halfEven, halfUp, down, up, exact | round / divide of a decimal | 47.8 |
| `Dimension` | ROWS, COLUMNS, DEPTH | expand on a growable array | 45.12 |
| `Storage` | FLAT, RECT, JAGG | setStorage - how an array's dimensions are kept | 45.15 |
| `FusionType` | INT, BYTE, SHORT, LONG, INT128, INT256, FLOAT, DOUBLE, DECIMAL, MONEY, BOOL, CHAR, STRING, BYTES, LIST, MAP, STRUCT, CLASS, ENUM, ERROR | every type's kind, size, min, max, default | 47.4 |

#### Interfaces

| Interface | Asks for | Task |
|---|---|---|
| `ToString` | `string toString()` | 32.5b |
| `Cloneable` | its own `clone()` | 32.5b |
| `Default` | a value when none is given - never null | 32.5b |
| `Iterator<T>` | `hasNext()`, `next()` | 32.4 |
| `Collection<T>` | `iterator()`, `add()`, `remove()`, `length()`, `isEmpty()`, `contains()`, `addAll()`, `removeAll()`, `keepOnly()`, `clear()` | 32.4 |
| `List<T>` | the core five - `len(), get(int i), set(int i, E value), insert(int i, E value), removeAt(int i)`; Fusion adds the rest | 33.3d1 |

#### Errors

Every error is the `Error` struct above; a type below adds only its name and place in the tree (a custom one also its fields). The built-in tree:

- `Error`
  - `ArithmeticError`
    - `DivideByZeroError`
    - `OverflowError`
    - `PrecisionError`
    - `RoundingError`
  - `FormatError`
    - `NumberFormatError`
    - `PatternError`
    - `HexFormatError`
    - `TextEncodingError`
      - `EncodingError`
  - `ValueError`
    - `RangeError`
    - `UnknownValueError`
    - `ModifiedWhileLoopingError`
    - `CastError`
    - `DuplicateError`
    - `ReadOnlyError`
    - `CurrencyError`
  - `LookupError`
    - `IndexError`
    - `KeyError`
  - `FileError`
    - `FileNotFoundError`
    - `PermissionError`
    - `FileReadError`
    - `FileWriteError`
    - `FileTooLargeError`
    - `DeleteError`
  - `LimitError`
    - `StringTooLongError`
    - `ResultTooLargeError`
    - `StackOverflowError`
    - `CapacityError`
    - `LoopLimitError`
  - `ProcessError`
  - `NullError`
  - `AssertionError`
  - `CancelledError`
