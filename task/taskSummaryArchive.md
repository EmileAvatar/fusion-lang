

## 35.1g generics in the self-hosted compiler - slices done 2026-12-31

#### 35.1g Generics, slice by slice
		- 35.1g1 generic functions: `T function first<T>(List<T> xs)`, T / K / V / T1 alone in a signature, the types
		  from the arguments or written (`first<int>(xs)`); a copy per set (`first__int`), generated after the
		  functions written in the program, until no new copy is needed - syntax_generics' functions
		- 35.1g2 generic structs, and struct methods: `struct Pair<A, B>`, `Pair<int, string>`, `Pair(1, "one")`

## 35.1f the smaller syntax in the self-hosted compiler - done 2026-12-31

#### 35.1f The smaller syntax, in five slices by what each example needs
		- 35.1f1 control flow: `? :` (Node.Choice), `elif`, `++` / `--`, `unchecked` (Ctx.wraps), `fall match`
		  (Passing("fall", subject) - the case number first, then each case from it on)
		- 35.1f2 loops: `do`, `loop`, the `with` part, `loopCounter`, labels, `1...3`
		- 35.1f3 module `const` and variables (`#const:` / `#static:` by full name), `assert`, `let` / `var` (Prim("#infer"))
		- 35.1f3b a const as an array size (TypeRef.Sized, `knownSizes`), arrays of arrays
		- 35.1f4 `Fusion.Settings { }` and `.name` (settingsTable.fusion from the xml), `f()?`, `f() ? default`
		- 35.1f5 `+=` on a target that calls a function, passing words, widening

## 35.16 the stack and large values (approved by the user, 2026-12-29)

#### 35.16 The stack and large values (D.405 - Q.255; research files/Research/Memory/Stack_and_enum_layout.md)

**Settings:** `[build] stackSize` (in fusionSettings.xml, designed - default 8MB); **proposed:** `[memory] boxLargerThan`
(bytes, default 128) - a variant bigger than this is kept on the heap. Both added to the settings files once approved.

| Step | What | Tests |
|---|---|---|
| 35.16a | `[build] stackSize` built in main.py and the self-hosted driver. `[OS]` windows: `-Wl,--stack,N`; macos: `-Wl,-stack_size,0xN`; linux / other: the program raises its own limit at start (`setrlimit`, as GCC does) - the system's own is 8 MB already | a program recursing deeper than 1 MB allows runs; one past the setting is a StackOverflowError |
| 35.16b | An enum with data a C union - the tag, then each variant's fields in a struct of their own inside the union - in the Python compiler (its enum code, every field read) and in codegen.fusion's `enumStruct` | every enum example and test as before; `sizeof` of the self-hosted compiler's Node from about 1.5 KB to under 128 bytes |
| 35.16c | Large on the heap: a variant whose fields take more than `boxLargerThan` boxed, as the enum inside itself already is (35.13d) | an enum with one big variant: the value small, the big one copied and freed right (the leak check) |
| 35.16d | Measured: the parser's frames (`-fstack-usage`), how deep an expression can go, the bootstrap time; the 8 MB stack kept or lowered | the numbers in the research file |

**Order:** 35.16a, b, c, d - before list B (35.1); then HP.6.7.

Done 2026-12-30 (35.16a-d) - the numbers in files/Research/Memory/Stack_and_enum_layout.md section 6.

## HP.10 How deep code may go - by byte size (D.413, files/Research/Memory/Nesting_depth.md) - done 2026-12-30

Settings: `[source] nestingBytes` (1 / 2 / 4 / 8, default 1 = 255) and `[source] maxNesting` (a number or "max") -
already in fusionSettings.xml as designed; marked built at the end. No other setting
- **HP.10a The setting read:** `src/config/project_config.py` reads both; `nestingBytes` not 1 / 2 / 4 / 8 an error,
  `maxNesting` above what the byte size holds an error naming both, below 1 an error; the limit is the smaller
- **HP.10b The count, Python parser:** one depth counter - up on every nested expression (a bracket, a call's
  argument, an index, a list) and every block (`{ }` of if / while / for / function / class ...), down on leaving;
  past the limit `main.fusion:12: nested 256 deep - [source] nestingBytes = 1 allows 255; set nestingBytes = 2 in
  settings.toml` (or naming `maxNesting` when that is the one); a chain `a + b + c ...` counts nothing
- **HP.10c The Python compiler never the limit:** it runs its work on a thread with a stack and a recursion limit
  sized from the setting (about 13 Python calls a level, a chain term 2); at 4 / 8 bytes as large as the machine
  gives - running out a clear error "not enough memory to compile code nested this deep", never a crash. `[OS]` -
  `threading.stack_size` has a most on some systems: windows / linux / macos noted in the comment
- **HP.10d The self-hosted compiler:** the same counter and message in `selfhost/parser/parser.fusion` (at the
  default 255 - it reads no settings yet, noted in 35.1); a flat chain walked without recursion in the code
  generator (genBinary: the left spine gathered into a List first) and wherever else a chain recurses - 3,000 terms
  must compile; 255 levels fit in its 8 MB (17 KB a level measured)
- **HP.10e The C stays shallow:** measure what GCC does with 1,000 / 10,000 nested brackets in the C we write; only
  if it fails, write a deep expression as temporaries (`t1 = ...; t2 = t1 + ...`); else noted as measured
- **HP.10f Tests** `tests/test_nesting.py`: 255 deep compiles and runs, 256 the error (brackets, blocks, calls);
  `nestingBytes = 2` lets 1,000 through; `maxNesting = 64` stops at 65 naming maxNesting; bad settings; a
  3,000-term `+` chain and a 1,000-term `or` chain - both compilers; Linux in Docker
- **HP.10.T** The tutorial's settings lesson gets `nestingBytes` / `maxNesting`; FEATURES, Decisions SET.034 [BUILT],
  FeatureTree, SYNTAX_REFERENCE settings, the xml marked built, showcase tag [built], `python check.py --full`
