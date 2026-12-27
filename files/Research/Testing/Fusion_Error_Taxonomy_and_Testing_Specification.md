# Fusion Error Taxonomy and Testing Specification

**Status:** Draft  
**Purpose:** Define a comprehensive classification of software errors and a repeatable testing strategy for Fusion.  
**Languages in scope:** Fusion, Python, and C.  
**Primary objective:** Detect defects as early as possible and build evidence of strong test effectiveness.

---

## 1. Important architecture and scope

### 1.1 Current compiler pipeline

Until Fusion is fully self-hosted, **Python is the Fusion compiler implementation/backend**. It reads Fusion source files, parses and analyses them, generates valid C source code, and invokes a C compiler to produce executable files.

```text
Fusion source (.fusion)
        |
        v
Python compiler / backend
        |
        +--> Lexing and parsing
        |
        +--> Semantic analysis
        |
        +--> Fusion-to-C code generation
                    |
                    v
              Generated C source
                    |
                    v
                C compiler
                    |
                    v
                Executable
```

Python is not merely a test reference language: it is part of the current production compilation pipeline. Bugs in the Python compiler can therefore become incorrect C output or incorrect executables.

C is the current generated target language and native compilation layer.

### 1.2 Future self-hosted pipeline

When the self-hosted Fusion compiler is complete, Fusion should be able to read and compile Fusion source without relying on the Python compiler implementation.

```text
Current:
Fusion -> Python compiler -> C source -> C compiler -> executable

Future:
Fusion -> Fusion compiler -> native output / selected backend -> executable
```

The testing strategy must support both stages of this evolution. Keep tests that validate language semantics independent from tests that validate a particular compiler implementation or backend.

### 1.3 Roles of each language

| Component | Current responsibility | Main testing focus |
|---|---|---|
| Fusion | Language being compiled | Syntax, semantics, type rules, runtime behaviour, language guarantees |
| Python | Compiler implementation and C code generator | Parsing, semantic analysis, transformations, code generation, diagnostics, build orchestration |
| C | Generated target source and native compilation layer | C validity, ABI, layout, integer behaviour, memory safety, undefined behaviour, linking |
| Future Fusion compiler | Self-hosted compiler implementation | Must pass the same language conformance and regression suites as the Python implementation |

Do not assume Python, C, and Fusion have identical semantics. A test must use the behaviour defined by the Fusion language specification as its authority. Python or C can act as a reference only where their behaviour matches the specified Fusion semantics.

---

## 2. Goals and limitations

The goal is to detect a very high proportion of defects before release. A claim such as “99% of all possible bugs” cannot be guaranteed: programs, inputs, environments, and interactions have an effectively unbounded number of combinations.

Instead, measure test quality using several complementary indicators:

- Requirements and language-rule coverage.
- Positive and negative test coverage.
- Boundary-value coverage.
- Regression coverage.
- Property-based and differential test results.
- Fuzz-test execution and crash-free runs.
- Mutation score.
- Platform and compiler-configuration coverage.
- Defects found after release.

A large number of passing tests is not, by itself, proof of high quality.

---

## 3. Error taxonomy

The taxonomy describes **kinds of defects**, not OOP classes or exception class hierarchies. Categories can overlap: for example, an invalid array access may be a value error, a memory-safety issue, and a runtime error.

### 3.1 Syntax and lexical errors (`SYN`, `LEX`)

| ID | Error case | Example / test idea |
|---|---|---|
| LEX-001 | Invalid character | Character not permitted by the language grammar |
| LEX-002 | Invalid token | Unknown or malformed token |
| LEX-003 | Unterminated string | String literal without closing quote |
| LEX-004 | Invalid escape sequence | Unsupported escape in a string |
| LEX-005 | Invalid numeric literal | Malformed integer or floating-point literal |
| SYN-001 | Missing closing delimiter | Missing `)`, `]`, or `}` |
| SYN-002 | Unexpected token | Token appears where grammar disallows it |
| SYN-003 | Missing required token | Missing operator, separator, or keyword |
| SYN-004 | Invalid block structure | Missing or misplaced block terminator |
| SYN-005 | Invalid declaration syntax | Malformed variable, function, or type declaration |
| SYN-006 | Invalid expression syntax | Incomplete or malformed expression |
| SYN-007 | Invalid function syntax | Malformed parameter or return declaration |
| SYN-008 | Invalid import syntax | Malformed module import |
| SYN-009 | Invalid annotation or modifier | Modifier used in an unsupported position |
| SYN-010 | Ambiguous or unsupported grammar | Input cannot be parsed according to the defined grammar |

### 3.2 Name resolution and scope errors (`NAM`)

