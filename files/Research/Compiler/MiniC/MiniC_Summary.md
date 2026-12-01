> Links restored 2026-12-01 (Claude) - ChatGPT's export lost them. chibicc, 8cc and jcc checked on the web;
> the others from Claude's own knowledge, not checked. "Mucc" could not be found.

Mini-C – Compiler Research & Project Summary

Proposed project direction
 Version 0.1

1. Project objective
Build a small, C-inspired programming language from the ground up, written in C itself.

The objective is to retain the simplicity, speed and native compilation capabilities of C while introducing some of Fusion's core ideas:
- Fixed-size data types.
- Automatic memory allocation.
- Automatic memory cleanup when a scope ends.
- No manual malloc() or free().
- No semicolons.
- Simple, predictable syntax.
- Compiler-enforced ownership.
- Native machine-code executable generation.
We are not attempting to recreate all of C. We want a deliberately small language that can eventually grow into a more capable language.
2. Proposed language syntax
Example program:
function main() -> int32 {

    int32 age = 40
    int64 population = 8000000

    float32 temperature = 25.5
    float64 distance = 12345.678

    bool active = true
    String name = "Emile"

    print(name)
    print(age)

    return 0
}

Key syntax decisions:
Feature	Design
Variable declaration	int32 age = 40
Functions	function main()
Return types	'-> int32
Conditions	if / else
Loops	while, for
Scope	{ }
Statement termination	Newline
Semicolons	Removed
Memory allocation	Automatic
Memory deallocation	Automatic

3. Fixed-size data types
Type sizes are defined by the language specification, independently of the operating system or CPU.
Type	Size	Description
int8	1 byte	Signed integer
int16	2 bytes	Signed integer
int32	4 bytes	Signed integer
int64	8 bytes	Signed integer
uint8	1 byte	Unsigned integer
uint16	2 bytes	Unsigned integer
uint32	4 bytes	Unsigned integer
uint64	8 bytes	Unsigned integer
float32	4 bytes	Floating point
float64	8 bytes	Floating point
bool	1 byte logically	Boolean
String	Variable	Managed string

The compiler will ensure that types use the specified sizes.
4. Memory management
The central design decision is automatic, deterministic memory management.

Two memory categories:
Category	Usage	Cleanup
Stack	Fixed-size local variables	Automatic at scope exit
Managed heap	Dynamic objects and strings	Automatic at owner destruction

Example:
function calculate() -> int32 {

    int32 number = 100

    {
        String name = "Emile"
        String city = "Johannesburg"
    }

    // name and city are already released

    return number
}

The compiler generates cleanup instructions.

Conceptually:
String name = string_create("Emile")
String city = string_create("Johannesburg")

string_destroy(&city)
string_destroy(&name)

Important memory rules:
1. Every managed allocation has one identifiable owner.
2. Ownership transfers are explicit or compiler-verified.
3. Destruction happens automatically.
4. Destruction happens in reverse declaration order.
5. Early returns must also trigger cleanup.
6. References cannot outlive their owners.
7. No garbage collector is required.
Important: Automatic cleanup alone does not guarantee memory safety. Ownership checks, borrowing rules and bounds checking must also be implemented.

5. Small C compilers to investigate
These are existing projects worth studying before implementing our own compiler.

Repository links and descriptions are starting points for research, not endorsements of suitability as dependencies.

1. chibicc
Best learning reference
- Written in C.
- Small, readable compiler implementation.
- Includes lexer, parser, type checking and code generation.
- Excellent for understanding how a compiler works.
GitHub repository: https://github.com/rui314/chibicc

2. TinyCC (TCC)
Best compact compiler reference
- Written in C.
- Very small and fast.
- Includes its own assembler and linker functionality.
- Useful for understanding native compilation.
GitHub repository: https://bellard.org/tcc/ (source: https://repo.or.cz/tinycc.git)

3. 8cc
- Written in C.
- Designed as a relatively simple C11 compiler.
- Useful for studying parsing and language implementation.
GitHub repository: https://github.com/rui314/8cc

4. lacc
- Small C compiler.
- C89 language implementation.
- Worth studying for its relatively compact architecture.
GitHub repository: https://github.com/larmel/lacc

5. cproc
- Written in C.
- Uses the QBE backend.
- Demonstrates separation between compiler front-end and code-generation backend.
Project repository: https://sr.ht/~mcf/cproc/

6. Mucc
- Related to the chibicc compiler lineage.
- Interesting for studying compiler development and self-hosting.
Project website: not found (2026-12-01) - no C compiler of that name derived from chibicc could be found; ask the user

7. jcc
- Written in C.
- Pure C implementation.
- Useful for investigating compiler architecture.
GitHub repository: https://github.com/john-h-k/jcc

