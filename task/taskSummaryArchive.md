# Fusion Compiler - Post-MVP Task Archive

**Purpose:** Completed post-MVP task sections (Tasks 5+), moved out of `../taskSummary2.md`
to keep that file small - see `CLAUDE.md` Rule 3 for the archiving policy.
**See:** `../taskSummary2.md` for active/incomplete tasks, the Overall Progress table, and
Working Notes (session history). This file only holds finished task detail - sub-tasks,
success criteria, and deliverables - for reference.
**Related:** `taskSummary.md` (this same folder) archives the earlier MVP tasks (Tasks 1-4).

---

## TASK 5: Project Cleanup & Organization

**Goal:** Organize project files into proper structure
**Status:** Complete
**Priority:** CRITICAL (must complete before any new features)
**Estimated Effort:** 1-2 hours
**Actual Effort:** ~30 minutes

### Sub-tasks:

#### 5.1: Move taskSummary.md to Archive
- [x] Move d:/Dropbox/Fusion/taskSummary.md → d:/Dropbox/Fusion/task/taskSummary.md
- [x] Update CLAUDE.md references (already done)
- [x] Add note in task/taskSummary.md header: "ARCHIVED - See ../taskSummary2.md for current tasks"

#### 5.2: Move Verification Script
- [x] Move d:/Dropbox/Fusion/verify_examples.py → d:/Dropbox/Fusion/tests/verify_examples.py
- [x] Update any import paths if needed
- [x] Test script still works after move

#### 5.3: Organize Documentation
- [x] Move d:/Dropbox/Fusion/verification_report.md → d:/Dropbox/Fusion/files/verification_report.md
- [x] Create files/reports/ subdirectory for future reports
- [x] Move verification_report.md to files/reports/

#### 5.4: Update Path References
- [x] Update README.md with new file locations
- [x] Update main.py if it references moved files
- [x] Update any test files that reference verify_examples.py

#### 5.5: Verify Nothing Broke
- [x] Run `python -m pytest tests/` to ensure all tests still pass
- [x] Run `python tests/verify_examples.py` to ensure verification works
- [x] Document any issues found

**Success Criteria:**
- All files in proper locations
- All path references updated
- All tests still passing
- No broken imports

**Deliverables:**
- Clean project structure
- Updated documentation
- Test run confirmation

---

## TASK 6: Verification & Bug Fixes

**Goal:** Verify compiler works correctly and fix any issues found
**Status:** Complete
**Priority:** CRITICAL
**Estimated Effort:** 4-5 hours

### Current Verification Results:

From user's PowerShell testing:
- calculator.exe: "Sum: 15, Diff: 5, Prod: 50" - WORKS
- factorial.exe: "Factorial of 5 is 120" - WORKS
- hello_world.exe: "Hello, World!" - WORKS
- max_three.exe: "Maximum of 10, 25, 15 is 25" - WORKS
- sum_array.exe: "Sum of 1 to 10: 55" - WORKS
- fizzbuzz.exe: Only shows "Fizz", "Buzz", "FizzBuzz" - MISSING NUMBERS

### Issues Identified by Claude Opus Review:

1. **FizzBuzz Bug - ROOT CAUSE FOUND:**
   - String interpolation `print("{i}")` generates `printf("\n")` instead of `printf("%d\n", i)`
   - Code generator strips `{i}` but doesn't insert variable into printf
   - Bug is in src/codegen/ string interpolation handling

2. **Incomplete Cleanup from Task 5:**
   - 5 stale test files in root (should be in tests/ or deleted)
   - 1 debug file in root (debug_lexer.py)
   - 2 empty folders (Compiler/, Specification/)
   - 12 documentation files in root (could organize to files/)

3. **taskSummary2.md Stale Entry:**
   - Line 410 says "Await user approval for Task 5"
   - Should say "Begin Task 6 - Investigate FizzBuzz bug"

### Sub-tasks:

#### 6.0: Pre-Verification Cleanup (From Opus Review)
- [x] Identified 5 "test" files are actually DEBUG SCRIPTS (not stale tests)
  - test_trace_pos_changes.py patches Lexer.pos property globally
  - test_patch_operator.py patches lexer methods
  - Cannot be in tests/ or pytest collects them and breaks 290 tests
- [x] Created debug/ folder for debugging scripts
- [x] Moved 6 debug scripts to debug/:
  - test_lexer_simple.py
  - test_specific_case.py
  - test_detailed_trace.py
  - test_trace_pos_changes.py
  - test_patch_operator.py
  - debug_lexer.py
- [x] Updated pytest.ini to ignore debug/ folder
- [ ] Delete empty folders: Compiler/, Specification/ (REQUIRES USER)
- [x] Create files/reviews/ directory
- [x] Move AI review files to files/reviews/:
  - ClaudeOpusReview.md
  - ChatGptFusionSummary.md
  - Gemini3ProReview.md
  - GeminiReview.md
- [x] Update taskSummary2.md "Next Action" (already done)
- [x] Run pytest to ensure nothing broke (1,041 passed, 10 skipped)

#### 6.1: Investigate FizzBuzz Issue
- [x] Read examples/fizzbuzz.fusion source code
- [x] Examine generated C code for fizzbuzz
- [x] Identified ROOT CAUSE: Lexer bug in parse_string_interpolation()
  - For "{i}", lexer returned: [('INTERP_VAR', 'i')]
  - Should return: [('STRING_PART', ''), ('INTERP_VAR', 'i'), ('STRING_PART', '')]
  - Parser expects N+1 STRING_PART entries for N interpolations
  - Codegen loops over parts[], but parts=[] → no format specifiers added
- [x] Bug location: src/lexer/literals.py lines 200-204 and 250-252
- [x] Document findings

#### 6.2: Fix FizzBuzz Issue
- [x] Fixed src/lexer/literals.py:
  - Line 202: Always append STRING_PART before interpolation (even if empty)
  - Line 251: Always append final STRING_PART (even if empty)
- [x] Updated 10 failing tests in test_literals.py to expect new format
- [x] Re-compiled fizzbuzz.fusion → generates correct printf("%d\n", i)
- [x] Ran fizzbuzz.exe → correct output: 1, 2, Fizz, 4, Buzz, Fizz, 7, 8, ...
- [x] All 1,041 tests passing, 10 skipped

#### 6.3: Define Expected Outputs
- [x] calculator.fusion: "Sum: 15\nDiff: 5\nProd: 50"
- [x] factorial.fusion: "Factorial of 5 is 120"
- [x] fizzbuzz.fusion: First 15 lines (1, 2, Fizz, 4, Buzz, ..., FizzBuzz)
- [x] hello_world.fusion: "Hello, World!"
- [x] max_three.fusion: "Maximum of 10, 25, 15 is 25"
- [x] sum_array.fusion: "Sum of 1 to 10: 55"
- [x] Updated verify_examples.py with all expected outputs
- [x] Ran verification: 6/6 examples compile, run, and match expected output

#### 6.4: Update verify_examples.py
- [x] Update expected_outputs dictionary with correct values (completed in 6.3)
- [x] Existing output comparison logic works correctly
- [x] Newline handling already implemented (strips trailing whitespace)

#### 6.5: Re-run Full Verification
- [x] Run python tests/verify_examples.py
- [x] Verify all 6 examples compile (6/6 success)
- [x] Verify all 6 examples run (6/6 success)
- [x] Verify all 6 outputs match expectations (6/6 success)
- [x] Generate new verification_report.md (saved to files/reports/)

#### 6.6: Review Generated C Code Quality
- [x] Check calculator.c for correctness - PASS
  - Forward declarations: Correct
  - Function implementations: Correct
  - String interpolation: Working (printf with %d)
  - Return values: Correct
- [x] Check factorial.c for recursion handling - PASS
  - Base case (n <= 1): Correct
  - Recursive case: Correct
  - Tail recursion could be optimized but works correctly
- [x] Check fizzbuzz.c for loop and conditionals - PASS
  - While loop: Correct
  - Nested if/else: Correct logic
  - String interpolation: FIXED (printf("%d\n", i) working)
- [x] Check hello_world.c, max_three.c, sum_array.c - PASS
  - hello_world: Simple printf working
  - max_three: Multiple arguments in printf working (%d, %d, %d, %d)
  - sum_array: For loop correct, printf with %d working
- [x] Document code quality issues:
  - **Minor style observations (not bugs):**
    - Excessive parentheses around expressions: (a + b), ((i % 15) == 0)
    - All headers included even when unused (math.h, string.h)
    - Assignment statements unnecessarily wrapped: i = (i + 1)
  - **Overall assessment: EXCELLENT**
    - All code functionally correct
    - Consistent code generation patterns
    - No bugs or errors found
    - All 6 examples compile and run successfully

**Success Criteria:**
- All examples compile successfully
- All examples run without crashes
- All outputs match expected results
- Generated C code is clean and correct

**Deliverables:**
- Fixed FizzBuzz example
- Updated verify_examples.py with correct expectations
- New verification report (all passing)
- C code quality assessment

---

## TASK 7: Git Integration & GitHub Setup

**Goal:** Set up version control and remote backup
**Status:** Complete ✅
**Priority:** HIGH
**Estimated Effort:** 1-2 hours
**Actual Effort:** ~45 minutes

### Sub-tasks:

#### 7.1: Create .gitignore
- [x] Add Python cache files: `__pycache__/`, `*.pyc`, `.pytest_cache/`
- [x] Add compiled executables: `*.exe`, `*.o`, `*.out`
- [x] Add temporary files: `*.c` (generated C code), `*.tmp`
- [x] Add IDE files: `.vscode/`, `.idea/`
- [x] Do NOT ignore: examples/*.fusion, tests/*.py, src/*.py

#### 7.2: Initialize Local Repository
- [x] Run `git init` in project root
- [x] Run `git add .` (respecting .gitignore)
- [x] Create initial commit: "Initial commit - Fusion compiler MVP complete"
- [x] Verify git status is clean

#### 7.3: Create GitHub Repository
- [x] User creates GitHub repo (name: "fusion-lang" or similar)
- [x] User provides repo URL
- [x] Add remote: `git remote add origin <URL>`
- [x] Push to GitHub: `git push -u origin main`

#### 7.4: Verify Remote Backup
- [x] Check GitHub web interface
- [x] Verify all files uploaded
- [x] Verify .gitignore working (no .exe, __pycache__, etc.)
- [x] Create README.md section about contributing

**Success Criteria:**
- ✅ Git repository initialized
- ✅ All source code committed
- ✅ Remote backup on GitHub
- ✅ Clean git history

**Deliverables:**
- ✅ .gitignore file (excludes .exe, .c, cache, IDE files)
- ✅ Initial git commit (e62d2cf - MVP complete)
- ✅ GitHub repository: https://github.com/EmileAvatar/fusion-lang
- ✅ Backup verification (all files uploaded, .gitignore working)
- ✅ Comprehensive README.md with Contributing section, AI transparency, MIT License

---

## TASK 8: Language Features - const Keyword

**Goal:** Add const variable support
**Status:** Complete ✅
**Priority:** MEDIUM
**Estimated Effort:** 4-6 hours
**Actual Effort:** ~5 hours across sessions

### Sub-tasks:

#### 8.1: Lexer - Add CONST Token
- [x] Add CONST to TokenType enum in src/lexer/token.py
- [x] Add 'const' to keywords.py keyword table
- [x] Write tests for CONST token recognition
- [x] Verify lexer tokenizes const correctly

#### 8.2: Parser - Parse const Declarations
- [x] Update parse_statement() to recognize const
- [x] Modify VarDeclStmt AST node to include is_const flag
- [x] Handle const initialization requirement (const must have initializer)
- [x] Write parser tests for const declarations
- [x] Test error: `const int x;` (no initializer) should fail

#### 8.3: Semantic Analyzer - Validate const
- [x] Add const validation in NameResolver
- [x] Ensure const variables are initialized
- [x] Add const assignment checking in TypeChecker
- [x] Error on reassignment: `const int x = 5; x = 10;` should fail
- [x] Write semantic tests for const violations

#### 8.4: Code Generator - Generate const C Code
- [x] Update visit_VarDeclStmt to emit `const` keyword
- [x] Example: `const int x = 5;` → `const int x = 5;`
- [x] Test generated C code compiles with GCC
- [x] Verify GCC catches const violations

#### 8.5: Integration Testing
- [x] Unskip 2 const tests in test_semantic_integration.py
- [x] Run all tests, ensure they pass
- [x] Create example program using const
- [x] Add const example to examples/

#### 8.6: Documentation
- [x] Update fusion-language-spec.md with const keyword (fixed stale `name: type` syntax to
      match implementation, noted local-only scope, no type inference yet)
- [x] Update CLAUDE.md to remove "const not implemented" note (moved to Current Features;
      Known Limitations now says function-scoped-only instead of "not implemented")
- [x] Add const to README.md features list (already done in Session 21 - verified present)
- [x] Update EBNF grammar with const syntax (already done - verified `variable_declaration`
      in fusion.ebnf already had the `"const" type_name identifier "=" expression` production)

#### 8.7: Verification
- [x] Run python -m pytest tests/ (1057 passed, 8 skipped - all green)
- [x] Run python tests/verify_examples.py (7/7 compile, run, and match - const_demo had no
      expected-output entry, added one to tests/verify_examples.py so it's actually checked
      instead of silently skipped)
- [x] Compile and run const example (examples/const_demo.exe runs correctly)
- [x] Update taskSummary2.md with completion (this edit)

#### 8.8: Git Commit
- [x] git add (scoped to docs/verification files - CLAUDE.md, README.md,
      fusion-language-spec.md, verification_report.md, taskSummary2.md,
      verify_examples.py; Notes/ deletions and the untracked HIDL move were left for a
      separate commit since they're unrelated to const)
- [x] git commit - `3e67816` "docs: Close out Task 8.6-8.8 - const keyword documentation
      and verification" (message broadened from the original placeholder to describe what's
      actually in the diff)
- [x] git push origin main - pushed, fast-forward, no conflicts

**Success Criteria:**
- const keyword recognized by lexer
- const declarations parsed correctly
- const violations detected in semantic analysis
- const emitted in generated C code
- All tests passing (including unskipped const tests)

**Deliverables:**
- const keyword implementation
- 2 previously skipped tests now passing
- Example program using const
- Updated documentation
- Git commit

---

## TASK 9: Language Features - Array Support

**Goal:** Add basic array types and operations
**Status:** Complete ✅ (v1 scope - fixed-size, local-variable arrays; see Task 14 for the
deferred nullable-array/safe-navigation follow-on)
**Priority:** MEDIUM
**Estimated Effort:** 8-10 hours
**Actual Effort:** ~1 session (2026-09-13), after Task 12's Core Typed AST unblocked it

**Recommendation satisfied (2026-09-13):** the 2026-08-04 architecture review recommended doing
Task 12 (Typed AST) before or alongside this task, so array codegen wouldn't inherit the
"codegen guesses the type" problem `print()`/string interpolation had. Task 12.1-12.4 unblocked
this cleanly - array indexing and `len()` read `inferred_type` directly, no guessing.

**Scope decision (2026-09-13):** mid-planning, the user asked for `arr.length` with null-aware
behavior (`arr?.length`) alongside `len(arr)`. That turned out to require a real nullable-
reference-type design (fixed-size C arrays can't be null), a new `.`/`?.` parser feature
(doesn't exist at all yet), and a compile-time null-flow-analysis pass - a language-wide
feature, not a small addition, and exactly the kind of thing Task 12.7's deferred memory-model
work exists to settle first. User agreed to ship plain non-nullable arrays now and track that
work separately - see **Task 14** below.

### Sub-tasks (all complete):

#### 9.1: Design Array Syntax - COMPLETE
- [x] Array declaration: `int[] arr = [1, 2, 3]` (size inferred) or `int[5] arr` (explicit
      size, zero-initialized) or both together (must agree)
- [x] Array indexing: `arr[0]`, `arr[i]` (read and write)
- [x] Array size: `len(arr)` - a builtin function, like `print()`/`range()`; `arr.length` was
      the other option on the table but requires general member-access parsing that doesn't
      exist yet (see Task 14) - not worth building just for this one property
- [x] Documented in `files/fusion-language-spec.md` (new "Arrays" section) and
      `files/fusion.ebnf` (annotated the existing array grammar with what's actually
      implemented vs. still aspirational)
- [x] User approved the syntax and the v1/deferred scope split (2026-09-13)

#### 9.2: Lexer - Array Tokens - COMPLETE (already existed)
- [x] `LBRACKET`/`RBRACKET` were already in `TokenType` and already tokenized by the lexer
      (`src/lexer/operators.py`) - nothing to add here

#### 9.3/9.4: Parser - Array Types, Literals, Indexing - COMPLETE
- [x] `parse_type()` (`src/parser/parser.py`) recognizes `int[]`/`int[5]` after a primitive
      type; rejects multi-dimensional (`int[][]`) and non-literal sizes (`int[n]`) with a
      clear `ParserError`
- [x] New `ArrayType(element_type, size)` TypeNode, `ArrayLiteralExpr(elements)`, and
      `IndexExpr(array, index)` AST nodes in `src/parser/ast_nodes.py`
- [x] Array literals `[1, 2, 3]` (trailing comma allowed) parsed in `parse_primary()`
- [x] Indexing `arr[i]` parsed as a postfix operator in `parse_call()` (renamed in spirit to
      "postfix" - now handles both `(...)` calls and `[...]` indexing in one chained loop,
      matching the EBNF's `postfix` production); array-element assignment (`arr[i] = v`)
      needed no extra parser work - it already falls out of the existing
      expression-then-check-for-`=` statement path
- [x] `src/semantic/name_resolver.py` updated to resolve names inside array literals/indexing

#### 9.5: Semantic Analyzer - Array Type Checking - COMPLETE
- [x] `ArrayType` added to `types_equal`/`types_compatible`/`type_to_string` in
      `type_checker.py` (element-type compatibility with existing numeric promotion, plus
      size matching)
- [x] `visit_ArrayLiteralExpr`: infers element type across all elements (promotes
      int/float/double like binary expressions already do), errors on inconsistent
      non-numeric types
- [x] `visit_IndexExpr`: errors on indexing a non-array, errors if the index isn't `int`
- [x] `visit_VarDeclStmt` extended (`_check_array_var_decl`): resolves the array's size from
      an explicit `[N]`, an initializer's element count, or both (must agree); errors if
      neither is given
- [x] `visit_AssignmentStmt` split into identifier- and index-target paths
      (`_check_identifier_assignment`/`_check_index_assignment`): rejects whole-array
      reassignment (`arr = [...]` after declaration - not supported, see Deliverables),
      enforces const on array elements, checks element type compatibility
- [x] `len()` registered as a builtin (`name_resolver.py`) and special-cased in
      `visit_CallExpr` (accepts exactly one array argument, any element type - the type
      system has no generics, so this mirrors how `range()` is already special-cased)
- [x] Arrays rejected as function parameters/return types in `register_function`, with a
      clear error rather than silently miscompiling (deferred - see Deliverables)
- [x] Bounds checking: explicitly NOT implemented (documented limitation, matches how C
      itself behaves - deferred, not a v1 blocker)
- [x] 22 new semantic tests in `tests/test_array_semantic.py`

#### 9.6: Code Generator - Generate Array C Code - COMPLETE
- [x] `map_type()` maps `ArrayType` to its element's C type; `visit_VarDeclStmt` special-cases
      `ArrayType` to emit real C array declarators (size after the name - `int arr[3]`, not
      `int[3] arr`), zero-initializing (`= {0}`) when there's no literal
- [x] `visit_ArrayLiteralExpr` emits a C brace-initializer (`{1, 2, 3}`) - only valid in C as
      an initializer, which is the only place semantic analysis allows an array literal to
      appear (whole-array reassignment and array arguments are both rejected earlier)
- [x] `visit_IndexExpr` emits plain C indexing (`arr[i]`), valid as both an rvalue and an
      assignment lvalue; `visit_AssignmentStmt` generalized from `target.name` to
      `self.visit(target)` so index-target assignment works through the same code path
- [x] `len(arr)` compiles directly to the array's resolved size as an integer literal (no
      runtime call at all) - sizes are always known at compile time in v1
- [x] Dynamic arrays (`malloc`): explicitly NOT implemented - fixed-size only, documented
      limitation, not a v1 blocker
- [x] 8 new codegen tests in `tests/test_array_codegen.py`, including a full GCC
      compile-and-run round trip

#### 9.7: Integration & Examples - COMPLETE
- [x] `examples/arrays_demo.fusion` - literal/explicit-size declarations, element
      read/write, `len()`, and arrays as local variables inside a helper function
- [x] Compiled and ran manually (verified real runtime output), then added to
      `tests/verify_examples.py`'s expected outputs
- [x] `python tests/verify_examples.py`: 8/8 compile, run, and match

#### 9.8: Documentation & Commit - COMPLETE
- [x] `files/fusion-language-spec.md`: new "Arrays" section (implemented vs. deferred, with
      cross-references to the existing "Array Safe Navigation"/"Null Safety" sections that
      already describe the nullable design Task 14 will build toward)
- [x] `files/fusion.ebnf`: annotated `array_type`, `array_literal`, and `postfix` with what's
      actually implemented vs. still aspirational
- [x] `CLAUDE.md`: added to Current Features/Known Limitations, added a Quick Syntax
      Reference example
- [x] `README.md`: Features, Example Programs, Development Status, and Test Results sections
      updated; corrected test-count drift left over from Task 12 (Code Generation Tests was
      still showing 126, three short of the actual 129 after Task 12's own new tests - fixed
      to the current 137 while updating this line anyway)
- [x] Git commit and push - `47e5116` "feat: Task 9 - fixed-size array support (v1)"

**Success Criteria:**
- [x] Array syntax defined and documented
- [x] Arrays parse correctly (22 semantic + 8 codegen tests, plus manual error-case
      verification of all 7 rejection paths: whole-array reassignment, const violation, size
      mismatch, element type mismatch, non-array indexing, missing size, array parameters)
- [x] Array type checking works
- [x] Arrays compile to C code (verified with a real GCC compile + run, not just unit tests)
- [x] Example program works

**Deliverables:**
- Array type implementation (`ArrayType`/`ArrayLiteralExpr`/`IndexExpr`, fixed-size,
  local-variable-only, single-dimension)
- `len()` builtin, resolved at compile time
- Array example program (`examples/arrays_demo.fusion`)
- Documentation (language spec, EBNF, CLAUDE.md, README)
- Git commit
- **Explicitly deferred, not delivered here**: arrays as function parameters/return types,
  multi-dimensional arrays, non-literal array sizes, whole-array reassignment, dynamic/resizable
  arrays, bounds checking, and everything nullability-related (`.length`, `?.length`, `?[i]`,
  compile-time null-flow analysis) - see Task 14

---

## TASK 12: Compiler Architecture Hardening (Typed AST & Codegen Refactor)

**Goal:** Close the gap where the C code generator guesses types instead of being told them,
before arrays/classes/generics get built on top of that gap.
**Status:** COMPLETE (2026-09-13) - all 12 sub-tasks done: Typed AST (12.1-12.4, 12.9), C
codegen module split (12.5), block-level scoping (12.6), memory model semantics (12.7), docs
sync (12.8), project configuration system (12.12), and two deliberately-deferred design
decisions recorded with rationale (Fusion IR layer, 12.10; stdlib runtime lowering, 12.11)
**Priority:** HIGH (was recommended before Task 9 - now satisfied for Task 9's purposes)
**Actual Effort:** ~2 sessions (2026-09-13) across the Core Typed AST work and this session's
completion of the remaining 8 sub-tasks
**Source:** External review of repo architecture, lexer, parser, semantic analyzer, C backend,
and commit history. Full text archived at `Notes/02/notes.md`.

### Why this task exists

The review's central finding: semantic analysis validates code but doesn't hand the code
generator enough information, so `CCodeGenerator` currently guesses C types/format specifiers
(e.g. `print()` defaulting non-string args to `%s`, interpolation defaulting to `%d`). That
already caused the FizzBuzz bug fixed in Task 6.2. The review recommends fixing this at the
architecture level - a Typed AST - rather than patching individual symptoms, before array/class/
generic work multiplies the number of places that guess wrong.

### Sub-tasks

#### 12.1: Typed AST Design - COMPLETE
- [x] Add `inferred_type` field to expression AST nodes - not a shared `Expr` base class as
      originally proposed (Python dataclass field-ordering rules make a defaulted field on a
      common base incompatible with subclasses adding their own required fields); instead each
      of the 7 expression classes (`LiteralExpr`, `IdentifierExpr`, `BinaryExpr`, `UnaryExpr`,
      `CallExpr`, `LambdaExpr`, `InterpolatedStringExpr`) carries its own trailing
      `inferred_type: Optional[TypeNode] = None` field
- [x] Decided: lives directly on the AST node (mutated in place), not a side-table - the same
      AST object already flows parser -> semantic analyzer -> codegen unmodified (verified via
      main.py), so this needed no pipeline changes to work
- [x] Design recorded here and in code docstrings (src/parser/ast_nodes.py) rather than a
      separate ADR file - didn't need one, the design followed directly from Python/pipeline
      constraints, not an open judgment call
- [x] User approved the approach (2026-09-13) before implementation began

#### 12.2: Semantic Analyzer - Populate Type Information - COMPLETE
- [x] `TypeChecker` already computed the correct type for every expression while validating it
      - it was just discarded. Fix was one hook in `TypeChecker.visit()`'s dispatcher: after
      computing the result, if the node has an `inferred_type` attribute, write the result onto
      it. Centralized in one place rather than editing all 7 `visit_XxxExpr` methods individually.
- [x] Covers every expression type that flows through `visit()`, including inside
      `InterpolatedStringExpr` segments (literals, identifiers, binary/unary expressions, calls)
- [x] Updated semantic test asserting `inferred_type` is set correctly
      (`test_interpolated_string_type` in tests/test_type_checker.py)

#### 12.3: Codegen - Consume Type Information Instead of Guessing - COMPLETE
- [x] Added `_format_specifier_for_expr()` in c_generator.py: reads `inferred_type`, maps
      int->%d, float/double->%f, string->%s, char->%c, bool->%d
- [x] Removed "for MVP, assume string" (`_generate_print_call`'s %s fallback) and "for MVP,
      use %d for most things" (both interpolation format-string builders) - all three now call
      the shared helper instead
- [x] If `inferred_type` is missing/unrecognized, raises `NotImplementedError` with a clear
      internal-compiler-error message instead of silently guessing - matches the existing
      `generic_visit` error convention already used elsewhere in both TypeChecker and
      CCodeGenerator
- [x] Regression tests added: `test_interpolation_uses_actual_type_not_always_d` (float/string
      via interpolation), `test_print_bare_non_string_uses_actual_type` (direct print() arg),
      `test_interpolation_missing_inferred_type_raises` (missing-type error path) - all in
      tests/test_codegen_expressions.py
- [x] Verified for real (not just unit tests): compiled an ad-hoc snippet interpolating
      float+bool+string together - generated
      `printf("Pi is %f, flag is %d, name is %s\n", pi, flag, name)` and ran correctly.
      Before this fix it would have generated `%d` for all three - float reinterpreted as int,
      string pointer printed as a raw integer

#### 12.4: InterpolatedString AST Refactor - COMPLETE
- [x] Replaced parallel `parts: List[str]` / `expressions: List[ASTNode]` arrays with a single
      ordered `segments: List[StringTextPart | StringExprPart]` list on `InterpolatedStringExpr`
- [x] Root cause was one step earlier than the review described: the lexer already emits a
      safe, ordered, tagged sequence (`[('STRING_PART', ...), ('INTERP_VAR', ...), ...]`); the
      parser was the one deliberately splitting that into two parallel arrays. Fix keeps the
      parser's job as "carry the order over," not "reconstruct it later."
- [x] Updated all consumers to the new shape: `ast_nodes.py` (new `StringTextPart`/
      `StringExprPart` classes), `parser.py` (rewrote `parse_interpolated_string_from_parts`;
      also deleted `parse_interpolated_string`, a dead method referencing a JSON shape
      - `token.interpolation` - that's never populated and was never called from anywhere),
      `name_resolver.py`, `type_checker.py`, `c_generator.py` (also de-duplicated
      `visit_InterpolatedStringExpr` and `_generate_interpolated_print`, which were
      near-identical, into one shared `_build_interpolation_format()` helper)
- [x] Re-ran lexer/parser/codegen interpolation tests - updated ~30 call sites across
      tests/test_ast_nodes.py, tests/test_type_checker.py, tests/test_codegen_expressions.py to
      the new segment shape (tests/test_parser_expressions.py's interpolation tests were
      already commented out/dead before this change - left as-is, out of scope here)

#### 12.5: C Codegen Module Split - COMPLETE
- [x] Extracted `c_types.py`: `TypeMapperMixin` with `map_type()`. Kept as a mixin (not a
      standalone function) because it recurses via `self.map_type(...)` for
      `FunctionType`/`ArrayType`, and `tests/test_codegen_infrastructure.py` calls
      `generator.map_type(...)` directly as an instance method
- [x] Extracted `c_names.py`: a plain `mangle_function_name(name)` function (no generator
      state needed) - `CCodeGenerator._mangle_function_name` is now a one-line delegate,
      kept so internal call sites didn't need touching
- [x] Extracted `c_runtime.py`: `RuntimeLoweringMixin` with `_FORMAT_SPECIFIERS`,
      `_format_specifier_for_expr`, `_generate_print_call`, `_generate_len_call`,
      `visit_InterpolatedStringExpr`, `_generate_interpolated_print`,
      `_build_interpolation_format` - a mixin because every method calls `self.visit(...)`,
      and `tests/test_codegen_expressions.py` calls `visit_InterpolatedStringExpr`/
      `_generate_interpolated_print` directly on generator instances
- [x] `CCodeGenerator(TypeMapperMixin, RuntimeLoweringMixin)` - public API (the class name,
      every method name and signature) is completely unchanged; this is purely an internal
      reorganization
- [x] Verified: full suite still 1090 passed, 8 skipped (identical to before the split, no
      count change since no test was added or removed - purely a refactor);
      `verify_examples.py` still 8/8. `c_generator.py`: 962 -> 773 lines (189 lines moved to
      the 3 new files, which add ~110 lines net of new module-level docstrings/cross-refs)

#### 12.6: Scoping Decision - COMPLETE (implemented, not just an ADR)
- [x] **Decision: switched to block-level (lexical) scoping.** User chose this after
      weighing the tradeoffs (RAII/ownership clarity for the upcoming Task 12.7 memory
      model vs. function-scoping's simpler mental model) - see the presented tradeoffs in
      this session's conversation.
- [x] **This turned out to fix a real, live bug, not just a style preference.** Verified by
      compiling `if cond { int x = 10 } print(x)`: semantic analysis said "no errors"
      (function-scoping), but the generated C failed with `gcc: 'x' undeclared` - C's own
      `{ }` braces are natively block-scoped, so the compiler was accepting programs it
      could never actually finish compiling. This was independent confirmation the
      decision was correct, not just architecturally nicer for later.
- [x] Implemented (not deferred as a paper-only ADR, since fixing the bug required real
      code): `BlockStmt`/`ForStmt` gained a `scope` field (Any-typed to avoid a circular
      import with `symbol.py`); `SymbolTable.enter_existing_scope()` lets a later pass
      reuse a scope an earlier pass already populated (Scope.parent is a fixed object
      reference, so lookup_recursive works correctly through reused scopes regardless of
      which pass is walking); `NameResolver.resolve_block()`/`resolve_for()` create a new
      child scope per block/loop and store it on the node; `TypeChecker.visit_BlockStmt()`
      reuses that exact scope (falls back to a fresh one if unset, for isolated unit tests
      that construct AST fragments without running NameResolver first)
- [x] **One real nuance, verified against actual GCC before assuming it**: a function's
      own top-level body must share its parameter scope directly, not nest a new scope
      below it - redeclaring a parameter name at the top level of a C function body is
      itself a C error ('redeclared as different kind of symbol'), confirmed by compiling
      a minimal C repro. `resolve_block()` takes a `new_scope` flag (default True); the
      two call sites that resolve a function's own top-level body
      (`NameResolver.resolve_function` and `semantic_analyzer.py`'s inline orchestration)
      pass `new_scope=False`. For-loop bodies do get their own nested scope below the
      loop-variable's scope - also verified against GCC (a for-body CAN shadow its own
      loop variable in real C).
- [x] **Found and fixed a second, related bug while implementing this**:
      `control_flow_validator.py`'s `validate_conditions()` redundantly re-visits every
      if/while condition via the type checker *after* the main type-checking walk has
      already unwound its scopes - under block scoping this made loop-variable references
      inside conditions fail ("Undefined variable: 'i'") even though the same condition
      had already type-checked correctly the first time. Fixed by having
      `validate_conditions()` re-enter the relevant `.scope` for `ForStmt`/`BlockStmt`
      nodes (falling back to no scope change when `.scope` is unset, preserving its
      existing behavior for the standalone `ControlFlowValidator` unit tests that never
      run `NameResolver` first).
- [x] Updated 5 existing tests that asserted the old function-scoping behavior (their
      names/docstrings described exactly what changed):
      `test_inner_scope_shadows_outer_scope`, `test_variable_not_visible_outside_scope`,
      `test_shadowing_resolution_inner_wins`, `test_variable_in_if_branch_not_visible_outside`
      (all in `tests/test_name_resolver.py`), and `test_variable_shadowing` (in
      `tests/test_semantic_integration.py`)
- [x] Added 6 new regression tests in `tests/test_end_to_end.py` covering: real shadowing
      producing correct runtime output (`test_block_scoping_shadowing_actually_works`),
      the original bug pattern now correctly rejected
      (`test_block_scoping_rejects_use_after_block`,
      `test_block_scoping_rejects_use_after_for_loop`,
      `test_block_scoping_for_loop_variable_out_of_scope_after_loop`), and the
      parameter-redeclaration nuance
      (`test_block_scoping_local_cannot_redeclare_parameter`)
- [x] Verified for real: compiled and ran the shadowing case (`int x=10; if true {int
      x=20; print(x)} print(x)`) - correct output `Inner: 20` / `Outer: 10`; compiled the
      original bug case and confirmed it now fails cleanly at the Fusion semantic-analysis
      stage instead of with a confusing raw GCC error
- [x] Full suite: 1095 passed, 8 skipped (up from 1090 - 6 new tests, 5 modified, none
      weakened). `verify_examples.py`: 8/8 (none of the 8 examples relied on the old,
      buggy cross-block visibility)
- [x] **Known follow-up, not fixed here**: `LambdaExpr` with a `BlockStmt`-style body (as
      opposed to a single-expression body) doesn't get its parameter scope reused
      correctly by `TypeChecker` under this change - `NameResolver.resolve_lambda`
      resolves the block's statements inline without going through `resolve_block`, so the
      block's `.scope` is never set. Not fixed because no current test exercises this path
      and `LambdaExpr` codegen is itself still a stub (`/* <lambda> */`, deferred
      post-MVP) - flagged here rather than silently left broken, safe to defer since this
      part of the language isn't functionally complete regardless

#### 12.7: Memory Model Semantics - COMPLETE (design doc, no code change - as scoped)
- [x] **Decision: `Unique<T>` requires explicit `.move()`.** Plain assignment
      (`Unique<T> b = a`) is a compile-time error, not a silent move (rejected the C++
      `unique_ptr` implicit-move alternative) - every ownership transfer must be visible
      at the call site, including passing a `Unique<T>` into a consuming function
      parameter. Use-after-move is a compile-time error where provable, else a runtime
      crash with a clear message - explicitly noted to share one analysis pass with
      Task 14's null-flow tracking later (moved-from and maybe-null are the same shape
      of problem), not two separate mechanisms.
- [x] **Decision: `Shared<T>` refcounting is always atomic**, not configurable per
      project (rejected the configurable option, despite it fitting Fusion's "agnostic
      per-project configuration" core concept, to avoid two runtime code paths to build/
      test/document before there's a concrete need). **Decision: no automatic cycle
      detection** - documented as a permanent, accepted limitation; `Weak<T>` is the
      required way to break a cycle (matches Swift ARC/Rust `Rc`/ObjC ARC).
- [x] **Decision: `Weak<T>.lock()` returns a nullable `Shared<T>?`, never crashes
      silently.** Caller must null-check. Chosen specifically for consistency with Task
      14's nullable-array direction, so Fusion has one null-handling story across
      features. Noted that once Task 14's `?.` exists, this composes as
      `child.parent.lock()?.doSomething()`.
- [x] All three decisions and their rationale documented directly in
      `files/fusion-language-spec.md`'s existing "Memory Management" section (which
      already had draft Unique/Shared/Weak examples from the original planning phase -
      this pass turned the ambiguous parts of that draft into decided, rationale-backed
      semantics rather than replacing it) - new top-of-section status note makes clear
      this is decided-but-not-yet-implemented (Unique/Shared/Weak are still
      tokenizer-only keywords, confirmed via a source search: no parser/semantic/codegen
      handling exists anywhere in `src/`)
- [x] User decided all three questions via explicit tradeoff presentation (2026-09-13),
      same pattern as Task 12.6's scoping decision - all three chose the recommended
      option
- [x] No code changes made or needed - matches this sub-task's own scope ("design doc,
      no code change"); unblocks Task 14 (Nullable Arrays) to proceed once scoped, since
      Task 14 was blocked specifically on this item

#### 12.8: Documentation Sync Pass - COMPLETE
- [x] Reconciled README.md / CLAUDE.md / language spec with actual implemented features (const
      and arrays were already largely current from Tasks 8/9's own doc updates - this pass
      found and fixed what those missed):
      - **CLAUDE.md**: "Repository is now PRIVATE" was flatly wrong (repo went public
        2026-08-04) - fixed; the entire "CURRENT STATUS" and "Next Steps" sections were dated
        2025-12-14 and described the FizzBuzz bug as unresolved and Tasks 5+ as not started -
        rewrote both to reflect Tasks 5-9 + Task 12 core complete; added missing doc-reference
        table entries (HIDL doc, task-10/11 plans)
      - **README.md**: fixed a stale "126 tests" figure left over from Task 12 (never updated
        after Task 12's own new tests), refreshed the AI-contributor model list (Claude Sonnet
        5 wasn't listed), added `taskSummaryArchive.md` to the doc index
      - **files/fusion-summary.md, files/README.md, files/fusion-planning.md**: all three
        predate compiler implementation entirely and claimed things like `Compiler: Not
        Started 0%` and `README.md: Not Started` - these are now misleading rather than just
        outdated, since the compiler is substantially built. Added a clear "historical
        snapshot, see taskSummary2.md for current status" note to each rather than rewriting
        every stale table cell (matches how `task/taskSummary.md` is already handled - frozen
        and labeled ARCHIVED, not continuously updated)
      - **task/Revisit.md**: "29 failing tests" (from 2025-12-07) is now 0 - all resolved;
        updated the summary table, added a resolved-marker on the historical detail section
        (kept, not deleted - has real value explaining how those issues were fixed), and fixed
        a broken relative link to `taskSummary.md` that pointed at a path that no longer
        exists after that file moved into `task/`
- [x] Confirmed test counts are current everywhere they're stated (1,090 passed / 8 skipped) -
      cross-checked README's per-category test counts (lexer/parser/semantic/codegen/other)
      against actual `pytest --collect-only` groupings rather than just trusting the prior
      numbers; skipped-test reason (single-quote comments vs. char literals) is still accurate
      and unchanged
- [x] Considered the review's suggested doc hierarchy (Language Spec -> ADRs -> Roadmap ->
      Tasks -> Implementation -> Tests): decided not to introduce a separate ADR directory
      right now - Tasks 12.6/12.7/13/14 already function as lightweight ADRs (explicit
      "proposed, not approved" status, rationale, blocked-by relationships), and archiving
      completed tasks out of `taskSummary2.md` (this session's earlier archiving work) already
      addresses the "second spec" bloat concern the suggestion was about

#### 12.9: Verification & Regression - COMPLETE
- [x] Full `python -m pytest tests/` run: 1060 passed, 8 skipped, all green (up from 1057
      passed - added 3 new regression tests, no existing test weakened)
- [x] `python tests/verify_examples.py`: 7/7 compile, run, and match expected output
- [x] Git commit and push - `d7ff009` "feat: Task 12 Core Typed AST - codegen reads types
      instead of guessing"

#### 12.10: Fusion IR Layer - COMPLETE (decision recorded, no code change - deferred)
- [x] **Decision: defer adopting a dedicated Fusion IR layer until Task 11 (LLVM backend)
      actually starts**, rather than adopting a full IR now or even a thin/contract-only
      version now. Presented as a three-way tradeoff (defer / full IR now / thin IR now);
      user chose to defer.
- [x] **Rationale:** exactly one backend exists today (C). Designing an IR now would have
      no real second consumer to validate it against, and would mean reworking the C
      codegen (just cleanly split into modules in Task 12.5) to sit behind a new
      abstraction for zero immediate capability gain. Explicitly weighed against the
      opposite risk (if Task 11 just copies the C backend's AST-walking pattern, retrofitting
      an IR afterward costs more, across two backends instead of one) - accepted that risk
      rather than pay the cost now on a single-backend compiler.
- [x] Recorded a pointer at the point this will actually matter: added a "Revisit at
      kickoff" note to `task/task-11-llvm-backend-plan.md` so this question is re-opened
      with real LLVM requirements in hand before any LLVM codegen is written, rather than
      silently forgotten or silently assumed decided either way.
- [x] Does **not** resolve the separately-flagged Task 10/11 ordering question (whether
      LLVM/IR work should come before self-hosting) - that remains open, unchanged, tracked
      in Task 12's "Open question for user" note below
- [x] No code changes made or needed - matches this sub-task's "design consideration" scope;
      the C backend is completely unaffected

#### 12.11: print() / Stdlib Runtime Lowering - COMPLETE (decision recorded, no code change - deferred)
- [x] **Decision: defer building a general runtime-API lowering layer** (Fusion stdlib call
      -> runtime API -> backend-specific implementation, e.g. `fusion_print_int`/
      `fusion_print_float`) until real stdlib/`import` work is scoped, rather than a
      lightweight registry refactor now or a full runtime-API design now. Presented as the
      same three-way tradeoff shape as Task 12.10; user chose to defer again.
- [x] **Rationale, confirmed by checking the actual code first, not assumed:** exactly two
      builtins are special-cased in `visit_CallExpr` today (`print`, `len`) -
      `src/codegen/c_generator.py:343-346`. A third apparent builtin, `range()`, isn't
      actually a runtime call at all - it's consumed structurally inside `visit_ForStmt`
      as a for-loop pattern, an architecturally different case this layer wouldn't even
      apply to. Confirmed via source search that `import` has zero parser support (lexer
      keyword only) - there is no stdlib call mechanism to lower yet, matching Task 12.10's
      "no real second consumer to validate the abstraction against" reasoning exactly.
- [x] Noted for whoever scopes Fusion's first real `import`/fusionlib module: design the
      runtime-API layer then, informed by what actual stdlib calls need (which types cross
      the boundary, error-handling convention, one shared naming scheme), rather than
      guessing the shape now against a 2-function surface
- [x] No code changes made or needed - matches this sub-task's "design consideration"
      scope; `src/codegen/c_runtime.py`'s existing module docstring already flagged this
      exact question (see Task 12.5's extraction) and is left as-is, now resolved rather
      than open

#### 12.12: Project-Level Language Configuration System - COMPLETE (implemented, not just designed)
- [x] **Decision: TOML, via an optional `fusion.toml` file.** Chosen over YAML (would add a
      new dependency - `requirements.txt` currently has none) and a custom Fusion-native
      format (would mean writing and maintaining a whole new parser for no real benefit).
      Python 3.11's stdlib `tomllib` parses it with zero added dependency - **this raises
      the project's minimum Python version from 3.10 to 3.11** (updated everywhere README.md
      stated it).
- [x] **Decision: lookup is source file's own directory, then the current working
      directory** - not a parent-directory walk like git's `.git`/npm's `package.json`,
      since Fusion has no multi-file project/workspace concept yet (that would solve a
      problem that doesn't exist yet - revisit once it does). A missing file is not an
      error (every setting defaults, identical to the old hardcoded behavior); a *present
      but malformed* file IS a hard error (bad TOML syntax or an invalid value) - never a
      silent fallback to defaults.
- [x] **Decision: implement the concrete gap now (`[indentation]`), document the rest as
      reserved.** New `src/config/project_config.py`: `ProjectConfig`/`IndentationConfig`
      dataclasses, `find_config_file()`, `load_project_config()`, `ProjectConfigError`.
      `[indentation]` (`tab_width`/`allow_mixed`) is fully validated and actually reaches
      the lexer. `[safety]` (`mode`: "normal"/"strict") and `[backend]` (`target`: "c" only
      - "llvm" explicitly rejected with a message pointing at Task 11) are parsed and
      validated (so a project can state intent and typos are caught) but not enforced by
      any pass yet - same "recognized, not implemented" status as `Unique`/`Shared`/`Weak`.
- [x] `src/lexer/lexer.py`'s `Lexer.__init__` gained optional `tab_width`/`allow_mixed`
      parameters (defaulting to the exact previous hardcoded values, so every existing
      direct `Lexer(...)` call site and test is unaffected); `main.py` now loads the
      project config before constructing the lexer and passes both through, with
      `ProjectConfigError` caught and printed as a clean one-line error (exit code 1), not
      a raw Python traceback.
- [x] Verified end-to-end, not just unit-tested: compiled a real file with a line mixing
      spaces and a tab in its indentation - with no `fusion.toml` (or `allow_mixed = true`)
      it compiles with a warning; with `allow_mixed = false` in `fusion.toml` next to it,
      the exact same file now fails to compile with a clear lexer error. Also verified a
      deliberately malformed `fusion.toml` fails cleanly (`Project configuration error:
      Invalid TOML in ...`, exit code 1, no traceback).
- [x] 24 new tests in `tests/test_project_config.py`: discovery/lookup order (including
      source-directory-wins-over-cwd), defaults-when-absent, every valid key, every invalid
      value (malformed TOML, wrong type per key, unknown enum value, `[indentation]` not a
      table), and the actual lexer-wiring path end to end
- [x] `examples/project_config_demo/` - a permanent, manual demonstration (`mixed_indent.fusion`
      + `fusion.toml` + README explaining how to reproduce both outcomes). Deliberately a
      subdirectory, not dropped into `examples/` directly: `tests/verify_examples.py` globs
      `examples/*.fusion` non-recursively, so this demo's `fusion.toml` cannot silently
      change the other 8 examples' behavior - confirmed via a real `verify_examples.py` run
      still showing 8/8 after adding it.
- [x] Full suite: 1119 passed, 8 skipped (up from 1095 - 24 new tests, nothing weakened).
      `verify_examples.py`: still 8/8.
- [x] Documented in `files/fusion-language-spec.md` (new "Project Configuration" subsection
      under "Build and Compilation", including the full schema and every decision's
      rationale), `CLAUDE.md` (file tree, Quick Syntax Reference, Current Features/Known
      Limitations, test counts, Next Steps), and `README.md` (Features, Requirements/Python
      version, project structure tree, Development Status, Test Results)

**Success Criteria:**
- [x] Code generator never guesses a type; it reads `inferred_type` from the semantic pass
- [x] String interpolation is structurally correct (no parallel-array synchronization bugs)
- [x] `CCodeGenerator` responsibilities are split into focused modules (12.5, complete)
- [x] Scoping and memory-model decisions are written down, not implicit (12.6/12.7, complete)
- [x] All existing tests still pass; no behavior regressions

**Deliverables:**
- Typed AST
- Refactored, modular C codegen
- Scoping ADR (implemented)
- Memory model spec (decided and documented; not yet implemented in the compiler)
- Project configuration system (`fusion.toml`, implemented for indentation; safety/backend
  reserved)
- Fully synced documentation
- IR-layer and stdlib-lowering decisions recorded (12.10-12.11 - both deliberately deferred
  with rationale, since neither has a real second consumer yet: only one backend exists for
  12.10, and `import`/stdlib has no parser support at all for 12.11)

**Open question for user:** the review also suggests LLVM/IR work should come before
self-hosting (reversing Task 10/11's current order), which contradicts the explicit
Session 19 decision to plan self-hosting first. Not changed here - flagged for discussion,
not acted on.

---

---

# Moved from taskSummary2.md on 2026-10-09 (Task 22 - tracking restructure)

Verbatim. Finished tasks, finished sub-tasks (18.1, 18.2, 18.3.1, 19.6), resolved
Task 15 items, the old progress table, and session notes 16-28.
## ⚠️ NAMING CONFLICT

**Discovered:** There is an existing programming language called "Fusion" (https://fusion-lang.org/)

**Renaming Plan:**
- Continue using "Fusion" name during development
- **MUST rename before 1.0 release**
- Rename will happen when language is fully working and stable
- No urgency during development - focus is on getting compiler working correctly first
- Renaming task will be added to roadmap closer to 1.0 release

---

## Current Objective

**ORGANIZE** the project structure and **VERIFY** the MVP compiler works correctly in real-world scenarios.

---

## Overall Progress

| Phase | Status | Progress | Tasks Complete | Total Tasks |
|-------|--------|----------|----------------|-------------|
| **Task 5: Cleanup & Organization** | Complete | 100% | 5 | 5 |
| **Task 6: Verification & Bug Fixes** | Complete | 100% | 7 | 7 |
| **Task 7: Git Integration** | Complete | 100% | 4 | 4 |
| **Task 8: Language Features (const)** | Complete | 100% | 8 | 8 |
| **Task 9: Language Features (arrays v1)** | Complete | 100% | 8 | 8 |
| **Task 10: Self-Hosting** | Planning Complete | 8% | 1 | 12 |
| **Task 11: LLVM Backend** | Planning Complete | 8% | 1 | 13 |
| **Task 12: Architecture Hardening** | Complete | 100% | 12 | 12 |
| **Task 13: HIDL (Hardware Interface)** | Blocked / Future | 0% | 0 | 9 |
| **Task 14: Nullable Arrays & Safe Nav** | Blocked / Future | 0% | 0 | 6 |
| **Task 15: Deferred Decisions Revisit List** | In Progress | 42% | 5 | 12 |
| **Task 16: Example Program Coverage** | Not Started | 0% | 0 | 7 |
| **Task 17: Mutable/Fixed Strings & Pooling** | Not Started | 0% | 0 | 5 |
| **Task 18: Core Language Foundation** | In Progress (18.1, 18.2, 18.3.1 done) | 44% | 2 | 5 |
| **Task 19: Library Trust, Isolation & Security** | In Progress (19.6 done) | 14% | 1 | 7 |
| **Task 20: Multi-Format Project Config** | Not Started | 0% | 0 | 4 |
| **Task 21: Error Handling** | Not Started (after 18.3) | 0% | 0 | TBD |
| **Overall** | Task 18.2 Complete | 44% | 54 | 124 |

---

## Completed Tasks (Archived)

Tasks 5-9 and 12 are complete. Their full sub-task detail, success criteria, and
deliverables have been moved to `task/taskSummaryArchive.md` to keep this file small (see
CLAUDE.md Rule 3). The Overall Progress table above still tracks their status at a glance.

- Task 5: Project Cleanup & Organization - Complete
- Task 6: Verification & Bug Fixes - Complete
- Task 7: Git Integration & GitHub Setup - Complete
- Task 8: Language Features - const Keyword - Complete
- Task 9: Language Features - Array Support (v1) - Complete (fixed-size, local-variable
  arrays; nullable/safe-navigation follow-on split out to Task 14)
- Task 12: Compiler Architecture Hardening (Typed AST & Codegen Refactor) - Complete (all
  12 sub-tasks - Typed AST, C codegen split, block-level scoping, memory model semantics,
  docs sync, project configuration system, and two deliberately-deferred design decisions
  with rationale recorded - see `task/taskSummaryArchive.md` for full detail, or this
  file's Working Notes below for the session-by-session narrative)

---

## Task Order Note (2026-09-13)

Tasks below are now listed in numerical order (9, 10, 11, 12, 13, 14, 15, 16) rather than
the historical order they were written in - they had drifted out of order across sessions
(Task 14 briefly sat between 9 and 10). Task numbers themselves are unchanged; only their
position in this file moved, to make the file easier to scan.

---

## TASK 9: Language Features - Array Support - COMPLETE

**Status:** Complete (v1 scope - fixed-size, local-variable arrays) - 2026-09-13. Full
sub-task detail (syntax design, lexer/parser/semantic/codegen work, examples, docs),
success criteria, and deliverables have been moved verbatim to
`task/taskSummaryArchive.md` (see CLAUDE.md Rule 3). See the Overall Progress table above
for a glance.
**Deferred, tracked separately:** arrays as function parameters/return types,
multi-dimensional arrays, non-literal array sizes, whole-array reassignment, dynamic/
resizable arrays, bounds checking, and everything nullability-related (`.length`,
`?.length`, `?[i]`) - see **Task 14** below.

---

## TASK 12: Compiler Architecture Hardening (Typed AST & Codegen Refactor) - COMPLETE

**Status:** Complete (all 12 sub-tasks) - 2026-09-13. Full sub-task detail (Typed AST,
C codegen module split, block-level scoping, memory model semantics, docs sync, project
configuration system, and two deliberately-deferred design decisions), success criteria,
and deliverables have been moved verbatim to `task/taskSummaryArchive.md` (see CLAUDE.md
Rule 3). See the Overall Progress table above for a glance, and this file's Working Notes
below for the session-by-session narrative of how each sub-task was decided/implemented.
Task 12's completion unblocked Task 13 and Task 14 (both still need their own scoping
approval before implementation, per Rule 1).

---

#### 15.3: LambdaExpr Scope Bug - RESOLVED (2026-10-07, as part of Task 18.1.3)
- [x] Fixed: `resolve_lambda()` now calls `resolve_block(new_scope=False)` for a block body, and
      stores the lambda's own scope on `LambdaExpr.scope` so the type checker re-enters it.
      A second, related bug was found and fixed with it: the type checker never entered
      the lambda's scope at all, so a lambda's parameters were undefined inside its body
- [x] (original note) `NameResolver.resolve_lambda()` resolves a `BlockStmt`-bodied lambda's statements
      inline without going through `resolve_block()`, so the block's `.scope` never gets
      set - under block-level scoping (Task 12.6), `TypeChecker.visit_BlockStmt()` falls
      back to creating a fresh scope in this one case instead of reusing the correct one
- [ ] Not fixed during Task 12.6 because no current test exercises this path and lambda
      codegen is itself still a stub (`c_generator.py` emits `/* <lambda> */`) - this was a
      deliberate, flagged deferral, not an oversight
- [ ] Fix: make `resolve_lambda()` call `resolve_block()` properly, once lambda codegen is
      actually implemented and this path becomes reachable by real programs

#### 15.7: Lexer Warnings Are Never Surfaced - RESOLVED (2026-10-07, as part of Task 19.6.4)
- [x] Fixed: `main.py` now prints every lexer warning (`Lexer warning: ...`) before checking
      errors; covered by `test_main_prints_lexer_warnings` in `tests/test_source_security.py`
- [x] (original note) `main.py` checks `lexer.diagnostics.errors` and stops the build on any, but never
      prints `lexer.diagnostics.warnings` anywhere - e.g. the mixed-tabs-spaces warning
      (`allow_mixed = true`, the default) is generated and silently collected, then
      dropped without ever reaching the user
- [ ] Discovered while building `examples/project_config_demo/` (Task 12.12) - not fixed
      there since it's a pre-existing gap unrelated to that task's scope
- [ ] Compare with `SemanticAnalyzer.print_diagnostics()`, which already surfaces semantic
      warnings even on a successful build (see `main.py`'s "Print warnings even on
      success" step) - `main.py` should do the equivalent for lexer warnings

#### 15.9: Printing an Array Crashes the Compiler - RESOLVED (2026-10-08, as part of Task 18.2.1)
- [x] `print("{arr}")` where `arr` is an array fails in codegen with "Internal compiler error:
      no printf format specifier for type 'ArrayType'" - semantic analysis should reject it
      with a normal error (or, later, print the elements). Found during 18.1.2 (verified
      2026-10-07), not fixed there - unrelated to array parameters
- [x] Fixed: the type checker now rejects printing any whole array, struct or function value
      ("Can't print a whole int[3] value - print its elements or fields one at a time").
      Printing the elements automatically is still a possible later feature

#### 15.11: Positional Interpolation `{@1}` Doesn't Work - RESOLVED (2026-10-08, Task 18.2.2b)
- [x] `print("User {@1} is {@2} years old", name, age)` fails with "Function 'print' expects 1
      argument(s), got 2" - `print` is registered with one string parameter, so the extra
      arguments are never accepted. Shown in CLAUDE.md's Quick Syntax Reference and the spec
      as working; CLAUDE.md now marks it as not working. Found during 18.2.2 (2026-10-08).
      Fix: let `print` take extra arguments when its string uses `{@N}`, check each `N` is in
      range, and lower to printf in the referenced order (a `{@1}` used twice repeats the
      argument)

#### 18.1: Functions With Full Parameter Types - COMPLETE (2026-10-07)
**Why first:** functions are the unit of all reusable code - a stdlib, a self-hosted
compiler, or any non-trivial program is built out of them, and today they're restricted.
- [x] **Default parameter values don't actually work** (verified 2026-10-07) - FIXED in 18.1.1: they're parsed
      and type-checked, but calling `greet()` on `void function greet(string name = "World")`
      fails semantic analysis with "expects 1 argument(s), got 0". CLAUDE.md's Quick Syntax
      Reference advertises this syntax, so it's a correctness gap, not just a missing
      feature. C has no default arguments, so codegen must fill omitted arguments in at each
      call site
- [x] Arrays as function parameters - DONE in 18.1.2 (return values moved to 18.2)
- [x] Real lambda codegen - DONE in 18.1.3 (was the placeholder `/* <lambda> */`) - this also
      makes Task 15.3's LambdaExpr scope bug reachable, so fix both together
- [x] Example program per Rule 5 / Task 16 - `examples/functions_demo.fusion`

### 18.1 Detailed Plan (APPROVED 2026-10-07 - all three parts)

Split into three parts, each shippable and committed on its own, in this order. Each one
adds tests, an example program (Rule 5), and spec/CLAUDE.md updates.

**18.1.1 - Default parameter values (the verified bug)**
**Status: COMPLETE (2026-10-07)**
- [x] Semantic: a parameter with a default must be followed only by parameters that also have
      defaults (`int f(int a = 1, int b)` is an error - otherwise the call `f(5)` is ambiguous)
      - `NameResolver.check_parameter_defaults`
- [x] Semantic: v1 defaults must be **compile-time constants** - a literal (not `null`) or a
      negated number literal. A default that references another parameter or a variable is
      an error with a clear message. This keeps C call-site filling trivially correct and
      avoids Python's "default evaluated once" trap entirely. (Planned to also allow a
      `const` - dropped, since Fusion has no global constants yet, so a function parameter
      can never see one.) Array parameters can't have defaults
- [x] Type checker: accept any argument count from (required) to (total); reports
      `expects 1 to 2 arguments, got 0`. Stores the completed list on the call node as
      `CallExpr.resolved_arguments`; the function's declaration is reached through the new
      `Symbol.declaration` field
- [x] Codegen: C has no default arguments, so each call site emits the omitted values
      (`greet()` -> `greet("World", 1)`)
- [x] Out of scope: named arguments (`f(b: 2)`, which the spec shows) - logged for later
- [x] 20 tests (`tests/test_functions.py`); new example `examples/functions_demo.fusion`
      (added to `verify_examples.py`, now 9/9); spec "Rules for default values" added.
      Full suite 1197 passed, 8 skipped

**18.1.2 - Arrays as function parameters**
**Status: COMPLETE (2026-10-07)**
- [x] `int[] values` parameter - accepts an array of **any** size. C loses an array's length
      when it's passed, so codegen adds a hidden length parameter: `void f(int* values,
      int values_len)`, and every call passes it (`f(scores, 3)`). `len(values)` inside the
      function compiles to `values_len`
- [x] `int[5] values` parameter - accepts only a 5-element array (checked at compile time);
      `len(values)` stays a compile-time constant
- [x] An `int[]` parameter can be passed on to another `int[]` parameter (its hidden length
      goes with it), but not to an `int[5]` parameter (size unknown at compile time - error)
- [x] **Passing is by reference** (recommended - same as C, Java, C#): the function works on
      the caller's array, so element changes are visible to the caller, and nothing is
      copied. A read-only (`const`) parameter can be added later if wanted
- [x] **Arrays as return values stay rejected** - C can't return an array; this becomes easy
      once structs exist (wrap the array in a struct), so it moves to 18.2
- [x] Still no bounds checking (unchanged - its own future item)
- [x] Also (safety rules added during implementation): element types must match exactly (no
      int -> float promotion - the callee reads the caller's memory directly); a `const`
      array can't be passed (no read-only parameter form yet); an array literal can be
      passed directly (C99 compound literal `(int[]){7, 8}`); array params can't have defaults
- [x] **Found and fixed: `int[] b = a` passed semantic analysis, then failed in GCC**
      (`int b[3] = a;` is invalid C - same bug class as Task 12.6). Arrays can now only be
      initialized from an array literal, with a clear error otherwise
- [x] Logged, not fixed: Task 15.8 (`fusion_` prefix collisions) and 15.9 (`print("{arr}")`
      crashes codegen)
- [x] 15 tests in `tests/test_functions.py`; `test_array_as_function_parameter_fails` (which
      pinned the old deferral) became `..._allowed`; `functions_demo.fusion` extended; spec
      "Array parameters" section. Full suite 1212 passed, 8 skipped; 9/9 examples

**18.1.3 - Lambdas v1 (no closures)**
**Status: COMPLETE (2026-10-07)**
The spec (`fusion-language-spec.md`, "Lambda Expressions") describes function types, inline
lambdas, passing functions as arguments, and closures. v1 builds everything except closures:
- [x] Function type syntax, per spec: `(int, int) : int` (and the `->` alternative) for
      variables and parameters - e.g. `(int) : int op = tripler`
- [x] Inline lambda expressions: `func(int x) : x * 2`, `function(...) : ...`, and the current
      `(int x) : x * 2`. The return type is inferred from the body expression (the parser
      currently records `void` as a placeholder)
- [x] A named function can be used as a value (`apply(tripler, 5)`)
- [x] Calling through a function-typed variable or parameter (`op(5)`)
- [x] Codegen: each inline lambda becomes a private top-level C function
      (`static int fusion_lambda_1(int x)`), and function types become C function pointers.
      Replaces the `/* <lambda> */` placeholder
- [x] Fix Task 15.3 (lambda block-scope bug) at the same time - this makes it reachable
- [x] **Closures (a lambda using a variable from the surrounding function) are rejected** with
      a clear "not yet supported" error. Captured variables must outlive the function that
      created them, which needs heap memory and an ownership rule - the same decision 18.3
      has to make for strings. Revisit after 18.3
- [x] Function-typed variables must be initialized - no `= null` yet (calling a null function
      crashes; nullability is Task 14's design)
- [x] Out of scope: named lambdas declared inside a function body (`int adder(int x) : ...`
      inside another function) - they only matter once closures exist
- [x] Implementation notes: function types become C typedefs (`typedef int
      (*fusion_fn_1)(int);`), so variables, parameters and return types are all plain
      `<type> <name>` in C; functions can return functions (`(int) : int function pick()`);
      calling the result of an expression works (`(func(int x) : x)(5)`); a nested lambda is
      lifted ahead of the lambda that uses it
- [x] Further v1 limits, each with a clear error: lambda parameters can't have defaults or be
      arrays; function types can't have array parameters, and a function with array
      parameters can't be used as a value (a function value can't carry the hidden length);
      builtins (`print`, `len`, `range`) can't be used as values; lambda bodies are single
      expressions (multi-line lambda bodies, which the spec shows, are not supported yet)
- [x] A parser test (`test_error_missing_argument`) passed by accident - it used the reserved
      keyword `func` as a function name, so it failed at `func`, not at the missing argument
      it meant to test. Now uses `foo`
- [x] 22 tests in `tests/test_functions.py`; lambdas added to `functions_demo.fusion`; generated
      C compiles cleanly with `gcc -Wall -Wextra`. Full suite 1234 passed, 8 skipped; 9/9

**Success criteria for 18.1 - all met:** `greet()` with a default compiles and runs; a `sum(int[]
values)` function works on arrays of different sizes; `apply(func(int x) : x * 2, 5)` prints
10; a capturing lambda fails with a clear message; full suite green; 8/8 + new examples.
(Met: `apply(func(int x) : x * x, 7)` gives 49 in the example; closures are rejected with
"Lambda uses 'offset' from the surrounding function - closures ... not supported yet".)

#### 18.2: Structs - COMPLETE (2026-10-09)
**Why second:** the first user-defined composite type, and the lowest-risk way into
user-defined types - a value type maps directly onto a C `struct`, so it needs no runtime,
no inheritance, and no decision yet on how classes/interfaces/traits interact.
- [x] Struct declaration, field access (`.` member access - which also delivers the parser
      piece Task 14 needs for `arr.length`), construction, assignment/copy semantics
- [x] Structs as function parameters/return values (builds on 18.1)
- [x] Arrays as function return values (moved here from 18.1.2 - C can't return an array,
      but it can return a struct wrapping one)
- [x] Nested structs and arrays of structs
- [x] Prerequisite for: classes (Task 16.2), Currency's runtime struct, HIDL register maps,
      AST nodes in a self-hosted compiler
- [x] Example program per Rule 5 / Task 16

### 18.2 Detailed Plan (APPROVED 2026-10-08 - all four parts) - COMPLETE (2026-10-09)

**Ground rule (user note in `fusion-language-spec.md`, "Structure Definition"):** structs are
**pure value types - fields only**. No methods, no operator overloading, no user-written
constructor. The only "constructor" is one the compiler generates, so every field can be set
in one expression ("useful if you need to add all the values at once"). Behaviour belongs in
ordinary functions that take or return the struct.

**Today:** the lexer has `struct` and `.` tokens; the parser, semantic passes and codegen know
nothing about structs. Every type is a keyword today (`int`, `string`...), so the parser must
learn that a plain name like `Point` can be a type.

**User decisions (2026-10-08):**
1. **Nested structs are supported**, with depth limits set in the project config (warn at
   depth 3, maximum depth 3 by default) so a project can switch nesting off or allow more
2. **Both construction forms**: positional `Point(3, 4)` (field order = declaration order,
   the default) **and** named `Point(x = 3, y = 4)`. Named arguments are built now, for
   function calls too, not deferred
3. **A `string` field in a struct is a mutable string, not pooled, by default**, and it
   **grows to fit** - a struct can hold anything from a book title to a full product
   description. Strings are **never cut** below the hard limit. Two separate limits (revised
   2026-10-08 - replaces the earlier "fixed 64-character buffer, cut to fit" idea):
   - `string_warn_length` (default **64**) - only a guideline: a longer string still works,
     the compiler (and later the dev's IDE) just warns
   - `string_max_length` (default **4096**) - the real cut-off, the only place a string is
     ever cut. A project picks its own (e.g. sized for text coming from a database).
     `"max memory"` means no cut-off - **unsafe**, for rare use only
   All of this is controlled from the project config, so a project can also choose pooled
   and/or immutable instead. Purpose: a struct is the convenient way to copy value data
   around a large application and read/change it easily
4. These settings live in the project config file. Today only `fusion.toml` is read; once
   Task 20 lands, the same keys work in `fusion.yaml` / `.json` / `.ini` with no extra work
   (Task 20.1's one shared schema)

**New project settings** (all optional; defaults shown; validated like the existing sections -
a bad value is a config error, never a silent fallback):
```toml
[structs]
max_nesting_depth  = 3         # 1 = no struct may contain another struct; raise to allow deeper
warn_nesting_depth = 3         # warn when a struct reaches this depth (0 = never warn)
string_storage     = "owned"   # "owned" (default: each struct has its own copy) | "pooled" (reserved - Task 17)
string_mutable     = true      # false = a string field can't be changed after construction
string_warn_length = 64        # guideline only: warn when a string field holds more (0 = never)
string_max_length  = 4096      # hard cut-off, or "max memory" = no limit (unsafe, rarely used)
```
- **Depth** counts levels of structs: a struct of plain fields is depth 1; `Rect` holding
  `Point`s is depth 2; a struct holding `Rect` is depth 3. An array of structs counts the same
  as one struct (`Point[4] corners` is still depth 2)
- With the defaults, depth 3 compiles with a warning and depth 4 is a compile error naming
  the chain (`Scene -> Shape -> Rect -> Point is 4 levels deep; max_nesting_depth is 3`)
- `string_storage = "pooled"` is accepted by the validator but rejected at compile time with
  "not implemented yet (Task 17)" - same treatment as `[backend] target = "llvm"` today
- **Length rules:** below `string_warn_length` nothing happens. Above it the string is kept in
  full and the compiler warns (`string field 'description' holds 210 characters; the project
  guideline is 64`). Above `string_max_length` the string is cut to that length, with a
  warning saying so - the only cut-off. `string_max_length` must be >= `string_warn_length`
  (config error otherwise)
- `string_max_length` takes a plain number. TOML can't calculate, so "64 * 64" is written
  `4096`. `"max memory"` turns the cut-off off; the compiler prints an "unsafe setting"
  warning on every build that uses it, and once `[safety] mode = "strict"` is enforced
  (Task 15.6) strict mode will refuse it
- **How "grows to fit" is built (recommended split - please confirm):**
  - **Now, in 18.2:** a string field holds a string value, exactly like a `string` variable
    does today. Assigning any length works with nothing cut (`p.description = "...210
    characters..."`), and assigning a new value is the "mutable" part. Today every string
    in a Fusion program is a fixed piece of text written in the source - there's no way yet
    to build or edit a string while the program runs. So the compiler knows every string's
    length at compile time: the warning and the cut-off both apply now, at compile time, and
    copying a struct already behaves exactly like a full copy
  - **In 18.3 (proper strings):** once programs can build and edit strings at runtime
    (joining, editing characters), a string field becomes its own heap-allocated, growable
    buffer: copied in full when the struct is copied, freed when the struct goes away, with
    the cut-off checked at runtime too. That needs 18.3's "who frees a string" decision,
    which is exactly what 18.3 is for, so building it in 18.2 would mean making that
    decision twice
  - Not pooled by default: each struct copy owns its value. (Two identical pieces of text in
    the source may share storage in the compiled C today, but nothing in Fusion can tell -
    there is no identity operator yet. Pooling as a project choice is Task 17)

Split into four parts, each shippable and committed on its own (same pattern as 18.1). Each
adds tests, extends the example program (Rule 5), and updates spec/EBNF/CLAUDE.md.

**18.2.1 - Core structs**
**Status: COMPLETE (2026-10-08)**
- [x] Declaration, top level only, in all three block styles:
      ```
      struct Point            struct Point {          struct Point
          int x                   int x                   int x
          int y                   int y                   int y
                              }                       End struct
      ```
- [x] v1 field types: `int`, `float`, `double`, `bool`, `char`, `string`. Rejected with a
      clear error: `void`, function types, duplicate field names, an empty struct
- [x] Optional field defaults - same rule as parameter defaults (18.1.1): constant literals
      only: `int hp = 100`
- [x] Declaring a variable: `Point p` -> every field zero / its default (like `float[3] buf`)
- [x] Generated positional constructor, fields in declaration order: `Point(3, 4)`. Fields
      with defaults may be left off the end, exactly like default parameters (reuses 18.1.1's
      call-site filling). Same int -> float promotion as function arguments
- [x] Field read and write with `.`: `p.x`, `p.x = 5`, `p.x + 1`, `print("{p.x}")` (the `.`
      postfix also gives Task 14 the parser piece it needs for `arr.length`)
- [x] **Value semantics** (per spec): `Point b = a` copies; `b.x = 9` leaves `a` alone. Passed
      to functions **by value** (a copy - unlike arrays, which pass by reference) and returned
      by value. Maps directly onto C: structs copy natively
- [x] `const Point ORIGIN = Point(0, 0)` - no field of a const struct can be assigned
- [x] **String fields** per the settings above: any length, never cut below
      `string_max_length`; `string_warn_length` warning; cut-off with a warning above
      `string_max_length`; `"max memory"` unsafe warning; `string_mutable = false` makes field
      assignment after construction an error; `string_storage = "pooled"` -> "not implemented
      yet (Task 17)". Reading `p.name` gives an ordinary `string` (works with `print`,
      parameters, etc.). Runtime growable buffers come with 18.3 (above)
- [x] `[structs]` section added to `src/config/project_config.py` (parse + validate + tests),
      and the config is passed into the semantic analyzer and codegen - today only the lexer
      receives any config (`[indentation]`), so this is new plumbing
- [x] Struct names: may be used before they're declared (like functions); can't clash with a
      function, another struct, or a builtin; a variable/parameter can't reuse a struct's name
      (in C it would hide the type). C keyword names are mangled like functions are
- [x] Clear errors for things not supported yet: `==`/`!=` on structs (equality is 18.3's
      operator-family decision - C can't compare structs either), printing a whole struct
      (`print("{p}")`), arithmetic on structs, unknown field, unknown type name
- [x] Codegen: `typedef struct Point { int x; int y; } Point;` emitted before function typedefs
      and forward declarations; constructor -> C99 compound literal `(Point){3, 4}`; `Point p`
      -> `Point p = {0};` (or with defaults filled in)
- [x] Fix Task 15.9 at the same time (its trigger is "next touch of print/interpolation", and
      this part touches it): `print("{arr}")` gets a clear error instead of crashing codegen
- [x] New example `examples/structs_demo.fusion` (added to `verify_examples.py` -> 10/10)
- [x] **Implementation notes:** the parser treats an identifier in a type position as a struct
      type (`StructType`) and recognises `Point p` / `Point function f()` by lookahead (two
      identifiers in a row never form an expression); unknown names are reported by the name
      resolver ("Unknown type 'X'"), so 4 parser tests that pinned "an identifier is never a
      type" were updated. The lexer accepts dotted paths inside `{...}` (`{p.x}`). A string
      field is a `char*` (fine while every string is a literal - growable buffers are 18.3).
      Unknown keys in `[structs]` are a config error (catches typos). A field with a default
      can only be left off when no later field is given (`max required index` rule)
- [x] **Found and fixed:** arithmetic on a non-number (`arr + 1`, or a struct) crashed the
      compiler with a Python TypeError - `PrimitiveType('void', location=...)` passed 'void'
      as the location in 3 places of `type_checker.py`. Regression test added
- [x] **Found and guarded:** Task 15.10 (interpolated string outside `print()` -> invalid C)
- [x] **Spec rewritten:** "Structures and Value Types" (fields-only rules, construction,
      string fields, value semantics - the user's note in the spec is handled and removed),
      the space-game `Vector2` (now a plain struct + `vadd`/`vscale` functions), the quick
      reference, "Project Configuration" (`[structs]`), and the interpolation section (now says
      honestly that `{age + 1}` expressions aren't implemented yet - only names and field
      paths). EBNF `struct_declaration`/`struct_field`, `.` member access. CLAUDE.md updated
- [x] 79 new tests (`tests/test_structs.py` 64, `tests/test_project_config.py` 15 incl. one
      that compiles through `main.py` with and without a `fusion.toml`); generated C compiles
      cleanly with `gcc -Wall -Wextra`. Full suite 1312 passed, 8 skipped; 10/10 examples

**18.2.2 - Named arguments (function calls and struct construction)**
**Status: COMPLETE (2026-10-08)**
Syntax as the spec already shows it (`fusion-language-spec.md`, "Named Arguments"):
`createShip(crew = 100, name = "Voyager")`, `Point(y = 4, x = 3)`.
- [x] Named arguments in any order; positional and named can be mixed, but **positional must
      come first** (`createShip("Discovery", crew = 80)` ok; `f(a = 1, 2)` is an error)
- [x] Combines with defaults: any parameter/field with a default can be skipped, not only
      trailing ones - `createShip(crew = 200)` uses the defaults for `name` and `speed`
- [x] Errors: unknown name; the same parameter given twice (by position and by name, or named
      twice); a required parameter missing (`missing argument 'b'`)
- [x] Codegen reorders into declaration order and fills defaults (extends 18.1.1's
      `CallExpr.resolved_arguments`); C sees an ordinary positional call
- [x] **Evaluation order:** arguments are evaluated left to right *as written*. C doesn't
      guarantee argument order, so when reordering would change what runs first and an
      argument can have side effects (it contains a call), codegen stores those arguments in
      temporaries first. Otherwise `f(b = next(), a = next())` could silently swap results
- [x] No ambiguity with `=` meaning comparison inside `if` conditions (18.3 decision): inside a
      call's parentheses `name = value` is always a named argument
- [x] Not allowed (clear error): named arguments when calling through a function-type variable
      (`op(x = 5)` - a function type has no parameter names), and on builtins (`print`, `len`)
- [x] Spec: remove "Named arguments ... are not implemented yet"; mark the section implemented
- [x] **Implementation notes:** new AST node `NamedArgument` inside `CallExpr.arguments`
      (written order kept); the parser reads `name = value` at the start of an argument. One
      shared matcher (`TypeChecker._check_named_call`) handles functions and struct
      constructors; calls with no named arguments keep the 18.1.1/18.2.1 code path and
      messages unchanged. After an unknown or misplaced argument, "missing argument" isn't
      also reported (it's usually a side effect). Temporaries are `fusion_arg_N`, declared at
      the top of the C function (or lifted lambda) using them, and sequenced with C's comma
      operator; they're only used when a call has named arguments *and* some argument
      contains a call. Array arguments are never put in temporaries (passed by reference)
- [x] **Not changed (noted):** calls with only positional arguments still leave argument order
      to C, as before - e.g. `f(next(), next())`. Fusion never promised an order there;
      making all calls left-to-right would be a small follow-up if wanted
- [x] **Found and logged, not fixed:** Task 15.11 - positional interpolation `print("{@1}",
      name)` has never compiled (`print` takes one argument), although CLAUDE.md's Quick
      Syntax Reference shows it. CLAUDE.md now marks it as not working
- [x] 25 new tests in `tests/test_structs.py`; `structs_demo.fusion` extended (named struct
      construction and a named function call). Spec "Calling Functions" rules + struct
      section, EBNF `argument`, CLAUDE.md updated. Full suite 1337 passed, 8 skipped; 10/10

**18.2.2b - Positional placeholders `{@N}` and left-to-right argument order** (added
2026-10-08 at the user's request - APPROVED 2026-10-08)
**Status: COMPLETE (2026-10-08)**

User decisions: "both" - left-to-right evaluation is the **default for every call**, and
`{@N}` placeholders must work in any order (`{@3} {@1} {@2}`). Two parts, committed together.

*Part A - left-to-right argument order for all calls (extends 18.2.2's guarantee)*
- [x] Every call's arguments are evaluated left to right as written - positional calls too
      (`f(next(c), next(c))`), struct constructors, and calls through function values
- [x] Same mechanism as 18.2.2 (temporaries + C's comma operator), but only where the order
      could actually be seen, so ordinary calls stay plain C: at least one argument contains
      a call, **and** another argument also contains a call or reads an array element
      (`arr[i]`). Reasoning: in Fusion a call can only change the caller's data through an
      array passed to it (no globals, no closures, structs are copies), so a plain variable
      or literal argument reads the same value whenever it is evaluated
- [x] Not in this part (logged as Task 15.12): the same question for operators -
      `next(c) - next(c)` leaves operand order to C. Recommend the same left-to-right rule
      later

*Part B - positional placeholders in print (closes Task 15.11)*
- [x] `print("User {@1} is {@2} years old", name, age)` - extra arguments after the text are
      referenced by number, starting at 1
- [x] Placeholders in any order and repeatable: `print("{@3} {@1} {@2} {@1}", a, b, c)`
- [x] Each argument is evaluated **once, left to right as written** - whatever order or
      however often the placeholders use it. An argument containing a call goes into a
      temporary first, so a repeated `{@1}` never re-runs the call
- [x] Can be mixed with named values: `print("{name} scored {@1}", total)`
- [x] Errors: `{@N}` with no argument N (`{@3}` with 2 arguments); `{@0}`; extra arguments
      when the text has no `{@N}` at all (today's "expects 1 argument" error, clearer);
      an argument that can't be printed (whole array/struct)
- [x] Warning (not error): an argument that no `{@N}` uses - likely a mistake, but a
      translated message may leave one out on purpose (the spec's i18n use case)
- [x] **Fix the silent bug:** `print("value {@1}")` with no arguments compiles today and prints
      `value 1` - the parser turns `{@1}` into the number 1. It becomes the "no argument 1"
      error above. `{@N}` gets its own AST segment type instead of a fake integer
- [x] Only in `print` for now (interpolated strings only work in `print` - Task 15.10); a
      general `format(...)` waits for runtime strings (18.3)
- [x] Tests, `structs_demo`/`functions_demo` example lines, spec + CLAUDE.md (remove the "not
      working" marks), Task 15.11 closed
- [x] **Implementation notes:** `{@N}` is a new segment type, `StringPositionalPart` (it used to
      be re-parsed as the integer `N`). The type checker special-cases `print` with
      `_check_print_call`. Codegen's ordering rule is `_order_matters` (shared by calls and
      print); print arguments also get a temporary when they contain a call and aren't used
      exactly once. `_contains_call` skips lambda bodies and links to declarations (a
      recursive function's body would otherwise be walked forever). One 18.2.2 test changed:
      a lambda with one call beside a plain variable rightly no longer gets temporaries
- [x] 25 new tests in `tests/test_positional.py`, one AST test updated to the new segment type;
      `structs_demo` prints with out-of-order placeholders. Spec ("Calling Functions"
      evaluation order, placeholder rules) and CLAUDE.md updated. Full suite 1362 passed,
      8 skipped; 10/10 examples

**18.2.3 - Nesting: structs in structs, arrays in structs, arrays of structs**
**Status: COMPLETE (2026-10-08)**
- [x] A struct field can be another struct (`Rect` holding two `Point`s): `r.min.x = 1`.
      Depth limits from `[structs] max_nesting_depth` / `warn_nesting_depth` (above).
      A struct can't contain itself directly or through a cycle (infinite size) - error
      naming the cycle. Codegen orders struct typedefs by dependency
- [x] Fixed-size array fields, size required: `int[3] position` -> `p.position[0] = 5`;
      `len(p.position)` is a compile-time constant; an array field can be passed to an
      `int[]` parameter (by reference, as today). Copying the struct copies the array too
      (true value semantics - C does this natively for arrays inside structs)
- [x] Arrays of structs: `Point[3] pts` (zeroed), `Point[] pts = [Point(1, 2), Point(3, 4)]`,
      `pts[0].x = 7`, passing `Point[]` to a function (by reference, like other arrays)
- [x] Example extended
- [x] **Design detail decided during implementation:** array and struct fields start with their
      own defaults (zero, `""`, or the inner struct's field defaults), so - like a field with a
      written default - they can be left out of a constructor (positionally at the end, or
      skipped by name); they can't have a written default themselves. An array field in a
      constructor takes an array literal of exactly its size (same rule as array variables).
      A whole array field can't be assigned (`t.scores = [...]`) - only its elements
- [x] Depth errors/warnings are reported once, on the struct where the limit is first crossed
      (not on every struct that contains it); a cycle is reported once, naming the chain
- [x] const checks now look through fields and indexes to the variable underneath:
      `c.xs[0] = 5`, `k.a.x = 5`, `P[0].x = 5` and passing `c.xs` to a function are all
      rejected when the variable is const
- [x] Codegen: struct typedefs in dependency order; one shared "default value" builder
      (`_default_value_code`) used for struct variables, omitted fields and arrays;
      all-zero data gets correctly nested braces (`{{0}}` for `Point[3]`) so `-Wall -Wextra`
      stays clean; arrays over 64 elements that need non-zero defaults are filled in a loop
- [x] **Found and fixed:** `string[2] names` (no value) left NULL pointers - printed `(null)`
      here, can crash on other C runtimes. String arrays now start as `""`
- [x] 37 new tests (`tests/test_structs.py` 36 incl. an end-to-end run; `tests/
      test_project_config.py` 1 compiling through `main.py` with `max_nesting_depth = 1`);
      3 tests that pinned the old "not supported yet (18.2.3)" errors removed.
      `structs_demo` shows a nested `Rect`, a `Team` with array fields, and an array of
      structs passed to a function. Spec, EBNF and CLAUDE.md updated. Full suite 1396
      passed, 8 skipped; 10/10 examples

**18.2.4 - Arrays as function return values (moved here from 18.1.2)**
**Status: COMPLETE (2026-10-09)**
- [x] `int[3] function make()` - **fixed size only**; `int[]` as a return type is rejected (the
      caller needs the size at compile time; growable/sized-at-runtime arrays are 18.5's list)
- [x] Codegen wraps the array in a hidden struct C *can* return (`typedef struct { int
      data[3]; } fusion_arr_int_3;`), unwrapped at the call site
- [x] Usable as: `int[3] a = make()`, `a = make()` (whole-array assignment from a call only),
      and `make()[0]`. Element types/sizes must match exactly (as with array parameters)
- [x] Example extended
- [x] **Implementation notes:** each returned array type gets `typedef struct { T data[N]; }
      fusion_arr_T_N;` plus two `static inline` helpers - `_from` (copy an array into the
      wrapper, for `return arr`) and `_copy` (copy a wrapper into an array, for
      `int[3] a = make()` / `a = make()`), both via `memcpy`. `make()[0]` is
      `make().data[0]`. Prototyped in plain C first - clean under `-Wall -Wextra -std=c99`
- [x] Where a returned array may be used is checked in one place (`TypeChecker.visit_CallExpr`
      wraps the old body, now `_visit_call`): stored, assigned (to an array variable *or* an
      array field - the field case was a natural extra), indexed, returned, or ignored.
      Anywhere else (`len(make())`, `print("{@1}", make())`, passing to a function) is an
      error with a hint. `return` accepts a literal of the exact size, or any array of the
      same type and size (variable, parameter, field, call)
- [x] Not supported yet, each with a clear error: unsized `int[]` return types, lambdas and
      function types returning arrays, using an array-returning function as a value, a
      `const` array set from a call
- [x] **Found and fixed while testing:** a one-line function `int[3] function f() : [1, 2, 3]`
      generated invalid C (`return {1, 2, 3};`) - one-line bodies now go through the same
      return handling as `return` statements
- [x] 29 new tests (`tests/test_structs.py`, incl. end-to-end); 2 tests that pinned the old
      "not yet supported as function return types" error now check the unsized-return error.
      `structs_demo` returns an array of structs. Spec ("Array return values"), EBNF and
      CLAUDE.md updated. Full suite 1425 passed, 8 skipped; 10/10 examples

**Out of scope (logged for later):** methods / functions inside structs (never - user
decision; use free functions); struct equality (18.3); printing a whole struct; passing a
struct by reference to avoid copying a large one (a `ref`/`in` parameter form - later);
growable heap string fields (18.3); pooled string fields (Task 17); generic structs; nullable structs
(Task 14); classes (Task 16.2 / after 18.x).

**Spec/doc updates (Auto-Update Policy):** rewrite the spec's "Structure Definition" section
(remove the constructor/operator/method example, and the user note once handled) and its
"Struct Restrictions" list (nested structs now allowed, depth-limited; string fields inline
and mutable by default); rewrite the space-game example's `Vector2` (spec ~line 3047) as a
plain struct plus free functions; check `CacheEntry` (~line 2827); spec "Project
Configuration" section gets `[structs]`; EBNF `struct_declaration` (field defaults, brace /
`End struct` forms) and named arguments in the call grammar; CLAUDE.md Quick Syntax Reference
(structs, named arguments, `[structs]` config) + Current Features; Task 20's key list gains
`[structs]`.

**Success criteria:** a `Point`/`Rect` program builds, copies, nests, passes and returns structs
correctly; `Point(y = 4, x = 3)` and `createShip(crew = 200)` work; `int[3] function make()`
works; mutating a copy never changes the original (string fields included); a 210-character
string field compiles with a warning and is kept in full; changing `max_nesting_depth` /
`string_warn_length` / `string_max_length` in `fusion.toml` visibly changes compiler behaviour;
every rejected case gives a clear error (never a GCC error - the Task 12.6 bug class);
generated C compiles with `gcc -Wall -Wextra`; full suite green; 10/10 examples.

**18.3.1 - String values and automatic cleanup (the foundation)**
**Status: COMPLETE (2026-10-09)**
- [x] A small C runtime emitted into each generated program: `fusion_string` = text pointer
      + length + "owned" flag. Literals cost nothing at run time (they point at the
      program's built-in text and are never freed); only strings built at run time use the
      heap
- [x] Ownership rules (value semantics): storing a string into a variable, field or array
      element gives the owner its own copy - except a freshly built value (a temporary),
      which is simply handed over (moved), so `string s = a + b` copies nothing extra.
      Function parameters borrow the caller's string (no copy); returning a string hands it
      to the caller
- [x] Automatic cleanup: every owned string is freed exactly once when its owner goes away -
      end of its block, and on every exit path (`return`, `break`, `continue`); a
      temporary is freed at the end of the statement that made it. Structs holding strings
      get generated copy/free helpers (copying a struct copies its strings), as do arrays of
      strings
- [x] Content comparison: `==` and `!=` compare the text, not the address (fixes the latent
      bug); `<`, `>`, `<=`, `>=` compare alphabetically (byte order)
- [x] Run-time errors: a small `fusion_runtime_error` that prints `Runtime error at
      file:line: message` and stops the program. Used here for "out of memory", and by
      18.3.2 for bad indexes and conversions
- [x] Everything that uses strings today moves onto the new type unchanged in behaviour:
      literals, `print`, interpolation, parameters and defaults, struct fields, arrays,
      function types
- [x] **Leak check in the test suite:** tests can compile with a counting allocator
      (`-DFUSION_LEAK_CHECK`) that reports any string not freed - or freed twice - when the
      program ends. Every end-to-end string test runs with it, so "freed exactly once" is
      tested, not assumed
- [x] Example `examples/strings_demo.fusion` (-> 11/11)
- [x] **Implementation notes:** new module `src/codegen/c_memory.py` - the C runtime
      (`fusion_string` = data/len/owned; `FUSION_STR(lit)` for source text), the
      "managed type" rules (a string, or a struct/array holding one anywhere), generated
      `fusion_copy_S`/`fusion_free_S`/`fusion_set_S` helpers per string-holding struct,
      cleanup scopes (function / block / loop) and per-statement temporaries. Returned-array
      wrappers of strings deep-copy (`_from`), free the old elements (`_copy`) and can be freed
      (`_free`). Lambdas are now generated through the same statement machinery
- [x] A temporary in a condition is settled into a plain value and freed before the branch
      runs; `while` conditions that make temporaries become `while (1) { ...; if (!c) break; }`
- [x] **Found and fixed during testing:** a temporary on the right of `and`/`or` may be
      skipped, and freeing an unset one was undefined - the leak check caught it as a bad
      free (exit 4). Every temporary now starts as an empty value
- [x] **Found:** `string s` with no value used to be an uninitialized C pointer - it is now `""`
- [x] **Limitation (clear error):** a string-holding variable can't reuse the name of one in
      an enclosing block (the cleanup on `return` would free the wrong one) - codegen error
- [x] **Noted for Task 15.8:** `<stdlib.h>` is now included, so a user function named like a C
      library function (`free`, `exit`, `abs`, ...) collides in GCC - `rename` already did
      (`<stdio.h>`). Same fix as 15.8 (mangle or reserve names)
- [x] The leak check is verified itself (a never-freed string -> exit 3, a double free ->
      exit 4), and **every end-to-end test in the suite** now compiles with it - all pass.
      All 11 examples are leak-free under it too
- [x] 27 new tests (26 in `tests/test_strings.py`, 1 in `test_type_checker.py`); 30 existing tests updated for the new
      representation (`FUSION_STR("...")`, `fusion_string`, `.data` in printf, new includes)
      and one type-checker test (string ordering is now allowed). New example
      `strings_demo.fusion`. Spec "String Implementation" rewritten around the value model;
      the pool, GC and method syntax it described are kept as **planned advanced features
      (after MVP)** - user correction 2026-10-09, they are not dropped. Full suite 1452 passed, 8 skipped;
      11/11 examples

#### 19.6: Source-Level Attack Defenses - COMPLETE (2026-10-07)
**Before this task, both attacks below worked against Fusion.** A file containing two
different variables `аge` (Cyrillic `а`, U+0430) and `age` (Latin) that look identical
compiled cleanly, and so did a right-to-left override (U+202E) hidden in a comment and in a
string literal. Both are now rejected with a precise error.
- [x] Lexer rejects bidirectional-control and invisible Unicode characters anywhere in source,
      including comments and strings (Trojan Source, CVE-2021-42574) - new
      `src/lexer/source_security.py`, a pre-pass in `Lexer.tokenize()`
- [x] `\uXXXX` escapes added to string and char literals
- [x] Identifiers ASCII-only by default (user decision); opt-in via `fusion.toml`
      `[source] allow_unicode_identifiers = true`, where mixed look-alike scripts and
      compatibility characters are still rejected
- [x] Lexer warnings now printed by `main.py` (closes Task 15.7)
- [x] **Found and fixed along the way: char literals were broken end-to-end.** `char c = 'a'`
      compiled to the C multi-character constant `'\'a\''` and printed `'` instead of `a`,
      because nothing ever decoded the literal - the lexer keeps the raw text (`'a'`), and the
      parser passed it straight into the AST. The parser now decodes it
      (`decode_char_literal`). A parser test (`test_char_literal`) had been asserting the
      buggy behavior, and was corrected
- [x] Also: codegen's C-escaping (previously duplicated in four places) is now one helper,
      `escape_c_text`, which writes control/invisible characters as octal escapes so they
      never appear raw in generated C; char literals must be ASCII (a C `char` is one byte);
      Unicode digits no longer start a number
- [x] 54 new tests (`tests/test_source_security.py`, 4 config tests, 1 parser test). Full
      suite 1173 passed, 8 skipped; 8/8 examples

### 19.6 Detailed Plan (APPROVED 2026-10-07 - IMPLEMENTED, kept for reference)

**19.6.1 - Reject invisible and bidirectional control characters**
- [ ] A pre-pass in the lexer scans the whole source text before tokenizing, so comments
      and strings are covered - comments are exactly where Trojan Source attacks hide
- [ ] Rejected code points:
      - Bidirectional controls: U+202A-U+202E, U+2066-U+2069, U+200E, U+200F, U+061C
      - Invisible/zero-width: U+200B, U+200C, U+200D, U+2060, and U+FEFF anywhere except
        the very first character of the file (a UTF-8 byte-order mark that Windows editors
        often add is legitimate there, and is stripped)
- [ ] Hard error, not a warning, naming the character and position, e.g.:
      `trojan.fusion:4:31: error: invisible/bidirectional control character U+202E
      (RIGHT-TO-LEFT OVERRIDE) - can make code display differently than it compiles
      (Trojan Source). Write ‮ inside a string literal if this is intended.`
- [ ] Not configurable - this is a security baseline. Section 19.6.2's `\u` escape is the
      supported way to include such a character on purpose

**19.6.2 - Add `\uXXXX` escapes to string and char literals**
- [ ] `\u` followed by exactly four hex digits, e.g. `"‍"`; added to `ESCAPE_SEQUENCES`
      handling in `src/lexer/literals.py`, and emitted to C correctly
- [ ] Clear lexer errors for malformed escapes (`\u12`, `\uZZZZ`)

**19.6.3 - Confusable identifiers - DECISION NEEDED (recommendation first)**
- [ ] **Recommended: identifiers ASCII-only by default.** Simplest and strongest defense - no
      homoglyph is possible in pure ASCII - and it keeps generated C identifiers portable.
      Unicode stays fully allowed in strings and comments (`"café"`, `// 中文` are fine)
- [ ] Opt-in for projects that want non-English identifiers: `fusion.toml`
      `[source] allow_unicode_identifiers = true`. In that mode, reject identifiers that mix
      scripts (e.g. Latin plus Cyrillic or Greek in one name), detected from Unicode
      character names via Python's stdlib `unicodedata`. Full Unicode TR39 confusable
      detection (the approach Rust's compiler uses) needs a large data table - deferred
- [ ] Alternative if you prefer: allow Unicode identifiers by default and only reject mixed
      scripts. Weaker - two identifiers can still be entirely different scripts that look
      alike (all-Cyrillic `аре` vs all-Latin `ape`)

**19.6.4 - Surface lexer warnings (closes Task 15.7)**
- [ ] `main.py` currently drops lexer warnings entirely (Task 15.7). Print them, the same way
      semantic warnings are already printed - needed so any future warning-level source
      check is actually seen, and it's a small change

**19.6.5 - Tests and documentation**
- [ ] Unit tests: each rejected code point class, in code / comments / strings; BOM allowed
      only at the start; `\u` escapes valid and malformed; ASCII-only identifiers by default;
      Unicode identifiers allowed with the config flag; mixed-script rejection; ordinary
      Unicode (é, 中文) still accepted in strings and comments
- [ ] Regression test reproducing the two verified attacks above, now rejected
- [ ] Before changing identifier rules, confirm no existing test or example uses non-ASCII
      identifiers (checked 2026-10-07: the only non-ASCII characters in `tests/` are `→`
      arrows in Python comments/docstrings, not in Fusion source)
- [ ] Docs: language spec (lexical rules), CLAUDE.md, README; `fusion.toml` `[source]`
      section documented

**Success criteria for 19.6:** both verified attacks fail to compile with a clear message;
full suite stays green; 8/8 examples still pass.

---

### Session 16 (2025-12-14 - Planning Phase)
- Created taskSummary2.md for post-MVP work
- Updated CLAUDE.md with strict PLAN-FIRST methodology
- Added NO EMOJIS IN CODE rule
- Defined Tasks 5-9:
  - Task 5: Project cleanup
  - Task 6: Verification fixes
  - Task 7: Git integration
  - Task 8: const keyword
  - Task 9: Array support
- Identified FizzBuzz bug (missing numbers in output)

### Session 17 (2025-12-14 - Task 5 Execution)
- **Task 5: Project Cleanup & Organization - COMPLETE**
  - 5.1: Moved taskSummary.md to task/ folder (archive)
  - 5.2: Moved verify_examples.py to tests/ folder
  - 5.3: Organized documentation (verification_report.md → files/reports/)
  - 5.4: Updated path references in README.md
  - 5.5: Verified all tests passing (1,041/1,041)
- **All Files Now Properly Organized**

### Session 18 (2025-01-08 - Project Review & Task 6 Planning)
- **Claude Opus Project Review Completed**
  - FizzBuzz bug ROOT CAUSE identified: String interpolation codegen issue
  - print("{i}") generates printf("\n") instead of printf("%d\n", i)
  - Identified 5 "stale" test files in root
  - Identified 2 empty folders (Compiler/, Specification/)
  - Identified 4 AI review files needing organization
- **Added Task 6.0: Pre-Verification Cleanup**
- **Executed Task 6.0 - CRITICAL DISCOVERY:**
  - "Stale test files" are actually DEBUG SCRIPTS that patch Lexer class
  - test_trace_pos_changes.py wraps pos property → breaks 290 tests when collected
  - Created debug/ folder to isolate debugging scripts from pytest
  - Moved 6 debug scripts to debug/ (pytest now ignores them)
  - Organized 4 AI review files to files/reviews/
  - Updated pytest.ini with norecursedirs = debug
  - All 1,041 tests passing after cleanup
  - Empty folders require user permission to delete
- **Executed Task 6.1 & 6.2: FizzBuzz Bug Fix - COMPLETE**
  - Investigated generated C code: printf("\n") instead of printf("%d\n", i)
  - Traced bug to lexer parse_string_interpolation() function
  - Bug: For "{i}", lexer returned [('INTERP_VAR', 'i')] with NO STRING_PART entries
  - Should return: [('STRING_PART', ''), ('INTERP_VAR', 'i'), ('STRING_PART', '')]
  - Fixed src/lexer/literals.py to always add STRING_PART (even if empty)
  - Updated 10 tests in test_literals.py to expect correct format
  - FizzBuzz now outputs correctly: 1, 2, Fizz, 4, Buzz, Fizz, 7, 8, ...
  - All 1,041 tests passing, verification 3/6 examples match expected output
- **Executed Task 6.3, 6.4, 6.5: Example Verification - COMPLETE**
  - Ran all 6 examples to capture actual outputs
  - Updated verify_examples.py with correct expected outputs:
    - calculator: "Sum: 15\nDiff: 5\nProd: 50"
    - factorial: "Factorial of 5 is 120"
    - fizzbuzz: First 15 lines (1, 2, Fizz, 4, Buzz, ..., FizzBuzz)
    - hello_world: "Hello, World!"
    - max_three: "Maximum of 10, 25, 15 is 25"
    - sum_array: "Sum of 1 to 10: 55"
  - Verification results: 6/6 compile, 6/6 run, 6/6 match expected output
  - **100% verification success rate achieved**
  - Generated detailed verification_report.md in files/reports/
- **Executed Task 6.6: C Code Quality Review - COMPLETE**
  - Reviewed all 6 generated C files
  - **All code functionally correct - no bugs found**
  - String interpolation working correctly in all examples
  - Recursion (factorial.c): Correct base case and recursive case
  - Loops (while, for): Generated correctly
  - Conditionals (if/else): Logic correct
  - Minor style observations: Excessive parentheses, unused headers (not bugs)
  - **Quality assessment: EXCELLENT**
- **TASK 6: VERIFICATION & BUG FIXES - 100% COMPLETE**
- **Updated Task Progress Table** (Task 6: 7/7 complete, Overall: 12/32 complete)

### Session 19 (2025-01-09 - Future Planning)
- **User Request:** Plan self-hosting and LLVM backend integration
  1. Keep current C-based approach
  2. Add LLVM task (after self-hosting working)
  3. Add self-hosting task (must be added eventually)
  4. "lets plan this properly before doing coding"
- **Created task/task-10-self-hosting-plan.md**
  - Comprehensive 12-phase plan (40-60 hours)
  - Prerequisites: file I/O, collections, string manipulation
  - Bootstrap process: Python v1 → Fusion v2 → v3 (self-compile)
  - Detailed porting strategy for all compiler components
- **Created task/task-11-llvm-backend-plan.md**
  - Comprehensive 13-phase plan (30-40 hours)
  - Replace C code generator with LLVM IR backend
  - Type mapping, optimization pipeline, performance benchmarking
- **Updated taskSummary2.md** with Tasks 10 & 11
  - Task 10.1: Planning complete (1/12 phases)
  - Task 11.1: Planning complete (1/13 phases)
  - Overall progress: 14/57 tasks complete (30%)
- **Next Action:** Task 7 - Git Integration & GitHub Setup (next in sequence)

### Session 20 (2025-01-09 - Git Integration)
- **Executed Task 7: Git Integration & GitHub Setup - 94% COMPLETE**
  - Task 7.1: Created .gitignore (excludes .exe, .c, cache, IDE files)
  - Task 7.2: Initialized local Git repository
    - Initial commit: e62d2cf "Initial commit - Fusion compiler MVP complete"
    - 153 files, 61,458+ lines of code
  - Task 7.3: Connected to GitHub
    - Repository URL: https://github.com/EmileAvatar/fusion-lang.git
    - Renamed branch: master → main
    - Pushed successfully to origin/main
  - Task 7.4: Verified remote backup
    - Branch tracking configured: main → origin/main
    - All commits pushed successfully
    - .gitignore working (executables, cache excluded)
- **Security Audit Completed**
  - No credentials, API keys, or sensitive information found
  - Configuration files reviewed and safe
  - Personal email only in git config (standard practice)
- **Completed Task 7.4.4: README.md Comprehensive Update**
  - Enhanced project description: Fusion as agnostic, configurable language
  - Expanded Features section with MVP complete vs. planned features
  - Added comprehensive Contributing section with PLAN FIRST methodology
  - Added MIT License (recommended for open-source)
  - Added Author section: Emile M Steenkamp
  - Added Contributors section with AI transparency:
    - Claude AI (Opus 4.5, Sonnet 4.5) - compiler implementation
    - ChatGPT (GPT-4) - language design consultation
  - Updated acknowledgments with language inspirations
  - Fixed repository URL: https://github.com/EmileAvatar/fusion-lang
  - Updated project structure to reflect actual directories
  - Enhanced Development Status with accurate test results (1,041 passing)
- **TASK 7: GIT INTEGRATION & GITHUB SETUP - 100% COMPLETE ✅**
- **Updated Task Progress Table** (Task 7: 4/4 complete, Overall: 18/57 complete, 32%)
- **Next Action:** Task 8 - const Keyword Implementation (8 sub-tasks, 4-6 hours estimated)

### Session 21 (2026-08-04 - Git History Scrub, Review Intake & README Refresh)
- **Removed personal email from public git history**: rewrote all 12 commits with
  git-filter-repo (redacted email from a README commit, remapped author/committer emails to
  the GitHub noreply address), backed up original history, force-pushed to origin/main
- **Repo made public by user**; verified via GitHub API that the repo is public (200) and
  that a commit-search for the email string returns zero results
- **Committed previously-untracked files**: const keyword debug/lexer/semantic test scripts
  and language-planning notes (commit 1067556)
- **Read two ChatGPT reviews** (Notes/02/Readme todo.md - README reframing copy; Notes/02/
  notes.md - full architecture review of lexer/parser/semantic/codegen/roadmap)
- **Added Task 12: Compiler Architecture Hardening** (Typed AST, codegen module split,
  InterpolatedString refactor, scoping ADR, memory model spec draft) - sub-tasks proposed
  only, NOT YET APPROVED for implementation
- **Flagged for Task 9**: recommended (not forced) to sequence after/alongside Task 12
- **Flagged for discussion**: review's suggestion to do LLVM before self-hosting, which
  contradicts the existing Session 19 decision - left Task 10/11 order unchanged
- **Verified ground truth before touching docs**: ran full test suite (1,057 passed, 8
  skipped - not the stale 1,041/10 figure sitting in README/CLAUDE.md), confirmed
  `examples/const_demo.fusion` already exists
- **Rewrote README.md**: applied the review's repositioning (Code as Infrastructure, Why
  Fusion Exists, Syntax Without Lock-In, elevator pitch) ahead of the existing technical
  content; moved const out of "Planned Features" into "Complete", added const example
  reference, corrected test counts to 1,057 passed / 8 skipped throughout
- **Did NOT touch**: CLAUDE.md's stale "const not yet implemented" note or the EBNF/language
  spec (Task 8.6 items) - out of scope for this session, still outstanding
- **Next Action:** User to review/approve Task 12 sub-tasks before any implementation begins;
  Task 8.6-8.8 (docs/verification/commit for const) still open

### Session 22 (2026-09-13 - HIDL Intake)
- **Moved** `Fusion_Hardware_Interface_Definition_Language_HIDL.md` from repo root into
  `files/`, alongside the other spec documents (fusion-language-spec.md, fusion.ebnf, etc.)
- **Reviewed the HIDL vision doc** (43 sections - hardware-supplier-writes-spec-once,
  tooling-generates-typed-API-per-language). Findings:
  - Strong, well-organized concept; register/bitfield/access-mode modeling (write-one-to-clear
    etc.) and the HIDL = hardware truth / Interface = promise / Trait = behavior split are the
    most valuable ideas
  - Matches real prior art worth studying: ARM CMSIS-SVD, IP-XACT, Zephyr devicetree - not a
    novel problem space
  - Gaps flagged: no concrete grammar (all examples explicitly illustrative per the doc's own
    section 6), very large surface area for one "future feature" (DMA/interrupts/security/
    simulator/IDE each is its own subsystem), no interaction defined yet with the planned
    `Unique`/`Shared`/`Weak` memory model
  - Recommended sequencing after Task 12 (Typed AST), since hardware range/state compile-time
    checks need the same `inferred_type` infrastructure Task 12 introduces
- **User confirmed:** blocked for now, eventual future integration - added as **Task 13** with
  proposed-only sub-tasks (13.1-13.9), same "not yet approved for implementation" status as
  Task 12. No code or grammar work started.
- **Updated Overall Progress table:** 23/75 tasks (31%) - denominator grew from adding Task 13's
  9 proposed sub-tasks; completed count unchanged
- **Next Action:** No action on Task 13 until Task 12 is approved and complete, and the user
  re-opens Task 13 for v1 scoping. Task 12 approval and Task 8.6-8.8 (const docs/commit) remain
  the actual next actionable items.

### Session 23 (2026-09-13 - Task 8.6-8.8 Closeout)
- **Task 8.6 (Documentation):** fixed `files/fusion-language-spec.md`'s Constants section,
  which still showed a stale `name: type = value` syntax that never matched the implemented
  type-first grammar - rewrote examples to `const int X = 1` style and added notes on current
  scope (function-local only, explicit type required, no class-level consts). Fixed
  `CLAUDE.md`'s "const keyword not yet implemented" limitation (moved to Current Features).
  Checked README.md and `files/fusion.ebnf` - both already had accurate const coverage from
  Session 21/earlier implementation work, so left unchanged.
- **Task 8.7 (Verification):** full suite 1057 passed / 8 skipped. Found
  `tests/verify_examples.py` had no expected-output entry for `const_demo`, so its output was
  being silently skipped rather than checked (6/7 "matches", not 7/7) - added an expected-output
  entry; re-ran and got 7/7 compile, run, and match. Regenerated verification_report.md.
- **Task 8.8 (Git):** deliberately did NOT run a blanket `git add .` - the working tree also had
  unrelated pending changes (deleted Notes/*.pdf and Notes/*.md files, new untracked Notes/01/
  and Notes/02/ folders, and the HIDL file moved into files/ from the previous session) that
  have nothing to do with const. Staged only the six docs/verification files, committed as
  `3e67816` "docs: Close out Task 8.6-8.8 - const keyword documentation and verification"
  (broadened from the stale placeholder message "feat: Add const keyword support" written when
  8.8 was first planned, since the actual diff was documentation, not new code), pushed
  fast-forward to origin/main with no conflicts.
- **TASK 8: const KEYWORD - 100% COMPLETE**
- **Left untouched, still pending in the working tree:** the Notes/ deletions/additions and the
  HIDL file relocation - these are separate from Task 8 and need their own review/commit
  whenever the user wants to address them.
- **Next Action:** Task 8 fully closed. Remaining open items: Task 12 approval (Architecture
  Hardening, blocks Task 9 and Task 13), and the unrelated pending Notes/ changes sitting
  uncommitted in the working tree.

### Session 24 (2026-09-13 - Git Cleanup, Task 12 Review Gap Check, HIDL Reframing)
- **Notes/ cleanup:** confirmed with the user that the "deleted" Notes/*.pdf and .md files (plus
  root's "Readme todo.md") were never actually lost - they'd been reorganized into Notes/01/ and
  Notes/02/ subfolders in an earlier session. Added `Notes/` to `.gitignore` (personal working
  scratch space for point-in-time AI reviews, not project documentation) and committed the
  resulting removals as `351026d`. Working tree confirmed clean afterward except the HIDL file.
- **Cross-checked `Notes/02/notes.md` (the ChatGPT architecture review) against Task 12** per
  the user's standing instruction to log any review findings not yet task-tracked. Found three
  recommendations from the review with no corresponding task item:
  1. A dedicated Fusion IR layer between Typed AST and backends (review section 8) - ties into
     the already-flagged Task 10/11 ordering question but is a distinct design point on its own
  2. Lowering `print()`/stdlib calls through a runtime API instead of special-casing each
     builtin in codegen (review section 10)
  3. A project-level language configuration system (indentation, safety mode, backend target) -
     notable because this is Fusion's own marketed core concept (see CLAUDE.md "Core Concept")
     but currently hardcoded in the lexer instead of configurable, and wasn't tracked anywhere
  - Added these as Task 12.10, 12.11, 12.12 (proposed-only, same as the rest of Task 12); also
    added the review's doc-hierarchy suggestion (Language Spec -> ADRs -> Roadmap -> Tasks) as
    a bullet under 12.8. Task 12's sub-task count grew from 9 to 12; overall total 75 -> 78.
- **HIDL scope correction:** user clarified HIDL is a standalone, language-agnostic hardware
  framework, not a Fusion-specific concept - Fusion's actual work is a future "HIDL module"
  that consumes an independently-specified `.hidl` file. The source doc's title and Section 1
  originally described HIDL as being "for the future Fusion programming language", which
  overstated the coupling. Added a scope-note callout at the top of
  `files/Fusion_Hardware_Interface_Definition_Language_HIDL.md` and reworded Task 13 (retitled
  "HIDL Module", goal/why-this-exists/13.1/13.4 reworded) to reflect that HIDL's grammar and
  parser are their own standalone effort, and only the Fusion-side consumer belongs on this
  compiler's roadmap.
- **Committed the HIDL doc** (previously sitting untracked since it was moved in Session 22) -
  the user asked for this explicitly, calling it important future work.
- **Next Action:** Task 12 approval remains the key blocker (now 12 sub-tasks, unblocks Task 9
  and Task 13). No other pending working-tree changes remain.

### Session 25 (2026-09-13 - Archive Completed Tasks)
- **User request:** move completed task sections out of `taskSummary2.md` into a new
  `taskSummaryArchive.md`, to keep the active tracker small (token usage), and add the practice
  to CLAUDE.md as a standing rule.
- Created `task/taskSummaryArchive.md` (alongside the existing `task/taskSummary.md` MVP
  archive) and moved Tasks 5, 6, 7, and 8 - full sub-task detail, success criteria, and
  deliverables - there verbatim. Corrected one stale field while moving it: Task 6's `Status`
  field still said "Not Started" despite every sub-task being checked off and the Overall
  Progress table already showing it Complete - fixed to `Complete` in the archive copy.
- Replaced that block in `taskSummary2.md` with a 6-line pointer + status list; left the
  Overall Progress table and Working Notes (session history) in place, since those still cover
  active/recent context, not just completed-task detail.
- File size: `taskSummary2.md` dropped from ~1,220 lines to ~900 lines.
- Added CLAUDE.md Rule 3 bullet documenting the archiving practice (see CLAUDE.md itself).
- **Next Action:** proceed to Task 9 (Array Support) per user's request - see Task 9 section
  below. Flag before starting: Task 9's own header already carries a standing recommendation
  (from the same architecture review as Task 12) to sequence Task 12 before or alongside Task 9,
  and Task 12 is still unapproved - raised to the user rather than silently started or blocked.

### Session 26 (2026-09-13 - Task 12 Core Typed AST Implementation)
- **User approved a scoped subset of Task 12** ("Core Typed AST only": 12.1-12.4 + 12.9) rather
  than the full 12-item list, to unblock Task 9 without a multi-week design detour through the
  five design-only items (12.6/12.7/12.10/12.11/12.12) and the non-blocking cleanup items
  (12.5 codegen split, 12.8 doc sync).
- **Investigated the actual code before planning implementation** (not just the review's
  pseudocode) and found the real shape was better/simpler than expected:
  - `TypeChecker.visit()` already computes the correct type for every expression while
    validating it - it was being thrown away, not missing. Fix was a one-line hook in the
    dispatcher, not a new type-inference system.
  - The review's suggested `class Expr(ASTNode): inferred_type: TypeNode | None` doesn't work
    as literal Python - dataclass field-ordering rules block a defaulted field on a common base
    when subclasses add their own required fields. Used a trailing optional field on each of
    the 7 expression classes instead.
  - The interpolation "parallel array" bug source is one step earlier than the review implied:
    the lexer already emits a safe ordered/tagged sequence; the *parser* was the one splitting
    it into two parallel arrays on the AST node. Fixed at that exact point.
  - `print()` is declared as accepting only a `string` parameter in the symbol table, so the
    review-quoted `%s` fallback in `_generate_print_call` was already dead code for any
    semantically-valid program - only reachable from codegen-only unit tests that skip semantic
    analysis. Fixed anyway (defensive correctness + those unit tests exercise it directly).
- **Implemented 12.1-12.4 + 12.9:**
  - `src/parser/ast_nodes.py`: added `inferred_type: Optional[TypeNode] = None` to
    `LiteralExpr`, `IdentifierExpr`, `BinaryExpr`, `UnaryExpr`, `CallExpr`, `LambdaExpr`; added
    new `StringTextPart`/`StringExprPart` classes; `InterpolatedStringExpr` now holds a single
    ordered `segments` list instead of parallel `parts`/`expressions` arrays
  - `src/parser/parser.py`: rewrote `parse_interpolated_string_from_parts` to build `segments`
    directly from the lexer's already-ordered tuples; deleted `parse_interpolated_string`, a
    dead method (never called, referenced a `token.interpolation` JSON shape that's never
    populated)
  - `src/semantic/name_resolver.py`, `src/semantic/type_checker.py`: updated to iterate
    `segments` instead of `expressions`; `TypeChecker.visit()` now writes the computed type
    back onto `node.inferred_type` for every expression
  - `src/codegen/c_generator.py`: added `_format_specifier_for_expr()` (reads `inferred_type`,
    maps int->%d, float/double->%f, string->%s, char->%c, bool->%d, raises a clear internal
    error if the type is missing/unrecognized instead of guessing); rewired
    `_generate_print_call`, `visit_InterpolatedStringExpr`, and `_generate_interpolated_print`
    to use it; de-duplicated the latter two into one shared `_build_interpolation_format()`
    helper (they were near-identical)
  - Updated ~30 test call sites across `tests/test_ast_nodes.py`, `tests/test_type_checker.py`,
    `tests/test_codegen_expressions.py` to the new `segments` shape; added 3 new regression
    tests covering float/string interpolation, direct non-string `print()` args, and the
    missing-`inferred_type` error path (`tests/test_parser_expressions.py`'s old interpolation
    tests were already commented out/dead - left untouched, out of scope)
- **Verified for real, not just unit tests:** compiled an ad-hoc snippet interpolating a float,
  bool, and string together - got `printf("Pi is %f, flag is %d, name is %s\n", pi, flag,
  name)` and correct runtime output. Confirms the fix is real: before it, all three would have
  used `%d`, silently reinterpreting the float's bit pattern as an int and the string's pointer
  as a raw integer.
- **Full verification:** `pytest tests/` - 1060 passed, 8 skipped (up from 1057 passed; 3 new
  tests, nothing weakened). `python tests/verify_examples.py` - 7/7 compile, run, and match.
- **Deferred, not started:** 12.5 (codegen module split), 12.6 (scoping ADR), 12.7 (memory
  model spec), 12.8 (doc sync pass), 12.10-12.12 (IR layer, stdlib lowering, project config -
  all design-only, no code changes made or implied by this session's work)
- **Task 9 unblocked:** its standing "do Task 12 first" recommendation is now satisfied for
  arrays' purposes - array type-checking/codegen can read `inferred_type` directly.
- **Next Action:** proceed to Task 9 (Array Support) planning - the user's original request,
  now actually unblocked rather than just flagged.

### Session 27 (2026-09-13 - Task 9: Array Support v1)
- **User request:** "lets do task 9 plz"
- **Scoped before coding, per Task 9.1's own checklist item ("Get user approval on syntax")**:
  proposed fixed-size, local-variable-only arrays with `len(arr)`; asked one open question
  (`len(arr)` vs `arr.length`)
- **User asked for both `len(arr)` AND `arr.length`, with `arr.length` null-aware** (warn/crash
  depending on provability, `?.`/`?[` returning 0 silently) - this doesn't fit a fixed-size C
  array (can't be null) and needs member-access parsing (doesn't exist), a null-flow-analysis
  pass, and a real nullability/memory-model decision (Task 12.7 territory). Flagged this
  explicitly rather than improvising a memory-model decision inline. User agreed to ship plain
  arrays now and track nullability separately - see new **Task 14** below.
- **Investigated the actual code before implementing** (mirroring the Task 12 approach):
  confirmed `LBRACKET`/`RBRACKET` tokens already existed and were already tokenized (just
  unused downstream); confirmed zero array support existed anywhere else (`sum_array.fusion`
  doesn't use real arrays, just sums a `range()`); found `files/fusion.ebnf` already had a
  draft array grammar to build from; found `TypeChecker.visit_CallExpr` already had a
  precedent (`range()`'s special-casing) for a builtin that needs bespoke argument checking
  rather than a fixed `FunctionType` signature - reused that exact pattern for `len()`.
- **Implemented (v1):**
  - AST: `ArrayType(element_type, size)`, `ArrayLiteralExpr(elements)`, `IndexExpr(array,
    index)` in `src/parser/ast_nodes.py`
  - Parser: `parse_type()` recognizes `int[]`/`int[5]` (integer-literal sizes only,
    multi-dimensional rejected with a clear error); array literals in `parse_primary()`;
    indexing folded into `parse_call()`'s postfix loop (renamed in spirit - now handles both
    `(...)` and `[...]` chained); array-element assignment needed zero extra parser work
  - Semantic: `ArrayType` added to `types_equal`/`types_compatible`/`type_to_string`;
    `visit_ArrayLiteralExpr` (element-type inference with numeric promotion),
    `visit_IndexExpr` (array/int-index validation); `visit_VarDeclStmt` resolves size from an
    explicit `[N]`, an initializer, or both (must agree); `visit_AssignmentStmt` split into
    identifier- and index-target paths, explicitly rejecting whole-array reassignment (a
    plain C array isn't reassignable that way) and enforcing const on elements; `len()`
    registered as a builtin and special-cased like `range()`; arrays rejected as function
    parameters/return types with a clear error (`register_function` in name_resolver.py)
  - Codegen: `map_type` handles `ArrayType`; `visit_VarDeclStmt` emits real C array
    declarators (`int arr[3] = {1, 2, 3};`, size after the name, `{0}` zero-init when no
    literal); `visit_ArrayLiteralExpr` emits C brace-init (only reachable as an initializer,
    per the semantic rules above); `visit_IndexExpr` emits plain `arr[i]`;
    `visit_AssignmentStmt` generalized from `target.name` to `self.visit(target)` so index
    targets work through the same path; **`len(arr)` compiles directly to the array's
    resolved size as an integer literal - no runtime call at all**, since sizes are always
    known at compile time in v1
- **Verified for real, not just unit tests:** compiled an ad-hoc program using array literals,
  explicit-size arrays, element read/write, a function returning a sum over a local array, and
  `len()` inside a `range()` bound - confirmed correct generated C and correct runtime output.
  Manually tested and confirmed all 7 rejection paths fire with clear messages: whole-array
  reassignment, const-element assignment, size mismatch, element type mismatch, indexing a
  non-array, missing size with no initializer, and arrays as function parameters.
- **Found and worked around a pre-existing, unrelated lexer limitation while testing:** string
  interpolation (`"{...}"`) only accepts a bare identifier inside `{}` - `{arr[0]}` or `{x+1}`
  fail to lex ("Expected } to close interpolation"). This predates Task 9 entirely (confirmed
  via the interpolation lexer's `isalnum()`-only identifier scan) and matches an already-dead,
  already-commented-out test in `tests/test_parser_expressions.py`. Not fixed here - noted as a
  pre-existing limitation, worked around in the example program with temp variables
  (`int first = scores[0]; print("{first}")`).
- **Tests:** added `tests/test_array_semantic.py` (22 tests) and `tests/test_array_codegen.py`
  (8 tests, including a full GCC compile-and-run round trip). Full suite: 1090 passed, 8
  skipped (up from 1060). Added `examples/arrays_demo.fusion`; `verify_examples.py`: 8/8.
- **Documentation:** new "Arrays" section in `files/fusion-language-spec.md` (cross-referenced
  against the spec's existing "Array Safe Navigation"/"Null Safety" sections, which already
  described the nullable design Task 14 will build toward); annotated `files/fusion.ebnf`'s
  array/postfix grammar with implemented-vs-aspirational notes; updated CLAUDE.md and README.md
  (Features, Example Programs, Development Status, Test Results) - also caught and fixed a
  small test-count drift left over from Task 12 (README's Code Generation Tests line was still
  126, three short of the actual 129 after Task 12's own additions, since README wasn't touched
  in that commit - fixed to the current accurate 137 while updating this line anyway)
- **Added Task 14** ("Nullable Arrays & Safe Navigation") - proposed-only, blocked on Task
  12.7, same convention as Tasks 12/13 - capturing the null-safety design the user actually
  asked for, scoped properly instead of bolted onto Task 9
- **TASK 9: ARRAY SUPPORT (v1) - 100% COMPLETE**
- **Next Action:** Task 9 is done and shipped. Remaining open items: Task 12 approval for its
  deferred items (12.5-12.8, 12.10-12.12), Task 14 blocked on Task 12.7, Task 13 blocked on
  Task 12.

### Session 28 (2026-09-13 - Task 12 Remaining Items, Starting with 12.8)
- **User request:** "lets do the next task" - clarified via question that "next" was ambiguous
  (Task 12's remaining items vs. Task 10/11 by number); user confirmed finishing Task 12
  first, in the proposed order: 12.8 (docs) -> 12.5 (codegen split) -> 12.6 (scoping) -> 12.7
  (memory model) -> 12.12 (project config) -> 12.10 (IR layer) -> 12.11 (stdlib lowering)
- **Executed 12.8 (Documentation Sync Pass) - COMPLETE.** Found real, meaningful staleness
  beyond what Tasks 8/9 already kept current:
  - `CLAUDE.md` claimed the repo was PRIVATE (it went public 2026-08-04) - verified via GitHub
    API (`"private": false`) and fixed; its "CURRENT STATUS"/"Next Steps" sections were still
    dated 2025-12-14, describing the FizzBuzz bug as unresolved and Tasks 5+ as not started -
    rewrote both
  - `README.md`: a "126 tests" figure never got updated after Task 12's own new codegen tests
    (should have been 129, is now correctly 137 after Task 9's additions too) - fixed while
    already touching that line for Task 9's numbers
  - `files/fusion-summary.md`, `files/README.md`, `files/fusion-planning.md`: all three
    predate the compiler entirely and still claimed `Compiler: Not Started 0%` - actively
    misleading now, not just outdated. Added historical-snapshot disclaimers to each rather
    than rewriting every stale cell (matches how `task/taskSummary.md` is already frozen and
    labeled ARCHIVED)
  - `task/Revisit.md`: "29 failing tests" (2025-12-07) is now 0 - updated the summary and
    marked the historical detail section resolved (kept for its resolution-path value, not
    deleted); also fixed a broken relative link to `taskSummary.md` left over from that file's
    move into `task/`
  - Verified test counts precisely rather than guessing: cross-checked README's
    lexer/parser/semantic/codegen category breakdown against actual `pytest --collect-only`
    groupings (251 = 198 parser-file tests + 53 `test_ast_nodes.py` tests, etc.) to confirm
    exactly where each category's count comes from, not just trust prior numbers
- **Executed 12.5 (C Codegen Module Split) - COMPLETE.** Split `src/codegen/c_generator.py`
  (962 lines) into `c_types.py` (`TypeMapperMixin`), `c_names.py` (`mangle_function_name`),
  and `c_runtime.py` (`RuntimeLoweringMixin`), leaving `c_generator.py` at 773 lines holding
  AST traversal, statements/declarations, and output management. Used mixin classes (not
  standalone functions) for the two pieces that need `self` - `map_type()` recurses on
  itself, and the print/len/interpolation helpers call `self.visit(...)` - and confirmed via
  grep that existing tests call several of these (`map_type`, `visit_InterpolatedStringExpr`,
  `_generate_interpolated_print`) directly as instance methods, which mixins preserve exactly
  and standalone functions would have broken. Public API (class name, every method name and
  signature) is unchanged - purely an internal reorganization. Verified: full suite still
  1090 passed/8 skipped (identical, since this added/removed no tests), `verify_examples.py`
  still 8/8.
- **Executed 12.6 (Scoping Decision) - COMPLETE, and actually implemented, not left as a
  paper ADR.** Presented function-level vs. block-level scoping tradeoffs; user chose
  block-level (lexical) scoping, matching the review's original recommendation ahead of
  Task 12.7's memory model.
  - **Verified this was a real bug fix, not just a style choice**, before implementing:
    compiled `if cond { int x = 10 } print(x)` and confirmed semantic analysis said "no
    errors" while GCC then failed with `'x' undeclared` - the C output was already
    natively block-scoped via its own `{ }` braces; only the semantic analyzer was
    wrongly claiming function-wide visibility.
  - Implemented via a `scope` field on `BlockStmt`/`ForStmt` (populated by NameResolver,
    reused by TypeChecker via a new `SymbolTable.enter_existing_scope()` - works because
    `Scope.parent` is a fixed object reference, so lookup_recursive is correct regardless
    of which pass is walking).
  - Verified two subtle rules against real GCC before assuming them, rather than
    guessing: (1) a function's top-level body must share its parameter scope directly, not
    nest below it (redeclaring a parameter at that level is itself a C error) - handled
    via a `new_scope=False` flag on `resolve_block()`; (2) a for-loop's body CAN shadow
    the loop's own iteration variable in real C, confirmed by compiling a minimal repro,
    so for-bodies do get their own nested scope.
  - Found and fixed a second bug surfaced by this change:
    `control_flow_validator.py`'s `validate_conditions()` re-checks conditions via the
    type checker *after* the main walk already unwound its scopes, which broke
    loop-variable lookups inside conditions - fixed by having it re-enter the relevant
    `.scope` too.
  - Updated 5 tests that asserted the old (now-incorrect) function-scoping behavior;
    added 6 new regression tests locking in shadowing, the original bug's rejection, and
    the parameter-redeclaration rule.
  - Full suite: 1095 passed, 8 skipped (up from 1090). `verify_examples.py`: 8/8.
  - Committed and pushed as `24db585` "feat: Task 12.6 - switch to block-level (lexical)
    scoping".
  - Flagged one known follow-up, not fixed: `LambdaExpr` with a `BlockStmt` body doesn't
    get its scope reused correctly - safe to defer since that path isn't functionally
    complete anyway (codegen still stubs lambdas as `/* <lambda> */`).
- **Next Action:** proceed to 12.7 (memory model - `Unique`/`Shared`/`Weak` semantics),
  the next design-decision item in the confirmed order.
- **Executed 12.7 (Memory Model Semantics) - COMPLETE, design doc only, no code change (as
  scoped).** Presented three tradeoff questions (`Unique<T>` move semantics, `Shared<T>`
  refcount atomicity + cycle handling, `Weak<T>` upgrade behavior); user chose the
  recommended option on all three:
  - `Unique<T>`: plain assignment is a compile error, explicit `.move()` required
    (rejected C++-style implicit move) - and use-after-move should share one analysis
    pass with Task 14's null-flow tracking later, not a separate mechanism.
  - `Shared<T>`: refcount is always atomic, never configurable per project (rejected
    Fusion's own "agnostic per-project config" pattern here deliberately, to avoid two
    runtime code paths before there's a concrete need); no automatic cycle detection,
    documented as a permanent accepted limitation (`Weak<T>` is the required way out).
  - `Weak<T>`: `.lock()` returns a nullable `Shared<T>?`, caller must check - never a
    silent crash - chosen so Fusion has one null-handling story shared with Task 14's
    array work, not a different rule per type.
  - Wrote all three decisions with rationale directly into
    `files/fusion-language-spec.md`'s existing Memory Management section (had draft
    Unique/Shared/Weak examples from the original pre-compiler planning phase already -
    resolved their ambiguous parts rather than replacing the section), plus a top-of-
    section status note flagging this as decided-but-not-yet-implemented.
  - Confirmed via source search that `Unique`/`Shared`/`Weak` remain lexer-keyword-only
    today (no parser/semantic/codegen handling anywhere in `src/`) - nothing to test or
    regress, matches this sub-task's "design doc, no code change" scope exactly.
  - This unblocks Task 14 (Nullable Arrays & Safe Navigation) to be scoped/approved
    whenever the user wants to pick it up - noted its `Weak<T>` and array-nullability
    null-checks should share one analysis design, not be built twice.
- **Next Action:** proceed to 12.12 (project-level language configuration system), the
  next item in the confirmed order (12.12 -> 12.10 -> 12.11 remain).
- **Executed 12.12 (Project-Level Language Configuration System) - COMPLETE, implemented,
  not just designed.** Presented three tradeoff questions (config format, lookup location,
  how much to actually implement now); user chose the recommended option on all three:
  - Format: TOML via an optional `fusion.toml`, parsed with Python 3.11's stdlib `tomllib`
    (zero new dependency) - **raises the project's minimum Python version to 3.11**,
    updated everywhere README.md stated 3.10+.
  - Lookup: source file's own directory, then cwd - no parent-directory walk, since Fusion
    has no multi-file project concept yet.
  - Scope: actually wired `[indentation]` (`tab_width`/`allow_mixed`) into the lexer - the
    real gap this task existed to close (`src/lexer/lexer.py` used to hardcode both) - and
    documented `[safety]`/`[backend]` as parsed-and-validated-but-not-yet-enforced,
    matching how `Unique`/`Shared`/`Weak` are already handled.
  - New `src/config/project_config.py` (`ProjectConfig`, `load_project_config()`,
    `find_config_file()`, `ProjectConfigError`); `Lexer.__init__` gained optional
    `tab_width`/`allow_mixed` params (old hardcoded values as defaults, so every existing
    call site/test is unaffected); `main.py` loads config before constructing the lexer,
    catches `ProjectConfigError` as a clean one-line error instead of a traceback.
  - Verified for real, not just unit-tested: a file with one line mixing spaces and a tab
    compiles with only a warning by default, but fails to compile with a clear error once
    a `fusion.toml` with `allow_mixed = false` sits next to it - the config genuinely
    changes compiler behavior end to end. Also verified a malformed `fusion.toml` fails
    cleanly rather than crashing.
  - 24 new tests (`tests/test_project_config.py`); `examples/project_config_demo/` added
    as a permanent manual demo (kept out of `examples/`'s top level specifically so its
    `fusion.toml` can't silently affect the other 8 examples - confirmed `verify_examples.py`
    still reports 8/8 after adding it).
  - Full suite: 1119 passed, 8 skipped (up from 1095). `verify_examples.py`: 8/8.
  - Documentation synced: `files/fusion-language-spec.md` (new "Project Configuration"
    subsection with full schema + rationale), `CLAUDE.md`, `README.md` (including the
    Python 3.10 -> 3.11 requirement bump in all three places it was stated).
- **Next Action:** proceed to 12.10 (Fusion IR layer - design consideration), the next
  item in the confirmed order (12.10 -> 12.11 remain to close out Task 12).
- **Executed 12.10 (Fusion IR Layer) - COMPLETE, decision recorded, no code change
  (deferred).** Presented a three-way tradeoff (defer until Task 11 starts / adopt a full
  IR now / adopt a thin contract-only IR now); user chose to defer.
  - Rationale: only one backend (C) exists today - an IR layer would have no real second
    consumer to validate against, and would mean reworking the just-cleanly-split (Task
    12.5) C codegen for no immediate capability gain. Accepted the opposite risk (Task 11
    might copy the C backend's AST-walking pattern and need a costlier retrofit later)
    rather than pay the IR-design cost now on a single-backend compiler.
  - Added a "Revisit at kickoff" note to `task/task-11-llvm-backend-plan.md` so this gets
    re-opened with real LLVM requirements in hand before any LLVM codegen is written,
    rather than silently forgotten.
  - Left the separately-flagged Task 10/11 ordering question (LLVM/IR before self-hosting)
    untouched - still open, not part of this decision.
  - No code changed - matches this sub-task's design-consideration scope exactly.
- **Next Action:** proceed to 12.11 (print()/stdlib runtime lowering - design
  consideration), the last remaining item to close out Task 12.
- **Executed 12.11 (print()/Stdlib Runtime Lowering) - COMPLETE, decision recorded, no
  code change (deferred).** Same three-way tradeoff shape as 12.10 (defer / lightweight
  registry refactor now / full runtime-API design now); user chose to defer again.
  - Checked the actual code before reasoning about it, rather than assuming: exactly 2
    builtins are special-cased in `visit_CallExpr` (`print`, `len`); `range()` isn't a
    runtime call at all, it's consumed structurally inside `visit_ForStmt`. Confirmed via
    source search that `import` has zero parser support (lexer keyword only) - there is no
    stdlib call mechanism to lower yet.
  - Updated `src/codegen/c_runtime.py`'s module docstring, which had flagged this exact
    open question since Task 12.5, to record the decision instead of leaving it open.
  - No code changed - matches this sub-task's design-consideration scope.
- **TASK 12 IS NOW FULLY COMPLETE (12/12 sub-tasks), 2026-09-13.** Summary of the whole
  task across both sessions: Typed AST (12.1-12.4, 12.9) closed the "codegen guesses
  types" architectural gap that caused the FizzBuzz bug; C codegen module split (12.5);
  block-level scoping (12.6, which fixed a second real bug along the way); memory model
  semantics for `Unique`/`Shared`/`Weak` (12.7, decided and documented, not yet
  implemented); documentation sync (12.8); project configuration via `fusion.toml`
  (12.12, implemented for indentation); and two deliberately deferred design decisions
  with rationale recorded for their actual trigger points (Fusion IR layer at Task 11
  kickoff, 12.10; stdlib runtime lowering once `import`/fusionlib work is scoped, 12.11).
  This also clears Task 13's blocker (still needs its own scoping approval) and, combined
  with 12.7, both of Task 14's original blockers.
  - **Archiving (per CLAUDE.md Rule 3):** Task 12's full section (all 12 sub-tasks, Why
    This Task Exists, Success Criteria, Deliverables, Open Question) has been moved
    verbatim to `task/taskSummaryArchive.md`. This file keeps only the short pointer below
    and the Overall Progress table row.
- **Next Action:** Task 12 is complete. Remaining open items: Task 13 (HIDL module) and
  Task 14 (nullable arrays) are both unblocked but still need their own scoping approval
  before any implementation begins (per Rule 1) - or begin Task 10/11 (self-hosting/LLVM),
  both already "planning complete" - whichever the user wants to take on next.
- **Housekeeping (2026-09-13):** archived Task 9 (per CLAUDE.md Rule 3 - it was complete
  but its full section had been left in this file); reordered Tasks 9/10/11/12/13/14 into
  numerical order (Task 14 had drifted to sit between 9 and 10 across sessions - purely a
  position change, no task renumbered); added **Task 15: Deferred Decisions Revisit List**
  - a checklist capturing every "defer this, revisit later" point that Task 12's work
  produced (Fusion IR layer, stdlib runtime lowering, the LambdaExpr scope bug, the Task
  10/11 ordering question, memory-model implementation not being tracked anywhere, fusion.toml
  safety/backend keys not being enforced, and lexer warnings never reaching the user) - each
  with its own trigger condition, so none of them stay buried in old commit messages or
  archived prose once Task 12 itself is no longer active in this file.
- **Next Action:** see the bottom-of-file Next Action line, updated to match all of the
  above.
- **Added CRITICAL RULES Rule 5 and Task 16 (Example Program Coverage), per user request
  (2026-09-13):** "add more examples in fusion examples for each new feature... so that
  users have more examples to work with." Rule 5 makes shipping an example part of closing
  out any feature task going forward, not an afterthought. Task 16 is the concrete
  checklist: 16.1 (a comprehensive control-flow example covering `while`/`for`/`break`/
  `continue` - buildable now, since the feature already exists and only `break`/`continue`
  currently have zero example coverage) plus six more items (16.2-16.7: classes/structs/
  interfaces/enums, generics, multithreading, error handling/try-catch, the Unique/Shared/
  Weak memory model, and the module system) - all six explicitly blocked, since none of
  those features are implemented yet and none currently have a task tracking their
  implementation either (flagged as its own gap on each relevant sub-item, not just "not
  done yet"). Logged only, not implemented - per Rule 1, implementation of 16.1 (the one
  unblocked item) awaits the user's go-ahead.
- **Next Action:** offer to build 16.1 (`examples/control_flow_demo.fusion`) now, since
  it's the only Task 16 item not blocked on an unbuilt feature; everything else in Task 16
  waits on its own feature being scoped and built first.
- **Added Task 17 (Mutable vs. Fixed Strings, Templated Fixed Strings & String Pooling),
  per user request (2026-09-27):** `m"..."` (explicit, though a plain literal is already
  mutable) vs. `f"..."` (fixed/immutable - "mutating" methods return a new value, never
  change the original) vs. templated fixed strings, the genuinely new part - a fixed string
  holding unresolved `{@1}`/`{@2}` placeholders becomes a reusable, callable template
  invoked later with fresh arguments each time (deferred resolution, distinct from Fusion's
  existing `{@N}` interpolation which resolves immediately at the call site). Also: strings
  are not pooled by default (each stored only where declared), pooling proposed as an
  opt-in `fusion.toml` `[strings]` setting to enable only after profiling shows real
  benefit; and a security note that plain strings are the wrong type for passwords/secrets
  (can't be reliably zeroed, pooling could retain copies) - flagged for a future
  `fusionlib.Crypto` secure-storage type, not scoped here.
  - Logged in both places per the user's explicit request: full design write-up in
    `FutureFeatures.md` (under "Type System Enhancements"), tracked task with 5 proposed
    sub-tasks here. Logged only, not implemented - per Rule 1, needs scoping approval
    before any work begins, same as Tasks 13/14/16.
- **Next Action:** Task 17 is logged only - no implementation expected until the user
  re-opens it for scoping. 16.1 remains the nearest actionable item if the user wants to
  build something now.
- **Project review + Task 18 (Core Language Foundation), 2026-10-07:** Claude reviewed the
  project at the user's request. Main conclusion: the documented vision is far larger than
  the implemented core, and a handful of missing core features block almost every open
  task. The user agreed - "the first goal is to get a simple working language first" - and
  asked for this to be logged as a task. Task 18 = functions with full parameter types,
  structs, proper strings, `import`/multi-file projects, and a minimal layered stdlib.
  - Two real gaps verified while grounding the task: (1) default parameter values are
    parsed and type-checked but unusable at call sites (`greet()` fails "expects 1
    argument(s), got 0") even though CLAUDE.md advertises the syntax; (2) string `==`
    compiles to C pointer comparison, correct today only because GCC deduplicates identical
    literals - logged as 18.1 and 18.3
  - Review, cautions, and the user's proposed answer to ecosystem fragmentation (per-symbol
    capability signatures, with the importing project's strategy overriding imported code)
    written up in a new `FutureFeaturesCaution.md`
- **Next Action:** Task 18 is the recommended next priority - start by writing the detailed
  plan for 18.1 and getting it approved.
- **Equality operators + Task 19 + memory guide, 2026-10-07:** user added the equality
  operator family (`=`, `==`, `===`, `!=`, `!==`, `!===`) to Task 18.3 - logged with two
  possible readings, **awaiting the user's decision on meaning**. User set a zero-trust
  principle for libraries ("do not trust library authors at all") and asked for: explicit
  per-function capability signatures visible before compiling, Ada-style project
  restrictions, handling of closed/licensed libraries, sandboxing with resource budgets and
  host-reclaimed memory, supply-chain security against compromised repos, and defenses
  against code hidden to manipulate AI assistants. Logged as **Task 19** (6 sub-tasks).
  Added a memory-strategy selection guide and the expanded security design to
  `FutureFeaturesCaution.md`.
- **Next Action:** unchanged - Task 18 first. Get the user's answer on the equality operator
  meaning (18.3) before that sub-task is planned.
- **User decisions + start of Task 19, 2026-10-07:**
  - Equality: `=` is assignment as a statement but comparison inside an `if` condition;
    `==` compares value everywhere (`xx == "2"` true when `xx` is 2); `===` compares type and
    value. Recorded in 18.3 with the remaining open points (negation pairing, `while`/`else
    if`, a small explicit cross-type table for `==`, char vs string)
  - Security principle sharpened: **never trust code**; no defense is airtight - the goal is
    to make attacks as hard and unlikely as possible, accepting importing code always carries
    risk. AI-targeted content will be handled by an input guard in the future `fusionlib.AI`
    module - logged now as 19.7 (far future)
  - Config: `fusion.toml`, `fusion.yaml`, `fusion.json`, and `fusion.ini` to be accepted
    interchangeably - new **Task 20** (extends Task 12.12)
  - User chose to start **Task 19** now. Only 19.6 has no dependency on `import`, so it goes
    first. Verified both 19.6 attacks (homoglyph identifiers, Trojan Source bidi characters)
    compile today. Wrote the **19.6 Detailed Plan** in Task 19 - **awaiting approval**,
    including one decision: ASCII-only identifiers by default (recommended) vs. Unicode
    identifiers with mixed-script checks
- **Next Action:** get the user's approval on the 19.6 Detailed Plan (and the identifier
  decision), then implement 19.6.1-19.6.5.
- **Task 19.6 COMPLETE, 2026-10-07.** User approved the plan and chose ASCII-only identifiers
  by default. Implemented: new `src/lexer/source_security.py` (rejects bidi/invisible
  characters everywhere incl. comments and strings; ASCII-only identifiers with an opt-in that
  still rejects mixed scripts and compatibility characters); `\uXXXX` escapes; `[source]
  allow_unicode_identifiers` in `fusion.toml`; lexer warnings printed by `main.py` (closes
  Task 15.7). Both originally-verified attacks are now rejected with precise errors.
  - **Found and fixed:** char literals were broken end-to-end (`char c = 'a'` printed `'`) -
    nothing decoded the literal; the parser now does. A parser test asserting the buggy
    behavior was corrected
  - **Found and logged, not fixed (outside the approved plan):** `%` inside a printed string
    is treated as a printf format code - `print("100% done")` prints stack garbage. Logged in
    Task 18.3 as a verified format-string bug (CWE-134), recommended to fix soon
  - Codegen C-escaping consolidated into one helper (`escape_c_text`), which also keeps
    control/invisible characters out of generated C as octal escapes
  - 54 new tests; full suite 1173 passed, 8 skipped; 8/8 examples
- **Next Action:** the rest of Task 19 needs `import` (Task 18.4). Recommended next: fix the
  printf `%` bug (small, security-relevant), then Task 18 (Core Language Foundation) starting
  with a detailed plan for 18.1.

## CRITICAL RULES (Reminder)

**FOR CLAUDE:**
1. **NEVER start implementation without approved plan**
2. **ALWAYS update this file after each sub-task**
3. **NEVER use emojis in code files (.py, .c, .h, etc.)**
4. **ALWAYS follow PLAN → APPROVE → IMPLEMENT → UPDATE workflow**
5. **Mark tasks as complete IMMEDIATELY after finishing**
6. **Ship a runnable example in `examples/` for every new feature** - see Task 16

---

## Related Documentation

- **task/taskSummary.md** - MVP tasks (Tasks 1-4, ARCHIVED)
- **task/taskSummaryArchive.md** - Completed post-MVP task detail (Tasks 5-9, 12, ARCHIVED)
- **CLAUDE.md** - AI assistant instructions
- **task/Revisit.md** - Technical debt
- **files/fusion-language-spec.md** - Language specification
- **FutureFeatures.md** - Long-term planned features
- **task/task-10-self-hosting-plan.md** - Self-hosting detailed plan
- **task/task-11-llvm-backend-plan.md** - LLVM backend detailed plan
- **files/Fusion_Hardware_Interface_Definition_Language_HIDL.md** - HIDL vision doc (Task 13,
  blocked/future)

---

**Next Action:** Tasks 18.2.1 (core structs), 18.2.2 (named arguments) and 18.2.2b (`{@N}`
placeholders, left-to-right arguments), 18.2.3 (nesting) and 18.2.4 (array return values)
are complete - **Task 18.2 is done**. **18.3.1** (string values, automatic cleanup) is
complete. Next: **18.3.2 (string operations)** - the 18.3 plan is approved. Then Task 21. Open logged items: Task 15.8 (reserve the `fusion_`
prefix - before 18.4), 15.10 (interpolated strings outside `print()` - real fix in 18.3) and
15.12 (operator operand evaluation order).
Closures wait for 18.3's memory-ownership decision. Task 19.1-19.5 need 18.4 (`import`); Task
20 (multi-format config) is unblocked. Read `FutureFeaturesCaution.md` before picking up
anything from FutureFeatures.md. Completed-task detail for Tasks 5-9 and 12 lives in
`task/taskSummaryArchive.md`.


---

# CLAUDE.md as it was before Task 22 (2026-10-09), verbatim

Status, feature lists and the syntax reference now live in FEATURES.md and
SYNTAX_REFERENCE.md; this copy keeps the old narrative searchable.

## Fusion Programming Language - Claude Code Instructions

**Project:** Fusion Compiler Development
**Icon:** 🏗️ (official)
**Status:** MVP Complete - Post-MVP Development Phase

---

### 🚨 CRITICAL RULES - READ FIRST EVERY SESSION

#### Rule 1: PLAN FIRST, THEN ACT

**NEVER implement without an approved plan!**

1. **Read taskSummary2.md** at session start
2. **Create detailed plan** in taskSummary2.md for ANY new work
3. **Show plan to user** and get approval
4. **ONLY THEN** implement the approved plan
5. **Update taskSummary2.md** after completing each sub-task

**Why:** Prevents AI drift, hallucinations, and wasted effort.

**Example Workflow:**
```
User: "Add const keyword support"
Claude: [Read taskSummary2.md]
Claude: [Add Task 7.X with detailed sub-tasks]
Claude: "Here's my plan... [show plan]. Should I proceed?"
User: "Yes, go ahead"
Claude: [Implement Task 7.X.1]
Claude: [Update taskSummary2.md - Task 7.X.1 complete]
Claude: [Implement Task 7.X.2]
... etc
```

---

### 📋 IMPORTANT NOTES

#### Repository Status
- **Repository is PUBLIC** (made public 2026-08-04, after a git-history scrub removed the
  personal email address that had been in early commits - verified via GitHub API that the
  scrub held and a commit-search for the email returns zero results)
- **Naming Conflict Discovered**: There is an existing programming language called "Fusion"
  - https://github.com/fusionlanguage/fut
  - https://fusion-lang.org/
- **Renaming Plan**:
  - Will continue using "Fusion" name during development
  - Will rename ONLY after language is fully working and stable
  - Rename will happen after we can compile Fusion code to executables without issues
  - No rush - focus is on getting the language working correctly first

---

#### Rule 2: NO EMOJIS IN CODE FILES

**CRITICAL: Emojis cause encoding errors!**

✅ **Emojis OK in:**
- Chat responses
- Markdown files (*.md)
- Comments in markdown

❌ **NEVER use emojis in:**
- Python files (*.py)
- C files (*.c, *.h)
- Any source code files
- Configuration files
- JSON/YAML files

**Why:** Unicode characters cause encoding errors on different systems (cp1252 on Windows, UTF-8 on Linux, etc.)

**Instead of emojis in code, use:**
- `[OK]` not ✓
- `[FAIL]` not ✗
- `[WARN]` not ⚠️
- `# TODO` not 🔴

---

#### Rule 3: Task Tracking

**Active Files:**
- `taskSummary2.md` (ROOT folder) - Post-MVP tasks (Tasks 5+)
- `task/taskSummary.md` (ARCHIVED) - MVP tasks (Tasks 1-4)
- `task/taskSummaryArchive.md` (ARCHIVED) - Completed post-MVP task detail (Tasks 5+)
- `task/task-X.X.md` - Detailed task breakdowns

**Task Numbering:**
- Tasks 1-4: MVP (Phases 1-4) - COMPLETE
- Tasks 5+: Post-MVP (Verification, new features) - ACTIVE

**Update Frequency:**
- After EVERY sub-task completion
- At session start
- At session end

**Archiving Policy (minimize token usage):**
- `taskSummary2.md` grows every session and gets expensive to read into context - keep it
  small by moving fully-completed task sections out of it
- When a whole numbered task (all its sub-tasks) is marked Complete, move that task's full
  section (sub-tasks, success criteria, deliverables) from `taskSummary2.md` to
  `task/taskSummaryArchive.md`, verbatim
- Leave behind a short pointer in `taskSummary2.md` where the section was (task name + status +
  "see task/taskSummaryArchive.md") - do NOT delete the Overall Progress table row or Working
  Notes session history; those stay in the active file
- Do this as part of closing out a task (same session it's completed, or the next time
  `taskSummary2.md` is touched), not as a separate ceremony the user has to ask for each time

---

#### Rule 4: File Organization

**Current Structure:**
```
d:\Dropbox\Fusion\
├── taskSummary2.md           [ACTIVE - Keep in root]
├── CLAUDE.md                 [This file]
├── README.md                 [Project readme]
├── main.py                   [Compiler entry point]
├── task/                     [Task tracking]
│   ├── taskSummary.md        [ARCHIVED - MVP complete]
│   ├── taskSummaryArchive.md [ARCHIVED - completed post-MVP task detail]
│   ├── task-*.md             [Task details]
│   └── Revisit.md            [Technical debt]
├── files/                    [Documentation]
│   ├── *.md specs            [Language specs]
│   └── archive/              [Old versions]
├── src/                      [Source code]
│   ├── lexer/
│   ├── parser/
│   ├── semantic/
│   ├── codegen/
│   ├── config/               [Project config - fusion.toml loading, Task 12.12]
│   └── utils/
├── tests/                    [All test files]
│   ├── test_*.py             [Unit tests]
│   └── verify_examples.py    [Verification script]
├── examples/                 [Example programs]
│   ├── *.fusion              [Fusion source]
│   └── *.exe                 [Compiled executables]
├── FutureFeatures.md         [Post-MVP features - a menu, not commitments]
└── FutureFeaturesCaution.md  [Read before FutureFeatures.md - review, cautions, priorities]
```

**Rules:**
- taskSummary2.md stays in ROOT (active file)
- Use `files/` for documentation
- Use `tests/` for all test scripts
- NO `docs/` folder until compiler goes live

---

### 📍 CURRENT STATUS

**Date:** 2026-10-08
**Phase:** Post-MVP Development - Tasks 5-9 and 12 complete; Task 18 (Core Language) in progress
**MVP Status:** ✅ COMPLETE - see task/taskSummary.md; Tasks 5-9 and 12 also complete (see below)

**Test Results:**
- 1,452 tests passing (99.5%)
- 8 tests skipped (single-quote comment syntax - deferred design decision, conflicts with
  char literals; the earlier 2 skipped const tests were unskipped in Task 8.5)
- 0 tests failing

**Example Verification:**
- 11/11 examples compile, run, and produce correct output (hello_world, factorial, fizzbuzz,
  calculator, sum_array, max_three, const_demo, arrays_demo, functions_demo, structs_demo,
  strings_demo)
- Plus `examples/project_config_demo/` - a manual (not automated-harness) demo of
  `fusion.toml` actually changing compiler behavior (Task 12.12)
- FizzBuzz bug fixed long ago (Task 6.2) - was a lexer bug in interpolation part-splitting

**Completed since MVP:** Task 5 (cleanup), Task 6 (verification/FizzBuzz fix), Task 7 (git/
GitHub), Task 8 (const), Task 9 (fixed-size arrays v1), Task 12 (all 12 sub-tasks: Typed AST,
codegen split, block scoping, memory model semantics, docs sync, project config system, and
two deliberately-deferred design decisions - IR layer and stdlib lowering)

**In progress:** Task 18 (Core Language Foundation). **18.1** (default params, array
params, lambdas) is complete. **18.2 (structs)** has an approved four-part plan; **18.2.1**
(core structs), **18.2.2** (named arguments), **18.2.2b** (`{@N}` placeholders,
left-to-right argument order), **18.2.3** (nesting) and **18.2.4** (array return values) are
complete - **18.2 is done**. **18.3 (proper strings)** has an approved five-part plan;
**18.3.1** (string values, automatic cleanup, comparison) is complete, next is **18.3.2
(string operations)**. Then **Task 21 (error handling)**, scheduled right after 18.3. Task 19.1-19.5 depend on 18.4 (`import`). Guiding rule:
a simple working language first, complex features after (see `FutureFeaturesCaution.md`).
Security principle: **never trust code**.

**Open / not yet scoped:** Task 13 (HIDL module), Task 14 (nullable arrays/safe navigation),
Task 15 (deferred-decisions revisit list), Task 16 (example coverage), Task 17 (mutable/fixed
strings & pooling), Task 10 (self-hosting), Task 11 (LLVM backend) - see taskSummary2.md

**Next:** See taskSummary2.md's "Next Action" line (bottom of file) for the current session's
starting point

---

### 🎯 Core Concept

Fusion is an **agnostic programming language** where developers configure which features, safety levels, and performance systems apply per build or project.

The compiler adapts to project configuration (memory model, locking strategy, strictness level, async behavior).

---

### 📊 MVP Summary (Tasks 1-4 - COMPLETE)

#### Phase 1: Lexer (100% Complete)
- 9/9 tasks complete
- 412 tests passing
- Tokenization, indentation tracking, block styles, keywords, operators, literals, comments

#### Phase 2: Parser (100% Complete)
- 6/6 tasks complete
- 251 tests passing
- AST nodes, expression/statement/declaration parsing, all 3 block styles

#### Phase 3: Semantic Analyzer (100% Complete)
- 6/6 tasks complete
- 230 tests passing
- Symbol table, type checking, name resolution, control flow, entry point validation

#### Phase 4: Code Generator (100% Complete)
- 5/5 tasks complete
- 150 tests passing
- C code generation, GCC integration, end-to-end compilation

**Total:** 1,041 tests passing across all phases

---

### 🗂️ Documentation Reference

| File | Location | Purpose |
|------|----------|---------|
| **taskSummary2.md** | Root | Active task tracking (Tasks 5+) |
| **taskSummary.md** | task/ | Archived MVP tasks (Tasks 1-4) |
| **taskSummaryArchive.md** | task/ | Archived completed post-MVP task detail (Tasks 5+) |
| **task-X.X.md** | task/ | Detailed task breakdowns |
| **Revisit.md** | task/ | Technical debt tracking |
| **fusion.ebnf** | files/ | Grammar specification |
| **fusion-language-spec.md** | files/ | Complete language spec (5000+ lines) |
| **fusion-summary.md** | files/ | High-level overview (historical planning snapshot - predates compiler work, see its own header note) |
| **fusion_specs.md** | files/ | API specifications |
| **fusion-strict.md** | files/ | Strict mode rules |
| **fusion-threading-concurrency.md** | files/ | Threading model |
| **fusion-planning.md** | files/ | Development roadmap |
| **Fusion_Hardware_Interface_Definition_Language_HIDL.md** | files/ | HIDL vision doc (Task 13, blocked/future) |
| **Fusion_domain.md** | files/ | User-facing domain-first feature hierarchy - what Fusion supports/will support, organized by language domain (types, control flow, OOP, memory, concurrency, stdlib), not by build status |
| **task-10-self-hosting-plan.md** | task/ | Self-hosting detailed plan |
| **task-11-llvm-backend-plan.md** | task/ | LLVM backend detailed plan |
| **FutureFeatures.md** | Root | Post-MVP features (IDE, Settings, etc.) - a menu of possibilities, not commitments |
| **FutureFeaturesCaution.md** | Root | Read before FutureFeatures.md: project review, cautions (scope, feature interactions, ecosystem fragmentation), memory-strategy selection guide, library trust/sandboxing/supply-chain security (zero trust in library authors), and why core-language work (Task 18) comes first |

---

### 🔧 Quick Syntax Reference

#### Function Declaration
```fusion
// Return-type-first syntax
<return_type> function <name>(<type> <param> = <default>)

// Examples
int function add(int a, int b) : a + b
void function greet(string name = "World") : print("Hello, {name}!")

// Defaults must come last and be constants (literals, or a negated number); omitted
// trailing arguments are filled in at the call site: greet() -> greet("World") (Task 18.1.1)

// Named arguments (Task 18.2.2): any order, unnamed ones first, any default skippable;
// evaluated left to right as written. Not for builtins or function variables
createShip("Discovery", crew = 80)
int r = sub(b = 5, a = 3)
```

#### Lambdas (Task 18.1.3 - no closures yet)
```fusion
(int) : int op = func(int x) : x * 2     // function type, inline lambda
int function apply((int) : int f, int v) : f(v)
int r = apply(tripler, 5)                // named functions are values too
```

#### Block Styles
```fusion
// 1. Indentation (Python-style)
if condition
    statement1

// 2. Braces (C/Java-style)
if condition {
    statement1
}

// 3. End keyword (VB.NET-style)
if condition
    statement1
End if
```

#### String Interpolation
```fusion
// Inline: {variable}
print("Name: {name}, Age: {age}")

// Positional: {@1}, {@2}, ... - print's arguments after the text, any order, repeatable;
// each argument evaluated once, left to right (Task 18.2.2b)
print("User {@1} is {@2} years old", name, age)
print("{@2} before {@1}", a, b)
```

#### Strings (Task 18.3 - values, freed automatically)
```fusion
string a = "apple"
string b = a            // an independent copy
b = "banana"            // a is still "apple"
bool same = a == "apple"    // compares the text; < and > are alphabetical
```
Joining, `len`, `s[i]`, `substring`, conversions: 18.3.2. `string s = "x is {x}"`: 18.3.3.

#### Variable Declaration
```fusion
// Explicit type (required in safe mode)
int count = 0
string name = "Alice"

// Constant (must initialize)
const float PI = 3.14159
```

#### Arrays
```fusion
// Fixed size, inferred from the literal
int[] scores = [10, 20, 30]

// Explicit size, zero-initialized
float[3] buffer

scores[0] = 99          // element assignment
int n = len(scores)     // size (compile-time constant)

// Array parameters (by reference): int[] = any size (len() works), int[3] = exactly 3
int function sum(int[] values)
int total = sum(scores)

// Array return values need a size (Task 18.2.4)
int[3] function podium() : [3, 1, 2]
int[3] p = podium()     // or: p = podium(), podium()[0]
```

#### Structs (Task 18.2.1 - fields only, value types)
```fusion
struct Point            // also: struct Point { ... }  or  ... End struct
    int x
    int y

struct Player
    string name
    float health = 100.0     // field defaults: constants only

Point a = Point(3, 4)        // generated constructor, fields in declaration order
Point n = Point(y = 4, x = 3)   // named construction (18.2.2)
Point b = a                  // copies; b.x = 9 leaves a alone
Point z                      // every field its default, or zero
a.x = 10
print("({a.x}, {a.y})")      // fields in interpolation
Point function add(Point p, Point q) : Point(p.x + q.x, p.y + q.y)   // by value
```
Nesting (18.2.3): struct fields can be structs and fixed-size arrays (`int[3] scores`,
`Point[2] corners`); arrays of structs (`Point[] pts = [Point(1, 2)]`, `pts[0].x = 7`).
No methods/operators in structs - use functions. Not yet: `==` on structs (18.3), printing a
whole struct.

#### Project Configuration (`fusion.toml`)
```toml
## Optional - place next to your .fusion source file (or in the cwd). Every key defaults
## to the value shown; a missing file is not an error.
## Decided (Task 20, not yet implemented): fusion.yaml / fusion.json / fusion.ini will be
## accepted interchangeably. Until then only fusion.toml works.
[indentation]
tab_width = 4        # spaces per tab
allow_mixed = true   # mixed tabs/spaces: warning (true) vs compile error (false)

[source]
allow_unicode_identifiers = false   # ASCII-only identifiers by default (Task 19.6)

[structs]                      # Task 18.2
max_nesting_depth  = 3         # 1 = no nested structs; depth 4+ is an error by default
warn_nesting_depth = 3         # warn from this depth; 0 = never warn
string_storage     = "owned"   # "pooled" reserved (Task 17) - compile error until then
string_mutable     = true      # false = string fields fixed after construction
string_warn_length = 64        # guideline only: longer strings kept, with a warning
string_max_length  = 4096      # the one hard cut-off; "max memory" = no limit (unsafe)

[safety]
mode = "normal"      # "normal" | "strict" - reserved, not yet enforced (Task 12.12)

[backend]
target = "c"         # "c" only for now - "llvm" reserved for Task 11
```

---

### 🔑 Reserved Keywords (67 total)

**Control Flow:** if, else, for, while, loop, end, break, continue, return, match, case

**Functions:** function, func, async, await

**Classes:** class, struct, interface, enum, inherits, implements, property, get, set

**Modifiers:** public, private, protected, static, virtual, override, abstract, sealed

**Variables:** var, const

**Literals:** true, false, null, this

**Operators:** and, or, not, is, in

**Types:** int, float, double, string, bool, char, byte, short, long, void

**Memory:** Unique, Shared, Weak

**Threading:** go

**Error:** try, catch, finally, throw, Error

---

### 📚 Fusion Standard Library (fusionlib)

**21 Modules Total**

#### Core Libraries (5 modules)
- **Core** - Essential types, Console I/O, DateTime
- **Math** - Vector, Matrix, Quaternion, trigonometry
- **Collections** - List, Dictionary, Set, Queue, Stack, LINQ
- **Threading** - Threads, Goroutines, Channels, Mutex, Async/await
- **IO** - File operations, Streams, Compression

#### Additional Libraries (12 modules)
- **Net** - TCP/UDP, HTTP, WebSocket, DNS, Email, FTP
- **Data** - JSON, CSV, XML, YAML, Markdown, INI
- **System** - Process management, DLL loading, environment
- **Lang** - Multi-language compilation (C, C++, Java, Python)
- **Languages** - i18n/l10n, translations, locale
- **GUI** - HTML5-compliant cross-platform UI
- **Graphics** - 2D/3D rendering, sprites, shaders
- **Audio** - Sound playback, synthesis, effects, MIDI
- **Crypto** - Encryption, hashing, SSL/TLS
- **Database** - SQL/NoSQL support, ORM
- **Web** - HTTP server, REST API framework
- **AI** - Neural networks, ML algorithms

#### IDE & Development (4 modules)
- **Reflection** - Runtime type inspection, dynamic execution
- **Test** - Unit testing framework, assertions, coverage
- **Diagnostics** - Profiling, logging, debugging
- **DocWiki** - Automatic documentation generation

**Import Pattern:** `import Fusion.<ModuleName>` or `import fusionlib.<ModuleName>`

---

### ⚙️ Compiler Implementation Details

**Language:** Python (for MVP)
**Target:** C code → GCC → Native executable
**Future:** Self-hosting (rewrite compiler in Fusion)

**Current Features:**
- Block-level (lexical) scoping: a variable declared inside `if`/`while`/`for` is only
  visible inside that block, and a nested block can shadow an outer variable of the same
  name (Task 12.6, complete - replaced the earlier function-scoped model, which had a
  real bug: semantic analysis accepted programs whose generated C could never actually
  compile, since C's own `{ }` braces are natively block-scoped)
- Three block styles (indentation, braces, End keywords)
- String interpolation ({var}, {p.x}, and positional {@1} placeholders in print - Task 18.2.2b)
- Type checking with automatic int→float promotion
- Recursive functions and lambdas
- void main() → int main() automatic conversion
- C keyword name mangling (function "double" → "fusion_double")
- const declarations: must initialize, enforced immutable by semantic analyzer, emitted as
  C `const` (Task 8, complete)
- Fixed-size arrays: `int[] x = [1,2,3]` or `int[5] x`, element read/write (`x[i]`,
  `x[i] = v`), `len(x)` resolved to a compile-time constant (Task 9 v1, complete)
- Project configuration via an optional `fusion.toml` (source file's directory, then cwd) -
  `[indentation]` (`tab_width`/`allow_mixed`) actually reaches the lexer; `[safety]`/
  `[backend]` are parsed/validated but not yet enforced (Task 12.12, complete - see
  `src/config/project_config.py` and `examples/project_config_demo/`)
- Source-level attack defenses (Task 19.6, complete - `src/lexer/source_security.py`):
  invisible/bidirectional control characters rejected anywhere in a file incl. comments and
  strings (Trojan Source); identifiers ASCII-only by default, opt-in via `[source]
  allow_unicode_identifiers` (mixed look-alike scripts still rejected); `\uXXXX` escapes in
  string and char literals; lexer warnings printed by `main.py`
- Char literals work correctly end-to-end (`char c = 'a'` - was broken before Task 19.6)
- Functions (Task 18.1, complete): parameter default values; arrays as parameters (`int[]` any
  size, `int[5]` exact, by reference); lambdas and function types (`(int) : int`), named
  functions as values, calls through function variables - no closures yet (Task 18.3 first)
- Structs (Task 18.2.1): fields only (no methods), three block styles, generated positional
  constructor, field defaults, `.` access/assignment incl. in `{p.x}` interpolation, value
  semantics (copy on assign/pass/return), const structs, `[structs]` string-field length
  rules (see `tests/test_structs.py`, `examples/structs_demo.fusion`); nesting (18.2.3) -
  struct and fixed-size array fields, arrays of structs, `[structs]` depth limits
- Strings are values (Task 18.3.1): each variable/field/element owns its text, copies are
  independent, and the compiler frees every string exactly once (block end, return, break,
  continue, end of statement for temporaries) - no GC. `==`/`!=` compare text, `<`/`>`
  alphabetical. Tests compile with `-DFUSION_LEAK_CHECK`, which fails a program that leaks
  (exit 3) or double-frees (exit 4) - see `src/codegen/c_memory.py`
- Named arguments (Task 18.2.2): `f(b = 1, a = 2)`, `Point(y = 4, x = 3)` - any order after
  unnamed ones, any defaulted parameter skippable
- Every call's arguments are evaluated left to right as written; `print("{@2} {@1}", a, b)`
  positional placeholders (Task 18.2.2b)

**Known Limitations (by design):**
- Single-quote comments disabled (conflicts with char literals)
- Identifiers are ASCII-only unless `fusion.toml` opts in; char literals hold one ASCII
  character (a C `char` is one byte) - both by design (Task 19.6)

**Known bugs (logged, not yet fixed):**
- Interpolated strings only work as `print()`'s own argument - elsewhere they're now a clear
  error (Task 15.10, they used to generate invalid C); `{...}` holds a name or field path
  (`{p.x}`), not a full expression yet. Building strings at run time is Task 18.3
- Operands of operators (`next(c) - next(c)`) are still evaluated in C's unspecified order -
  call arguments are left to right since Task 18.2.2b; operators are Task 15.12
- const follows the same block scoping as other variables (no global/class-level
  constants yet - classes not implemented)
- `fusion.toml`'s `[safety]`/`[backend]` sections are recognized and validated but not
  enforced by any compiler pass yet (same status as the `Unique`/`Shared`/`Weak` keywords
  below - reserved, not implemented); `[indentation]`, `[source]` and `[structs]` change
  real behavior today
- Arrays can be function parameters (by reference) and sized return values (`int[3]
  function f()`, Task 18.2.4 - a returned array must be stored, assigned, indexed or
  returned, not passed straight on); they're single-dimension, fixed-size (no dynamic resize), no bounds checking, and not nullable (no `.length`,
  `?.`, or `?[` yet - see taskSummary2.md Task 14)

---

### 🔄 Archive Policy

**Ignore unless explicitly requested:**
- `files/archive/*` - Old specification versions
- Single-quote comment tests (8 skipped) - Future design decision

**Technical Debt:**
- See `task/Revisit.md` for deferred issues
- Review before each major release

---

### 🎯 Auto-Update Policy

**When updating any Fusion specification, automatically propagate changes to ALL relevant files:**

| If User Changes... | Must Auto-Update... |
|-------------------|---------------------|
| Lambda syntax | EBNF grammar, language-spec, summary, CLAUDE.md, examples |
| Block syntax | EBNF grammar, language-spec, summary, CLAUDE.md |
| Standard library module | fusionlib table (CLAUDE.md), language-spec, summary |
| Type system | EBNF grammar, language-spec, summary, CLAUDE.md |
| String interpolation | language-spec, CLAUDE.md, code examples |
| Keywords/operators | EBNF grammar, language-spec, summary |

**DO NOT ASK** - just update all files automatically to maintain consistency.

---

### 📝 Session Workflow

**At Session Start:**
1. Read `taskSummary2.md`
2. Check current task status
3. Review any notes from previous session

**During Work:**
1. Create plan in taskSummary2.md for new tasks
2. Get user approval
3. Implement approved plan
4. Update taskSummary2.md after each sub-task

**At Session End:**
1. Update taskSummary2.md with current state
2. Document any blockers or issues
3. Set "Next Action" for next session

---

### 🚀 Next Steps

**Current Focus:** Task 18.3.1 (string values and automatic cleanup) is done. Next: 18.3.2
(string operations), per the approved 18.3 plan in taskSummary2.md; then Task 21 (error
handling). Read
`FutureFeaturesCaution.md` before picking up anything from `FutureFeatures.md`.

**Completed:**
- Tasks 1-9 and 12 - see task/taskSummary.md and task/taskSummaryArchive.md for full detail

**Planned (see taskSummary2.md for full detail and current blockers):**
- Task 13: HIDL module, Task 14: Nullable arrays & safe navigation - both unblocked, need
  scoping approval
- Task 15: Deferred decisions revisit list (IR layer, stdlib lowering, a LambdaExpr scope
  bug, Task 10/11 ordering, etc.) - each item has its own trigger
- Task 16: Example program coverage (16.1 buildable now)
- Task 17: Mutable/fixed strings, templated strings, string pooling - logged, not scoped
- Task 10: Self-hosting, Task 11: LLVM backend (both planning-complete, intentionally not
  started - ordering between them is itself an open question, Task 15.4)

---

### 💻 Setting Up a New Machine

The repo is fully self-describing - no out-of-band context is needed beyond this file and
`taskSummary2.md`. To verify a fresh environment:

1. **Python 3.11+** (required - `src/config/project_config.py` uses stdlib `tomllib`)
2. **GCC on PATH** (MinGW-w64 on Windows) - `main.py` invokes `gcc` directly
3. `pip install -r requirements.txt`
4. `python -m pytest tests/ -q` - expect **1452 passed, 8 skipped**
5. `python tests/verify_examples.py` - expect **11/11**

If both match, the environment is correct. Note `Notes/` (user's AI review notes) and
`.claude/settings.local.json` (Claude Code permissions) are gitignored - they exist only via
Dropbox sync, not via `git clone`.

---

**Last Updated:** 2026-10-08
**Version:** 2.0 (Post-MVP)
**Next Action:** See taskSummary2.md

---

## TASK 22: Project Tracking Restructure (COMPLETE 2026-10-09)

**Goal:** save tokens without losing context (user request). Housekeeping only - no compiler
changes, test count unchanged. One commit.
- [x] 22.1 New `FEATURES.md` (root) - the one status tracker. Line format, grep-friendly:
      top-level `## 18 Core Language Foundation [ ]`; sub-tasks tab-indented, status first:
      `<TAB>[DONE] 18.1 Functions`, `<TAB><TAB>[ ] 18.3.2 String operations`,
      `[POSTPONED to 17.4] String pool` (blocked by a needed feature). Every task 5-21, plus a
      "Later / advanced" part (pool, GC, string methods, closures, ...) and known bugs as items
- [x] 22.2 New `SYNTAX_REFERENCE.md` (root) - a showcase: one short working example per
      implemented feature (functions, named args, lambdas, block styles, arrays, structs,
      strings, interpolation/placeholders, control flow, fusion.toml), plus reserved words.
      Grows as features ship
- [x] 22.3 Slim `CLAUDE.md` to rules + how to run: keep the 4 rules (rewritten tracking
      rule), file layout, auto-update policy (+ the two new files), session workflow, how to
      run/test (incl. leak check), doc pointers. Remove: current status, MVP summary, syntax
      reference, feature/bug lists, next steps (-> FEATURES.md / SYNTAX_REFERENCE.md)
- [x] 22.4 Slim `taskSummary2.md` to a working file: active task's detailed plan + next action
      + latest session note. Completed detail (Tasks 9/12 leftovers, 18.1, 18.2, 18.3.1, 19.6,
      resolved 15.x, sessions 16-28) -> `task/taskSummaryArchive.md` verbatim; not-started
      task write-ups (10, 11, 13, 14, 16, 17, 19.1-19.5, 19.7, 20, 21) -> new
      `task/taskBacklog.md` verbatim, each one line in FEATURES.md
- [x] 22.5 Verify nothing lost (moved line counts match), suite + examples unchanged, commit

---


---

#### 18.3.2 (archived 2026-10-09)

**18.3.2 - String operations**
**Status: COMPLETE (2026-10-09)**
- [x] `a + b` joins two strings (also string + char); numbers are joined with interpolation
      (`"{name}{count}"`) rather than `+`, which avoids JavaScript's `"1" + 1` surprises
- [x] `len(s)`, and `s[i]` reads one character (a `char`). **Bounds-checked**: a bad index
      stops the program with a run-time error - strings know their length, so this is cheap
      (arrays stay unchecked for now)
- [x] Built-in functions (no methods - consistent with fields-only structs):
      `substring(s, start, count)`, `contains(s, part)`, `indexOf(s, part)` (-1 if absent),
      `startsWith`, `endsWith`, `toUpper`, `toLower`, `trim`
- [x] Conversions: `toString(x)` for int/float/double/bool/char; `toInt(s)`, `toFloat(s)`
      (decision 2: invalid text stops the program with a clear run-time error), plus
      `isInt(s)` / `isFloat(s)` to check first
- [x] Length/indexing unit (decision 3): bytes. `len("cafe")` is 4; accented or other
      non-ASCII text counts its UTF-8 bytes. Unicode-aware character functions are later work
- [x] Implementation: runtime functions in `c_memory.py` (`fusion_str_concat`, `_at`,
      `_substring`, `_indexOf`, ..., `fusion_parse_int/float`); built-ins registered in the
      name resolver (names reserved); a joined string is a fresh temporary like a call result.
      Run-time errors carry "file:line". 26 new tests in `tests/test_strings.py`; strings_demo
      and SYNTAX_REFERENCE extended

---

## TASK 23: Examples Folder as a Showcase (COMPLETE 2026-10-09)

**Goal:** `examples/` shows what Fusion can do - for each example the `.fusion` source, the
generated `.c`, and the working `.exe` (after self-hosting: `.fusion` + `.exe` only).
**User decisions:** `.c`, `.exe`, `#list.csv` and `#run.bat` stay **out of git** for now (local
testing/preview only - they reach the other PC through Dropbox); `.fusion` files and
`examples/CLAUDE.md` are in git.
- [x] 23.1 `python check.py --build-examples`: writes each SYNTAX_REFERENCE.md ```fusion block
      to `examples/<section-name>.fusion`, compiles it to `.c` and `.exe`. SYNTAX_REFERENCE.md
      stays the single source. Hand-written demos (hello_world, fizzbuzz, ...) stay too
- [x] 23.2 `examples/#list.csv` - `fusion,c,exe,task,added` per example; existing rows keep
      their date; regenerated by `--build-examples`
- [x] 23.3 `examples/#run.bat` - runs every `.exe`, separated by a blank line,
      `---- name.exe ----`, a blank line; ends with `pause`; regenerated by `--build-examples`
- [x] 23.4 `examples/CLAUDE.md` - the folder's rules (what belongs here; `#list.csv` and
      `#run.bat` are generated, never hand-edited; how to add an example)
- [x] 23.5 Main CLAUDE.md Rule 4 points to it (done with the scheduling update)
- [x] 23.6 Remove the stray `examples/New folder`; `fusion.yaml` -> `files/fusion-overview.yaml`
      (done - it would have been read as a project config once Task 20 lands)

---


---

#### 18.3.2b (archived 2026-10-09)

**18.3.2b - Unicode by default** (user decisions 2026-10-09; APPROVED - "lets continue")
- [x] Config `[strings] encoding = "utf-8"` (default) | `"ascii"`; `"utf-16"` / `"utf-32"`
      listed as possible values but rejected as "not implemented yet" (like `llvm`)
- [x] `fusion_string` gains a character count (`chars`); plain-ASCII text has chars == len,
      the fast path (no scanning). Non-ASCII literals are emitted with their count
- [x] `len(s)` = characters, new `lenb(s)` = bytes; `s[i]`, `substring`, `indexOf` count
      characters (bounds errors too); UTF-8 is decoded/encoded in the runtime
- [x] `char` holds any Unicode character: C type `fusion_char` (32-bit; 1 byte in ascii
      mode); `char c = 'é'` valid; printing/joining/`toString` encode it as UTF-8
- [x] Helpers: `isAscii(s)`, `asciiOnly(s, replacement)`, `charCode(c)`, `fromCharCode(n)`
      (bad code point = run-time error), `byteAt(s, i)` (one byte, bounds-checked)
- [x] ascii mode: a non-ASCII string or char literal is a compile error naming the character
      (moved from the lexer, which used to reject every non-ASCII char literal)
- [x] Tests (incl. é / 日本 / emoji, leak check), SYNTAX_REFERENCE section, spec + FEATURES
- [x] Done 2026-10-09: `fusion_string` gained `chars`; `fusion_char` is uint32_t (unsigned char
      with `#define FUSION_ASCII`); UTF-8 helpers in `c_memory.py`. Found and fixed: the
      end-to-end test helper wrote sources / read output in Windows' cp1252, which can't hold
      e.g. U+65E5 - now UTF-8. 19 new tests (strings + config); syntax_unicode example

---

#### 18.3.3 (archived 2026-10-09)

**18.3.3 - Interpolated strings as values (the real fix for Task 15.10)**
- [x] `string s = "x is {x}"`, `return "Hello, {name}"`, `f("{a}-{b}")` - an interpolated
      string builds a new string anywhere, not only in `print`. Remove the 15.10 guard
- [x] `format("{@2} before {@1}", a, b)` returns the text `print` would print - the same
      placeholder rules as 18.2.2b (any order, repeatable, each argument evaluated once,
      left to right)
- [x] `print` itself is unchanged (still writes directly, no extra copy)
- [x] Done 2026-10-09: `fusion_str_format` (vsnprintf, measured first) builds the string; an
      interpolated value is a fresh temporary like a call result; `format` reuses print's
      placeholder checks. `{@N}` outside print/format is an error. 15 new tests

---

#### 18.3.4 (archived 2026-10-09)

**18.3.4 - Struct string fields become growable (user decision 2026-10-08)**
- [x] Follows from 18.3.1: a string field owns its text, so it holds any length, is copied
      with the struct, and is freed with it
- [x] `[structs] string_max_length` now also applies at run time: a longer value stored into
      a field is cut to the limit (compile-time warnings for literals stay as they are;
      `"max memory"` = no cut). `string_warn_length` stays a compile-time guideline -
      there's nothing useful to warn about while a program runs
- [x] `string_mutable = false` keeps working (no assignment after construction)
- [x] Done 2026-10-09: growable fields came with 18.3.1; added `fusion_str_limit` (cuts by
      character, takes ownership) applied by codegen to non-literal values stored in a field
      or string-array field element; `CCodeGenerator(string_max_length=...)` from fusion.toml.
      Not covered: an array returned by a function copied into an array field (`t.tags =
      names()`) is not limited - noted. 4 new tests incl. a 10,000-character field

---

#### 18.3.4b (archived 2026-10-09)

**18.3.4b - One length limit for every string** (user decisions 2026-10-09 - COMPLETE)
- [x] No limit by default: `[strings] max_length = "max"`; a number is for memory-constrained
      devices or apps, set per project. Replaces `[structs] string_max_length` (the old key
      gives a clear "moved" error) and `"max memory"` with its unsafe-setting warning
- [x] **Too long is always an error, never a cut** (user decision, revised mid-task - a
      `too_long = ignore | warn | error` setting was started and dropped): compile error for
      source text, run-time error with file:line for text built while running
- [x] Checked where strings are made (`fusion_str_make`, `_concat`, `_format`), so it covers
      every string - struct fields, variables, and arrays returned by functions (closing the
      18.3.4 gap). With no limit, no checking code is emitted at all; with a limit, each
      statement records `fusion_at` for the error message
- [x] `[structs] string_warn_length = 64` kept as the compile-time guideline
- [x] Tests rewritten (config, structs, strings); 1509 passed

---

#### 18.3.5 (archived 2026-10-09)

**18.3.5 - The equality operator family (user decisions 2026-10-07 - COMPLETE)**
Decided already: `=` assigns as a statement but compares inside a condition; `==` compares
value; `===` compares type and value. Open points, with recommendations (decision 4):
- [x] `if x = 2` compares like `==` (value) - VB-style readability
- [x] The same rule in `while` and `else if` conditions, for consistency
- [x] Negations as in JavaScript: `!=` is "not `==`" and `!==` is "not `===`". (A
      separate "not `=`" isn't needed, since `=` in a condition already means `==`)
- [x] `==` across types uses a small, explicit table - and nothing else: a number equals
      numeric text (`2 == "2"`, `2.5 == "2.5"`); a char equals a one-character string
      (`'a' == "a"`); int and float compare by value (`2 == 2.0`). Never "truthiness" (no
      bool <-> number/string), never anything else. Any other mixed pair is a compile error
      for `==`, and simply false for `===`
- [x] Structs: `==` compares every field with these same rules; `===` also requires the
      same struct type. Arrays: element by element, same size. (Closes "struct equality"
      deferred from 18.2)
- [x] Every comparison is generated per type - never C's raw `==` on anything that isn't a
      plain number (the root of the pointer-comparison bug)

Implementation (2026-10-09):
- Lexer: `===` / `!==` tokens (three-character operators). Parser: an `if` / `while` / `else
  if` condition is parsed with a flag that lets `=` act as `==` at equality level (named
  arguments `f(x = 2)` still win, as they're matched first)
- Checker: one table for `==` (above); `===` on two different types is a warning ("always
  false"), not an error. Functions can't be compared. Different struct types are `==` when
  they have the same field names in the same order and every field pair compares
- Generator (`c_equality.py`): numbers -> C `==`; number vs text ->
  `fusion_double_eq_str` / `fusion_float_eq_str` (text that isn't a number is simply
  unequal); char vs one-character string -> `fusion_char_eq_str`; structs and arrays ->
  helpers generated on demand (`fusion_eq_A__B`, `fusion_arr_eq_A__B`, length + elements)

---

#### 18.3.5b (archived 2026-10-09)

**18.3.5b - A bool prints as true / false** (user request 2026-10-09 - COMPLETE)
- [x] print, `{...}` interpolation and format() show `true` / `false`; as a value a bool stays 1 / 0
- [x] Expectations in test_strings.py and the strings_demo output updated; new test in test_equality.py

---

#### 18.3.6a (archived 2026-10-09)

**18.3.6a - Groundwork + inspect / search / extract** (COMPLETE)
- [x] Built-ins take optional trailing arguments (`BUILTIN_DEFAULTS` in name_resolver.py,
      filled in through `resolved_arguments` like user defaults): `indexOf(s, part, from = 0)`
- [x] A program's own top-level function or struct may reuse a library built-in's name
      (`left`, `right`, `trim`, ...) and replaces it; print / len / range / format stay reserved
- [x] isEmpty, isBlank, isDigits, isLetters (ASCII + Latin-1), countOf, lastIndexOf,
      indexOf with from, containsAny, left, right - C in the new `src/codegen/c_strings.py`
- [x] The whole runtime compiles warning-free under -Wall -Wextra, UTF-8 and ascii mode
- [x] Fixed on the way: `## String operations` heading -> `####` (Rule 5); its example said
      "bytes" where len counts characters

---

#### 18.3.6b (archived 2026-10-09)

**18.3.6b - Change** (COMPLETE)
- [x] replace / replaceFirst (empty `old` changes nothing), insert, remove (positions must be
      valid, like substring), repeat (negative count and results over 2 GB are run-time
      errors), reverse (by character), trimStart, trimEnd
- [x] Case rules ASCII + Latin-1 in one place (`fusion_str_case`): toUpper / toLower moved
      from c_memory.py and upgraded; capitalize / toTitle change only first letters (acronyms
      survive), words split on whitespace; y-umlaut <-> U+0178; sharp s stays
- [x] Every growing result goes through `fusion_str_take`, so `[strings] max_length` applies

---

#### 18.3.6c (archived 2026-10-10)

**18.3.6c - Padding & alignment** (COMPLETE)
- [x] padLeft / padRight / center with an optional fill char (default ' ', any Unicode
      character); center puts an odd extra fill on the right; wide strings come back unchanged
- [x] truncate(s, width, ending = "...") - at most `width` characters, ending included; an
      ending wider than `width` is itself cut to fit
- [x] Negative widths are run-time errors; the first char / string defaults for built-ins
- [x] Revised (user decision 2026-10-10): truncate adds nothing - `truncate(s, width)` returns
      only the first `width` characters; the optional "..." ending was removed

---

#### 18.3.6d-1 (archived 2026-10-10)

**18.3.6d-1 - Hex, binary, octal, both directions** (COMPLETE)
- [x] User decisions 2026-10-10: negatives in two's complement, C# style, after comparing C,
      C#, Java, Rust (two's complement) with Python, JavaScript, Go (sign + digits);
      bytes as hex now; 0x / 0b / 0o literals with `_` separators
- [x] toHex / toBinary / toOctal / toBase take an int or numeric text (the checker's
      INT_OR_TEXT_BUILTINS; the generator picks fusion_int_* or fusion_str_*), optional width
- [x] fromHex / fromBinary / fromOctal / parseInt / isInt(s, base): prefix, either case, sign;
      32-bit patterns read back as negatives for bases 2 / 8 / 16; base 10 strict
- [x] bytesToHex / hexToBytes with full UTF-8 validation (overlongs, surrogates, > U+10FFFF)
- [x] Literals: hex / binary / octal up to 32 bits (0xFFFFFFFF is -1), `_` between digits in
      every number literal; negative int literals are bracketed in C, INT_MIN written safely

---

#### 18.3.8 (archived 2026-10-10)

**18.3.8 - Raw bytes: `byte` and `bytes` (PLAN APPROVED 2026-10-10)**
User request: strings and ints convert to an array of raw bytes and back, so raw bytes can
be written and transformed by the time Fusion self-hosts. No file reading / writing yet
(Task 18.5). Scheduled now, before 18.3.6d-2.

- **Types:** `byte` - one raw byte, **unsigned 0-255** (decision 1, as C#, Go, Rust, Python;
  the spec's signed Java-style byte changes, a signed `sbyte` is for later); `bytes` - a growable array of
  bytes. `bytes` is a value like `string`: copying gives an independent copy, it's freed
  automatically, it works in struct fields and arrays. Unlike a string it is **edited in
  place**: `b[2] = 0x69`. It holds any bytes at all - no UTF-8 rule
- **Never a silent cut** (user rule): putting 300 into a byte is a compile error for a
  literal and a run-time error otherwise; a byte widens to int automatically
- **Making bytes:** `bytes b` (empty), `bytes b = [0x6B, 0x6B, 0x69]`, `newBytes(n, fill = 0)`,
  `toBytes("kkkkk")` (the UTF-8 bytes), `toBytes('k')`, `toBytes(258)` (4 bytes),
  `hexToRaw("6b6b")`
- **Byte order (decision 2):** little-endian by default (258 -> 02 01 00 00 - x86 / ARM,
  Windows, ZIP and most file formats), with an optional last argument `bigEndian = true` for
  network order: `toBytes(n, bigEndian)`, `getInt(b, at, bigEndian)`, `setInt(b, at, v,
  bigEndian)`, and the same for the 16-bit versions
- **Hex (decision 3, keep both):** `hexToBytes` / `bytesToHex` stay as shipped (text);
  new `hexToRaw(h)` -> bytes (any bytes, no text check) and `rawToHex(b)` -> "6b6b..."
- **Reading:** `b[i]` (bounds-checked), `len(b)`, `b == c` (byte by byte), `slice(b, start,
  count)`, `indexOf(b, pattern, from = 0)`, `getInt(b, at)` (4 bytes), `getInt16` /
  `getUInt16` (2 bytes) - decision 2 for byte order
- **Changing:** `b[i] = x`, `b + c` (join), `b + 0x0A` (append one byte), `setInt(b, at, v)`,
  `setInt16(b, at, v)` - positions outside the bytes are run-time errors
- **Back to text / numbers:** `toString(b)` - the bytes must be valid text (UTF-8, or ASCII
  in an ascii project), else a run-time error; check first with `isText(b)`. `getInt(b, 0)`
  for an int. `rawToHex(b)` -> "6b6b696a6b"
- **Printing (decision 4):** `print("{b}")` shows plain lowercase hex with nothing added -
  "6b6b696a6b" - the raw value only (user: never add characters without the developer's
  consent; display formatting is for downstream modules or the developer's code)
- **In C:** the same struct as a string (data, length, owned), so all of 18.3.1's copy /
  free / move rules apply unchanged - only the Fusion type differs
- Example: the kkkkk -> kkijk edit from the user's question, done on bytes in memory
- [x] Built as planned; `bytes` reuses the string struct in C (c_bytes.py), so 18.3.1's
      ownership rules apply unchanged; setInt / setInt16 count as assignments to their
      first argument (a parameter is copied on entry)
- [x] Found and fixed on the way: unary minus and arithmetic returned the operand's own type
      object, so a literal's "fits in a byte" mark leaked (`byte b = 100 + 200` compiled) -
      both now return a fresh type

---

#### 18.3.6d-2 (archived 2026-10-10)

**18.3.6d-2 - formatNumber** (COMPLETE)
- [x] Excel/.NET style (0 # , . and text around; % multiplies by 100) and printf style
      (a pattern starting with %: one conversion d i f e E g G x X o, flags, width,
      precision, %% and text after) - per the approved plan
- [x] Plan correction: its example "Total: %8.2f kr" didn't start with %, which the rule
      requires; text before a number is Excel style's job ("$0.00")
- [x] Patterns checked by Fusion itself: in src/semantic/number_patterns.py when written in
      the source (compile errors), in the C runtime when built while running; never handed
      raw to printf; %s %n %p * and second conversions rejected
- [x] Rounding half away from zero on the number as written: a float is read at 7
      significant digits, a double / int at 15 (a float 2.675 is 2.67499995 in binary)

---

#### 18.3.6e (archived 2026-10-10)

**18.3.6e - Compare** (COMPLETE)
- [x] equalsIgnoreCase, compareIgnoreCase, compareNatural(a, b, ignoreCase = false); -1 / 0 / 1
      (chosen over "any negative" - easier to test against)
- [x] Case-insensitive by code point with the toLower rules (ASCII + Latin-1)
- [x] Natural order: digit runs by value; leading zeros only break a tie (shorter first), so
      the order is total and deterministic

---

#### 18.3.6 plan and 18.3.6f (archived 2026-10-10)

**18.3.6 - Versatile string functions (PLAN APPROVED 2026-10-09)**
Same pattern as the 18.3.2 built-ins: a signature in `name_resolver.py`, a C name in
`_STRING_BUILTINS`, a C function in the runtime (`c_memory.py`). Each returns a new string;
the input is unchanged; everything counts characters (UTF-8), with the ASCII fast path.
Indexes start at 0, as `s[i]` and `substring` do. Six parts, each committed on its own:

- **18.3.6a Groundwork + inspect / search / extract** - COMPLETE, detail archived
  - Groundwork: optional trailing arguments for built-ins (decision 3), e.g.
    `indexOf(s, part, from = 0)`, `padLeft(s, width, fill = ' ')`
  - `isEmpty(s)` (no characters), `isBlank(s)` (only spaces/tabs/newlines), `isDigits(s)`
    (0-9 only, not empty), `isLetters(s)` (letters only, not empty), `countOf(s, part)`
    (non-overlapping), `lastIndexOf(s, part)`, `indexOf(s, part, from)`,
    `containsAny(s, chars)` (any one of the characters), `left(s, n)`, `right(s, n)`
- **18.3.6b Change** - COMPLETE, detail archived: `replace(s, old, new)` (every match), `replaceFirst`,
  `insert(s, index, part)`, `remove(s, start, count)`, `repeat(s, n)`, `reverse(s)` (by
  character), `trimStart`, `trimEnd`, `capitalize(s)` ("hello world" -> "Hello world"),
  `toTitle(s)` ("hello world" -> "Hello World"). An empty `old` in replace returns `s`
  unchanged; `repeat` with n < 0 is a run-time error
- **18.3.6c Padding & alignment** - COMPLETE, detail archived: `padLeft(s, width, fill)`, `padRight`, `center` (extra
  space goes right), `truncate(s, width)` - the first `width` characters, nothing added (user decision
  2026-10-10, replacing an optional "..." ending) - the result is at most `width`
  characters including the ending. A string already at or past `width` is returned as is
  by the pad functions
- **18.3.6d Number formatting and bases** (DETAILED PLAN APPROVED 2026-10-10) - COMPLETE
  Two sub-parts, each committed on its own:

  **18.3.6d-1 Hex, binary, octal - both directions** (user request 2026-10-10) - COMPLETE
  - To text - from an int **or** from text holding a whole number (`"255"`):
    `toHex(x)` -> "ff", `toBinary(x)` -> "11111111", `toOctal(x)` -> "377", and the general
    `toBase(x, base)` (2-36). Optional minimum width, zero-padded: `toHex(255, 4)` ->
    "00ff", `toBinary(5, 8)` -> "00000101". Lowercase letters (use `toUpper` for "FF").
    Text that isn't a whole number stops with a run-time error, like `toInt`
  - From text - to an int: `fromHex("ff")` -> 255, `fromBinary("101")` -> 5,
    `fromOctal("17")` -> 15, and `parseInt(s, base)` (2-36). Upper or lower case; an
    optional prefix (`0x`, `0b`, `0o`) and a leading `-` are accepted; a value outside int
    or a wrong digit is a run-time error. Check first with `isInt(s, base)` (isInt gets an
    optional base, default 10)
  - Hex text <-> decimal text needs no extra functions: `toString(fromHex("ff"))` -> "255",
    `toHex("255")` -> "ff"
  - Negative numbers (decision A, user 2026-10-10 after comparing languages): **two's
    complement, C# style** - `toHex(-1)` -> "ffffffff", `toBinary(-1)` -> 32 ones,
    `toOctal(-1)` -> "37777777777"; and reading it back gives the negative number again:
    `fromHex("ffffffff")` -> -1. For bases 2, 8 and 16, reading accepts both a 32-bit
    pattern and a leading `-` ("-ff" -> -255); base 10 stays strictly signed (`isInt` /
    `toInt` unchanged). `toBase(n, base)` writes sign + digits ("-ff"), like Java's
    `Integer.toString(n, 16)`. The width pads with zeros: `toHex(-1, 4)` stays "ffffffff"
    (a minimum, never a cut)
  - Literals in source (decision C, yes): `0xFF`, `0b1010`, `0o17` as int literals, with `_`
    allowed between digits (`0b1111_0000`, `1_000_000`); up to 32 bits, read as the bit
    pattern like `fromHex` (`0xFFFFFFFF` is -1)
  - Bytes as hex (decision B, user: both now): `bytesToHex("Hi")` -> "4869" (the UTF-8
    bytes, lowercase), `hexToBytes("4869")` -> "Hi"; odd length, a wrong digit, or bytes
    that aren't valid UTF-8 text (ASCII in an ascii project) are run-time errors

  **18.3.6d-2 formatNumber(n, pattern)** - n is int, float or double; both pattern styles
  (user decision 2026-10-09), chosen per call:
  - **Excel/.NET style** (the pattern doesn't start with `%`): `0` = digit always shown,
    `#` = digit only if needed, `,` in the whole-number part = thousands groups, `.` =
    decimal point, `%` = multiply by 100 and show `%` (as in Excel); any other characters
    before or after are printed as they are (`"$#,##0.00"` -> "$1,234.50",
    `"0.0 kg"`). Rounds half away from zero on the decimal value shown (2.675 with "0.00"
    -> "2.68", as Excel does, despite binary floating point). A minus sign goes in front
  - **printf style** (starts with `%`): one number conversion - `d i` (whole numbers; a
    float is rounded), `f e g` (decimals), `x X o` (hex / octal of a whole number) - with
    flags `- + space 0 #`, width and precision; `%%` for a percent sign; text around it is
    kept after the conversion (`"%8.2f kr"` - text before a number is Excel style's job,
    since the style is chosen by the leading `%`). `%s`, `%n`, `%p`, `*` widths and a second conversion are
    rejected: Fusion checks the pattern itself and never hands it raw to C
  - A bad pattern is a compile error when the pattern is written in the source, and a
    run-time error when it's built while running
  - Separators fixed to `,` and `.` for now; locales (`1.234,50`), negative-number
    sections (`"0.00;(0.00)"`) and scientific notation in Excel style come later

- **18.3.6e Compare** - COMPLETE, detail archived: `equalsIgnoreCase(a, b)`, `compareIgnoreCase(a, b)` and
  `compareNatural(a, b)` - negative / 0 / positive like `fusion_str_cmp`; natural order
  compares digit runs as numbers ("file2" < "file10")
- **18.3.6f Masking - planning overview only** (user decision): a spec section on
  `mask(s, pattern)` for email, phone and custom formats ("a***@x.com", "***-***-1234",
  "(###) ###-####"), with open questions listed. No code

Out-of-range rules (decision 2): `left`, `right`, `truncate` and the pad functions are
"up to n" functions and clamp quietly (`left("ab", 5)` -> "ab"); `insert` / `remove` with
a position outside the string stop with a run-time error, like `substring`. A negative
count or width is always a run-time error.

Letters and case (decision 1): ASCII + Latin-1 letters (a-z plus Western European
accented letters such as e-acute, u-umlaut, n-tilde, sharp s), for isLetters, capitalize,
toTitle, the IgnoreCase functions - and `toUpper` / `toLower` are upgraded to match (today
they only change a-z). Full Unicode case tables are logged for later.

**Decisions (user, 2026-10-09):** 1. ASCII + Latin-1 letters; 2. "up to n" functions clamp
quietly; 3. optional arguments for built-ins; 4. formatNumber takes both Excel/.NET and
printf-style patterns.

Each part: tests (unit + run under the leak check), a `SYNTAX_REFERENCE.md` example,
spec + `FEATURES.md`, `python check.py`, commit and push.
- [x] 18.3.6f: masking design overview written into the spec (two jobs - shaping into a
      pattern and hiding part of a value; proposed API; PCI DSS first-6 / last-4 rule;
      9 open questions). Building it is postponed until the questions are decided
- [x] Masking decisions (user, 2026-10-10): keep the length (crypto handles secrets);
      optional mask character, default *; formatMask fills as far as it fits; placeholders
      # A ? and \; emails show the first character (configurable); no country / phone
      formats - the developer supplies the pattern (maskPhone dropped); core string library;
      named mask; no validation

---

#### 18.3.7 (archived 2026-10-10)

**18.3.7 - Type classes and method syntax (PLAN APPROVED 2026-10-10 - all four decisions as recommended: keep every form; all built-in types; 255.toHex(); same names)**
User request (2026-10-09): every string function reachable as `String.replace(s, a, b)`,
`name.replace(a, b)` and `"Claude".toUpper()`. Fusion has no classes yet, so these are
**built-in type classes** the compiler knows: no objects, no memory or speed cost -
`name.toUpper()` compiles to exactly the same C call as `toUpper(name)` does today.

- **How it works:** `x.f(args)` on a value of a built-in type becomes the built-in `f(x,
  args)`; `String.f(args)` becomes `f(args)`, checked to belong to that class. Chaining
  works: `name.trim().toUpper().padLeft(10)`. A method always means the built-in, even
  when the program has its own function `left` (it can't hide a method)
- **The classes** (decision 2) - each function goes where its first argument's type is:
  - `String` - everything taking text first: `s.toUpper()`, `s.indexOf("a")`, `s.len()`,
    `s.toInt()`, `s.toBytes()`, `s.formatMask(...)` later, ...
  - `Bytes` - `data.getInt(0)`, `data.slice(1, 3)`, `data.rawToHex()`, `data.setInt(0, 5)`
    (changes `data`, so it must be a variable, as now); statics `Bytes.newBytes(8)`,
    `Bytes.hexToRaw("ff")`
  - `Int` - `n.toHex()`, `n.toBinary(8)`, `n.toBytes()`, `n.toString()`,
    `n.formatNumber("#,##0")`; statics `Int.parseInt("ff", 16)`, `Int.fromHex("ff")`
  - `Char` - `c.charCode()`, `c.toString()`, `c.toBytes()`; static `Char.fromCharCode(65)`
  - `Float` / `Double` / `Byte` / `Bool` - `toString`, `formatNumber`, `toBytes` where they apply
  - Text-first functions are also on `String` statically: `String.toUpper(name)`
- **Numbers before a dot** (decision 3): `255.toHex()` - the lexer today reads `255.` as the
  float 255.0. Change: a `.` followed by a letter ends the number
- **Names** (decision 4): a method has the same name as its function (`data.rawToHex()`)
- **The plain functions** (decision 1): what happens to `toUpper(name)`
- **Reserved:** a struct can't be named `String`, `Bytes`, `Int`, `Char`, `Float`, `Double`,
  `Byte` or `Bool`
- **Unchanged:** `print`, `len`, `range` and `format` stay plain functions (`s.len()` also
  works); properties without brackets (`s.length`) wait for real classes
- **Out of scope:** methods on structs (`p.move(1, 2)`) - that is user-defined classes, after
  MVP; extension methods
- Tests, a `SYNTAX_REFERENCE.md` example, spec + EBNF, every existing example still compiling
- [x] Built as planned: the checker rewrites `x.f(a)` / `Class.f(a)` into the built-in call
      (a method uses the built-in symbol table snapshot, so user functions and variables
      can't hide it); the lexer ends a number at `.` + letter
- [x] Refinement: statics that make a value of their class are that class's only
      (`Char.fromCharCode`, not `Int.fromCharCode` or `65.fromCharCode()`); toBytes is both
- [x] Found on the way: gcc -Wformat-truncation in formatNumber, visible only when the
      function is really called - fixed, and a new test compiles the library examples at -O2

---

#### Masking built (archived 2026-10-10)

- [x] formatMask (# A ? and backslash; skips input that doesn't fit; literals appear once
      the next slot fills; stops when input runs out), digitsOnly, mask (keepStart, keepEnd,
      optional char; length kept), maskEmail (keep = 1, optional char; domain kept)
- [x] Implementation choices within the decisions: skipping non-fitting input and lazy
      literals - both make "fill as far as it fits" read naturally

---

#### 18.4.1 (archived 2026-10-10)

**18.4.1 - Names in the generated C** (COMPLETE, closes 15.8)
- [x] Functions and struct types: `fu_` prefix in C (main unchanged) - c_names.mangle_function_name
- [x] Locals / parameters renamed only when they'd break the C (C keywords, printf, pow, C
      type and macro names, `fusion_` / `fu_` / `__` prefixes) - a pass over each function's
      AST after semantic analysis, so messages keep the Fusion names; it also reaches
      `{name}` inside interpolated strings (StringExprPart is a plain dataclass)
- [x] Fields: only C keywords change (c_member_name)
- [x] ~80 exact-C test expectations updated mechanically (function / struct names)

---

#### 18.4.2 (archived 2026-10-10)

**18.4.2 - `import` and module folders** (COMPLETE)
- [x] Parser: `import` lines first (path, `.*`, `as`), dotted struct types (`money.Price`)
- [x] src/modules/loader.py: module = folder next to the main file; each loaded once
      (registered before its own imports, so cycles can't loop); module files may not have
      `main`; module names can't be type classes or contain `__`
- [x] Names rewritten before semantic analysis, scope-aware (a local `square` is left
      alone): own names -> `money.round`; `money.round` / `import M.Name` / `import M.*` /
      aliases -> the internal name; everything merged into one ProgramNode
- [x] Name rules done here (planned for 18.4.3): aliases, the same-module-name error,
      ambiguous `.*` names, an imported name also declared locally
- [x] Imports are per file (as Go / Java / Python) - a file uses only what it imports
- [x] C: `money.round` -> `fu_money__round`; codegen reports two Fusion names sharing a C name
- [x] Fixed on the way: a method call on an undefined receiver reported the error 3 times

---

#### 18.4.3 (archived 2026-10-11)

**18.4.3 - `public`** (COMPLETE)
- [x] `public` / `private` before a top-level struct or function (parser; FunctionDecl /
      StructDecl.is_public); private by default
- [x] Other modules see public names only - prefix use, `import M.Name`, dotted types; `.*`
      brings public names only; a module's own files see everything
- [x] A public function / struct can't use a private struct of its module (parameters,
      result, fields - also inside arrays and function types)
- [x] Existing module tests updated to mark the shared names public

---

#### 18.4 plan and 18.4.4 (archived 2026-10-11)

#### 18.4: `import` and Multi-File Projects
**Why fourth:** the single biggest unblocker - everything in the stdlib, every proposed
module, and every program larger than a few hundred lines needs it (and self-hosting:
the compiler is ~40 files). Placed after 18.1-18.3 because there needs to be something
worth importing (functions, structs, string utilities).

### 18.4 Detailed Plan (APPROVED 2026-10-10)

**Decisions (user, 2026-10-10):** 1. a module is a folder; 2. `public` keyword, private by
default; 3. one combined C file; 4. import cycles are fine - each module is loaded once
(one global list of loaded modules, so cycles can't loop); the error is two different
modules with the same name, resolved with an alias (`import lib.utils as libutils`).

**Starting point:** `import` and `public` / `private` are reserved keywords with no
meaning yet. The spec's "Module System" section already designs modules around classes
(one class per file, `module.fusion` with an `export` list, `import M`, `import M.Name`,
`import M.*`). Fusion has structs and functions, not classes, so the plan keeps that
shape and fills in what's undecided.

**The model (decision 1: the spec's directory modules, Go-style):**
```
shop/                         <- the project: the folder holding main.fusion
  main.fusion                 <- the program (has main)
  money/                      <- module "money" = every .fusion file in this folder
    module.fusion             <- optional: the module's description
    currency.fusion
    format.fusion
  geometry/shapes/            <- module "geometry.shapes" (folders nest; modules don't
    area.fusion                  contain each other - "geometry" is just a folder)
```
```fusion
import money                       // use with the prefix: money.Price, money.round(x)
import money.Price                 // one name, used without a prefix: Price
import money.*                     // every public name, without a prefix
import geometry.shapes             // used by the last part of its path: shapes.area(...)
import lib.utils as libutils       // an alias: libutils.trim(...)
```
- Files of one module see each other's names (public or not) with no import
- Module names are lowercase folder paths; a module can't be named after a type class
  (`String`, `Int`, ...) or a built-in function
- `import` lines go at the top of a file; the project root is the main file's folder

**Visibility (decision 2: `public` on declarations, private by default):**
```fusion
public struct Price
    int cents
public string function show(Price p) : "{p.cents}"
int function helper(int x) : x * 2          // private: only this module's files see it
```
(The spec's `export` list in `module.fusion` is replaced by this.)

**Name rules:**
- Two `import ...*` bringing the same name: an error only where the name is used,
  naming both modules ("ambiguous: money.round or maths.round - use the prefix")
- A program's own name wins over a `.*` import; `import money.Price` next to a local
  `Price` is an error
- Using a private name from another module: "round is private to module money"
- Struct types across modules: `money.Price p = money.Price(100)` (dotted type names)
- Only the program's main file may have `main`

**Compiling (decision 3: one combined C file for now):**
- All modules compile into one C file with one gcc call. Every user name is mangled in C:
  `money.round` -> `fu_money_round`, the main file's `round` -> `fu_round`. This also fixes
  **Task 15.8** (a user function named `free`, `exit`, `abs` or `fusion_x` clashing with C)
- One C file per module with headers (faster rebuilds of big projects) comes later; the
  mangled names already fit it
- Each module's **interface** - its public names and their types - is recorded and can be
  printed (`python main.py --interface money`): the groundwork for library signatures and
  capability checks (Task 19), cheap now and expensive to add later

**Imports load each module once (decision 4, user):** one global list of loaded modules -
however the imports criss-cross (`money` imports `tax` imports `money`), each module is
loaded and compiled exactly once, so cycles are allowed and can't loop. **Two different
modules with the same name** (`shop/utils` and `lib/utils`, both used as `utils.`) are an
error naming both paths - give one an alias: `import lib.utils as libutils`.

**Sub-parts** (each committed on its own):
- 18.4.1 Name mangling in C for every user name (closes 15.8) - no language change
- 18.4.2 `import` parsing; finding module folders; compiling every module into one C file;
  prefixed use (`money.round`), `import M.Name`, `import M.*`; dotted struct types
- 18.4.3 Visibility (`public`), the name rules above, `import ... as` aliases and the
  same-module-name error
- 18.4.4 Module interfaces (`--interface`), an example multi-file project in `examples/`
  (with its own folder - check.py and verify_examples learn to build it), docs (spec,
  EBNF, SYNTAX_REFERENCE)

**Out of scope:** the standard library itself (18.5), packages / versions / a package
manager, one C file per module, re-exporting another module's names, conditional imports.

**18.4.4 - Interfaces, example project, docs** (COMPLETE)
- [x] `fusion main.fusion --interface [module]` - public structs (fields) and functions
      (types, defaults) of every imported module; private names left out
- [x] src/modules: load_program_file / make_file_parser shared by main.py, check.py and
      tests/verify_examples.py, so single files and projects compile the same way
- [x] examples/shop (main + modules money and cart, money in two files); check.py
      (build, leak check, ascii, #list.csv, #run.bat) and verify_examples learned
      examples/<name>/main.fusion
- [x] Closes 16.7 (modules / import example)

---

#### 23.7 / 23.8 (archived 2026-10-11, user requests)

- [x] 23.7 Programs wait for a key at exit (atexit in fusion_init, so runtime errors too);
      `--headless` skips it; skipped when stdin or stdout isn't a console; main gets
      argc / argv; #run.bat passes --headless. Note for 18.5: CLI arguments must not show
      `--headless` to the program
- [x] 23.8 tools/windows/fusion-file-preview.reg (+ undo): PerceivedType=text for .fusion

---

#### 18.5.1 (archived 2026-10-11)

**18.5.1 - `List<T>`** (COMPLETE)
- [x] Parser: `List<T>` / `Map<K, V>` / `Dictionary<K, V>` types (nested too), `List<int>()`,
      declarations starting with `List<`; ListType / MapType / NewCollectionExpr nodes
- [x] Checker (collection_rules.py mixin): literals take the declared type (also in calls,
      returns, struct fields, comparisons); xs[i]; len; methods with argument checks;
      lambdas for sortBy / filter / map / reduce; `for x in` lists and arrays gives x the
      element type; other iterables are an error (the old silent 0..9 loop)
- [x] C (c_collections.py): per element type `fusion_list_K` + functions made on demand;
      types and prototypes before the structs (structs and lists can hold each other),
      bodies last; values via copy / free / set; xs[i] = v and grid[1][0] = v through
      element pointers; stable merge sort
- [x] for-each: managed elements copied per pass (the body may change the list); the loop
      variable is in an inner scope so break / continue free it (found by the leak check)
- [x] Map types parse but report "comes with 18.5.2"

---

#### 18.5.2 (archived 2026-10-11)

**18.5.2 - `Map<K, V>`** (COMPLETE)
- [x] Keys string / int / char; values any value type; `Dictionary` is the same type
- [x] Insertion-ordered open-addressing hash map per (K, V) in c_collections.py: keys[] /
      vals[] entries + slots[] index (entry + 1, 0 = empty); grows at half full; remove
      shifts entries and rebuilds the index
- [x] m[k] read (missing key = run-time error naming it), m[k] = v adds or replaces (only the
      final step adds - `m["a"][0] = 5` needs "a"), has / get(k, default) / remove / keys /
      values / len / clear, == in any order, for k in m (keys), map values in lists / maps /
      structs
- [x] m.get(k, d) lends the stored value (not "fresh") - storing it copies
- [x] Parser: any word after `.` (m.get - `get` is a reserved keyword)
- [x] for x in [literal array] fixed (a bare {...} wasn't valid C there)

---

#### 18.5.3 (archived 2026-10-11)

**18.5.3 - split / join / lines / words** (COMPLETE)
- [x] Built-ins with List<string> in their signatures; their C (c_collections.text_list_helpers)
      is made on demand after List<string>'s own functions
- [x] split keeps empty pieces ("" -> one empty piece, as Python), "" separator = characters;
      lines drops "\r" and doesn't add an empty last line; words never gives empty words
- [x] join both a built-in and a List<string> method (parts.join(", "))

---

#### 18.5.4 (archived 2026-10-11)

**18.5.4 - Program arguments, console input, exit** (COMPLETE)
- [x] Parser: `type... name` parameters (ParameterDecl.is_variadic, an unsized array);
      only main may use it for now
- [x] Entry point: main takes nothing or `string... args` - other parameters are now an
      error (they were silently ignored with a warning); validator tests rewritten
- [x] fusion_program_args: Windows reads GetCommandLineW / CommandLineToArgvW and converts
      to UTF-8 (argv's code page garbles accents); --headless and the program name left out;
      the strings live for the whole program (not tracked by the leak check)
- [x] readLine (any length, drops \r), isEndOfInput (peeks), exit(code) (skips the leak
      report, like a run-time error); console input switched to UTF-8 on Windows

---

#### 18.5.5 (archived 2026-10-11)

**18.5.5 - Files** (COMPLETE)
- [x] src/codegen/c_files.py: readText (valid UTF-8 required, BOM dropped), readBytes,
      writeText / appendText / writeBytes (byte for byte), fileExists (files, not folders),
      deleteFile; readLines made on demand with the List code
- [x] Windows: UTF-8 paths through _wfopen / GetFileAttributesW / _wremove (accented names)
- [x] Failures are run-time errors naming the file and strerror's reason

---

#### 18.5.6 (archived 2026-10-11)

**18.5.6 - Standard-library layers** (COMPLETE)
- [x] fusion.toml `[stdlib] layer = "std" | "alloc" | "core"` (StdlibConfig; unknown keys and
      values are errors); passed to the analyzer by main.py and check.py
- [x] Built-ins tagged (name_resolver.builtin_layer): core = range, len, charCode,
      fromCharCode, toByte; std = print, console input, files, exit; everything else alloc
- [x] Checks: built-in calls (methods too, they become built-in calls); in core, every value
      and declared type needing the heap (text, bytes, List, Map, arrays of them); main's
      arguments need std; each place reported once

---

#### Task 18 - complete (archived 2026-10-11)

**18.5.7 - the word counter** (COMPLETE): examples/wordcount (modules text and counting; reads a file given as an argument, or writes / reads / deletes a sample); expected output in tests/verify_examples.py. Task 18 closed; 10.2 met.

## TASK 18: Core Language Foundation ("a simple working language first")

**Goal:** Build the small set of core features every other planned feature depends on, so
Fusion can write real (non-toy) programs before any of the larger future features begin.
**Status:** In Progress - 18.1, 18.2, 18.3.1 complete (detail archived) (user agreed with the direction,
2026-10-07: "the first goal is to get a simple working language first"). Each sub-task still
needs its own detailed plan approved before implementation, per Rule 1.
**Priority:** HIGH - nearly every open task is blocked on something in this list (see "Why
this task exists")
**Blocked By:** Nothing
**Estimated Effort:** TBD - each sub-task gets its own plan; 18.4 (import) is the largest
**Source:** Claude review of the project (2026-10-07) - see `FutureFeaturesCaution.md` for
the full reasoning. Overlaps heavily with Task 10.2 (self-hosting prerequisites: file I/O,
collections, string helpers, CLI args) - this task effectively becomes that prerequisite
work, done for its own sake rather than only in service of self-hosting.

### Why this task exists

The documented vision (FutureFeatures.md) is far larger than the implemented core, and the
same few missing core features block almost everything else: the Currency Module, Crypto,
Regex, HIDL, the whole stdlib, the Symbol-ID system, most of Task 16's examples, and
self-hosting all need `import`; Currency's runtime representation, HIDL register maps, and
classes all need structs; self-hosting needs strings, file I/O, and collections. Building
this foundation unblocks roughly 80% of the open task list in one stretch.

### Sub-tasks (each needs its own approved plan before implementation)

Ordered by dependency - each builds on the ones before it.

#### 18.3: Proper Strings
**Why third:** today strings are only C string literals passed around as `char*` - there is
no concatenation, length, comparison, substring, or number conversion anywhere in codegen.
Nearly every real program needs these, and a self-hosted lexer is built entirely on them.
- [x] **Latent bug - string `==` compiles to C pointer comparison** (verified 2026-10-07) -
      FIXED in 18.3.1 (`fusion_str_eq`):
      `x == y` on two strings emits `(x == y)` in C, comparing addresses, not contents. It
      returns the right answer today only by accident - GCC deduplicates identical string
      literals - and will silently return false for equal strings as soon as any string is
      built at runtime. Same bug class as Task 12.6 (semantic analysis accepts something
      whose generated C is wrong). Fix early, before runtime-created strings exist
- [x] **Bug - `%` in a printed string is treated as a printf format code** - FIXED
      (2026-10-07, user-approved small fix): `print("Progress: 100% done")` printed
      `Progress: 100 1134633984one`, because string text was placed directly into `printf`'s
      format string, so `% d` read garbage from the stack (CWE-134 - `%n` could even write to
      memory). Now `escape_printf_text` in `c_runtime.py` doubles `%` in literal text on both
      the plain-print and interpolation paths, leaving codegen's own specifiers untouched.
      4 tests in `tests/test_source_security.py` (incl. end-to-end with `%d %s %n` in text)
- [ ] Concatenation, length, comparison (`==`/`!=`/ordering by content), indexing/substring,
      conversion to/from numbers
- [ ] **Equality operator family** (user request and decisions, 2026-10-07) - for strings
      first, then every other type (numbers, arrays, structs, later classes/references).
      **Decided:**
      - `=` is **assignment** as a statement (`xx = 2`), and **comparison inside an `if`
        condition** (`if xx = 2` or `if (xx = 2)`) - the compiler treats it as a compare
        there, never an assignment. Side benefit: C's classic `if (x = 5)` bug becomes
        impossible, because assignment can't happen inside a condition at all
      - `==` is **value comparison everywhere**: `xx == 2` is true if `xx` holds the number
        2, and `xx == "2"` is also true, because the value is the same
      - `===` is **strict comparison** - same type *and* same value: `xx === "2"` is false
        when `xx` is a number and `"2"` is text
      **Still open (decide when 18.3 is planned):**
      - Does `if xx = 2` compare like `==` (value) or `===` (strict)? Value seems most
        natural (VB-style readability) - confirm
      - Negation pairing: with `=` now a comparison, the original list reads as three
        pairs - `=`<->`!=`, `==`<->`!==`, `===`<->`!===` - confirm
      - Does the `=`-compares rule also apply in `else if` / `while` conditions? Consistency
        suggests yes
      - **Caution - define a small, explicit cross-type table for `==`:** JavaScript's loose
        `==` is a notorious bug source because its coercion rules are huge and surprising
        (`0 == ""` and `"0" == false` are both true). Recommend Fusion's `==` coerce only a
        few well-defined pairs (number <-> numeric text, char <-> one-character string) and
        never coerce "truthiness" (no bool <-> number/string)
      - Note: `'2'` (single quotes) is a **char** literal in Fusion, `"2"` is a string - the
        cross-type table must say whether char, string, and number all participate
      - An **identity** operator (the very same object in memory) has no symbol yet - needed
        once references and `Shared<T>` exist
      - Every operator must be defined per type and never fall through to C's raw `==` -
        that fall-through is exactly the pointer-comparison bug above
      - Security note: comparing secrets (passwords, tokens) needs constant-time comparison
        to avoid timing attacks - a Crypto concern (Task 17.5), but the operator design
        shouldn't rule it out
- [ ] Decide string memory ownership - concatenation creates new strings, so who frees
      them? This is the first place the memory model (Task 12.7) becomes practical, and
      it's the foundation Task 17 (mutable/fixed strings, pooling) builds on
- [ ] **Struct string fields become growable heap buffers** (from 18.2, user decision
      2026-10-08): owned by the struct, copied in full on struct copy, freed with the struct,
      `[structs] string_max_length` cut-off checked at runtime, `string_warn_length` stays a
      compile-time guideline
- [ ] Example program per Rule 4 / Task 16

### 18.3 Detailed Plan (APPROVED 2026-10-09 - all five parts)

**Today:** a `string` is a C `char*` pointing at text written in the source. Nothing can build,
change or free a string while the program runs; `==` compares addresses (the latent bug
above); interpolated strings only work inside `print` (Task 15.10); struct string fields are
fixed text (user accepted for 18.2, "eventually we will work on the strings").

**The core decision - who frees a string?** Building strings at run time means memory that
must be released. Recommended (decision 1 below): **strings are values, like structs** -
each string variable, field and array element owns its own text, copying makes an
independent copy, and the compiler frees it automatically when its owner goes away. No
garbage collector and no reference counts: the "stack / value types" row of
`FutureFeaturesCaution.md`'s strategy guide, and a core that works without GC (the D lesson).
Same model as C++ `std::string` and Rust `String`.

Split into five parts, each shippable and committed on its own (same pattern as 18.1/18.2).
Each adds tests, an example program (Rule 4), and spec/EBNF/CLAUDE.md updates.

**18.3.2 - String operations** - COMPLETE, detail archived (`task/taskSummaryArchive.md`)

**18.3.2b - Unicode by default** - COMPLETE, detail archived

**18.3.3 - Interpolated strings as values** - COMPLETE, detail archived

**18.3.4 - Struct string fields become growable** - COMPLETE, detail archived

**18.3.4b - One length limit for every string** - COMPLETE, detail archived

**18.3.5 - The equality operator family** - COMPLETE, detail archived

**18.3.6 - Versatile string functions** - COMPLETE, detail archived

**18.3.8 - Raw bytes** - COMPLETE, detail archived

**18.3.7 - Type classes and method syntax** - COMPLETE, detail archived

**Out of scope (logged for later):** in-place editing (`s[0] = 'X'`) and mutable vs fixed
strings (Task 17 - 18.3 strings are replaced, never edited in place, which keeps the
ownership rules simple); string pooling (Task 17); Unicode-aware functions; full expressions
inside `{...}` (`{a + b}`); an identity operator (needs references, `Shared<T>`); constant-time
comparison for secrets (Task 17.5); bounds checking for arrays (its own item).

**Decisions (user, 2026-10-09 - all four chose the recommended option):** 1. strings are
values with automatic cleanup; 2. invalid conversions stop with a clear run-time error (plus
`isInt`/`isFloat`); 3. `len`/`s[i]` count bytes for now; 4. the 18.3.5 equality
recommendations are accepted as written. The options that were offered:
1. **Who frees strings:** values with automatic cleanup (recommended) / reference-counted
   shared strings / never free during the run (simplest, but memory only grows - unusable
   for long-running programs)
2. **Invalid conversions** (`toInt("12x")`): stop with a clear run-time error, with
   `isInt`/`isFloat` to check first (recommended) / quietly return 0 / a fallback argument
   (`toInt(s, 0)`)
3. **What `len(s)` and `s[i]` count:** bytes for now (recommended - simple and fast; correct
   for ASCII, Unicode-aware functions later) / Unicode characters now (slower `s[i]`, more
   work in 18.3.2)
4. **Equality (18.3.5):** accept the recommendations above / decide them when 18.3.5 starts

**Success criteria:** strings can be built, joined, sliced, converted and compared by
content; `string s = "x is {x}"` works anywhere; a struct holds a 10,000-character string
built at run time; every string test runs leak-free under the counting allocator (nothing
freed twice, nothing left over); generated C compiles cleanly with `gcc -Wall -Wextra`; full
suite green; 11/11 examples.

#### 18.4: `import` and Multi-File Projects - COMPLETE, detail archived

#### 18.5: Minimal Standard Library (IO and Collections)
**Why last:** needs everything above - it's the first real importable module (18.4), built
from functions (18.1), structs (18.2), and strings (18.3). Satisfies Task 10.2's
self-hosting prerequisites (file I/O, collections, string helpers, CLI args).

### 18.5 Detailed Plan (APPROVED 2026-10-11)

**Decisions (user, 2026-10-11):** 1. the map is `Map<K, V>` ("easier to type"), with
`Dictionary` an alias - the same type; 2. a copy of a list is independent (like every
Fusion value); 3. program arguments: `void function main(string... args)` - main takes
nothing or `string... args` (`List<string> args` "seems a bit too wordy"); 4. layers
enforced with `[stdlib] layer`. Standing preference: as little typing as possible, unless
really needed.

**Starting point:** fixed-size arrays only; no generics; the spec already sketches
`List<int>`, `Dictionary<string, int>`, `numbers.add(1)`, `ages["Alice"] = 30`,
`filter` / `reduce` with lambdas, and `main(string... args)`.

**Collections (decisions 1-3):** built-in generic types the compiler knows - like `bytes`,
no user-written generics yet (those come with classes). In C each element type gets its own
small set of helpers, made only when used (as returned arrays already do), so there is no
boxing and no speed cost.
```fusion
List<int> numbers = [3, 1, 2]           // or List<int>() for an empty one
numbers.add(4)
numbers[0] = 10                          // bounds-checked
numbers.sort()
for n in numbers                         // loops over the elements
    print("{n}")
List<int> big = numbers.filter((int x) : x > 2)
int total = numbers.reduce(0, (int sum, int x) : sum + x)

Map<string, int> ages = Map<string, int>()     // Dictionary<string, int> is the same type
ages["Alice"] = 30
if ages.has("Bob")
    print("{@1}", ages["Bob"])          // a missing key is a run-time error; ages.get("Bob", 0)
for name in ages.keys()                  // insertion order
    print(name)
```
- List: `add`, `insert`, `removeAt`, `remove`, `clear`, `contains`, `indexOf`, `len`,
  `sort` (numbers, text), `sortBy(compare)`, `filter`, `map`, `reduce`, `slice`, `==`;
  elements of any type (numbers, text, structs, bytes, lists)
- Map (alias Dictionary): keys `string`, `int` or `char`; `d[k]`, `d[k] = v`, `has`, `get(k, default)`,
  `remove`, `keys()`, `values()`, `len`; remembers insertion order (as Python, C# do)
- Like every Fusion value (decision 3): a copy is independent, it's freed automatically,
  works in struct fields - functions borrow it, moves avoid copies of new values

**Console and program arguments (decision 4):**
- `readLine()` -> the next line of input without its newline; `isEndOfInput()` to check
- Program arguments: `void function main(string... args)` - `args` is an array of strings
  of any length (`len(args)`, `args[0]`); main may also take nothing; `--headless` is never
  in it. (`string...` is only for main for now - variadic functions in general come later.)
  `exit(code)` ends the program with an exit code

**Files** (errors are run-time errors until error handling, Task 21, makes them catchable;
check first with `fileExists`):
- `readText(path)`, `readLines(path)` -> `List<string>`, `writeText(path, s)`,
  `appendText(path, s)`, `readBytes(path)` -> `bytes`, `writeBytes(path, b)`,
  `fileExists(path)`, `deleteFile(path)`; text is UTF-8 (invalid text is an error - use
  readBytes for binary files)

**Text helpers that need lists:** `split(s, sep)`, `join(list, sep)`, `lines(s)`,
`words(s)` (and as methods: `s.split(",")`).

**Layers (decision 5 - "layer the stdlib from day one", the D lesson):**
- **core** - no heap: numbers, chars, bool, fixed arrays, comparisons, bases
- **alloc** - adds memory: strings, bytes, List, Dictionary, text helpers
- **std** - adds the operating system: console input, files, arguments, exit
- Every built-in is tagged with its layer; `fusion.toml` `[stdlib] layer = "std"` (default)
  / "alloc" / "core" - using something above the project's layer is a compile error
  ("readText needs layer std; this project is alloc"). For embedded devices and the future
  capability checks (Task 19)

**Sub-parts** (each committed on its own):
- 18.5.1 `List<T>` - type syntax `List<int>`, literals, methods, indexing, `for ... in`, values
- 18.5.2 `Map<K, V>` (alias `Dictionary`)
- 18.5.3 Text helpers needing lists (split, join, lines, words)
- 18.5.4 Console input, program arguments, exit
- 18.5.5 Files
- 18.5.6 Layers (`[stdlib] layer`)
- 18.5.7 The word-counter example (the 18.x success criteria) + docs

**Out of scope:** user-written generics (with classes), Set / Queue / Stack / LinkedList
(after MVP, or quickly once List exists), directories and paths (list a folder, make
folders), networking, dates and times, random numbers, threads.

**Success Criteria:**
- A non-trivial multi-file Fusion program (e.g. a word counter that reads a file, builds a
  list/map of words, and prints sorted counts) compiles and runs correctly
- Default parameters and string equality both behave correctly (the two verified gaps)
- Full test suite stays green; every sub-task ships with tests and an example program

**Deliverables:**
- Functions with full parameter support, structs, a real string type, `import`/multi-file
  compilation, and a minimal layered stdlib (IO + collections)
- One example program per sub-task

---

## Working Notes

### Session 29 (2026-10-08 - New PC Setup, Task 18.2 Plan, 18.2.1 Core Structs)

- **New machine (via Dropbox):** Python 3.13.1 present; installed requirements.txt and GCC
  16.2.0 (WinLibs MinGW-w64 UCRT, via winget). Baseline confirmed: 1234 passed, 8 skipped;
  9/9 examples. Note: on this Dropbox copy git can't append to `.git/logs/HEAD` ("Invalid
  argument" - git suggests `git config windows.appendAtomically false`)
- **18.2 plan written and approved** after three rounds of user decisions: nested structs
  supported with `[structs]` depth limits (warn 3, max 3); positional **and** named
  construction, with named arguments built now for function calls too (18.2.2); string
  fields mutable, not pooled, never cut below `string_max_length` (default 4096, or "max
  memory" = unsafe/no limit), `string_warn_length` (64) a guideline only. User accepted that
  growable heap string fields wait for 18.3 ("for now the string fixed length is ok")
- **18.2.1 COMPLETE** - see the 18.2 Detailed Plan for the full checklist and notes. Committed
  (`88d0ef5`) and pushed; `main` now tracks `origin/main`. Set `windows.appendAtomically
  false` (repo-local) so git can write its logs in the Dropbox folder - safe because only one
  PC uses the folder at a time
- **18.2.2 COMPLETE** - named arguments for function calls and struct construction; logged
  Task 15.11 (`{@1}` positional interpolation never worked)
- **18.2.2b COMPLETE** (added at the user's request, plan approved): `{@N}` placeholders in
  print (closes 15.11, fixes `print("{@1}")` printing "1") and left-to-right argument order
  for every call. Logged Task 15.12 (operator operand order)
- Pushed 18.2.2 and 18.2.2b to GitHub
- **18.2.3 COMPLETE** - nesting with the `[structs]` depth limits; fixed NULL string arrays
- **18.2.4 COMPLETE (2026-10-09)** - arrays as function return values; **Task 18.2 done**
- **18.3 plan approved (2026-10-09)** - all four decisions took the recommended option
  (values + automatic cleanup; bad conversions stop with an error; bytes; equality
  recommendations accepted). User decided error handling: Go-style error returns *and*
  try/catch, both on by default, both switchable in the config - logged as **Task 21**,
  scheduled right after 18.3
- **18.3.1 COMPLETE** - strings are values with automatic cleanup; leak check on every test
- **Next Action:** implement **18.3.2 (string operations)** per the approved plan.

---

### Session 30 (2026-10-09 - 18.2.4, 18.3 plan, 18.3.1 strings, Task 22 tracking restructure)
- Done: 18.2.4 (array returns, completes 18.2), 18.3 plan approved, 18.3.1 (string values +
  automatic cleanup + leak check), Task 21 recorded (error handling decisions), Task 22
  (FEATURES.md, SYNTAX_REFERENCE.md, CLAUDE.md slimmed 629 -> ~120 lines, this file
  2,738 -> ~200 lines, `task/taskBacklog.md`, `task/automation.md`, `check.py`)
- User notes: string pool, GC and string methods stay planned as advanced features (after
  MVP); keep `task/automation.md` updated with repeated commands
- Not pushed yet: 18.2.3, 18.2.4, 18.3.1, 22 (ask before pushing)
- 18.3.2 COMPLETE (string operations).
- 18.3.2b COMPLETE (Unicode by default).
- 18.3.3 COMPLETE (interpolated strings as values, format).
- 18.3.4 COMPLETE (string_max_length at run time).
- 18.3.4b COMPLETE (no length limit by default; exceeding a project limit is an error).
- 18.3.5 COMPLETE (equality operator family; Task 18.3 core done).
- 18.3.5b COMPLETE (a bool prints as true / false).
- 18.3.6 plan approved (all four decisions; formatNumber takes both pattern styles).
- 18.3.6a COMPLETE (optional built-in arguments, inspect / search / extract).
- 18.3.6b COMPLETE (change functions; toUpper / toLower cover Latin-1).
- 18.3.6c COMPLETE (padding & alignment).
- 18.3.6c revised: truncate adds nothing (user decision).
- 18.3.6d plan approved (two's complement C# style; bytes as hex now; literals with _).
- 18.3.6d-1 COMPLETE (number bases, bytes as hex, 0x / 0b / 0o literals).
- 18.3.8 COMPLETE (raw bytes: byte / bytes, added at the user's request).
- 18.3.6d-2 COMPLETE (formatNumber, both pattern styles).
- 18.3.6e COMPLETE (compare functions).
- 18.3.6f COMPLETE (masking design overview in the spec, 9 open questions); 18.3.6 done.
- Masking: all 9 design questions decided (ready to build, listed in FEATURES).
- 18.3.7 COMPLETE (built-in type classes and method syntax) - Task 18.3 complete.
- Masking BUILT (formatMask, digitsOnly, mask, maskEmail).
- 18.4 plan approved (folder modules; public; one combined C file; each module loaded once,
  same-name modules need an alias).
- 18.4.1 COMPLETE (C names: fu_ prefix; closes 15.8).
- 18.4.2 COMPLETE (import, module folders, aliases, name rules; each module loaded once).
- 18.4.3 COMPLETE (public visibility).
- 18.4.4 COMPLETE (interfaces, examples/shop, tools build projects) - Task 18.4 complete.
- Task 24 added (editor support, after self-hosting); 23.7 / 23.8 (wait at exit, --headless,
  .fusion preview on Windows).
- 18.5 plan approved (Map + Dictionary alias; lists are values; main(string... args); layers).
- 18.5.1 COMPLETE (List<T>).
- 18.5.2 COMPLETE (Map<K, V>, alias Dictionary).
- 18.5.3 COMPLETE (split / join / lines / words).
- 18.5.4 COMPLETE (program arguments, readLine / isEndOfInput, exit).
- 18.5.5 COMPLETE (files).
- 18.5.6 COMPLETE (core / alloc / std layers).

---

#### Task 18 - FEATURES.md detail (archived 2026-10-11)

The status lines of every Task 18 part, verbatim, as they stood in FEATURES.md:

```text
#### 18 Core language foundation ("a simple working language first") [DONE]
	[DONE] 18.1 Functions with full parameter types
		[DONE] 18.1.1 Default parameter values
		[DONE] 18.1.2 Arrays as function parameters (by reference)
		[DONE] 18.1.3 Lambdas v1 and function types (no closures)
	[DONE] 18.2 Structs (fields only, value types)
		[DONE] 18.2.1 Core structs + [structs] settings
		[DONE] 18.2.2 Named arguments (calls and constructors)
		[DONE] 18.2.2b `{@N}` placeholders, left-to-right argument order
		[DONE] 18.2.3 Nested structs, array fields, arrays of structs, depth limits
		[DONE] 18.2.4 Arrays as function return values
	[DONE] 18.3 Proper strings
		[DONE] 18.3.1 String values and automatic cleanup, compare by content, leak check
		[DONE] 18.3.2 String operations: `+`, `len`, `s[i]`, substring/contains/indexOf/..., conversions
		[DONE] 18.3.2b Unicode by default: `[strings] encoding = "utf-8"` (ascii | utf-8 | utf-16 | utf-32);
			len counts characters, lenb counts bytes; s[i]/substring by character; char holds any
			Unicode character; fast path for ASCII text; isAscii, asciiOnly, charCode, fromCharCode, byteAt
		[DONE] 18.3.3 Interpolated strings as values anywhere, `format(...)`
		[DONE] 18.3.4 Struct string fields growable, string_max_length at run time
		[DONE] 18.3.4b No string length limit by default; `[strings] max_length` (a number) for
			memory-constrained devices - exceeding it is always an error, never a cut; replaces
			[structs] string_max_length
		[DONE] 18.3.5 Equality operator family (`=` in conditions, `==`, `===`, `!==`, struct/array equality)
		[DONE] 18.3.5b A bool prints as `true` / `false` (print, `{...}`, `format`); still 1 / 0 as a value
		[DONE] 18.3.6 Versatile string functions
			[DONE] 18.3.6a Optional arguments for built-ins; a program's own function/struct may reuse a
				library built-in's name
			[DONE] Inspect: isEmpty, isBlank, isDigits, isLetters (ASCII + Latin-1), countOf
			[DONE] Search: lastIndexOf, indexOf(s, part, from), containsAny
			[DONE] Extract: left, right (clamp; negative count = run-time error)
			[DONE] 18.3.6b Change: replace, replaceFirst, insert, remove, repeat, reverse, trimStart,
				trimEnd, capitalize, toTitle; toUpper / toLower now cover Latin-1 too
			[DONE] 18.3.6c Padding & alignment: padLeft, padRight, center (optional fill char),
				truncate (the first n characters only - adds nothing, user decision 2026-10-10)
			[DONE] 18.3.6f Masking - planning overview (spec "Masking - design overview only"): shaping
				text into a pattern (formatMask) and hiding part of a value (mask, maskEmail, maskPhone),
				with 9 open questions; building it is listed under Later
			[DONE] 18.3.6d-1 Number bases: toHex / toBinary / toOctal / toBase (from an int or numeric
				text, optional width; negatives in two's complement, C# style), fromHex / fromBinary /
				fromOctal / parseInt(s, base), isInt(s, base), bytesToHex / hexToBytes; literals 0xFF,
				0b1010, 0o17 and 1_000_000
			[DONE] 18.3.6d-2 Number formatting: formatNumber(1234.5, "#,##0.00") or printf style "%.2f" -
				patterns checked by Fusion (compile time when written in the source)
			[DONE] 18.3.6e Compare: equalsIgnoreCase, compareIgnoreCase, compareNatural ("file2" before
				"file10", optional ignoreCase) - -1 / 0 / 1, Latin-1 case rules
		[DONE] 18.3.8 Raw bytes: `byte` (unsigned 0-255) and `bytes` (growable, edited in place);
			strings, chars and ints to bytes and back (toBytes, toString, getInt / setInt, 16-bit
			versions; little-endian, bigEndian option), hexToRaw / rawToHex, slice, indexOf; prints
			as plain hex - for raw hex work and self-hosting; file read / write stays in 18.5
		[DONE] 18.3.7 Built-in type classes and method syntax - every built-in function three ways:
			`toUpper(name)`, `name.toUpper()` / `"Claude".toUpper()` / `255.toHex()` (chainable), and
			`String.toUpper(name)`; classes String, Bytes, Int, Char, Float, Double, Byte, Bool
	[DONE] 18.4 `import` and multi-file projects (plan approved 2026-10-10: folder modules, `public`,
		one combined C file, each module loaded once, same-name modules need an alias)
		[DONE] 18.4.1 C names: functions and structs get `fu_` in C; clashing locals too (closes 15.8)
		[DONE] 18.4.2 `import`, module folders, prefixed use, `import M.Name`, `import M.*`, dotted
			types, `as` aliases, the same-module-name error, each module loaded once
		[DONE] 18.4.3 `public` visibility (private by default; `private` may be written); a public
			declaration can't expose a private struct
		[DONE] 18.4.4 Module interfaces (`--interface`), the multi-file example project examples/shop,
			check.py / verify_examples build projects, docs
	[DONE] 18.5 Minimal standard library (IO, collections, CLI args), layered core/alloc/std (plan approved
		2026-10-11: Map with Dictionary alias; lists are values; main(string... args); layers enforced)
		[DONE] 18.5.1 `List<T>`: literals, add / insert / removeAt / remove / clear / contains / indexOf /
			slice / sort / sortBy / filter / map / reduce, xs[i], ==, `for x in` lists and arrays (the
			old silent 0..9 loop for other iterables is now an error)
		[DONE] 18.5.2 `Map<K, V>` (alias `Dictionary`): keys string / int / char, insertion order, m[k],
			has / get(k, default) / remove / keys / values / len / clear, == in any order, for k in m
		[DONE] 18.5.3 Text helpers needing lists: split(s, ","), join(list, ", ") / parts.join(", "),
			lines(s), words(s)
		[DONE] 18.5.4 Program arguments (`main(string... args)`, UTF-8 on Windows, no --headless),
			readLine / isEndOfInput, exit(code)
		[DONE] 18.5.5 Files: readText / readLines / writeText / appendText / readBytes / writeBytes /
			fileExists / deleteFile - byte for byte, UTF-8 paths on Windows
		[DONE] 18.5.6 Layers: `[stdlib] layer = "core" | "alloc" | "std"` - every built-in tagged; using
			one above the project's layer (or, in core, any heap type) is a compile error
		[DONE] 18.5.7 The word-counter example (examples/wordcount: modules, files, List, Map, sortBy) + docs
```

---

#### Task 22.8-22.11 - check.py tools (COMPLETE 2026-10-11)

- **22.8 `python check.py --fix-ascii`** - turn non-ASCII characters into `\uXXXX` escapes in
  the files the ascii check covers. Safe by construction: a file is rewritten only if its
  meaning is unchanged - .py: `ast.dump` before == after (comments are not in the AST,
  string constants decode to the same text); .fusion: the lexer's token list before ==
  after. Anything else (a raw string, an identifier, a character above U+FFFF in Fusion,
  which only has 4-digit `\u`) is reported with file:line for a manual fix
- **22.9 `python check.py --ship "message"`** - runs every check; only if all pass: `git add
  -A`, commit with the message + the attribution line, `git push`. Prints what it did
- **22.10 `python check.py --example NAME`** - build one example (a file or a project
  folder), run it headless with no input, compare with its expected output in
  tests/verify_examples.py (or just print the output if it has none)
- **22.11 `tools/patch.py`** - apply a list of (file, old, new) edits from a small Python
  file; each `old` must occur exactly once or nothing is written

---

#### FEATURES.md task list before the renumbering (archived 2026-10-11)

Open tasks were renumbered from 25 and grouped into phases (map: FEATURES.md "Old task numbers"). The list as it stood, verbatim:

```text
## Tasks

#### 01-04 MVP compiler: lexer, parser, semantic analysis, C codegen [DONE]

#### 05 Cleanup & organization [DONE]
#### 06 Verification & bug fixes (incl. FizzBuzz) [DONE]
#### 07 Git & GitHub [DONE]
#### 08 const keyword [DONE]
#### 09 Fixed-size arrays v1 [DONE]

#### 10 Self-hosting - compiler rewritten in Fusion [ ]
	[DONE] 10.1 Prerequisites analysis & planning
	[DONE] 10.2 Missing language features (file I/O, collections, string helpers, CLI args) - by Task 18
	[ ] 10.3-10.12 Port lexer, parser, semantic, codegen, main; bootstrap twice; verify; optimize; docs

#### 11 LLVM backend [ ]
	[DONE] 11.1 Research & design
	[POSTPONED to 15.4] 11.2-11.13 Environment, IR generator, types, functions, codegen, strings, stdlib, optimization, tests, docs (order vs Task 10 undecided)

#### 12 Compiler architecture hardening (typed AST, codegen split, block scoping, memory-model ADR, config) [DONE]

#### 13 HIDL - hardware interface definition language [ ]
	[ ] 13.1 Grammar & format decision
	[ ] 13.2 Scope v1 vs. future layers
	[ ] 13.3 Memory model reconciliation
	[ ] 13.4 HIDL parser
	[ ] 13.5 Fusion code generation from HIDL
	[ ] 13.6 Compile-time hardware safety checks
	[ ] 13.7 Multi-language code generation (stretch)
	[ ] 13.8 Simulator & tooling (stretch)
	[ ] 13.9 Docs & examples

#### 14 Nullable arrays & safe navigation (`?.`, `?[`, `.length`) [ ]
	[ ] 14.1 Nullability model decision
	[ ] 14.2 Compile-time null-flow analysis
	[ ] 14.3 `.` / `?.` / `?[` parser support (the `.` part exists since 18.2.1)
	[ ] 14.4 Runtime null-check codegen
	[ ] 14.5 Beyond arrays (stretch)
	[ ] 14.6 Docs & examples

#### 15 Deferred decisions & known gaps (each item has its own trigger) [ ]
	[ ] 15.1 IR layer decision (trigger: Task 11 starts)
	[ ] 15.2 Stdlib runtime lowering decision (trigger: first real import module)
	[DONE] 15.3 LambdaExpr scope bug (18.1.3)
	[ ] 15.4 Task 10 vs 11 ordering (trigger: before either starts)
	[ ] 15.5 Memory model implementation (Unique/Shared/Weak, GC) not tracked yet - needs scoping
	[ ] 15.6 fusion.toml [safety]/[backend] not enforced (trigger: strict mode or 2nd backend)
	[DONE] 15.7 Lexer warnings surfaced (19.6.4)
	[DONE] 15.8 Name collisions in C: `fusion_` prefix, and functions named like C library ones (`rename`, `free`, `exit`, `abs`) - fixed by 18.4.1
	[DONE] 15.9 Printing an array crashed the compiler (18.2.1)
	[DONE] 15.10 Interpolated strings only worked inside print - real values since 18.3.3
	[DONE] 15.11 `{@N}` positional placeholders (18.2.2b)
	[ ] 15.12 Operator operands evaluated in C's order (`next(c) - next(c)`); call arguments are left-to-right already

#### 16 Example program coverage [ ]
	[DONE] 16.1 Control flow / loops example - examples/control_flow (else if, while, nested loops,
		break / continue, early return, arrays, lists, maps)
	[POSTPONED - needs classes, no task yet] 16.2 Classes, interfaces & enums example (structs: done in structs_demo)
	[POSTPONED - needs generics, no task yet] 16.3 Generics example
	[POSTPONED - needs threading, no task yet] 16.4 Multithreading / async example
	[POSTPONED to 21] 16.5 Error handling (try/catch) example
	[POSTPONED to 15.5] 16.6 Memory model (Unique/Shared/Weak) example
	[DONE] 16.7 Modules / import example - examples/shop (18.4.4)

#### 17 Mutable vs. fixed strings, templated strings, string pooling [ ]
	[ ] 17.1 Mutable string literal syntax (in-place editing, `s[0] = 'X'`)
	[ ] 17.2 Fixed (immutable) string type
	[ ] 17.3 Templated fixed strings
	[ ] 17.4 String pooling as a project setting (`[structs] string_storage = "pooled"` waits for this)
	[POSTPONED - needs fusionlib.Crypto] 17.5 Secure string storage, constant-time comparison

#### 18 Core language foundation ("a simple working language first") [DONE]
	(every part's detail: task/taskSummaryArchive.md, "Task 18 - FEATURES.md detail")
	[DONE] 18.1 Functions: default values, array parameters, lambdas v1 and function types
	[DONE] 18.2 Structs: fields, named arguments, nesting, arrays of structs, arrays as return values
	[DONE] 18.3 Proper strings: values with cleanup, Unicode, interpolation, equality, the string
		library, raw bytes, type classes and method syntax
	[DONE] 18.4 `import` and multi-file projects: modules, `public`, aliases, `--interface`
	[DONE] 18.5 Minimal standard library: List, Map, text helpers, program arguments, console input,
		files, layers core / alloc / std, the word-counter example

#### 19 Library trust, isolation & security [ ]
	[POSTPONED to 18.4] 19.1 Compiler-verified capability signatures
	[POSTPONED to 18.4] 19.2 Project restrictions (pragma Restrictions-style)
	[POSTPONED to 18.4] 19.3 Closed, compiled, licensed libraries
	[POSTPONED to 18.4] 19.4 Sandboxing and resource budgets
	[POSTPONED to 18.4] 19.5 Supply-chain security
	[DONE] 19.6 Source-level attack defenses (Trojan Source, homoglyphs, ASCII identifiers)
	[POSTPONED - needs fusionlib.AI] 19.7 AI module input guard

#### 20 Config file in any format: fusion.toml / .yaml / .json / .ini [ ]
	[ ] 20.1 One loader per format, one shared schema
	[ ] 20.2 Discovery and ambiguity (two config files = error)
	[ ] 20.3 Tests
	[ ] 20.4 Docs

#### 21 Error handling: Go-style error returns + try/catch, both on by default, switchable in config [ ]
	[POSTPONED to 18.3] 21.1 Detailed plan (needs working strings for error messages)

#### 23 Examples folder as a showcase [DONE]
	[DONE] 23.1 One example per SYNTAX_REFERENCE.md section, written and built by `check.py --build-examples`
	[DONE] 23.2 `examples/#list.csv` (fusion, c, exe, task, date added) - local only, not in git
	[DONE] 23.3 `examples/#run.bat` runs every .exe with `---- name.exe ----` separators, then pauses - local only
	[DONE] 23.4 `examples/CLAUDE.md` - the folder's rules
	[DONE] 23.5 Main CLAUDE.md Rule 4 points to it
	[DONE] 23.6 Removed the stray `examples/New folder` (user); `fusion.yaml` -> `files/fusion-overview.yaml`
	[DONE] 23.7 A compiled program waits for a key before its window closes; `--headless` closes it at
		once; no wait when output is redirected (user request 2026-10-11) - #run.bat passes --headless
	[DONE] 23.8 Windows Explorer preview of .fusion files: tools/windows/fusion-file-preview.reg (user request)

#### 22 Project tracking restructure (FEATURES.md, SYNTAX_REFERENCE.md, slim CLAUDE.md, check.py) [ ]
	[DONE] 22.1 FEATURES.md
	[DONE] 22.2 SYNTAX_REFERENCE.md
	[DONE] 22.3 Slim CLAUDE.md
	[DONE] 22.4 Working file / archive / backlog split
	[DONE] 22.5 Verify nothing lost
	[DONE] 22.6 check.py - one command for tests, examples, leak check, ASCII, status
	[ ] 22.7 Reliable markers for files that lack them (see task/automation.md)
		[DONE] 22.7a README reduced to goals + pointers to FEATURES.md / SYNTAX_REFERENCE.md
			(Current Status, Features, Development Status, test counts, syntax quick reference
			removed - 554 -> 321 lines)
		[ ] 22.7b Status lines under each feature heading in the language spec, matching
			FEATURES.md - after the renumbering (the lines name task numbers)
		(FutureFeatures.md: a task link is added only when an item becomes a task - a standing rule)
	[DONE] 22.8 `check.py --fix-ascii`: non-ASCII characters -> \uXXXX escapes, only where meaning is unchanged
	[DONE] 22.9 `check.py --ship "message"`: every check, then commit + push only if all pass
	[DONE] 22.10 `check.py --example NAME`: build, run and compare one example
	[DONE] 22.11 `tools/patch.py`: apply a list of exact edits, all or nothing


#### 24 Editor support: syntax highlighting for code editors and IDEs [POSTPONED to 10]
	(user request 2026-10-11 - after self-hosting, when the syntax has settled)
	[ ] 24.1 One shared TextMate grammar (fusion.tmLanguage) - VS Code, Sublime Text, JetBrains
		IDEs (TextMate bundles), Atom-family editors and GitHub all read this format
	[ ] 24.2 VS Code extension: the grammar, `.fusion` file icon, comment / bracket / indent rules
	[ ] 24.3 Sublime Text package
	[ ] 24.4 Others as needed: Notepad++ (user-defined language), Vim / Neovim, tree-sitter grammar
	[ ] 24.5 Later: a language server (LSP) - errors as you type, go to definition, completion -
		built on the self-hosted compiler, one server for every editor

---
```

---

#### The roadmap reorganization plan (approved and done 2026-10-11)

## PLAN (v2, awaiting approval of Task 27): reorganize and renumber FEATURES.md

**User direction (2026-10-11):** Enums first. HIDL moves after self-hosting. Self-hosting
comes in phases: phase 1 is a *test run* - a compiler written in Fusion, covering only the
simple part of the language, whose exe can compile the programs in `examples/` by itself.
The Python compiler stays the real compiler until the self-hosted one is fully
independent. Then features keep being added, and the complex parts come last.

#### Numbering scheme (recommended)
- **Done tasks keep their numbers** (01-09, 12, 18, 23): commits, the archive, code comments
  and example tags (`task: 18.3.2`) refer to them
- **Open tasks get new numbers in the order they will be done, starting at 25**, so an old
  number never means something new (old notes saying "Task 21" stay unambiguous)
- Old open tasks are retired; a table at the end of FEATURES.md maps old -> new. Their done
  sub-items (10.1, 10.2, 11.1, 15.3, 15.7-15.11, 16.7, 19.6, 22.1-22.6) move to the archive
- Task 15 (deferred decisions) is dissolved: each item moves into the task it belongs to.
  15.4 (order of Task 10 vs 11) is decided by this plan: self-hosting first, LLVM later
- Every reference is updated by a script with the old -> new map (FEATURES.md, backlog,
  spec, SYNTAX_REFERENCE.md, CLAUDE.md files, code comments) and checked by hand - about
  300 places; the archive is history and stays as written

#### New layout of FEATURES.md (v2 - after the user's answers and the ChatGPT review)
```text
## Done                         01-04 .. 09, 12, 18, 23 (one line each)
## Phase 1 - up to the self-hosting test run
  25 Enums and tagged unions (NEW)
       enum Color { Red, Green }; enums with data (tagged unions), e.g.
       Token = Number(int) | Word(string); `match` with a check that every case is
       handled; printing, ==, use in List / Map. A compiler needs it for its node kinds
  26 Error handling (was 21): Go-style error returns + try/catch, switchable in config;
       file errors become catchable instead of stopping the program
  27 Semantic contract and safety (NEW - from the review, and notes.md step 2)
       27.1 Bounds checks for fixed arrays - `a[5]` on an int[3] crashes today
            (segmentation fault, found 2026-10-11); lists and strings are checked already
       27.2 The contract, written in the spec: copying (deep - every copy is independent,
            nested lists too), the equality table (which types `==` / `===` compare),
            Unicode indexing (code points, not what a reader sees as one symbol), integer
            conversions and overflow, changing a collection while looping over it,
            cleanup on every path (early return, break, exit)
       27.3 Interaction tests: features together - a struct holding lists, copied, passed
            through functions and across modules; nested collections; early returns
       27.4 The three block styles give the same AST (one program written 3 ways)
       27.5 Doc fixes: the equality heading names `!==` too
  28 Self-hosting phase 1 - the test run (was 10.3-10.8)
       28.1 The subset: exactly what the programs in examples/ need
       28.2-28.6 Lexer, parser, checker, C code generator, driver - written in Fusion
       28.7 Verify: the Fusion-built compiler.exe compiles every example; the output
            programs print the same as the Python-built ones
       28.8 Report: what was missing or awkward -> feeds Phase 2
       The Python compiler stays the real compiler
## Phase 2 - growing the language, then a fully independent compiler
  29 Strings: mutable / fixed / templated / pooled (was 17)
  30 Nullable values and safe navigation ?. ?[ (was 14)
  31 Config file in any format + enforcing [safety] / [backend] (was 20, 15.6)
  32 Methods on structs, then classes and interfaces (NEW - user, 2026-10-11)
  33 Generics: the program's own generic functions and types (NEW - user, 2026-10-11)
  34 Example coverage: classes, generics, threading, errors, memory (rest of 16)
  35 Self-hosting phase 2 - fully independent (was 10.9-10.12): the compiler compiles
       itself (bootstrap twice), runs the whole test suite, Python compiler retired
## Phase 3 - the advanced parts
  36 Editor support: TextMate grammar, VS Code, Sublime, then an LSP (was 24)
  37 Deferred decisions (rest of 15, user: after self-hosting): 15.2 stdlib lowering,
       15.12 operand evaluation order
  38 Memory model: Unique / Shared / Weak, GC as an option (was 15.5)
  39 Library trust, isolation and security (was 19)
  40 IR layer and LLVM backend (was 11, 15.1; the review: the IR expresses Fusion's
       meaning, the C / LLVM backends only translate it)
  41 HIDL - hardware interface definition language (was 13)
## Later / advanced            classes / generics lines point to 32 / 33; rest unchanged
## Known limitations           unchanged
## Old task numbers            10->28/35, 11->40, 13->41, 14->30, 15->37 (15.5->38,
                               15.6->31, 15.1->40), 16->34, 17->29, 19->39, 20->31, 21->26,
                               24->36; 22 stays (only 22.7b open - done right after this)
```

#### The ChatGPT review (Notes/04/notes review of SYNTAX_REFERENCE.md) - what it changes
- Confirmed and taken: fixed arrays are not bounds-checked (27.1); copying, equality,
  Unicode indexing, conversions and cleanup are not written down as one contract (27.2);
  no test proves the three block styles give the same AST (27.4); the equality heading
  says `===` while the example uses `!==` (27.5); interaction tests (27.3)
- Already answered: copies are deep and independent; Unicode indexing counts code points
  (spec says so; graphemes are in Later); each module is loaded once, so modules may import
  each other; `=` in conditions is a user decision (18.3.5) - kept, its rule goes into the
  contract with the ambiguous cases tested
- Later: "the IR should express Fusion's semantics, not renamed C" -> Task 40; incremental
  rebuilds / stable symbol identities -> no task yet (fits after self-hosting)
- Not doing: adding classes / threads just because their keywords are reserved - agreed

#### User notes on this plan (2026-10-11) - plan kept as is for now
- Housekeeping goes first, the ASCII fix first of all (see the plan below)
- Task 15's remaining items are advanced: they go **after** self-hosting; some become their
  own sub-tasks (so 15.12 leaves the housekeeping task)
- The first major goal is a **simple working self-host** to do a test run on. Guidance:
  `Notes/04/notes.md` section 5 "A practical development order" (minimal compiler first,
  then semantics tests, types, modules, symbol index, feature policies, memory safety,
  more backends, tooling)

#### Steps once approved
1. Script: build the new FEATURES.md from the current one + the map; archive the retired
   done sub-items verbatim
2. Script: update references elsewhere with the map; review each change
3. task/taskBacklog.md: renumber the write-ups (10 split into 28 / 33), add Task 25's
4. `python check.py`, commit, push
5. Then plan Task 25 (enums) in detail here, for approval

---


---

#### Task 25.2 / 25.3 - plain enums and `match` (COMPLETE 2026-10-12)

As planned (decisions: data inside enum; Color.Red, bare names in match cases; else; data only through match). Built in src/semantic/enums.py (normalize pass + type rules) and src/codegen/c_enums.py; tests in tests/test_enums.py.

- **25.2 Plain enums** - declaration in all three block styles + the one-line form, commas
  optional, explicit int values (default 0, 1, 2 ...; duplicates an error); `Color.Red`;
  == / != (only the same enum type - comparing with an int is an error, use toInt);
  print / `{c}` / toString give the name; toInt; `Color.values()` (a List); `fromString`
  (an unknown name stops the program with a clear error until Task 26 makes it
  catchable); as a variable, parameter, return value, struct field, array / List element
  and Map key; `public` + import across modules; `--interface` shows them. C: an int
  type + a names table
- **25.3 `match` statement** - on an enum: case names written bare (the type is known),
  every value must be covered unless there is an `else` (missing ones are named in the
  error); on int / char / string: constant cases, `else` required; several values per
  case (`case '+', '-'`); a duplicate case is an error; no fall-through; all three block
  styles; `break` / `continue` / `return` inside cases work as usual

---

#### Task 25.4 - enums with data (COMPLETE 2026-10-12)

In C a data enum is a struct (tag + every value's fields), made by lower_data_enums() in src/codegen/c_enums.py so the struct code copies / frees / compares it; printing gives the value's name only.

- **25.4 Enums with data** - variants with named fields, built like a struct
  (`Token.Number(42)`, named arguments too); the data is read by `match` binding names
  by position (`case Number(n)`); value semantics like structs: copied deeply, freed
  automatically (strings, lists inside), == compares variant + fields, print shows
  `Number(42)`. C: a tag + a C union of per-variant structs, with copy / free / equality
  helpers

---

#### Task 25.5 - enums holding themselves (COMPLETE 2026-10-12)

A direct self-field is a BoxType in code generation (a heap pointer with make / copy / free / eq helpers); List<Expr> needed nothing new. check_holding_loops() rejects loops through other types. An exhaustive match ends in a plain else (no GCC return warnings).

- **25.5 Recursive enums** - a variant may hold its own enum type (`Add(Expr left, Expr
  right)`) or a List of it: such fields are stored on the heap but still behave as
  values (a copy is a deep copy). What an expression tree / AST needs

---

#### Task 25 - complete (archived 2026-10-12)

**25.6 - the example** (COMPLETE): examples/expressions (modules lexing and parsing: tokens, an Expr tree, evaluation); expected output in tests/verify_examples.py.

## TASK 25: Enums and tagged unions - ACTIVE (plan approved 2026-10-12)

**Why now:** the self-hosting test run (Task 28) needs a clean way to say "this is one of
these" - token kinds, node kinds, a value that is a number *or* a word. Enums carry that; a
compiler written without them is a pile of int constants and string compares.

**Starting point:** `enum`, `Enum`, `match` and `case` are already reserved keywords. The
spec ("Enumerations") designs plain enums: three block styles + a one-line form, explicit
values (`OK = 200`), `Color.Red`, `match`, toInt, values(), fromString, and the user's note
"commas can be dropped regardless of preference as it's redundant". Nothing designs enums
with data - that part is new.

#### What it looks like (proposal - details depend on the questions below)
```text
enum Color: Red Green Blue                 // one line; commas optional

enum Status                                // indentation (braces and End enum work too)
    OK = 200
    NotFound = 404

enum Token                                 // enum with data (a tagged union)
    Number(int value)
    Word(string text)
    Plus
    End                                    // a variant without data

enum Expr                                  // recursive: an expression tree
    Num(int value)
    Add(Expr left, Expr right)

Color c = Color.Red
print(c)                                   // Red
print(c.toInt(), Status.NotFound.toInt())  // 0 404
for x in Color.values()                    // Red, Green, Blue

match t                                    // t is a Token
    case Number(n)
        print("number {n}")
    case Word(w)
        print("word {w}")
    case Plus, End
        print("symbol")
                                           // every case covered - no else needed

match ch                                   // on int / char / string: else required
    case '+', '-'
        print("operator")
    else
        print("other")

int function eval(Expr e)
    match e
        case Num(v)
            return v
        case Add(a, b)
            return eval(a) + eval(b)
```

#### Sub-tasks
- 25.2 DONE (plain enums), 25.3 DONE (`match`) - detail archived
- 25.4 DONE (enums with data) - detail archived
- 25.5 DONE (enums holding themselves) - detail archived
- **25.6 Example + docs** - SYNTAX_REFERENCE.md section; a demo `examples/calculator2`
  (or similar): tokenize "2 + 3 * 4" into a List<Token>, parse into an Expr tree,
  evaluate - a small rehearsal of the self-hosted compiler; spec "Enumerations" updated
  (status line, data enums, match); fusion.ebnf
- Every part: tests (parser, checker, codegen, end-to-end under the leak check)

#### Not in this task (stay in the spec as design)
`next()` / `previous()`, `fromValue`, `.ordinal`, `match` as an expression (a value),
ranges in cases (`case 1..9`), guards (`case n if n > 0`), methods on enums (Task 32)

#### Decisions (user, 2026-10-12) - plan approved
1. Enums with data live inside `enum` (one concept)
2. `Color.Red` everywhere; bare names only in `match` cases
3. The fallback case is `else`
4. The data is read only through `match`

---


---

#### Task 26.2 - Error and error returns (COMPLETE 2026-10-16)

Built in src/semantic/error_rules.py and src/codegen/c_errors.py; `Error` stopped being a lexer keyword (a built-in type name, like List). Tests: tests/test_error_handling.py.

- **26.2 `Error` and error returns** - the Error value (fields, construction, printing the
  message), `T, Error function` / `Error function`, `return Error(...)`, capture
  `T x, Error err = f()`, `if err`, bubbling to the caller and stopping at main; which
  functions can fail (call graph); cleanup of strings / lists on every error path

---

#### Task 26.3 - try / catch / finally / throw (COMPLETE 2026-10-16)

In C: the try body jumps to fusion_catch_N / fusion_finerr_N; finally is copied in at each exit (emit_finally_for_exit); only paths something jumps to are written.

- **26.3 try / catch / finally / throw** - one `catch err` catching any error (kinds via
  `err.code`, or an enum code later), `throw` / rethrow, `finally` always runs (also on
  return / break); nesting; all three block styles

---

#### Task 26.4 - built-in failures catchable (COMPLETE 2026-10-16)

fusion_runtime_error now raises and returns; each of ~60 runtime sites returns a safe value (fusion_checked_size -1, fusion_check_base / fusion_bytes_room false, file helpers NULL); out of memory is fusion_fatal. A call is checked when its C function takes `where`; a new value a failed call handed back is freed.

- **26.4 Every built-in failure becomes catchable** (user: all of them): text to number,
  files, `Enum.fromString`, a missing Map key, an index out of range, a string over its
  max_length, a list too large, ... - each C runtime error returns with a safe value and
  the error set, instead of exiting (about 60 places)

---

#### Task 26.5 - [errors] switches (COMPLETE 2026-10-16)

ErrorsConfig in src/config/project_config.py; check_error_settings() in src/semantic/error_rules.py.

- **26.5 Config** - `[errors] returns / exceptions` in fusion.toml

---

#### Task 26 - complete (archived 2026-10-16)

**26.6 - the example** (COMPLETE): examples/errors_demo.fusion; expected output in tests/verify_examples.py.

## TASK 26: Error handling - ACTIVE (plan approved 2026-10-16)

**User decisions already made (2026-10-09, backlog):** Go-style error returns *only for
returning an error from a function* (`Spaceship, Error function loadShip(...)`, then
`Spaceship ship, Error err = loadShip(...)` and a simple `if err`); `try` / `catch` /
`finally` / `throw` / `Error`; both on by default, both can be turned off per project in
fusion.toml; the two are complementary.

#### What it looks like (proposal)
```text
Ship, Error function loadShip(string file)
    if not fileExists(file)
        return Error("No such file: {file}")      // fails: the Ship part gets its default
    return Ship(readText(file))                    // succeeds: no error

void function main()
    Ship ship, Error err = loadShip("ship.dat")    // capture: check it yourself
    if err                                         // true when there is an error
        print("Can't load: {@1} ({@2})", err.message, err.where)
        return

    string text, Error e = readText("x.txt")      // capture works on any call (Q2)

    try
        Ship s = loadShip("a.dat")                 // not captured: an error goes to catch
        int n = toInt("12x")                       // a built-in's error too (Q3)
    catch err
        print("failed: {@1}", err.message)
        throw err                                  // or pass it on
    finally
        print("always runs")

    throw Error("Bad state", 42)                   // message + an optional code
```

#### The model
- **`Error`** - a built-in value: `message` (string), `code` (int, default 0), `where`
  ("main.fusion:12", filled in where it was made). `Error("msg")`, `Error("msg", 404)`. A
  captured `err` with no error has an empty message; `if err` / `not err` test whether there
  is one (the one place a non-bool is a condition - user decision "a simple if err check")
- **A function that can fail** returns `T, Error` (or `Error` alone for a void one): `return
  Error(...)` fails, `return value` succeeds. `throw` works in any function
- **An error nobody captures bubbles up** (spec): out of the function, to the caller's
  `catch` if inside `try`, else further up; at `main` the program stops with the message,
  exactly as a run-time error does today (Q1)
- **No setjmp/longjmp** - C would skip the automatic cleanup and the leak check would fail.
  Instead explicit propagation, like Go / Zig / Rust's `?`: a failing call sets the current
  error; the generated C checks right after each call that can fail and jumps to the catch,
  or frees the function's values and returns. The checker works out which functions can
  fail, so calls that can't fail cost nothing
- **Config:** `[errors] returns = true`, `exceptions = true` - turning one off makes that
  syntax a compile error (with `exceptions = false`, an error nobody captures stops the
  program, as today)

#### Sub-tasks
- **26.1** this plan
- 26.2 DONE (Error and error returns) - detail archived
- 26.3 DONE (try / catch / finally / throw) - detail archived
- 26.4 DONE (every built-in failure catchable) - detail archived
- 26.5 DONE (config switches) - detail archived
- **26.6 Example + docs** - SYNTAX_REFERENCE section, an example program (catch an error,
  and show one nobody catches - was 16.5), spec "Error Handling" as built, fusion.ebnf
- Every part: tests, all programs under the leak check (every error path must free)

#### Not in this task
Typed catches (`catch NetworkError e`) - wait for classes (32) or a later enum-based
design; stack traces; `err.cause` chains

#### Decisions (user, 2026-10-16) - plan approved
1. Bubble up: capturing the error at a call is optional ("the err is optional to catch the
   error from the specific function"); with no err it bubbles up until there is a catch;
   at main the program stops with the message
2. The capture form works on any call - it also catches what a throwing function or
   built-in throws
3. **All** built-in failures become catchable (not only the expected ones) - so 26.4 covers
   every run-time error in the C runtime; an uncaught one stops the program as today
4. One catch-all `catch err` in this task; typed catches later

---


---

#### Task 26.7 - implicit errors (COMPLETE 2026-10-16)

- **26.7 Implicit errors** - `return Error(...)` in any function (it then can fail, as
  with throw); `T, Error function` stays valid as a marker, shown by `--interface`; a
  function marked `, Error` that can never fail gets a warning. `[errors] returns` still
  switches Go-style returns / capturing off

---

#### Task 26.8 - capture without a type (COMPLETE 2026-10-16)

- **26.8 Capture without a type** - `Ship s, err = f()`; `Ship s, Error err` still works.
  A call with no value keeps `Error err = save(s)` (a bare `err = save(s)` would read as an
  assignment)

---

#### Task 26.9 - custom error types (COMPLETE 2026-10-16)

In C: fusion_error has kind + extra (the fields on the heap); each type has a data struct (parent first, as `base`), _new / _copy / _free / _of helpers, and a row in fusion_error_kind_table, set as main starts. The typed capture `Ship s, FileError err` was parsed here already.

- **26.9 Custom error types** - `error FileError` + fields, `error FileNotFound : FileError`
  extends one; an error type may give a **default message** (`message = "File not found"`,
  overridable when thrown); built like a struct (message, code optional, then its fields -
  named arguments too); `where` filled in; every Error field plus its own; `throw` /
  `return` it; printing shows the message. In C: the error carries a kind number and its
  extra fields on the heap, with copy / free per kind (leak-checked)

---

#### Task 26.10 - err.kind and match on error types (COMPLETE 2026-10-16)

Narrowing: the type checker sets err's type for the case body; the loader gives case names that are error types their internal names.

- **26.10 Typed capture, `err.kind`, match on error types** - `Ship s, FileError err = f()`
  captures any error (its own fields empty unless it is a FileError); `err.kind` is the
  type name ("FileError") for logs and printing; `match err` with **error type names as
  cases** - `case FileError` also matches its subtypes (FileNotFound), and inside the case
  err is that type, so its own fields can be read; misspelled names are compile errors

---

#### Task 26.11 - typed catch (COMPLETE 2026-10-16)

TryStmt now has a list of CatchClause (error_type, name, body); in C a chain of fusion_error_is tests.

- **26.11 Typed catch** (user: now, for a working sample) - `catch FileError e` ...
  `catch e`: first match wins, a parent type catches its subtypes, an untyped `catch e`
  last; an error no catch matches goes on (through finally)

---

#### Task 26.12 - built-in error types (COMPLETE 2026-10-16)

BUILTIN_ERROR_TYPES in src/semantic/error_rules.py fixes their numbers (FUSION_KIND_* in the runtime); they are added to every program as ErrorDecls (builtin=True); runtime sites raise them with fusion_fail / fusion_file_fail; a type adding no fields shares its parent's data struct.

- **26.12 Built-in error types** - the list below; built-in failures raise them; new
  checks for failures that aren't errors yet (integer division by zero)

---

#### Task 26 part 2 - complete (archived 2026-10-16)

**26.13** (COMPLETE): examples/errors_demo extended.

## TASK 26 (part 2): implicit errors, untyped capture, custom error types - PLAN (decisions made, awaiting "proceed")

**User request (2026-10-16):** the `, Error` in a signature is optional - any function can
give an error, writing it just tells the compiler (and readers) that this one can. The
capture variable's type is optional too: it is always Error or a subtype. Custom errors are
subtypes of Error with extra fields, so modules (files, databases, a graphics engine) can
have their own specific errors.

#### What it looks like
```text
Ship, Error function loadShip(string name)   // marked: this function can give an error
Ship function loadShip(string name)          // the same function - `, Error` is optional
    if name == ""
        return Error("No name given")         // allowed in any function now
    ...

Ship s = loadShip("")                        // an error bubbles up until something catches it
Ship s, err = loadShip("")                   // capture: err is an Error (any name works)
Ship s, err24 = loadShip("")
Ship s, Error err = loadShip("")             // the type may still be written
Ship s, FileError err = loadShip("")         // only a FileError is captured (see Q2)

error FileError                              // a custom error (syntax: Q1)
    string path
    int attempts = 1

throw FileError("Can't open", path = "ship.dat")   // message first, then its own fields
print("{@1} {@2}", err.message, err.path)     // message / code / where + its own fields

try
    ...
catch FileError e                            // typed catches, first match wins (Q3)
    print("file: {e.path}")
catch e                                      // any other error
    print(e.message)
```

#### Sub-tasks (updated 2026-10-16 after the user's review)
- 26.7 DONE (implicit errors) - detail archived
- 26.8 DONE (capture without a type) - detail archived
- 26.9 DONE (custom error types) - detail archived
- 26.10 DONE (typed capture, err.kind, match on error types) - detail archived
- 26.11 DONE (typed catch) - detail archived
- 26.12 DONE (built-in error types) - detail archived
- **26.13 Docs + examples** - SYNTAX_REFERENCE sections, examples/errors_demo extended
  (custom errors, match on error types, typed catch), spec "Error Handling", fusion.ebnf
- **No central ERROR enum** (user agreed): one closed list can't grow when a module adds
  its own errors; each error type is its own kind, with an optional default message
- Every part: tests under the leak check

#### Built-in error types (26.12) - a proposal for the user to review
Every one is an `Error`; a parent catches its children (`catch LookupError e` catches both
IndexError and KeyError). "today" = raised as a plain Error now; "NEW" = not an error yet.

```text
Error
 +- ArithmeticError                     doing the math is impossible
 |   +- DivideByZeroError     NEW       7 / 0 and 7 % 0 on whole numbers - today the
 |   |                                  program crashes (C stops it); 7.0 / 0 is infinity
 |   +- OverflowError         later     a whole number too big for int (2147483647 + 1
 |                                      wraps silently today) - Task 27.2 decides
 +- FormatError                         text in the wrong shape
 |   +- NumberFormatError     today     toInt("12x"), toFloat, parseInt, fromHex
 |   +- PatternError          today     formatNumber with a bad pattern
 |   +- HexFormatError        today     hexToBytes / hexToRaw: not hex, odd digit count
 |   +- TextEncodingError     today     bytes that aren't valid text (toString, readText
 |                                      of a binary file, hexToBytes)
 +- ValueError                          a value outside what's allowed
 |   +- RangeError            today     toByte(300), fromCharCode(-5), base not 2-36,
 |   |                                  setInt16 too big, a negative count / width
 |   |                                  (left, right, repeat, padLeft, truncate, mask ...)
 |   +- UnknownValueError     today     Color.fromString("Pink")
 +- LookupError                         asking for something that isn't there
 |   +- IndexError            today     s[9], xs[9], b[9], substring / slice / insert /
 |   |                                  removeAt / remove outside the range, getInt room;
 |   |                                  fixed arrays a[9]: NEW with Task 27.1
 |   +- KeyError              today     m["missing"]
 +- FileError (path)                    the file system said no
 |   +- FileNotFoundError     today     readText / readBytes / readLines of a missing file
 |   +- PermissionError       today     not allowed to open / write / delete
 |   +- FileReadError         today     reading failed part way
 |   +- FileWriteError        today     writing failed (disk full)
 |   +- FileTooLargeError     today     a file over 2 GB
 |   +- DeleteError           today     deleteFile failed (missing, in use)
 +- LimitError                          bigger than Fusion allows
     +- StringTooLongError    today     a string over [strings] max_length
     +- ResultTooLargeError   today     a result over 2 GB (repeat, join, replace ...)

Not catchable - the program stops at once, nothing can recover:
     out of memory, a List past 536,870,911 elements,
     endless recursion (stack overflow - today a crash; a depth check is a later task)

Later, when the feature exists: NullError (Task 30), NetworkError / TimeoutError (a net
module), ParseError (JSON / data modules), CancelledError (threads), AssertionError
(an `assert` statement), NotSupportedError (a backend that can't do something)
```

#### Decisions (user, 2026-10-16)
1. Declared with `error FileError` + fields; `error FileNotFound : FileError` extends one
2. `Ship s, FileError err = f()` captures **any** error: err is a FileError only when it
   is one - otherwise its own fields are empty. `err.kind` gives the error's type name
   ("FileError", "Error", "IndexError") - user: yes; plus `match err` with error type names
   as cases (compiler-checked, subtype-aware)
3. Typed catches (`catch FileError e`) - user changed this: **now**, so there is a
   working sample (26.11)
5. An error type may give a default message; no central ERROR enum (user agreed)
4. Built-in failures get their own types now: IndexError, KeyError, FormatError,
   FileError (with `path`)

---


---

#### Task 27.1 - array bounds checks (COMPLETE 2026-10-17)

fusion_index(i, length, where) checks every index of a fixed-size array before the element is touched (an int[] parameter uses its hidden length); a written index inside the array is not checked.

- **27.1 Bounds checks for fixed arrays** - `a[i]` reading and writing, for local arrays,
  `int[]` parameters (their hidden length), struct array fields, arrays of structs and
  returned arrays: an index outside the array raises an **IndexError** (catchable, like
  lists) instead of a crash or a silent overwrite. In C the index is checked before the
  element is touched; a check is left out when the index is a number written in the source
  and inside the array. **27.1b** in the same go: `[1, 2][5]` (indexing an array literal)
  generates invalid C today

---

#### Task 27.5 / 27.4 (COMPLETE 2026-10-17)

- **27.5 Doc fix** - the SYNTAX_REFERENCE equality heading names `!==` too (minutes)
- **27.4 Block-style equivalence** - one app written 3 times (indentation, braces, `End`
  keywords): examples/styles/indent.fusion, braces.fusion, end.fusion; check.py compiles
  all three and fails unless the C is identical (user request)

---

#### Task 27.2b / 27.2d - overflow and wrapping (COMPLETE 2026-10-17)

fusion_add_int / _sub_ / _mul_ / _neg_ (GCC overflow builtins) raise OverflowError (built-in kind 24); fusion_wrap_* use unsigned arithmetic. The checker marks arithmetic inside unchecked blocks; CCodeGenerator(safety_mode=...) from fusion.toml. Also fixed: a try / finally / unchecked body now gets its own C block (two sibling try blocks declaring the same name failed to compile).

- **27.2b OverflowError** (user decision 2026-10-17: checked by default, off in unsafe mode)
  - int `+ - *`, unary `-`, `-2147483648 / -1` and `% -1`, conversions that don't fit
  (toInt of a double too big, byte arithmetic that leaves 0-255 when stored) raise an
  OverflowError (subtype of ArithmeticError). In C: GCC's __builtin_add_overflow /
  _sub_ / _mul_ (one jump after each operation). Left out when provable: constants, a
  `for i in range(...)` counter. `[safety] mode = "unsafe"` (new value) turns the checks
  off - arithmetic then wraps (two's complement, defined - never C undefined behaviour).
  Plus a way to wrap on purpose (Q2)

---

#### Task 27.2c - endless recursion (COMPLETE 2026-10-17)

fusion_stack_start (in fusion_init) records the stack start and room (Windows: GetCurrentThreadStackLimits); a function on a call cycle (find_recursive_functions) starts with fusion_stack_low(); max_call_depth wraps it as NAME__body + a counting NAME.

- **27.2c Endless recursion** - a StackOverflowError (subtype of LimitError) instead of a
  crash (Q3)

---

#### Task 27.3 - interaction tests (COMPLETE 2026-10-17)

All passed on the first run. Found for the contract: a for loop reads the list / map live, so removing an element while looping skips the next one.

- **27.3 Interaction tests** - features together: a struct holding lists and enums with
  data, copied, passed through functions and across modules; nested collections; errors
  passing through all of it; early returns, break, continue - every program leak-checked

---

#### Task 27 - complete (archived 2026-10-17)

**27.2** (COMPLETE): the contract section in files/fusion-language-spec.md; 27.2e (loop changes) and the `=` message added; 27.2f (int to float precision) left open for the user.

## TASK 27: Semantic contract and safety - ACTIVE (plan approved 2026-10-17)

**Why before self-hosting:** the self-hosting test run is only meaningful if what each
construct does is pinned down and nothing fails silently. Sources: the ChatGPT review
(2026-10-11), Notes/04/notes.md step 2, and the user's decisions on arrays, overflow and
recursion.

#### Sub-tasks, in the order they would be done
- 27.1 DONE (array bounds checks, array literal indexing) - detail archived
- 27.5 DONE (equality heading), 27.4 DONE (three block styles, same C) - detail archived
- 27.2b DONE (OverflowError, unsafe mode), 27.2d DONE (wrapAdd, unchecked) - detail archived
- 27.2c DONE (endless recursion) - detail archived
- 27.3 DONE (interaction tests) - detail archived
- **27.2 The contract** - written last, in one spec section, documenting what was built
  and tested: copying (deep), the equality table, `=` in conditions (with its ambiguous
  cases tested), Unicode indexing (code points), integer conversions and overflow, changing
  a collection while looping over it, cleanup on every path, error propagation, evaluation
  order (call arguments left to right; operands - the open 37.2 noted)

#### Decisions (user, 2026-10-17) - plan approved
1. Array bounds checks are **always** on - unsafe mode doesn't remove them
2. Wrapping on purpose: functions `wrapAdd(a, b)`, `wrapSub`, `wrapMul` (methods too)
3. Endless recursion: **both** - stack use is the default (a limit from the real stack
   size); `[safety] max_call_depth` = "max" (default: stack use only) or a number (a call
   counter) for memory-constrained devices, tuned by profiling - most projects won't use it
4. Turning checks off: the whole project (`[safety] mode = "unsafe"`) **and** per block now -
   an `unchecked` block turns overflow checks off inside it (bounds checks stay)

---

---

## TASK 23.9: Fusion_showcase.fusion - PLAN (approved 2026-10-23; user: location files/showcase/ with a
fusion.toml beside it; tags [built] / [designed] / [idea] / [rejected], each with a one-line description)

**Goal (user):** one file that shows what a finished Fusion will look like: every feature,
built now or still to be designed, from types to loops, classes and everything in between.
It does not have to compile or run. It is a picture of where the language is going.

**Rules for the file**
- Exactly 3 functions show the three block styles, one each: indentation, `End function`,
  and braces. Everything else uses braces `{}`: functions, classes, enums, interfaces and
  any other blocks.
- Each section has a header comment, and every feature line is tagged `// [built]`,
  `// [designed]` (in the spec, not built yet) or `// [idea]` (not designed yet; it needs a
  decision). This keeps it clear what is real and what is wishful, so nothing is shown as
  working when it isn't.
- Where a design exists, the syntax follows the spec and `SYNTAX_REFERENCE.md`. For an
  `[idea]`, the syntax is the shortest readable form (concise-syntax preference) and is not
  a decision.
- ASCII only (Rule 2).

**Where it goes:** `files/Fusion_showcase.fusion`. It must not go in `examples/`, because
`check.py` and `verify_examples.py` build every `examples/*.fusion` file and this one won't
compile. It gets added to the ASCII check list in `check.py`. One line in the spec under
"Language Features Summary", plus a row in `files/` docs, points to it.

**Outline (sections in file order)**
1. Header: what the file is, the three tags, and the `fusion.toml` settings it assumes (as a
   comment: `[safety]`, `[errors]`, `[numbers]`, `[strings]`, memory strategy, backend)
2. Modules and imports: `module`, `import x`, aliases, `public`, visibility levels [built / designed]
3. Constants and variables: `const`, inferred `var` [idea], every primitive type (byte, int,
   long, float, double, bool, char, string), number literals (hex, binary, `1_000`) [idea]
4. Strings: interpolation `{x}`, `{@1}`, full expressions `{a + b}` [designed], mutable vs
   fixed strings, `string(255)` sizes, raw / multi-line strings [idea], the string library
5. Arrays and collections: fixed arrays, `List<T>`, `Map<K,V>`, map literals [open], Set,
   slices [idea], multi-dimensional arrays
6. Nullable and safety: `string? name`, `?.`, `?[`, `??` [designed, Task 30], strict mode
7. Operators: arithmetic, `wrapAdd`, `unchecked { }`, comparison, logic, the `...` operator,
   ranges, precedence notes
8. The 3 block-style functions:
   - indentation: `int function sumTo(int n)` with a `for` loop
   - `End function`: `string function grade(int score)` with if / else if
   - braces: `bool function isPrime(int n) { ... }`
9. Functions (braces): default values, named arguments, multiple returns, one-line `: expr`
   bodies, lambdas, function types, closures [designed], generic functions [Task 33]
10. Control flow: if / else, while, do-while, for, for-each, loop labels, break / continue,
    `match` with enums, values and error types
11. Enums: plain, with values, with data (tagged unions), self-holding, `values()` /
    `fromString`, enum methods [idea]
12. Structs: fields, nesting, value semantics, methods on structs [Task 32]
13. Interfaces: definition, default methods [idea]
14. Classes: fields, constructor, properties (get / set), static members, inheritance,
    implementing interfaces, `override`, generic classes [Tasks 32 / 33]
15. Errors: `T, Error function`, capture `T x, err = f()`, bubbling, custom error types,
    `throw`, try / catch typed / finally, `err.kind`, error chaining [designed]
16. Memory: Unique / Shared / Weak, `using` / try-with-resources, GC as an option [Task 38]
17. Concurrency: threads, channels ("share memory by communicating"), async / await,
    interrupts [designed, no task yet]
18. Callbacks and events [designed]
19. Standard library tour: file I/O, console input, program arguments, math, date / time,
    regex [designed]
20. Interop: DLL loading, external processes, inline C / assembly [designed]
21. Documentation comments and region blocks [designed]
22. HIDL sketch: a small hardware interface block [Task 41]
23. `main`: calls a little of each section, so the file reads like a real program

**Size:** about 500-700 lines. Each section is short, with one or two examples per feature.

**Steps**
1. Grep the spec section for each feature, so `[designed]` lines use the spec's syntax
2. Write `files/Fusion_showcase.fusion`, adding it to `ascii_checked_files` in `check.py`
3. In `FEATURES.md`, add a `[DONE] 23.9` line under Task 23. Any `[idea]` that is new gets a
   line in "Later / advanced" (Rule 3, "add to tasks"); I'll list them for you first
4. Run `python check.py`, then ship it

**Questions (defaults in brackets)**
- Location: `files/` [yes], or the repo root next to `SYNTAX_REFERENCE.md`?
- Include not-yet-designed `[idea]` features (var, slices, ranges, Set, raw strings,
  number literals) [yes, tagged], or only what the spec already has?

---

---

## Task 28.1 (self-hosting subset) - sub-task plan

### Plan for 28.1.1-28.1.4 - approved and done (2026-10-24)

**28.1.1 `run(command)` - run another program**
- `int run(string command)`: runs the command through the system shell (`cmd /c` on
  Windows, `/bin/sh -c` elsewhere - C's `system()`), **waits** until it ends, and returns
  its exit code.
- If the shell itself can't be started, that is a new built-in error type,
  **`ProcessError`** (an Error subtype, added at the end of the list so the existing kind
  numbers don't change). A program that runs and fails is not an error: its exit code is
  returned. (A command that isn't found gives the shell's own code: 9009 on Windows, 127
  elsewhere.)
- Layer: **std** only (not alloc / core). Security note: running programs is a capability;
  Task 39 will be able to restrict it per project.
- Not waiting: `run("start notepad")` on Windows. A separate `start(command)` and
  capturing the output (`runOutput`) are left for later.
- **Tests:**
  - unit tests: the type, the layer, and the error type;
  - end-to-end tests: `run("exit 3")` returns 3;
  - run a compiled example (`hello_world.exe --headless`);
  - **compile and run from Fusion:** `run("python main.py examples/hello_world.fusion")`,
    then run the exe it made;
  - by hand: `run("notepad")` opens Notepad and waits until it is closed (a window can't
    be tested automatically).
- Example in `SYNTAX_REFERENCE.md` (Rule 4), using `run("echo hello")`, which works on
  every system; spec and grammar notes.

**28.1.2 Shared state - measure, then decide**
- **Corrected while building 28.1.4:** a parameter the function only **reads** is already
  passed without a copy (`fu_count(fusion_list_string xs) { return xs.len; }`). Only a
  parameter the function **changes** is copied when it starts. So handing the token list
  to every parser function is cheap already, and no compiler change is needed unless the
  measurement says otherwise.
- A small prototype first: a lexer in Fusion tokenizing a large file (about 5,000 lines),
  timed before and after, so the numbers decide.
- The pattern for the compiler's code: a small struct for the changing state (the
  position, the errors), returned from functions; the token list as a read-only parameter.

**28.1.3 The C run-time as a shared file**
- Today every generated C file contains the whole run-time (`hello_world.c`: 1,635 lines).
- Part of it is always the same (strings, errors, checks, files). Part of it is generated
  for the program's own types: `List<T>` helpers, and copy / free functions for structs.
- Step 1: find the boundary in the C generator, and measure how much is fixed.
- Step 2: the Python compiler writes the fixed part to `runtime/fusion_runtime.h`, and
  `#include`s it, or keeps writing it inline, whichever keeps the tests simplest.
- The Fusion compiler then writes only the include, the type helpers its program needs,
  and the program. For tier 1 the only type helpers are structs and arrays.

**28.1.4 A list of the built-in functions, kept in step automatically** (user question)
- There is no single list today. `SYNTAX_REFERENCE.md` shows examples, and the spec
  describes the library, but neither is complete.
- Correction to 28.1: the compiler has **94** built-in functions (the "about 110" counted
  struct constructions as calls). On top of these come the list and map methods.
- Proposed: `files/Builtins.md`, **generated from the compiler itself**. Each entry has:
  - the name;
  - the parameters and return type;
  - the layer (core / alloc / std);
  - whether it can fail;
  - the list and map methods.

  `check.py` gets a check that the file matches the compiler (like the reference check),
  so it updates whenever a builtin is added.

**Order:** 28.1.4 (small) and 28.1.1, then 28.1.2, then 28.1.3. After those comes the plan
for 28.2-28.8.

---

## TASK 28: Self-hosting phase 1 - the test run - ACTIVE (2026-10-24)

Done in steps (user). 28.1 done: `task/selfhost_subset.md` - the examples fall into three
tiers; gaps A (calling GCC), B (state without globals), C (the C run-time).

**The test run targets tier 1** - a milestone that confirms the approach works, not the
whole language (user, 2026-10-24). Tiers 2 and 3 come later.

### 28.1 - COMPLETE (2026-10-24)

28.1.1 run(command), 28.1.2 shared state measured, 28.1.3 shared C run-time
(runtime/fusion_runtime.h), 28.1.4 files/Builtins.md. Plan and results:
`task/taskSummaryArchive.md`, `task/selfhost_subset.md`.

### Plan for 28.2-28.8: the compiler in Fusion - APPROVED (2026-10-24)

User's answers: (1) one walk for checking and generating, for now; (2) the C it writes must
pass the leak check; (3) any run-time error ends the program (uncaught) - OK for now;
(4) the compiler's source uses braces, for now; (5) 28.1.5 first.

**Goal:** `selfhost.exe`, a Fusion compiler written in Fusion and built by the Python
compiler, compiles the **18 tier 1 programs**. Each program it builds prints exactly what
the Python-built one prints, with the same exit code. That is the test run. The Python
compiler stays the real compiler.

**Checked before planning (2026-10-24):**
- A syntax tree works in today's Fusion: an enum whose variants hold lists of themselves
  (`Block(List<Node> statements)`, `Call(string callee, List<Node> args)`), `match` over it,
  a `Map<string, Symbol>`, and a 20,000-node tree, with no leaks.
- The Python compiler writes 996 lines of program C in total for the 18 programs (with the
  shared header), so the C the Fusion compiler must write is small.
- **Gap found:** a string can't contain a literal `{` (it starts an interpolation, and
  `"{ "` is an error). The only way today is `"\u007B"`, and generated C is full of braces.

**28.1.5 (first, small): `\{` and `\}` escapes in strings.** `"int main() \{"` gives
`int main() {`. A lexer change, plus tests, a `SYNTAX_REFERENCE.md` example, and spec and
grammar notes.

**Layout** (one module per folder, as `import` already works):

```text
selfhost/
  main.fusion            28.6 the driver
  lexer/lexer.fusion     28.2 tokens
  parser/ast.fusion      28.3 the tree: enum Node, enum TypeRef
  parser/parser.fusion   28.3
  codegen/codegen.fusion 28.4 + 28.5 checking and C generation
```

**28.2 Lexer.**
- Reads the source as `bytes` (the 28.1.2 rule).
- Makes the tokens for tier 1: names, keywords, numbers (including hex, binary, octal and
  `_`), strings (with their `{name}` / `{@1}` parts), chars, operators, comments.
- Handles all three block styles: indentation (INDENT / DEDENT), braces, and
  `End function`.
- Verified first, on its own: `selfhost.exe --tokens file.fusion` prints the tokens one per
  line, and a test compares that with the Python lexer's tokens for all 18 programs.

**28.3 Parser.** It builds the tree for tier 1:
- functions (block bodies and `: expr`), parameters with defaults, structs (field defaults,
  nesting), `const`;
- `if` / `else if` / `else`, `while`, `for` over `range()` and arrays, `break`,
  `continue`, `return`, assignment to `a.b.c` and `a[i]`;
- every tier 1 operator, calls, named arguments, struct construction, array literals,
  interpolation and lambdas.

The pattern: the tokens are a read-only parameter, and each function returns a small
result `{Node node, int pos}`. A syntax error is an `Error`, with the file, line and
column.

**28.4 + 28.5 Checker and C generator: one walk over the tree** (my recommendation). Each
expression comes back as `{string code, TypeRef type}`, so the types are worked out where
they are needed. The C must know whether `+` joins strings or adds ints, and how `print`
formats each value. The checks tier 1 needs:
- names exist;
- types match (assignments, arguments, returns, conditions);
- the number of arguments, and named and default arguments.

The programs are all valid, so these checks catch the compiler's own mistakes too. A
separate checker pass, like the Python compiler's, can come in Phase 2.

The C it writes follows the Python compiler's output for the same program, with the
shared header:
- struct typedefs, with free helpers for structs holding strings;
- checked `+ - * / %` and array indexes (`fusion_add_int`, `fusion_index`);
- `printf` formats like the Python compiler's, so floats print identically;
- lambdas lifted to functions, and function-type typedefs;
- defaults and named arguments resolved at the call.

**Run-time errors (a simplification):** tier 1 has no `try`, so any run-time error ends
the program with the same message and exit code as the Python-built one (the error is
uncaught at main). There are no `goto` chains for catching.

**Memory:** strings are freed as the Python compiler frees them (temporaries after the
statement, variables at the end of their block). `python check.py --selfhost` runs the
programs under the leak check too (decision 2 below).

**28.6 Driver.** `selfhost.exe program.fusion [--runtime DIR] [--tokens]`:
- reads the file;
- lexes, parses and generates;
- writes `program.c`;
- runs `gcc -I DIR program.c -o program.exe -lm` with `run()`;
- exits 0 on success, or prints the error (file:line:col) and exits 1.

`DIR` defaults to `runtime` (run from the repo root).

**28.7 Verify: `python check.py --selfhost`.**
1. Build `selfhost/main.fusion` with the Python compiler.
2. For each of the 18 programs, build it with both compilers, run both, and compare the
   output and the exit code. Also run under the leak check.
3. Report `n/18 the same`.

It is a separate option at first, because it is slow. Once it passes it can join
`python check.py`.

**28.8 Report:** `task/selfhost_report.md` - what was missing or awkward in Fusion while
writing it, the sizes and the timings. This feeds Phase 2.

**How it is built - vertical slices.**
1. `hello_world` goes through all four stages first.
2. Then one program at a time, in order of difficulty: factorial, max_three, fizzbuzz,
   sum_array, const_demo, syntax_strings, syntax_interpolation,
   syntax_variables_and_control_flow, syntax_functions_and_blocks, arrays_demo, calculator,
   syntax_defaults_and_named_args, syntax_lambdas, functions_demo, syntax_equality,
   syntax_structs, structs_demo.
3. Each one adds what it needs, and is shipped once `--selfhost` passes for it.

`FEATURES.md` lines 28.2-28.6 are marked done when tier 1 is complete.

**Size estimate:** about 3,500-5,000 lines of Fusion, over several sessions.

**Language gaps found along the way:** a workaround first. Each gap goes into the 28.8
report. A gap that blocks progress is raised with the user before anything is added to
the language.

**Decisions for the user:**
1. Checking and generating in **one walk** (recommended) or as two passes?
2. Must the C it writes pass the **leak check**? Recommended: yes, done as the last step
   for each program.
3. The run-time error simplification (any error ends the program, as uncaught): OK for
   the test run?
4. The block style the compiler's own source is written in: **braces** (recommended -
   easiest to read when there are many nested blocks), indentation, or `End`?
5. Start with **28.1.5** (`\{` / `\}` escapes)?

---

## TASK 44: Lessons from the self-hosting test run - APPROVED (2026-10-26)

User's answers: (1) proceed in the planned order; (2) module-level variables are a
fusion.toml setting, allowed by default; (3) any function can be called as a method;
functions inside structs become a fusion.toml option, off by default; (4) 44.4 to be
explained in more detail before deciding.

The six suggestions of task/selfhost_report.md, so that writing Fusion (and the next
self-hosting stage, Task 35) is easier. Ordered from smallest and safest to largest. Each
lands with tests, a `SYNTAX_REFERENCE.md` example (Rule 4), spec and grammar notes. The
Fusion-written lexer (selfhost/) follows any lexer change, because tests compare its tokens
with the Python lexer's.

**44.3 A newline inside `(` or `[` continues the line** (smallest)
- Inside parentheses and brackets, the lexer emits no NEWLINE, INDENT or DEDENT, so long
  calls and list literals can be written over several lines:
  ```fusion
  print("{@1} {@2}",
        first,
        second)
  ```
- Braces `{` stay as they are, because they open blocks.
- The same change goes into selfhost/lexer, and the token comparison must stay identical.

**44.5 `_` for an unused field; `end` and `var` become ordinary names**
- `case Function(name, _, _, body, _)`: `_` binds nothing, and may be used any number of
  times.
- `End` (capital) stays the block closer. Lowercase `end` becomes an ordinary name, except
  directly before a block keyword (`end function` keeps working, though no file uses it).
  `var` becomes an ordinary name until type inference is built, when `var x = ...` can be
  recognised by its shape.
- Checked: no example or test uses lowercase `end` to close a block, or `var`.

**44.6 Fast `text[i]` for any string**
- Today, one non-ASCII character makes every `text[i]` count from the start of the string
  (28.1.2: 52 s instead of 0.03 s).
- The fix: a string value remembers where it was last indexed (two hidden fields: character
  index and byte offset). The next `text[i]` on the same variable continues from there,
  forwards or backwards, so a loop over the string is fast again.
- Measured with the 28.1.2 lexer prototype, before and after. Every leak check and test must
  still pass. `runtime/fusion_runtime.h` is regenerated (`check.py --runtime`).

**44.1 Module-level variables** (the biggest gain)
- A variable or constant declared outside any function:
  ```fusion
  const int MAX_TOKENS = 10000          // a module constant
  int errorCount = 0                    // a module variable
  public string version = "1.0"         // other modules can read it
  ```
- Private to its module unless `public`.
- Values are set in the order written, before `main` runs. Strings and lists are freed when
  the program ends (the leak check covers them).
- Note for the concurrency design: a module variable shared between threads is exactly what
  `service` exists for (Task 42). Until threads exist this is simple single-thread state.

**44.2 Calling any function as a method** (instead of functions inside structs)
- A function whose first parameter is a struct can be called on it:
  `p.moved(1, 2)` means `moved(p, 1, 2)`. Built-in types already work this way (18.3.7).
- Structs stay values only (no functions inside them - the default you set), so nothing
  about structs changes. Functions inside structs remain 32.1, behind its setting.
- A method gets a copy, as any function does: `p = p.moved(1, 2)`. Changing the caller's
  struct in place needs references, which is a later decision.

**44.4 An `Error` return type distinct from "can fail"** (smallest gain - recommend: defer)
- In practice the workaround (`return Error(message(...))`) was short and clear. A new
  spelling would add a second meaning to a word people already know.
- Recommendation: mark it postponed, and revisit if it comes up again.

**Order:** 44.3, 44.5, 44.6, 44.1, 44.2. Each is shipped on its own.

**Decisions for the user:**
1. Approve the order, and the five items above?
2. 44.1: should module-level variables be a `fusion.toml` setting (`[modules] globals`,
   allowed by default), or always allowed?
3. 44.2: calling any function as a method (recommended), instead of functions inside
   structs?
4. 44.4: postpone it?

---

## TASK 29: Strings - editing, fixed, templates, pooling - COMPLETE (2026-10-27)

**Answers (user, 2026-10-27):** 1. prefix table agreed; 2. templates use `t"..."`;
3. 29.4 pooling postponed (to Task 38). 29.1 done.

Source: FEATURES.md Task 29, backlog write-up (task/taskBacklog.md "TASK 29"),
FutureFeatures.md "Mutable vs. Fixed Strings". User notes 2026-10-27: pooling off by default;
`p"Andrew"` forces pooling; changing a pooled variable changes only that variable; prefixes
`m"` mutable, `f"` fixed, `a"` ASCII-only (embedded / legacy calls).

**What is true today (checked 2026-10-27):**
- Strings are values: `b = a` gives an independent copy; changing `b` never changes `a`
- A literal is stored once in the exe and shared by every variable that holds it until that
  variable gets new text (owned = 0, never freed; GCC merges equal literals). So literals are
  already "pooled" for free - `p"Andrew"` would change nothing
- `const string name = "Andrew"` works (locals and module constants): never changes
- `s[0] = 'X'` is a compile error; `[strings] encoding = "ascii"` exists (whole project)
- Struct fields: `[structs] string_mutable` / `string_storage = "owned"` ("pooled" reserved)

**Prefix review (recommendations):**

| Prefix | Meaning proposed | Recommendation |
|---|---|---|
| `m"..."` | mutable | Reject - a plain string already is; two spellings for one thing |
| `f"..."` | fixed | Reject - `const string` already does it; `f"` reads as "formatted" to Python / C# users; fixed-ness belongs to the variable, not the text |
| `a"..."` | ASCII only | Postpone to `extern` / legacy calls (FEATURES Later) - the project setting covers embedded; a per-call ASCII conversion belongs at the call boundary, since run-time values cross it too |
| `p"..."` | pooled | Reject on literals (already shared); pooling matters for text built at run time -> `pool(s)` (29.4) |
| `r"..."` | raw, no escapes | Already in FEATURES Later - worth adding (Windows paths) |
| `"""..."""` | multi-line | Already in FEATURES Later |
| `b"..."` | bytes literal | Idea - FEATURES Later |

**Sub-tasks:**
- **29.1 In-place editing** `s[i] = c` on a string variable: bounds-checked (IndexError); a
  literal-held string is copied first (the literal never changes); a char of a different byte
  width rebuilds the text; the hint cache (44.6) is cleared. Not allowed on `const`
- **29.2 Fixed strings = `const`** (no new type): `s[i] = c` on a const is a compile error;
  struct fields keep `string_mutable`. Document; spec + SYNTAX_REFERENCE
- **29.3 Templated strings** (user design 2026-10-27, no `t"` prefix):
  `template string greet = "Hello {@1}, you are {@2}"` - `template` marks the string
  constant and makes it an internal function: `string function greet(@1, @2)` whose body is
  the interpolated text. `greet("Ann", 30)` calls it. Each `{@N}` takes any printable value;
  the argument count comes from the highest `{@N}` (a gap such as `{@1} {@3}` is a compile
  error). `{name}` is ordinary interpolation, read when the template is called; an unknown
  name is a compile error. Local and module-level. `template` is a modifier word kept open
  for other uses later (contextual, so it still works as a name). Built by lifting a
  function around `format()` - no new run-time
- **29.4 String pooling** - setting `[strings] pooling = false` (default) and a built-in
  `pool(s)`: equal run-time text shares one copy (a reference count, copy-on-write on edit,
  freed when the last one goes). Never visible to a correct program. This adds a count to
  every string in the run-time and the self-hosted compiler's output - the biggest part;
  could be **postponed** until a profile shows the need (backlog note)
- 29.5 secure strings: stays postponed (fusionlib.Crypto)
- **29.6** examples, spec "String Implementation", Builtins.md, FEATURES

**Questions:**
1. Prefixes: agree with the table (no `m"` / `f"` / `p"`; `a"` later with extern)?
2. 29.3 syntax: `template greet = "..."` (new keyword) or `t"..."` prefix
   (`greet = t"Hello {@1}"`, like Python 3.14's t-strings)?
3. 29.4: build now, or postpone to Task 38 (memory model - Shared is the same reference
   count) / until a profile shows the need?

---

## TASK 30: Nulls, empty values, number conditions, conditional operator - COMPLETE for now (2026-10-27)

**Design settled** (user decisions 2026-10-27 - `Nullable_Values.md`, spec "Null Handling"):
only class objects can be null; strings, arrays, List and Map are never null (empty by
default, `nullable` settings default false); `?.` is a guard, `??` a default, number
conditions a setting ("positive" by default). The null guard needs class objects, so it
moves to Task 32 (30.2, 30.3); the rest is built now.

**Revised sub-tasks (order):**
- 30.0 DONE - bug: a statement must end its line (`int numbers[]`, `int x = 5 print(x)` were
  read silently as two statements)
- 30.10 Empty arrays: `int[] numbers` / `int numbers[]` - an empty array, length 0. Arrays
  are fixed-size, so an empty one gets values only by being replaced (`numbers = make()`,
  which already works); a growing collection is a List
- 30.8 `.len` and `.length` on strings, arrays, lists, maps (= `len(x)`)
- 30.7 The conditional operator `(condition) ? a : b` (`?` lexed so `?.` / `??` still fit
  later)
- 30.9 `[conditions] numbers` = "positive" (default) / "nonzero" / "off" - an int (or
  other number) as an `if` / `while` condition; `and` / `or` / `not` with numbers too
- 30.6 Docs, examples, spec status lines
- Postponed to 32: 30.2 the guard and checks on class objects, NullError, warnings; 30.3 the
  `nullable` settings and `?.length()` = -1

**Questions:**
1. `.len` / `.length`: with brackets (`s.length()`, as lists have `xs.len()` today),
   without (`a.length`), or both?
2. 30.9 changes today's rule (a condition must be a bool) to "positive" by default - so
   `if count` compiles where it was an error. Also allow numbers with `and` / `or` /
   `not` (`if count and ready`)?
3. Order as above?

**User notes and answers (2026-10-27, end of session - the plan above is revised next
session to match these):**
- `?` is NOT part of a type: `string? nickname` is not valid. `?` is used on a variable when
  calling a function / reading a member of it: `nickname?.length()` gives 0 when nickname is
  not set, e.g. `if nickname?.length() > 5` (0 when empty). It tells the compiler: if the
  value is not null use it, otherwise no error - it is for null checking. `?` calls the
  function or member of the variable's type (the T class type)
- Null applies only to strings (special: a value and a class with methods) and class types
  (Q1)
- Checking null: `==`, `===`, `is null`; `x?.null` stays as quick typing - true when x is
  null; `!x?.null` - not null (sugar) (Q2)
- No `x!`; `!x?.null` instead - option (a): an unchecked use is a compile error (Q3)
- Q4 "yes" (no silent 0). Follow-up (user, 2026-10-27): on a null string
  `nickname?.length()` gives **-1** (never a real length, so not a silent 0); numeric arrays:
  not decided yet. `??` gives a default when the value is null:
  `nickname?.length() ?? 0`. **Open, next session:** if `?.length()` gives -1, `??` never
  sees a null there - decide whether `?.` gives null (then `?? -1` / `?? 0` picks the value)
  or -1 (then `??` is for `?.` on other members / functions)
- Support both `.len` and `.length` - `len` is quick typing (Q5)
- Numbers as conditions - DECIDED (user, 2026-10-27): a `fusion.toml` setting with three
  options, e.g. `[conditions] numbers = "nonzero"` (default - 0 false, any other number
  true, as C / C++ / Python / JavaScript), `"positive"` (zero and negatives false),
  `"off"` (a condition must be a bool - today's behaviour). (Default changed to
  `"positive"` - see "Decided" below.) (Other languages: C / C++ / Python / JS /
  Perl - 0 false, others true; Ruby / Lua - every number true; Java / C# / Go / Rust /
  Swift / Kotlin - bool only.) Trap to document: `if indexOf(s, "x")` - -1 (not found) is true
- `?.` is a guard (user, 2026-10-27): on null it doesn't error or crash; inside an `if` the
  condition is false, so the else block runs - also for a comparison:
  `if person?.getAge() >= 18 ... else ...` runs else when person is null
- `??` gives the default when `?.` meets null: `someClass?.someMethod() ?? value`
- The conditional operator `(condition) ? a : b` - one line, gives a value:
  `int age = (person?.getAge()) ? person.getAge() : -1`
- **Open, next session (found when writing these down):**
  1. With the default `"nonzero"`, -1 is **true**: `if person?.getAge()` runs the "old
     enough" block when getAge() returns -1, and `if nickname?.length()` is true when
     length() gives -1 for null. The user's example comments expect -1 -> false (that is
     `"positive"`). Either `?.` on null gives null (always false, whatever the setting) and
     -1 is never used for "missing", or the default becomes `"positive"`
  2. "returns error": `?.` on a function that fails - does the guard also catch the error
     (false block), or does the error still travel (Task 26)?
  3. `(person?.getAge()) ? ... : -1` - an age of 0 is false under `"nonzero"`, so it gives -1
- Also supported: the conditional operator `(condition) ? valueIfTrue : valueIfFalse`
- **To do:** update the spec (`files/fusion-language-spec.md`) with every change made so far
  (check Tasks 29 / 44 and earlier decisions are all reflected) - noted 2026-10-27

- **Decided (user, 2026-10-27, answers to the 3 open points):**
  1. Default is `"positive"` (zero and negatives false) - the user's own model; options stay
     `"positive"` (default) / `"nonzero"` / `"off"`. IDE note (Task 36): show developers how
     number conditions are set for the project, as a hint
  2. `?.` guards a null **object**: the method is not run and nothing errors; in an `if` the
     condition is false. Plain `.` on a null object is a NullError (only a catch handles it).
     A comparison with a guarded null is false, so `!(pep?.getAge() >= 18)` is true
  3. Only `string.length()` and `array.length` give -1 through `?.` on null; every other
     member / method gives null (or, with plain `.`, a NullError)

**Truth tables (draft, 2026-10-27 - default `[conditions] numbers = "positive"`):**

Table 1 - string and array length. `s` is a string, `a` an int array:

| Expression | s / a is null | s = "" / a = [] | s = "abc" / a = [1, 2, 3] |
|---|---|---|---|
| `s.length()` / `a.length` | NullError | 0 | 3 |
| `s?.length()` / `a?.length` | -1 | 0 | 3 |
| `if s?.length()` - "positive" (default) | false | false | true |
| `if s?.length()` - "nonzero" | **true** (-1) | false | true |
| `if s?.length()` - "off" | compile error | compile error | compile error |
| `if s?.length() > 0` | false | false | true |
| `if !(s?.length() > 0)` | true | true | false |
| `if s?.length() >= 0` | false | true | true |
| `s?.length() ?? 0` | -1 (never null, so ?? is never used) | 0 | 3 |
| `s?.null` / `s == null` / `s is null` | true | false | false |
| `!s?.null` | false | true | true |

Table 2 - a class. `Person p = new Person("Jake")`; `Person pep` (never set = null);
`getAge()` returns an int, `getSpouse()` returns a Person or null:

| Expression | age 30 | age 10 | age 0 | pep (null) |
|---|---|---|---|---|
| `x.getAge()` | 30 | 10 | 0 | NullError - only a catch handles it |
| `x?.getAge()` | 30 | 10 | 0 | null (getAge not run) |
| `if x?.getAge() >= 18` | true | false | false | false |
| `if !(x?.getAge() >= 18)` | false | true | true | true |
| `if x?.getAge() < 18` | false | true | true | **false** (see open 1) |
| `if x?.getAge()` - "positive" (default) | true | true | false | false |
| `if x?.getAge()` - "nonzero" | true | true | false | false |
| `x?.getAge() ?? -1` | 30 | 10 | 0 | -1 |
| `(x?.getAge()) ? x.getAge() : -1` | 30 | 10 | **-1** (0 is false) | -1 |
| `x?.null` / `x == null` / `x is null` | false | false | false | true |
| `!x?.null` | true | true | true | false |
| `x?.getSpouse()?.getName()` | name, or null if no spouse | same | same | null |
| `x.getSpouse().getName()`, no spouse | NullError | NullError | NullError | NullError |

**Answered (user, 2026-10-27):** 1. warn; 2. warn (`??` is only for where a value is
expected and none may come); 3. strings always default to "" and are never null - unless
`[strings] nullable = true` (default false). Full write-up: `Nullable_Values.md` (root).
Arrays, List and Map are the same (user, 2026-10-27): never null, empty by default,
`nullable` settings default false; `"".length()` and `[].length()` are 0.

**Was open:**
1. With null, `>= 18` is false and `< 18` is false too - so `!(x >= 18)` is not the same as
   `x < 18`. Keep that (SQL works this way), or warn when a guarded `?.` value is compared?
2. `s?.length() ?? 0` never uses the 0 (-1 is not null) - warn there?
3. Strings and arrays become nullable: does `string s` with no value start as null or ""
   (today "")? Same for arrays

### Backlog write-up (moved from task/taskBacklog.md, 2026-10-27, verbatim)

#### Original: TASK 30 (was 14): Nullable Arrays & Safe Navigation

**Goal:** Let arrays (and eventually other reference-like types) be nullable, with
`arr.length`/`arr?.length` and `arr?[i]` behaving safely instead of crashing unpredictably -
the richer null-safety design the user asked for while scoping Task 9, split out because it's
a language-wide feature, not an array-specific one.
**Status:** Not Started (proposed breakdown only, not yet approved for implementation - same
status convention as Tasks 12/13). **Unblocked as of 2026-09-13** - Task 12.7 is now complete;
this task still needs its own scoping approval before implementation begins, per Rule 1.
**Priority:** MEDIUM (no urgency stated)
**Blocked By:** ~~Task 12.7~~ - COMPLETE (2026-09-13). Task 12.7 decided `Weak<T>.lock()`
returns a nullable value that must be checked, which is the same null-handling shape this task
needs for `arr?.length`/`arr?[i]` - the two features should share one null-flow-analysis
design (noted in Task 12.7's own writeup), not two independent ones.
**Estimated Effort:** TBD - needs its own sub-plan once approved for scoping
**Source:** Arose from scoping Task 9 (2026-09-13) - the user asked for `arr.length` with
null-checking, `arr?.length` returning 0 silently on null, and a hybrid null-safety model:
compile-time error where the compiler can prove an array is null before use, a runtime crash
with a clear message where it can't prove it, and `?.`/`?[` as the way to opt out of both (get
0 back instead). The user also noted this might eventually be configurable per-project
(ties to Task 12.12's project configuration system). Notably, `files/fusion-language-spec.md`
already describes this exact design for strings and arrays under "Array Safe Navigation" and
"Null Safety" (e.g. "`string?.length` returns 0 if null") - this task is about actually
building it, starting with arrays.

#### Sub-tasks (NOT YET APPROVED - proposed breakdown only)

##### 14.1: Nullability Model Decision
- [ ] Decide whether arrays become a nullable reference type (pointer + length) or whether
      nullability is a separate wrapper/modifier applicable to multiple types
- [ ] Decide how `null` (currently type-checks as `void`, not wired to any real type) becomes
      assignable to nullable array types
- [ ] Resolve alongside Task 12.7's `Unique`/`Shared`/`Weak` design - a nullable array's
      ownership story needs to fit that same model, not a separate one
- [ ] Get user decision; record as an ADR alongside Task 12.7's memory model spec

##### 14.2: Compile-Time Null-Flow Analysis
- [ ] Track definite-null / maybe-null / definite-non-null state through straight-line code
      (at minimum; branch-merging is a further decision)
- [ ] Compile-time error when `.length`/indexing is used on a provably-null array without a
      preceding `?.`/`?[`
- [ ] Write semantic tests for provably-null and provably-safe cases

##### 14.3: `.` / `?.` / `?[` Parser Support
- [ ] Add member-access (`.` identifier) and safe-navigation (`?.` identifier, `?[`
      expression `]`) postfix parsing - doesn't exist in the parser at all today
- [ ] `arr.length` lowers to the same thing `len(arr)` does (both should stay available and
      behave identically per the user's "give devs both, don't lock into one way" request)

##### 14.4: Runtime Null-Check Codegen
- [ ] For accesses that can't be proven safe at compile time: emit a null check that crashes
      with a clear message on null (matches the user's "crash the app with clear error
      message" requirement)
- [ ] For `?.`/`?[` accesses: emit a null check that evaluates to 0 instead of crashing (no
      warning - matches the user's "we don't execute the function and return a 0" description)
- [ ] Regression tests: provably-null (compile error), runtime-null via non-provable path
      (crash with message), `?.`/`?[` on null (0, no crash)

##### 14.5: Extend Beyond Arrays (stretch)
- [ ] `string?.length` is already described in the language spec alongside arrays - evaluate
      applying the same mechanism to strings once arrays prove it out
- [ ] Note for future classes/objects: this mechanism should generalize, not be
      array-specific plumbing

##### 14.6: Documentation & Examples
- [ ] Update `files/fusion-language-spec.md`'s "Array Safe Navigation"/"Null Safety" sections
      from aspirational to actually-implemented, with the real semantics decided above
- [ ] Example program demonstrating `.length` vs `len()` vs `?.length` vs `?[i]`
- [ ] Update `files/fusion.ebnf`'s postfix production (already has the grammar drafted -
      confirm it still matches what got built)

**Success Criteria:**
- Arrays can be null; `null` is assignable to a nullable array type
- `.length` and `len(arr)` both exist and behave identically
- A provably-null `.length`/index access is a compile-time error
- A non-provably-null access that turns out null at runtime crashes with a clear message
- `?.length`/`?[i]` on null returns 0 without crashing, silently (no warning)
- No behavior regressions to Task 9's existing non-nullable array support

**Deliverables:**
- Nullability decision recorded (ADR, alongside Task 12.7)
- Compile-time null-flow analysis pass
- `.`/`?.`/`?[` parser support
- Runtime null-check codegen
- Updated language spec matching actual behavior

**Explicitly NOT scheduled now:** this task is future work. Task 12.7 is now complete, so
its blocker is cleared, but no implementation, grammar design, or parser work should begin
until the user re-opens this task for scoping approval - same convention as Tasks 12/13.

---

## TASK 30 (reopened 2026-10-28): null enums, `case null`, `fall match` - COMPLETE (2026-10-28)

User (2026-10-28): build null enums now; a `match` can have one `case null`; add `fall match`
(falls through until `break`). Today: an unset enum is its first value; `match` never falls
through (each case runs only its own code; `break` / `continue` act on the loop around it).

- **30.11 Null enums.** In C an enum value is a struct with a `tag`; null is a tag no value
  uses (-1). An unset enum variable, struct field or module variable starts as null.
  `s = null`; `s == null`, `!=`, `===`, `is null`, `s?.null`, `!s?.null`; `s == Status.OK` is
  just false when s is null. Using a null enum - `toString`, `toInt`, its data through
  `match` - is a **NullError** (new built-in error type, catchable, file:line). The 25.5 rule
  "the first value can't hold the enum" goes. Not now: `s?.toString() ?? x` (the general
  `?.` guard, 30.2 - Task 32)
- **30.12 `case null`.** At most one per `match`, on any type (see answer 1)
- **30.13 `fall match x`.** Like C's `switch`: the matching case runs, then the following
  cases' code, until `break` (or the end). `else` falls through like any case. Same rules
  as `match` otherwise (every value covered, or an `else`)
- Docs: spec "Enumerations" / "match", Nullable_Values.md (enum row, decisions log),
  SYNTAX_REFERENCE examples, grammar (`fall match`, `case null`)

**Answers (user, 2026-10-28) - approved:**
1. No NullError in a `match`: comparing null with a case value (`case "Monday"`) is simply
   false, and the match carries on normally - null goes to `case null` if there is one,
   else to `else`, else nothing runs. `case null` is allowed on any type, strings too: an
   external library or module may send a null, and strings may be nullable by a setting
2. Printing a null enum prints the text `null`
3. `break` belongs to `match`: inside any `match` (and `fall match`) `break` ends the match;
   `continue` still acts on the loop around it ("loops use break and continue, match only
   uses break" - the familiar `switch` meaning). This changes today's `match`, where `break`
   leaves the loop (one test, test_enums.py, relies on it; no example)

---

## TASK 31: The project settings file in other formats - COMPLETE (2026-10-28)

User (2026-10-28): **`fusion.toml` stays the default.** The others are alternatives for when
TOML can't be used - a company that standardises on YAML files, or INI for legacy hardware /
software. Source: FEATURES.md Task 31, backlog write-up (below, moved verbatim).

**Today:** only `fusion.toml`, read with Python's `tomllib`, looked for next to the source file
and then in the current folder. The settings are sections of single values (true / false,
whole numbers, text) - no lists or nested sections yet.

**The formats - all four give the same settings, checked by the one existing validation:**

| File | Read with | Notes |
|---|---|---|
| `fusion.toml` | `tomllib` (built into Python) | the default, unchanged |
| `fusion.json` | `json` (built in) | `{"strings": {"max_length": 100}}` |
| `fusion.ini` | `configparser` (built in) | INI has only text, so values are converted: `true` / `false`, whole numbers, `"quoted"` or bare text; `;` and `#` comments |
| `fusion.yaml` / `fusion.yml` | PyYAML (`safe_load` - never runs code from the file) | a separate package, loaded only when a project has a YAML file; if it's missing: a clear message ("pip install pyyaml, or use fusion.toml") |

**Sub-tasks:**
- 31.1 One reader per format, all producing the same settings; the existing checks run
  unchanged on them; error messages name the file (`fusion.ini: strings.max_length must
  be ...`)
- 31.2 Finding the file: the source file's folder first, then the current folder (as today).
  **Two settings files in the same folder is an error** ("found fusion.toml and fusion.json -
  keep only one") - never a silent pick. The compile output says which file was used
- 31.3 Tests: one set of settings written in all four formats gives identical results; INI
  conversions; YAML's yes / no trap (`no` read as false - the "Norway problem": a wrong type
  is reported by the checks); a JSON syntax error; PyYAML missing; two files
- 31.4 Docs: spec "Project Configuration", SYNTAX_REFERENCE (a YAML / INI / JSON version of
  the example), CLAUDE.md, requirements.txt (PyYAML as optional), an example project
- 31.5 (enforce [safety] / [backend]) stays where it is - it waits for strict mode or a second
  backend

**Answers (user, 2026-10-28):**
1. PyYAML for now - the compiler is still Python. Later Fusion needs its own readers: a
   data-formats module (TOML, JSON, YAML, INI, XML, CSV, ...) that also recovers from broken
   or slightly wrong files - a big task for when Fusion modules exist (FEATURES 43.2)
2. INI: only `true` / `false`
3. Not an error and no warning. The settings file names its own format - a setting such as
   `[project] format = "TOML"` (TOML / YAML / JSON / INI). Switch it to YAML and the compiler
   writes `fusion.yaml` with the same settings and deletes `fusion.toml` (and back), so only
   one is ever active. If two files are there anyway: TOML first, then YAML, JSON, INI. If
   there is no settings file at all, the compiler creates `fusion.toml`

**Follow-up questions (from answer 3):**
1. Converting loses the file's comments (none of the four readers keeps them). Delete the old
   file as said, or keep it as a backup (`fusion.toml.bak`) - recommended, since a delete
   can't be undone?
2. Creating `fusion.toml` when there is none: next to the source file, holding every setting
   at its default with a comment each (a handy list of what can be set)? Note this happens on
   every first compile in a folder - the examples folder and the test runs too. Also a
   `--no-new-config` switch for build scripts that must not write files?
3. The setting's name and place: `[project] format = "TOML"` - or another name?

### Backlog write-up (moved from task/taskBacklog.md, verbatim)

#### Original: TASK 31 (was 20): Multi-Format Project Configuration

**Goal:** Accept the project configuration file in any of four interchangeable formats -
`fusion.toml`, `fusion.yaml`, `fusion.json`, or `fusion.ini` - so older applications and
tooling that can only produce JSON or INI (or prefer YAML) can still configure a Fusion
project.
**Status:** Not Started (decided by the user 2026-10-07; detailed plan still needs approval
before implementation, per Rule 1)
**Priority:** MEDIUM - small and self-contained; not blocked by anything
**Source:** User decision (2026-10-07). This extends Task 12.12, which chose TOML-only. TOML
stays the documented default; the other three become equally valid alternatives.

#### Sub-tasks

##### 20.1: One Loader Per Format, One Shared Schema
- [ ] Each format gets a small loader that produces the **same in-memory dictionary**; the
      existing validation in `src/config/project_config.py` then runs unchanged on it, so all
      four formats are guaranteed to mean exactly the same thing
- [ ] TOML (`tomllib`), JSON (`json`), and INI (`configparser`) are all in Python's standard
      library - no new dependencies
- [ ] **YAML needs a third-party package (PyYAML)** - the one format that adds a dependency.
      Recommend loading it lazily, only when a project actually uses `fusion.yaml`, with a
      clear error if PyYAML isn't installed - so projects that don't use YAML never need it
- [ ] INI stores every value as text, so its loader must convert types (`"4"` -> 4,
      `"true"` -> true) before validation. Nested sections map onto INI section names
      (`[imports.policy]` works as a literal section name)
- [ ] Known YAML pitfall to guard against: older YAML parsers read unquoted `no`/`yes`/`on`/
      `off` as booleans (the "Norway problem" - the country code `NO` becomes `false`). The
      shared validation step catches wrong types, but the docs should recommend quoting

##### 20.2: Discovery and Ambiguity
- [ ] Look for all four names (source directory first, then the current directory, as today)
- [ ] **Recommend: if more than one config file is found in the same place, stop with an
      error** ("found fusion.toml and fusion.json - keep only one") rather than silently
      picking one by precedence - two configs that disagree is exactly the kind of silent
      surprise Fusion avoids
- [ ] Error messages name the specific file and format that failed

##### 20.3: Tests
- [ ] The same configuration written in all four formats produces an identical result
- [ ] Format-specific edge cases: INI type conversion, YAML booleans, JSON syntax errors,
      missing PyYAML
- [ ] Ambiguity error when two config files exist

##### 20.4: Documentation
- [ ] Language spec "Project Configuration" section, CLAUDE.md Quick Syntax Reference,
      README, and `examples/project_config_demo/` (show at least one non-TOML variant)

**Success Criteria:** all four formats load identically through one shared validation path;
TOML/JSON/INI add no dependencies; existing `fusion.toml` behavior is unchanged.

---

## TASK 32.8: Structs building on structs - COMPLETE (2026-10-29)

(tests/test_struct_parents.py; src/semantic/struct_parents.py)

**Structs building on structs (user's example, put in Fusion's form):**
```
struct Person
    string name
    string id
    string tel

struct Employee implements Person        // gets name, id, tel - and adds its own fields
    string employeeID
    string tel                           // the same name as Person's: a warning; both kept

Employee e
e.name = "Jeff"                          // only Person has name - no prefix needed
e.Person.tel = "082-000-0000"            // Person's tel (the private number)
e.Employee.tel = "011-000-0000"          // Employee's own tel (the office number)
print(e)                                 // Person's fields first, then Employee's, with commas
```
- Two fields with the same name: both kept, a **warning**; reading `e.tel` without the
  struct's name is an **error** ("say e.Person.tel or e.Employee.tel") - never a silent pick
- `print(e)` / `"{e}"` - a whole struct printed: the inner struct's fields first, comma
  separated (today printing a whole struct is an error - new)
- Commas: today fields are one per line, no commas (`string Name,` is a parse error)

**32.8 plan (user, 2026-10-29 - "yes for the inheritance"):**
- `struct Employee implements Person` (`extends` / `includes` are the same). In C, Employee
  holds a Person as its first member; `e.name` becomes `e.Person.name`. A chain works too
  (`Manager implements Employee`)
- **An Employee goes where a Person is expected** - a parameter, `Person p = e`, a
  `List<Person>` element. The function can only use Person's fields and methods. Structs are
  values, so it gets a **copy of the Person part** (what C++ calls slicing); a change inside
  the function doesn't reach `e` - the same as passing a Person today
- **Person's methods work on an Employee:** `e.greet()` runs Person's `greet` on e's Person part
  (by reference, so it can change e)
- Same-name fields: both kept, a warning; a bare `e.tel` is an error naming both choices
- `print(e)` / `"{e}"`: every field, Person's first, separated by ", "
- Not in 32.8: `typeOf` and converting a Person back to an Employee - they go to 32.7.
  User, 2026-10-29: (1) a normal parameter gets a copy of the Person part only - `typeOf`
  says `Person`; (2) a `byRef` parameter keeps the whole struct - `typeOf` says
  `Person.Employee.Manager`; (3) joined with dots. (2) waits for `byRef` parameters
- Tests: with and without null checks don't apply (a struct is never null) - noted in the tests
- **Settings:** none

---

## TASK 32.13: A struct as text, and toCSV - COMPLETE (2026-10-29)

(tests/test_struct_parents.py; src/codegen/c_struct_text.py)

**32.13 plan - a struct as text, and toCSV (user, 2026-10-29):**
- `"{e}"` gives `name : "Jeff",tel : "082",employeeID : "E7"` - each field `name : value`,
  joined by a comma with no space; a string value in "" (replaces 32.8's `Jeff, 082, E7`)
- `x.toCSV()` / `x.toCSV(";")` - a built-in method of every struct (no setting needed): one
  heading row naming each field by the struct it belongs to, in order (`Person.name`,
  `Person.tel`, `Employee.employeeID`, `Employee.tel`), then one row of values; strings in ""
- On a one-dimensional array of structs (`Person[]`): one heading row, then one row per
  element. Arrays of more dimensions later (Task 45 / multi-dimensional arrays)
- Answers (user, "proceed" on the suggestions): spaces around the colon as written; a field
  both structs have named with its struct in print; a struct inside a struct in braces
  (print) / `Line.a.x` (CSV heading); List too; a " inside a string doubled in CSV; no
  newline after the last row
- **Settings:** none

---

## TASK 46: `let` / `var`, `match` as a value, `write` - COMPLETE (2026-10-29)

A detour before 32.10.

**46.1 `let` and `var` - the type comes from the value**
```
let name = readLine()          // string - set once, never changes again
var count = 0                  // int - can change, but stays an int
let total                      // no value yet: set exactly once later
if big
    total = 100
else
    total = 1                  // its type comes from this first value
```
- `let`: set once, then it can never change. The value may come later (from a function or a
  branch): every path must set it exactly once before it is read - a compile error otherwise
- `var`: its type comes from its first value; it can change afterwards, the type can't
- For a value type (number, string, struct, List, array) `let` fixes the whole value -
  `p.x = 5` on a `let p` is an error (like `const`). For a class object (32.2) `let` fixes
  which object it holds; the object itself can still change unless it is `readonly`
- `const` stays: a value fixed where it is written; `let` may be set later, while running
- As parameters: `function f(let int a, var int b)` - `let` can't be assigned inside the
  function, `var` can (today's default). A parameter with no type written (`let a`) takes its
  type from each caller - that is generics (Task 33), so it waits until then (question 1)
- `let` and `var` become reserved words (question 4)

**46.2 `match` gives a value**
```
string day = match n { 6, 7 : "Weekend", _ : "Weekday" }
let size = match count
    0 : "none"
    1, 2, 3 : "few"
    _ : "many"
```
- Each case: one or more test values, `:`, the value; `_` is "anything else" (also `else`?
  question 2). `:` rather than `=>` - easier to type (user)
- Every possible value must be covered (`_`, or every enum value); every case gives a value of
  the same type - the variable's type, or the type `let` / `var` take
- Works on the same subjects as `match` (int, char, string, enum; `case null` on an enum)
- No fall through: `fall match` can't give a value - a compile error
- Allowed where a value goes: a declaration, an assignment, `return`, an argument (the brace
  form on one line)

**46.3 `write(...)` - print without ending the line**
```
write("Name: ")                // the cursor stays on this line
string name = readLine()
write("{@1} + {@2} = ", a, b)
print(a + b)
```
- The same arguments as `print` ({@1} placeholders); no newline. It flushes the output, so a
  prompt shows before readLine waits
- `print` and `write` are for the console only; files, sockets and the like have their own
  functions (`writeText`, `appendText`, ... and later modules). `print` does not write to a
  file - only the shell can redirect a program's output (`program.exe > out.txt`)

**Answers (user, 2026-10-29) - "proceed":**
1. A `let` / `var` parameter has its type written (`f(let int a, var int b)`); no type
   written waits for generics (Task 33)
2. Two forms of `match`, never mixed:
   - **Form A - a value** (assigned, returned, passed): must give a value on every path
     (compile error otherwise); `_` and `else` both mean "anything else" (`_` preferred); no
     fall through; commas for several values in one case; each case is one value only - no
     code, though a function call may fetch the value; no `case` word
   - **Form B - a statement** (today's `match` / `fall match`): not assigned; runs code, no
     value needed; `fall match` falls through until `break`; commas for several values
     (`case 2, 4, 6: work()`); `_` or `else` (`else` preferred); can't be assigned directly
3. `let` on a struct, string, List or array is const and read only - changing anything
   inside is a compile error
4. `let`, `var` and `service` become reserved words

**Settings:** none (type inference is what most languages do - Familiar defaults); `let` /
`var` / match values / `write` are always on.

**Tests:** each piece with and without null where a value can be null (an enum subject: `case
null` gives a value; no `case null` -> NullError caught by `catch`).

---

## TASK 32.10: Object lifetime - COMPLETE (2026-10-30)

(32.10a tests/test_shared_collections.py; 32.10b tests/test_classes.py; 32.10c-e tests/test_object_lifetime.py)

- **32.10 plan (2026-10-29, approved):** every case in the catalogue is about class
  objects, which don't exist yet - so the counting is built together with a minimal class, and
  no class code ever exists without it:
  - **32.10a Minimal classes:** `class Car` - fields (with defaults), methods (`this`),
    `constructor(...)` (`Car(...)` the same), `new` optional; objects on the heap, a variable
    holds a reference; `Car c` is null; `.` on null is a NullError (`?.` comes with 30.2);
    `== null` / `is null`. No constructor written: `Car()` with every field at its default.
    In C: a struct with a count first, `fu_Car*` variables, retain / release helpers; at 0
    the object lets go of its fields, then is freed
  - **32.10b The counting, case by case** - U1-U5, U8, U9; D1-D9; R1-R5; T1-T4; O1, O2; a
    List / Map / array of objects (U4, C1-C4) - each a test checking the output and that the
    leak check finds every object freed (a new exit code: 5 = an object never freed)
  - **32.10c Cycles (O3, O4):** the leak check reports them; a warning where a class can hold
    its own type (directly or through others) - Weak comes with Task 38
  - **32.10d No counting where one owner is proven** - last, once every case is right; the
    tests stay the same
  - **Later (other parts first):** `[memory] strategy` gc / manual, `free` / `deallocate` /
    `unsafe` / doubleFree, byVal and deep copies (U6), statics (U10), a struct holding
    objects (U7), readonly, nocopy / noshare / Cloneable, atomic counts (Task 42), the
    leakCheck setting; inheritance, interfaces, private (32.2 onwards)
  - **Settings:** none now (`[memory] strategy` waits until gc / manual are built)
  - **Answers (user, 2026-10-29):** (1) yes, the class with the counting; (2) Lists and Maps
    become references - shared in normal code, copied in a struct (`byVal` copies, a
    `byRef` struct field shares; never null) - the truth table is in Arrays.md section 1;
    (3) no constructor needed: value fields at their defaults, objects null
  - **Order:** 32.10a Lists and Maps become counted references (+ `byVal` / `byRef`); arrays
    follow with Task 45 (they need to live on the heap first); 32.10b minimal classes;
    32.10c the catalogue; 32.10d cycles; 32.10e no counting where one owner is proven
- 32.10 Object lifetime (mini-task): every case in Object_Lifetime.md, each with a test - run
  before classes (32.2) so the counting is right from the start. OWNERSHIP first, always (user,
  2026-10-29); skip the counting where the compiler proves a single owner (Swift / Lobster). Three strategies (MANUAL /
  OWNERSHIP / GC) as `[memory] strategy`; `free` / `deallocate`; leak reporting; the full
  example there becomes a test program

#### 32.2e readonly parameters (done 2026-10-30)
  - **32.2e `readonly` parameters** (Object_Lifetime.md section 3) - plan (2026-10-30):
    - `void function show(readonly Account a)`: the function reads `a` but never changes it -
      deep: not `a = ...`, not `a.balance = ...`, not `a.items[0] = ...`, not
      `a.items.add(...)`, not a method that changes the object (the compiler already knows
      which methods change `this`). Works for every type: an int is like `let`, a struct
      like a const struct, and a class object, List, Map or array can't be changed through it
      (a const class variable today may still change its object - readonly may not)
    - **Passing it on (decision A):** to another function - an error only when that function
      changes that parameter; the compiler works it out by following the calls (as it does
      for methods that change `this`), so `readonly` needn't be written everywhere (C++'s
      "const all the way down" is the alternative). A function value it can't see into: an
      error unless that parameter is readonly
    - **Holding on to it (decision B):** `Car c = a` makes `c` readonly too; storing it
      where it could change later (a field, a List, a module variable) or returning it is an
      error - `byVal a` (a copy) is fine
    - Errors say what to do: "'a' is readonly - show may read it but not change it"
    - Not on `this` (a method that doesn't change its object is found by the compiler)
    - Tests: each row - assign, field, element, List method, class method, pass on (changing
      / not changing callee), alias, store, return, byVal copy; with and without null (4b):
      a readonly null object is a NullError on `.`, `?.` runs on
    - **Settings:** none
    - Added (user, 2026-10-30): a set-up block (form B, C) may still change the
      const / let it sets up - it is still setting the object up

#### 32.2h visibility levels (done 2026-10-31)
- **32.2h plan (2026-10-30, third version - answers in; layout in files/FusionTemplate.md) -
  visibility levels,
  `internal`, namespaces** (user answers 2026-10-30):
  - **A namespace is a line, not a folder:** `namespace Core.Collections` at the top of a
    .fusion file, before any import - it says where the file's classes belong
    (Namespace.Module.Class.Function - later used to map what belongs where). Optional: only
    Fusion's own libraries use it (`namespace Core` - the first one); an app uses it only to
    break a big program into logical parts. No new folders - the ~21 core modules (IO,
    Graphics, ...) stay side by side. Other namespaces only once the compiler works
  - **File layout:** enforced - the namespace first (if any), then the imports (both
    optional); `Core` is always imported, never written. The rest is the preferred layout
    (files/FusionTemplate.md)
  - **Three levels:** `private` - the class; `internal` - the namespace (a file without one:
    its module); `public` - everyone. `private` is only for a class's (or struct's) members:
    on a top-level item (class, struct, enum, interface, function) it is an error - nothing
    could use it; never inside an interface
  - **When nothing is written:** fields and module variables private (a module variable:
    its module); functions, constructors, classes, interfaces, enums and structs public.
    `[visibility] required` (default false): true makes a missing level an error. `internal`
    in a file without a namespace means its module (like private)
  - Today's `private struct Helper` / private module functions become `internal`
  - **Order:** after 32.2b-g; namespaces touch the module loader
  - **Settings:** `[visibility] required` (default false) - into files/fusionSettings.xml when built

#### Task 49 Decisions.md (done 2026-10-31)
- Decisions.md created (Task 49.0): features one line each, decisions table, 4 clashes (C.001-C.004)
- 49.1 done: the five decisions logs -> D.029-D.056; clashes C.005, C.006 open for the user
- C.005, C.006 settled (D.057, D.058); 49.2 done: 39 feature lines, D.059-D.063; C.007, C.008 open
- C.007, C.008 settled: `fixed(n)` = a size limit only, `const` = nothing changes (D.064);
  `match` the form, `switch` an alias, `else if` for 2-3 checks (D.065)
- 49.3 done: the spec and grammar - 17 feature lines; D.060 corrected; the spec summary fixed
- 49.4 done: the concurrency files - 7 feature lines, D.066-D.075; clash C.009 open
- 49.5 done: the settings - 9 feature lines, D.076
- C.009 settled: a thread using two or more resources gets a group service (D.077)
- 49.6 done: Notes, FutureFeatures, the archive - 11 feature lines, D.078, D.079; clash C.010 open
- C.010 settled: no `.move()` or `Unique<T>` - assigning moves (D.080)
- 49.7 done: the code - 4 feature lines, D.081; old GC / Unique text fixed; 48.8 releases `Unique`

## TASK 32: Classes and interfaces - COMPLETE (2026-11-01)

User (2026-10-28): "code to an interface, not a concrete type" - the principle has a name:
**"Program to an interface, not an implementation"** (the Gang of Four's *Design Patterns*,
1994); in SOLID it is the **Dependency Inversion Principle** (the D). Java's
`List<String> names = new ArrayList<>()` is the classic example. `foreach` works on anything
that implements a `Collection` interface (Java: `Iterable`). An array has one fixed
implementation; a `List` has a default implementation (never null) and can be given another.

Already decided (FEATURES 32): objects by reference, value types copied; `inherits` (alias
`extends`) for classes; interface names need no `I` prefix; several constructors;
`this(...)`; a circle of constructors is an error; class objects can be null (30.2).

**Decisions (user, 2026-10-28):**
1. `implements` is written out - clear and familiar (Java, C#)
2. Default methods in an interface (a method with a body): built now, as a setting, **off by
   default** - `[interfaces] default_methods = false`
3. A struct does **not** implement an interface - it only holds values. But a struct can
   build on another struct: it gets that struct's fields and adds its own (below)
4. Collection implementations (which `List` / `Map` kinds besides the defaults): a mini-task
   of its own - study Java's and other languages' collections, pick the best cases. They
   live in Fusion modules (fusionlib), not in the compiler; a few core ones are built in
   (arrays, List, Map)
5. Freeing objects: when it goes out of scope, like Rust (the default) - **and** reference
   counting: an object is freed when the last reference to it goes (at the end of the scope
   of the last variable holding it). The basics now; Task 38 continues (Weak for cycles, ...)
6. **Testing rule from now on: test with and without null checking** - a null without a check
   is a NullError that a `catch` handles; with `?.` the code runs on (CLAUDE.md)

**Classes and interfaces (proposed syntax):**
```
interface Shape                          // a contract: what, not how
    float function area()

class Circle implements Shape
    float radius
    constructor(float r)
        radius = r
    float function area() : 3.14159 * radius * radius

void function report(Shape s)            // coded to the interface: any Shape works
    print("{@1}", s.area())              // s null: a NullError (catchable)

void function report2(Shape s)           // the same, with null checking
    print("{@1}", s?.area())             // s null: area() is not run; prints null

List<string> names                       // List is an interface: the default implementation,
                                         // never null
foreach (string n in names)              // anything that implements Collection
```

**32.8 (structs building on structs) - DONE 2026-10-29:** its plan and decisions are in
task/taskSummaryArchive.md (Task 32.8); `typeOf` and converting back are in 32.7 below.

**Sub-tasks (order):**
- 32.1 Methods on structs (`p.move(1, 2)`); `[structs] functions` setting (default off -
  decided 2026-10-24)
- 32.8 Structs building on structs (`implements`), same-name fields, printing a whole struct
- 32.2 Classes: fields, methods, constructors (several, `this(...)`), objects by reference,
  null by default, `this`; freed by scope and reference counting (decision 5)
- 30.2 (from Task 30) the null guard: `?.`, `??`, `== null`, NullError - tested both ways
- 32.5 Interfaces: `interface`, `implements` (several), an interface as a type (variables,
  parameters, lists); the object's own method runs (in C: a table of function pointers per
  class); a missing method is a compile error; default methods behind the setting
- 32.4 The `Collection` interface and `foreach` (45.9): arrays, List, Map implement it; a class
  of your own can, and decides its own looping rules
- 32.6 `List` as an interface with a default implementation (never null)
- 32.9 Mini-task: collection implementations - study Java / C# / Rust / Go / Python, choose
  (for fusionlib); the core ones built in
- 32.7 Inheritance: `inherits` / `extends`, `override`, the parent's method; using a parent
  type (user, 2026-10-29): `typeOf(x)` gives the whole chain, top type first - an Employee
  held as a Person shows `Person.Employee` - so the program can decide whether to convert it
  back to an Employee (how the conversion is written: part of 32.7)
- 32.3 Example program (classes, interfaces, structs building on structs, enums)
- **Settings:** `[structs] functions` (32.1, default false), `[interfaces] default_methods`
  (32.5, default false) - into files/fusionSettings.xml when built; showcase updated
- Note: an interface of the program's own with a type parameter (`Repository<T>`) needs
  generics (Task 33); the built-in `Collection<T>` / `List<T>` can come first

**Follow-up answers (user, 2026-10-28):**
1. Names stay case-sensitive - and a setting: `[source] case_sensitive = true` (default).
   false: `name` and `Name` are the same name. Its description warns to choose it with care;
   when off, the compiler lists every group of names that differ only in case
2. No commas: a comma after a struct field (or after a value of a multi-line enum) is
   ignored - people may be used to typing one. A struct is always written over several lines;
   only an enum may be one line, without commas (`enum Light: Red Yellow Green`)
3. `implements` for structs too; `extends` and `includes` as quick-typing alternatives
4. Yes - and every way an object gains or loses a reference must be listed and handled: a
   mini-task of its own (32.10), very important to get right - the catalogue:
   **Object_Lifetime.md** (5 questions there)

**More sub-tasks:**
- **32.0 Settings housekeeping (user, 2026-10-28) - built code, so planned first:**
  - Setting names in **camelCase** (professional look): `tabWidth`, `allowMixed`,
    `allowUnicodeIdentifiers`, `maxNestingDepth`, `stringWarnLength`, `holdCollections`,
    `maxLength`, `autoWidening`, `maxCallDepth`, `waitAtExit`, ... - read **case-insensitively**
    (`tabwidth`, `TabWidth` work too). The template, loader, docs, tests, showcase, examples
  - `[numbers] overflowWrap` (default false) takes over arithmetic wrapping from `[safety] mode
    = "unsafe"`
  - `[safety] mode`: `safe` (default; `normal` still accepted), `strict` (warnings become
    errors), `unsafe` (the whole project - memory / assembly; nothing more yet). The old
    `mode = "unsafe"` that wrapped arithmetic: a clear error - "now `[numbers] overflowWrap =
    true`"
  - Answers (user, 2026-10-28): `_` may be used and is ignored (a reading aid some people
    prefer) - `tab_width`, `tabWidth`, `TABWIDTH` are the same; new files are written in
    camelCase. `strict`: every warning becomes an error. Approved - build it now
- **32.2 plan (2026-10-30, third version - answers in; truth tables in Classes.md)** - the
  rest of a class (interfaces 32.5, inheritance 32.7 and `?.` 30.2 stay their own sub-tasks):
  - **32.2a Visibility:** class fields private, functions and constructors public by
    default; a class always has a default constructor. Module level: structs, classes and
    enums public by default, functions and module variables private (Classes.md section 1)
  - **32.2b Constructors:** several, chosen by the arguments; `this(...)`; a circle is an
    error; a private constructor is used only inside the class - forms A, B, C and its
    methods (section 2)
  - **32.2c `static`:** forms A (direct), B (self set-up - its own field, reads statics
    already set up), C (`static { }` - any static); A, then B, then C; classes set up by
    dependency, found by following what the set-up names until nothing new; a circle is a
    compile error showing the whole chain (`Car -> Engine -> Parts -> Factory -> Car`: "Factory
    can't use Car - Car is still being set up"); before `main`; freed last; static methods,
    plain statics (section 3)
  - **32.2d Form B on any variable:** a local, a field, a static (section 4) - its block
    changes that variable only
  - **32.2e `readonly` parameters** - done (plan in task/taskSummaryArchive.md)
  - **32.2f Printing an object:** the class name with a warning until ToString (32.5) -
    section 6
  - **32.2g** the `null == null` bug (gives false)
  - **With 32.5 (interfaces):** `ToString`, `Default` (never null - the object made when
    declared, its constructor may be private; section 5), `Cloneable` / `clone()`, copies of
    objects, nocopy / noshare
  - **Tests:** each table row in Classes.md; with and without null checks (4b); the lifetime
    trace for statics (freed last) and the set-up order
  - **Settings:** none
- 32.10 (object lifetime) - DONE 2026-10-30: its plan and answers are in
  task/taskSummaryArchive.md (Task 32.10)
- 32.11 `[source] case_sensitive` (default true); off: the compiler lists names that differ
  only in case
- 32.12 Commas after struct fields / multi-line enum values are ignored
- **Settings (added):** `[source] case_sensitive`

#### The rest of Task 32 - plan (2026-10-31, approved with the answers below)

- **Answers (user, 2026-10-31):**
  - Q1 a cast is written in front: `Shape shp = (Shape)aCircle` - fails when aCircle isn't a Shape
  - Q2 yes; Fusion's rule: favour composition over inheritance
  - Q3 a `Collection<T>` interface in Fusion's words, starting from Java's (below)
  - Q4 Fusion's own collections never change while looped; a class of your own may, only
    with `[collections] allowChangeWhileLooping = true` (default false - blocked)
  - Q5 always a compile error where it can be seen, else a run-time error
  - Q6 yes, several: `interface D implements A, B, C`
  - Q7 yes - 32.9 moves to Task 43
  - Q8 yes - a copy is usually a new default object, each field set byVal from the original

- **One mechanism under it all:** each class gets a table in C (its name, its parent, its functions)
  - every object points to its class's table
  - a call through an interface or a parent type looks the function up there (as C++ / Java do)
  - the same table gives `typeOf(x)` and `x is Circle` while the program runs
- **32.5a Interfaces:** `interface Shape` with function signatures only
  - `class Circle implements Shape, Printable` - several; a missing function is a compile error
  - an interface as a type: variables, parameters, results, List / Map elements
  - the object's own function runs; with and without null checks (Rule 4b)
  - `interface D implements A, B, C` - an interface building on several (Q6)
  - default methods behind `[interfaces] defaultMethods` (default false - D.006)
  - casting written in front: `(Shape)aCircle`, `(Circle)shp` - a compile error where it can be
    seen, else a CastError; `x is Circle` tests first (Q1)
- **32.5b The built-in interfaces**
  - `ToString`: `string function toString()` - used by print, `"{x}"`, format, a struct's field (D.043)
  - `Default`: a constructor with no arguments; a variable of the type is never null (D.010)
  - copies of objects: `byVal obj` / `copy(x)` - a new default object, each field set byVal (D.033, Q8)
  - `nocopy` / `noshare` fields (D.034); `Cloneable` + a written `clone()` - needed only with a `nocopy` field (Q8)
- **32.7 Inheritance:** `class Manager inherits Employee` (`extends` as quick typing) - one parent only
  - Fusion's rule: favour composition over inheritance - docs and examples hold an object first (Q2)
  - the parent's fields and functions; a Manager is used where an Employee is expected
  - replacing a parent's function needs `override`; `sealed` stops it; `abstract` class / function (Q2)
  - `protected`: the class and its children
  - `super(...)` on the child constructor's first line, `super.drive()` for the parent's version (Q2)
  - `typeOf(x)`: the chain, top type first - `Person.Employee.Manager`
- **32.4 + 32.6 Collections as interfaces**
  - `Collection<T>` (Q3, from Java's): add, remove, length, isEmpty, contains; addAll, removeAll,
    keepOnly (Java's retainAll, kept as an alias), clear - see the open points below
  - `foreach (string n in names)` (45.9, D.049); a class of your own implements `Collection<Person>`
  - changing the looped collection: Fusion's own never; your own only with
    `[collections] allowChangeWhileLooping = true` (default false) - D.058, Q4
  - open points (before 32.4): how `foreach` walks a collection of your own (an iterator?); which
    parts arrays (grow only at the end) and Maps (keys and values) implement
  - `List<T>` is an interface with a default implementation, never null (32.6)
- **32.14 List / Map options in form B:** `noDuplicates()`, `noNull()`, `readOnly()` (after the set-up)
  - breaking one: a compile error where it can be seen, else DuplicateError / NullError / ReadOnlyError (Q5)
- **32.11** `[source] caseSensitive` (default true); false: the compiler lists names that differ only in case
- **32.12** A comma after a struct field or a multi-line enum value is ignored
- **32.9** The study of collection kinds - moved to Task 43 (43.5)
- **32.3** An example program: classes, interfaces, inheritance, structs, enums
- **Order:** 32.5a, 32.5b, 32.7, 32.4 + 32.6, 32.14, 32.11, 32.12, 32.3 - each shipped on its own
- **Settings:** `[interfaces] defaultMethods` (false), `[source] caseSensitive` (true),
  `[collections] allowChangeWhileLooping` (false) - into fusionSettings.xml when built
- **Tests:** a truth table per sub-task in Classes.md (Rule 4c); each row a test; with and without null checks

---

#### Task 51.5a Bring files/spec/100-Concurrency.md up to date - COMPLETE (2026-11-11)

- 51.5a Bring files/spec/100-Concurrency.md up to date (user, 2026-11-10) - approved; step 1 done 2026-11-10
	Why: the section was written before Task 42; Concurrency.md, Service.md and many decisions came after.
		Its note says "where they differ, they win" - the file should say what holds today instead
	Settings: none new - the concurrency settings already decided (001-TomlSettings "Decided, not built")
		are listed in it, not changed
	Step 1 Gather - the sources, read by grep and heading, not whole (Rule 8):
		Decisions.md - every CON / THR line, the D rows they point to (and MEM rows about threads)
		files/FEATURES.md Task 42 (42.1-42.33), 48 (threads side), 56 (check interrupt)
		files/Concurrency.md (1,745 lines: terms, traps, ideas, other languages) - headings, then the parts
			marked decided
		files/Concurrency_Traps.md (overview tables), files/Service.md (the `service` reference)
		files/Ownership.md (moving across threads), files/Object_Lifetime.md where it touches threads
		files/FutureFeatures.md "Threads, Schedulers and Services" (line ~6080)
		files/showcase/Fusion_showcase.fusion and Fusion_template.fusion - the concurrency tags
		files/spec/001-TomlSettings.md - [threads], [concurrency], [hotpath], [collections] rows
		Notes/ ChatGPT files - only as questions to check, never as decisions (limited knowledge of Fusion)
		The output: a working list in this file - one line per item: status, the rule, its source
	Step 2 Clashes and gaps - e.g. the spec's "Approach 2: shared memory (traditional)", its Mutex /
		lock examples and async / await against "manual locking is a last resort" and services; each one
		either already decided (cite it) or a Q.NNN in OpenQuestions.md
	Step 3 Show the user: the list, the questions, and the outline - proposed:
		Status and where the design lives (links)
		The goal (a million requests, no data races by construction, freezes become errors)
		The model: a resource becomes a service - callers send, one writer, the mailbox
		Service forms: basic, shared, file, database, hot path (42.21-42.24, 42.31)
		Threads: starting one, the pool, schedulers, priority
		Ownership across threads (moving, `shared`, readonly)
		Traps prevented and how (table from Concurrency_Traps.md, short)
		Interrupts and shutdown (42.26, 42.27, 56.5 check interrupt), transactions (42.29)
		Settings (the table from 001), what is built today, what is still open (Q.NNN)
		A contents list; where a design doc has the detail, link to it instead of copying
		No line limit for now (user, 2026-11-10): gather everything first, decide on a split after
	Step 4 Rewrite; Step 5 Decisions.md / showcase in step, check, ship
	Step 1 - the inventory (2026-11-10). Status: BUILT / DECIDED (an ACTIVE decision) / PLANNED (a
		FEATURES task, agreed) / DESIGN (being planned) / IDEA / POSTPONED / OLD (spec text no decision
		covers). Sources: Dec = Decisions.md, F = FEATURES, Conc = files/Concurrency.md, Svc =
		files/Service.md, Own = files/Ownership.md, Traps = files/Concurrency_Traps.md, FF = FutureFeatures
		BUILT in the compiler today: only words - `service`, `go`, `async`, `await`, `Unique`, `Shared`,
			`Weak` are keywords (src/lexer/keywords.py); `<-` read by the lexer; nothing parsed or run
		The goal (CLAUDE.md, F 42): a million requests on one machine, many cores; no data races by
			construction; deadlocks / freezes prevented by rules, any that slip through a clear error; no
			slowdown; small memory / CPU footprint; manual locking a last resort
		Principles P1-P11 (D.075, Traps): P1 resource as service, P2 one thread one resource, P3 the
			hierarchy decides, P4 every wait has a deadline, P5 owned threads, P6 bounded mailboxes, P7 the
			service owns its schedule, P8 weighted turns, P9 services never block on each other, P10 visible
			concurrency, P11 one writer - DECIDED
		The service - version one (F 42.0, Conc 3.11, Svc "The five rules"):
			`service` reserved (D.024) - DECIDED
			five rules: one owner; each call one step (D.067); anything read out a copy; handles shared;
				the compiler picks plain variable / atomic / mailbox on a shared pool, never a thread per
				service (CON.013) - PLANNED
			calls wait in order; `async` at the call to not wait; not re-entrant (D.068, CON.014) - DECIDED
			`service(x).run { }` - several steps as one (CON.015) - PLANNED
			a timeout = the caller stopped waiting; a request ends completed / failed / timed out /
				cancelled (CON.016) - PLANNED
			made by a parent thread, outside loops (a class field or function variable); a warning when
				no other thread uses it (D.066) - DECIDED
			`service <type> <name>` - `service int counter = 0`, `service Car honda = ...` (F 42.1) - PLANNED
			version one settings: Mailbox, WhenFull, Timeout, final (Conc 3.11); a cost prototype first
		Settings (F 42.2, 42.14, 42.11; Svc; 001-TomlSettings):
			`service(x).X = ...` only from the creating thread (F 42.2) - PLANNED
			prime: Mailbox 12, WhenFull WAIT, Timeout, final, Scheduler IMMEDIATE, Priority "5.4.1",
				Rule HIERARCHY, WorkerThreadType AUTO, ThreadPool, run - PLANNED (D.069, D.070)
			Priority "5.4.1": weighted turns, spread through the cycle, unused turns passed on (F 42.14) - PLANNED
			full mailbox: the sender waits or gets QueueFullError; a hot path never waits (D.070) - DECIDED
			every wait has a timeout, defaults per resource kind (D.071; values to confirm F 42.8, Conc 3.7)
			which value wins: built-in < fusion.toml < program defaults < service(x) in code (F 42.6)
			settings that fit the machine, levels from MIN (F 42.6, CON.011) - DESIGN
			secondary settings: Coalesce, BatchSize, ... the 42.11 list - POSTPONED (after version one)
			durations `500ms`, `5s`, `2min`, `1h` = int ms; hot path `ns`, `us` = long ns, never mixed (F 42.16)
			fusion.toml: [concurrency] autoService on / warn / off, readers parallel / inTurn,
				resourceAsService true; [concurrency.defaults]; [threads] enabled; [collections] threads,
				sharedThreads; [hotpath] ... (001-TomlSettings "Decided, not built")
		Ownership across threads (Own 5-7, Conc 3.13, Svc "Ownership in a service"):
			S1-S10: the worker the only writer; the service owns, a request borrows; nothing escapes a
				request (byVal out); readers in parallel; temporary services; into a request borrowed /
				moved / copied; a group service for two or more resources; plain counts inside, atomic
				only for handles (D.018); the thread-boundary check; the Service interface - PLANNED (F 42.18)
			temporary service: two or more threads use one variable - the compiler makes service(x), the
				threads borrow it, one call at a time, ownership comes back after (D.017, F 42.19) - DECIDED
			send / sync: send moves a value to another thread; sync = through a service; never written,
				worked out by the compiler (D.028, F 42.22, Own truth table 5) - DECIDED
			group service: a thread using two or more resources - written (`service(a, b) group`) or made
				by the compiler; no thread holds two separate services (D.077, F 42.3, 42.20) - DECIDED
			collections used by two or more threads: a temporary service; [collections] threads picks
				the worker (D.057, F 42.17) - DECIDED
			`shared` keyword - POSTPONED until a real need (D.106)
		Service forms and interface:
			`interface Service<T>`: send, fetch, start, stop, state, waiting; BasicService, SharedService,
				FileService, DatabaseService, HotPathService (CON.005, F 42.21) - PLANNED (needs 32.5)
			service classes `service class X { }` - each method one step (F 42.3b) - PLANNED, after v1
			resources (files, sockets, pipes, databases) are services by default; direct only in unsafe
				(D.072, F 42.5) - DECIDED
			`final` clean-up; leaving scope releases every resource (F 42.4) - PLANNED
			hot path: `hotpath` functions (H1-H9 checks) and `hotpath service` (T1-T8, a pinned thread
				that never sleeps) (D.019, F 42.23-42.24) - DECIDED / PLANNED
			forms by situation, auto lanes, thread limits, buffers and named channels (F 42.31) - IDEA
			request order by a sequence number, not time (F 42.32) - IDEA
		Threads and scheduling:
			every thread: ID, parent, hierarchy key; the hierarchy decides who gets a resource (CON.018,
				F 42.7, 42.9, Conc 3.3 A-B) - PLANNED; the Thread class - DESIGN
			the OS scheduler by default, a Fusion scheduler for advanced use (D.073) - DECIDED
			custom schedulers / rules / priorities: one method per class (Svc, F 42.9, 42.15) - POSTPONED
			`go f(x)` - run on another thread (CON.012) - DESIGN; capture list `go.run(...)` - IDEA (FF 1)
			`{ }.scheduler(x)` on a block (FF 1) - IDEA
			reads / writes told apart; a database with its own threads (FF 3) - IDEA
			a block that can't sleep or be interrupted; safe points (F 42.26, FF 2) - DESIGN
			interrupts checked in loops (CON.012); `check interrupt(signal, data)` (F 56.5) - DESIGN
			shutdown always handled: services and loops close what they hold (F 42.27, FF 4) - DESIGN
			a Transaction interface: commit OK / FAILED, rollback (D.120, F 42.29) - DESIGN
			an identity (GUID) for everything (F 42.28) - IDEA
			cluster threads over several servers (CON.009, F 42.12) - POSTPONED
		Checks and tools:
			trap checks: warnings by default, errors when fusion.toml says so (D.074, CON.019, F 42.10)
			P9 checked across modules (F 42.13) - PLANNED
			the thread view in the editor (F 36.6); memory budgets, run-time diagnostics (FF 5) - IDEA
		Explaining it: compare with the actor model (F 42.30); text boxes for people and AIs, diagrams
			(F 42.33) - PLANNED
		Old spec text (100-Concurrency.md today) - no decision covers it, or it goes against one:
			"Hybrid model: message passing and shared memory"; "Approach 2: shared memory, must use
				mutexes" - OLD
			"Try-with-resources: the compiler adds locks automatically, orders them" - OLD (replaced by
				services and P1, P2?)
			Threading hierarchy System > Process > Pool > Thread > Task > Channel - OLD (CON.018 means
				the thread family tree)
			"Async/await for I/O"; the Async section's "thread-safe collections, atomic operations,
				lock-free structures" - OLD
			"Thread interrupts checked at end loop automatically" - OLD, now `check interrupt` (56)
	Step 2 done 2026-11-10: the user answered all 9 (provisional) - spec 100 section 6, 3.14-3.17,
		PROPOSED D.125-D.131, 42.34-42.40; 5 small questions (a-e) left in section 6. Next: step 3
	Step 2 preview - clashes and gaps found (to settle or turn into Q.NNN):
		1 `Mutex` / `using lock { }`: the showcase tags it [designed]; Conc section 1 explains it; the goal
			says manual locking is a last resort - is it in Fusion at all (unsafe only? not at all?)
		2 Channels (`Channel<T>`, `<-`): CON.012 [DESIGN] and the showcase - still wanted next to services,
			or replaced by `service(s).send(x)`; F 42.31 mentions named channels
		3 `async` / `await`: D.068 has `async` at the call (don't wait for a service); the showcase has
			C#-style `async function` + `await` - one model or both
		4 Traps line on arrays ("an array's add / remove takes an implicit atomic lock") - replaced by
			D.057 (a temporary service); Concurrency_Traps.md to fix
		5 Own truth table 5: "string copied (immutable)" - strings can change in place since 29.1;
			still copied, the word "immutable" to fix
		6 The showcase section 18 "Concurrency (no task yet)" - Task 42 exists; no `service` in it at all
		7 "Try-with-resources: the compiler orders locks" vs P2 (no thread holds two resources) - drop
			lock ordering
	2026-11-11: steps 3-5 done - D.125-D.132 stay PROPOSED; parallel for -> 42.41; one file for now; the showcase -> 42.40; the earlier spec text removed

#### Task 51.5b Split files/FutureFeatures.md into files/future/ - COMPLETE (2026-11-13)

- 51.5b Split files/FutureFeatures.md (6,360 lines, 41 sections) into files/future/ - PLAN approved 2026-11-13; 6 files per step (user)
	Settings: none
	Where: a new folder files/future/ next to files/spec/ - the same shape: index.md (a table: file, what it
		holds, its status), files NNN-Topic.md numbered in tens by area; files/spec/ stays the language as
		decided, files/future/ the ideas not decided or scheduled yet
	How each file is made (as the spec split):
		The text moved as it is (git keeps the old file); headings one level up; emojis taken out of the
			headings (they spoil the links); a contents list when over ~200 lines
		Long paragraphs split into bullet points (one point per line), the wording kept
		A Status line at the top: the FEATURES task / Decisions.md line that covers it now, or "idea - no
			task"; text a later decision replaced is marked, not deleted
		No line limit for now (as 100-Concurrency) - a file over ~300 lines is listed below; split later if wanted
	files/FutureFeatures.md becomes a stub: a table "old section -> new file", so the 29 references to
		`files/FutureFeatures.md "Section"` in other files still lead somewhere; references updated as they
		are met, not all at once
	tools/doc_nav.py learns files/future/ (the same navigation line as the spec); Main.md, CLAUDE.md
		(Rule 8 "FutureFeatures ~6,000 lines") and files/spec/index.md (a link to files/future/) updated
	Three files per step, check, ship - as the spec
	The proposed files (old lines in brackets):
		000-Overview.md            the old overview, implementation priority, checklist, related files, timeline,
		                           success criteria, discussion points (2026-09 planning - marked historic)  ~130
		010-IDEModule.md           fusionlib.IDE: proposed module + its complete API                      ~270
		011-IDEProjects.md         IDE module enhancements: the project integration system               ~257
		012-IDEOverlays.md         code quality overlays: overview, features 1-4 (inverted if, thread view,
		                           profiling, duplicate code)                                            ~313
		013-IDEOverlays2.md        features 5-7 (naming quality, nested loops, nested control flow)      ~280
		014-IDEOverlaySettings.md  overlay configuration, IDE architecture, benefits                     ~140
		015-WebServers.md          notes on web servers (what a server does, its layers) - found inside the
		                           overlays section, not about overlays                                  ~290
		020-Settings.md            the settings system's module placement, configuration file formats    ~236
		030-LibraryLayout.md       module count, standard library organisation, every planned module's name,
		                           additional ideas                                                      ~151
		031-Regex.md               the regex fluent API + the planned regex module                       ~285
		032-DomainPackages.md      game engine, physics, ECS, shaders, NumPy-style numerics, Pandas-style
		                           data frames                                                           ~110
		033-Currency.md            the Currency module + fixed-point decimal and `Currency` sugar        ~374
		034-DataFormats.md         the data formats module (JSON, XML, TOML, YAML, INI, MD)              ~43
		035-HIDL.md                HIDL hardware testing ideas from Maia                                 ~31
		040-CrossLanguage.md       cross-language compilation + self-hosting considerations              ~140
		050-Imports.md             multi-import and parameter syntax                                     ~275
		060-Comments.md            enhanced comments: `'` at line start, `'''` blocks, summary, notes    ~285
		061-CommentHighlighting.md language-specific highlighting in `'''` blocks                       ~272
		062-CommentLevels.md       comment levels 0-5 and coding hints (developer experience)            ~290
		070-NamingRules.md         option strict naming: context, minimum name length                    ~181
		071-NamingExceptions.md    loop counters, generic type names, scope, errors, levels, IDE         ~354
		080-Arrays.md              advanced array declaration syntax                                     ~172
		081-Strings.md             mutable / fixed strings, templated fixed strings, string pooling      ~134
		090-Unsafe.md              unsafe mode enhancements                                              ~231
		100-CLI.md                 the CLI tool suite: overview, commands, plan, architecture, questions ~170
		101-CLICommands.md         each command's specification                                         ~338
		110-SymbolIDs.md           the symbol-ID system (compiler infrastructure)                        ~301
		111-Identity.md            an identity for everything: a GUID per name                           ~67
		120-Threads.md             threads, schedulers and services: notes                               ~119
		130-FarFuture.md           far future: traits from variables, types made while running, DLC     ~96
	Over ~300 lines: 012, 033, 071, 101, 110 - one topic each; split later if wanted
	Steps: 1 approval of this list; 2 the folder, index.md, doc_nav, the stub (first 3 files);
		3 three files per step; 4 the references and 51.6 the link check
	2026-11-13: done in 5 steps of 6 files (user); 31 files + index.md; FutureFeatures.md a table of where each section went

#### files/taskSummary2.md cleared (user, 2026-11-13) - everything it held, verbatim

The working file now keeps only the active plan. What it held before, including the Task 48 plan
(48.10-48.12 still open in FEATURES) and the working notes:

# Fusion - Working File (active task plans)

**What this file is (Task 22, 2026-10-09):** only the task being worked on now - its detailed
plan, the next action, and the latest session note. Keep it small: it is read often.
- Status of every task and feature: `files/FEATURES.md` (`[ ]` open, `[DONE]`, `[POSTPONED to ...]`)
- Finished tasks and sub-tasks, old sessions: `task/taskSummaryArchive.md` (verbatim)
- Not-started task write-ups: `task/taskBacklog.md` (verbatim)
- Rules (plan first, no emojis in code, ...): `CLAUDE.md`

---

## Current status (2026-10-11)

**Task 18 (core language foundation) is COMPLETE** and archived (plans, notes and the
files/FEATURES.md detail are in `task/taskSummaryArchive.md`). Task 10.2 is met.

---

## Current plan: the roadmap (files/FEATURES.md, renumbered 2026-10-11)

Done tasks keep their numbers; open tasks were renumbered from 25 into three phases (the
approved plan is archived). Phase 1 = 25 enums, 26 error handling, 27 semantic contract and
safety (bounds checks, the three-block-style check), 28 self-hosting test run.

---

## TASK 46: `let` / `var`, `match` as a value, `write` - COMPLETE (2026-10-29)

Plan and answers: task/taskSummaryArchive.md. Tests: tests/test_let_var_match.py.

## TASK 51: Documentation clean-up - PLAN (2026-11-07, approved; 51.1-51.4 done; the 6 open whys answered - follow-ups in Task 52)

Settings: none. Source: user 2026-11-07, files/DocumentationSystemProposal.md (our formats kept)

- 51.1 Move the root files into files/ (git mv - history kept)
	- Stay in the root: CLAUDE.md, README.md, Decisions.md, main.py; new: Main.md, OpenQuestions.md; .gitignore (git needs it)
	- To files/: FEATURES, SYNTAX_REFERENCE, taskSummary2, Arrays, Classes, Concurrency, Concurrency_Traps,
		Nullable_Values, Object_Lifetime, Ownership, ASTs, FutureFeatures (+ Add Later, Caution), OtherFusionLanauge,
		Fusion Ecosystem Map, TestDriven..., dbcontext, fusion-devcontainer, notes, DocumentationSystemProposal, files/requirements.txt
	- check.py and pytest.ini stay in the root (user); fusion.icon -> icons and Images/
	- The old scripts test_const_*.py (4) and test_verification.fusion / .c / .exe -> debug/ (user)
	- Code: check.py (FEATURES, SYNTAX_REFERENCE, taskSummary2 paths), tests/verify_examples.py, tools/patch.py,
		tests/test_check_tool.py, tests/test_decisions_file.py; comments naming files/Classes.md / files/Ownership.md -> files/...
	- Docs: CLAUDE.md (paths, rules), README.md links, examples/CLAUDE.md, the skill; backtick names updated by a script
	- Done when: python check.py all [OK]; ship
- 51.2 Decisions.md (our format stays)
	- A short "Why" column in the decision table - one phrase from the design docs; none invented (blank = ask)
	- A PROPOSED status: Claude may add a row; only the user makes it ACTIVE; check.py accepts it
	- Only decisions made are kept - no superseded rows (a replaced one is removed, as now)
- 51.3 OpenQuestions.md next to Decisions.md: one line per open question (from FEATURES "Open (user)" lines and
	the design docs), each with where it belongs; answered -> removed, the answer goes to Decisions.md
- 51.4 Main.md in the root: what Fusion is for + a map of every file (the "Where things are" table moves there from
	CLAUDE.md; CLAUDE.md points to it)
- 51.5 Navigation in every split file (user, 2026-11-08 - mockup in Notes/showcase): a top and bottom line
	`[< previous](..) | [Main](../../Main.md) | [next >](..)`; files/spec/index.md links every file in order;
	Main.md's paths become links; a long file gets its own contents list; tools/spec_nav.py writes the nav lines
- 51.5 The spec's files (proposed 2026-11-08 - waiting for approval); numbers in tens leave room; lines = spec lines today
	- One file per step (user): cut the section out of files/fusion-language-spec.md, add the nav lines, check, ship;
		the old spec keeps a line "moved to files/spec/NNN-...md" until it is empty, then it is removed and every
		reference (19 files) points to files/spec/index.md
	- Nav line, top and bottom: `[< prev](..) | [Main](../../Main.md) | [Decisions](../../Decisions.md) | [next >](..)`
	- index.md  the list of every spec file, each a link
	- 010-Philosophy.md         philosophy, syntax overview (1-119)                        120
	- 020-SemanticContract.md   the semantic contract (120-192)                             73
	- 030-Types.md              type categories, specs, nullability, variables, constants   200
	- 031-Arrays.md             arrays                                                      87
	- 032-Strings.md            strings                                                     299
	- 033-TypeCasting.md        type casting                                                53
	- 040-Functions.md          declaring, main, block syntax, calling                      272
	- 041-Lambdas.md            lambdas and function values                                 196
	- 042-MultipleReturns.md    several return values, an Error returned                    73
	- 050-Classes.md            class definition, static vs instance, properties            318
	- 051-Inheritance.md        inheritance, static methods and constants                   96
	- 052-Interfaces.md         interfaces                                                  57
	- 060-Structs.md            structs and value types                                     237
	- 061-Enums.md              enums                                                       234
	- 070-ControlFlow.md        control flow                                                334
	- 080-Null.md               null handling                                               112
	- 081-Autoboxing.md         autoboxing                                                  86
	- 090-Memory.md             memory management                                           193
	- 100-Concurrency.md        threading model + async (one home for concurrency)          376
	- 110-Generics.md           generics and templates                                      84
	- 120-Errors.md             error handling                                              242
	- 130-Comments.md           comments and code organisation                              140
	- 131-AutoDocs.md           documentation written from the code                         153
	- 140-Collections.md        collections (as built)                                      132
	- 150-Modules.md            modules                                                     191
	- 160-GameExample.md        a complete game example                                     229
	- 170-Build.md              build, compilation, fusion.toml                             291
	- 180-StandardLibrary.md    the standard library                                        151
	- 181-fusionlib-Core.md     fusionlib: overview + core libraries                        332
	- 182-fusionlib-Extended.md fusionlib: additional libraries                              236
	- 183-fusionlib-IDE.md      fusionlib: IDE and development libraries + summary          217
	- 190-Callbacks.md          callbacks and events                                        35
	- 191-Interop.md            working with other code                                     61
	- 200-ReservedWords.md      reserved words and operators                                222
	- 210-FeaturesSummary.md    the language features summary                               235
	- 220-Comparison.md         Fusion compared with other languages                        208
	- Later (not this task): a topic with a design doc too (Classes.md, Ownership.md, ...) gets one home
- 51.5 Split the spec into files/spec/NNN-Topic.md (100-200 lines each; fusion-language-spec.md is 6,574 lines,
	files/FutureFeatures.md 6,360) - the file list shown to the user first
- 51.6 A link check in check.py (every link and file name in the .md files exists)
- 51.5a Bring files/spec/100-Concurrency.md up to date - DONE 2026-11-11 (detail in task/taskSummaryArchive.md)
- 51.5b Split files/FutureFeatures.md into files/future/ - DONE 2026-11-13 (detail in task/taskSummaryArchive.md)

## TASK 48: Ownership - move, borrow, share - PLAN (2026-11-01; answers below)

Design: files/Ownership.md (R1-R8, truth tables 1-4); decisions D.014, D.025, D.026, D.033, D.080;
the record D1-D49 in Notes/Ownership_Decisions_2026-10-31.md.

- **Approach:** compile-time rules first, run time unchanged
  - 48.1-48.5 are checks in the compiler only; the C code keeps today's counting, so a
    program that compiles behaves as now (no new crash or leak risk)
  - 48.6 then removes the counting where a move proves one owner (the speed gain)
- **New pass:** `src/semantic/ownership.py`, after type checking, one function at a time
  - each variable's state along every path: alive, moved (where, to what), moved on some path
  - `if` / `match`: dead after it if any branch moved it and didn't give a new value
  - loops: a move inside is an error unless each pass gives a new value (run the body twice)
  - `try` / `catch`: moved in the `try` = maybe moved in the `catch` and after
  - `return` / `break` / `continue` end a path
- **48.0 The rules:** files/Ownership.md is the spec; the exact error texts written there with 48.1
  (open question 1 in section 8)
- **48.1 Moving** (Lists, Maps, objects, structs holding them; strings and plain structs copy)
  - moves: `T b = a`, `b = a`, `this.f = a`, `x.f = a`, `list.add(a)` / insert / `m[k] = a`,
    a List literal `[a, b]`, `return a`
  - use after a move: "'a' was moved to 'b' on line 2 - use byVal a for a copy"; `a = T(...)`
    brings it back
  - a struct's field can't be moved out (D.026): `Car c = order.car` is a borrow (48.2)
  - **setting** `[memory] assignment = "move" | "share"`; "share" = today's behaviour, no
    move errors
  - migrate the tests, examples, files/SYNTAX_REFERENCE.md and the self-hosted compiler
    (`check.py --selfhost`) that rely on `b = a` sharing - `byVal` or restructured
- **48.2 Borrowing**
  - passing borrows: `f(a)` - `a` is back after the call
  - a parameter is a borrow: storing it (`this.f = p`, `list.add(p)`) or returning it is an
    error (R5) - but see question A (constructors that keep what they're given)
  - a local borrow: `Car c = fleet[0]`, `for c in fleet`, `List<int> xs = order.items`; the
    owner can't change while the borrow is still used (until its last use - question C)
  - taking out is a move: `removeAt` / `removeLast` / `pop`
  - a lambda can't capture a borrow
- **48.3 At the call:** `show(readonly acc)`, `f(byVal a)`, `f(byRef a)` - truth table 4; the
  readonly analysis (32.2e, readonly.py) already follows each call; a non-Fusion library:
  a warning
- **48.4** `--interface` shows each public function's result: reads / changes / keeps each
  parameter
- **48.5 `shared`:** POSTPONED (user, 2026-11-03 - D.106): assignment moves, `byVal` copies,
  `byRef` already shares - `shared` waits for a real need
- **48.6** counting removed where a move proves one owner (covers 38.2); leak check and the
  object-lifetime tests (32.10c) must still pass
- **48.7** files/SYNTAX_REFERENCE.md examples (moving, borrowing, shared), a demo program; tests with
  and without null checks (Rule 4b); each truth-table row a test (Rule 4c)
- **48.8** release the `Unique` keyword (D.080)
- **Order:** 48.1 (behind the setting, default "share" while building - question D), 48.2,
  48.3, 48.5, then migrate and switch the default to "move", 48.4, 48.6, 48.8, 48.7 - each
  shipped on its own
- **Settings:** `[memory] assignment` ("move" default | "share") - into
  files/fusionSettings.xml, project_config, showcase [built] when 48.1 lands
- **Answers (user, 2026-11-01):**
  - A. Worked out: a function whose body keeps a parameter takes it - the call moves the
    argument (like `list.add`), `--interface` shows it; no new word (D.100)
  - B. A struct made locally moves as a whole, so ownership works the same everywhere;
    `byVal r` copies it and clones its object; `byRef r` borrows it (D.097 updated)
  - C. A local borrow freezes its owner until the borrow's last use (D.101)
  - D. Build with "share" as the default; switch to "move" once everything is migrated (D.102)

- 48.1 done: src/semantic/ownership.py - each variable's state on every path (moved, maybe
  moved, the loop's earlier pass); runs only with assignment = "move"; the C code unchanged.
  Under "move" today: 14 errors in 8 programs (FEATURES 48.9); `Circle c = (Circle)first`
  moves `first` too - worth a look at 48.2 (a cast back to the class could be a borrow)
- 48.2 done: ownership.py - kept parameters found across the calls (D.100), local borrows and
  for loops freeze their owner until the last use (D.101), R4, R5, no field / element moved out;
  the readonly analysis' core is shared (`changed_parameters`). Under "move": 18 errors in 8
  programs (FEATURES 48.9). Taking an element out waits for a `removeAt` that returns it
- User (2026-11-02): `this` always borrowed - correct for now, review with working programs
  (D.103); a cast moves, back to the class too, unless byVal / byRef is written (D.104)
- 48.3 done: `f(readonly a)` parsed (PassingExpr.is_readonly), checked in every mode by
  readonly.py `check_readonly_calls` (two errors, truth table 4); byRef on objects; move-mode
  lending rules in ownership.py. Library rows postponed to 39.3. Fixed on the way: '.' on a
  null object inside a called function didn't make it "can fail" - the caller's catch was skipped

## TASK 32: Classes and interfaces - COMPLETE (2026-11-01)

Plan and answers: task/taskSummaryArchive.md. Example: examples/classes_demo.fusion.

## TASK 31: The settings file in four formats - COMPLETE (2026-10-28)

fusion.toml (default), fusion.yaml / .json / .ini; the master template files/fusionSettings.xml;
a new fusion.toml when there is none; `[project] fusionSettingFormat` changes the format (.bak kept).
31.5 (enforce [safety] / [backend]) and 31.6 (config.fusion) postponed. Plan: task/taskSummaryArchive.md.

---

## TASK 30 (reopened 2026-10-28) - COMPLETE

Null enums (30.11), `case null` and `break` ending a match (30.12), `fall match` (30.13).
Plan: task/taskSummaryArchive.md.

---

## TASK 30: Nulls, number conditions, conditional operator - COMPLETE for now (2026-10-27)

The statement-end bug fix (30.0), the null model (30.1, files/Nullable_Values.md), `.len` / `.length`
(30.8), `(c) ? a : b` (30.7), `[conditions] numbers` (30.9), docs (30.6). Postponed: 30.2 / 30.3
(the `?.` guard and nullable settings) to Task 32, 30.10 (empty arrays) to Task 45. Plan:
task/taskSummaryArchive.md.

---

## TASK 29: Strings - COMPLETE (2026-10-27)

s[i] = c (29.1), fixed strings = const (29.2), string templates `template string greet =
"..."` (29.3), examples and docs (29.6); 29.4 pooling postponed to Task 38, 29.5 secure
strings postponed (fusionlib.Crypto). Plan: task/taskSummaryArchive.md.

---

## TASK 44: Lessons from the self-hosting test run - COMPLETE (2026-10-26)

Long lines inside ( ) [ ] (44.3), `end` / `var` as names and `_` documented (44.5), fast
text[i] (44.6), module-level variables and constants (44.1), any function as a method
(44.2); 44.4 postponed. Plan: task/taskSummaryArchive.md.

---

## TASK 28: Self-hosting phase 1 - the test run - COMPLETE (2026-10-26)

A Fusion compiler written in Fusion (selfhost/, ~3,500 lines) builds all 18 tier 1 programs;
each prints what the Python-built one prints, leak-free (`python check.py --selfhost`).
Report: task/selfhost_report.md. Plans and notes: task/taskSummaryArchive.md.

---

## TASK 23.9: Fusion_showcase.fusion - COMPLETE (2026-10-23)

files/showcase/Fusion_showcase.fusion + fusion.toml: every feature tagged [built] /
[designed] / [idea] / [rejected] with a one-line description. Plan: task/taskSummaryArchive.md.

---

## TASK 27: Semantic contract and safety - COMPLETE (2026-10-17)

Bounds checks, three block styles, overflow / wrapping / unsafe mode, endless recursion,
interaction tests, changing a collection while looping, the contract (spec "The Semantic
Contract"), int to float ([numbers] auto_widening, 27.2f). Plan: task/taskSummaryArchive.md.

---

## TASK 26: Error handling - COMPLETE (2026-10-16)

Error values, functions that can fail, capturing, bubbling, try / catch / finally / throw,
every built-in failure catchable, `[errors]` switches, examples/errors_demo. Part 2 (26.7-26.13):
implicit errors, untyped capture, custom error types, err.kind, match on error types, typed
catch, Fusion's own error types. Plan and notes:
`task/taskSummaryArchive.md`.

---

## TASK 25: Enums and tagged unions - COMPLETE (2026-10-12)

Plain enums, `match`, enums with data, enums holding themselves, and the expressions
example. Plan and notes: `task/taskSummaryArchive.md`.

---

## TASK 22 (housekeeping) - ACTIVE (user: "do the housekeeping first and the ascii issue first")

Kept under Task 22 until the renumbering is approved.

- 22.8-22.11 DONE (tools; detail archived)
- 16.1 DONE - examples/control_flow
- 22.7a DONE - README reduced to goals + pointers
- 22.7b DONE - spec status lines (Task 22 complete)
- Each one: files/FEATURES.md line, `task/automation.md` row marked Automated, check, commit

---

## Working Notes

### Session 31 (2026-10-09 .. 10-11 - 18.3.5 to 18.5.7)
- Done: 18.3.5 equality, 18.3.5b bool printing, 18.3.6 string library (a-f, masking design
  and build), 18.3.7 type classes / methods, 18.3.8 bytes, 18.4 modules (1-4), 23.7 / 23.8
  (wait at exit, --headless, .fusion preview), Task 24 added (editor support), 18.5 (1-7)
- User preferences saved to memory: as little typing as possible; never change values
  silently
- Task 18 archived (files/FEATURES.md detail too); 3 automation candidates added
- 22.8-22.11 done: check.py --fix-ascii / --ship / --example, tools/patch.py
- 16.1 done: examples/control_flow; map literals noticed missing (files/FEATURES.md Later)
- 22.7a done: README is goals + pointers (554 -> 321 lines); 22.7b waits for the renumbering
- User answered: numbers from 25, classes / generics in Phase 2. ChatGPT review read:
  fixed arrays are not bounds-checked (segfault) -> new Task 27 "semantic contract and safety"
- files/FEATURES.md reorganized into phases and renumbered (22.12); the user asked for 27.1
  (bounds checks for fixed arrays) and 27.4 (one app in 3 block styles -> identical C)
- 2026-10-12: 22.7b done - a status line under each of the spec's 31 major sections; Task 22
  complete
- Task 25 plan approved (all 4 recommended answers)
- 25.2 plain enums and 25.3 `match` done
- 25.4 enums with data done
- 25.5 enums holding themselves done
- Task 25 complete (25.6: examples/expressions)
- Task 26 plan approved (bubble up, capture any call, all built-ins catchable, one catch)
- 26.2 done
- 26.3 done
- 26.4 done
- 26.5 done
- Task 26 complete (26.6: examples/errors_demo)
- Task 26 part 2 planned, 4 questions answered
- Plan updated (default message, match on error types, typed catch now, built-in
  error type list)
- 26.7 done
- 26.8 done
- 26.9 done
- 26.10 done
- 26.11 done
- 26.12 done
- Task 26 part 2 complete (26.7-26.13)
- Task 27 plan approved (bounds always; wrapAdd functions; stack use + max_call_depth; unchecked blocks)
- 27.1 done
- 27.5 and 27.4 done
- 27.2b and 27.2d done
- 27.2c done
- 27.3 done (found: changing a list while looping over it skips elements)
- Task 27 complete; 27.2f done ([numbers] auto_widening, default false)
- 23.9 done: files/showcase (Fusion_showcase.fusion + fusion.toml); user answered: files/showcase/,
  tags built / designed / idea / rejected + one-line description each
- 28.1 done: the subset measured (task/selfhost_subset.md, tools/example_subset.py)
- User: tier 1 is the test-run target; 28.1.1-28.1.3 sub-tasks; 28.1.4 builtins list proposed
- Plan approved (user: 28.1.4, then 28.1.1). 28.1.4 done: files/Builtins.md, generated and
  checked
- 28.1.1 done: run(command), ProcessError, tests, SYNTAX_REFERENCE example
- 28.1.2 done: measured (selfhost/prototype/) - pattern B over bytes is fast; no compiler
  change needed; slow string indexing found (files/FEATURES.md Later)
- 28.1.3 done: runtime/fusion_runtime.h; all 45 examples print the same with it
- 28.1 complete (plan archived)
- 28.2-28.8 planned (files/taskSummary2.md); gap found: no literal { in strings -> 28.1.5
- Plan approved (one walk, leak-free, errors end the program, braces, 28.1.5 first)
- 28.1.5 done: \{ and \} escapes
- User moved the old task-1.x-4.x files to task/archive/ (links updated)
- 28.2 done: the lexer in Fusion matches the Python lexer on all 53 example files; a
  Python compiler bug found and fixed (bare return in void main)
- Slice 1 done: hello_world compiled by the Fusion-written compiler - its C is the Python
  compiler's line for line, the program passes the leak check. Gaps logged in
  task/selfhost_report.md
- Slice 2 done: the parser is complete for tier 1 (all 18 programs parse; --ast); the
  code generator checks types in the same walk; 8 of 18 programs print the same as the
  Python-built ones, leak-free
- Slice 3 done: string ownership (fresh vs borrowed, freed in statement expressions - no
  temporaries), floats / chars / bools, format(), default and named arguments - 12 of 18
- Slice 4 done: fixed arrays, function values / types, lambdas (lifted to C functions,
  named by line + a hash of their text) - 15 of 18
- Slice 5 done: structs, equality across types - **all 18 tier 1 programs print the same,
  leak-free**: 28.3-28.6 done
- 28.7 done: check.py --selfhost - 18/18 the same; 28.8 done: task/selfhost_report.md
- **Task 28 complete - Phase 1 complete** (plan archived)
- The report's six suggestions scheduled as files/FEATURES.md Task 44 (Phase 2)
- User picked Task 44 ("so that it's easier going forward"); plan written
- Task 44 approved (order as planned; globals a setting, on by default; methods: any function)
- 44.3 done: a line break inside ( ) or [ ] continues the line (both lexers)
- 44.4 postponed (user: option A); 44.5 done (`_` was already built - documented; end / var
  ordinary names in both lexers)
- 44.6 done: fast text[i] (a one-entry cache in the run-time, cleared when memory is freed -
  safer than changing the string struct); 52 s -> 0.03 s
- 44.1 done: module-level variables and constants ([modules] variables, default true)
- 44.2 done: any function as a method (p.moved(1, 2)); Task 44 complete (44.4 postponed)
- files/FEATURES.md: every [DONE] task and item moved to task/featuresArchive.md (user, 2026-10-27);
  it keeps only open and postponed ones; check.py --status counts done from the archive
- User picked Task 29; plan written (prefix review + 29.1-29.6, 3 questions)
- Task 29 approved (no m/f/p prefixes, t"..." templates, pooling postponed to 38)
- 29.1 done: s[i] = c (fusion_str_put; copies, literals and callers' strings unchanged)
- Comparison with other languages added to Notes/Program lang Compare.md (user request)
- 29.2 done: const string = fixed (inside const structs / arrays too); spec "Constants"
- 29.3 design: user dropped t"..." - `template string greet = "..."` becomes an internal
  function; option A (local templates expanded where called) + 4b (passed as a function value)
- 29.3 done: src/semantic/templates.py expands every use before analysis; names inside {...}
  now report the string's line (was 1:1); the module loader keeps templates per module
- 29.6 done (examples syntax_string_put / syntax_templates, spec); **Task 29 complete** (29.4,
  29.5 postponed; FEATURES lines and plan archived)
- Task 30 planned (model: `T?` opt-in, narrowing, `??`, `?.` / `?[`, `x!`; 5 questions)
- User answered the Task 30 questions and added notes (in the plan); session closed
- Task 30 design settled (files/Nullable_Values.md): only class objects null; strings / arrays /
  lists / maps never null (nullable settings, default false); ?. guard, ??, number conditions
  "positive" by default; spec updated with every change so far (user request)
- Task 30 started: 30.0 done (a statement must end its line - the int numbers[] bug); plan
  revised to the settled design (30.2 / 30.3 postponed to 32)
- Task 30 answers: 1. both `.len` / `.length` - with and without brackets, `length` is sugar
  for `len`; 3. order OK; 2. explained (numbers in and / or / not) - waiting
- Question 2 answered (user, 2026-10-27): numbers as bool only when the setting allows it
  (on by default - "positive"); only in `if` / `while` conditions (with and / or / not);
  `count == true` follows the setting, `count === true` is false, `bool b = count` always an
  error
- 30.10 postponed to new Task 45 (arrays that grow at the end - user: an empty array is for
  adding to later); files/Arrays.md written (single values, arrays, lists, maps)
- Collections decisions recorded (files/Arrays.md, FEATURES 45 / Later / 42.17, files/Concurrency.md
  3.12): a + b, removeLast / pop, slice / sliceAt, looping while changing, thread safety,
  map keys; slice / splice names - suggestions in files/Arrays.md section 7, user to pick
- More collections decisions (user): copyPart (slice as sugar), sliceAt end included, A + B +
  C + D, foreach (no add / remove - compile error), lists / maps shared threads (10) by
  default; CLAUDE.md naming rule. Then: positions from 0; maps combine with add() (same key:
  replace by default, a map setting); foreach (Type item in c); Collection interface (32.4);
  lists allow duplicates, maps don't
- 30.8 done: .len / .length with or without brackets (type checker rewrite to len)
- 30.7 done: (c) ? a : b (ConditionalExpr; a string result is always owned)
- 30.9 done: [conditions] numbers (a number in an if / while condition becomes n > 0 or
  n != 0 in the type checker)
- 30.6 done (shipped with each part); **Task 30 complete for now** - FEATURES lines and plan
  archived; 30.2 / 30.3 wait for Task 32, 30.10 for Task 45
- Enums recheck (user, 2026-10-27): enums are reference types like classes - `Status s` with no
  value is null, not the first value (today: the first value). Recorded as 30.11, docs updated;
  open: build now or with Task 32, match on null
- 2026-10-28: user - build null enums now (30.11), `case null` (30.12), `fall match` (30.13);
  plan written, 3 questions
- User answered (no NullError in match - null goes to case null / else; prints "null"; break
  ends a match, continue acts on the loop); approved
- 30.11 done: null enums (IsNullExpr for == null / is null / ?.null; FUSION_ENUM_NULL;
  NullError; a covering match with no else raises it on null; toString / print give "null")
- 30.12 done: case null (any type, one per match); break ends a match (end label, frees,
  finally); continue acts on the loop
- 30.13 done: fall match (sequential ifs on the chosen case number; break to the end label)
- Task 31 planned (user: fusion.toml stays the default; YAML / JSON / INI are alternatives) -
  3 questions
- Task 31 answered (PyYAML for now; INI true / false only; a format setting, convert and
  delete, TOML > YAML > JSON > INI, create fusion.toml if none) - 3 follow-up questions
- Follow-ups answered (keep a .bak; create from an XML master template, config.fusion later;
  `[project] fusionSettingFormat`); 31.1-31.4 done
- Settings audit: [structs] hold_collections, [build] wait_at_exit (default false) added;
  showcase updated; CLAUDE.md rules (XML once built; showcase after every task)
- Task 32 planned (user: program to an interface; Collection + foreach; List as an
  interface with a default implementation) - 5 questions
- Task 32 answers (implements; default methods as a setting, off; structs build on structs,
  not interfaces; collection implementations a mini-task, in fusionlib; scope + reference
  counting); testing rule: with and without null checks - 4 follow-up questions
- Follow-ups answered (case_sensitive setting; commas ignored; implements + extends /
  includes for structs; object lifetime - a mini-task, files/Object_Lifetime.md written)
- files/Object_Lifetime.md rewritten (user, 2026-10-28): three memory strategies (MANUAL / OWNERSHIP /
  GC, a setting; GC implementations, its thread), free (unsafe) vs deallocate (safe), a full
  function / class / module example, answers 1-5 recorded; 6 new questions there. Nothing
  built until it is 150% sure
- files/Object_Lifetime.md updated (user, 2026-10-28): OWNERSHIP default, GC optional (also made in
  code), all three at once; `unsafe` functions / blocks; free (unsafe) vs deallocate (safe), use
  after either a compile error; lists / arrays / maps become references (never null);
  readonly / byRef / byVal; constructor forms, private / static constructors, factories
- More answers: freed objects marked (compile error in the same block, run-time elsewhere, `?.`
  treats freed as null); lists references, `byVal` copies; deep copy for byVal on objects
  (other languages compared - files/Object_Lifetime.md 4b)
- More answers: OverflowWrap (default false) replaces [safety] mode = "unsafe" (arithmetic);
  [safety] mode = "safe" / "unsafe"; [memory] copy deep; copy() / copyDeep(); nocopy / noshare
  field modifiers
- Answers: nocopy - a class with one can't be copied; not both on one field; settings camelCase,
  read case-insensitively; strict = warnings become errors; safe default - 32.0 planned
- 32.0 approved (camelCase, `_` ignored, strict = warnings are errors); Car nocopy + noshare
  example recorded (files/Object_Lifetime.md - 1 question)
- 32.0 done: camelCase settings read ignoring case and _; overflowWrap; safety safe / strict /
  unsafe (normal accepted, old unsafe warns); strict = warnings are errors
- Cloneable rules + two truth tables (structs / classes / nocopy / Cloneable / noshare; fields
  inside an enclosing object) - files/Object_Lifetime.md 4b; 6 questions
- Truth tables settled (byValue / byVal; structs byRef as a parameter, [structs] allowReference,
  shareableListBehaviour; noshare can't be handed out; nocopy set only in constructor / clone;
  clone() only with nocopy) - no open questions
- Task 32 approved (user, 2026-10-29: "continue with task 32")
- **32.1 plan (methods on structs):** a function written inside a struct, allowed by
  `[structs] functions = true` (default false - decided 2026-10-24; off: a compile error that
  names the setting). It gets the struct as `this`, by reference: `p.move(1, 2)` changes p.
  Fields by bare name or `this.x`; another method by bare name or `this.f()`; a local or
  parameter can't have a field's name. On a const struct, a method that changes `this` is an
  error. The struct's own method comes before a free function of the same name (44.2). In C:
  `fu_Point__move(fu_Point* this, ...)`, called with `&p`. Settings: `[structs] functions`
  (default false) into files/fusionSettings.xml
- 32.1 done: methods on structs (lifted to Struct.method with `this` by reference;
  [structs] functions, default false)
- 32.8 done: structs building on structs (a hidden first field holds the parent part; an
  Employee becomes its Person part where a Person is expected; "{e}" prints every field)
- 32.13 done: "{e}" as `name : value`, toCSV on structs, arrays and Lists of structs
- 32.10a done: Lists and Maps are references with a count (shared in normal code, copied in
  a struct; byVal / byRef)
- 32.10b done: minimal classes with the counting (a class is a StructDecl with is_class;
  the constructor is the function Car.new; C helpers __make / __retain / __release / __set)
- 32.10c done: the catalogue, a test per case group, each checking when its object is freed
- 32.10d done: cycles - a warning per circle of classes (src/semantic/class_rules.py); the
  leak check reports a kept circle
- 32.10e done: a returned local is moved (no copy, no counting); 32.10 complete
- 32.2h plan - done (moved to task/taskSummaryArchive.md)
- 32.2a done: visibility (fields private, functions public; types public at module level);
  also fixed classes / struct methods inside modules (the loader walked methods twice)
- 32.2b done: several constructors (Car.new, Car.new_2, ...), chosen by the arguments;
  this(...) - the other constructor makes the object (class_rules.check_constructors)
- 32.2c done: statics - module variables `Car.count` + a set-up function `Car.__setup` per
  class (src/semantic/statics.py); main calls them first, ordered after type checking
- 32.2d done: form B on any variable - a local's block follows its declaration
  (src/semantic/setup_blocks.py); a class field's value and block go to the start of each
  constructor (parser `_field_setups`)
- 32.2e done: readonly parameters - src/semantic/readonly.py follows what each function does
  with each parameter (change, keep, pass on); a set-up block may change the const / let it
  sets up (user, 2026-10-30)
- 32.2f done: an object prints its class name (null: `null`), one warning per class
- 32.2g done: `null == null` is true (it gave false)
- 32.2h done: private / internal / public, `namespace A.B` as the first line (the loader
  shares internal names inside a namespace), [visibility] required; module functions public
  by default; class helpers renamed fusion_make_fu_Car ... (a static `make` clashed)
- Design session 2026-10-31: ownership, one writer, services, hot paths (nothing built)
  - The record, decisions D1-D49: Notes/Ownership_Decisions_2026-10-31.md
  - Rules and truth tables: files/Ownership.md (new)
  - Services S1-S10, the Service interface, hotpath service: files/Service.md
  - Threads: files/Concurrency.md 3.13; files/Concurrency_Traps.md P11
  - Scheduled: Task 48 (after all of Task 32), 42.18-42.25, 47.5 `fixed`
- Task 49 done (2026-10-31): Decisions.md built from every source, 10 clashes settled, a check in
  check.py - detail in task/taskSummaryArchive.md
- 32.5a done: interfaces - each class has a table (name, release, one function table per
  interface, small wrappers); an interface value is a void* in C; CastError added
- 32.5b ToString done: a run-time fusion_object_text (its toString() through the class table,
  else the class name); the ToString interface is added only when a class implements it
- 32.5b copies done: fusion_clone_fu_Car per class (a Cloneable class's own clone()); the class
  table got a clone entry; nocopy / noshare checked after type checking (class_rules)
- 32.5b Default done: the interface pass gives each Default variable / field / static Settings()
  (made_by_default - may call a private constructor); a field's is called in the make function
- 32.5 complete
- 32.7 done: inheritance.py - a child's struct starts with the parent's fields (a pragma lets
  C use it as the parent); virtual functions through a hidden X.virtual table; Employee.init
  for super(...); typeOf via the class chain
- 32.4 done (user, 2026-11-01: a collection gives a new Iterator<T> per loop; arrays / Lists /
  Maps implement Collection<T> and Iterator<T>, an array's own implementation blocks remove):
  Iterator<X> / Collection<X> made per element type; foreach over a class collects its
  iterator's items into a List, then the List loop runs
- 32.6 List part done: a List's struct now starts like an object (count, class table); a
  List<X> table answers Collection<X> when the program uses it; a list iterator object;
  fixed on the way: assigning to an interface / parent variable set by the value's type
- User 2026-11-01: next() past the end gives null (D.091 - an error only for a genuine
  failure); Map = Collection<Entry<K, V>> + keys() / values() borrowed (D.092); struct commas
  needed only on one line (D.093) - 32.12 done
- C.011 settled (D.094): next() past the end - null for string / List / Map / object / enum,
  an IndexError for a primitive; a null string = data NULL (prints null, `is null` works)
- 32.6 done: a Map is a Collection<Entry<K, V>> (Entry made per Map type, a struct that may hold
  an object); keys() / values() borrowed views (user 2026-11-01); c.toList() copies any Collection
- A struct may hold an object (user, 2026-11-01 - D.097): null until set, shared when the struct
  is copied; the old error and the planned [structs] classes setting are gone
- 32.14 done: options marked in the set-up block (readOnly moved to its end), flags in the
  List / Map struct, checks at the start of each changing function; DuplicateError, ReadOnlyError
- 32.11 done: src/semantic/case_names.py - program names, a type's members, a function's own
  (with the program's and its class's); checked before any rewrite
- 32.3 done: examples/classes_demo.fusion; Task 32 complete and archived (2026-11-01)
- Task 48 plan answered (user, 2026-11-01 - D.100-D.102); 48.1 (moving) done
- 48.9 so far (2026-11-03): examples migrated; selfhost pinned to share (D.107); moveFieldOut
  setting (D.108); byVal on a struct clones its objects; a case's names are new variables. With
  "move" the default: 38 tests fail - getters (`return this.engine`, `return this.people[i]`)
  are the main open question (asked the user)
- 48.9 done (2026-11-03): "move" is the default. A getter lends (D.109, user); tests of "share"
  itself carry @pytest.mark.share (tests/conftest.py); selfhost pinned (D.107)
- User (2026-11-03): readonly results in the signature (D.110), what a function returns (D.111),
  const deep on objects (D.112) - Task 50, after 48; the rules in files/showcase/Ownership.fusion
  and the skill .claude/skills/fusion-ownership/SKILL.md
- 51.5 (2026-11-09): spec split done up to 070-ControlFlow; long paragraphs split into bullets
  as each file moves (user)
- **Next Action:** 51.6 - a link check in check.py (51.5 and 51.5b done 2026-11-13); then Task 51 is complete - a full check (--full)
  - then 48.4 (`--interface` shows what each public function does with its parameters)
  - then 36.0 (a small syntax highlighter: VS Code, Sublime Text / TextMate)
  - then Task 47 (long, money, enums with fixed data) - user, 2026-10-29

#### TASK 51.6: A link check in check.py - PLAN (2026-11-13), waiting for approval

Settings: none

- A new check in `check.py` (`links`), also run by `--docs`:
  - Every relative link `[text](path)` in the Markdown files points to a file that exists
  - A link with `#anchor` - the heading exists in that file (the GitHub slug)
  - Skipped: web links (`http...`), `Notes/` (git-ignored), `task/` (archives - old paths kept as they were)
  - Links inside code blocks are skipped
- First run: list every broken link; fix them (most will be old paths from before the splits)
- A test for the checker: a good link, a missing file, a missing anchor
- Then Task 51 is complete: its `[DONE]` lines to `task/featuresArchive.md`, a full check
  (`--ship ... --full`)

2026-11-14: approved and built (user: "continue with task 51"); 0 broken links found once inline
code in headings counted for anchors. Task 51 complete.

#### TASK 59: Faster checks - PLAN (2026-11-14), waiting for approval

Settings: none

59.2 What takes long - measured 2026-11-14 (`pytest --durations=0`):
- The suite: 2,714 tests, 238 s; 522 of them take 0.3-0.5 s each = 208 s (87%) - the end-to-end tests:
  Fusion -> C -> GCC -> run the program under the leak check; everything else together ~25 s
- Slowest files: test_error_handling 21 s, test_selfhost 20 s (builds the self-hosted compiler once),
  test_strings 16 s, test_string_library 14 s, test_runtime_header 12 s, test_end_to_end 8 s
- No single slow test to fix: the cost is GCC once per test; this PC has 12 cores, the suite uses one

59.3 Run the tests in parallel (the big win):
- pytest-xdist (in files/requirements.txt); check.py runs `pytest -n auto --dist loadfile` - every test
  file on one worker, so a file's shared setup (the self-hosted compiler built once) stays as it is
- Each end-to-end test already builds in its own temporary folder - safe in parallel
- Without xdist installed, check.py runs the tests one after another as today (a note says so)
- Expected: ~4 min -> under 1 min; the same 2,714 passed / 8 skipped, checked before and after

59.4 Only the tests a change needs - after 59.3, only if the suite is still slow:
- If the parallel suite is under ~60 s: keep running all of it for code changes (simplest, safest);
  documents only already skip it (59.1)
- Else: a map from source folders to test files (src/lexer -> lexer tests, ...), `--changed`; the
  full suite still runs once a task is complete

59.5 Faster end-to-end tests - postponed unless still needed: several programs per GCC call,
  caching unchanged builds

Then Task 59 complete: its lines to the archive, the Later list checked, a full check; next Task 48.

2026-11-14: approved and built - 238 s -> 50 s in parallel, the same results; the rest not needed
(FEATURES Later L2.4 / L2.5). Task 59 complete.

#### TASK 48: Ownership - what is left - PLAN approved 2026-11-14: Q1 B `[memory] ownership = "strict" | "relaxed"`; Q2 postponed to 38

Settings: 48.11 adds them - names and meaning asked first (question 1 below); the rest none

Done already (48.1-48.3, 48.9): moving, borrowing, byVal / byRef / readonly at the call, "move" the default.
In the order to build:

- 48.0 The rules R1-R8: written (files/Ownership.md) and built by 48.1-48.3 -> mark DONE (R6 `shared`
  postponed - 48.5; R7 threads - Task 42)
- 48.10 R4 relaxed (D.123): while a borrow changes a value, its owner may still be read - remove the
  "'fleet' can't be read while 'first' ... changes it" error; changing the owner another way stays an
  error. Tests changed / added; Ownership.md R4 and the fusion-ownership skill updated
- 48.12 Storing `this` shares the object (D.103) - checked today: works (one car in two Lists, a change
  through one seen through the other, freed with no leak). Add the tests that keep it so: shared,
  freed when the last holder lets go (leak check), with and without null checks (Rule 4b)
- 48.8 Release the `Unique` keyword (D.080): no `Unique<T>`, no `.move()` - `Unique` becomes an ordinary
  name; `Shared` / `Weak` stay reserved (Task 38). Spec 200, Decisions, a test
- 48.7 Examples: files/SYNTAX_REFERENCE.md already shows moves, byVal / byRef (lines 630-680) - add the
  borrow rules (the owner frozen while a borrow is used, R4 relaxed) and storing `this`; null-check
  tests for moves and borrows both ways (Rule 4b)
- 48.11 A setting per borrow rule (D.124) - after question 1
- 48.4 `--interface` shows readonly results - needs readonly results (Task 50, D.110) -> POSTPONED to 50
- 48.6 Counting removed where a move proves one owner (the speed gain; covers 38.2) - question 2

Question 1 (48.11 - to OpenQuestions as Q.014 if not answered here):
- One owner: `[memory] assignment` = "move" / "share" (built)
- One writer (R4): `[memory] oneWriter = true` - false lets two names change one object at once (as C)
- A borrow never outlives its owner (R5): `[memory] borrowsStay = true` - false lets a borrow be stored
  or returned: the object is then counted (shared) instead of an error
- A: these two booleans; B: one `[memory] borrowRules = "strict" | "relaxed"`; C: postpone until a need

Question 2 (48.6): the C code changes (no counting where one owner is proven) - the riskiest part.
- A: do it now, last in Task 48, with its own plan; B: postpone to Task 38 (memory model) / after
  self-hosting - Task 48 then finishes without it

Then Task 48 complete: its lines to the archive, the Later list checked, a full check.

2026-11-14: built - 48.10 R4 relaxed, 48.12 tests, 48.8 Unique released, 48.11 `[memory] ownership`,
48.7 syntax_one_writer + null tests; 48.4 -> 50.5, 48.6 -> 38.5, 48.5 -> Later L4.4. Task 48 complete.

#### TASK 50: readonly results and a deep const - PLAN (2026-11-14), waiting for approval

Settings: none. Decisions: D.110, D.112, D.113, D.115 (all ACTIVE). Checked today (2026-11-14):
- `public readonly Engine function getEngine()` - a parse error ("Expected type name")
- `const Car c = Car("Mini")` then `c.name = "x"` and `c.rename("y")` - both compile: const is
  shallow on an object today (deep only on Lists, Maps, structs)
- `show(readonly x)` on an int - an error ("a int is copied anyway")

In the order to build:

- 50.1 A readonly result, part of the signature (D.110, D.113):
  - Parsed: `[public|internal|private] readonly T function name(...)` - the function's result is readonly
  - The caller gets a read-only borrow: `Engine e = car.getEngine()` - `e` follows the readonly
    parameter rules already built (32.2e): no field set, no changing method, not kept, not passed to
    a function that changes it; `car` frozen while `e` is used (D.109, built)
  - `Engine e = byVal car.getEngine()` - a copy the caller may change; `byRef car.getEngine()` - an error
  - Inside that function: `return readonly x` - an error (the signature says it)
  - What it may return (D.113): a member (a read-only borrow), a new object (stays read-only for the
    caller), a number or string (a copy - `readonly` does nothing: a warning, 50.4)
- 50.2 `const` on an object is deep (D.112): `const Car c` - no field set (`c.name = ...`), no method
  that changes the object (worked out as for a readonly `this`), not passed to a function that changes
  it; `Car d = byVal c` may change; the same error texts as readonly
- 50.4 `readonly` on a copy is a warning, not an error (D.113): `f(readonly n)` on an int / string, and a
  readonly result that is a number or string
- 50.5 `--interface` (D.115): shows public and internal functions (never private), with `readonly` on a
  readonly result
- 50.3 Tests: a truth table in files/Ownership.md section 4 (Rule 4c) - every allowed / not allowed case
  of D.110-D.113, one test per row; null both ways (Rule 4b): a getter returning a null member - no check
  a NullError caught, with `is null` the code runs on
- Docs: files/SYNTAX_REFERENCE.md example (syntax_readonly_result), files/showcase/Ownership.fusion tags
  [built], the fusion-ownership skill, spec 040 / 090 where they mention it, Decisions FUN.016 / FUN.017 /
  MEM.010 / MOD.002 lines

Then Task 50 complete: its lines to the archive, the Later list checked, a full check.

2026-11-14: approved and built - readonly results (parser + checker reusing the readonly parameter rules),
a deep const on objects (its own set-up block excepted), readonly on a copy a warning, --interface shows
internal functions and readonly results; truth table 4b + tests/test_readonly_results.py (22); example
syntax_readonly_result. Task 50 complete.

#### TASK 52: Classes, value types and null - follow-ups - PLAN replanned 2026-11-14 (user's null rules)

Settings: `[strings] nullBecomesEmpty` (52.12 - its default asked: D.003 "no silent changes")

The rule (user, 2026-11-14 - D.138, D.139, D.140): a string, array, List or Map is never null, whatever
the settings; only a class object, an enum, an interface - and an array slot of an object type - can be
null, with no mark needed. A List / Map never holds null; a List literal adds each item.

Checked today: `fleet.add(null)`, `[null]` as a List, `m["a"] = null` are accepted (wrong);
`Car[] a = [Car(), null]` is refused (wrong); `[Car(), Truck()]` refused (right); `List<int> xs = null`
refused but the message promises a `[lists] nullable` setting (to change).

In the order to build:
- 52.6 `private` on an interface's function: a clear compile error (D.114)
- 52.2 Recheck `implements Default` (D.010): one test per case
- 52.10 A List / Map never holds null (D.139) - compile errors; a null variable added at run time: NullError
- 52.11 Arrays of objects (D.140): a null slot, in a literal too; `arr[i] = null` frees the object
- 52.12 `[strings] nullBecomesEmpty`: `s = null` an error or "" - default asked
- 52.8 The null guard (was 30.2): `c?.name`, `c?.rename()`, `c ?? Car()` - objects only
- 52.13 `?.` / `??` on a string, array, List, Map: a warning - it can't be null
- 52.7 Compile-time checks (D.116, D.117): a `?.` comparison warns, `!` around one an error, a surely-null
  object passed an error, a `Default` left null an error
- 52.4 The `Length` interface: design only (files/Classes.md)
- Closed: 52.5 (nothing can be null - D.055), 52.9 nullable settings rejected (D.138), Q.014 (no mark)
- Docs: Nullable_Values.md, spec 080 / 140 / 210, the showcase, the messages that promise nullable settings

2026-11-14: built - 52.6, 52.2, 52.10 (List / Map never hold null), 52.11 (null array slots), 52.12
([strings] nullBecomesEmpty, default false), 52.8 (the null guard, was 30.2), 52.13, 52.7 (D.116 / D.117,
[conditions] notAroundGuard), 52.4 designed; 52.5 nothing to build, 52.9 rejected. Task 52 complete.

## Task 61 - Reserved words: `end` a keyword, and words reserved for the future (plan, 2026-11-21 - approved and done 2026-11-21)

- **Why (user, 2026-11-21):** `end` is listed in 200-ReservedWords.md but isn't reserved (Task 44.5 left it a name);
  reserve it, and reserve now the words Fusion or other languages may need later, even if never used
- **Settings:** none

### The words
**A. Reserved, with a meaning now or decided (keywords)**
- `end` - closes a block, the same as `End`; no longer a name anywhere (reverses that part of 44.5)

**B. Reserved for a planned Fusion feature** - an error "`x` is reserved for <feature> - choose another name" until built
- `check` (56.3), `unsafe` (42.40), `hotpath` (CON.007), `extern` (FUN.011)
- `switch`, `elif` (aliases of `match` / `else if` - D.065, SYN.018), `assert` (SYN.023)
- `channel`, `lock` (42.40), `where` (generics, Task 33), `defer` (RustZig C2), `comptime` (an idea)
- `union`, `choice` (RustZig R4), `operator` (overloading, TYP.008), `yield` (generators)

**C. Reserved for the future, from other languages** - an error "`x` is reserved for future use"
- Likely to be wanted: `module`, `export`, `using`, `default`, `typeof`, `sizeof`, `nameof`, `select`, `atomic`, `transaction`
- Confusing as a name: `goto`, `delete`, `volatile`, `synchronized`, `self`, `base`, `ref`, `out`, `mut`, `move`,
  `macro`, `type`, `record`, `trait`, `impl`

**D. Built, recognised only where used - stay as they are (not in the lexer):** `super`, `extends`, `byVal`, `byRef`,
`readonly`, `foreach`, `typeOf`

### Steps
1. Lexer: `end` -> END everywhere; groups B and C -> a new token `RESERVED`; the parser gives the error where a name is
   expected; after `.` they stay member names (`m.type`, `x.default`) - as today
2. The same list in the self-hosted lexer (selfhost/), as 44.5 did
3. Rename the names that break: `end` (examples/sum_array), `record` (examples/syntax_module_variables), `where`
   (selfhost codegen), `base`, `out` (selfhost main, codegen); test programs found by the full suite
4. Tests: each group gives its error; a member name after `.` still works; `end` closes a block
5. Docs: 200-ReservedWords.md in four lists (keywords, reserved for a feature, reserved for the future, recognised
   where used); keywords.py's stale comment; Decisions.md SYN line + a decision; OpenQuestions Q.039 - a way to
   write a keyword as a name (`@type`, `r#type`) for code translated by `Lang.<language>.Fusion` - Deferred to Task 49
6. `python check.py --full`, then commit (code changed)

## Task 45 - Arrays: plain, fixed, growable, up to 3 dimensions (plan, 2026-11-14)

- **Decided:** D.141 (the three forms), D.142 (the `Array` class), D.143 (3 dimensions), D.144 (storage), D.145 (the stack limits)
- **Buffers:** D.146 (built after self-hosting, L16.3); set-up calls right after the declaration: D.147
- **Status:** FEATURES Task 45

**Settings:**
- `[arrays] stackWarn` and `[arrays] stackLimit` (sub-task 9)
- `[arrays] storage` (sub-task 11)
- Each goes into fusionSettings.xml when built
- The buffer settings: L16.3

### The forms
| Form | Written | Size changes by | Lives on |
|---|---|---|---|
| plain | `int[] a = [5, 2, 3]`, `int[10] b`, `int[] e` (size 0) | replacing only: `a = [1, 2]` | the stack; the heap once it can be replaced by another size |
| fixed | `fixed int[10] c`, `fixed int[] d = [5, 2, 3]`, `fixed int[] d = f()` | never - the size is set once, when it is made | the stack when the size is known while compiling; the heap when it comes from `f()` |
| growable | `int:[] g`, `int[[]] g` | `add`, `removeLast` / `pop`, replacing | the heap |
| 3 dimensions | `int[10][5][7]` - rows x columns x depth | `expand(rows / columns / depth, n)` or `expand(0-2, n)`, always with a warning | FLAT (default), RECT or JAGG |

### Sub-tasks, in order (each shipped on its own)
1. **45.1 The `Array` class**
   - `len`, `.length`, `toList` and `toCSV` go behind `Array.method(a)`. The C they produce stays the same.
   - Classes.md 5b gets the value-type design.
2. **45.2 `int[] e`** - valid, size 0
3. **45.14 `fixed`**
   - The size can be written, taken from the values, or taken from `f()` while running.
   - Errors: `fixed int[] d` (no size, no value), `fixed int:[10]`, `add` on a plain or fixed array, `c = [1, 2]` on a fixed array.
4. **45.10 Replacing a plain array with another size**
   - The array gets a run-time length and lives on the heap (a counted block, like a List).
   - The wrapper structs and hidden length parameters go where the heap form is used.
5. **45.3 Growable `int:[]` / `int[[]]`**
   - `add`, `removeLast` / `pop`.
   - An empty `removeLast` is an IndexError.
   - An object slot may be null (D.140).
6. **45.4 `a + b + c`** (Lists too)
7. **45.5 `copyPart` / `copyPartAt`** (Lists too)
8. **45.7 No change while looping** (D.058)
9. **45.13 `stackWarn` / `stackLimit`**, in bytes
10. **45.12 3 dimensions**
    - Indexing and `expand`.
    - Then 45.11: `toList` / `toCSV` on them.
11. **45.15 FLAT / RECT / JAGG**
    - `setStorage`; `setStorage(null)` goes back to FLAT.
    - One row's `add` works on JAGG only.
12. **45.6 Docs and examples**
    - files/Arrays.md truth table, SYNTAX_REFERENCE, spec 031 / 140, the showcase.

**Postponed:**
- 45.8 (threads) moves to Task 42.
- To L16, after self-hosting and profiled first:
  - The buffers TWO / THIRD / RING.
  - The buffer settings.
  - The compiler picking RING above `stackLimit`.

**Tests:**
- Rule 4c: one test per truth-table row, run under the leak check.
- Rule 4b: a null object slot, read with and without `?.`.

- Done 2026-11-15: 45.1 (`Array` class), 45.2 (`int[] e`), 45.14 (`fixed`), C-style `int e[]`, 45.10 (replaced -> heap),
  45.3 (`int:[]` growable, pop gives the item back), 45.4 (`a + b`), 45.5 (`copyPart`), 45.7 (no change while looping), 45.13 (stack limits), 45.3b (`int:[10]`), 45.12a (2 and 3 dimensions), 45.12b (views), 45.12c (functions), 45.17 (bare enum values), 45.12d (growable, expand), 45.11 (toList) - FEATURES Task 45
- Done 2026-11-16: 45.11c (toList skips null slots, D.152), 45.11b (toCSV on arrays of plain values, D.151)
- Done 2026-11-16: 45.12e parts 1-2 (a whole array given to a new one: moved, byVal a copy), part 3a (replacing, same shape), part 3b (another shape - to the heap)
- Done 2026-11-16: the index error naming its dimension; 45.16 files/ArrayCube.html
- 2026-11-16: Q.030, Q.032, Q.033 answered - D.153 (JAGG), D.154 (stack / heap); 2026-11-21: Q.031 answered - D.163, D.148
- Done 2026-11-21: a local 3D array on the heap (D.154) - `heap_block`: sizes known, slots in a heap block
- Done 2026-11-21: 45.15 part 1 - `[arrays] storage`, the `Storage` enum, `setStorage` placement checks
- Done 2026-11-21: 45.15 part 2 - JAGG on 2 dimensions (a block of `int:[]` rows), example syntax_jagged
- Done 2026-11-21: 45.15 part 3 - `[arrays] order = "depthRows"` (depth -> rows -> columns)
- **Next Action:** 45.6 - the arrays docs and examples (Arrays.md truth table, SYNTAX_REFERENCE, spec 031 / 140, showcase), then close Task 45

### 45.12e and 45.15 - the plan (2026-11-16, to approve)

**Found today:**
- No stack array can be copied as a whole - not even one dimension (`int[3] b = a` is an error)
- Heap and growable arrays of one dimension already move as a List does; `byVal` copies them (D.025)
- A whole array of 2 or 3 dimensions: copying, replacing and `m = f()` are all errors
- Those messages still say "comes with Task 45.12d" (done) - fixed in 45.12e

**45.12e Copying and replacing a whole array** - follows D.025 and D.141, nothing new to decide
- Settings: none
- `int[2][3] n = m` moves: the slots are copied, and `m` can't be used after (as a List)
- `int[2][3] n = byVal m` copies: `m` stays usable; strings copied, objects copied too
- One dimension on the stack the same: `int[3] b = a` / `byVal a`
- `m = [[...]]` with the same shape: the slots replaced
  - another shape: a plain array moves to the heap (as 45.10 on one dimension); a fixed one is an error; a growable one is fine
- `m = f()` and `n = m` after the declaration: the same rules
- The old value's strings and objects freed; every test under the leak check
- Parts, in order: (1) one dimension on the stack, (2) many dimensions, same shape, (3) another shape (heap), (4) the messages

**45.15 Storage FLAT / RECT / JAGG** (D.144, D.147, D.153, D.154, D.163)
- Settings: `[arrays] storage` = "flat" (default) / "rect" - into fusionSettings.xml when built; JAGG per array only;
  `[arrays] order = "depthRows"`, depth -> rows -> columns (D.148, built 2026-11-21)
- JAGG (D.163): `j.rows` / `j.columns` 0 when there are none - `j.columns` with no row given is 0; `j[r].columns` that row's
  length; IndexError only on `j[x][y]` out of range; walked by `[arrays] order` (default columns -> rows), a row too
  short for a column skipped
- JAGG: only a growable array of 2 or 3 dimensions, on the heap; RECT stays on the stack while small
- A built-in enum `Storage`: FLAT, RECT, JAGG, added only when used (as `Dimension`)
- `m.setStorage(RECT)` the line after the declaration or in its set-up block (D.147); anywhere else an error;
  `setStorage(null)` back to FLAT
- RECT: a block per row, all the same length - the program reads the same; slots reached through the row
- JAGG: a block per row, each its own length; one row's `add` (`j[1].add(5)`); anywhere else "use setStorage(JAGG)"
- RECT not built yet (D.164 - Q.040): `setStorage(RECT)` / `storage = "rect"` an error "comes later"
- Parts, in order: (1) the setting, the enum and `setStorage` checks (JAGG an error "part 2" until built),
  (2) JAGG, (3) the third walk order, (4) docs and Arrays.md rows

### 45.12 Up to 3 dimensions - the plan (2026-11-15, replanned after OpenQuestions Q.021-Q.027)
Settings: `[arrays] order` = "columns" (default) / "rows" (D.148), built with 45.12a; `[arrays] storage` is 45.15.
Decided: D.141 (`int:[10]`), D.143, D.148 (order), D.149 (views), D.150 (bare enum values).

Each part is shipped on its own, in this order:
1. **45.3b `int:[10] g`** - a growable array with 10 slots made ahead: length 10, as `int[10]` (D.141);
   `int:[10]` stops being an error (that rule was Claude's, not decided)
2. **45.12a Declaring, reading, writing** - on the stack
   - `int[2][3][4] cube`, `int[2],[3],[4] cube`, `int cube[2][3][4]`, `fixed int[2][3] f`
   - Literals `int[2][3] m = [[1, 2, 3], [4, 5, 6]]`; `int[][] m = [...]` takes its sizes from them;
     rows of different lengths an error (JAGG - 45.15)
   - `m[1][2]` / `m[1],[2]` read and write; every index checked (IndexError)
   - `[arrays] order` (D.148): laid out in memory in the loop's order, so a loop reads the slots one after another
   - `rows`, `columns` (2 and 3 dimensions), `depth` (3 only)
   - Any element type: numbers, strings (freed), structs, objects (null allowed - D.140)
   - A 4th dimension a compile error "the Collections library"
3. **45.12b Views** - an index left out: `cube[1]`, `cube[][2][1]`, `cube[][][3]`
   - `length` the outer dimension first; `-1` on one slot (no error)
   - `foreach` the outer dimension first: depth -> columns -> rows; inside a loop a view is
     borrowed (nothing copied)
   - Given to a variable or a parameter: numbers copied, objects borrowed, `byVal` copies them
4. **45.12c Functions** - parameters `int[2][3] m` (that size) and `int[][] m` (any size, the
   sizes passed hidden); returning one (on the heap); `==` slot by slot
5. **45.17 A bare enum value where the type is known** (D.150) - parameters, declarations, comparisons,
   match: `expand(ROWS, 1)`, `Months m = JUNE`, `case JUNE`; a variable of the same name a compile error
6. **45.12d Growable, many dimensions, and `expand`**
   - `int:[2][3][4] g`, `int[[2],[3],[4]] g`, `int:[][] h = [...]` (best over several lines)
   - The built-in enum `Dimension`: `ROWS`, `COLUMNS`, `DEPTH`
   - `g.expand(ROWS, 1)` - always a warning (every slot is copied); keeps the cube (a row added on
     every sheet); new slots the default value (0, "", false, null)
   - On the heap: one counted block with its sizes (FLAT)
   - `expand` on a plain or fixed array an error; `expand(0, 1)` an error "the Collections library"
7. **45.11** `toList()` (a List of Lists) and `toCSV()` (a line per row) on them
8. **45.16 The cube visualiser** - after 45.12b: an HTML page showing which slots each form reaches

- **Tests:** Rule 4c - a truth table in files/Arrays.md (form x dimensions x operation), each row a
  test; Rule 4b - a null object slot with and without `?.`; everything under the leak check

### Before 33.3 - from the ChatGPT review of README.md + FeatureTree.md (user, 2026-11-22; reviewed - Rule 3c)
- Done 2026-11-22: 6 - examples/ in the approved topic folders (tools/example_files.py; a marker names its folder); 5 and the later README features moved to task/taskBacklog.md
- Done 2026-11-22: 1 (moved to Notes/), 2 (README), 3 (Ownership.md truth table 3b), 4 (FEATURES 33.4);
  5 stays a plan (designed later); README "Services: Shared State Without Locks" section added (user)
- Approved 2026-11-22 (user): the topic folder list in 6; a syntax_* example's folder from its marker
  (`<!-- example: name | folder: X -->`); next: 6 - the split
1. Move `chatgpt review 2026-11-22.md` from the root to `Notes/` (reviews go there); update Main.md if it lists Notes files
2. README.md (Rule 6 - goals, not status):
   - the first line reworded: "Fusion is a configurable programming language and compiler platform. It separates
     language semantics from implementation strategies, allowing projects to configure how their code is compiled,
     executed, managed and optimized without changing what the code means" (was "not a traditional programming
     language ... a configurable compiler platform") - user to approve the wording
   - one small program shown in all three block styles (indentation, braces, End) - syntax without lock-in
   - one line pointing to FeatureTree.md for what is built (status stays out of the README)
   - from its second review (same file, "second review"): the philosophy (code as infrastructure, configurable
     implementation strategies, syntax without lock-in, one owner / one writer, configurable backends); the
     pipeline as a small diagram (source -> lexer -> parser -> AST -> semantic analysis -> C generator -> C -> GCC
     -> native program); a pointer to `examples/` (each has the .fusion, the generated .c and the program); a
     documentation roadmap - links only, no copied content
   - its table puts taskSummary2 in `task/` - it is `files/taskSummary2.md` (a limited view, Rule 3c)
3. files/Ownership.md (Rule 4c): truth-table rows for generics - a pack's values lent (`show(car, bus)`), `T...` values
   retained in a temporary List, a generic class holding an object (`Box<Car>`), a generic struct's fields, a copy per
   set of types; tests for any row not covered yet
4. FEATURES: an interaction test - one program combining generics, ownership, collections, structs and classes, run
   under the leak check (the review's "test existing features together"); scheduled under Task 33 (33.4) or its own
6. `examples/` split into numbered topic folders (user, 2026-11-22 - from the second review), easier to follow in order:
   `01_hello_world/`, `02_variables/`, `03_functions/`, `04_control_flow/`, `05_structs/`, `06_classes/`,
   `07_generics/` ... each with its .fusion, .c and program; plan the topic list first (the 105 programs, the
   syntax_* ones from SYNTAX_REFERENCE included)
   - **Proposed topic folders (to approve)** - the 102 programs and 4 project folders:
     - `01_basics/` - hello_world, style_indent / braces / end, syntax_functions_and_blocks,
       syntax_variables_and_control_flow, syntax_let_var, syntax_conditional, syntax_equality, syntax_overflow,
       syntax_number_conditions, syntax_long_lines, syntax_module_variables, syntax_ranges, const_demo, control_flow,
       fizzbuzz, factorial, max_three, calculator
     - `02_functions/` - functions_demo, syntax_defaults_and_named_args, syntax_functions_as_methods, syntax_lambdas,
       syntax_templates, syntax_variadic, syntax_at_the_call
     - `03_strings/` - strings_demo, syntax_strings, syntax_string_library / operations / put, syntax_interpolation,
       syntax_unicode, syntax_bytes, syntax_to_string
     - `04_arrays/` - arrays_demo, sum_array, syntax_arrays, syntax_array_* (6), syntax_growable_array, syntax_jagged,
       syntax_length, syntax_many_dims* (5)
     - `05_collections/` - syntax_lists, syntax_list_collection, syntax_list_options, syntax_maps, syntax_map_entries,
       syntax_foreach, syntax_shared_lists
     - `06_match_and_enums/` - syntax_match, syntax_match_value, syntax_fall_match, syntax_enums, syntax_enum_bare,
       syntax_enum_data
     - `07_structs/` - structs_demo, syntax_structs, syntax_struct_* (5)
     - `08_classes/` - classes_demo, syntax_classes, syntax_methods, syntax_statics, syntax_setup_blocks, syntax_getters,
       syntax_default, syntax_object_copies, syntax_object_text, syntax_inheritance, syntax_interfaces
     - `09_generics/` - syntax_generics, syntax_generic_conditions, syntax_variadic_pack
     - `10_errors_and_null/` - errors_demo, syntax_errors, syntax_error_types, syntax_try, syntax_null_enums,
       syntax_null_guard
     - `11_ownership/` - syntax_moving, syntax_borrowing, syntax_readonly, syntax_readonly_result, syntax_one_writer
     - `12_files_and_programs/` - syntax_files, syntax_program_io, syntax_run, syntax_write
     - `13_projects/` - expressions, project_config_demo, shop, wordcount (folders as they are)
   - the syntax_* programs are written from SYNTAX_REFERENCE's `<!-- example: name -->` markers - the folder could
     come from the marker (`<!-- example: syntax_ranges | folder: 01_basics -->`) or from the SYNTAX_REFERENCE
     section it sits in; a new example then lands in the right folder
   - update with it: `examples/#list.csv` and `examples/#run.bat`, `check.py --build-examples` (where it writes),
     `tests/verify_examples.py`, the reference / leaks checks, `examples/CLAUDE.md`, Main.md, any links to examples
- Not taken: "Current development status" / "What can I do today" in the README (Rule 6 - FeatureTree.md holds it;
  the second review agrees)

#### 33.5 plan (approved and built 2026-11-22)
**33.5 A generic's types from the variable it is stored in (D.171)**
- `Garage<Car> g = Garage()`: when the arguments leave a type unknown and the value is stored in a variable (or a field,
  or given to a parameter) of a written generic type of the same class or struct, its types fill the gaps -
  `generics.py` reads them from the type the value is stored as (the `stored_as` mark 33.4 added)
- arguments that give a type must agree with the left: `Box<Car> b = Box("hat")` - an error naming both
- `var` / `let g = Garage()` - no type on the left: the error as today ("write the types: Garage<int>(...)")
- also `g = Garage()` later, `Garage<Car> f()` returning `Garage()`, `park(Garage())` to a `Garage<Car>` parameter -
  the same rule wherever the type is known; a struct (`Pair<int, string> p = Pair()`) too
- tests: each form, strict and relaxed, the leak check; the mismatch error; var / let; FEATURES / Decisions BUILT,
  SYNTAX_REFERENCE syntax_generics gets the short form (Rule 4), FeatureTree, showcase

#### 33.6 plan (approved and built 2026-11-22) - from Q.043 (D.172)
**Settings:** none new - 33.6 follows the existing `[memory] ownership` (strict / relaxed).

**33.6 A local taken from a parameter (D.172, B1 for now)**
- strict: `Car x = item` (a local given a parameter's object, `item` lent) - the function keeps its parameter: the call
  moves the caller's argument (D.100 - `'c' was moved to 'nameOf' (which keeps it)`), and inside, `item` after it is an
  error "'item' was moved to 'x' on line N - use byVal item for a copy"; `--interface` shows the parameter kept
- relaxed: as today - x borrows item (nothing moves; ownership checks don't run)
- readonly: changing it through x stays an error ("'item' is readonly" - already built)
- not a move (stays a borrow): `byVal item` (a copy), `byRef item`, `readonly item`, a pack's loop value (`for x in
  items` written out per value - 33.2e2), a for loop over a parameter's elements (`for c in cars` - a local borrow)
- **To note before approving - this reverses a tested rule:** `tests/test_ownership_borrows.py`
  `test_reading_a_parameter_into_a_local_does_not_keep_it` (Task 48.2) says, under strict:
  ```fusion
  string function colour(Car c)
      Car mine = c          // today: mine borrows c - colour borrows its argument
      return mine.color
  Car a = Car("red")
  print(colour(a))
  print(a.color)            // today: "red"; with B1: error "'a' was moved to 'colour' (which keeps it)"
  ```
  so a function that only names its parameter in a local, to read it, takes it; `byRef c` / `readonly Car c`
  keeps the old behaviour. A trial run (reverted): only that test and a pack's loop change - no example and no part
  of the self-hosted compiler uses the pattern. That test is rewritten to the new rule
- tests: the rows above under strict and relaxed, the error texts, `--interface`; files/Ownership.md 3b row and the
  section 2 truth table (D.172), the fusion-ownership skill, showcase Ownership.fusion, Decisions MEM.003 BUILT

## Task 33 - Generics: the program's own generic functions and types (replanned 2026-11-22 with the user's answers - to approve)

- **Today:** `List<T>`, `Map<K, V>`, `Iterator<T>`, `Collection<T>`, `Entry<K, V>` are built in - each made
  once per element type used (`Collection<Person>` its own interface, `fusion_list_int` its own C functions)
- **Decided (user, 2026-11-22):** D.166 the form, the names and the call; D.167 conditions; D.168 the setting;
  earlier: every type can be written by the programmer (RustZig R3); keep overload rules simple (Z10); a retry
  helper over any async call must compile (RustPitfalls P2 - a test once async exists)
- **Settings:** `[generics] enabled` (default true) - into fusionSettings.xml when built (part 1)

### How it works
- **One copy per type used** (as C++ templates and Rust): `first<int>` and `first<string>` become two C functions;
  no boxing, no run-time cost - the same as List<T> today
- A generic declaration is checked once, on its own, against its conditions - an error in it points at the generic
  code, not at a copy (as C# and Rust); a type that doesn't meet a condition is an error at the use
- The copies are made while type checking, when a use is found, and checked and generated like any function

### The form (D.166, D.167)
```fusion
T function first<T>(List<T> items) : items[0]                 // the form - type parameters after the name
T function first(List<T> items) : items[0]                    // also accepted: T, K, V (and T1, K2 ...) in a signature
V function valueOf<K, V>(Map<K, V> m, K key) : m[key]         // several: Key and Value
T1 function second<T, T1>(List<T> a, List<T1> b) : b[0]      // the result may be any of them
T function firstOf(T... items) : items[0]                     // T... - an array or a List of T is expected

int a = first(numbers)                                        // the types from the arguments - preferred
int b = first<int>(numbers)                                   // or written, if the developer wants
string c = second(numbers, names)                             // T is int, T1 is string

T function biggest<T implements Comparable>(List<T> xs)       // only a type that implements Comparable
T function total<T extends Number>(List<T> xs)                // any number type
int function count<T extends int>(List<T> xs)                 // only int
void function park<T extends Vehicle>(T v)                    // Vehicle or a child of it - anything else rejected
void function park<T : Vehicle>(T v)                          // the same - ':' is quick typing for extends
void function show<T implements Comparable, Printable>(T x)   // two interfaces
void function rank<T extends Vehicle implements Comparable>(T v)   // a parent and an interface

Aircraft[] aircrafts = [...]
biggest(aircrafts)          // a compile error when Aircraft doesn't implement Comparable - named in the message

struct Pair<A, B>                                             // structs and classes too (A, B written in <...>)
    A first
    B second
class Box<T implements Comparable>
    T item
Pair<int, string> p = Pair(1, "a")                            // the types from the values, or written
```
- Without a condition, T can be stored, passed, returned, compared with == / != and printed
- T, K, V (Type, Key, Value) and those with digits name type parameters; any other name is written in `<...>`;
  a struct, class or enum named T, K or V is an error
- `where` stays reserved (D.162) - not used for now

### `T...` (user, 2026-11-22)
```fusion
T function firstOf(T... items) : items[0]
firstOf(aircrafts)            // an array
firstOf(names)                // a List
firstOf(a, b, c)              // values written one by one
show(1, "two", car)           // void function show(T... items) - each value may be of any type
park(car, bus)                // void function park<T extends Vehicle>(T... vs) - every value a Vehicle (or a child)
```
**Understood as (to confirm):**
- With a condition (`extends`, `implements`), the values become one array of that type - the usual case
- Without one, values of different types are a "pack" (as C++'s variadic templates): each keeps its own type, and
  the function is made once for each combination used; inside, each value can do only what a T without a condition
  can - be printed, compared with ==, passed on - and `foreach (T x in items)` runs the body once per value
- That needs functions taking several values first (`int... numbers` - SYN.034, designed: only main's
  `string... args` is built), so `T...` is its own part, after the conditions

- Done 2026-11-22: 33.2a generic functions - src/semantic/generics.py, tests/test_generics.py, example syntax_generics
- Done 2026-11-22: 33.2b generic structs - a copy per set of types (`Pair__int__string`), registered when a type or a call needs it
- Done 2026-11-22: 33.2c generic classes and methods on a generic struct - copied with it; a parent / interfaces / statics later (33.3)
- Done 2026-11-22: 33.2d conditions - checked at each use (call or type written); the generic code itself checked against them later
- Done 2026-11-22: 33.2e1 `int... numbers` / `T...` of one type - a List inside; values, an array or a List
- Done 2026-11-22: 33.2e2 a pack - a copy per combination of types, the loop written out per value
- Done 2026-11-22: 33.2f ranges `1...10` in a for / foreach and `case 0...9` (L7.7); D.169 proposed
- Done 2026-11-22: 33.2g a step on a whole-number range (D.170); `range(10, 0, -1)` counts down now
- Done 2026-11-22: 33.4 features tested together - tests/test_generics.py; every Ownership.md 3b row tested;
  Q.042 / Q.043 for the user
- Done 2026-11-22: 33.5 a generic's types from where it is stored (D.171) - `Garage<Car> g = Garage()`
- Done 2026-11-22: 33.6 a local taken from a parameter (D.172, B1) - strict: the function keeps it; `--interface` showing it is 33.7
- Done 2026-11-22: 33.3a a generic class with a plain parent and plain interfaces; fixed: a child held as its parent
  leaked its own object fields (freed / copied through the parent's helpers)
- Done 2026-11-22: 33.3b a generic parent or interface (`inherits Box<T>`, `implements Collection<T>`) - copied before
  inheritance from the types written; fixed: `e is Person` taken for never
- Done 2026-11-22: 33.3c statics on a generic class - one set per copy, `[generics] sharedStatics` (D.173)
- Done 2026-11-22: 33.3d1 a List of your own - `implements List<T>`, the core five written, the rest added (D.174)
- Done 2026-11-22: 33.3d2 a `List<int>` value holding a List of your own (D.175) - Task 33.3 complete
- Done 2026-11-22: 33.7 `--interface` shows a kept parameter `(kept)`, readonly ones, classes as classes
- (was) Next Action: the 33.2 example (was 16.3), then Task 33's close (FEATURES -> archive, Later list check)

### 33.3d - plan (to approve): another implementation behind `List<T>` (D.174, D.175)
**Settings:** none. **What it takes:** Fusion's List is a C block (`data`, `len`, ...) with 42 helpers, and some 190
places in the code generator read `->data[i]` / `->len` directly (indexing, foreach, print, `==`, copies, struct text) -
some write into an element in place (`xs[i].x = 5`), which a class's `get(i)` can't give. So D.175 (a `List<int>`
holding a class of your own) is a change through the whole code generator; done in two steps:

**33.3d1 A class implementing `List<T>` - the core five, the rest built from it (D.174)**
- `class Ring<T> implements List<T>` writes `len()`, `get(i)`, `set(i, v)`, `insert(i, v)`, `removeAt(i)`; Fusion
  adds every other List method the class doesn't write (add, contains, indexOf, remove, removeLast, clear, copyPart,
  sort, map, filter, reduce, join, toList ...), written in Fusion from the core five and added to the class as its
  own methods - so they are checked and compiled like any method (a class may write any of them itself to do better)
- on a `Ring<int>` value: every List method, `r[i]` / `r[i] = v` (get / set), `foreach` and `len(r)`, `print`
- a missing core method an error that lists the five; a method with the wrong signature names List's
- tests: each method on a program's own List (an array-backed one and a linked one), strict and relaxed, the leak
  check; example syntax_list_implementation

**33.3d2 A `List<int>` value holding any implementation (D.175)**
- `List<int> xs = Ring()` - a List variable, parameter, field or element holding one; each List operation first
  checks which it is (a flag in the block): the default goes the direct way as today, another through its class
- the ~190 direct uses go through small inline accessors (`len`, element at i); an element changed in place
  (`xs[i].x = 5`) on another implementation: get, change, set
- measured before and after (the examples, a List-heavy loop) - the default must stay as fast; if not, Q.046's C
  (a setting) is the fallback
- tests: every List test run again with a `Ring` behind the `List<int>`; the leak check

**Order:** 33.3d1 first (useful on its own - a List of your own with all 22 methods); 33.3d2 after it.

### 33.3 - plan (to approve): a generic class with a parent, interfaces or statics; another List<T> implementation
**Settings:** `[generics] sharedStatics` (33.3c, D.173 - default false: one set per copy); none else.
Today a generic class with a parent, interfaces or statics is an error ("comes later (Task 33.3)"). The passes for
inheritance (32.7), interfaces (32.5a) and statics (32.2c) run on the generic class itself, before it is taken out
and copied per set of types - so a part that doesn't mention T already works on the template; one that does needs
filling in per copy.

**33.3a A plain parent and plain interfaces** - `class Box<T> inherits Vehicle implements Printable`
- the error lifted for a parent / interfaces that don't mention T; each copy (`Box<int>`, `Box<Car>`) has the parent's
  fields and functions, its own table of virtual functions, answers the interface; `is`, casts, `super(...)`
- a `Box<Car>` given where a `Vehicle` or a `Printable` is expected; a List of them
- tests: each, strict and relaxed, the leak check; mistakes (a missing interface function) name the copy as written

**33.3b A generic parent or interface** - `class Special<T> inherits Box<T>`, `class Bag<T> implements Collection<T>`
- the parent copied for the same types first (`Special<int>` builds on `Box<int>`), then the child; an interface with
  T (`Collection<T>`, `Comparable<T>`) filled in per copy - a generic collection of your own in `foreach`
- a parent with other types (`class IntBox inherits Box<int>`, a plain class on a generic parent) too
- tests as 33.3a; `Bag<int>` as a `Collection<int>` value, its iterator

**33.3c Statics** - D.173: per copy; `[generics] sharedStatics = true` one for all
- `class Box<T>` with `static int made` - one per copy (`Box<int>.made`, `Box<string>.made`) or one for all; a static
  of type T only per copy; the set-up (forms A, B, C) run for each copy used
- tests: each form, the set-up order (32.2c)

**33.3d Another implementation behind `List<T>`** - D.174 (a core of five, the rest built from it), D.175 (a List value holds any; one check per call)
- `class Ring<T> implements List<T>` - what it must write (Q.045); `List<int> xs = Ring()` - a List variable,
  parameter or field holding it, every List method and `xs[i]`, `foreach`, `len` working on it; what it costs (Q.046)
- the default implementation stays as it is (never null, D.001 - code to an interface)
- tests: each List method on a program's own implementation; the default unchanged and as fast; the leak check;
  examples: syntax_generics / a new syntax_list_implementation; 45.10 (an array as a Collection) after it

**Order:** 33.3a, 33.3b, 33.3c, then 33.3d - each shipped on its own. FeatureTree, Decisions TYP.007 / COL.006,
showcase (Interfaces.fusion `List<T>` [designed 32.6] -> built), SYNTAX_REFERENCE examples (Rule 4).

### Parts, in order (each shipped on its own)
1. **33.2a Generic functions:** the forms above without conditions; T, K, V (and digits) without `<...>`; types from the
   arguments or written; one type or several (`<T, T1>`, `<K, V>`); T as a parameter, result, local, List<T> /
   Map<K, V> / T[]; an error when a type can't be worked out ("write first<int>(...)"); one C function per
   set of types, its C name from them (`fu_first__int`); `[generics] enabled` - off: a generic declaration an error
2. **33.2b Generic structs:** `struct Pair<A, B>`; `Pair<int, string> p = Pair(1, "a")`; fields, copies, ==, text
3. **33.2c Generic classes:** `class Box<T>`, its methods and constructor; `Box<Person>`; ownership as today
4. **33.2d Conditions:** `extends` / `:` (a class or struct and its children), `extends Number` (any number),
   `extends int` (only int), `implements` - one or two at once; on functions, structs and classes; what each lets
   the generic code do (Comparable: compareTo; Number: + - * / < >; Vehicle: its fields and methods); a type that
   doesn't meet one - a compile error at the use, naming the type and the condition
5. **33.2e `T...` and `int... numbers`:** a function taking several values (SYN.034) - an array, a List or
   values one by one; with a condition one type; without one a pack of types, the function made per combination
6. **33.2f Ranges `1...100` in a `for`** (user, 2026-11-22): the same `...` as 33.2e; tested next to `range(...)`;
   both ends included, no step, `10...1` an error suggesting `range(10, 0, -1)` (settled when built, D.161);
   L7.7 `case 0...9` with it if it fits
7. **33.3 Another implementation behind `List<T>`** (from 32.6) - a generic class implementing `Collection<T>`;
   45.10 (an array as a Collection<T> value) if it fits
8. **Docs:** spec 110 rewritten, SYNTAX_REFERENCE examples (Rule 4) - one with several types (`<T, T1>`, `<K, V>`)
   kept as a test, files/fusion.ebnf, files/Symbols.md (`:` and `...` get one more job each), the showcase,
   Decisions.md

**Tests going forward:** each part's tests use one type and several (`<T>`, `<T, T1>`, `<K, V>`), with numbers,
strings, structs and objects (the leak check on every one), and a condition broken on purpose for each condition.

**Not in this task:** generic interfaces of your own (`interface Stack<T>`) - after 33.2c if easy, else later;
variance (`List<Dog>` as `List<Animal>`) - no; generics in the self-hosted compiler - Task 35
- Done 2026-11-22: 33.2 example (examples/09_generics/generics_demo.fusion); Task 33 closed

### 45.10 - plan (approved and built 2026-11-22; A - ReadOnlyError): an array as a `Collection<T>` value (D.090 - an array's own implementation blocks remove)
**Settings:** none. Today a growable array (`int:[]`, on the heap - a block like a List's) is already taken where a
`Collection<int>` is expected, with the List's own table - so removing through the Collection works on it, which D.090
forbids; a plain or fixed array (`int[3]`, on the stack) isn't taken at all.
- **A growable array** given where a `Collection<T>` is expected: the array itself (shared, as a List is), with an array's
  own table - `iterator`, `length`, `isEmpty`, `contains`, `add` (it grows) work; `remove`, `removeAll`, `keepOnly`,
  `clear` a ReadOnlyError "an array keeps its items - remove isn't possible on an array (D.090)"
- **A plain or fixed array** (`int[3]`, `fixed int[3]`): a copy of its values in an array block - a stack array can't
  outlive its function, so the Collection holds a copy; the same table, and `add` / `addAll` a ReadOnlyError too ("an
  array keeps its size") - nothing through the Collection changes, so the copy can't be seen to differ from the array
- `arr.iterator()` on a one-dimension array - an `Iterator<T>` over it (D.090: arrays answer Iterator<T> too)
- arrays of 2 or 3 dimensions as a Collection: an error "comes later - give toList()"
- tests: each Collection function on each form, a `foreach` over the Collection, a Collection parameter given an array,
  strict and relaxed, the leak check; example syntax_array_collection (04_arrays); Arrays.md truth table row (Rule 4c)
- **To confirm:** the error kind - ReadOnlyError (exists; "this can't be changed that way") suggested; or a new one
  (e.g. FixedSizeError) - a new error kind is a language change

## 36.0 - a simple Fusion highlighter for VS Code and Sublime Text (auto-approved by the user, 2026-11-23 - built the same day)
**Settings:** none. In `tools/editors/`:
- `build_grammar.py` writes one TextMate grammar from the lexer's own tables (`src/lexer/keywords.py` - keywords,
  reserved words) plus the words that are keywords only in place (`byVal`, `readonly`, `step`, `foreach` ...):
  `vscode-fusion/syntaxes/fusion.tmLanguage.json` (VS Code) and `sublime/Fusion.tmLanguage` (Sublime Text, TextMate);
  `--check` (a check.py check: the grammar matches the lexer); `--vsix` packs the VS Code extension
- the grammar: `//` and `/* */` comments, strings with `{name}` / `{@1}` and escapes, chars, numbers (0x / 0b / 0o,
  `_`, decimals - `1...10` stays a range), keywords by kind (control, declaration, modifier, type, operator word,
  literal, reserved), function names (a name before `(`, after `function`), type names (capitalised, after class /
  struct / interface / enum), operators (`...`, `?.`, `??`, `===`)
- `vscode-fusion/package.json` + `language-configuration.json`: `.fusion` files, comment toggling, brackets,
  auto-closing, folding by indentation (all three styles are indented), indent after a block line
- installed into VS Code with `code --install-extension` (the user, 2026-11-23); FEATURES 36.0 / 36.1 / 36.2 / 36.3

---

## R11 - FSMA, the Fusion Structured Memory Architecture: set up the research (done 2026-11-24)
**Settings:** none now - the memory settings are proposals in FSMA.md; each goes into `files/spec/001-TomlSettings.md`
only once the user decides it (Rule 3b, D.161). **Order (user):** the research itself after R10 (money).

#### The rule of thumb (user, 2026-11-24)
- A Data Stack is just a stack in the heap with a purpose - nothing special about it
- What is special is how the Fusion compiler creates, fills and releases them
- The kinds of Data Stack are a guideline for the compiler, not a fixed list
- Rules added over time tell the compiler how to manage the memory properly

#### The Data Stack kinds (user's answers, 2026-11-24)
- `<Single>`, two forms:
  - form 1: the objects of the current frame, of whatever type they are;
  - form 2: one type (e.g. Car objects) with its internals and its children's types. The named Data Stack is an example of this form.
- `<Mixed>`: a grid of blocks, like a mini heap. A freed block is reused without the stack growing (v2's two columns). Gemini's version is not taken (Rule 3c).
- `<Scoped: Frame>`: Gemini's frame or loop arena, added next to Mixed **as needed**. It doesn't replace Mixed.
- `<General>`: the catch-all: one-time, short-lived, or fitting nowhere else. It uses size classes and a free list (Gemini agrees).
- `<String: StringPool>`: each distinct string stored once and reused.
- `<Type: NamePool>`: a named pool that holds only one type of object, with its child objects (form 2 of Single, named).

#### Files: where each goes (moved with `git mv` / Move-Item, never deleted)
- `files/Research/Memory/FSMA/`:
  - `MemoryAllocation.md` (was `memoryalocation.md`, the primer);
  - `MemoryAllocationNew.md` (was `memoryalocation new.md`, Data Stacks A/B/C);
  - `Gemini_FSMA_Review.md` (was `fusion_structured_memory_architecture_review_plan.md`).
- `files/Research/Memory/FSMA/images/` - the five SVGs, names kept:
  - v1 Simple (the overlap under "Result collection" fixed 2026-11-24);
  - v2 Complex (**the main image**);
  - v3 Complex to fix (where FSMA needs care);
  - Hierarchy (where data lives on hardware);
  - Register-Only (hardware and devices with little or no memory, HIDL).
- `files/Research/Memory/GooseVsRust.md` - next to `Points.md` (R6); ChatGPT's notes from before and after the FSMA talk.
- `files/Research/Services/Gemini_Service_Review.md` (was `fusion_service_concurrency_review_implementation_plan.md`).
- Already in `Notes/` (the user moved them): the old images.

#### New: `files/Research/Memory/FSMA/FSMA.md` - the abstract of every rule and setting
1. **What FSMA is.**
   - The Primary Stack, then a heap of Data Stacks, then the Memory Manager; the rule of thumb above.
   - v2 is the main picture; the images and their roles.
2. **The kinds.** The list above, each with:
   - what it holds;
   - how a block is allocated and freed (bump, grid slot, free list, interned);
   - when the whole stack is released (reset or destroyed).
3. **The rules - proposals, each a decision for the user:**
   - **A1:** ownership stays first (D.013). A Data Stack only decides *where* an object lives; who owns it is still decided by the ownership rules.
   - **A2:** every Data Stack has one owner: a frame, an object, a service or the program. It is released when that owner ends.
   - **A3:** Gemini's R1, outlives. A longer-lived stack never holds a reference into a shorter-lived one; this is our "a borrow is never stored" (MEM.003) taken to stacks.
   - **A4:** Gemini's R2, promotion. A value that escapes its stack (returned, or stored in a longer-lived stack) is allocated in the longer-lived one from the start, decided at compile time.
   - **A5:** Gemini's R3. Nothing borrowed from a service's stack outlives the request (S3).
   - **A6:** a service owns its Data Stacks. Only its worker allocates in them, so there are no locks (S1, S8).
   - **A7:** a hot-path service's stacks are made in its set-up block and never grow while it runs (H1, H8).
   - **A8:** a slot in Mixed or a NamePool is reached by a handle with a generation number, so a reference to a reused slot is caught, not followed (ChatGPT).
   - **A9:** moving a value into a service moves its whole page when it lives alone in a NamePool; otherwise it is copied (Gemini).
   - **A10:** GC and MANUAL objects live apart (MEM.005). A Data Stack holding a GC root registers it (Gemini's issue 5).
   - **A11:** the Memory Manager must never be a bottleneck: each thread or service has its own; nothing is global except read-only pools.
4. **Memory profiles,** chosen by the target (Register-Only image):
   - FULL: stack, heap, Data Stacks;
   - STATIC: fixed RAM, no heap; Data Stacks become static regions sized at compile time;
   - REGISTER-ONLY: registers and ROM, no RAM allocation.

   They are tied to `[stdlib] layer` (std / alloc / core) and HIDL (Task 41).
5. **Settings - proposals only (names to decide), each with a safe default:**
   - `[memory] model = "fsma" | "heap"`: FSMA on, or today's plain heap;
   - `[memory] profile = "full" | "static" | "registers"`;
   - `[memory.stacks] general = "freeList"`, `mixedSlots = true`, `scoped = false` (Gemini's frame arena when needed);
   - `stringPool = true`, `initialSize`, `growBy`, `maxSize` (an error, not a crash, when full);
   - `[memory.stacks] handles = "generation" | "pointer"` (the safety check against speed);
   - `[memory.pools.<Name>] type = "Customer"`, `children = true`, `initialSize`: a named pool;
   - `[memory.services] ownStacks = true`; `hotpathPrefault = true`;
   - `[memory] strategy` (existing: ownership / GC / manual - MEM.005) and how it meets FSMA.
6. **Gemini's review,** what we take and what we don't:
   - taken: A3, A4, A5, A6, A9, the C mark/restore blueprint;
   - not taken: Mixed replaced, Single as one type only.
7. **Open points for the research:**
   - choosing a kind from the code (by type, by owner, by a word in the code, or by toml);
   - growing a stack (chained pages, as in Goose, against copying);
   - fragmentation in Mixed;
   - measuring against today's counting (benchmarks, L16.0).

#### FEATURES and other files
- **FEATURES "Research": new `#### R11 FSMA` (after R10), its files linked:**
  - R11.1 the kinds and how each allocates;
  - R11.2 the rules A1-A11;
  - R11.3 the memory profiles (with Task 41, `[stdlib] layer`);
  - R11.4 the settings;
  - R11.5 Gemini's v3 checked point by point;
  - R11.6 the prior work: Goose's data stacks, Zig's allocators, Rust and arenas, Erlang's per-process heaps (with R6 and R4.3);
  - R11.7 the decisions for the user, then a task.
- **R3, Gemini's service review linked:**
  - its edge cases 1, 4 and 5 answer R3.4 (plus cycles across several services), R3.2 (PENDING, then CLAIMED or CANCELLED) and R3.3;
  - new: R3.9 what a `run` block may capture (a copy, a move or another service - S6);
  - new: R3.10 a `[blocking]` mark, so a service doing I/O gets its own worker (AUTO becomes SINGLE);
  - new: R3.11 the lowering tiers 0-4 against Service.md rule 2.
- **R6.2 gets the CLAUDE.md links:** TinyCC (bellard.org/tcc and TinyCC-builder) and Goose's threads reference (also R3).
- **Decisions.md:** MEM.009 points to R11 (still DESIGN); no new decision rows until the research.
- **FeatureTree.md:** a "Memory: FSMA" line, marked designed or researching.
- **Main.md:** one line per moved or new file. Research folder notes as needed.
- **CLAUDE.md:** the memory, image and Gemini notes, and the three links, come out once they live in FEATURES and R11.
- **Checks:** `python check.py --docs`; then left uncommitted for review (Rule 7).

---

## Task 47.1 - long and short (done 2026-11-24)

**47.1 `long` (64-bit) and `short` (16-bit)** - reserved words today (tokens exist), not types
- the type in every place a type goes: variables, parameters, results, fields, arrays, List / Map elements, `T`
- literals: a whole number past int's range is a long (`long big = 5000000000`); one that fits stays an int and widens
- arithmetic checked for overflow as int is (`[numbers] overflowWrap` the same); `int` -> `long` widens by itself,
  `long` -> `int` / `short` only through `toInt(x)` / `toShort(x)` - an OverflowError when it doesn't fit (D.003)
- printing, `format`, interpolation, `toString`, `==` / `<`, `toLong(text)`; mixed int / long gives a long
- tests: limits (min / max of each), overflow both ways, widening, the checked conversions, in collections; example
  syntax_long (01_basics); FusionTypes.html, Decisions TYP.002 BUILT

---

## 36.8 - Fusion's colours: one palette, changeable, colour-blind safe (done 2026-11-24)
**Settings:** none (editor colours, not fusion.toml). The grammar only names each piece (`keyword.control.fusion` ...);
a theme gives the colours. Today the developer's own theme colours Fusion; this adds Fusion's palette:
- `tools/editors/colors.json` - one file, the colours by role (keyword, declaration, modifier, type, function, string,
  interpolation, number, comment, operator, literal, reserved) in four palettes: Fusion Dark, Fusion Light, Fusion
  Colour-Safe Dark, Fusion Colour-Safe Light; a developer changes a colour there and runs build_grammar.py
- colour-blind safe: the Colour-Safe palettes from the Okabe-Ito colours (safe for the three common kinds of colour
  blindness); never colour alone - keywords bold, comments italic, so a piece is told apart by its style too; every
  colour meets WCAG AA contrast (4.5:1) on its background - a test checks it
- written from colors.json by build_grammar.py: four VS Code colour themes (token colours only - the editor's own
  colours stay the default dark / light), Sublime Text colour schemes, and the tutorial site's fusion-code.css (the
  same colours on the site as in the editor; a colour-safe switch on the site later with the JS)
- a developer may also override any piece in their own editor settings (`editor.tokenColorCustomizations`) - written
  up in tools/editors/README.md
- tests: the palettes cover every scope the grammar uses, the contrast check, the written files in step (the editors check)

---

## Task 47.7 - int128 and int256 (done 2026-11-25)

**47.7 `int128`, `int256`** (D.179) - signed whole numbers, as long (47.1) one size up
- C: `__int128` (native - two registers) and C23 `_BitInt(256)` (GCC 16 - tested)
- every place a type goes; literals past a long; widening long -> int128 -> int256; narrowing checked
  (`toLong(x)`, `toInt128(x)`); overflow checked (+ - * / % and minus); wrapping in `unchecked`
- printing: its own to-text (printf has no format for them); `toString`, `toInt128(text)`, Map keys, sort, match
- tests as tests/test_long_short.py; example syntax_wide_numbers

---

## Task 47.8 - decimal (done 2026-11-25)

Built with `[numbers] rounding` (not a new `[decimal]` section) and the maximum scale fixed at 18 (no `maxScale` setting yet).

**47.8 `decimal`** (D.182) - exact base-10: a whole number and its scale (how many places)
- the whole number an int128 - 38 digits (SQL's DECIMAL(38, s), more than C#'s 28) - so science and engineering
  get room, and every step stays exact
- **Exact for money and finance - no drift:**
  - + - * are always exact (no rounding at all);
  - only a division that doesn't end (1 / 3) needs rounding, and it is rounded once, by the mode named or
    `[decimal] rounding` (exact makes it an error);
  - 0.1 + 0.2 is 0.3 exactly;
  - its limit is digits (38), never accuracy - past 38 is an OverflowError, never a lost place
- a literal `1.323242` where a decimal is expected keeps its places; adding lines up the scales (keeps the larger);
  multiplying adds them (capped by `maxScale`, rounding once if past it)
- `value`, `scale`, `toString()` ("1.323242"), `round(places, mode)`, `toDouble()` (said to be inexact), `toDecimal(text)`
- a rate is a decimal (Q.052): `price * 1.155`, `price.percent(15.5)`

---

## Task 47.2 - money and the Currency module (done 2026-11-25)

**47.2 `money`** (D.021, D.180-D.187) - a sealed 16-byte value struct built into the compiler
- C: `typedef struct { int64_t value; uint8_t scale; char currency[3]; char symbol[4]; } fusion_money;`
  (16 bytes, 8-aligned, two registers)
- On older CPUs or restricted targets the compiler may override these sizes for the final output - rechecked with
  HIDL (FEATURES 41.11, user 2026-11-24)
- fields read as a struct's (`m.value`, `m.scale`, `m.currency`, `m.symbol`); made by `money(123.45, "ZAR", "R")` or
  `money price = 123.45` (scale from the places written - D.176); a symbol over 4 bytes a compile error until the
  Currency module gives short codes (D.184)
- by the compiler, with no call:
  - `a + b`, `a - b`: the scales lined up, the larger kept (100.05 + 200.125 = 300.175);
  - `a * 3`: the value multiplied;
  - `==`, `<`: by amount;
  - the currencies the same or one empty (the result takes the one set), else a compile error where it can be
    seen, or a CurrencyError;
  - overflow checked; the steps in between in int128 (D.178)
- by the Currency module's static methods (Currency.fusion, written in Fusion - 43.3 starts here):
  - `Currency.convert(m, "JPY", "ZAR", 0.11)`;
  - `round(m, places, mode)`, dividing, `percent`, `split` (the parts add up exactly);
  - formatting.
  - `m.convert(...)` written as a method is the same call. The default rounding is `[money] rounding = "halfEven"`.
- money * money an error; `toDecimal(m)` / `toMoney(d)`
- printing by the compiler, not as a struct: `R100.05` with a symbol, `100.05` without (D.187)
- tests: every operation, currencies (same, empty, different), scales, the struct's size (16), printing, the
  Currency statics (convert, round, split sums); example syntax_money

---

## Task 47.6 - ranges over decimals and money (done 2026-11-25)

**47.6 Ranges over decimals and money** (47.6a-f in FEATURES, D.170)
- `[ranges] decimals = false` (default): `0.5...2.5` the error saying how to turn it on (today's message, kept)
- `for x in 0.5...2.5 step 0.5` - each value start + n * step (no drift); `stepRequired`, `defaultStep` 0.1,
  `rangeMaxStep` 3; a step that misses the end - the 33.2g rule
- money ranges exact (whole minor units); `case 0.0...0.5` in a match on a double
- tests per D.170's table; example syntax_ranges grows a decimal part

---

## Task 47.3 - an enum as a built-in value struct (done 2026-11-25)

**47.3 An enum as a built-in value struct** (TYP.005, D.188-D.194, files/Value_Structs.md) - replan 5, 2026-11-25 -
waiting for approval
The developer writes the values, fields, an optional private constructor and methods; the compiler makes each value a
static const struct (never on the heap, never pooled) with `id`, `enumTypeName`, the fields, `toString()`, `value()`.
A variable holding one only borrows it.
```fusion
enum Planet
    MERCURY(3.303e23, 2.4397e6, "Mercury")       // id 0
    EARTH(5.976e24, 6.37814e6, "Earth"), 200     // id 200
    201, MARS(6.421e23, 3.3972e6, "Mars")        // id 201

    public const double mass
    public const double radius
    public const string name

    double function gravity(double kg)
        return 6.67e-11 * mass * kg / (radius * radius)

    string function toString()
        return name

enum Status
    200, OK
    403, ERROR

enum Primes                                      // no fields: each value a const fixed array
    SMALL(2, 3, 5)
print("{@1} {@2} {@3}", EARTH.mass, Status.fromValue(403), SMALL[1])    // 5.976e24 ERROR 3
```
- 47.3a Setting `[enums] upperCaseNames` (D.194): false / true (a warning) / strict (an error); fusionSettings.xml
- 47.3b Parsing: values first - `NAME`, `NAME(args)`, an id at the front or back; then fields, an optional
  `private Enum(...)` and methods; `const` / `static` before `enum` accepted and changing nothing
- 47.3c Ids (D.189): counted from 0, a written one used, then the next id not used; a clash a compile error; `id`,
  `value()`; `fromValue` / `fromString` (D.193)
- 47.3d Fields (D.190): the allowed types; always const; `public const` read from anywhere, else only inside the enum
- 47.3e Constructor and values (D.191): optional private Enum - its body worked out when compiling; else the fields filled
  in order; no fields - a const fixed array per value, `EARTH[i]` (out of range an IndexError, written a compile error)
- 47.3f Methods and toString() (D.192): read only, whatever `[structs] functions` says; toString() wherever the value
  becomes text; no inheritance or interfaces
- 47.3g Ownership: a borrow of a static value - never moved, copied or freed
- 47.3h C: one `static const` table of structs per enum (strings literals); a value is its index - the borrow; match / ==
  by index; a method a C function taking the index; a null value (-1, D.051) read - a NullError
- 47.3i Capitals: the examples, SYNTAX_REFERENCE and the showcase renamed (Red -> RED ...)
- Tests: tests/test_enum_fields.py (every field type, ids, constructor, arrays, methods, toString, fromValue, null, the
  borrow, upperCaseNames three ways, every error); one example, syntax_enum_planets (06_match_and_enums)
- Settings: `[enums] upperCaseNames` (new, default false)

---

## Task 47.10 - an enum value alone anywhere (done 2026-11-27)

**47.10 An enum value alone anywhere** (D.197, extends D.150) - plan, waiting for approval
```fusion
enum Status: OK FORBIDDEN
enum Light: RED GREEN
enum Color: RED BLUE

print(OK)                      // Status.OK - only one enum has OK, no variable is named OK
Status s = OK                  // as today (D.150) - the type known
print(RED)                     // error: 'RED' is Light.RED or Color.RED - write which
int OK = 3                     // a variable named OK ...
print(OK)                      // ... error: 'OK' is Status.OK or the variable OK - write which
```
- 47.10a A value's name alone anywhere (print, interpolation, an argument to any function, an expression) is that
  enum's value when exactly one enum has it and no variable, constant or function in scope has the name
- 47.10b Shared by two or more (enums, a variable, a module constant, a function): a compile error listing each -
  "'RED' is Light.RED or Color.RED - write which"; never a silent pick
- 47.10c Where the type is known (D.150 - a parameter, a declaration, a comparison, a case) the enum expected still
  decides: `Light l = RED` is Light.RED even though Color has RED; a variable of that name there stays an error
- 47.10d The message today ("'JUNE' alone is an enum value only where that enum is expected") goes; the SYNTAX_REFERENCE
  section "An enum value alone" and its example grow `print(JUNE)`
- Tests: tests/test_enum_bare.py (or the existing bare-value tests extended) - unique, shared by enums, shared with a
  variable / constant / function, inside interpolation, the D.150 places unchanged
- Settings: none

---

## Task 47.11 - an enum value written with its enum (done 2026-11-27)

**47.11 Enum values written with their enum** (D.199 - replaces D.150, D.197) - replan, waiting for approval
```fusion
Status s = Status.OK              // Status.OK - anywhere
match s
    case OK, Status.FORBIDDEN     // in a match: either form - s is a Status, so OK is Status.OK
        ...                       //   (even when another enum has an OK)
Status t = OK                     // error: write Status.OK
print("{@1}", OK)                 // error: write Status.OK
int OK = 3                        // just a variable - nothing to choose between
```
- 47.11a A value alone outside a match's cases: a compile error "write Status.OK" (or, two enums having it, naming
  each); a variable with a value's name is simply that variable
- 47.11b Match cases on an enum: `case OK` and `case Status.OK` both; the subject's enum decides
- 47.11c The built-in enums written in full: `round(x, 2, Rounding.halfUp)`, `m.setStorage(Storage.FLAT)`,
  `g.expand(Dimension.ROWS, 1)` - their docs, examples and tests
- 47.11d 47.10's code goes (bare_enum_anywhere, shares_enum_name, bare_enum_receiver for EARTH.mass - now
  Planet.EARTH.mass), with D.150's places (parameter, declaration, comparison)
- 47.11e The examples, SYNTAX_REFERENCE (syntax_enum_bare becomes "an enum value is written with its enum"), the
  showcase, Value_Structs.md, DataStructures.html, tests; JUNE / Months only as examples - a Month enum comes with the
  date and time library (43.1)

---

## Task 47.12 - [source] shadowing (done 2026-11-27)

**47.12 `[source] shadowing`** (D.200) - replan, waiting for approval
- false (default): a variable, parameter or loop variable with the name of one further out - an outer block, a loop
  variable, a parameter, a module variable or constant - is a compile error naming where the other is
- true: allowed; a name means the nearest - this block, the blocks around it, the parameters, the module
- Reaching the outer one while shadowed (other languages below): a module variable by its full name (`main.total` -
  to confirm the form), a class field by `this.total` (as today); an outer local can't be reached - rename one
- fusionSettings.xml, project_config, the settings doc; tests both ways; any example or test shadowing today renamed
- Settings: `[source] shadowing` (new, default false)

How others handle reaching the outer variable:
- C, C++, Go, JavaScript, Swift, Rust: the inner hides the outer; no way back to an outer local - rename (C++ `::x`
  reaches only a global; Rust even allows `let x = x + 1` in one scope, on purpose)
- Java, C#: a local can't shadow another local (a compile error - C# CS0136); a field can, reached by `this.x`
- Python: `nonlocal x` / `global x` before assigning changes the outer one
- Kotlin: allowed with a warning; Go's vet tool warns

---

## Task 47.9 - number notations (done 2026-11-27)

**47.9 Number notations** (D.195, D.196 - FEATURES 47.9) - plan, waiting for approval
```fusion
double g = 6.67e-11              // exponents: e or E, a sign, digits - `1e6` too (no point needed)
float f = 1.5e3f                 // with the f / d suffix and `_` (1_000e3)
decimal d = 1.25e2               // exact for decimal and money: 125 (the places written less the exponent, never below 0)
long big = 0xFFFF_FFFF_FFFF      // hex / binary / octal past 32 bits: a long, int128 or int256 by its value
let price = 19.99m               // money - the places kept (D.196)
let rate = 0.155dec              // decimal
double half = .5                 // error: write 0.5 (D.195)
double five = 5.                 // error: write 5.0
```
- 47.9a Exponents (lexer `parse_float`): `6.67e-11`, `5.976E24`, `1e6`; with `_` and f / d; a written number with an
  exponent is a double unless stored as a float or a decimal / money (then its digits exactly, as 47.8 does); past a
  double's range (`1e400`) a compile error, never infinity; too small (`1e-400`) a compile error, never 0
- 47.9b Hex / binary / octal past 32 bits: up to 32 bits stays today's rule (a 32-bit pattern - `0xFFFFFFFF` is -1,
  18.3.6d); past it the value as a long, then int128, then int256 - as written whole numbers (47.1, 47.7); past 256
  bits an error
- 47.9c A digit on both sides of the point (D.195): `.5` and `5.` compile errors saying "write 0.5" / "write 5.0";
  the tests that write `2.` today get `2.0`
- 47.9d Suffixes (D.196): `19.99m` money and `0.155dec` decimal - a whole number too (`5m`, `3dec`); places kept as
  written; for `let` / `var` and anywhere a type isn't written; `d` stays double; a suffix on a hex number an error
- 47.9e Named special values (with 47.4 later): `Double.MAX`, `Double.MIN`, `Double.EPSILON`, `Double.INFINITY`,
  `Double.NAN` and the same for `Float` - infinity and NaN only by name, never written as a number
- 47.9f Everything that reads numbers: the editors' grammar and the Markdown preview (build_grammar.py), the self-hosted
  lexer (selfhost/lexer - its tokens are compared with the Python lexer's on every example), fusion.ebnf + its page
- Tests: tests/test_number_notations.py; SYNTAX_REFERENCE: the numbers section grows the new forms
- Settings: none

---

## Task 47.4 - the built-in enum FusionType (done 2026-11-27)

**47.4 The built-in enum `FusionType`** (TYP.005, files/FusionTypes.html) - plan, waiting for approval
```fusion
print("{@1}", FusionType.INT.max)          // 2147483647 - an int
bool b = FusionType.BOOL.max               // true - each value's MIN / MAX / DEFAULT is that type itself
print("{@1} {@2}", FusionType.DOUBLE.size, FusionType.STRING.canBeNull)   // 8 false
for t in FusionType.values()
    print("{t}: {@1}", t.kind)              // INT: value ... LIST: ref
```
- 47.4a The enum: one value per type in FusionTypes.html - INT BYTE SHORT LONG INT128 INT256 FLOAT DOUBLE DECIMAL MONEY
  BOOL CHAR STRING BYTES (and LIST MAP STRUCT CLASS ENUM ERROR, without MIN / MAX)
- 47.4b Fields every value has: TYPE ("int"), KIND ("value" / "reference"), SIZE (bytes; -1 when it grows),
  CAN_BE_NULL (bool) - plain enum fields (47.3)
- 47.4c MIN / MAX / DEFAULT - a field whose type is the value's own type (INT.MAX an int, DOUBLE.MIN a double): the one
  thing 47.3 can't give, so built in; a type without them (STRING.MAX) a compile error saying so
- 47.4d Added to a program that uses it (as Rounding is); the same numbers as 47.9e (`FusionType.DOUBLE.MAX` is
  `Double.MAX`) and the compiler's own range checks - one table in the compiler, FusionTypes.html checked against it
- Fields in camelCase (D.201): type, kind, size, canBeNull, min, max, default
- Tests tests/test_fusion_type.py; example syntax_fusion_type; Settings: none

---

## Task 47.5 - fixed(n) (done 2026-11-27) - Task 47 complete

**47.5 `fixed(n)`** (D.020, D.064, TYP.006 - files/Arrays.md) - plan, waiting for approval
```fusion
fixed(10) string code = "AB-123"           // at most 10 characters; the values may change
code = "TOO-LONG-CODE"                     // written: a compile error; from a value: an error while running
fixed(14) List<Person> people              // at most 14; the 14 slots reserved at once - adding never grows it
fixed(3) Map<string, fixed(15) string> codes
fixed int numbers[10]                      // an array that never takes another size (D.141's `fixed` form)
```
- 47.5a `fixed(n)` on a List / Map: at most n elements / keys, the n reserved when made (one allocation, never
  grown); adding the n+1th a CapacityError (D.202); lower is fine, a value is never cut (D.020)
- 47.5b `fixed(n)` on a string: at most n characters - a written value checked when compiling, others while running;
  an ordinary string with its length checked, inline later with FSMA (D.203)
- 47.5c `fixed(n)` on a struct field, a parameter (`fixed(10) string code` - a longer argument an error), a List's
  element type (`List<fixed(15) string>`), a Map's value type
- 47.5d n is a whole number constant - written, or a `const` (`fixed(MAX_NAME) string name` - the hardware's or a
  setting's size later, H9); n of 0 or below an error
- Tests tests/test_fixed.py; example syntax_fixed; Settings: none

---

## Task 47 - the decided points (moved 2026-11-27, Task 47 complete)

## Task 47 - Types: wide numbers, decimal, money, ranges (replan 2 - 2026-11-24, every question answered)
**Decided (user, 2026-11-24 - D.176-D.187):**
- `int128` / `int256`: signed, used like any number - no byte[16] / ArrayLarge type.
- `decimal` is built first, for money, science and engineering.
- `money` is a sealed value struct built into the compiler: `value` (long), `scale`, `currency` (a fixed 3-char text,
  empty by default) and `symbol`. Never on the heap, never pooled.
- The scale is how many places the value holds (1323242 at scale 6 is 1.323242); adding keeps the larger scale.
- Two currencies must be the same, or one empty; `convert(from, to, rate)` first otherwise.
- halfEven rounding, an operation may name its own mode, and `[money] rounding = "exact"`.
- The steps in between are done in int128, rounded once.
- Money is 16 bytes: `value` 8, `scale` 1, `currency` 3, `symbol` 4 (D.184). One money type, convertible to and
  from decimal (D.185).
- Money is only a container: the compiler does `+ - *` and comparing itself; everything with rules is a static
  method of the Currency module that the compiler calls (D.186).
- The symbol is for display only: `R100.05`, or `100.05` without a symbol (D.187).
**Order:** 47.7, then 47.8, then 47.2, then 47.6 - each shipped on its own; 47.3-47.5 after (Q.049).
**Settings:**
- `[money] rounding` (halfEven | halfUp | down | up | exact - D.177);
- `[decimal] maxScale` (18);
- `[ranges] ...` (D.170) with 47.6.
- Each goes into fusionSettings.xml once built. No `[money] currency` - empty is the default (D.183).

---

## Task 57 - Namespaces and modules (done 2026-11-28)

## Task 57 - Namespaces and modules (replan 2 - 2026-11-27, D.204-D.213)
**Today (built 18.4, 32.2h):** a folder is a module (`geometry/shapes/` is `geometry.shapes`, used as `shapes.x`);
`namespace X` is a free first line that only shares `internal` names; `money.round` is `fu_money__round` in C.
**Decided (user, 2026-11-27):**
- the folder gives the namespace and module; the lines optional, a mismatch an error (D.204);
- a namespace groups related modules in a folder; a module holds classes, static variables, structs, interfaces and
  static functions (sparingly) - for structured code, naked files and scripts excluded (D.205);
- the project's settings file lists its external libraries, else the import gives a path (D.206);
- `internal` is the namespace (D.207); `import SQL as Q`, full names, `Fusion.Core` always imported (D.208);
- two imported modules with the same name an error until aliased; a reverse domain a longer namespace (D.209);
- `Fusion` reserved, `Fusion.Currency` (D.210)
- structured = a module in a namespace (D.211); static added with a warning, who may be private (D.212);
  `[libraries]` and an import with a path (D.213)

**Steps** (each shipped on its own):
- 57.1 The lines and the folder (D.204, D.207):
  - the parser reads `module Name` after `namespace A.B` (both optional, the first lines, before the imports);
  - the loader works out each file's namespace and module from its folder - `SQL/Database/` is namespace SQL, module
    Database; a line that doesn't match is an error naming both;
  - `internal` follows the folder's namespace, no longer a free line - the shop example and the tests checked
- 57.2 What a structured module holds (D.211, D.212):
  - structured = a module inside a namespace; a module folder without one and the main file stay free;
  - a top-level function or variable without `static`: the compiler adds it, with a warning "write public static"
    (functions) / "write static" (variables);
  - a function public (added when nothing is written) or internal - private an error; a variable private by
    default, public or internal when written;
  - interfaces and enums public and static by default, may be private; structs and classes public by default,
    internal or private; error types and constants allowed;
  - `private` on a top-level type = its module (internal = the namespace) - D.008 replaced for types, and the
    "write internal" error kept for functions;
  - a static function called by its module's name (`Money.make(5)`); FusionTemplate.md updated (the namespace a
    folder now, the module line, the static items, the visibility table)
- 57.3 Finding libraries (D.206, Q.083):
  - `[libraries]` in fusion.toml: a namespace and its folder (`SQL = "C:/vendor/SQL"`); relative to the program's
    folder;
  - `import "C:/vendor".SQL.Database` - a quoted folder, then the names, for a library not listed;
  - the order: the program's folder, `[libraries]`, Fusion's own; the same module found twice an error naming both
- 57.4 Importing (D.208, D.209):
  - `import SQL as Q` - a namespace; `Q.Database.x` loads Database when used;
  - the full name `SQL.Database.x` once imported; two imported modules with the same name an error until one or
    both get an alias (today's rule kept);
  - `com.example.SQL` - a longer namespace in nested folders (tests);
  - the scope-aware rewrite in loader.py learns the longer names; C names `fu_SQL__Database__x`
- 57.5 Fusion's own (D.208, D.210):
  - `Fusion` reserved - a program's `namespace Fusion` (or a folder Fusion/) an error;
  - `Fusion.Core` - the built-ins' namespace, imported implicitly everywhere; `Fusion.Core.print(...)` its full name;
  - src/stdlib/Currency.fusion moves to src/stdlib/Fusion/Currency/ - module `Fusion.Currency`, still added when
    money is used (C names and the tests that name them updated);
  - `namespace Core` becomes `Fusion` / `Fusion.Core` in FusionTemplate.md and the showcase
- 57.6 `--interface` shows `namespace SQL` / `module Database` and works on a namespace (`--interface SQL`)
- 57.7 Examples and docs:
  - a new example `examples/13_projects/suppliers/` - two suppliers' `Database` modules, `[libraries]`, an alias, a
    full name, a static factory function, `internal` across a namespace;
  - shop, wordcount and the self-hosted compiler unchanged and still passing (Q.081 A);
  - SYNTAX_REFERENCE modules section, files/spec/150-Modules.md (the earlier `module.fusion` design removed),
    fusion.ebnf + page, FeatureTree, the showcase, MOD.012 BUILT, MOD.005's library part

**Tests:** tests/test_namespaces.py - every row of a truth table (Rule 4c) in files/spec/150-Modules.md: the line
written / not written / not matching x a module with / without a namespace x what it holds (static or not) x found in
the folder / `[libraries]` / a path / twice x imported as the module / the namespace / an alias / the full name - each
row a test; the existing module tests unchanged.
**Settings:** `[libraries]` (a namespace and its folder, default none) - new; into fusionSettings.xml,
project_config.py, the settings doc and the showcase toml once built.
**Not in this task:** FEATURES 57.8 (one module, one library - needs `extern`); importing only some names
`import geometry { square }` (MOD.005's other half - stays [DESIGN]).

---

## Task 56 - Loop safety: the check keyword (done 2026-11-28)

## Task 56 - Loop safety: the `check` keyword (plan - 2026-11-28, approved - D.214-D.220)
**Today:** `check` is a reserved word (Task 61) - nothing more; `loop` a keyword without a statement; no loop
labels, no `exit loop`, no iteration limit.
**Decided (user, 2026-11-09 - to confirm):** the name `check` (also a debug tool); after each pass, by the pass count;
not for normal program control - a shutdown, a loop limit; it exits the loop when true; no break / continue in it;
`exit loop` to an outer loop; the forms `check`, `check 20`, `check >= 10000`, `check not isHealthy()`,
`check 50 not isHealthy()`, `check InterruptSignal.Stop`, `check interrupt(signal, data)` (the last two with Task 42).
Q.084-Q.090 answered A (D.214-D.220).

**Steps** (each shipped on its own):
- 56.1 The answers into Decisions.md; spec 070 rewritten to them (56.2): the old 1,000,000 default, the
  attributes, `fusion.config.max_iterations`, the RAM / CPU text removed
- 56.3 Loop labels (Q.089): `outer: for ...`, `break outer` / `continue outer` - C labels and gotos; an unknown or
  unused label an error
- 56.4 The `with` part and `check` (Q.084-Q.087): parsed in the three block styles; a check with a condition runs
  its block and ends the loop; without one, every pass / every Nth, and the loop carries on; `check >= N`;
  `loop.count`; `exit loop` / `exit loop outer`; break / continue in a check an error; the C - a pass counter only
  in a loop that has checks
- 56.5 `[safety] maxIterations` (Q.088): a counter in `while` / `loop` when above 0; a LoopLimitError (a new
  built-in error) naming the line and the limit; a loop's own `check >= N` instead
- 56.6 Examples and docs: SYNTAX_REFERENCE (Rule 4), fusion.ebnf + page, fusionSettings.xml, the settings doc, the
  showcase, FeatureTree, SYN.033 BUILT
- Not in this task: `check interrupt(...)` / `check InterruptSignal.Stop` - Task 42 (FEATURES 56.7 -> 42.26, 42.27);
  the `loop { }` statement itself (L7.2)

**Tests:** tests/test_loop_checks.py - a truth table in spec 070 (Rule 4c): each form x each block style x with /
without a condition x labels x the limit on / off - each row a test; with and without a null in a check's condition
(Rule 4b).
**Settings:** `[safety] maxIterations` (a whole number, default 0 = no limit) - new; fusionSettings.xml,
project_config.py, the settings doc, the showcase toml once built.

---

## Task 58 - Script mode (done 2026-11-28)

## Task 58 - Script mode: Fusion written and run like a Python script (plan 3 - 2026-11-28, approved - D.221-D.229)
**Today:** `python main.py program.fusion` writes program.c and program.exe next to it (and a settings.toml when there is
none); it is then run by hand; a statement at the top of a file is a parse error; `main(string... args)`, `exit(n)`.
Decided D.221-D.229.

**Steps** (each shipped on its own):
- 58.1 Statements at the top (D.222, D.225): the parser takes statements at the top of a file; a file without
  `main` gets one made of them, in order; its variables become module variables set where their line runs, so
  functions see them; classes, structs, enums, interfaces and imports as in any file; a file with both `main` and
  statements at the top an error; `args` (none or many); the `#!` first line
- 58.2 `Fusion.Settings { ... }` (D.224, Q.096-Q.098): first in the file (after a `#!`); the name alone or
  `section.name`; the same checks as the settings file; used instead of the settings file; only the starting
  file's - another file's ignored with a warning; in a program with `main` too
- 58.2b The settings file (D.227, Q.099 A): none written any more - none means the defaults (`--no-new-config` and
  31.2's new file go); the file is `settings.toml` (/ .yaml / .yml / .json / .ini) - every settings.toml in examples/
  and the tests renamed; `settings.toml` stays the reference (files/showcase/); spec 001, CLAUDE.md, the docs
- 58.3 `python main.py run tidy.fusion [arguments]` (D.221, D.223, D.224): builds into the cache folder - a hash
  of the script, the files it imports, its settings and the compiler's version; unchanged - the kept program runs at
  once; where the cache folder can't be written, next to the script; the arguments passed, the exit code passed
  back; the build messages only when it fails (a script prints only its own output)
- 58.4 Start-up times measured and written down (spec 170): the first run and a cached one, for a small script
- 58.5 An example script (`examples/12_files_and_programs/tidy.fusion` - its expected output) and the documents:
  SYNTAX_REFERENCE, spec 170 (Script Mode as built, "Slower execution" / "interpreted" corrected - it is compiled),
  fusion.ebnf + page (the top-level statements), FeatureTree, the showcase, SET.013 PARTIAL
- Not in this task: FEATURES 58.5 (running other Fusion code inside a program - Task 60); an interpreter (later, after
  self-hosting); `fusion` as an installed command (Task 35)

**Tests:** tests/test_scripts.py - a truth table in spec 170 (Rule 4c): with / without main x statements at the top x
variables used by functions x args / exit code x the cache - first build, unchanged, the script changed, an import
changed, a setting changed x a settings.toml there or not (none written) x a `Fusion.Settings` block - first, not first, in another file x `#!`
- each row a test.
**Settings:** none.

---

## Task 61 (done 2026-11-28) - `loop`, do-while, settings read in code, tests split across cores (user, 2026-11-28)

From the Later list: L7.2, L7.5, L13.1, L2.5 (part), L13.4 closed. **Settings:** `[safety] loopLimit` (D.230,
default 1,000,000) - into files/fusionSettings.xml once built; nothing else.

**Against ACTIVE decisions:**
- D.220 (nothing added to a loop by itself) - a limit the compiler adds to a `loop` without a sure end (D.233)
- D.217 (`loop.count`, built in 56.4) - `loopCounter` replaces it (D.235); the example, tests and docs follow

#### 61.1a A one-slot array read as a value (COL.021, D.236) - DONE 2026-11-28
- An array of one dimension fixed at one slot (`int[1]`, `fixed int[1]`) is read as its slot where a single value
  is expected: `best + 1`, `print(best)`, `show(best)` to an int parameter
- Reading only: `best = 9` stays an error (a number is not an array) - writing is `best[0] = 9`
- An array parameter (`int[]`) still takes the array itself; a growable array or more dimensions: an error without [0]
- Tests: read in an expression, an interpolation, a call, a condition; the write error; a growable array, a 2-dimension
  array; a one-slot array of objects - null without a check a NullError, with `?.` fine (Rule 4b); example in
  SYNTAX_REFERENCE arrays

#### 61.1b `loopCounter` (SYN.044, D.235) - DONE 2026-11-28
- Every loop's pass count (1 in the first pass), made by the compiler: read in the body and the checks only
- A kept name: declared anywhere (a variable, parameter, field, function), assigned, or used outside a loop - an error
- Nested: `loopCounter[0]` the outermost, `[1]` the next ...; `loopCounter` alone is `[0]` (61.1a's rule); an index past
  the loops nested there an error
- Each function its own: a function called inside a loop starts again at `[0]` - its own stack frame, so recursion too
- In C: each loop a counter with a hidden id (`_lc_<id>`); `loopCounter[i]` is worked out while compiling to that
  loop's counter - no array in memory, and only the loops it is read in get one (D.220)
- `check >= N` short for the loop's own slot; replaces `loop.count` (D.217): syntax_loop_checks,
  tests/test_loop_checks.py, spec 070 changed
- Tests (a truth table in spec 070 - Rule 4c): 1 / 2 / 3 nested loops x read as alone / [i] x in the body / a check;
  loops one after another; a function's own loops; recursion; each error

#### 61.2 The `loop` statement and a sure end (L7.2, D.230, D.233, D.234) - DONE 2026-11-28
- `loop` body - runs until `break`, `return`, `exit loop` or a `with` check ends it; braces or indented
- No way out at all: an error
- No sure end (only break / return, or checks the compiler can't be sure of - Q.104): the compiler adds
  `[safety] loopLimit` (default 1,000,000; 0 = none; the smaller with maxIterations) - a LoopLimitError past it
- A check on loopCounter: a sure end; on another value: allowed, a warning, the limit kept (D.234)
- A check on a variable the loop never changes: an error
- Works with what Task 56 built: labels, `end loop` / `exit loop`, the `with` part
- Tests (a truth table in spec 070 - Rule 4c): each kind of end x has a check or not x the limit 0 / set
- Example: syntax_loop (SYNTAX_REFERENCE) - reading lines until "quit"

#### 61.3 do-while (L7.5, D.231) - DONE 2026-11-28
- `do` body `while cond` - the body runs once before the condition is tested
- `continue` goes to the condition; `break`, labels, `loopCounter`, the `with` part after `while cond`
- `do` a new keyword (count 75): the lexer, the editors' grammar (build_grammar), the self-hosted lexer (35.0b list)
- Tests: runs once when false at the start, continue, break, a check, nested; example syntax_do_while

#### 61.4 Settings read in code: `Fusion.Settings.name` (L13.1, D.232) - DONE 2026-11-28
- The compiler's settings - the settings file, a `Fusion.Settings { }` block or the default - read as constants
- Fixed when the program is built: the values are inside the exe, no settings file read while it runs
- They say how this app is compiled and runs - read only; an app keeps its own settings (loaded and saved while
  it runs) in its own code
- `if Fusion.Settings.safety.mode == "fast"` decided while compiling - the other branch not built
- Read only: assigning to one is an error; an unknown or unclear name an error listing the sections
- Tests: each setting type (int, bool, string, choice), the default, from the file, from the block, unknown,
  unclear, assigned; example syntax_settings_in_code

#### 61.5 The tests themselves in parallel (L2.5, part) - DONE 2026-11-28 (61.5c waits for approval)
- Today: the suite is already spread over every core (pytest-xdist), about 1,050 s of work on 12 cores
- What's slow: a test that builds many programs one after another runs on one core at the end, while the others wait
- 61.5a measure: the 30 slowest tests (`--durations`), and how many programs each builds
- 61.5b split them: each program in its own test case (parametrize), so the cores share them; checks the same things
- 61.5c (if approved) build the C run-time once per run instead of in every program's GCC call - less work, not just
  spread wider; the leak-check build kept the same
- Done when: the full `check.py` time before and after reported; no test lost (the count of checks the same or more)
- Result: the suite 133 s before, 137 s after (3974 -> 3980 tests) - no gain: it is CPU-bound; the selfhost
  group 31 s -> 14 s (8 s when its build is reused). The work itself is GCC on the embedded run-time (61.5c)

#### 61.6 Closing
- L13.4 `[modules] paths` closed - replaced by `[libraries]` (D.213)
- Decisions (D.230+), spec 070 (loop, do-while), spec 001 (reading settings), fusion.ebnf, FeatureTree, the
  showcase, FEATURES; Rule 1.6 - the Later list checked again

#### After Task 61: 59.4 the `comptime` review
- Research R4.4, files/Research/RustZig/Points.md section 4 - gone through with the user: take, a setting, or rejected
- 61.4's settings read while compiling are the first, simple piece of it - the review decides what more

---

## Task 62 (done 2026-11-28) - comptime levels 1 and 2 (user, 2026-11-28 - D.237, D.238)

**Settings:** `[build] mode` = debug (default) / release - into files/fusionSettings.xml. A release build leaves
the running asserts out. Note: `mode` is then in [safety] and [build] - written alone in a `Fusion.Settings`
block it becomes unclear (an error naming both - D.226): `safety.mode` / `build.mode`.

#### 62.1 Constants worked out while compiling (D.237)
- A module `const` of a number / bool type made only of written values and other consts: the compiler works its
  value out (the enum evaluator, ConstantValues) and writes it as a literal; past its type (FusionType's min / max)
  or divided by 0 a compile error
- An array's size may name such a const: `int[BUFFER] data`, `int[ROWS][COLS] grid`
- Tests: each type's range, a chain of consts, division by 0, a non-constant (a call) left to run as today, an
  array size by name (one and two dimensions), an unknown / non-int / 0 size an error; example syntax_constants

#### 62.2 `assert cond, "message"` (D.238, L7.8)
- `assert` a keyword (was reserved - 76 keywords; the editors' grammar, the self-hosted lexer)
- All constants (consts, settings, written values): checked while compiling - false a compile error with its
  message, true nothing in the C
- Otherwise: a debug build checks it while running - an AssertionError (a new built-in error) a `catch` handles;
  a release build leaves it out (its condition not run at all - as C's assert)
- The message: optional, written text
- Tests: compile-time true / false, a setting, running true / false, caught, release leaves it out; example

#### 62.3 `[build] mode` (D.238, SET.020)
- debug (default) / release; read in code as `Fusion.Settings.build.mode` (61.4)
- Tests: the setting, a bad value; release drops running asserts (62.2)

---

## Task 63 (done 2026-11-28) - Import only some names (L10.1, MOD.005 - user, 2026-11-28)

**Settings:** none.

Today: `import money.Price` - one name, no prefix; `import money.*` - every public name (Task 18.4.2).

#### 63.1 Several names in one import (Q.111)
- `import geometry { square, circle }` - the parser makes one `import geometry.square` per name, so every rule of
  a one-name import holds: no prefix, public only (`internal` in its namespace), a clash with the file's own name
  or another import an error
- Over several lines in the braces; a module in a namespace (`import SQL.Database { connect, Conn }`); a quoted
  folder (`import "C:/vendor".SQL.Database { connect }`)
- Errors: an empty `{ }`, a name twice, a name the module doesn't have (listing what it has), a private one

#### 63.2 Renaming as it is imported (Q.112, if A)
- `{ square as sq }` and `import geometry.square as sq` - the name known only as `sq` in that file

#### 63.3 Grouped import blocks (Q.113, only if A)

#### 63.4 Closing
- Tests (tests/test_import_names.py) - each rule a row in spec 150's truth table; an example in
  examples/13_projects (a module and a main file); spec 150, fusion.ebnf, SYNTAX_REFERENCE, FeatureTree, the
  showcase, Decisions MOD.005 BUILT; FEATURES L10.1 done; the Later list checked again

---

## Task 65 (done 2026-12-05) - The site up to date (user, 2026-12-01 - FEATURES 65; L15.3, L15.4)

**Settings:** none. **Goal:** a reader of files/tutorial/ sees what Fusion has today, and the site stays up to date
by itself as Fusion grows.

Today: 46 Learn lessons listed (37 with an example program), none written - learn.html has their links but no
sections; `fusion.toml` on 3 pages (now settings.toml - D.229); the home page's features and "what works today" from
2026-11-22; every page's bar and index copied by hand.

#### The user's answers (2026-12-01)
- **The two settings files** (D.227): `fusion.toml` holds every setting at its default - strictly for the compiler:
  used inside it, by the IDE to show which options exist, and by a product's settings view to show the defaults;
  `settings.toml` is the developer's app, storing only what it changes. The pages say so
- **Two sections:**
  - **Section A - Learn:** one page per item of the index - Fusion Intro, Fusion Get Started, Fusion Variables, and
    one each for Declaring, let and var, const ... - no large page
  - **Section B - Examples:** one page per example program, each linking to the Section A pages it uses
- Still to confirm: the pages made by a tool (`tools/site_lessons.py`) from the example programs, their output,
  SYNTAX_REFERENCE's explanations and tutorial.json - so the site keeps up as Fusion grows; then site.js keeps only
  what must happen in the browser

#### 65.1 Small fixes first - DONE 2026-12-01
- The pages say `settings.toml` for an app's changes, and `fusion.toml` for the full list of settings and their
  defaults (index.html, learn/learn.html, learn/ownership.html)
- The home page: its features as README's six (Code as Infrastructure, Syntax, One Owner, FSMA, Services, the C
  generator) - built / designed / research tags; "What works today" pointing at the two sections

#### 65.5a A check that the site holds together (before the big part, so nothing breaks unseen) - DONE 2026-12-01
- check.py `site`: every local link and every `#anchor` in files/tutorial/ exists; every example a page names exists
  in examples/; tutorial.json is valid and names only pages that exist

#### 65.2 Section A - Learn: a page per index item - DONE 2026-12-01
- learn/<name>.html for each item: what it is, the example, its output, a note, previous / next, the Learn index on
  the left (the page's own item marked); a group with items (Fusion Variables) has its own page too, leading to its
  items
- New items for what was built since 2026-11-22 (tutorial.json and main.md first - the site's rule 6): loop checks
  and loopCounter, `loop`, do-while, constants and `assert`, importing names, namespaces, scripts, settings in the code
- A chapter at a time (Basics, Variables, Operators, Strings, Control flow, Arrays, Functions, Classes, Collections,
  Errors, the new ones), each shipped when its pages pass the check

#### 65.2b Section B - Examples: a page per example program - DONE 2026-12-05 (in Learn, user)
- examples/<topic>/<name>.fusion -> a page: the program, its output, what it shows, and links to every Section A page
  it uses (from tutorial.json, and the features the program uses)
- A top-bar part of its own - "Examples" - beside Learn, or under Learn (to ask when it is built)

#### 65.3 Ownership and Services
- Ownership: the readonly section (the example syntax_readonly)
- Services: how a service runs - a plain variable, atomics, a mailbox - marked designed (Task 42), from Service.md

#### 65.4 Reference Sheets
- The top bar on the four sheets (the grammar through tools/ebnf_html.py); each sheet's statuses checked against
  the compiler (Fusion Types, Data Structures); reference.html in step

#### 65.5b Tags
- Built / designed / idea / research tags on every page match FeatureTree.md - part of the `site` check where it
  can be (a page tag against a FeatureTree line)

#### 65.6 The JS (after C)
- site.js: what is left for the browser - the sheet on the right; anything else the tool can't do

## Task 66 (done 2026-12-06) - Small syntax gaps (user, 2026-12-06 - D.245-D.248)

Settings: none (each form is a fixed rule; no switch needed - a project that dislikes `++` simply doesn't write it).
The lexer already reads every token (`+=`, `**`, `++`, `**=`); `switch` and `elif` are reserved words today.

#### 66.1 Compound assignment `+= -= *= /= %= **=` (Q.117)
- Parser: after an assignable target (a name, a field, `a[i]`, a Map entry), a compound operator - a new node
  `CompoundAssignStmt(target, op, value)`
- Checker: the same rules as `target = target op value` (types, readonly / const, ownership); the target worked out
  once - `a[next()] += 1` calls `next()` once
- C: through the existing binary-operator code, so overflow, division by 0 and `fmod` behave as with `+ - * / %`;
  a string's `+=` appends in place
- Tests: tests/test_compound_assign.py - each operator on each number type, overflow, by 0, a field, an array
  slot, a Map entry, a readonly target an error, a string; README's and Service.md's examples compile

#### 66.2 `++` / `--` (Q.117)
- A statement only: `i++` / `i--` (and `++i`?) - the same as `i += 1`; inside an expression a clear error that says
  "a statement only - write i += 1 on its own line"
- Tests in test_compound_assign.py

#### 66.3 `**` power (Q.115)
- Precedence and grouping as decided; whole numbers by a checked loop in the run-time (`fusion_pow_int`), doubles
  by `pow`; a constant `2 ** 10` worked out while compiling (comptime level 1)
- tests/test_power.py

#### 66.4 `switch` / `elif` (Q.118)
- `switch` read as `match` (statement and value forms); `elif` as `else if` - indented, braces and `End if`
- Taken off the reserved-words list; the editors' grammar rebuilt (`build_grammar.py --vsix`)
- tests/test_switch_elif.py

#### 66.5 Match guards (Q.116)
- `MatchCase.guard` (and `MatchArm.guard` for a match value); the name bound like an enum's data
- Coverage: a guarded case never makes the match complete
- tests/test_match_guards.py, with Rule 4b - a guard on a nullable value, with and without `case null`

#### 66.6 The documents
- SYNTAX_REFERENCE (one example each -> examples/01_basics), spec 070-ControlFlow and the operators page,
  files/fusion.ebnf (+ `tools/ebnf_html.py`), the site's lessons (`tools/site_lessons.py`), Decisions (SYN.018,
  SYN.020, SYN.022, SYN.035, L7 lines), FeatureTree, the showcase
- Ship with `--full` when 66 is complete

#### Built
- 66.1-66.5 as planned; `a[next()] += 1` is an error (written in full), not worked out once; a short / byte
  compound goes back to its type through toShort / toByte (checked); `default` a keyword, `else` / `_` still
  accepted (one of them, once); a guard in a match value comes later (L7.11); `**` on wide numbers, decimal
  and money later, and never wraps yet (L7.12); the self-hosted lexer knows switch / default / elif

## Task 59 (done 2026-12-06) - Review the research points (user, 2026-11-17 - D.249-D.266)

Settings: none decided here - a point taken as a setting gets its row when its task is built (fusionSettings.xml then).
Source: files/Research/RustZig/Points.md (sections 1-3, 5, 6), files/Research/Services/Service_Review_Notes.md (R3).
Each point ends as: **have** (nothing to do), **take** (a decision - before or after self-hosting, a task or an L
item), **a setting**, or **rejected**. Decisions to Decisions.md; open ones to OpenQuestions.md.

#### Already settled since Points.md was written (no question)
- R1, R2, R5, R7, R9, R10, Z2, Z3, Z6, Z8-Z10, C3-C5, P6, P8, P9, P11 - **have** (Points.md says why)
- R11 - **skip** (Fusion programs to interfaces)
- Section 4 `comptime` - done 59.4 (D.237-D.240); section 5 script mode - Task 58 built; running other code while
  running (59.5) - waits for the interpreter of comptime level 3 (60.7) - **Deferred** to Task 60
- P4, P5 (stack traces on, `?` recording where) - already Task 67.1, 67.3; P12 shadowing - built (D.200)
- P3, P10, P15 - notes for the courses (L15.2); P14 - answered (Task 49)

#### Batch 1 - 59.1-59.3 (Q.119-Q.125)
- R3 written types, R4 enum / union, R6 long call chains, R8 const arrays, Z1 hidden allocations, Z4 cross-compiling,
  Z5 + C1 allocators / an arena per service, C2 `defer`

#### Batch 2 - 59.7 (after batch 1)
- P1 async types simple, P2 a retry helper over async (a test), P7 "the pit of success" as a rule, P13 a class
  declaring its own conversions (`From`)

#### Batch 3 - 59.6 the service gaps R3.1-R3.11 (with Service.md open)
- Decided here, built with Task 42

#### When done
- Points.md marked (each point's outcome), FEATURES R4 / R3 lines closed, Task 59 archived

## Task 67 (done 2026-12-10) - Errors you can follow (user, 2026-12-06 - D.268-D.270)
- **Settings:** `[errors] stackTraces` (decided - FUN.013, default true) built: fusionSettings.xml, project_config,
  the spec's "Built" table; `--errors json` is a command-line option, not a setting
- **67.1 Stack traces** (FUN.013)
	- The C run-time keeps a small per-thread list of calls (function, file, line) - pushed on entry, popped on
	  return; the same place the `maxCallDepth` counter lives (c_errors.py `depth_wrapper_lines`)
	- An Error made (`Error(...)`, `throw`, a run-time failure) copies the list: `e.trace` (a string), printed under
	  an uncaught error: `at divide (calc.fusion:12)` one line per call, innermost first
	- `stackTraces = false`: no list kept, no cost - for small devices; a deep list capped (e.g. 64 lines, "... 30 more")
	- Questions when it starts: the property's name (`trace` / `stackTrace`); does a rethrown error keep its first trace
	- Tests: an uncaught error's trace, a caught one's `e.trace`, recursion capped, off by setting, threads (each its
	  own list), the leak check; the example `syntax_stack_trace`
- **67.2 Errors for tools and AI agents** (SET.009) - the compiler's own errors
	- Today: `file:2:9: Cannot assign string to variable of type int` - mostly one form already
	- Every error and warning the same form: `file:line:col: error: what failed` + a `fix:` line where a hint is known
	  (the most common errors first: types, unknown names, ownership, a missing return)
	- `--errors json`: one JSON object per error (file, line, column, severity, message, fix) - for editors (Task 36)
	  and AI agents
	- Tests: the form of each error kind, the JSON shape; check every existing error test still passes (messages kept)
- **67.3 `?` after a call** (FUN.010, was L9.1 - redesigned by Q.137 / D.269: a mark, and a default behind
  `[errors] fallback`; settings `[errors] markFailing`, `fallback`, both off)
	- `Config c = loadConfig("x")?` - in a function that can fail: if the call failed, its Error is returned at once;
	  else the value goes on
	- In a function that can't fail - a compile error ("add Error to the return type"); after a call that can't fail -
	  a compile error; `?.` (null-safe) stays as it is - `?` directly before `.` is `?.`
	- With D.267's loose values: `int a, int b = f()?`
	- Tests: passes the error on, the value when it worked, nested calls, the two errors; with and without null checks
	  (Rule 4b); example `syntax_question_mark`
- **67.4 Debug logs** (user, 2026-12-07 - for debugging, not production)
	- `logs/` at the root, git-ignored (`.gitignore`); `logs/last/` overwritten each run: `check.log` (every stage's
	  full output - failing tests, the GCC error, the example's diff - and its timing), `compile.log` (main.py's last
	  compile: the stages, timings, the errors in 67.2's form)
	- `logs/failures/`: each failure also kept as `<date>_<time>_<stage>.log` - a short note first (what failed,
	  where, why, its kind, the timing), then the output; all kept until resolved (user, 2026-12-07)
	- Each failure resolved: a small one debugged and fixed as it comes in (no task needed); a big one that needs
	  extensive changes becomes a sub-task; the log then marked resolved - how, or the task
	- `check.py --failures`: the failures by kind (GCC, test, example, leak, a one-off) and open / resolved - to
	  see which kinds of errors keep happening and prevent them; resolved logs cleared later, when the user says
	- check.py's summary line points to the log (`[FAIL] examples - logs/last/check.log`); a stage that fails with
	  nothing logged is reported as its own error ("failed, but no log written") - no silent errors
	- A compiled program's uncaught error (67.1's trace) is shown in the log of the run that hit it - what, where,
	  when, the fix
	- Settings: none (command-line tools only)
	- Tests: a failing stage writes both logs with its note and timing; a passing run writes `last/` only; the
	  missing-log case reported
- **Afterwards:** FEATURES "Later / advanced" checked (Rule 1.6); Decisions FUN.010 (the `?` part), FUN.013, SET.009 to
  [BUILT]; EBNF, spec, SYNTAX_REFERENCE, showcase, FeatureTree, the site

#### Task 70 - sub-tasks done (moved from files/taskSummary2.md)
- **70.3 `[project]` name, version, main** (SET.019) - done 2026-12-10
	- `main` - the file that holds main: `python main.py` with no file builds it (settings found in the folder)
	- `name` - the program's .exe name (else the file's name); `version` - text, read in code as
	  `Fusion.Settings.version` (61.4); the built program answers `--version` with its name and version (user)
	- Tests: no file given, the exe name, the version read in code, a missing main file an error
- **70.1 `copy(x)` and `copyDeep(x)`** (MEM.008, D.033) - done 2026-12-10
	- `copyDeep(x)`: a deep copy, as `byVal` today; `copy(x)` follows `[memory] copy` - `deep` (default) or `shallow`:
	  a new object / List / struct whose objects and Lists inside are shared (counted), strings copied
	- On a number, bool, enum: the value; ownership - the copy is new and owned, the original untouched
	- Tests: deep and shallow on a class with an inner object, a List of objects, a struct; changing the copy leaves the
	  original alone (deep) / shows through (shallow, inner only); with null inside (Rule 4b); the leak check
- **70.2 `[strings] assignment = "copy" | "move"`** (D.244, was 29.7) - done 2026-12-11
	- copy (default) - as today; move - a string owned as a List is: `string b = a` hands it over, `a` can't be used
	  until it gets a new value, `byVal a` copies, passing lends it - with Task 48's ownership checks
	- A truth table in Ownership.md first (assign, pass, return, store in a field / List, `byVal`, in a loop, a
	  captured lambda) - each row a test, both settings

#### Task 70 Copying and settings - in detail (done 2026-12-11)
- **Settings:** new - `[errors] maxTraceLines`, `[source] minNameLength`; decided, built here - `[memory] copy`,
  `[strings] assignment`, `[project] name` / `version` / `main`, `[source] strictTypes`, `[source] maxChainOnLine`;
  `[threads] enabled` postponed to Task 42 (nothing makes a thread yet). Each into fusionSettings.xml, project_config,
  the spec's "Built" table, the showcase's fusion.toml
- Order: smallest first - 70.3, 70.1, 70.2, 70.5; each shipped on its own, `--full` at the end
- **70.5 Strict mode: null checks forced** (SET.022 - A, user 2026-12-10): in strict mode `.` on an object that may
  be null, with no check before it (`?.`, `if x is not null`, `case null`), is a compile error; `Weak<T>` (Task 38) and
  callbacks (68.4) get their strict rules when they are built
- **Afterwards:** FEATURES "Later" checked (Rule 1.6); Decisions MEM.008, SET.019, SET.022 (part), SYN.038, D.244,
  D.249, D.250 lines to [BUILT]; spec, SYNTAX_REFERENCE examples, showcase, FeatureTree

#### 68.2 A constant in a class is static - the plan (done 2026-12-11)
- **68.2 A constant in a class is static** (CLS.012, Q.141)
	- `const` in a class: one value, `Ship.MAX_CREW`; inside the class by name; from an object `ship.MAX_CREW` too
	  (as statics today); `static` optional (D.275)
	- Tests: read in and outside the class, in a static and an object method, change it - an error; folded while
	  compiling like a module const (62.1)

#### 68.1 Properties - the plan (done 2026-12-11)
- **68.1 Properties** (CLS.011, D.273, D.274) - both forms: `public string Name { get; set; }` and
	  `property Name: string { get; set; }`; indexed ones (`public Item Items[int index]`) now too
	- `{ get; set; }` - a hidden field; `private set` / `protected set` - written only inside; `get` / `set` bodies with
	  `value`; a computed one (`get` only) - never stored
	- Read and written as a field: `ship.Name`, `ship.Name = "x"` (the set runs), `ship.Speed += 1` (get, then set)
	- Truth table (Rule 4c) in files/Classes.md: kind (auto / with bodies / computed) x where used (inside, child,
	  outside) x read / write / `+=` / passed / `?.`
	- Works with interfaces (a property in an interface), inheritance (`override` a property), `readonly`, strict
	  mode's null checks (a property's value may be null)
	- Tests: each table row; a set with a check; a computed one; `private set` from outside - an error; leak check

#### 68.3 `virtual` - the plan (done 2026-12-11)
- **68.3 `virtual`** (CLS.018, D.276) - a message and a test only

#### 68.4 Events - the plan (done 2026-12-11)
- **68.4 Events** (MOD.007, Q.143)
	- D.277: `public event (Button) -> void clicked` (or `: void`), add / remove, call in order, only the class calls it; a handler removed while the
	  event runs; ownership - the event holds its handlers (counted), a lambda can't capture yet (closures later)
	- Tests: add, remove, call with none, with several, order, from outside an error; leak check

#### Task 68 Classes completed - in detail (2026-12-11, approved - done 2026-12-11)
- **Settings:** none - unless Q.142 B (`[classes] overrideDefault`)
- **Answered 2026-12-11** (D.273-D.277): Q.139 A and B, Q.140 B, Q.141 A, Q.142 A, Q.143 A (`->` or `:` in the type)
- Order: 68.2 (smallest), 68.1, 68.3, 68.4, 68.5; each shipped on its own, `--full` at the end
- **Afterwards:** FEATURES "Later" checked (Rule 1.6); Decisions CLS.011, CLS.012, CLS.018, MOD.007; spec 050 and 190,
  SYNTAX_REFERENCE examples, showcase, the editors' grammar if a keyword is added (`event`), FeatureTree
- **68 Classes completed:** properties (CLS.011), a class constant always static (CLS.012), `virtual`'s job (CLS.018 -
  a question), callbacks and events (MOD.007 - design questions first). Settings: none expected

#### 69.1 Annotations (2026-12-11, done)
- **69.1 Annotations:** the lexer reads `@name` / `@name(args)` before a declaration; the parser keeps them on
  the node (`annotations`); `@deprecated("why")` - a warning at each use naming why; `@todo("what")` - for
  `--todo`; an unknown name an error listing the known ones. Tests both ways; spec 130 table; example

#### 69.2 Doc comments, regions, --docs (2026-12-11, done)
- **69.2a Doc comments:** `/** */` just above a declaration kept by the lexer (not skipped) and attached by the
  parser; `@param` / `@return` / `@example`; `[docs] checkParams` warnings; `--interface` shows them
- **69.2b `#Region` / `#End Region`:** read by the lexer as a marker, balanced (an error naming the line),
  nested; no effect on the program; the editors' grammar folds them (`build_grammar.py --vsix`)
- **69.2c `--docs`:** Markdown per module - public types, functions, signatures, doc comments, examples

#### Task 69 Annotations and documentation - in detail (2026-12-11, approved - Q.144-Q.148 A, D.280-D.284; done 2026-12-11)

Settings: `[docs] checkParams` (D.281, default true) - to files/fusionSettings.xml when built. A region not
closed - a warning (D.282); the IDE shows a parameter's type and name where no doc line is written:
- **69.3 Comment levels:** `--todo` lists `// TODO`, `@todo` and `@deprecated` with file and line; `--docs`
  puts a doc comment starting `WHY:` in a Why part; the triple quote stays text (D.283) - spec 130 says so; coding hints -
  `[POSTPONED to fusionlib.IDE]` in FEATURES
- Each: SYNTAX_REFERENCE example, spec 130 / 131, fusion.ebnf, showcase, FeatureTree, Decisions SYN.032 /
  SYN.035 / SYN.036, FEATURES; Task 69 complete with `--full`
- **69 Annotations and documentation:** `@name(...)` (SYN.035 - with R13.2), documentation comments and `#Region`
  (SYN.032), `'''` blocks, comment levels, hints (SYN.036). Settings: maybe a comment-level setting - asked then

## Sub-task 71.1c (done 2026-12-12) - settings on a field, a module variable, a parameter
- Field: `string name = "" { maxLength = 50 }` - the set-up block's settings applied as each object is made; `c.name.maxLength = 80` / read back per object; `c.name = x` checked against the field's own struct
- Module variable: as a local (set-up block or later)
- Parameter: `string code { maxLength = 8 }` in the signature - the argument checked at the call (written: compile error; else CapacityError); --interface / --docs show it
- Tests both ways, Strings.md truth table rows, spec 032, ebnf (parameter set-up), SYNTAX_REFERENCE example

## Sub-task 71.1d (done 2026-12-12) - a string's size in characters by default
Settings: adds `[strings] sizeUnit = "characters" | "bytes"` (default characters - name to confirm); `[strings] encoding` stays (default utf-8); `[strings] maxLength` counts in sizeUnit
- The most bytes one character takes (the user, 2026-12-12): ASCII 1, UTF-8 4, UTF-16 4, UTF-32 4 - a character is a code point, as `len` counts; nothing Fusion holds needs more than 4
- The unit an enum: `default enum SizeUnit { default Characters, Bytes }` (built in, added when used - as Encoding); a byte `unit` in the string struct, after `encoding` - still 24 bytes
- Characters (default): `maxLength = 10` - at most 10 characters; the bytes grow as the text needs; where memory is reserved (`fixed(n)`, the ceiling) the most it can take: 10 x the encoding's most (ASCII 10, UTF-8 40 bytes)
- Bytes - for strict sizes (memory, files, protocols, C): `{ maxLength = 10, unit = SizeUnit.Bytes }`; the characters it surely holds shown from the encoding: 10 / its most - ASCII 10, UTF-8 2 (more fit when they are smaller - checked in bytes)
- The check: Characters - `chars > limit`, Bytes - `len > limit`; both kept in the struct, so equally cheap; messages say "characters" or "bytes"
- Internally bytes as now: the struct's `maxBytes` becomes `maxSize` (in its unit)
- Encoding gets UTF32 (reserved, as UTF16 - value 3, after UTF16)
- Replaces: D.287 (bytes only), D.290 (bytes everywhere) - the developer's unit becomes characters; built 71.1a-c follow (tests, messages, Strings.md truth tables, spec 032)
- Tests both ways, truth table in Strings.md (with the sizes table), SYNTAX_REFERENCE example, fusionSettings.xml + project_config, spec 001 / 032, ebnf, showcase, FeatureTree, Decisions

## Tasks 70, 68, 69, 71 - the plan (Task 71 done 2026-12-12) (2026-12-07, the user: "then task 67-71"; 67 done 2026-12-10, 70, 68 and 69 done 2026-12-11)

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

## Task 53 Check the Core language - the plan (2026-12-12, done 2026-12-12)

Settings: none. Research only - no compiler code. Versions and the name: D.316 (FusionCore likely at 1.0; fully
self-hosted = 0.25).
- **53.1 Its design principles:** read https://core-lang.dev/design.html and the repo's README / docs
  (codeberg.org/core-lang/core) - not its whole source; write files/Research/Languages/Core_lang.md: each principle in
  one line, set beside Fusion's (GOL rows, D.002, D.003, D.259 ...) - the same, different (why), or an idea to take
- **Ideas worth taking:** each one scheduled - a FEATURES line under the task it fits or "Later" (L...), a PROPOSED
  row, or a Q.NNN in OpenQuestions.md when it needs the user's choice; none built in this task
- **53.2 The name:** does Core use "FusionCore" / "CoreFusion" or anything near (its packages, file extension,
  tools); a quick search for other projects called FusionCore / CoreFusion (languages, well-known software); the
  finding in the same file, one line in Decisions (PROPOSED) beside D.316
- **Tracking:** Credits.md (Core - its authors, link, licence), Main.md (the new file), FEATURES R9 research line,
  FeatureTree only if an idea is scheduled; Markdown only - left uncommitted for review (Rule 7)

## 71.2d3 Replacement pairs reworked - the plan (2026-12-12, done 2026-12-12; D.315 - Q.170, Q.171)

Settings: none.
- **The struct:** `CharacterReplace { string textToReplace, string textReplacing }` - the first any text now (was a
  char `charToReplace`); the field names mine - to approve with this plan; the name CharacterReplace kept
- **Written:** `'x':'y'`, `"ae":"\u00e6"`, `"--":"-"`, `'x':""` - a char or a string either side; an empty first text a
  compile error; written in a call, a variable's value or a List's element (as 71.2d2)
- **First listed wins:** at each place in the text the pairs are tried in the order written; the first that matches
  is used, the text after it goes on; a text listed twice a compile error (written) or an EncodingError (held); a pair
  that can never match because an earlier one always does (`"a"` before `"ae"`) a compile warning when both written
- **The parameter:** toEncoding / asciiOnly take `CharacterReplace... pairs` as the variadic rule (33.2e): pairs one
  by one - written, a variable, a field, an element, a call (evaluated once, freed after) - or one List / array alone;
  a developer's own `string function clean(string s, CharacterReplace... rules)` takes them the same way and passes
  them on; mixing a List with single pairs stays an error (the variadic rule)
- **The C:** `fusion_str_recode` matches texts (`memcmp` at each place, pairs in order); the checks while running as
  now (a replacement ASCII can't hold, a text listed twice)
- **Tests both ways** (Rule 4b), Strings.md truth table reworked (first wins, text pairs, calls, own function),
  SYNTAX_REFERENCE examples (syntax_to_encoding, syntax_replace_pairs_held), spec 032, fusion.ebnf (`replace_pair`
  a char or string either side), showcase, FeatureTree, Builtins core types (CharacterReplace's fields)

## 72.2 Builder blocks (D.329, SYN.053) - the plan (approved and built 2026-12-13)

**Settings:** none.

What it is: inside a builder block, the object's own methods and fields are used without its name -
`Page p = Page() { title("Report") }` is `p.title("Report")`. It grows out of form B, the set-up block that is
already built (`Car c = Car() { c.speed = 4 }`, src/semantic/setup_blocks.py); strings already take bare names
there (`{ maxLength = 50 }`, 71.1b).

#### Steps
- **72.2a Bare names in a set-up block** (setup_blocks.py, before names are resolved): in the block of a variable
  whose type is a class or struct, a call `title(...)` or an assignment `speed = 4` whose name is that type's method
  or field becomes `p.title(...)` / `p.speed = 4`; the type is the declared one (`Page p`) - `let` / `var` with a
  builder block: a compile error, "write the type"; `p.title(...)` written in full still works
- **72.2b The clash rule** (D.329): a bare name that is both the object's and a variable, parameter or function
  outside the block - a compile error naming both ("'title' is Page's method and a function here - write
  p.title(...) or the other in full"); never a silent pick
- **72.2c `with obj { }`** - a statement for an object that already exists (a local, a parameter, a field, `this`):
  the same bare names, the same clash rule; `with` stays an ordinary name elsewhere (it is the loop's `with` part
  already, read by context); the block may change only that object, as form B
- **72.2d A builder without brackets** - `RuleSet summer = rules { ... }`: a bare name that is a function with no
  parameters, given to a variable whose type is not a function type, is a call (`rules()`)
- **72.2e Nested blocks** - `page { section("A") { para("x") } }`: a call statement followed by a block - the block
  builds the object that call returns; up to the parser check - if it clashes with existing syntax, it moves to a
  later sub-task and the user is told
- **72.2f Documents and tracking** - spec 050-Classes (form B section), files/Classes.md (a truth table - below),
  SYNTAX_REFERENCE, fusion.ebnf, showcase, FeatureTree, Decisions SYN.053 [BUILT] or [PARTIAL], FEATURES 72.2

#### Truth table (Rule 4c - each row a test)
| # | Name in the block | Found on the object | Found outside | Result |
|---|---|---|---|---|
| 1 | `title("x")` | a method | no | `p.title("x")` |
| 2 | `speed = 4` | a field | no | `p.speed = 4` |
| 3 | `print("x")` | no | a function | the outside one, as today |
| 4 | `title("x")` | a method | a function `title` | compile error naming both |
| 5 | `speed = 4` | a field | a local `speed` | compile error naming both |
| 6 | `total = 0` | no | a local `total` | error - the block changes only its own object (form B) |
| 7 | `int n = 3` | - | - | the block's own variable |
| 8 | `p.title("x")` | written in full | - | as written |
| 9 | `with q { title("x") }` | a method of q's type | no | `q.title("x")` |
| 10 | `with q { }`, q null | - | - | a NullError at the first call, a catch handles it (Rule 4b) |
| 11 | `with q?. { }` or `if q is not null` first | - | - | skipped when null - to confirm while building |
| 12 | `let p = Page() { title("x") }` | - | - | compile error: write the type |

#### Tests and example
- tests/test_builder_blocks.py - every row above, end to end (with and without null checks - Rule 4b)
- example syntax_builder_blocks - a small report built with a builder block and `with`

---

## 72.3 Sugar declarations and `import dsl` (D.328, D.332, MOD.014) - the plan (approved and built 2026-12-14)

**Settings:** none - a DSL package that only declares sugar runs nothing while compiling (`[dsl] allowed` is 72.6).

What it is: a DSL package declares short forms; a file that imports it writes them as if they were Fusion's own:
```fusion
// com/myshop/Pricing/Pricing.fusion - an ordinary module folder
public struct Discount { decimal percent; money over }
sugar {percent}% over {over} : Discount(percent, over)

// main.fusion
import dsl com.myshop.Pricing
Discount d = 10% over 100m          // Discount(10, 100m)
```

Why a pre-scan: today a file is parsed whole, then its imports are loaded (src/modules/loader.py). `10% over 100m` is
not Fusion, so the file's parser must know the sugar first.

#### Steps
- **72.3a `import dsl <name>`** - ImportDecl marked dsl; found and loaded like any module (folders, `[libraries]`,
  57.3); the reverse-org name is its path (`com.myshop.Pricing`)
- **72.3b `sugar pattern : replacement`** - a top-level declaration in any module (`sugar` a word only there):
  the pattern - words, symbols and holes `{name}`; after the first `:` the replacement - an expression using every
  hole; checked: a hole named twice or never used, a pattern of holes only, a replacement that doesn't parse - errors
- **72.3c The pre-scan** - before a file is parsed, its `import dsl` lines are read from its tokens, those packages
  parsed first and their sugar handed to the file's parser - only that file's (D.332); a package's own files see
  their own sugar too
- **72.3d Matching** - where a value starts (a variable's value, an argument, an element, a return, an assignment),
  each pattern is tried; a hole takes one simple value - a literal (with its suffix or `<unit>`), a name, a call, a
  member, or anything in brackets - so `10% over 100m` never reads `%` as the remainder; the match becomes the
  replacement with the holes filled in, then checked as ordinary Fusion
- **72.3e Statement sugar** - a pattern matched at the start of a statement becomes a statement - so in a builder
  block, `debit cash 100m` with `sugar debit {account} {amount} : debit(account, amount)` calls the builder's method
- **72.3f Clashes - never a silent pick** - two patterns matching the same text: a compile error naming both
  packages; a pattern's word that is also a name declared in the file: an error naming both; a file that doesn't
  import the package: the text is an error as before
- **72.3g Documents** - spec (modules, 150), fusion.ebnf (`import dsl`, `sugar`), SYNTAX_REFERENCE (a multi-file
  block), a two-file example in 13_projects, DSL.md, showcase, FeatureTree, Decisions MOD.014 [PARTIAL]

#### Truth table (Rule 4c - each row a test)
| # | Written | Imported | Result |
|---|---|---|---|
| 1 | `Discount d = 10% over 100m` | yes | `Discount(10, 100m)` |
| 2 | `cart.apply(10% over 100m)` - an argument | yes | the same, as the argument |
| 3 | `[10% over 100m, 15% over 250m]` - elements | yes | two Discounts |
| 4 | `(a + 5)% over limit` - brackets in a hole | yes | `Discount(a + 5, limit)` |
| 5 | `debit cash 100m` - a statement in a builder block | yes | `j.debit(cash, 100m)` |
| 6 | `10% over 100m` | no | an error, as before |
| 7 | two packages, both match the text | yes | compile error naming both |
| 8 | a variable named `over` in the file | yes | compile error naming both |
| 9 | `sugar {a} {b} : f(a, b)` - holes only | - | error in the package |
| 10 | a hole never used in the replacement | - | error in the package |
| 11 | the replacement's value null (`Discount` from a function giving null) | yes | as ordinary Fusion - a NullError a catch handles; `?.` / `if x is not null` runs on (Rule 4b) |

#### Open point, from 72.2
A builder method that keeps a child and returns it (`parts.add(s); return s`) is a move under strict ownership - the
example returns `parts[parts.length() - 1]` instead. A convention for builders is needed by 72.10 - asked as a Q then.

---

## 73 The tutorial catches up - every built feature in Learn (the user, 2026-12-14) - the plan (done 2026-12-14)

**Settings:** none.

Found: 88 of the 135 SYNTAX_REFERENCE example programs have no lesson in Learn, and DSLs (72.3) have none. A lesson needs
only a title and its example - its text comes from SYNTAX_REFERENCE's section (heading and explanation) by itself;
the Examples section (Fusion Examples) stays on the left as it is - examples only, not lessons.

#### Steps
- **73.1 Lessons added** to tutorial.json's Learn index (and main.md, rule 6), each under the item it belongs to - an
  item with lessons folds (a dropdown), as Variables does now:
  - Fusion Syntax: long lines, chained calls (one line per call)
  - **Fusion Numbers** (new, after Data Types): long, wide numbers, notations (1_000, 0xFF ...), overflow, numbers in
    conditions, decimal, fixed, money, Currency
  - Fusion Strings: single quotes and chars, string operations, toString, put, encodings, toEncoding, replacing
    characters (text and held pairs), size limits (a limit, a held limit, the unit, byte size, fitsIn, whole
    characters), bytes
  - Fusion Arrays: length, copying a part, whole copies, combining, resizing, jagged, CSV, the Array class, arrays as
    collections, one-slot arrays; 2 and 3 dimensions - functions, growable, to a List, views
  - Fusion match: match as a value
  - Fusion Functions group: functions and blocks, module variables, templates, at the call (byVal / byRef), functions
    as methods
  - Fusion Structs: commas, methods, objects in a struct, parents, as text
  - Fusion Classes: methods, statics, getters, class constants, Default, copying, object copies, as text, set-up
    blocks, **builder blocks** (72.2)
  - Fusion Enums: bare values, data, extending, planets (values with fields)
  - Fusion Lists: options, as a Collection, your own List, shared Lists; Fusion Maps: entries
  - Fusion Generics: conditions, parents, statics, a variadic pack
  - Fusion Errors group: error types, stack traces, `?` on a call, a default enum, null enums, strict null checks
  - **Fusion Ownership** (new group, after Errors): moving, borrowing, readonly, readonly results, one writer, strings
    that move
  - Fusion Programs group: files, `run`, **Fusion DSLs - notations and `import dsl`** (72.3 - a lesson of its own text:
    what a DSL is, `notation` / `sugar`, `import dsl`, only in that file; the example examples/13_projects/pricing)
- **73.2 Titles** short and plain, as the lessons now (taken from each SYNTAX_REFERENCE heading, shortened)
- **73.3 A check that keeps it so** - the `site` check fails when a SYNTAX_REFERENCE example has no lesson (the
  message names it and the fix) - so every task's `NN.T` can't be forgotten (Rule 1.7)
- **73.4** `python tools/site_lessons.py`, check every page (links, outputs), FEATURES 73, Main.md, the tutorial's
  CLAUDE.md

#### Truth table (Rule 4c)
| # | Case | Result |
|---|---|---|
| 1 | every syntax_* example | used by exactly one lesson (the check) |
| 2 | a lesson with lessons under it | folds; open, and the lesson marked, on its page |
| 3 | a new SYNTAX_REFERENCE example, no lesson | the site check fails, naming it |
| 4 | the DSL lesson | its own text, main.fusion shown, a link to the project's page with every file |

---

## 31.7 `--settings` and `--diff` - the settings a build really uses (D.322, SET.030) - the plan (done 2026-12-15)

**Settings:** none (two command-line options; no setting added or changed).

`python main.py main.fusion --settings` prints every setting in force, its value and where it came from, then stops
(no build - as `--interface`, `--todo`); `--diff` prints only those changed from their default. The list and the
defaults come from `files/fusionSettings.xml` (64 settings in 23 sections), so a new setting shows up by itself.

```text
> python main.py main.fusion --settings
Settings for main.fusion - from settings.toml
[safety]
  mode = "strict"                 settings.toml
  maxCallDepth = "max"            default
  loopLimit = 1000000             default
[memory]
  ownership = "strict"            settings.toml
  ...
[libraries]
  Payments = "../libs/Payments"   settings.toml

> python main.py main.fusion --diff
Settings changed from their default - from settings.toml
[safety]
  mode = "strict"                 (default "safe")
[memory]
  ownership = "strict"            (default "relaxed")
```

#### Steps
- **31.7a** `src/config/settings_report.py` (new): `settings_report(config, main_file, only_changed)` - each template
  setting's value from what was read (`config.settings_data`, the names already made canonical) or its default; the
  source the file's name (settings.toml / .yaml / .json / .ini) or `Fusion.Settings in main.fusion`; `[libraries]`
  (no default) listed as read; a section with nothing to show left out
- **31.7b** `main.py`: `--settings` and `--diff` (either, or both - then `--diff`); a bad setting the same error as a
  build (exit 1); the usage lines; works with `python main.py --settings` alone (the `[project] main` file)
- **31.7c** `tests/test_settings_report.py` - the truth table below, one test a row
- **31.7d** Documents: CLAUDE.md "How to run", SYNTAX_REFERENCE settings section, spec 001-TomlSettings, Decisions
  SET.030 [BUILT] / D.322 (built), FeatureTree, `src/config/CLAUDE.md`, showcase
- **31.T** The tutorial: a lesson "Seeing the settings: --settings" under Fusion Settings in the Code (its text: both
  commands and what they print)

#### Truth table (Rule 4c)
| # | Case | `--settings` | `--diff` |
|---|---|---|---|
| 1 | no settings file | every setting, `default` | "every setting is at its default" |
| 2 | settings.toml sets one | that one `settings.toml`, the rest `default` | that one, with its default |
| 3 | a `Fusion.Settings { }` block | its settings `Fusion.Settings in main.fusion` | those changed |
| 4 | a setting written equal to its default | its file named | not shown (not changed) |
| 5 | settings.yaml / .json / .ini | that file named | as 2 |
| 6 | `[libraries]` entries | listed, the file named | listed (none by default) |
| 7 | an old name (`tab_width`) | shown as `tabWidth` | as 2 |
| 8 | a bad value | the build's error, exit 1 | the same |
| 9 | a choice written in another case (`"Strict"`) | as read | the same value - not changed |
| 10 | no program named, `[project] main` set | that program's settings | the same |

## 72.15 Notation variations, then 72.7 Fusion's own `'x':'y'` as a notation - the plan (waits for Q.186, Q.187)

**Settings:** none (`[dsl] allowed` stays with 72.6).

Decided: Q.188 B (for now) - a notation names its places. Waiting: Q.186 (which variations), Q.187 (what ends the
pattern). The steps below assume the suggestions (Q.186 A + D, Q.187 A); an answer that differs changes only its step.

#### Steps
- **72.15a Places (Q.188 B)** - `notation <pattern> in arguments, in a List : ...`; the places `in arguments`,
  `in a List`, `as a statement`, `as a value`, `in <Type>` (a builder block of that type or one inheriting it); none
  named - anywhere, as today; the parser tries a notation only where its places allow (sugar.py reads them, parser.py
  passes where it is); an unknown place or a type that isn't found an error naming the known places
- **72.15b What ends the pattern (Q.187)** - A: a symbol in quotes (`':'`) is part of the pattern, the first unquoted
  `:` ends it (B `::` / C `|`: the separator changed, the pricing example and spec 200's symbol table with it)
- **72.15c Typed holes (Q.186 A)** - `{name: type}`; matched by the value's type after the semantic pass (the parser
  keeps the candidates, the checker picks the one whose types fit - never two: a compile error naming both);
  `literal` - written text only, checked in the parser; an untyped hole as today
- **72.15d A block (Q.186 D)** - `{block}` last in the pattern: the block after the match becomes the replacement's
  builder block (72.2); notations `in <Type>` inside it reach that object
- **72.7 Fusion's own pairs as a notation** - `notation {from: literal} ':' {to: literal} in arguments, in a List,
  as a value : CharacterReplace(from, to)` in Fusion's own library, loaded for every program; the hard-coded
  `_replace_pair` removed from the parser; every pair test (71.2d-71.2d3) passes unchanged - the proof the mechanism
  works; its messages kept ("A replacement pair is 'x':'y' ...")
- **72.15e Tests** - `tests/test_sugar_dsl.py` extended: a row per place, per typed hole, the quoted symbol, the block;
  null both ways (Rule 4b); `ok ? 'x' : 'y'` stays the conditional
- **72.15f Documents** - spec 150 truth table, fusion.ebnf (`sugar_declaration`), SYNTAX_REFERENCE, DSL.md, the
  pricing example (`in Journal` on debit / credit), Decisions (D.335 from Q.188 and the answers), spec 200 (`:` row
  for a notation), FeatureTree, showcase
- **72.T** The tutorial: the Fusion DSLs lesson gains places, typed holes and a block - or lessons under it

#### Truth table (Rule 4c) - grows with the answers
| # | Case | Result |
|---|---|---|
| 1 | a notation with no place | tried wherever a value or a statement starts (as 72.3) |
| 2 | `in arguments` - used in a call's arguments | matched |
| 3 | `in arguments` - used as a variable's value | not tried - ordinary Fusion (or its error) |
| 4 | `in Journal` - inside `Journal() { }` / `with j { }` | matched |
| 5 | `in Journal` - outside a Journal block | not tried - `debit "cash" 1350m` an error as ordinary Fusion |
| 6 | an unknown place / type in `in` | compile error at the notation, naming the known places |
| 7 | `{from: literal}` given a variable | error: a pair's text is written in quotes |
| 8 | `{amount: money}` given an int | that notation doesn't match; another may; none - an error naming them |
| 9 | two typed notations fitting the same text | compile error naming both |
| 10 | `ok ? 'x' : 'y'` with the pair notation loaded | the conditional (the pair is only in arguments / Lists) |
| 11 | `{block}` notation, notations inside it `in <Type>` | each reaches the object the block builds |
| 12 | every 71.2d-71.2d3 pair test, the pairs now a notation | passes unchanged |


## 72.8 Decision tables and state machines - the first domain DSL package - the plan (approved 2026-12-16)

**Settings:** none (the hit policy and strictness are settings on the object - `{ hit = Hit.First }` - not
settings.toml).

Decided: Q.189 C, Q.190 A, Q.191 C, Q.192 A (D.338-D.341).

#### Steps
- **72.8a `import dsl Fusion.X`** - the loader finds a Fusion module in src/stdlib/Fusion/ by `import dsl` (as
  Fusion.Currency today, but asked for); its notations given to that file only
- **72.8b `Fusion.StateMachine`** - classes `StateMachine`, `State`; `machine {name} start {first} {block}`,
  `state {name} {block} in StateMachine`, `on {event} go {target} in State`, `on {event} go {target} when
  {condition...} in State` (a guard); `fire(event)` - `Error function` (Q.190 A), `canFire`, `current`,
  `history`; a target naming no state, a second start, a state named twice - an Error when the machine is built
- **72.8c `Fusion.Rules` - decision tables** - `DecisionTable<I, O>`; `table {name} {block}`, `when {test...} give
  {value...} in DecisionTable` (the test a lambda on the input), `otherwise give {value...}`; `decide(input)` - the
  first matching row (Q.191 A); no `otherwise` - an Error when the table is built
- **72.8d Tests** - tests/test_rules_dsl.py: each row of the truth table below; null both ways (an input of null - a
  NullError a catch handles; `?.` in a test runs on)
- **72.8e Example and documents** - examples/13_projects/rules/ (an order's shipping by a table, the order's life by
  a machine); SYNTAX_REFERENCE, spec 150 (or a spec page of its own), DSL.md, Decisions, FeatureTree, showcase,
  src/stdlib/CLAUDE.md, Library.html (`tools/library_doc.py`)
- **72.T** a lesson: Fusion State Machines and Decision Tables

#### Truth table (Rule 4c)
| # | Case | Result |
|---|---|---|
| 1 | `fire("open")` - the state has the move | the new state; `history` grows |
| 2 | `fire("lock")` - no move from here | an Error (Q.190 A), the state stays |
| 3 | a move with `when` - the test false | as 2 - no move |
| 4 | `go "Opne"` - no such state | an Error when the machine is built |
| 5 | no `start`, or two | an Error when the machine is built |
| 6 | a table: two rows match | the first wins (Q.191 A) |
| 7 | a table: no row matches | `otherwise`'s value |
| 8 | a table without `otherwise` | an Error when the table is built |
| 9 | `decide(null)` | a NullError a catch handles; a test written with `?.` runs on |
| 10 | the notations used without `import dsl Fusion.StateMachine` | ordinary Fusion's error |

---

## 72.10 A builder checks itself when its block ends (plan - done 2026-12-16; Q.193 C, Q.194 C, Q.195 A, Q.196 A -> D.342-D.345)

**Settings:** none (a later `[builders] check = true` only if asked).

- **72.10a** The check (per Q.193 C): a built-in interface `Built { Error function validate() }`, added when a
  program uses it; a class that implements it is checked
- **72.10b** At the end of each builder block (per Q.195 A - declaration, nested, `with`) `builder_blocks.py` adds
  `Error __check = obj.validate(); if __check { throw __check }` - only for a class that implements Built
- **72.10c** Fusion.StateMachine and Fusion.Rules `implements Built` (Rules gets `validate()`: no `otherwise`) -
  their mistakes now at the block's end, not the first `fire` / `decide` (closes 72.8h)
- **72.10d** While compiling: postponed - a check of written values needs comptime level 3 (methods run while
  compiling); a FEATURES line 72.10f under Task 62
- **72.10e** Tests `tests/test_builder_check.py` - a truth table: block kind (3) x implements Built or not x check
  passes / fails x caught or not; null both ways (Rule 4b); a class whose `validate` has the wrong signature
- **72.10g** Q.196's convention written in SYNTAX_REFERENCE / DSL.md
- **72.T** The rules example shows a machine broken at its block's end, caught; SYNTAX_REFERENCE section, spec 150,
  Decisions (D.342...), FeatureTree, showcase, lesson "Fusion Builders That Check Themselves"

---

## 72.11 Units of measure - the scaffolding, a toy Distance (plan - done 2026-12-16; D.347-D.356)

**Settings:** `[units] convert` - "error" (default, Q.207 A) / "auto": a value in another unit of the same kind,
going into a fixed unit (`double<Units.Distance<m>>`) - an error or converted. Into files/fusionSettings.xml once built.

Scaffolding only (D.346, the user 2026-12-16): the structure future science / engineering libraries use, so a value's
unit is explicit and nobody guesses - the Mars Climate Orbiter and the Gimli Glider
(files/Research/Units/Why_explicit_units.md - the note goes into the toy's code, its lesson and SYNTAX_REFERENCE);
a toy `Units.Distance` shows it. ChatGPT's brief and list
(files/Research/Units/) are input for those future libraries - not built now.

- **72.11a** The toy kind, built in: namespace `Units`, `enum Distance(double factor)` - mm, cm, m, km, um
  (Q.206 A, Q.204 C) in `src/stdlib/Fusion/Units/`; added when used (Q.203)
- **72.11b** Two ways to declare (Q.207): `double<Units.Distance> a` - any Distance unit, the value keeps the unit
  written (a value and its unit, D.333, D.350); `double<Units.Distance<m>> b` - the unit part of the type (only a
  double inside); int too; locals, fields, parameters, returns
- **72.11c** Values: `12.5<m>`, `3<km>` - a number then `<unit>`, no space (D.349); the unit looked up in the kind of
  what it goes into (Q.205 A); unknown, or another kind - a compile error; with no kind to go by and the name in two
  kinds - an error (`5<Mass.g>`)
- **72.11d** Using them: `+` `-` and comparisons of one kind - the right converted to the left's unit (D.350; an int
  losing a part an Error); `* number`, `/ number`; `.value`, `.unit`, `.to(km)`; printed `12.5 m`; into a fixed unit
  from another unit - `[units] convert` (Q.207)
- **72.11e** A library adds units (Q.208 A): `enum Imperial extends Units.Distance` - ft, mi - in a toy module
  imported only where needed (Q.203); a name already in another kind - a warning (Q.205 C, discouraged)
- **72.11f** Tests `tests/test_units.py` - a truth table (Rule 4c): declared form (kind / fixed unit) x value (same
  unit / other unit of the kind / other kind / unknown) x setting (error / auto) x int / double; a second toy kind
  for the name-in-two-kinds rows; null both ways (a field of a class that may be null)
- **72.11g** Later, FEATURES lines: the real catalogue (the brief - after 1.0, with experts), combined units
  (`d / t`), temperatures (an offset), logarithmic units, symbols in the IDE (`um` shown as the micro sign), the bare
  suffix (`2min`)
- **72.T** Lesson "Fusion Units" under Fusion DSLs; an example project `examples/13_projects/units/` (the toy
  Distance and the toy Imperial import); SYNTAX_REFERENCE, spec (types), fusion.ebnf, Decisions (TYP.022, D.351...),
  FeatureTree, showcase, settings docs

## 72.12 Values in a DSL - the right type checked, the developer's own checks used (done 2026-12-17)

**Settings:** none.

Structure only (D.346). Reframed by the user (OpenQuestions Q.209-Q.211): Fusion's core gets no `Valid` interface and
no forced `validate()`; the compiler checks a value's type, the developer checks the value with their own code, and a
DSL must go through that code.
- **72.12a** A wrong type in a DSL is a compile error before the program runs - a builder block's `total = 12` where
  total is money, a notation's typed hole, a nested block's argument; check each place, fix any that slips through
- **72.12b** A builder block sets a value through the class's own property (its setter runs - e.g. a Dna strand
  whose bases can't be changed) and reads through its getter; a field without a property is set directly, as in
  ordinary code
- **72.12c** A builder block may call the class's own functions (`addLine(...)`, `check()`) - any the developer
  writes; a struct the same where `[structs] functions` allows
- **72.12d** Tests `tests/test_dsl_values.py` - a truth table (Rule 4c): struct / class; field / property / function;
  right type / widened (int -> long, int -> money: allowed) / narrowed (long -> int: error) / wrong type (compile
  error); the developer's check passes / throws (caught / not); null both ways
- **72.12d2** A type forced to take only itself - no widening (Q.212; suggestion A: `exact long id`)
- **72.12e** Later (FEATURES lines): a value checked while compiling when it is written (72.4, D.330); the capture
  form `Dna d, Error err = Dna(...)` (72.8i)
- **72.T** A toy example: `Dna` (a property that won't let TCCG be altered) and a developer's own
  `interface Valid<T> { bool function validate(T value) }` - in the example only, not in Fusion; SYNTAX_REFERENCE,
  lesson under Fusion DSLs; spec, Decisions (D.357...), FeatureTree, showcase, DSL.md; the FEATURES 72.12 line renamed

## 72.13 Versions - a library states its version, Fusion gives each one `Version` (done 2026-12-18; Q.213-Q.221 -> D.361-D.365)

**Settings:** `[libraries]` - a library's entry may name the version the build uses
(`Tax = { folder = "libs/Tax", version = "1.4.2.0" }`); `[project] version` (70.3) unchanged - files/fusionSettings.xml,
spec 001.

Structure only (D.346), as answered (Q.213-Q.217): the version tells the developer which one they work with; Fusion
adds no matching rules - the developer's own code checks what it needs. Covers 39.7 (any library, not only a DSL's).
- **72.13a** A library states its version - `package.toml` (`[package] version`) or its module line
  (`module Tax version "1.4.2.0"`); both written must agree; the form checked - `x.x.x.x`, a string (Q.218)
- **72.13b** The built-in `interface Version { string function getVersion() }` (Q.219), added when used; each
  library gets one static `Version` - `Tax.Version.getVersion()`; `""` when it states none
- **72.13c** The program's own (Q.220): `Version.getVersion()` from `[project] version`, stored in the built program;
  `--version` (70.3) as today
- **72.13d** `[libraries]` may name the version the build uses - a library of another version is a compile error
  naming both and where each was written
- **72.13e** Tests `tests/test_versions.py` - a truth table (Rule 4c): stated in package.toml / the module line /
  both (agree / not) / neither; pinned / not; match / not; the program's own set / not; a bad form; null both ways
  (a Version held in a variable that may be null)
- **72.13f** `--version` on the built program (Q.221)
- **72.13g** Later (FEATURES lines, files/Research/Versioning/Review.md): a version's parts, a label
  (`-beta`), the compiler's own version (0.25, D.319), build facts (number, target), a minimum Fusion
  version (`[language] version`), a lock file with checksums and signed libraries (39)
- **72.T** A toy example `examples/13_projects/versions/` - a `Tax` library at 1.4.2.0 and the app's Help -> About
  text; SYNTAX_REFERENCE; lesson; spec 150, Decisions (D.361...), FeatureTree, showcase, fusion.toml, DSL.md;
  FEATURES 39.7 done with it

## Task 72's smaller items - 72.15g, 72.8g, 72.8f, 72.11g-j (plan - 2026-12-20; Q.224-Q.228 -> D.367-D.371)

**Settings:** none (a table's hit rule is a property on the table, not a project setting).

- **72.15g** A typed hole that repeats - `route {stop: string} (then {stop})...`: the repeat shares the first's type,
  every value checked; two different types on one name a parse error (built - 3 tests)
- **72.8g** Decision tables (Q.224): `hit = Hit.Unique` in the table's block - two rows true an Error from `decide`;
  `Hit.Collect` - every matching row's value; `Hit.First` the default (as now). `Hit` an enum in Fusion.Rules; tests
  (each hit rule, otherwise / none, null both ways); the rules example and lesson
- **72.8f** States and events as enums (Q.225): `StateMachine<DoorState, DoorEvent>` beside today's strings (kept);
  a state or event that isn't the enum's a compile error; `fire(DoorEvent.Open)`; tests, example, lesson
- **72.11g** Combined units (Q.226): `d / t` a speed, `w * l` an area - a kind made of others, worked out while
  compiling; another kind still an error
- **72.11h** Temperatures (Q.227): a temperature (a point) and a temperature change (a difference) as two kinds;
  months / years left to dates (43.1); logarithmic units after 1.0
- **72.11i / 72.11j** postponed (D.371): after 1.0, and with the IDE / method calls in interpolation
- **72.T** Lessons: Notation Variations, Rules, Units updated; SYNTAX_REFERENCE, spec 150 / 030 truth tables,
  Decisions, FeatureTree, showcase

(completed 2026-12-20: 72.15g, 72.8g, 72.11g, 72.11h, 72.8f - Q.229 A -> D.372)

---

## Plan - 72.16 A DSL's errors and tools (Scaffolding_Review.md G1-G5)

**Settings:** none - `--expand` / `--expect` are compiler options, not project settings.
**Decided:** D.385 (Q.236 A), D.386 (Q.237 A), D.387 (Q.238 B), D.388 (Q.239 C - tests never in the exe).

- **72.16a notation errors (Q.236):**
	- `sugar.expand` marks each hole's value with its notation and hole (`sugar_hole = (rule.named(), package, name)`), and the root with `sugar_origin` (the text written, the rule)
	- the type checker's argument / field / assignment mismatches: when the value is a marked hole, the message names the notation and hole; the column is the value's own
	- a value that isn't a hole (the rule's own code goes wrong) - the notation named, "in its replacement", the call as written
	- tests: `tests/test_notation_errors.py` - a typed hole, an untyped one, a field, a builder block's bare name, a repeated hole; null both ways (Rule 4b)
- **72.16b `--expand` (Q.237):**
	- the parser records each expansion (file, line, the tokens written, the node); a small printer writes a node back as Fusion (`src/parser/unparse.py` - only the node kinds a replacement can hold)
	- builder blocks: the bare names that became `obj.name`, one line per block
	- `main.py --expand`; main.py's options list, src/CLAUDE.md
- **72.16c several problems (Q.238):** as answered; the thrown Error's message lists them all, in the order given; nested blocks inner first as today
- **72.16d `@deprecated` on a notation:** `read_annotations` before a `notation` line (also in `collect`, which reads tokens); a warning at each use, naming the notation and the reason; never inside its own module
- **72.16e tests for an author (Q.239):** as answered - with A: `--expect file` compares the `--expand` output; `// expect error: text` on a line checks that line's error
- **Docs per part:** spec 150 (a row each), SYNTAX_REFERENCE, Decisions (a feature line per part), FeatureTree, showcase, DSL.md; an example program per part (Rule 4)
- **72.T:** lessons - "When a notation goes wrong" (the message, `--expand`) and "Testing a DSL"; per the DSL tutorial rule, normal code first, then the DSL

(completed 2026-12-25: 72.16a-72.16e, 72.16g - Q.236-Q.240 -> D.385-D.389; 72.16f postponed by the user; 72.T's part - the lesson Fusion DSL Errors and Tests, examples/13_projects/dsl_tests)

## HP.1 GCC 13 can't compile any Fusion program (the review's C6 - plan, waiting for the user)

**Settings:** none.

**What is wrong:**
- Every generated `.c` carries the whole runtime (`RUNTIME_PRELUDE`, `src/codegen/c_memory.py:755`), int256 included:
  `typedef _BitInt(256) fusion_int256` (`src/codegen/c_wide.py:106`)
- `_BitInt` came with GCC 14, so GCC 13 (Ubuntu 24.04's default) fails on every program, even hello world - the
  reviewer's 1771 failed tests
- `decimal` / `money` also need it: `* /`, rounding and division each work in int256 (`src/codegen/c_decimal.py`)
- Here: GCC 16.2, so nothing showed

**The choice (Q.246, asked with this plan):**
- A: GCC 14 or newer is required - the runtime checks `__BITINT_MAXWIDTH__ >= 256` and stops with one clear line
  (`#error "Fusion needs GCC 14 or newer (C23 _BitInt) - found GCC 13.3"`), the build shows that line, not GCC's 40
  errors; README Requirements and CLAUDE.md "a new machine" say GCC 14+ - about 45 min (suggested: small, honest)
- B: GCC 13 builds every program that doesn't use int256 or decimal arithmetic; those two parts are left out of the C
  (`#if FUSION_HAS_INT256`), and a program using them on GCC 13 gets the clear line naming GCC 14 - about 1.5 h
- C: GCC 13 builds everything but the int256 type itself - decimal's 256-bit steps on two 128-bit halves when
  `_BitInt` is missing (multiply 128 x 128, divide 256 / 128) - about 3 h, a sub-task of 47.8 rather than HP

**Steps (A):**
1. `c_wide.py`: before the int256 part, `#if !defined(FUSION_NO_BITINT) && defined(__BITINT_MAXWIDTH__) &&
   __BITINT_MAXWIDTH__ >= 256` - else the `#error`, with `__GNUC__` / `__GNUC_MINOR__` named in it;
   `FUSION_NO_BITINT` a switch for the tests only (no GCC 13 here)
2. `main.py` / the build: when GCC's output holds that line, print it alone as the error (`--errors json` too)
3. `python check.py --runtime`; README Requirements "GCC 14 or newer (C23 `_BitInt`), tested with GCC 16"; CLAUDE.md
   "Setting up a new machine" the same
4. Tests (`tests/test_gcc_version.py`): hello world built with `-DFUSION_NO_BITINT` gives exactly the one line and
   exit 1; built without it, runs as before; `--errors json` gives it as one error
5. `python check.py --full`, commit and push; HP.1 to `task/featuresArchive.md`
6. HP.1.T: no lesson (no language feature) - the Learn page "Getting started" names GCC 14 if it names a version

## HP.8 Every setting in fusionSettings.xml (plan - waiting for the user)

**Settings:** none new - the 49 decided ones written into the master template, marked not built.

**Why:** the xml is the one master list (the user, 2026-12-26 - CLAUDE.md auto-update policy); today it holds only the
56 built settings, and 49 decided ones are found only by searching (the sample `fusion.toml`, spec 001, Decisions).

**Steps:**
1. `files/fusionSettings.xml`: an attribute `status="designed"` on a setting not built yet (none written: built); the
   49 added in their sections, each with type, values, default, description and task, taken from the sample
   `fusion.toml`, spec 001 "Decided, not built" and their decision rows; a new section where none exists (`[threads]`,
   `[concurrency]`, `[hotpath]`, `[dsl]`, `[trust]`, `[hardware]` ...)
2. `src/config/settings_files.py` (`read_template`, the one reader the compiler uses): a designed setting left out of
   the defaults and the checks - nothing the compiler does changes; a designed setting written in `settings.toml` or a
   `Fusion.Settings` block: an error "`[dsl] allowed` is designed, not built yet (72.6)" instead of "no such setting"
3. `tools/settings_doc.py`: spec 001's "Decided, not built" written from the xml too, so it is never kept by hand
4. `check.py` `settings` check: the sample `fusion.toml` parses, and every key in it is in the xml with the same
   default; its tag [built] matches the xml (built / designed)
5. Tests: `tests/test_settings_formats.py` - a designed setting isn't a default and gives its clear error; the sample
   parses and matches the xml
6. `python check.py --full`, commit and push; HP.8 to `task/featuresArchive.md`; no lesson (no language feature)

About 2-3 hours (most of it writing the 49 entries carefully).

#### 42.52i The full service test suite (the user, 2026-12-26 - plan, waiting for approval)

**Why:** prove services work as expected and catch the gaps like 42.52h's - every facet tested, each compile error
tested, nothing left to chance. **Settings:** none (one facet runs under `[memory] assignment = "share"`).

**First - a bug found while planning:** a service passed on inside its own run block (`service(account).run` then
`withdrawChecked(account, 1)`, which runs its own `service(account).run`) takes the same lock twice - the program
waits for itself forever. Fix: a compile error - "a service passed on inside its own run block would wait for
itself" (D.262 "no waiting on itself").

| # | Facet | Cases (each a test) |
|---|---|---|
| 1 | where `go` stands | in main, a function, a method, a loop (for / while / labelled, break, continue), an if / else, a match, a try / catch / finally, a recursive function; a thread starting threads (two levels) |
| 2 | waits (table D) | before a read, a change, a call, a return; after a loop; a block's end; main's end; never at each pass; a value given twice is not a use |
| 3 | what a thread is given (table C) | int, long, double, bool, char, enum, string, bytes, struct, struct holding a string, struct holding a List, a class, List, Map, array, a function value, `byVal`, `byRef` / `readonly`, a null object (Rule 4b - a NullError at the wait, and with a check) |
| 4 | service int / long (table A) | `+=` `-=` `*=` `=`, a change reading itself, overflow, reads in if / while / for / return / match, to a plain parameter, through two functions, declared in an inner block, in a loop's body |
| 5 | an object's service (tables A, B) | fields read / changed, methods (void, giving a number, a string, an object), nested objects, null fields both ways, run with return / break / continue / throw / catch / finally inside, run in a loop, run inside a run (refused - the bug above) |
| 6 | a plain object promoted (D.398) | object, List, Map; `go f(x)` and `go x.m()` mixed; used after the wait; reassigned after the wait; a return while promoted; not worked out / kept / made in the loop / read by its condition; two shared values to one thread |
| 7 | classes holding collections (HP.9) | Lists of strings and objects, a Map, an array, strings - as a service and promoted; escapes through fields, indexes, methods, List methods, a call, a for loop |
| 8 | a child fails (D.396) | one, several, caught by the parent, passed to the caller, uncaught (exit code, message) |
| 9 | a parent fails (D.399, D.400) | child in a loop, in a called function, inside run, with a finally, already finished, failed, two levels (a grandchild stopped), caught inside the block (nothing stops) |
| 10 | memory | every program under the leak check; a service's last handle in a thread; strings and objects copied for a thread freed |
| 11 | settings | `[memory] assignment = "share"` - 42.52h1 closed there; `[safety]` checks inside threads |
| 12 | repeats and load | each shared-state test 5 times; 64 threads; 100,000 changes |

**Files:** `tests/test_services_suite.py` (facets 1-12, one class per facet); the existing tests stay. A failing
facet is fixed in the same step when small, else logged in FEATURES under 42.52i. **Done when:** every row has its
tests, all pass 5 runs in a row.

Done 2026-12-26 (the D.262 above should read D.264 - "a service waiting on itself"): tests/test_services_suite.py; found and fixed - a service passed on in its own run block and a run inside a run (compile errors), a grandchild not stopped while its parent waited for it (a waiting thread passes the stop on), a value put into a service field wrongly refused, 42.52h1 (share mode).

## HP.6.5 / 42.52 The `service` prototype - the design (approved 2026-12-26: D.396-D.398)

**Settings:** none (`[threads] enabled`, `[concurrency] autoService` and the rest stay designed - HP.8; the prototype
acts as autoService "on").

**Why:** Fusion's boldest claim - shared state with no data races and no hand-written locks - tested before the
compiler is rewritten (the review's step 5, the one exception to the freeze D.392). Built on what is decided:
version one's five rules (Concurrency.md 3.11), the temporary service (Ownership.md section 6, truth tables 5-7,
42.19), D.263, D.393, D.396 (a thread that fails), D.397 (where the parent waits), D.398 (a service given to threads).
Nothing about threads exists yet: `go`, `service`, `async` are reserved words only.

#### In the prototype

- `go f(args)` and `go x.method(args)` - a thread runs the call
- the wait placed by the compiler (Q.245): where a value a thread was given is next used, or the scope's end
- `service int` / `service long` - a whole number several threads change (explicit)
- `service Account account = Account(...)` - a class object as a service (explicit)
- a plain object given to threads - promoted to a service for the time (implicit, 42.19), then plain again
- `f(service Account a)` - a service parameter (Q.248 A); `service(a).run { }` - several statements as one step
- a thread that fails (D.396); the cost measured - a request against a plain variable (3.11 "Roadmap")

#### Left out - each a compile error naming its task, never silently accepted

- a service of any other type (double, string, List, Map, struct) - 42.1; a service as a class field or at module
  level, threads at class level - 42.1; `service(x).X = ...` settings, mailbox, timeouts - 42.2, 42.14; `await`,
  `async` - 42.49
- one thread given two services or promoted values, a statement or `run` touching two - groups 42.3 / 42.20
- a worker pool (each `go` one OS thread for now) - 42.0 phase 3; snapshots; a deterministic test mode

#### The design - what the developer writes

```fusion
class Account
    public int balance = 0
    constructor(int balance)
        this.balance = balance
    public void function withdraw(int amount)
        if balance >= amount
            balance -= amount

void function withdrawChecked(service Account account, int amount)    // a service parameter (Q.248 A)
    service(account).run                                              // the check and the change: one step
        if account.balance >= amount
            account.balance -= amount

void function count(service int hits, int times)
    for i in range(0, times)
        hits += 1                                                     // one step - never a lost update

void function main()
    service int hits = 0                    // explicit
    Account account = Account(1000)         // plain - main alone uses it: normal calls
    account.withdraw(10)                    // 990
    go count(hits, 10000)
    go count(hits, 10000)
    go account.withdraw(800)                // promoted to a service for the time - one service for all three
    go account.withdraw(800)
    go withdrawChecked(account, 100)
    print("started")                        // needs neither - runs at once
    print(hits)                             // waits for the two threads given hits: 20000
    print(account.balance)                  // waits for the three given account: 90 in any order -
                                            // one 800 and the 100 pass, the second 800 is refused
```

#### Truth table A - a statement on an explicit service, by a thread (or the parent with no thread running)

| # | Statement | `service int hits` | `service Account account` |
|---|---|---|---|
| 1 | read: `print(hits)`, `int n = account.balance` | one step: the value copied out | one step: copied out (an object field: a deep copy - nothing escapes) |
| 2 | change: `hits += 1`, `hits = hits * 2`, `account.balance -= 5` | one step - no lost update | one step |
| 3 | a method: `account.withdraw(50)` | - | one step - the whole method |
| 4 | a statement naming two services | compile error - groups 42.3 | the same |
| 5 | an explicit service never given to a thread | a warning (3.11): no other thread uses it | the same |
| 6 | `service Account a = null` / no value | compile error - a service always holds a value | the same |
| 7 | taken out: `Account b = account`, `return account`, `list.add(account)` | - | compile error - nothing escapes; `byVal account` copies it |

#### Truth table B - a `service(x).run` block

| # | Case | Result |
|---|---|---|
| 1 | `service(account).run` - `account` an explicit service or a service parameter | one step: no other thread touches it until the block ends |
| 2 | inside it, `account.withdraw(5)` | in the same step - no second wait |
| 3 | `go` inside it, or a second service used in it | compile error - 42.3 |
| 4 | `return` / `break` / an error leaving the block | the service released on the way out |
| 5 | `service(n).run` where `n` isn't a service | compile error naming it |
| 6 | a null field inside it: `account.owner.name` | a NullError, the service released, a `catch` handles it; `account.owner?.name` runs on (Rule 4b) |

#### Truth table C - what a thread is given (`go f(...)` / `go x.m(...)`)

| # | Given | Result |
|---|---|---|
| 1 | int, double, bool, a plain struct, a string | copied |
| 2 | an explicit service | the same service - another handle (3.11 rule 1) |
| 3 | a plain object, List or Map - `go f(x)`, `go x.m()` | promoted: a service until the parent waits for the threads; each thread's whole call one request (truth table 7); then `x` plain again |
| 4 | the same plain `x` to several threads, by either form | one service for all of them (Q.248) |
| 5 | `byVal x` | a deep copy - the thread's own, nothing shared |
| 6 | `byRef x` / `readonly x` | compile error - 42.22 |
| 7 | `go f(...)` where f gives a value | compile error - "go runs a call that gives nothing; a value: async (42.49)" |
| 8 | two services or promoted values to one thread | compile error - groups 42.3 / 42.20 |

#### Truth table D - where the parent waits (Q.245) and errors (D.396)

| # | Case | Result |
|---|---|---|
| 1 | the parent uses a variable a running thread was given (reads, changes, calls) | waits there for every thread given it - a change or a call too |
| 2 | a thread no later statement needs | waited for at the end of the scope that started it (D.263) |
| 3 | threads started in a loop | waited for after the loop, or where a value is needed - never at each pass |
| 4 | one thread fails | the others run on; its error thrown where the parent waits - a `catch` there handles it |
| 5 | two or more fail | one Error: "2 threads failed:" and a line each, in the order started (D.387) |
| 6 | `main` ends | every thread waited for first - none outlives it |

#### The design - the C it becomes

- **Threads:** a small layer in the runtime - Windows: `CreateThread`, `WaitForSingleObject`, `SRWLOCK`;
  elsewhere POSIX threads (main.py adds `-pthread` off Windows); no new DLL on Windows
- **A service:** a heap block `{ lock, handles (atomic), value }`, freed with its last handle. Step one: every
  service a lock. Step two (42.52e): a `service int` whose every use is a single read or `+=` / `-=` / `=` becomes a
  C11 atomic - the compiler's choice (3.11 rule 2), so the two can be measured
- **A promoted variable:** at its first `go`, the variable's value moves into a service block (the threads and the
  parent share the handle); at the wait, the value moves back into the variable and the block is freed
- **A statement on a service:** lock; the statement; unlock on every way out. A `run` block: lock at its start,
  unlock at every exit. A thread's whole call on a promoted value: lock around the call
- **`go`:** the arguments copied / moved into a small struct; a generated starter unpacks them, calls the function,
  keeps an uncaught error. Each scope with a `go` keeps its threads in a list; the compiler writes a wait (join those
  given variable v; gather their errors) before each first use found by a walk of the following statements, and at
  the scope's end
- **The runtime made safe for threads:** the current error, the trace, the call-depth base, `fusion_at` and the hint
  state become `_Thread_local`; the leak-check list and the live-object count take a lock / an atomic. Strings are
  already safe (each owns its text); a List / Map / object's count stays plain - one thread holds it at a time

#### Steps (each a sub-task, `python check.py` and a commit after each)

1. **42.52a** The runtime for threads: the layer, the thread-local state, the leak list - a C-level test
2. **42.52b** `go f(...)` with copied values, and the waits (table D): parser (`GoStmt`), the checks (table C rows 1,
   6-8), the C, errors gathered (D.396); tests: threads run, the waits fall where table D says, errors, a loop of `go`
3. **42.52c** `service int` / `long` (table A) and service parameters; tests: 4 threads x 10,000 increments = 40,000
   every time (3.11 first test 1), under the leak check
4. **42.52d** service objects, `service(x).run` (tables A, B), promotion of a plain object (table C rows 3-5),
   `go x.method()`; tests: concurrent withdrawals never break the balance (first test 2), null both ways, nothing
   escapes, one service for several threads
5. **42.52e** Atomics for a simple `service int`; a benchmark - a plain int, a service by lock, by atomic; one thread
   and four - `files/Research/Services/Prototype_cost.md`
6. **42.52f** README Feature 5 runnable (HP.3); an example `examples/13_projects/bank_services/`; SYNTAX_REFERENCE,
   spec 100, Service.md and Ownership.md section 6 (the tables, the wait), Decisions (CON lines [PARTIAL]),
   FeatureTree, showcase, fusion.ebnf; 42.T's part: a lesson "Fusion Services: a First Look"

About 2 days of work, a commit at each step.

#### 42.52g A parent's error stops its children safely (the user, 2026-12-26 - approved: D.399, D.400)

**The rule (the user):** a parent waits while its children finish; a parent that gets an error stops its children -
safely if possible; its error shows the parent's error, each child's error, and whether each child stopped safely;
files and connections are closed by autoClose as a child stops. Already the design: Concurrency.md "Cancellation /
interrupt" (cooperative - "killing a thread from outside can leave locks held and data half-written") and its
"structured concurrency" (a parent cancels its children, ends only after them).

**Settings:** none now (a time limit on stopping - `[concurrency] timeouts`, designed, 42.14).

| # | Case | Result |
|---|---|---|
| 1 | the parent's error leaves the block that started the threads (D.399) | each child asked to stop; the parent waits for all of them, then its error goes on |
| 2 | the parent's error is caught inside that block (D.399) | nothing stops - the children run on |
| 3 | a child asked to stop | stops at its next safe point: a loop's pass, a function call, a service's lock; a `CancelledError` raised there - it unwinds as any error: finally blocks, values freed, services given back, autoClose (once 43.10 is built) |
| 4 | a child in a long call (a file read, a C function) | stops when the call returns - never killed from outside (that leaves locks held); the parent waits |
| 5 | a child that catches the `CancelledError` | it may clean up; it is not asked twice; the parent still waits for it |
| 6 | the parent's error, shown (D.400) | its own type and message, then "while stopping N threads:" and a line per child - stopped safely / failed: its message / had already finished |
| 7 | a child fails while the parent is fine | D.396 as now - unchanged |

**In C:** each thread's record gets an atomic stop flag; `fusion_go_quiet` becomes `fusion_go_stop`: set every flag,
join, gather each child's result into the parent's error. Safe points: a check of the thread's own flag (a
`_Thread_local` pointer, NULL in main) at each loop pass, each function entry and each service lock - one load and
a branch. `CancelledError` a built-in error type (FUN.012 lists it).

**Steps:** the runtime (flag, stop, the report); the checks at safe points; the error text; tests - a child stopped
in a loop, in a called function, in a run block (the service given back), a finally running, a child failing as
it stops, a caught parent error (nothing stops), leaks; FEATURES 42.52b1 closed; Decisions D.396 extended; the lesson
part in 42.52f.

**Done 2026-12-27:** 42.52a-i all built; 42.52f closed it - README Feature 5 runs as shown (a test holds it), the example bank_services, SYNTAX_REFERENCE syntax_services / syntax_service_run, Service.md "The prototype (42.52)", the lesson Fusion Services: a First Look.

## 35.13 Tier 2 in the self-hosted compiler (complete 2026-12-27 - moved from files/taskSummary2.md)

#### 35.13 Tier 2 in the self-hosted compiler - the detailed plan (approved 2026-12-27)

**Settings:** none. **Target:** list A's tier-2 part - `List<T>`, `Map<string, T>`, enums (plain and with data,
holding themselves), `match` - plus the few extras the five tier-2 examples use, so each of them builds:
`syntax_lists` (`.sort .filter .reduce .contains .insert`, `lines`, `words`, `byVal`), `syntax_maps` (`.get .keys
.toList`), `syntax_enums`, `syntax_enum_data` (`double`, `formatNumber`), `syntax_match` (nothing extra). The
compiler's own source stays on list A (the "subset" check).

**The C it writes - the same design as the Python compiler's**, ported as text: each List / Map type its own
functions, written on demand (a counted block - retain shares, clone copies deeply, free lets go at 0 -
src/codegen/c_collections.py); an enum with data lowered to a struct with a kind and each variant's fields, boxed on
the heap when it holds itself (c_enums.py `lower_data_enums`); `match` a chain of tests on the kind, binding the
fields. Only the functions a program uses are written. Not byte-identical C - the tests compare what the programs
print, and the leak check (`--leak-check`) on each. *Not chosen:* moving List / Map into `runtime/fusion_runtime.h`
as macros both compilers use - less code here, but it changes the Python compiler's output; a later idea.

| Step | What | Tests (each added to SLICES: built by both, the same output, leak-free) |
|---|---|---|
| 35.13a | Parser: `List<T>` / `Map<K, V>` types, `List<T>()`, a method call on a value (`xs.add(1)`), `enum` declarations (plain, with data), `Enum.Value` / `Enum.Variant(...)`, `match` with cases, bindings and `else` | the tree printed for each form (`--tree`, like `--tokens`) against the expected text |
| 35.13b | `List<T>`: a literal, `.add .len .removeAt .indexOf .has .join`, `xs[i]` read and set (checked), `for x in xs`, passed, returned, freed; then the extras | small programs per method; `syntax_lists` |
| 35.13c | `Map<string, T>`: `m[k] = v`, `.has .len .get .keys .toList`, `for k in m.keys()` | small programs; `syntax_maps` |
| 35.13d | Enums: plain (an int and its name), with data, holding themselves (boxed), a static call | `syntax_enums`, `syntax_enum_data` |
| 35.13e | `match`: on an enum with bindings, on a value, `else` | `syntax_match`; an enum tree like the compiler's own `Node` |

**Size:** about 1,500 lines of Fusion in the parser and code generator; a commit per step. **Risk:** the
compiler's code follows its rules (28.1.2 - big lists as read-only parameters, never returned per node); the
selfhost build time is watched.

---

## 35.14b Errors in the self-hosted code generator (done 2026-12-28) - from the 35.14 plan, verbatim

**Errors as the Python compiler's (checked 2026-12-27):** every failure travels - an Error returned and a run-time
one (an index outside a List, a missing key) alike; a caller captures either (`string s, Error err = pick(xs, 5)`),
nothing leaks on the way, and one nobody captures ends the program with the call trace (`at pick (...)`,
`at main (...)`). Today the self-hosted compiler stops at once (FUSION_CHECK). *The hard part:* a failure inside an
expression leaves the temporaries in flight (`name(1) + pick(xs, i)` - `name(1)`'s new string) inside a GCC
statement expression that never finishes. So each statement's temporaries move out to the statement: declared
(empty) at its start, freed after it and on its failure path, from where the function's failure path frees what it
owns, adds its trace line and returns - the Python compiler's way.

| Step | What | Tests (built by both compilers: the same output and exit code, leak-free) |
|---|---|---|
| 35.14b | Errors: the `Error` type (`.message`, `if err`), `return Error(...)`, every failure travelling (statements' temporaries freed on the way), a capture, an uncaught one with its call trace - closing the gap 35.13d noted | small programs: returned and run-time errors, captured and not, with strings / Lists / enums in flight |

**As built:** not statement-level temporaries but a chain of local labels (`__label__`) in each GCC statement expression - each frees the temporaries worked out so far and jumps on; the statement's failure block (written before it) frees what the function owns, adds the trace line and returns; a capture takes the error instead.

## 35.14c Modules in the self-hosted compiler (done 2026-12-28) - from the 35.14 plan, verbatim

| Step | What | Tests (built by both compilers: the same output and exit code, leak-free) |
|---|---|---|
| 35.14c | Modules - one file a module (D.403): selfhost/parser/ast.fusion moves into parser.fusion, `<folder>/<folder>.fusion` read; each imported module read and parsed once, its names `fu_<module>__<name>` (as the Python compiler's), `mod.f()`, `mod.Struct(...)`, `import mod.Name` then `Name` alone; `public` read, not checked (D.402) | a program of three modules (an enum, a struct and functions shared) |

**As built:** the names are resolved before the code is written (codegen.fusion "modules": `resolveNode`, the scopes followed block by block), so the code generator sees one program; selfhost/main.fusion reads the modules (`loadModules`).

## 35.14d The program and library built-ins (done 2026-12-28) - from the 35.14 plan, verbatim

| Step | What | Tests (built by both compilers: the same output and exit code, leak-free) |
|---|---|---|
| 35.14d | Program and library: `main(string... args)`, `exit`, `run`, `readBytes`, `writeText`, `bytes` (`len`, `data[i]`), `lenb`, `toBytes`, `charCode`, `fromCharCode`, `slice`, `left`, `right`, `startsWith`, `endsWith`, `lastIndexOf`, `replace`, `repeat`, `toUpper`, `toHex`, `toInt`, `toString`, `wrapAdd`, `wrapMul` - a table of name, runtime C function and types, as the Python compiler's | small programs per group; the arguments and a file written then read |

**As built:** `builtin(name)` in codegen.fusion is the table (C function, parameters, result, whether it is told its place, extra arguments); `bytes`, `byte` (as an int in arithmetic), `string + char`, a field of a value not stored. The driver asks GCC what it builds for (`gcc -dumpmachine`) and gives a Windows program the 8 MB stack, as main.py does (Q.255). With this the self-hosted compiler builds its own source, and that build builds it again to the same C.

## 35.14 The rest of list A (complete 2026-12-28) - the plan as it stood at the end, verbatim

#### 35.14 The rest of list A in the self-hosted compiler - the detailed plan (approved 2026-12-28 - Q.254: D.403)

**Settings:** none. **Target:** everything else list A holds (task/selfhost_subset.md "35.12 The fixed list"), so
the self-hosted compiler can build its own source - 35.2 then checks it does so twice, the same. The compiler's
source uses plain `Error` only (no error types of its own), no `try` / `catch`.

| Step | What | Tests (built by both compilers: the same output and exit code, leak-free) |
|---|---|---|
| 35.14a | Parser: `import a` / `import a.Name`, `public`, `T, Error function` (the result type marked as one that can fail), `T x, Error err = f()` (a capture), `string... args`, `Error(...)` | `--ast` for each form (AST_CASES) |
| 35.14e | It builds itself: the Python-built compiler builds `selfhost/` (stage 2) and stage 2 passes tests/test_selfhost.py's programs; each gap found fixed here | stage 2 run on the slices |

**Size:** about 2,000 lines of Fusion, 35.14b the biggest (the temporaries touch every expression); a commit per
step. **Risk:** the compiler's own source is about 5,400 lines today (more after 35.14) - its build time and memory under stage 2 are watched
(28.1.2's rules: big lists read-only parameters, never returned per node).

**35.14e as built:** `FUSION_SELFHOST_STAGE=2 python -m pytest tests/test_selfhost.py` runs every test on the compiler the self-hosted one builds from its own source - 289 passed; no gap needed fixing.

## HP.6.6 / 35.12 (complete 2026-12-28 - 35.2 passed: stage 2 and stage 3 wrote the same C) - the plan, verbatim

## HP.6.6 / 35.12 Self-host on a fixed list of features (plan - approved 2026-12-27: Q.252 A -> D.401, Q.253 B -> D.402)

**Settings:** none (`selfhost/settings.toml` keeps `[memory] ownership = "relaxed"` until Q.253's checks are
ported - D.107).

**Why:** the review's step 6 - the compiler being rewritten stops growing; a feature off the list waits until
after self-hosting (the freeze, D.392). **Where it stands:** `selfhost/` (3,918 lines of Fusion: lexer, parser,
codegen with type checks) compiles the 18 tier-1 programs, each matching the Python compiler's output
(tests/test_selfhost.py); it can't compile itself - its source uses tier 2 and 3 features (task/selfhost_report.md).

#### List A - what the compiler's own source uses (measured 2026-12-27 with example_subset.py's walk)

| Area | Beyond tier 1 |
|---|---|
| Collections | `List<T>`, `Map<string, T>`; `.add .has .indexOf .join .len .removeAt`; `for x in list` |
| Enums | enums with data, holding themselves (`enum Node { Program(List<Node> decls) ... }`); `match` on them |
| Errors | `T, Error function`, capturing an error (`Ship s, err = load()`), error types, `Error("...")` |
| Modules | `import`, `public`, a module's name before a struct (`codegen.Ctx`) |
| Program | `main(string... args)`, `exit`, `run` (calls GCC), `readBytes`, `writeText` |
| Bytes and text | `bytes`, `lenb`, `toBytes`, `charCode`, `fromCharCode`, `split`, `slice`, `left`, `right`, `startsWith`, `endsWith`, `lastIndexOf`, `replace`, `repeat`, `toUpper`, `toHex`, `toInt`, `toString`, `format` |
| Numbers | `wrapAdd`, `wrapMul` |

Already in tier 1 and used: functions, structs, arrays, strings, interpolation, lambdas, `if` / `while` / `for`,
`break` / `continue`, `+ - * < <= > >= == != and or not`. **Not used** (and not needed to self-host): classes,
generics, interfaces, `try` / `catch`, ownership checks, DSLs, services, money / decimal.

#### Steps (each a sub-task: FEATURES line, `python check.py`, a commit)

1. **35.12a** The list written down - `task/selfhost_subset.md` "35.12 The fixed list" (list A, then list B as
   Q.252 decides); a check (`tools/selfhost_subset.py`, in check.py) that the compiler's own source uses nothing off
   list A - so it can't grow by accident
2. **35.0c** The CRLF column (small, open since 72.3) - the lexer first, as everything reads through it
3. **35.13** Tier 2 in the self-hosted compiler: List, Map, enums with data, `match` - tests: syntax_lists,
   syntax_maps, syntax_enums, syntax_enum_data, syntax_match added to SLICES, each matching the Python compiler
4. **35.14** The rest of list A: errors (`T, Error`, capture, error types), modules and `import`, `bytes`, files,
   `run`, `string... args`, the library functions listed - tests: the tier-3 programs that use them
5. **35.2** It compiles itself, twice: the Python-built compiler builds `selfhost/` (stage 2), stage 2 builds it
   again (stage 3); stage 2's and stage 3's C must be the same, byte for byte - a test, and `check.py --selfhost`
   runs it
6. **Then** list B (D.401): tiers 2 and 3, then the rest of what was built on 2026-12-27, one topic a sub-task; the
   other checks ported with their features (D.402). The Python compiler is kept afterwards - a backup and for
   maintenance (D.401)

**Size:** steps 3-4 are the bulk - the codegen grows by perhaps 1,500-2,500 lines. A step a session or two;
each ends with the suite green. **Done when:** step 5's test passes - HP.6.6 closes there; list B goes on under
Task 35.

## 35.17b1-b2 and 35.18a (complete 2026-12-29 - every check passes on Linux in Docker; the mockup approved) - the plan as it stood, verbatim

## 35.17b Linux runs and 35.18 the debug monitor (plan - waiting for the user's approval, 2026-12-29)

#### 35.17b The tests run on Linux (CLAUDE.md Rule 0b)

The first Docker run (`linux_check.py --quick`) never ended: on Linux main.py writes `main`, not `main.exe`
(main.py:225), and the self-host fixture waits for `main.exe` (tests/test_selfhost.py:80), so it rebuilt the
compiler again and again. About 60 test and tool files (150 places) name `.exe` themselves.

**Settings:** none.

| Step | What | Tests |
|---|---|---|
| 35.17b1 | One helper for a program's executable - `exe_path(path)`: `.exe` on windows, none on linux / macos / other (`[OS]`, one place) - in a small shared module the tests, check.py and tools import; every `.exe` they write themselves replaced by it (`.gitignore`-style patterns and Windows-only branches kept, each with its `[OS]` note) | the Windows suite as before |
| 35.17b2 | The full Linux run in Docker: `python tools/linux/linux_check.py`; each failure fixed, or scheduled with its reason | every check `[OK]` on Linux too |
| 35.17b3 | WSL's Ubuntu (once its user is made): `--setup-wsl`, then `--wsl` - the same result | the same |

#### 35.18 The Debugger Admin - what is running, the logs, the commands as buttons (user, 2026-12-29 - debugging only)

**First the spec (user, 2026-12-29):** it becomes part of Fusion's tooling - an independent app left running, off
unless asked for, HTML tabs and a backend any front can use (VS Code, a developer's own dashboards), a developer's
own tabs, no key stored: `files/spec/171-DevAdmin.md` (D.407) with Q.257-Q.260. The steps below are revised to the
spec once it and the questions are settled - Q.257 decides whether the window is Tkinter at all.

A desktop window (Python's Tkinter - not Fusion yet), designed first as an HTML page the user reviews. The user
does not want to read logs by hand or type Python commands: every command is a button, every log is read in the
window. It runs on any PC and system - nothing names this PC, its user, its drives or a particular container or
distro (they are found, or set in the git-ignored `tools/local/` - user, 2026-12-29).

**Two pages (user, 2026-12-29 - mockup approved, then this added):** **Runs & logs** (the approved mockup) and **PC
specs & memory** - the PC's CPU and memory now, the build's own (every process of the run, or its Docker container),
the last 5 minutes as lines, the PC's details, and the **memory trail**: the peak memory of the Fusion compiler, the
self-hosted compiler and each example program, run by run, kept so a growth shows (a start of the trail of memory).

**Storage (user, 2026-12-29):** Dropbox holds the raw code and samples only - its space is limited. The memory trail,
the run logs it keeps and Docker's work go in the data folder outside it (this PC: the E drive, set in the local
file - never in the code), as JSON Lines a month (`<data folder>/memory/2026-12.jsonl`), exported as CSV on request.

**Settings:** none in Fusion's settings (a tool). Its own: `tools/local/debugger.toml` (git-ignored, made on first
start, changed from the window) - the refresh time, the work folder, the data folder, the WSL distro.

**Security (Rule 0):** the buttons run a fixed list of commands only (check.py's and linux_check.py's options) - no
box to type a shell command into; test names picked from the failures list, checked against `tests/` before they
are passed on; listens on no port; shows no secrets.

| Step | What | Tests |
|---|---|---|
| 35.18a | The HTML mockup `tools/debugger/mockup.html` (static, sample data) for the user to review. **Top bar:** last updated, pause, refresh every N s. **Running:** each run started from the window (what, where - Windows / Docker / WSL, time, its stage), each Docker container (up, CPU, memory) with its busiest processes and command lines, WSL's distros and state - a **Stop** button on each run (the runner's stop, never the container). **Commands (buttons):** on Windows - all checks, quick, docs, selfhost, one example; on Linux - Docker all / quick, WSL all / quick, re-run the failed tests (picked from the list), rebuild the image, set up WSL; **Logs:** tabs for check / compile / linux / example and each open failure (logs/failures), followed live or held, a search box, the failed tests listed with their reason (click: the detail) | the user's review - the layout changed until approved |
| 35.18b | The data and the commands, in `tools/debugger/debugger_data.py` (no window code): each source a function returning plain values - logs' tails, check.py's stage, `docker ps` / `stats` / `images` / `exec ps`, `wsl -l -v`, the failed tests out of a log; each command a named entry in one table (its arguments fixed); runs started as child processes, their output to a log, stoppable; a missing tool (no Docker, no WSL) shown as "not installed", never a crash; `[OS]` notes (WSL only on windows; linux / macos: Docker, or the checks run directly) | tests with sample command output; the command table (no free text reaches a shell); a run started and stopped |
| 35.18b2 | The footprint, in `tools/debugger/footprint.py`: the PC's CPU and memory, each process's (CPU, memory now, its peak) - `psutil` (a dev tool's package, in files/requirements.txt; nothing the compiler needs); a run's processes (the run and its children), a Docker run's from `docker stats`; `[OS]` the peak - windows: the process's peak working set; linux / macos: the largest seen while polling, and `ru_maxrss` for a finished child; the trail written by check.py's examples and selfhost steps only when the Debugger asks (`FUSION_MEMORY_TRAIL=<folder>` - check.py never needs it) | sample processes measured; a trail written and read back; the folder outside the repo |
| 35.18c | The window, `tools/debugger/debugger.py`: the approved layout in Tkinter; the data read in a background thread (the window never freezes); a log followed live or scrolled back and held; the buttons greyed while their tool is missing or a run of theirs is going | started and closed by a test where a display exists; by hand on Windows, and in WSL (`python3-tk`) |
| 35.18d | `tools/debugger/README.md` - how to use it: start it, each panel and button, what Stop does, the local settings file, first-time set-up on a new PC (Docker Desktop / WSL / Linux / macOS); tools/CLAUDE.md, CLAUDE.md "How to run", Main.md | the docs checks |

**Order:** 35.17b first (the Linux run shows what still breaks), then 35.18a - the mockup reviewed before the
window is built.

## 35.18 The Dev Admin's first version (complete 2026-12-29 - tools/debugger/, 29 tests) - the plan, verbatim

#### 35.18 The Dev Admin, for Fusion's own development (spec files/spec/171-DevAdmin.md)

**Settings:** Fusion's `[admin]` settings are designed (fusionSettings.xml, Task 75) - not read by this version. Its own:
`tools/local/debugger.toml` (git-ignored, written on first start) - `data_folder` (default `~/.fusion-admin`; this PC
`E:/Fusion/admin`), `refresh` (seconds), `keep_runs` (200).

**Shape:** one backend in Python (`tools/debugger/`), HTTP on 127.0.0.1 with a token made at each start (D.409); the
pages (from the approved mockup) served by it and shown in the system's web view through pywebview (D.408) - or in
the browser when pywebview is missing; nothing listens unless it is started. psutil and pywebview are a dev tool's
packages (`tools/debugger/requirements.txt`) - the compiler and check.py never need them.

**Security (Rule 0):** only 127.0.0.1; every ask carries the token (a header; the page gets it once in its address);
the Host header must be 127.0.0.1:port (no DNS rebinding); a fixed table of commands, their arguments fixed - a test
name only from the failures list, checked against `tests/`; no key, password or token stored but the start token,
in the data folder, readable by this user only.

| Step | What | Tests |
|---|---|---|
| 35.18b | `config.py` (the local file, the data folder); `sources.py` - logs' tails, the open failures, check.py's stage (task_status.json), the Linux runner's current run, `docker ps` / `stats`, `wsl -l -v` - a missing tool "not installed", never a crash; `runs.py` - the fixed command table, a run a child process (`[OS]` windows: its own process group, stopped by Ctrl+Break; linux / macos: its own session, SIGINT, then SIGTERM / SIGKILL after a grace), its output in a bounded buffer and a log file, each finished run's record (`runs/<month>/<id>.json`, the log beside it), more than `keep_runs` moved to `old/`; `server.py` - the asks of spec 171 section 5 | sample command output read; the table refuses anything else; a run started, stopped, its record kept and read back; the buffer's bound; the token and Host checks |
| 35.18b2 | `footprint.py` - the PC's CPU and memory, a run's processes (the run and its children), the Dev Admin's own, the last 5 minutes kept (bounded); `run_measured` - a finished child's peak memory (`[OS]` windows: its peak working set, read from its handle; linux / macos / other Unix: `ru_maxrss` from `wait4`); the trail - `memory/<month>.jsonl` in the data folder, written by check.py's examples and `--selfhost` only when `FUSION_MEMORY_TRAIL=<folder>` is set (the Dev Admin sets it for its own runs) | a child's peak measured; a trail written and read back; nothing written without the variable |
| 35.18c | The pages `tools/debugger/page/` (index.html, admin.css, admin.js) - the mockup's two tabs with live data, refreshed every N s, a run's log followed live or held, the kept runs listed and two compared; `admin.py` - starts the backend, opens the window (pywebview), or the browser | the page served with the token, refused without it; started and closed by a test with no window (`--no-window`) |
| 35.18d | `tools/debugger/README.md` - how to use it (start, each panel and button, Stop, the local file, set-up on a new PC); tools/CLAUDE.md, CLAUDE.md "How to run", Main.md | the docs checks |

**Order:** b, b2, c, d - the suite green after each.

---

## 35.15 listFiles (done 2026-12-29)

#### 35.15 `listFiles(folder)` on every system (D.404 - Q.256 A)

**Settings:** none. Every system-dependent line gets its `[OS]` note (CLAUDE.md Rule 0b).

| Step | What | Tests |
|---|---|---|
| 35.15a | The runtime: `fusion_string* fusion_listFiles(fusion_string folder, int* count, const char* where)` - a plain array, so each compiler wraps it in its own List type; the names sorted (byte order), folders left out; a missing folder a FileError. `[OS]` windows: FindFirstFileW / FindNextFileW, the names UTF-16 -> UTF-8 (as the program's arguments are); linux / macos / other Unix: opendir / readdir, `stat` to tell a file from a folder (d_type isn't on every file system) | a C-level test through a program: files a, b, c and a folder - three names, in order |
| 35.15b | The Python compiler: `listFiles(folder)` -> `List<string>`, can fail (FileError); files/SYNTAX_REFERENCE.md "Files" an example; Builtins.md | the example program; a missing folder captured, and uncaught (its trace) |
| 35.15c | The self-hosted compiler: in the built-ins table, and on list A (tools/selfhost_subset.py, task/selfhost_subset.md) | both compilers on the same program: the same output |
| 35.15d | A module a folder again: the self-hosted driver reads every `.fusion` file in `<folder>/<name>/`, sorted, as one module - as the Python compiler does; parser/ast.fusion back in its own file | a module of two files; the bootstrap (35.2) still the same C |
| 35.15e | Linux: the tests above run under WSL or Docker once one is installed (the user) | the same output on both systems |