| ID | Error case | Example / test idea |
|---|---|---|
| NAM-001 | Undefined identifier | Read a variable that was never declared |
| NAM-002 | Use before declaration | Reference a name before its declaration, where disallowed |
| NAM-003 | Duplicate declaration | Declare the same name twice in a scope |
| NAM-004 | Out-of-scope access | Reference a local variable outside its scope |
| NAM-005 | Incorrect shadowing resolution | Inner and outer names resolve incorrectly |
| NAM-006 | Undefined function | Call a function that does not exist |
| NAM-007 | Undefined type | Declare a variable using an unknown type |
| NAM-008 | Ambiguous name | More than one candidate matches a reference |
| NAM-009 | Invalid module symbol | Import a symbol not exported by a module |
| NAM-010 | Incorrect symbol binding | Compiler binds a reference to the wrong declaration |

### 3.3 Type-system errors (`TYP`)

| ID | Error case | Example / test idea |
|---|---|---|
| TYP-001 | Incompatible assignment | Assign a string to an integer |
| TYP-002 | Invalid explicit cast | Convert a value using a disallowed cast |
| TYP-003 | Invalid implicit conversion | Narrow or otherwise convert where prohibited |
| TYP-004 | Incorrect function argument type | Pass an incompatible value to a parameter |
| TYP-005 | Incorrect return type | Return a string from an integer-returning function |
| TYP-006 | Invalid type inference | No unique type can be inferred |
| TYP-007 | Incompatible branch types | Branch expressions cannot produce a common valid type |
| TYP-008 | Invalid nullable conversion | Assign a nullable value to a non-nullable destination |
| TYP-009 | Invalid pointer/reference conversion | Convert incompatible pointer or reference types |
| TYP-010 | Collection element mismatch | Add an incompatible element to a typed collection |
| TYP-011 | Generic argument mismatch | Supply an invalid generic type argument |
| TYP-012 | Generic constraint violation | Type does not satisfy a generic constraint |
| TYP-013 | Invalid overload resolution | No overload or multiple equally valid overloads |
| TYP-014 | Invalid function type | Assign or pass an incompatible function/lambda |
| TYP-015 | Invalid struct field type | Initialise or assign a field with an incompatible type |
| TYP-016 | Invalid enum conversion | Convert an unsupported value to an enum |
| TYP-017 | Invalid unit/dimension conversion | Combine incompatible dimensions |
| TYP-018 | Type qualifier mismatch | Mutability, ownership, or other qualifiers conflict |

Example:

```fusion
int count = "Hello"       // Must be rejected during semantic analysis.
```

Conversion rules must be defined by Fusion. Do not accidentally inherit Python's dynamic typing or C's implicit-conversion behaviour.

### 3.4 Operator and expression errors (`OPR`, `EXP`)

| ID | Error case | Example / test idea |
|---|---|---|
| OPR-001 | Invalid addition operands | Add incompatible types |
| OPR-002 | Invalid subtraction operands | Subtract unsupported values |
| OPR-003 | Invalid multiplication operands | Multiply incompatible values |
| OPR-004 | Invalid division operands | Divide unsupported values |
| OPR-005 | Division by zero | Test defined integer and floating-point behaviour |
| OPR-006 | Invalid comparison | Compare incompatible types |
| OPR-007 | Invalid logical operation | Apply boolean operator to unsupported operands |
| OPR-008 | Invalid bitwise operation | Apply bitwise operator to unsupported types |
| OPR-009 | Invalid shift operation | Invalid shift operand or count |
| OPR-010 | Invalid modulo operation | Modulo by zero or unsupported types |
| OPR-011 | Incorrect precedence | `2 + 3 * 4` produces the wrong result |
| OPR-012 | Incorrect associativity | `10 - 5 - 2` is grouped incorrectly |
| OPR-013 | Incorrect unary operation | Negation or logical NOT behaves incorrectly |
| OPR-014 | Incorrect short-circuit behaviour | Right-hand expression is evaluated when it should not be |
| OPR-015 | Incorrect compound assignment | `+=`, `-=`, etc. differ from their specified meaning |
| EXP-001 | Incorrect expression evaluation order | Side effects occur in the wrong order |
| EXP-002 | Incorrect constant folding | Compile-time result differs from runtime semantics |
| EXP-003 | Incorrect expression type | Expression is assigned the wrong inferred type |

### 3.5 Value, range, and numerical errors (`VAL`, `NUM`)

