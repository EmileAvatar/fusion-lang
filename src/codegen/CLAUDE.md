# src/codegen/ - checked AST -> C code

| File | What it does |
|---|---|
| `c_generator.py` | `CCodeGenerator`: walks the AST and writes C - statements, expressions, functions, structs, calls (entry point of this folder) |
| `c_memory.py` | The C runtime embedded in every program (strings, UTF-8, run-time errors, leak check) and the rules for copying/freeing strings, lists and class objects (per class: `__make`, `__retain`, `__release`, `__set` - Task 32.10b) |
| `c_equality.py` | Lowers `==` `!=` `===` `!==` per type; generates struct / array comparison helpers on demand |
| `c_threads.py` | The thread layer of the runtime (Task 42.52a): Windows' own API (declared by hand, no windows.h) or POSIX threads - `fusion_lock`, `fusion_thread_start` / `_join`, `FUSION_THREAD_MAIN`, atomics, `FUSION_TLS` for the state each thread keeps (errors, trace, stack); prepended to the runtime prelude |
| `c_go.py` | `go f(...)` (Task 42.52b): `plan_waits` puts the compiler's waits (`GoWaitStmt`) into each function with a `go` - before a value a thread was given is next used, after a loop that started threads, at the end of the block that started one, before a return and at the function's end (D.397); `GO_LIBRARY` - a function's group of threads, `fusion_go_wait` (failures thrown there, several as one Error - D.396), `fusion_go_quiet` on an error leaving; `GoCodegenMixin` - the values copied into a block the thread owns, its starter. Services (42.52c): `prepare_services` gives each its C type (`ServiceType` - a pointer to a block: lock, handles, value), a statement on one takes its lock (given back on the failure path too), a read on its own `fusion_service_get` |
| `c_strings.py` | C for the versatile string functions (Task 18.3.6), appended to the runtime prelude |
| `c_wide.py` | C for `int128` / `int256` (Task 47.7): __int128 and _BitInt(256) (GCC 14+: an older GCC stops at one `#error` line, which main.py shows alone - HP.1) - checked + - * / % and minus, wrapping, text (a buffer, nothing allocated), reading from text, checked narrowing; `widest_whole` - the kind whole-number arithmetic is done in |
| `c_decimal.py` | C for `decimal` (Task 47.8): an int128 and its scale - exact + - *, a division rounded once, round / divide by the five modes, every step in int256; text through a buffer, reading from text |
| `c_money.py` | C for `money` (Task 47.2): the 16-byte struct - checked + - * and comparing, the currency rules (CurrencyError), the fields, text with the symbol |
| `c_ranges.py` | C for ranges over decimals and money (Task 47.6): the loop counts n and works each value out as start + n * step (no drift); the last count worked out once - exact for decimal and money, a step of 0 or too fine a RangeError |
| `c_bytes.py` | C for raw bytes (Task 18.3.8): `byte` / `bytes`, appended to the runtime prelude |
| `c_collections.py` | C for `List<T>` and `Map<K, V>` (Tasks 18.5.1-2): one type and its functions per element / key-value type, made on demand; lvalues through elements and map values. Since 32.10a a List / Map is a pointer to a counted block: `_retain` shares, `_clone` copies deeply, `_free` lets go and frees at 0. A List block may hold a List of your own (33.3d2): `_ext` makes it, its core five through an `_ops` table (`list_ext_code`), `_hold` / `_flush` / `_view` / `_data` / `_len` for reads and in-place changes. A List of a function type (an event's handlers, 68.4): its element the function typedef, written with the List types (`early_function_typedefs`) |
| `c_enums.py` | C for enums (Task 25): an int typedef per enum, its name / fromString helpers, values(), enum values |
| `c_errors.py` | C for errors (Task 26): the runtime (`fusion_raise`, `fusion_take_error`), which functions can fail, a check after each call that can fail, failure blocks that free and pass the error on, captures |
| `c_files.py` | C for files (Task 18.5.5): read / write / append text and bytes, fileExists, deleteFile; UTF-8 paths on Windows |
| `c_runtime.py` | Lowers built-ins: `print`, `len`, `format` and string interpolation into `printf` / string building |
| `c_struct_text.py` | A whole struct as text (Tasks 32.8, 32.13): `"{e}"` as `name : value,...`, and `x.toCSV()` on a struct, array or List of structs - small helpers per struct, made on demand |
| `c_types.py` | Maps Fusion types to C types; function-pointer typedefs; wrappers for returned arrays |
| `c_names.py` | Fusion names -> C names: functions / structs get `fu_` (`add` -> `fu_add`), clashing locals too (`auto` -> `fu_auto`), fields only for C keywords; hidden array-length names |
| `__init__.py` | Exports `CCodeGenerator` |