My recommendation: Study chibicc first, then examine TinyCC and cproc. They demonstrate three different approaches to compiler construction.

6. Compiler libraries and tools
We don't necessarily need to write every compiler component ourselves.

These are the main tools worth investigating.
Tool	Function	Recommendation
re2c	Generates lexical analysers	Optional
Lemon	Generates parsers	Optional
Bison	Grammar-based parser generation	Optional
QBE	Converts intermediate representation to machine code	Consider later
LLVM	Advanced compiler infrastructure	Consider later

Useful links:
- re2c: https://re2c.org
- Lemon Parser: https://sqlite.org/lemon.html
- GNU Bison: https://www.gnu.org/software/bison/
- QBE: https://c9x.me/compile/
- LLVM: https://llvm.org
What do these tools actually do?
Lexer generator – re2c

Converts source characters into tokens.

For example:
int32 age = 40

Becomes:
KEYWORD_INT32
IDENTIFIER(age)
ASSIGNMENT
INTEGER(40)

Parser generator – Lemon / Bison

Understands the structure of the language and constructs a syntax tree.

Compiler backend – QBE / LLVM

Converts the compiler's intermediate representation into native machine instructions.
Should we use them?
For Mini-C v0.1, I recommend:
- Hand-written lexer.
- Hand-written recursive-descent parser.
- Our own type checker.
- Our own ownership analyser.
- Generate C code initially.
- Use GCC or Clang to produce the executable.
This avoids introducing unnecessary dependencies.

7. Recommended compiler architecture
Mini-C source

.mc files

Lexer

Token recognition

Parser

Syntax tree / AST

Semantic analyser

Type checking · Scope checking · Ownership · Lifetimes

Code generator

Generate C code with automatic cleanup

GCC / Clang

Native executable generation

This architecture means we own the language design without having to implement machine-code generation immediately.
8. Proposed project structure
I recommend implementing the compiler in C11.
MiniC/
│
├── src/
│   ├── main.c
│   ├── lexer.c
│   ├── parser.c
│   ├── ast.c
│   ├── semantic.c
│   ├── types.c
│   ├── memory.c
│   └── codegen.c
│
├── include/
│   └── compiler.h
│
├── runtime/
│   ├── string.c
│   └── string.h
│
├── examples/
│   ├── hello.mc
│   └── variables.mc
│
├── tests/
│
├── build/
│
├── Makefile
│
└── README.md

Compiler implementation language
Option	Decision
C11	Recommended
Python	Not necessary
C++	Unnecessary complexity for this project
Rust	Not required
LLVM	Not initially required

C gives us direct control over the compiler's own memory management and makes eventual self-hosting easier.
9. Compiler memory management
An additional technique worth implementing is an Arena Allocator.

Instead of individually allocating and freeing every compiler object, the compiler allocates objects from a larger memory block.

Useful for:
- Tokens.
- Syntax tree nodes.
- Variable information.
- Type definitions.
- Scope information.
- Intermediate instructions.
When compilation finishes, the entire arena can be released.

This is separate from the memory-management model of programs compiled by Mini-C.

10. Development roadmap
I would develop the language in these stages.
Milestone	Features
1	Read source file and compile Hello World
2	Lexer and token recognition
3	Parser and syntax tree
4	Fixed-size variables and type system
5	Arithmetic and comparisons
6	If/else and loops
7	Functions and return values
8	Nested scopes and automatic cleanup
9	Managed strings and heap allocation
10	Ownership and borrowing checks
11	Arrays and structures
12	Improved native code generation

Services, threading, advanced data structures and other Fusion concepts should come later.
11. Final technology decisions
Mini-C v0.1
Initial technical specification
Area	Decision
Language	C-inspired
Compiler implementation	C11
Lexer	Hand-written
Parser	Recursive descent
Type system	Custom
Type sizes	Fixed
Memory	Stack + managed heap
Cleanup	Automatic
Ownership	Single owner
Garbage collection	None
Syntax	No semicolons
Backend	Generated C
Native compiler	GCC / Clang
External dependencies	None initially

Primary research projects
1. chibicc – compiler design.
2. TinyCC – compact native compilation.
3. cproc – compiler/backend separation.
4. QBE – possible future backend.
5. LLVM – possible advanced backend.

My overall recommendation
I would keep this project independent from Fusion initially.

Build Mini-C as a small experimental language with one primary goal: prove that we can create a C-like language with fixed-size types and deterministic automatic memory management.

Once that works, we can compare the implementation against Fusion's ownership model and decide which architectural ideas should carry across.

The most important thing is to avoid overengineering the first compiler. A small working compiler is more valuable than a large language specification that we haven't tested yet.