| ID | Error case | Example / test idea |
|---|---|---|
| VAL-001 | Integer out of range | Value exceeds the declared integer range |
| VAL-002 | Integer underflow | Value falls below the declared minimum |
| VAL-003 | Floating-point overflow | Result becomes infinity unexpectedly |
| VAL-004 | Floating-point underflow | Result loses representable magnitude |
| VAL-005 | NaN handling error | NaN comparisons or propagation violate specification |
| VAL-006 | Invalid array index | Index is outside collection bounds |
| VAL-007 | Invalid enum value | Value is not a defined enum member |
| VAL-008 | Invalid string encoding | Malformed UTF-8 or invalid byte sequence |
| VAL-009 | Invalid numeric parsing | Parse `"12AB"` as an integer |
| VAL-010 | Precision loss | Conversion loses precision unexpectedly |
| VAL-011 | Incorrect rounding | Rounding differs from specified rules |
| VAL-012 | Invalid unit conversion | Convert between incompatible dimensions |
| VAL-013 | Negative value where prohibited | Invalid size, count, or domain value |
| VAL-014 | Invalid range endpoints | Reversed or otherwise invalid range |
| VAL-015 | Invalid date/time value | Impossible or out-of-domain date/time |
| VAL-016 | Decimal/currency precision error | Monetary calculation loses required precision |

Numerical tests should include zero, negative values where valid, values near limits, exact representable values, non-exact floating-point values, and very large/small magnitudes.

### 3.6 Memory, ownership, and lifetime errors (`MEM`)

| ID | Error case | Example / test idea |
|---|---|---|
| MEM-001 | Memory leak | Allocated memory is not released when required |
| MEM-002 | Use-after-free | Access memory after its lifetime ends |
| MEM-003 | Double free | Release the same allocation more than once |
| MEM-004 | Invalid memory access | Read or write outside a valid allocation |
| MEM-005 | Buffer overflow/underflow | Access beyond a buffer boundary |
| MEM-006 | Uninitialised read | Read a value before valid initialisation |
| MEM-007 | Dangling reference | Reference outlives its target |
| MEM-008 | Ownership violation | Ownership rules are broken |
| MEM-009 | Incorrect deep copy | Nested owned data is not copied correctly |
| MEM-010 | Incorrect shallow copy | Shared storage appears where independent storage is required |
| MEM-011 | Incorrect move operation | Moved-from value remains incorrectly usable |
| MEM-012 | Lifetime violation | Value is destroyed while still referenced |
| MEM-013 | Incorrect alignment | Generated layout violates alignment requirements |
| MEM-014 | Stack exhaustion | Excessive stack use or recursion |
| MEM-015 | Allocation failure mishandled | Failure is ignored or cleanup is skipped |
| MEM-016 | Incorrect destructor/cleanup order | Dependencies are destroyed in the wrong order |
| MEM-017 | Aliasing violation | Conflicting references violate language rules |
| MEM-018 | Incorrect array/string bounds handling | Generated code omits required bounds checks |

For Fusion, test memory behaviour as distinct dimensions:

- Allocation and deallocation.
- Ownership and borrowing/reference rules.
- Copy and move semantics.
- Lifetimes.
- Stack and heap behaviour.
- Arrays, strings, collections, and nested structures.
- Alignment and layout.
- Cleanup during normal return and error paths.
- Interaction with concurrency.
- FSMA behaviour, if enabled.

Do not assume every memory issue can be detected statically. Define which violations are compile-time errors, which require runtime checks, and which are detected by external tools.

### 3.7 Resource and I/O errors (`RES`, `IO`)

| ID | Error case | Example / test idea |
|---|---|---|
| RES-001 | File not found | Open a missing file |
| RES-002 | Permission denied | Access a restricted resource |
| RES-003 | Resource exhaustion | Exhaust file handles or other resources |
| RES-004 | Resource leak | Fail to close or release a resource |
| RES-005 | Invalid handle | Use a closed or invalid handle |
| RES-006 | Partial read/write mishandled | Assume all requested bytes were transferred |
| RES-007 | Disk full | Handle failed output due to storage exhaustion |
| RES-008 | Network failure | Connection drops during an operation |
| RES-009 | Timeout mishandled | Operation exceeds its defined timeout |
| RES-010 | Encoding/I/O mismatch | Incorrect text encoding at an I/O boundary |

### 3.8 Control-flow errors (`CTL`)

| ID | Error case | Example / test idea |
|---|---|---|
| CTL-001 | Missing return path | Function does not return on every required path |
| CTL-002 | Unreachable code | Statement cannot execute |
| CTL-003 | Incorrect branch selection | Wrong branch is selected |
| CTL-004 | Incorrect loop condition | Loop runs too many/few times |
| CTL-005 | Off-by-one iteration | Boundary iteration is omitted or duplicated |
| CTL-006 | Incorrect break handling | Break exits the wrong loop |
| CTL-007 | Incorrect continue handling | Continue skips the wrong statements |
| CTL-008 | Incorrect fallthrough | Execution enters an unintended branch |
| CTL-009 | Infinite loop | Termination condition is never reached |
| CTL-010 | Incorrect recursion termination | Recursive function fails to reach its base case |
| CTL-011 | Incorrect exception/control transfer | Return, break, or error path bypasses required cleanup |
| CTL-012 | Incorrect evaluation of short-circuit branches | Side effects happen unexpectedly |

