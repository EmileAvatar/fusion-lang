# Fusion - Feature Tree

What Fusion has, and what it still needs, at a glance. Kept simple - one line per feature.
Detail: `Decisions.md` (every feature line and decision), `files/FEATURES.md` (tasks and status),
`files/SYNTAX_REFERENCE.md` (examples of what works).

Updated: 2026-12-30

Tags: **[partial]** some of it built - **[planned]** decided, scheduled as a task - **[design]** described,
not settled - **[postponed]** waits for something else

## Implemented

```
Core
   - Compiler                 Fusion -> C -> native .exe via GCC (compiler in Python)
   - Settings per project     settings.toml / .yaml / .json / .ini; features become settings with safe defaults
   - Safety modes             [safety] mode = safe / strict / unsafe
   - Self-host test run       lexer, parser, checker, C generator written in Fusion - it builds itself, twice to the same C (35.2)
   - Never trust code         a library is checked by what its signature promises

Syntax
   - Block styles             indentation, braces, or End if - one meaning
   - Functions                void function main(); one-line body after ':'; default params; named args
   - Any number of values     int... numbers - values one by one, an array or a List; a List inside
   - Lambdas                  function values; func(int x) : x * 2
   - Control flow             if / while / for / for i in range(a, b, step); numbers as conditions
   - Ranges                   for i in 1...10 (both ends); 0...13 step 5, 10...0 step -2; case 0...9 in a match
   - Decimal / money ranges   0.0...1.0 step 0.1 - start + n * step, no drift; decimal and money exact; case 0.0...0.49
                              on a double; behind [ranges] decimals
   - Scripts                  python main.py run tidy.fusion - statements at the top, args, #!; built once, kept;
                              Fusion.Settings { } first in a file; settings.toml (none written)
   - Settings in the code     Fusion.Settings.maxIterations - fixed when built, read only (61.4)
   - Loop labels              outer: for ...; break outer / continue outer
   - Loop checks              a with part after the body: check 20 (a hook), check not ok() / check >= N (ends the
                              loop); loopCounter (nested [0] the outermost); exit loop outer; [safety] maxIterations - a LoopLimitError
   - Conditional              (cond) ? a : b
   - Compound assignment      c += 5, -= *= /= %= **=; i++ / i-- statements only (66.1, 66.2)
   - ** power                 2 ** 10; right to left, above unary minus; whole numbers checked (66.3)
   - loop                     no condition; needs a way out; [safety] loopLimit when no sure end (61.2)
   - do-while                 do ... while cond - the body runs at least once (61.3)
   - assert                   constants checked while compiling; else while running, out of a release build (62.2)
   - comptime                 consts worked out while compiling, int[BUFFER] (62.1); own functions after
                              self-hosting (D.239); making types or code rejected (D.240)
   - match                    match, fall match, match as a value, _ for unused fields
   - switch / default / elif  switch another word for match; default the rest; elif is else if (66.4)
   - Match guards             case x if x < 0, case 1...9 if bonus (66.5)
   - let / var                type from the value; let set once
   - Operators                = == != === !== <>; and / or / not; hex / binary / octal numbers
   - Method form              name.toUpper() is String.toUpper(name); works for your own functions
   - len / length             with or without brackets
   - Form B set-up blocks     a block right after a value, on any variable, field or static
   - Type tests               if s is string; typeOf(x)
   - unchecked { }            whole-number math wraps on purpose
   - Comments                 // and /* */
   - Line continuation        a line break inside ( ) or [ ]
   - ASCII identifiers        Trojan Source / look-alike letters rejected
   - Case sensitivity         [source] caseSensitive; names differing only by case an error when off
   - Shadowing                [source] shadowing - off: a name used further out an error; on: the nearest, ::name, this.name
   - Reserved words           keywords + words kept for future features, with a clear error

Types
   - Numbers                  int, long, short, int128, int256, decimal, float, double, bool, char, byte - overflow checked, overflowWrap setting
   - Number notations         6.67e-11, 0xFFFF_FFFF_FFFF, 19.99m, 0.155dec, Double.MAX / NAN
   - fixed(n)                 fixed(10) string, fixed(14) List<T>, fixed(3) Map - at most n, a CapacityError
   - Money                    money (16 bytes: value, scale, currency, symbol) and the Currency module - every ISO 4217 currency
   - int as float             only when it fits exactly, else an error
   - Conversions              toInt, toFloat, toString, toByte, parseInt
   - Enums                    plain and with data (tagged unions); values(), fromString(); written Status.OK, case OK in a match
   - default enum             never null - one value marked default: default enum Speed { SLOW, default NORMAL }
   - Extending an enum        enum Shade extends Color { DARK }; ownValues(); sealed enum - can't be extended
   - Enums as value structs   fields (EARTH.mass), ids (200, OK), constructor, methods, toString, fromValue - static, never on the heap
   - FusionType               every type described: FusionType.INT.max, .size, .kind, .canBeNull
   - Generics                 functions, structs, classes; conditions (extends / : / Number / int / implements);
                              T... items - of one type, or a pack show(1, "two", car);
                              types from the left - Garage<Car> g = Garage(); a parent / interfaces (Box<T>, Collection<T>); statics per copy;
                              default type arguments - class StateMachine<S = string, E = string> (72.8f)

Strings
   - Strings as values        freed automatically; changed in place s[i] = c
   - Interpolation            "{x}", {@N}, template string
   - Unicode                  characters vs bytes; bytes type for raw data
   - String library           search, extract, change, pad, number bases, format
   - const string             an unchangeable string
   - A string's own limit     name.maxLength in characters - in its set-up block or later; 8KB / 64MB sizes
   - Characters or bytes      unit = SizeUnit.Bytes for a strict size; maxChars / maxBytes show both; [strings] sizeUnit
   - Limits where text is held  a class field (each object's), a module variable, a parameter's signature
   - A string's own encoding  name.encoding = Encoding.ASCII - text it can't hold an EncodingError
   - Bytes in an encoding     'é'.byteSize(Encoding.UTF8) 2; toBytes(Encoding.UTF16), toText
   - Whole characters only    name.leftBytes(8), name.charsThatFit(8) - never half a character
   - A converter              s.toEncoding(Encoding.ASCII, 'ë':'e', 'æ':"ae") - CharacterReplace pairs; asciiOnly takes them
   - Replacement pairs, any text [built]  "--":"-", the first listed wins; CharacterReplace... pairs (D.315, 71.2d3)
   - Checking an encoding     s.fitsIn(Encoding.ASCII), data.isText(Encoding.UTF16) - true or false
   - Either quotes            'some text' as "some text"; one character a char, 'x' a string where one is expected

Collections
   - Arrays                   fixed size, bounds always checked; acts as an Array object (a.length)
   - One-slot array           int[1] best - read as its slot (best + 1); a write names best[0]
   - Multi-dimension arrays   up to 3D; views cube[1]; foreach; walk orders; jagged rows
   - List<T>, Map<K, V>       never null, counted references; byVal copies, byRef shares
   - foreach                  over arrays, Lists, Maps, your own Collection<T> class
   - Collection<T>            classes, Lists, Maps and arrays (removing blocked on an array)
   - Collection options       noDuplicates, noNull, readOnly
   - toList, toCSV            on arrays, Lists, structs

Functions & errors
   - Error returns            T, Error function - error as last value
   - Exceptions               try / catch / finally / throw; custom error types; built-in error tree
   - readonly parameters      never changed, deeply, checked through calls
   - readonly results         readonly Engine function getEngine()
   - Built-ins                96 functions, 16 List and 7 Map methods (files/Builtins.md)
   - Files, args, console     read/write files, program arguments, input, exit, run
   - Folders                  listFiles(folder) - a folder's files, sorted, on Windows, Linux, macOS and others (35.15, D.404)
   - Recursion guard          endless recursion is a catchable StackOverflowError
   - Wrapping on purpose      wrapAdd / wrapSub / wrapMul

Null safety
   - Values never null        strings, arrays, Lists, Maps, structs never null
   - NullError                an unchecked null is catchable
   - Null guard               ?. , ?.null, ??, case null
   - Made-before-used check   a surely-null object passed is a compile error

Structs
   - Structs                  value types, copied, may hold Lists / Maps / strings / objects
   - Methods on structs       behind [structs] functions
   - Struct inheritance       implements / extends / includes
   - Struct as text           "{e}" -> name : "Jeff",age : 30

Classes
   - Classes                  objects by reference, counted, freed at last holder
   - Constructors             several; this(...); new optional
   - Statics                  three set-up forms, run before main
   - Class constants          const = static const; Ship.MAX_CREW, ship.MAX_CREW; folded while compiling
   - Properties               { get; private set; }, bodies with value, computed, indexed, static, abstract; both forms
   - Events                   event (Button) : void clicked; += / -= handlers; only the class fires it
   - Visibility               private / internal / public / protected; namespace A.B; private on a top-level type (57.2)
   - Interfaces               several, building on others, as a type, is, casts, default methods
   - Inheritance              one parent, override, sealed, abstract, super; virtual reserved, with a message
   - Default / ToString       implements Default (never null), implements ToString
   - Copying rules            nocopy / noshare fields, Cloneable
   - Leak warning             a warning for each circle of classes that could leak
   - Builder blocks           page { title("x") } - the object's names without its name; with obj { }; nested (72.2)
   - Builders that check        class X implements Built - validate() run as each builder block ends, a failure thrown (72.10); problems() - every one at once (72.16c)
   - Values in a DSL          the type checked by the compiler, the value by the developer's own setters; exact long id
                              takes only its own type (72.12)
   - Units of measure         double<Units.Distance<m>> b = 12.5<m> - the unit explicit, another kind an error; toy kinds; d / t a Speed (km/h), an Area (m2); temperatures a point and its change (72.11)

Modules
   - import                   a folder = a module; module variables and constants
   - --interface              shows the public interface of imported modules (a namespace too)
   - Namespaces               a folder of modules: SQL/Database/ - import SQL as Q, full names SQL.Database.x
   - Import some names        import geometry { square, circle as c }; from geometry import square; blocks (63)
   - Structured modules       in a namespace: classes, structs, interfaces, static functions and variables
   - [libraries]              external libraries in settings.toml; import "C:/vendor".SQL.Database
   - Fusion's own             the namespace Fusion reserved; Fusion.Core always there, Fusion.Currency
   - Notations, import dsl    notation (or sugar) {percent}% over {over} : Discount(...); import dsl com.org.Name (72.3)
   - Notation variations      in Journal / in arguments; {amount: money}, [memo {n}], (then {s})..., {block}, {x...}, '::' (72.15)
   - Notation errors          a wrong type in a hole named by the notation and hole, "it became: ..." (72.16a)
   - --expand                 each notation and builder block used, and the Fusion it became (72.16b)
   - A deprecated notation    @deprecated("use ...") above it - a warning at each use, never in its own module (72.16d)
   - Tests for a DSL          --expand --expect expected.txt; // expect error: text - nothing built (72.16e)
   - Lists by commas          route "A", "B" - stops before an item that doesn't fit (72.16g)
   - State machines, tables   import dsl Fusion.StateMachine / Fusion.Rules: machine ... { state ... { on "x" go "Y" } }, table ... { when ... give ... }; hit = Hit.Unique / Collect, decideAll; StateMachine<DoorState, DoorEvent> - short names in the block (72.8)
   - Versions                 package.toml or module Tax version "1.4.2"; Tax.Version.getVersion(); [libraries] Tax = { folder, version } (72.13)

Memory
   - OWNERSHIP                scope + counting; returned local moved
   - Moves and borrows        Car b = a moves; borrows never stored; [memory] ownership strict / relaxed
   - const objects            deep - no field or changing method
   - Shared this              one object in several collections, freed when the last lets go
   - Leak check               every example and test

Settings
   - Built                    [build] waitAtExit, --headless; [indentation]; [stdlib] layer std / alloc / core;
                              [strings] maxLength, encoding; [structs] limits; [backend] target = "c";
                              [generics] enabled, sharedStatics; [ranges] strictStep, decimals, stepRequired,
                              defaultStep, rangeMaxStep

Tooling
   - Syntax highlighting      VS Code and Sublime Text - one grammar from the lexer's keywords (Task 36.0)
   - Colour themes            Fusion Dark / Light and colour-blind safe ones, one colours file (36.8)
```

