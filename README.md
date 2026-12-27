[< OpenQuestions](OpenQuestions.md) | [Main](Main.md) | [Spec](files/spec/index.md) <!-- nav -->

# Fusion Programming Language 🏗️

Fusion builds on the work of many people - papers, articles, videos, languages and tools: see
[Credits](Credits.md). Licensed under the Apache License 2.0 ([LICENSE](LICENSE), [NOTICE](NOTICE)).

**Contents**

- [1. Introduction](#1-introduction)
- [2. Features](#2-features)
- [3. Status and installation](#3-status-and-installation)
- [4. Program structure and code](#4-program-structure-and-code)
- [5. Contributing and legal](#5-contributing-and-legal)

---

## 1. Introduction

Fusion is a configurable programming language and compiler platform. 

Instead of choosing a language and accepting its trade-offs, Fusion lets you assemble the language your project needs.

The Fusion compiler compiles Fusion source code to C, then uses GCC to produce native executables. Planned: a
self-hosting compiler (written in Fusion), then more backends - LLVM IR, a bytecode VM, an interpreter.

### Code as Infrastructure

Traditional development forces you to choose a programming language first, then work around its strengths and
weaknesses.

Fusion flips this model. Instead of selecting *a language*, the goal is to let you select **capabilities**: safety
guarantees, performance constraints, memory management model, concurrency model, execution backend, and diagnostics
level. The compiler is meant to configure itself to match what you declare - similar to how Infrastructure-as-Code
tools like Terraform or AWS CDK work, but applied to programming languages.

### Why Fusion Exists

Most languages force trade-offs:

- C: fast, unsafe
- Python: safe, slow
- Java: portable, heavy
- Rust: safe, complex
- Go: simple, restrictive
- Zig: explicit and fast, but memory safety is left to you
- Goose: very fast memory, but awkward for long-lived, shared data
- Mojo: Python's syntax with C's speed, but made for AI work
- Gleam: safe and friendly, but tied to the Erlang VM and JavaScript
- Lobster: Python-like and statically managed, but leaning to games and graphics

Fusion's goal is to remove that forced choice - reconfigure Fusion instead of switching languages when requirements
change. Fusion doesn't compete with C, Python, Rust, or Go. **It competes with the idea that you must choose only one.**

What Fusion takes from each:

| Language | What Fusion takes |
|---|---|
| C | Native speed and reach - Fusion compiles to plain C; fixed-size types; C libraries (planned) |
| Python | Readable code - indentation as one block style, no semicolons, a script you just run |
| Java / C# | Classes, interfaces, generics; `internal` for a namespace; one familiar shape for objects |
| VB.NET | `End if` / `End function` as a block style; `switch` as a familiar alias (planned); project references for libraries |
| Rust | One owner, moving and borrowing checked by the compiler - with a `relaxed` setting when that is too strict |
| Go | Simplicity, `go worker()` to start a thread - with services instead of hand-written locks |
| Zig | Explicit cost, no hidden runtime; work done while compiling (constants, `assert`); allocators as a model for FSMA |
| Goose | Data stacks in the heap - freed a whole region at once (FSMA); compiling through C |
| Erlang / Gleam | Isolated workers that share nothing - the model behind services |
| Mojo / Lobster | Python-like code with compiled speed and memory managed while compiling |

---

## 2. Features

### Feature 1 - Code as Infrastructure

A project describes the language it wants in one settings file, `settings.toml`, next to its source. Every
setting has a safe default, so a project writes down only what it changes:

```toml
# settings.toml - only what this project changes; everything else keeps its default
[safety]
mode = "strict"            # every warning an error
loopLimit = 100000         # a loop with no sure end stops with a clear error

[memory]
ownership = "strict"       # one owner, moves and borrows checked by the compiler

[build]
mode = "release"           # leave the debugging checks (assert) out of the finished program
```

- **One language, many shapes** - the same source is checked more strictly, built for safety or for speed, or
  managed differently, by changing a setting instead of rewriting the code
- **Features become settings** - each feature is designed so a project can switch it where that makes sense:
  how numbers overflow, whether strings may hold any Unicode, how strict null handling is, which block styles a
  team allows
- **Settings in the code** - a script or a small program can carry its settings itself, in a
  `Fusion.Settings { ... }` block at the top of the file, and read them back as constants
  (`Fusion.Settings.safety.mode`), fixed into the program when it is built
- **Reviewed like infrastructure** - the settings file is short and plain text, so a change to how a project is
  built shows up in a code review like any other change
- **Precepts** (planned) - a ready-made set of settings so a project behaves like C, Java, Python or Rust from day
  one

Every setting, its values and its default: [files/spec/001-TomlSettings.md](files/spec/001-TomlSettings.md).

### Feature 2 - Syntax Without Lock-In

Fusion separates **how code is written** from **how it is compiled and executed**. All three syntax styles below
compile to the same AST:

- Indentation-based (Python-like)
- Brace-based (C / Java-like)
- Keyword-based (VB-style: `End if`, `End function`)

The same function, three ways - one meaning:

```fusion
// 1. Indentation                  // 2. Braces                          // 3. End keywords
int function bigger(int a, int b)  int function bigger(int a, int b) {   int function bigger(int a, int b)
    if a > b                           if a > b {                            if a > b
        return a                           return a                              return a
    return b                           }                                     End if
                                       return b                              return b
                                   }                                     End function
```

Syntax is a preference, not a limitation.

### Feature 3 - One Owner, One Writer

Fusion aims to be memory-safe and free of data races by construction, **without a garbage collector** by default.
Memory is handled by a few simple rules the compiler checks for you:

- **One owner** - every value has exactly one owner, and it is freed when its owner goes away: never too early,
  never forgotten, no `free` to write
- **Moving** - assigning a value hands it over; the old name can't be used until it gets a new value, so two
  names never fight over one value
- **Borrowing** - passing a value to a function lends it for the call; it is back afterwards. A function that
  keeps what it is given takes it instead, and the compiler sees which
- **Copies when you ask** - `byVal` makes an independent copy; nothing is copied behind your back
- **readonly and const** - a parameter or value marked so can't be changed - the compiler checks every path
- **One writer** - a value several threads use gets exactly one writer, a *service* (Feature 5)

```fusion
class Car
    public string color
    constructor(string color)
        this.color = color

void function main()
    Car a = Car("red")
    Car b = a                     // b owns the car now
    // print(a.color) here: 'a' was moved to 'b' - use byVal a for a copy
    a = Car("blue")               // a new value brings a back
    Car c = byVal b               // a copy: two cars
    c.color = "green"
    print("{a.color} {b.color} {c.color}")   // blue red green
```

The mistakes these rules prevent - using freed memory, freeing twice, leaking - are the cause of most security holes
in C and C++ programs. In Fusion using freed memory and freeing twice are compile errors, not crashes; a circle of
objects that could leak is warned about, until weak references (`Weak<T>`, planned) let it be broken. A project that needs looser rules can choose
`[memory] ownership = "relaxed"`. The rules and their truth tables: [files/Ownership.md](files/Ownership.md).

### Feature 4 - FSMA: the Fusion Structured Memory Architecture

Most languages keep their objects in one big heap: each object allocated and freed on its own, by hand (C) or by a
garbage collector (Java, Python). FSMA organises the heap instead:

- **Data Stacks** - the heap is a container of stacks, each with a purpose; the compiler creates them, fills them and
  releases them
- **Fast** - a new value is placed at the end of its stack; when its scope ends, the whole region is released in one
  step, without looking at each object
- **Ownership stays first** - FSMA decides *where* a value lives; *who* owns it is still decided by Feature 3
- **Shaped by the data** - kinds of stack for different jobs: single values, mixed values, strings, names, and
  special ones for data that doesn't fit a plain stack (graphs, hash tables)
- **Sized to the machine** - memory profiles from a full computer down to small devices with only registers
  (with HIDL, the hardware side of Fusion)

FSMA is in research - it builds on ideas proven in other languages (Goose's data stacks, Zig's allocators, Rust's
arenas, Erlang's per-process heaps). The design and its rules: [files/Research/Memory/FSMA/FSMA.md](files/Research/Memory/FSMA/FSMA.md).

![FSMA v4 - the Fusion Structured Memory Architecture](files/Research/Memory/FSMA/images/fusion_structured_memory_architecture_v4.svg)

**What the picture shows** (a design in research - the names and details may still change):

- **Left, top - the call stack:** the functions running right now - `main()`, then each function it calls. Each
  function marks where its memory starts; when it returns, everything it used is released in one step. When `main()`
  ends, every bit of memory the program used is given back
- **Left, middle - the rules:** a value may only point to memory that lives at least as long as itself, so nothing
  can point at memory that is already gone. A value that must live longer is moved up to a longer-lived stack
- **Left, bottom - escape hatches, opt-in only:** `@manual` memory (allocate and free it yourself) and `@gc` memory
  (a garbage collector, for tangled webs of objects). Neither is used unless a project asks for it
- **Right - the heap as twelve kinds of Data Stack** (most of the picture), in three tiers. Each kind is storage
  shaped for one job, chosen by the developer or worked out by the compiler:
  - **Tier 1, the everyday ones:** one type of value side by side (Single), several types together (Mixed),
    sizes known only while running (General), shared names and strings (Name Pool), tables of rows and columns (Grid)
  - **Tier 2, values over time:** values with a lifetime or a history (Temporal, Versioned), values shared between
    services (Shared), data flowing through (Stream)
  - **Tier 3, special jobs:** fast look-ups (Indexed), all-or-nothing changes (Transactional), positions in space
    and compressed data (Spatial, Compressed)
- **The colour key (top right):** what the developer declares by hand (MANUAL) and what the compiler works out by
  itself (AUTO / INFERRED)

### Feature 5 - Services: Shared State Without Locks

**The problem.** Modern machines have many cores, and a server may handle thousands of requests at once. When two
threads change the same value, the usual tools cause trouble:

- **Race conditions** - two threads read a balance of 1000 at the same time, both withdraw 800, and both succeed.
  The result depends on timing, so the bug hides in testing and appears in production.
- **Locks** - the classic fix: every caller must remember to lock the value before touching it and unlock it
  afterwards. Forget once and the race is back; hold it too long and every other thread waits.
- **Deadlocks** - thread A holds lock 1 and waits for lock 2; thread B holds lock 2 and waits for lock 1. Both wait
  forever and the program freezes.

The outdated part is the thinking behind it: **every caller guards the shared data by hand**. The safety of the whole
program then depends on every line written by every developer, and the compiler cannot check it.

**Fusion's answer: the `service`.** Shared state is declared as a service. The service owns the data and is its only
writer; threads send it requests instead of touching the data themselves. Each request is one indivisible step, and
the compiler decides how it runs - a plain variable when only one thread uses it, CPU atomic instructions for a simple
value, or a queue served by a worker thread for anything larger.

```fusion
class Account
    public int balance = 1000

// The check and the change are one step: no other thread can
// slip in between them, so two withdrawals can't both pass.
void function withdraw(service Account account, int amount)
    service(account).run
        if account.balance >= amount
            account.balance -= amount

void function count(service int requests)
    requests += 1                         // a simple value: one atomic step, no lock

void function main()
    service Account account = Account()   // shared state: one owner, one writer
    service int requests = 0

    go withdraw(account, 800)             // two threads withdraw at the same time
    go withdraw(account, 800)
    go count(requests)
    go count(requests)

    print("balance: {account.balance}")   // waits for the threads given account: 200, never -600
    print("requests: {requests}")         // 2
```

**Why this solves it:**

- **No data races** - only the service changes its data, one request at a time, so two threads can never
  interleave inside a change; a check and the change it guards go in one `run` block, as in `withdraw` - sent as two
  separate requests, another thread could still slip in between them
- **No hand-written locks** - the developer says *what* is shared; the compiler picks *how* to protect it, and
  nothing is left to remember
- **No deadlocks by design** - a caller never holds a lock while waiting for another; what is left (a service waiting
  on itself, a cycle between services) is caught by rules and becomes a clear error instead of a silent freeze, and a
  timeout turns a long wait into an error that can be handled
- **No cost when not needed** - a service used by one thread compiles to a plain variable
- **Scales with the cores** - readers run in parallel, and many services work independently, the goal being a million
  requests on one machine

Manual locking stays available as a last resort. The full design: [files/Service.md](files/Service.md), the traps it
answers: [files/Concurrency_Traps.md](files/Concurrency_Traps.md). A first prototype of services is built (Task 42.52) - the program above runs as shown; the rest of the design follows in Task 42.

### Feature 6 - A C Generator: Native Programs Through C

Fusion compiles to **plain, readable C**, then GCC turns that C into a native program - fast, small, and with no
virtual machine or runtime to install:

```text
Fusion source -> lexer -> parser -> syntax tree -> semantic analysis -> C generator -> C -> GCC -> native program
```

The function from Feature 2, and the C the compiler writes for it:

```c
int fu_bigger(int a, int b) {
    if ((a > b)) {
        return a;
    }
    return b;
}
```

- **Runs everywhere C runs** - every platform with a C compiler can run Fusion programs
- **Nothing hidden** - the C sits next to each example program, so every step from Fusion to the machine can be read
  and checked
- **Checked as it runs** - array indexes, number overflow, null objects and loop limits become clear errors a `catch`
  can handle, never silent corruption; a leak-check build proves every value is freed exactly once
- **A small, shared runtime** - one C header holds Fusion's strings, lists, maps, files and errors, shared with the
  self-hosted compiler
- **Scripts too** - `python main.py run tidy.fusion` builds a script once and runs it like Python, starting in about a
  tenth of a second when it hasn't changed
- **More backends later** - an IR layer with LLVM (or the smaller QBE), and calling C libraries directly with
  `extern "C"`

### Feature 7 - Your Own Words: DSLs

Need a short form Fusion doesn't have? Add it yourself, without waiting for the language's developers. A DSL package
gives a project the words of its domain, so an accountant, an engineer or a game designer can recognise their own
rules in the code - and underneath it is ordinary Fusion, checked like any other:

```fusion
// Parcels.fusion - the package: a class, a function, and two notations on top
notation parcel {weight} kg : Parcel(weight)
notation ship {parcel...} to {place} as a statement : send(parcel, place)
```

```fusion
import dsl Parcels

void function main()
    Parcel first = Parcel(2)              // normal code
    send(first, "Paris")

    Parcel second = parcel 5 kg           // the same work in the package's words
    ship second to "Rome"
```

- **Only where imported** - a package's words work only in the files that import it, so no other code changes meaning
- **Nothing hidden** - `--expand` shows the Fusion each notation became; an error names the notation, in its own words
- **Bigger forms too** - builder blocks (`with order { ... }`), decision tables and state machines, units of measure
- **Tested like code** - a DSL's author checks its expansion and its errors (`--expand --expect`)

The design: [files/Research/Languages/DSL/DSL.md](files/Research/Languages/DSL/DSL.md).

---

## 3. Status and installation

### Status

Fusion is in early development. The capability-driven vision above is the direction; what exists today is a
compiler, written in Python, that proves the pipeline.

- **What Fusion has and still needs, at a glance:** [FeatureTree.md](FeatureTree.md)
- **What the language can do today, with examples:** [files/SYNTAX_REFERENCE.md](files/SYNTAX_REFERENCE.md) and the
  programs in [examples/](examples/)
- **Status of every task and feature - done, open, postponed:** [files/FEATURES.md](files/FEATURES.md)
- **Next major goal:** a simple self-hosting compiler - Fusion compiling Fusion - as a first test run; the Python
  compiler stays in use until the self-hosted one is fully independent

### Requirements

- **Python 3.11+** (the settings reader uses the `tomllib` module added in 3.11)
- **GCC 14 or newer** (GNU Compiler Collection) - required for compiling the generated C code; Fusion uses C23's
  `_BitInt` (for `int256` and `decimal`), and an older GCC stops with one clear line saying so. Tested with GCC 16
  - Windows: install MinGW-w64 or TDM-GCC
  - Linux: `sudo apt install gcc` (usually pre-installed)
  - macOS: `xcode-select --install`

#### Installing GCC on Windows

1. **MinGW-w64** (recommended):
   - Download from: https://www.mingw-w64.org/
   - Or use MSYS2: https://www.msys2.org/
   - Or with winget: `winget install BrechtSanders.WinLibs.POSIX.UCRT`
   - Add the `bin` directory to PATH (e.g. `C:\msys64\mingw64\bin`)

2. **TDM-GCC**:
   - Download from: https://jmeubank.github.io/tdm-gcc/
   - The installer adds it to PATH

3. Verify the installation:
   ```bash
   gcc --version
   ```

### Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/EmileAvatar/fusion-lang.git
   cd fusion-lang
   ```

2. Install the Python dependencies:
   ```bash
   pip install -r files/requirements.txt
   ```

3. Check that everything works:
   ```bash
   python check.py
   ```

### Usage

```bash
python main.py examples/01_basics/hello_world.fusion     # compile -> hello_world.c and hello_world.exe
python main.py run tidy.fusion [arguments]               # a script: built once, then run
```

Compiling runs:
1. **Lexical analysis**: tokenize the source code
2. **Parsing**: build the abstract syntax tree (AST)
3. **Semantic analysis**: check types, names, ownership and control flow
4. **Code generation**: write the C source (`hello_world.c`)
5. **Compilation**: GCC builds the program (`hello_world.exe` on Windows, `hello_world` on Linux / macOS)

```bash
hello_world.exe        # Windows
./hello_world          # Linux / macOS
```

### Troubleshooting

#### GCC not found
**Error**: `FileNotFoundError: [WinError 2] The system cannot find the file specified`

**Solution**: install GCC and make sure it is in your PATH:
1. Install MinGW-w64 or TDM-GCC (Windows)
2. Add the GCC `bin` directory to PATH
3. Restart the terminal or editor
4. Verify: `gcc --version`

#### Compilation errors
**Error**: GCC fails with errors

**Solution**:
1. Check the generated `.c` file
2. Make sure your Fusion code passes the semantic checks
3. Report the bug with a minimal example

#### Python version
**Error**: syntax errors in the Python code

**Solution**: use Python 3.11 or later:
```bash
python --version
```

---

## 4. Program structure and code

### Example programs

[examples/](examples/) holds one program for every section of [files/SYNTAX_REFERENCE.md](files/SYNTAX_REFERENCE.md),
fuller demos (`fizzbuzz`, `structs_demo`, `control_flow`, ...) and projects of several files (`shop`, `wordcount`,
`suppliers`, `shapes`), in numbered topic folders to follow in order - `01_basics`, `02_functions`, ...
`13_projects`. Each program sits next to the C the compiler made from it and the built program, so the whole
pipeline can be inspected. Build them all with `python check.py --build-examples`;
[examples/CLAUDE.md](examples/CLAUDE.md) explains the folder.

### Project structure

```
fusion-lang/
├── src/                 # The compiler - src/CLAUDE.md explains the pipeline
│   ├── lexer/           # Tokens, indentation, block styles, source security
│   ├── parser/          # The AST
│   ├── semantic/        # Types, names, ownership, built-in functions, checks
│   ├── codegen/         # C code and the C runtime (strings, bytes, lists, maps, files)
│   ├── modules/         # import: namespaces, module folders, public / internal / private
│   ├── config/          # settings.toml and Fusion.Settings blocks
│   ├── stdlib/          # Fusion's own library modules, written in Fusion
│   └── utils/           # Errors, source locations
├── runtime/             # The C runtime header, shared with the self-hosted compiler
├── selfhost/            # The Fusion compiler written in Fusion
├── tests/               # The test suite
├── examples/            # Example programs and projects
├── tools/               # Helper scripts, editor support (VS Code, Sublime Text)
├── files/               # Language specification, grammar, research, the tutorial site
├── task/                # Task archive, backlog, automation notes
├── main.py              # Compiler entry point
├── check.py             # Runs every check
└── CLAUDE.md            # Rules for the AI assistant
```

### Running tests

```bash
# Every check: tests, examples, leak check, reference examples, ASCII rule
python check.py

# Run all tests
python -m pytest tests/ -v

# Run a specific test file
python -m pytest tests/test_lexer.py -v

# Run with coverage
python -m pytest tests/ --cov=src --cov-report=html
```

**Note**: end-to-end tests require GCC to be installed and available in PATH.

### Documentation

- **[FeatureTree.md](FeatureTree.md)** - What Fusion has and still needs, at a glance
- **[Decisions.md](Decisions.md)** - Every language feature in one line, and every design decision with its why
- **[Main.md](Main.md)** - The map of every document
- **[CLAUDE.md](CLAUDE.md)** - Quick reference for the AI assistant
- **[fusion-language-spec.md](files/fusion-language-spec.md)** - The language specification
- **[fusion.ebnf](files/fusion.ebnf)** - The EBNF grammar
- **[files/FutureFeaturesCaution.md](files/FutureFeaturesCaution.md)** - Project review and cautions: why a simple
  working core language comes before the larger planned features, a guide to choosing memory strategies, and the
  library trust / sandboxing / security design
- **[Fusion_domain.md](files/Fusion_domain.md)** - A domain-first map of everything Fusion supports or plans to support
- **[files/FEATURES.md](files/FEATURES.md)** - Status of every task and feature
- **[files/SYNTAX_REFERENCE.md](files/SYNTAX_REFERENCE.md)** - What the language can do today, with examples
- **[files/taskSummary2.md](files/taskSummary2.md)** - The active task's plan
- **[taskSummaryArchive.md](task/taskSummaryArchive.md)** - Detail of finished tasks

---

## 5. Contributing and legal

### Contributing

Contributions are welcome! Fusion is an open-source project built collaboratively with transparency.

#### How to contribute

1. **Fork the repository** on GitHub
2. **Create a feature branch**: `git checkout -b feature/my-new-feature`
3. **Follow the PLAN FIRST methodology** (see [CLAUDE.md](CLAUDE.md)):
   - Read [files/FEATURES.md](files/FEATURES.md) and [files/taskSummary2.md](files/taskSummary2.md) to see where
     things stand
   - Plan your changes before implementation
   - Update task tracking after each sub-task
4. **Add tests**: all new features must have corresponding tests
5. **Make sure every check passes**: `python check.py`
6. **NO EMOJIS IN CODE**: only use emojis in Markdown files, never in .py, .c, .h or .fusion files
7. **Commit your changes**: use clear, descriptive commit messages
8. **Push to your fork**: `git push origin feature/my-new-feature`
9. **Submit a pull request** with a detailed description

#### Code style
- Follow PEP 8 for Python code
- Use descriptive variable names
- Add docstrings for functions and classes
- Keep functions focused and single-purpose
- Write tests before implementing features (TDD)

#### Testing
- Run the full test suite: `python -m pytest tests/ -v`
- Run specific tests: `python -m pytest tests/test_lexer.py -v`
- Verify the examples: `python tests/verify_examples.py`
- Everything at once: `python check.py` - all must pass before submitting a PR

#### Areas for contribution
- **Language features**: see the open tasks in [files/FEATURES.md](files/FEATURES.md)
- **Standard library**: fusionlib modules (IO, Collections, Net, etc.)
- **Optimizations**: code generation improvements, performance tuning
- **Documentation**: tutorials, examples, language guides
- **Tooling**: IDE plugins, syntax highlighters, LSP server
- **Testing**: additional test cases, edge case coverage

#### Reporting issues
- Use GitHub Issues for bug reports and feature requests
- Provide minimal reproducible examples
- Include the Fusion code, the expected behavior, and the actual behavior
- Mention your OS, Python version, and GCC version

#### AI transparency
This project was developed collaboratively with AI assistance (ChatGPT and Claude AI). We believe in transparency
about AI contributions to open-source projects. All AI-generated code has been reviewed, tested, and verified by human
maintainers.

### License

Licensed under the **Apache License, Version 2.0** - see [LICENSE](LICENSE) and [NOTICE](NOTICE).
You may use, change and share Fusion, also commercially; the licence includes a patent grant and does not grant
the use of the project's name or logo.

Copyright (c) 2024-2026 Emile M Steenkamp

### Author

**Emile M Steenkamp**
- GitHub: [@EmileAvatar](https://github.com/EmileAvatar)

### Contributors

#### AI collaborators
This project was developed with significant contributions from AI assistants. We believe in transparency:

- **Claude AI (Anthropic)** - Claude Opus 4.5, Claude Sonnet 4.5, and Claude Sonnet 5
  - Compiler architecture and implementation
  - Test suite development
  - Documentation and planning
  - Code reviews and optimization suggestions

- **ChatGPT (OpenAI)** - GPT-4
  - Language design consultation
  - Feature planning and specification
  - Documentation reviews

**Note**: All AI-generated code has been thoroughly reviewed, tested (the full test suite and every example), and
validated by human maintainers. The project follows a rigorous PLAN FIRST methodology to prevent AI drift and ensure
quality.

#### Human contributors
- **Emile M Steenkamp** - Project creator, lead developer, and maintainer

Want to contribute? See [Contributing](#contributing) above!

### Acknowledgments

- **Language design inspiration**: Python (indentation), C (performance), VB.NET (End keywords), Go (simplicity),
  Rust (safety), Goose and Zig (memory)
- **Tools and technologies**: Python 3.11+, GCC, pytest, Git / GitHub
- **Development methodology**: Test-Driven Development (TDD), PLAN FIRST approach
- **Community**: open-source contributors and the broader programming language community
- **Everyone whose work Fusion builds on** - papers, articles, videos, tools - with their licences:
  [Credits.md](Credits.md)

### Links

- **GitHub repository**: https://github.com/EmileAvatar/fusion-lang
- **Language specification**: [files/fusion-language-spec.md](files/fusion-language-spec.md)
- **EBNF grammar**: [files/fusion.ebnf](files/fusion.ebnf)
- **Status of every feature**: [files/FEATURES.md](files/FEATURES.md)
- **Issues and bug reports**: https://github.com/EmileAvatar/fusion-lang/issues

---

**Star ⭐ this repository if you find it interesting!**

**Fusion Programming Language** - Write Once, Configure Anywhere 🏗️

[< OpenQuestions](OpenQuestions.md) | [Main](Main.md) | [Spec](files/spec/index.md) <!-- nav -->