### 3.9 Logic and algorithm errors (`LOG`, `ALG`)

These are especially difficult because the program may be syntactically valid, type-correct, and free of runtime failures while still producing the wrong answer.

| ID | Error case | Example / test idea |
|---|---|---|
| LOG-001 | Incorrect comparison | Use `>` instead of `>=` |
| LOG-002 | Reversed condition | Test the opposite of the intended condition |
| LOG-003 | Incorrect calculation | Add values when the intended operation is multiplication |
| LOG-004 | Incorrect formula | Use the wrong mathematical formula |
| LOG-005 | Incorrect initial value | Accumulator starts at the wrong value |
| LOG-006 | Missing edge case | Empty collection is not handled |
| LOG-007 | Incorrect default | Missing value receives an unsuitable default |
| LOG-008 | Incorrect ordering | Records are processed in the wrong order |
| LOG-009 | Incorrect aggregation | Sum, average, minimum, or maximum is wrong |
| LOG-010 | Incorrect state transition | Application enters an invalid state |
| LOG-011 | Incorrect assumption | Code assumes input is non-empty or sorted |
| LOG-012 | Incorrect data interpretation | Metres are treated as centimetres |
| LOG-013 | Incorrect algorithm | Sorting/searching produces wrong results |
| LOG-014 | Incorrect termination logic | Algorithm stops too early or too late |
| LOG-015 | Incorrect error recovery | Recovery produces an inconsistent result |
| LOG-016 | Incorrect boundary policy | Inclusive/exclusive boundary is wrong |
| LOG-017 | Incorrect aggregation order | Non-associative operations are reordered |
| LOG-018 | Incorrect business/domain rule | Code violates an external requirement |

Example: this code is valid in Python, C, and potentially Fusion, but it does not calculate rectangle area.

```python
def rectangle_area(width, height):
    return width + height
```

No general-purpose compiler can infer the programmer's intended formula. Catch these defects with requirements-based examples, assertions, property-based tests, reference calculations, and domain invariants.

### 3.10 State and initialisation errors (`STA`)

| ID | Error case | Example / test idea |
|---|---|---|
| STA-001 | Uninitialised state | Read state before initialisation |
| STA-002 | Invalid state transition | Move from a state where the operation is prohibited |
| STA-003 | Unexpected mutation | Value changes when it should remain unchanged |
| STA-004 | Stale data | Use an outdated cached or copied value |
| STA-005 | State inconsistency | Related fields no longer agree |
| STA-006 | Incorrect reset | Reset leaves old state behind |
| STA-007 | Incorrect default state | New object starts in an invalid state |
| STA-008 | Partial update | Only some related fields are updated |
| STA-009 | Incorrect transaction rollback | Failed operation leaves partial changes |
| STA-010 | State leakage between tests | One test affects another |

### 3.11 Concurrency and parallelism errors (`CON`)

| ID | Error case | Example / test idea |
|---|---|---|
| CON-001 | Data race | Unsynchronised concurrent access |
| CON-002 | Race condition | Result depends on timing |
| CON-003 | Deadlock | Tasks wait indefinitely on each other |
| CON-004 | Livelock | Tasks remain active but make no progress |
| CON-005 | Starvation | Task cannot obtain required resources |
| CON-006 | Incorrect synchronisation | Lock or synchronisation primitive used incorrectly |
| CON-007 | Incorrect memory visibility | One thread does not observe another's update |
| CON-008 | Ordering error | Operations execute in an invalid order |
| CON-009 | Incorrect task cancellation | Cancelled task continues or skips cleanup |
| CON-010 | Incorrect exception propagation | Worker failure is lost or mishandled |
| CON-011 | Shared mutable state error | Concurrent updates corrupt shared state |
| CON-012 | Thread/resource leak | Workers or tasks are not terminated |
| CON-013 | Incorrect atomic operation | Atomicity guarantees are violated |
| CON-014 | Nondeterministic output | Output varies where deterministic behaviour is required |

Concurrency tests should repeat executions under varied scheduling and load. A test passing once is not sufficient evidence that a race does not exist.

### 3.12 Interface, module, and integration errors (`INT`, `API`)

| ID | Error case | Example / test idea |
|---|---|---|
| INT-001 | Function contract mismatch | Caller and callee disagree on a parameter |
| INT-002 | API incompatibility | Consumer expects a different API |
| INT-003 | Incorrect data exchange | Fields are mapped incorrectly |
| INT-004 | Serialization error | Encode/decode changes data |
| INT-005 | ABI incompatibility | Calling convention or binary layout differs |
| INT-006 | Module import failure | Required module cannot be resolved |
| INT-007 | Circular dependency error | Circular imports are mishandled |
| INT-008 | Missing dependency | Required package is unavailable |
| INT-009 | Version incompatibility | Package/API versions conflict |
| INT-010 | Incorrect symbol export | Public symbol is missing or wrongly exposed |
| INT-011 | Incorrect interface implementation | Required member is missing or incompatible |
| INT-012 | Incorrect boundary conversion | Data changes when crossing a module or FFI boundary |