## Partly implemented

```
   - Agnostic language        safety + memory settings built; concurrency + backend choice not yet
   - Memory safety            ownership built; some readonly / library parts left
   - ... operator             string... args, int... numbers, T..., ranges 1...10 built; spread [...a] to do
   - Casts                    (Shape)aCircle built; some number casts left
   - Arrays in three forms    plain, fixed, growable - RECT storage later
   - Large arrays             stack limits built; buffers (RING etc.) after self-hosting
   - The stack's size         [build] stackSize - the main thread's stack, the same on every system (35.16a)
   - Large values boxed       [memory] boxLargerThan - an enum value over 128 bytes on the heap, every value small (35.16c)
   - readonly at the call     built; library rows wait for Task 39
   - Parameters by the signature [planned]   strict takes, relaxed borrows; byRef / readonly / byVal in the signature too (D.393, 38.14)
```

## Still to be implemented

```
Core goals
   - Self-hosting [partial]          the Fusion-written compiler compiles itself on list A (35.2); the whole language next (35.1); Python kept as a backup (D.401)
   - Million requests [design]       no data races, no deadlocks, small footprint (Task 42)
   - Rename [planned]                before 1.0 (CoreFusion / FusionCore / MaiaFusion)

Concurrency (Task 42) - a prototype built (42.52)
   - service keyword [partial]       one owner, one writer, readers in parallel - service int / long, a class's object and service parameters built (42.52c, 42.52d1)
   - async / await [design]          a service on one variable; await waits there; a 10min default timeout, warned (D.326)
   - Temporary + group services [partial]   made by the compiler when threads share resources - a plain object promoted for the time built (42.52d2)
   - Service interface [planned]     BasicService, SharedService, FileService, DatabaseService, HotPathService
   - send / sync checks [planned]    at the thread boundary
   - hotpath [planned]               hotpath functions and services
   - How a service runs [partial]    plain variable / atomics / mailbox with workers - a lock or atomics built (42.52e)
   - Calls + timeouts [planned]      wait in order, async, completed / failed / timed out / cancelled
   - service(x).run { } [built]      several steps as one (42.52d1)
   - Service settings [planned]      Mailbox, Timeout, Scheduler, Priority, ThreadPool ...
   - Thread hierarchy [planned]      IDs, parents, who gets a resource
   - Trap checks [planned]           warnings by default, errors when set
   - Resources as services [planned] files, sockets, databases; final clean-up
   - Transactions [design]           commit / rollback interface
   - Channels [design]               mailbox, named, interrupt, outbound
   - Thread kinds [design]           worker, writer, reader, watcher, scheduler ...
   - Sleep / wake [design]           parent wakes worker via its channel
   - Interrupts [design]             from the OS, passed down; handlers per service
   - Locks [design]                  off by default, only in unsafe
   - Split resources [design]        a database split by table, one writer each
   - go f(x) [built]                 a thread runs the call; the compiler places the wait; a thread's error at the wait (42.52b)
   - A parent's error [built]        stops its threads safely - a CancelledError at their next loop pass (42.52g)
   - async / await [design]
   - Machine-fit defaults [design]   default settings and timeouts per resource
   - Service gaps [designed]         a failed run put back, request states, no waiting on itself, tiers (42.45)
   - Cluster threads [postponed]     over several servers

Syntax
   - Duration literals [planned]     500ms, 5s, 2min
   - Resources closed [planned]      autoClose; using f = openFile(...) { } finally { }; defer (43.10)
   - strictTypes, maxChainOnLine [built]  let / var off; a warning for long chains on one line (70.7, 70.8)
   - chain lines [built]  a line starting with . or ?. continues the one before (D.271)
   - if as a value [design]
   - Guards in a match value [design]  x if x < 0 : "neg"
   - Extension methods, overloading [design]
   - Copy with changes, tuples [design]   a with { x = 5 }
   - Evaluation order [design]       operands in written order
   - @annotations [built]            @deprecated("why") a warning at each use, @todo("what") (69.1, D.280)
   - #Region, doc comments [built]   /** */ with @param / @return, --docs; #Region any case (69.2, D.281, D.282)
   - Comment levels [built]          --docs and --todo sort them (69.3, D.284); ''' a text block, not a comment (D.283)
   - --settings / --diff [built]     every setting in force and where from; only those changed (31.7, D.322)
   - Coding hints [planned]          an editor suggests simpler structure - fusionlib.IDE (SYN.051)
   - Symbol roles [built]            every symbol's roles in one table, a new role approved first (SYN.052, 53.3)
   - Semicolons, other languages' syntax [design]
   - Minimum name length [built]     in strict mode ([source] minNameLength)
   - Null checks forced [built]      in strict mode: `.` on a maybe-null object unchecked an error (70.5)
   - Closures, nested named lambdas [postponed]
   - ' comments (VB) [postponed]

Types
   - Operator overloading [design]   a setting, off
   - Flag enums [design]             Read | Write
   - Autoboxing [design]             (42).toString()
   - bit type [design]
   - Built-in methods through internal interfaces [design]
   - Units of measure [planned]      double<m>, 100.0<m>, 12000.00<ZAR> - units as enums extended (Distances, Times, Sizes),
                                     a value with its unit a struct, checked while compiling (72.11, D.333)

Strings
   - Raw / multi-line strings, {value:pattern} [design]
   - String pooling, secure strings, StringBuilder [postponed]
   - Full expressions in {...}, Unicode case / normalization, Base64 / JSON escaping, regex [postponed]
   - Paged / memory-mapped strings [postponed]
   - [strings] assignment         string b = a copies (default) or moves - for restricted memory / strict ownership [built]

Collections
   - Set<T>, slices numbers[0...1], Map literals [design]
   - Collections module [planned]    RingBuffer first
   - List capacity, growth buffer, kept sort order [planned]
   - Map add(otherMap), custom hashing [planned]

Functions & errors
   - Multiple return values [planned]   up to 3 + the Error ([functions] maxLooseReturns); an open struct in the signature
   - ? after a call [built]          f()? marks where an error leaves; T v, Error e = f() ? default ([errors] fallback, off)
   - await all [design]
   - extern "C" [design]             call a C function by declaring it
   - Stack traces [built]            err.trace - every error carries one, repeats folded ([errors] stackTraces, maxTraceLines)
   - More error types [postponed]    Network, Timeout, Parse, ... with each feature
   - Design by contract [planned]    requires / ensures / invariant - debug builds only, like assert (L5.11)
   - Recursion in one frame [design] the new value replaces the old in one stack frame; a guard check - never stuck;
                                     at most recursionBytes rounds (1 = 255), stretching to fit; later split over threads (L17)
   - Prove or check [design]         proven checks cost nothing, the rest at run time; a progress monitor; a flight
                                     recorder of the last values in debug builds; --checks (L18)
   - Nesting by byte size [design]   [source] nestingBytes (1 = 255) / maxNesting - never a hard limit; flat chains no depth (HP.10)

Classes
   - Builder pattern [postponed]
   - Form D (anonymous class) [postponed]

Modules & libraries
   - Shared libraries .dll / .so [postponed]
   - Library trust / sandbox [design]
   - A library's settings manifest [design]   what it changes from the defaults and why; a warning on import (D.391)
   - Other code: DLLs, assembly, outside compilers [design]
   - Type aliases for function types [design]   type Callback = ... (MOD.007)
   - Data formats module [design]    JSON, XML, TOML, YAML, INI, MD
   - HIDL library [design]           hardware testing, Maia-style
   - Language modules [design]       import Lang.Python.Fusion
   - One module, one library [postponed]  Fusion.IO.dll - needs extern
   - Script libraries [design]       Lua / JS / Fusion scripts through interfaces

Memory
   - shared [postponed]              read-only except to its holder
   - GC / MANUAL strategies, Shared<T> / Weak<T> [design]
   - unsafe blocks, free [design]
   - copy(x) / copyDeep(x) [built]  deep by default; [memory] copy = "shallow" shares what is inside (70.1)
   - Arenas / regions, memory-mapped resources [design]
   - FSMA [research]                 the heap as Data Stacks with a purpose; FULL / STATIC / REGISTER-ONLY (R11)
   - One record, many layouts [research]   a struct's fields as rows in one allocation (SoA), AoS, AoSoA - by index or SIMD along a row (R11.19)
   - OOP, ECS and DOD [research]     all three ways; ECS as a library first - builder blocks, notations (R19)

Settings & tooling
   - Core modules [planned]          Time, Data formats, Currency (Task 43)
   - Language server [planned]       errors as you type, go to definition (Task 36.5); a .fusion file icon
   - LLVM backend, IR layer [planned]   (Task 40); HIDL for hardware (Task 41)
   - Precepts, domain profiles [planned]   settings files (toml / json) - C, Java, Python ...; financial, embedded (Task 54)
   - DSLs [design]                   six levels; checked text, a grammar, [dsl] allowed still to come (Task 72, D.328-D.332)
   - Requirements toolchain [idea]   a tool, not the language - fusionlib.IDE / DocWiki (D.324)
   - Errors for tools / AI [built]      file:line:col: error: ..., fix: hints; --errors json
   - blockStyles, build mode, lineEnding [design]
   - [project] name, version, main [built]  the exe's name; --version; python main.py alone builds main (70.3)
   - [build], [backend] platform [design]
   - [threads] enabled [design]
   - Strict-mode extras [design]
   - Build kinds [design]            JIT, library, WebAssembly
   - fusionlib modules [design]      file formats, images, math, networking, graphics, audio
   - Tools [design]                  formatter, debugger protocol, hot reload, bytecode VM
   - Dev Admin [partial]             watches a build and its program - tabs, CPU and memory, a memory trail; off unless asked for; a backend for any dashboard (D.407, spec 171) - built for Fusion's own development (35.18), for every developer in Task 75
   - [preCommands] STOP [design]     a program answers a stop only when its developer turns it on (D.406)
   - Run examples on the site [idea] a Run button on each example, in a sandbox - no local files (L15.5, after self-hosting)
   - IDE module [design]
   - config.fusion writes settings [postponed]
   - One console tool build / run / test [postponed]
   - Packages and toolchains [research]   source by default, a lock file with hashes, a package's permissions checked, swappable parts (R22)
   - GUI framework [research]        HTML / CSS by default, builder blocks as an option, services for the slow work (R23)
   - HIDL instruction sets [research]   registers, encodings, each instruction's meaning - code for any future device (41.14, R20.7)
   - Precepts [postponed]            ready-made settings so a project behaves like C, Java, Python
```

## Rejected (decided against)

```
   - I prefix on interfaces; a "mutable" string switch; T? nullable types
   - Turning off array bounds checks; changing a collection while looping over it
   - type() arrays (use const / fixed); a struct implementing an interface
   - Fetching prices / exchange rates from an external API
```