### 3.13 Compiler, code-generation, and build errors (`CMP`, `BLD`)

This category is critical because the current compiler is written in Python and emits C.

| ID | Error case | Stage | Example / test idea |
|---|---|---|---|
| CMP-001 | Incorrect tokenisation | Python compiler | Valid Fusion token is split incorrectly |
| CMP-002 | Incorrect parsing | Python compiler | Valid syntax produces the wrong syntax tree |
| CMP-003 | Incorrect semantic analysis | Python compiler | Valid/invalid code is classified incorrectly |
| CMP-004 | Incorrect name resolution | Python compiler | Reference resolves to the wrong symbol |
| CMP-005 | Incorrect type resolution | Python compiler | Type is inferred or checked incorrectly |
| CMP-006 | Incorrect intermediate transformation | Python compiler | Internal representation changes meaning |
| CMP-007 | Incorrect C generation | Code generation | Generated C does not preserve Fusion semantics |
| CMP-008 | Invalid generated C | Code generation | Output is rejected by the C compiler |
| CMP-009 | Incorrect literal escaping | Code generation | Strings or characters are emitted incorrectly |
| CMP-010 | Incorrect operator translation | Code generation | Fusion operator maps to the wrong C operation |
| CMP-011 | Incorrect function translation | Code generation | Parameters, return values, or calls are wrong |
| CMP-012 | Incorrect struct layout | C generation/ABI | Field offsets, size, or alignment are wrong |
| CMP-013 | Incorrect memory translation | C generation | Allocation, copy, move, or cleanup is wrong |
| CMP-014 | Incorrect control-flow translation | Code generation | Branches or loops change behaviour |
| CMP-015 | Incorrect source mapping | Diagnostics/debugging | Reported source line is wrong |
| CMP-016 | Incorrect optimisation | Compiler/build | Optimised output changes program results |
| CMP-017 | Incorrect linking | Link stage | Symbols are missing or incorrectly resolved |
| CMP-018 | Incorrect build configuration | Build system | Project options are ignored or misapplied |
| CMP-019 | Platform-specific generation error | Backend | Windows/Linux output differs unexpectedly |
| CMP-020 | Nondeterministic code generation | Python compiler | Same input/configuration produces inconsistent output |
| CMP-021 | Compiler crash | Any compiler stage | Valid or invalid input crashes the compiler |
| CMP-022 | Compiler hang | Any compiler stage | Input causes non-terminating compilation |
| CMP-023 | Incorrect diagnostic | Diagnostics | Wrong error, location, or explanation |
| CMP-024 | Error recovery corruption | Parser/analysis | One error causes misleading cascaded errors |

### 3.14 Security and robustness errors (`SEC`)

| ID | Error case | Example / test idea |
|---|---|---|
| SEC-001 | Input validation failure | Untrusted input is not validated |
| SEC-002 | Buffer/memory safety issue | Unsafe memory access |
| SEC-003 | Integer overflow security issue | Overflow bypasses a size or bounds check |
| SEC-004 | Path handling vulnerability | Unsafe file path construction |
| SEC-005 | Command injection risk | Untrusted text reaches shell execution |
| SEC-006 | Incorrect permission handling | Sensitive resource is exposed |
| SEC-007 | Unsafe FFI boundary | Invalid data crosses native boundary |
| SEC-008 | Secret leakage | Sensitive data appears in logs or output |
| SEC-009 | Insecure default | Build/runtime uses unsafe default settings |
| SEC-010 | Denial-of-service behaviour | Input causes excessive resource use |

Security tests must be performed in controlled environments. The compiler should treat source files and project configuration as untrusted input where appropriate.

---

## 4. Error severity and expected compiler response

Keep **error category** separate from **severity** and **detection stage**.

Suggested severity levels:

| Severity | Meaning | Example |
|---|---|---|
| Fatal | Compiler cannot safely continue | Internal compiler corruption or unrecoverable failure |
| Error | Program violates a language rule | Incompatible assignment |
| Warning | Suspicious code that may be intentional | Unused variable |
| Informational | Useful non-failure information | Optimisation or portability note |

Suggested detection stages:

| Stage | Responsibilities |
|---|---|
| Lexing | Invalid characters and tokens |
| Parsing | Grammar and structural errors |
| Name resolution | Undefined and ambiguous identifiers |
| Semantic analysis | Types, operators, scopes, and language rules |
| Static analysis | Provable defects and suspicious patterns |
| C generation validation | Ensure generated source is structurally valid |
| C compilation | Backend diagnostics and native compilation |
| Linking | Missing or incompatible symbols |
| Runtime | Dynamic checks and failures that cannot be established earlier |
| Test suite | Incorrect behaviour against known requirements |
| Production diagnostics | Unexpected failures in deployed applications |

**Principle:** Detect an error at the earliest stage where it can be established reliably. Do not reject valid programs based only on guesses about programmer intent.

---

## 5. Testing techniques

Use multiple techniques because no single testing method detects every category.

| Technique | Purpose | Example |
|---|---|---|
| Unit testing | Test a small function or component | Addition returns expected value |
| Integration testing | Test components together | Modules and imports work together |
| Regression testing | Prevent known bugs returning | Every fixed bug becomes a permanent test |
| Boundary-value testing | Test limits and edge values | Zero, one, maximum, minimum |
| Negative testing | Confirm invalid programs are rejected | String assigned to integer |
| Property-based testing | Test general invariants over many inputs | Sorting preserves element count |
| Fuzz testing | Generate unexpected inputs | Random source text and expressions |
| Differential testing | Compare independent implementations | Python compiler and future Fusion compiler |
| Metamorphic testing | Check relationships between transformed inputs | Equivalent expressions produce equivalent results |
| Stress testing | Test high resource use | Large arrays and many modules |
| Concurrency testing | Expose scheduling-sensitive defects | Repeated parallel updates |
| Mutation testing | Check whether tests detect introduced defects | Change `+` to `-` and ensure tests fail |
| Static analysis | Find suspicious or provable defects | Unreachable code |
| Sanitizer testing | Detect native memory/undefined behaviour | Run generated C with supported sanitizers |
| Platform testing | Find environment-specific defects | Build on supported operating systems and architectures |

### 5.1 Mutation score

A useful measure of test effectiveness is the mutation score:

```text
Mutation score =
    detected non-equivalent mutants
    ---------------------------------  x 100
    total non-equivalent mutants
```

A mutant is a deliberately introduced code change, such as replacing `+` with `-`. If the test suite does not detect the change, the tests may be missing an important assertion.

Equivalent mutants must be excluded because some code changes do not alter behaviour.

### 5.2 Property-based testing examples

Properties are general rules that should hold for many inputs.

Examples:

- Sorting preserves the number of elements.
- Sorting does not lose or duplicate values.
- Copying a value produces the specified copy semantics.
- A deep copy can be modified without unexpectedly changing the original.
- Encoding and decoding valid text preserves its content.
- For valid integers within the defined range, `a + 0 == a`.
- A map lookup returns the value associated with the inserted key.
- A collection's reported length matches its number of elements.

Properties must respect Fusion's specified overflow, equality, floating-point, ownership, and collection semantics.

---

## 6. Python, C, and Fusion test responsibilities

### 6.1 Python compiler tests

Test the actual compiler implementation, not just the language output.

- Lexer and parser unit tests.
- Syntax tree correctness.
- Scope and symbol-table behaviour.
- Type checking and semantic analysis.
- Diagnostic accuracy and source locations.
- Fusion-to-C translation.
- String and literal escaping.
- Generated identifier uniqueness.
- Generated C determinism.
- Build command construction and error handling.
- Handling of malformed source files.
- Handling of missing modules and invalid project configuration.

A Python compiler test should often inspect both the compiler result and the generated C source.

### 6.2 Generated C tests

- Compile generated C with the supported C compiler(s).
- Treat unexpected compiler warnings as test failures where appropriate.
- Run supported sanitizers in dedicated test configurations.
- Check struct sizes, alignment, and field offsets where relevant.
- Check calling conventions and ABI boundaries.
- Test integer widths and signedness.
- Test memory allocation, cleanup, and error paths.
- Compare runtime results against Fusion's expected semantics.

C's undefined behaviour must not be used as a valid expected result. A generated program that relies on undefined behaviour is a compiler defect or a specification gap that must be resolved.

### 6.3 Fusion language conformance tests

- Valid Fusion programs must compile and behave according to the language specification.
- Invalid Fusion programs must be rejected at the correct stage.
- Diagnostics should identify the correct source location.
- Every implemented feature should have positive, negative, boundary, and regression tests.
- The same language-level test suite must be usable by both the current Python compiler and the future self-hosted compiler.

---

## 7. Differential testing architecture

The goal is to compare results against an independent implementation or oracle. Python and C are not automatically authoritative; the expected result must come from the Fusion specification or a trusted test oracle.

```text
                  Test specification
                         |
                         v
                    Test inputs
                         |
              +----------+----------+
              |                     |
              v                     v
       Expected result        Fusion source
              |                     |
              |                     v
              |              Python compiler
              |                     |
              |                     v
              |                Generated C
              |                     |
              |                     v
              |                 C compiler
              |                     |
              |                     v
              |                Executable
              |                     |
              +----------+----------+
                         |
                         v
                  Compare behaviour
                         |
                 +-------+-------+
                 |               |
                 v               v
               PASS          Investigate
```

When the self-hosted compiler exists, add it as another implementation under test:

```text
Same Fusion test corpus
        |
        +--> Python compiler -> C -> executable
        |
        +--> Self-hosted Fusion compiler -> backend -> executable
        |
        +--> Compare specified observable behaviour
```

Compare observable behaviour such as output, return values, exit status, errors, and defined side effects. Avoid comparing incidental implementation details unless the test specifically targets those details.

---

## 8. Test case file format

Use a consistent machine-readable format so tests can be generated, filtered, executed, and reported automatically.

Example JSON test case:

```json
{
  "id": "TYP-001",
  "name": "Incompatible assignment",
  "category": "TypeErrors",
  "subcategory": "Assignment",
  "severity": "Error",
  "description": "Attempt to assign a string to an integer variable.",
  "language": "Fusion",
  "stage": "SemanticAnalysis",
  "source": "int value = \"Hello\"",
  "expected": {
    "compile": false,
    "link": false,
    "run": false,
    "diagnostic_code": "TYPE_INCOMPATIBLE_ASSIGNMENT"
  },
  "references": {
    "python": "Python permits dynamic assignment; not the Fusion rule.",
    "c": "C has its own conversion and diagnostic rules; not the Fusion rule.",
    "fusion": "Must reject during semantic analysis."
  },
  "tags": [
    "type-checking",
    "negative-test",
    "semantic-analysis"
  ]
}
```

Recommended fields:

| Field | Purpose |
|---|---|
| `id` | Stable unique test identifier |
| `name` | Short descriptive name |
| `category` | Taxonomy category |
| `subcategory` | More specific grouping |
| `severity` | Expected diagnostic severity |
| `description` | What the test verifies |
| `language` | Fusion, Python compiler, generated C, or other |
| `stage` | Expected detection/execution stage |
| `source` | Test source or source-file reference |
| `expected` | Expected compile, link, run, and diagnostic outcomes |
| `diagnostic_code` | Stable diagnostic identifier, when applicable |
| `timeout` | Maximum execution time |
| `platforms` | Applicable platforms |
| `compiler_config` | Required compiler settings |
| `optimization_level` | Required optimization configuration |
| `language_version` | Minimum or exact language version |
| `tags` | Searchable test labels |
| `regression_for` | Original bug/issue identifier, if applicable |

For tests that need multiple files, fixtures, input data, or expected output, use file references rather than forcing everything into one JSON string.

---

## 9. Recommended test suite structure

Keep language conformance tests separate from compiler implementation and backend tests.

```text
tests/
|
|-- language/
|   |-- syntax/
|   |-- names-and-scopes/
|   |-- types/
|   |-- operators/
|   |-- values-and-numerics/
|   |-- functions/
|   |-- control-flow/
|   |-- data-structures/
|   |-- modules/
|   |-- ownership-and-memory/
|   |-- concurrency/
|   |-- runtime/
|   |-- positive/
|   |-- negative/
|   |-- boundaries/
|   `-- properties/
|
|-- compiler-python/
|   |-- lexer/
|   |-- parser/
|   |-- semantic-analysis/
|   |-- code-generation/
|   |-- diagnostics/
|   |-- project-configuration/
|   `-- build-pipeline/
|
|-- generated-c/
|   |-- compilation/
|   |-- abi-and-layout/
|   |-- memory/
|   |-- sanitizers/
|   `-- platform/
|
|-- differential/
|   |-- expected-results/
|   |-- compiler-comparison/
|   `-- backend-comparison/
|
|-- fuzz/
|   |-- lexer/
|   |-- parser/
|   |-- semantic-analysis/
|   `-- end-to-end/
|
|-- regression/
|   `-- <bug-id>/
|
`-- reports/
```

This is a suggested logical layout. Adapt directory names to the existing repository conventions rather than duplicating an established structure.

---

## 10. Required test dimensions for every Fusion feature

Every implemented feature should have a minimum test checklist.

| Test dimension | Question |
|---|---|
| Positive | Does valid, ordinary usage work? |
| Negative | Is invalid usage rejected? |
| Type | Are incompatible types handled correctly? |
| Boundary | Do minimum, maximum, empty, and single-item cases work? |
| State | Does the feature preserve expected state? |
| Memory | Are ownership, copy, lifetime, and cleanup rules respected? |
| Runtime | Does execution behave correctly? |
| Integration | Does it work with related features? |
| Code generation | Is the generated C correct? |
| Regression | Are previously discovered defects still fixed? |
| Configuration | Does behaviour remain correct under supported configurations? |
| Platform | Does it work on supported targets? |
| Optimisation | Does optimized output preserve semantics? |
| Fuzz/property | Does it withstand generated inputs and invariant checks? |

Not every dimension applies to every feature. Mark non-applicable dimensions explicitly with a reason rather than silently omitting them.

---

## 11. Release quality gates

A feature should not be marked complete merely because its example program compiles.

Suggested release gates:

1. All required positive tests pass.
2. All required negative tests fail for the correct reason and at the correct stage.
3. Boundary tests pass.
4. No known regression tests fail.
5. Generated C compiles on supported configurations.
6. Runtime results match the language specification.
7. Memory and sanitizer checks pass where applicable.
8. Optimized and unoptimized builds preserve observable semantics.
9. Property-based tests pass within their defined test budget.
10. Fuzzing produces no unexplained compiler crashes, hangs, or memory-safety failures.
11. Diagnostics are sufficiently accurate and stable for automated testing.
12. Test reports identify skipped, unsupported, and failed cases.

Track these metrics over time:

- Requirements coverage.
- Test pass/fail/skip counts.
- Mutation score.
- Unique defects discovered by fuzzing.
- Regression-test count.
- Compiler crash and hang count.
- Platform/configuration coverage.
- Defects escaping into later development or releases.

Do not use a single percentage as proof that all possible bugs have been caught.

---

## 12. Implementation priorities

A practical implementation order:

### Phase 1 — Foundation

- Establish stable test IDs and the test-case format.
- Separate language tests from Python compiler tests and generated-C tests.
- Add positive and negative test runners.
- Capture compiler exit codes, diagnostics, generated C, and executable output.
- Make every existing bug a regression test.

### Phase 2 — Language correctness

- Expand syntax, name resolution, type, operator, value, and control-flow coverage.
- Add boundary tests for primitive types, strings, arrays, collections, and functions.
- Define expected behaviour in the Fusion language specification before asserting it in tests.

### Phase 3 — Backend correctness

- Validate generated C.
- Add ABI, struct-layout, memory, and sanitizer tests.
- Test compiler configuration and platform variations.
- Compare optimized and unoptimized builds.

### Phase 4 — Advanced defect detection

- Add property-based testing.
- Add differential testing.
- Add fuzzing for source input and compiler stages.
- Add mutation testing to evaluate test-suite strength.
- Add stress and concurrency testing as those language features become available.

### Phase 5 — Self-hosting transition

- Preserve the language conformance suite unchanged wherever possible.
- Run the same conformance tests against the Python compiler and self-hosted compiler.
- Add compiler-specific tests for the self-hosted implementation.
- Compare observable results and diagnostics.
- Keep backend-specific tests separate where the backends differ.
- Do not remove Python compiler regression tests until the Python backend is retired or deliberately placed into maintenance mode.

---

## 13. Design principles

1. **The Fusion specification is authoritative.** Python and C behaviour must not accidentally define Fusion semantics.
2. **Separate language defects from compiler implementation defects.** A correct language rule can still be implemented incorrectly.
3. **Test the whole pipeline.** A correct parser does not guarantee correct generated C or executable behaviour.
4. **Detect errors early where reliable.** Use semantic analysis for provable type errors and runtime checks for genuinely dynamic conditions.
5. **Keep diagnostics testable.** Prefer stable diagnostic codes over matching entire human-readable messages.
6. **Every fixed bug becomes a regression test.**
7. **Test the tests.** Use mutation testing and independent oracles to find weak assertions.
8. **Do not confuse compilation success with program correctness.**
9. **Keep backend-specific behaviour isolated.** This makes the future self-hosted transition easier.
10. **Do not silently change language semantics.** Changes require specification updates and corresponding test changes.

---

## 14. Definition of done

A Fusion feature is ready to be marked complete when:

- Its intended behaviour is documented.
- Valid usage is covered by positive tests.
- Invalid usage is covered by negative tests.
- Relevant boundaries and edge cases are tested.
- The Python compiler implements the documented semantics correctly.
- Generated C is valid and preserves those semantics.
- The resulting executable passes expected-output and runtime tests.
- Relevant memory, integration, and platform tests pass.
- Regression tests are added for defects found during development.
- Known limitations and non-applicable test dimensions are documented.

When the self-hosted compiler is introduced, it must satisfy the same language-level definition of done.

---

## 15. Final recommendation

Maintain two related documents:

- **`ERROR_TAXONOMY.md`** — the classification of defects and their identifiers.
- **`TESTING_SPECIFICATION.md`** — how Fusion, the Python compiler, generated C, and executables are tested.

Link both from the main Fusion development documentation and the feature-tracking document.

The taxonomy describes what can go wrong. The testing specification describes how to detect it. Keeping those responsibilities separate will make the system easier to expand as Fusion gains generics, services, advanced memory management, units, concurrency, and eventually a self-hosted compiler.
