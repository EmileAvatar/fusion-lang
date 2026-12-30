"""C Code Generator for Fusion.

Generates C source code from Fusion AST nodes using the visitor pattern.
Supports MVP features: functions, basic types, expressions, and statements.

Split into focused modules (Task 12.5 - C Codegen Module Split):
- c_types.py: Fusion type -> C type mapping (TypeMapperMixin)
- c_names.py: C keyword name mangling (mangle_function_name)
- c_runtime.py: print()/len()/interpolation builtin lowering (RuntimeLoweringMixin)
This file keeps AST traversal, statement/declaration codegen, and output management.
"""

from dataclasses import fields as dataclass_fields, is_dataclass
from typing import List, Set
import json
import os
from ..parser.ast_nodes import (
    ASTNode, ProgramNode, FunctionDecl, ParameterDecl,
    PrimitiveType, ArrayType, FunctionType, StructType, StructDecl,
    LiteralExpr, IdentifierExpr, BinaryExpr, UnaryExpr, InterpolatedStringExpr,
    CallExpr, LambdaExpr, NamedArgument, ConditionalExpr,
    ArrayLiteralExpr, IndexExpr, MemberExpr,
    ExpressionStmt, VarDeclStmt, AssignmentStmt, IfStmt,
    WhileStmt, ForStmt, ReturnStmt, BreakStmt, ContinueStmt,
    BlockStmt, ListType, MapType, EnumDecl, EnumType, MatchStmt, MatchPattern, TryStmt, ThrowStmt, AssertStmt,
    ErrorDecl, GoWaitStmt, GoStopCheckStmt,
)
from .c_types import TypeMapperMixin
from .c_names import (mangle_function_name, array_length_name, c_member_name, local_needs_renaming,
                      module_variable_c_name)
from .c_runtime import RuntimeLoweringMixin, escape_c_text
from .c_memory import MemoryManagementMixin, RUNTIME_PRELUDE
from .c_equality import EqualityMixin, EQUALITY_OPERATORS
from .c_struct_text import StructTextMixin
from .c_collections import CollectionsMixin
from .c_enums import EnumsMixin
from .c_errors import ErrorsMixin
from .c_ranges import RangesCodeMixin
from .c_go import GoCodegenMixin, plan_atomics, plan_waits, prepare_services
from ..semantic.name_resolver import FLEXIBLE_FIRST_ARG, MUTATING_BUILTINS
from src.utils.deep import all_of, any_of  # a walk that recurses - no C limit (HP.10)



CLASS_RUNTIME = r'''// Classes and interfaces (Task 32.5a): every object starts with its count and its class's
// table - the class's name, its parent, how to free it, and one table of functions per
// interface it implements. A call through an interface looks its function up there.
typedef void (*fusion_fn)(void);
typedef struct { const char* iface; const fusion_fn* fns; } fusion_itable_t;
typedef struct fusion_class_t {
    const char* name;
    const struct fusion_class_t* parent;
    void (*release)(void** p);
    void* (*clone)(void* o);
    int ntables;
    const fusion_itable_t* tables;
    void* (*shallow)(void* o);      /* copy(x) shallow (70.1) - a class's objects only */
} fusion_class_t;
typedef struct { int fusion_count; const fusion_class_t* fusion_class; } fusion_object;
static inline const fusion_fn* fusion_table_of(const void* o, const char* iface) {
    if (!o) return NULL;
    for (const fusion_class_t* c = ((const fusion_object*)o)->fusion_class; c; c = c->parent)
        for (int i = 0; i < c->ntables; i++)
            if (c->tables[i].iface == iface) return c->tables[i].fns;
    return NULL;
}
static inline int fusion_is_class(const void* o, const fusion_class_t* cls) {
    if (!o) return 0;
    for (const fusion_class_t* c = ((const fusion_object*)o)->fusion_class; c; c = c->parent)
        if (c == cls) return 1;
    return 0;
}
// A copy of any object - its own class makes it (Task 32.5b)
static inline void* fusion_clone_object(void* o) {
    return o ? ((fusion_object*)o)->fusion_class->clone(o) : NULL;
}
// A shallow copy of any object - its own class makes it (Task 70.1)
static inline void* fusion_shallow_object(void* o) {
    return o ? ((fusion_object*)o)->fusion_class->shallow(o) : NULL;
}
// typeOf(x) on an object (Task 32.7): its chain, top type first - Person.Employee.Manager
static inline fusion_string fusion_type_of(const void* o) {
    if (!o) return FUSION_STR("null");
    const fusion_class_t* chain[64]; int n = 0, len = 0;
    for (const fusion_class_t* c = ((const fusion_object*)o)->fusion_class; c && n < 64; c = c->parent) {
        chain[n++] = c; len += (int)strlen(c->name) + 1;
    }
    char* text = (char*)fusion_alloc((size_t)len);
    int at = 0;
    for (int i = n - 1; i >= 0; i--) {
        int k = (int)strlen(chain[i]->name);
        memcpy(text + at, chain[i]->name, (size_t)k); at += k;
        text[at++] = i ? '.' : '\0';
    }
    return (fusion_string){.data = text, .len = len - 1, .chars = len - 1, .owned = 1};
}
static inline const char* fusion_class_name(const void* o) {
    return o ? ((const fusion_object*)o)->fusion_class->name : "null";
}
static inline fusion_string fusion_class_text(const void* o) {
    const char* n = fusion_class_name(o); int len = (int)strlen(n);
    return (fusion_string){.data = (char*)n, .len = len, .chars = len};
}
// A cast that may fail (Task 32.5a): a null stays null; anything else must pass the test
static inline void* fusion_cast(void* o, int ok, const char* where, const char* to) {
    if (o && !ok) fusion_fail(FUSION_KIND_CastError, where, "a %s is not a %s",
                              fusion_class_name(o), to);
    return o;
}
'''


def _counts_passes(loop) -> bool:
    """Whether a `loopCounter` reads this loop's pass count (Task 61.1b, D.235) - the type checker marks it."""
    return bool(getattr(loop, 'counts_passes', False))


class CCodeGenerator(TypeMapperMixin, RuntimeLoweringMixin, MemoryManagementMixin, EqualityMixin,
                     CollectionsMixin, EnumsMixin, ErrorsMixin, StructTextMixin, RangesCodeMixin,
                     GoCodegenMixin):
    """Generates C code from Fusion AST.

    Uses visitor pattern to traverse the AST and generate equivalent C code.
    Supports MVP features: functions, basic types, expressions, statements.

    Type mapping (map_type) comes from TypeMapperMixin (c_types.py); print()/len()/
    interpolation lowering comes from RuntimeLoweringMixin (c_runtime.py). Both are
    mixins rather than standalone functions because they need `self` - map_type()
    recurses via self.map_type(...), and the runtime helpers call self.visit(...).

    Attributes:
        output: List of generated C code lines
        indent_level: Current indentation level
        includes: Set of required C header includes
        generated_functions: List of generated function signatures
    """

    def __init__(self, encoding: str = 'utf-8', max_length=None, safety_mode: str = 'safe',
                 max_call_depth=None, runtime_include=None, wait_at_exit=False, stack_size=8 * 1024 * 1024,
                 overflow_wrap=False):
        """Initialize code generator.

        Args:
            encoding: The project's [strings] encoding - "utf-8" (default) or "ascii",
                which makes a char one byte (Task 18.3.2b)
            max_length: The project's [strings] max_length - None ("max", the default) means
                no limit; a number makes the runtime check every string it builds and stop
                with an error on a longer one (18.3.4b)
            runtime_include: None (default) - the run-time is written into the C file. A
                header name such as "fusion_runtime.h" - the file only #includes it, after
                the settings' #defines (Task 28.1.3; the header: runtime_header_text())
        """
        self.encoding = encoding
        self.runtime_include = runtime_include
        self.wait_at_exit = wait_at_exit      # [build] waitAtExit (default false)
        self.stack_size = stack_size          # [build] stackSize (35.16a) - the run-time's own 8 MB unless set
        self.box_larger_than = 128            # [memory] boxLargerThan (35.16c) - an enum value's data above it boxed
        self.overflow_wrap = overflow_wrap    # [numbers] overflowWrap (Task 32.0)
        self.max_length = max_length
        # [safety] mode = "unsafe": whole-number arithmetic wraps instead of raising an
        # OverflowError (Task 27.2b, user decision 2026-10-17)
        self.safety_mode = safety_mode
        # [safety] max_call_depth: None ("max") - endless recursion is caught by stack use;
        # a number - calls are counted too (Task 27.2c)
        self.max_call_depth = max_call_depth
        self.output: List[str] = []
        self.indent_level: int = 0
        self.includes: Set[str] = set()
        self.generated_functions: List[str] = []

        # Add standard includes
        self.includes.add('<stdio.h>')   # For printf
        self.includes.add('<stdbool.h>') # For bool type
        self.includes.add('<string.h>')  # For string operations
        self.includes.add('<math.h>')    # For math operations (pow, etc.)
        self.includes.add('<stdlib.h>')  # malloc/free for strings (Task 18.3.1)
        self.includes.add('<stdarg.h>')  # run-time error messages (Task 18.3.1)
        self.includes.add('<stdint.h>')  # 32-bit characters (Task 18.3.2b)

        # String ownership state (Task 18.3.1), also reset by generate() - set here too so
        # statement and expression visitors work when called directly (unit tests do)
        self.consumed = set()
        self.stmt_temps = []
        self.cleanup_scopes = []
        self.temp_scopes = []
        self.temp_count = 0

    def generate(self, program: ProgramNode) -> str:
        """Generate C code from program AST.

        Args:
            program: Root AST node

        Returns:
            Complete C source code as string
        """
        # Clear previous state
        self.output.clear()
        self.generated_functions.clear()
        self.function_typedefs = {}      # function types -> typedef names (Task 18.1.3)
        self.lambda_definitions = []     # lifted lambda functions, as C lines (Task 18.1.3)
        self.lambda_count = 0
        self.array_wrappers = {}         # returned-array wrapper structs (Task 18.2.4)
        self.equality_helpers = {}       # struct / array comparison helpers (Task 18.3.5)
        self.text_helpers = {}           # a whole struct as text (Task 32.8)
        self.list_types = {}             # List<T> C types made so far (Task 18.5.1)
        self.list_protos, self.list_bodies, self.list_extras = [], [], set()
        self.list_ext_lines, self.list_ext_done = [], set()       # Lists of your own behind a List (33.3d2)
        self.list_flushes = []                                     # elements to set back after a statement
        self.temp_scopes = []            # per-function temporary declarations (Task 18.2.2)
        self.temp_count = 0
        self.argument_temps = {}         # id(argument expression) -> its temporary's name
        # Strings and cleanup (Task 18.3.1) - see c_memory.py
        self.consumed = set()            # ids of fresh values something has taken over
        self.stmt_temps = []             # per statement: temporaries to free after it
        self.cleanup_scopes = []         # per block: owned variables to free when it ends

        # Function declarations by name - call lowering needs each callee's parameter
        # types, to add hidden array-length arguments (Task 18.1.2)
        self.function_decls = {
            decl.name: decl for decl in program.declarations if isinstance(decl, FunctionDecl)
        }
        # Locals that would break the C get the fu_ prefix (Task 18.4.1)
        self._rename_clashing_locals(program)
        # Two Fusion names must never become the same C name (modules, Task 18.4.2)
        c_names = {}
        for decl in program.declarations:
            if isinstance(decl, (FunctionDecl, StructDecl, EnumDecl, ErrorDecl)):
                c_name = mangle_function_name(decl.name)
                other = c_names.setdefault(c_name, decl.name)
                if other != decl.name:
                    raise NotImplementedError(
                        f"'{other}' and '{decl.name}' would both be '{c_name}' in C - rename one")

        # Enums with data become structs (Task 25.4) - before the struct table below
        self.lower_data_enums(program)
        # Which functions can fail, so their calls are checked (Task 26)
        prepare_services(program)    # service int / long: a block in C (42.52c)
        self.services_atomic = getattr(self, 'service_atomics', True) and plan_atomics(program)   # 42.52e
        plan_waits(program)          # go f(...): where each function waits for its threads (42.52b, D.397)
        self.failing_functions = self.find_failing_functions(program)
        self.fail_targets, self.fail_sites, self.finally_stack = [], [], []

        # Struct declarations by name - default values of struct-typed fields and arrays
        # need them (Task 18.2.3)
        self.struct_decls = {
            decl.name: decl for decl in program.declarations if isinstance(decl, StructDecl)
        }

        # Inheritance (Task 32.7): a child object is used where its parent is expected - its
        # struct starts with the parent's fields, and the checker has already made sure
        if any(getattr(d, 'class_parent', None) for d in self.struct_decls.values()):
            self.emit('#pragma GCC diagnostic ignored "-Wincompatible-pointer-types"')
        # Generate includes, then the runtime every program shares (Task 18.3.1) - or only
        # the settings and an #include of the shared run-time header (Task 28.1.3)
        if getattr(self, 'runtime_include', None):
            self._generate_settings_defines()
            self.emit(f'#include "{self.runtime_include}"')
        else:
            self._generate_includes()
            self._generate_settings_defines()
            self.output.extend(RUNTIME_PRELUDE.splitlines())
        self.emit()

        # Enums (Task 25) - plain ints with name helpers, before anything that holds one
        self.output.extend(self.enum_section_lines(
            [d for d in program.declarations if isinstance(d, EnumDecl)]))
        # A program extending Encoding (71.3): every Encoding given to a string helper is checked to be Fusion's own
        self.encoding_extended = any(isinstance(d, EnumDecl) and d.name == 'Encoding' and getattr(d, 'children', None)
                                     for d in program.declarations) or getattr(program, 'uses_utf32', False)   # reserved (71.1d)

        # Lists' types and prototypes go here, before the structs (they may hold each
        # other) - inserted at the end, once every list type is known (Task 18.5.1)
        collection_types_index = len(self.output)

        # Struct typedefs come first (Task 18.2.1) - function types, forward declarations
        # and function bodies may all use them
        self._generate_struct_definitions(program)
        self.output.extend(self.error_type_section_lines(program))   # Task 26.9
        typedef_index = len(self.output)

        # Module-level variables (Task 44.1): statics, zero-filled; main sets them first
        self.module_variables = [d for d in program.declarations if isinstance(d, VarDeclStmt)]
        self.global_names = {d.name: module_variable_c_name(d.name) for d in self.module_variables}
        if self.module_variables:
            self.emit('// Module variables (Task 44.1) - set at the start of main')
            for decl in self.module_variables:
                c_name = self.global_names[decl.name]
                if isinstance(decl.var_type, ArrayType):
                    size = decl.var_type.size
                    self.emit(f'static {self.map_type(decl.var_type.element_type)} {c_name}[{size}];')
                else:
                    self.emit(f'static {self.map_type(decl.var_type)} {c_name};')
            self.emit()

        # Generate forward declarations
        self._generate_forward_declarations(program)
        self._generate_class_tables(program)
        lambda_index = len(self.output)

        # Generate all functions
        # Ensure main() is generated last (C convention)
        main_func = None
        other_funcs = []

        for decl in program.declarations:
            if isinstance(decl, FunctionDecl):
                if decl.name == 'main':
                    main_func = decl
                else:
                    other_funcs.append(decl)

        # Generate non-main functions first
        for func in other_funcs:
            self.visit(func)

        # Generate main function last
        if main_func:
            self.visit(main_func)

        # Function types and lambdas are only discovered while generating the code above,
        # but C needs them declared first: lifted lambdas go after the forward declarations
        # (they may call any function), and typedefs right after the includes. Insert the
        # later position first so the earlier index stays valid
        if self.lambda_definitions or getattr(self, 'boxed_enums', None) or getattr(self, 'collect_helpers', None) \
                or self.list_types:
            self.output[lambda_index:lambda_index] = self.list_class_lines() + self.list_ext_lines \
                + self.lambda_definitions \
                + self.box_equality_lines() + self.collect_helper_lines()
        # List function bodies (Task 18.5.1) go last of everything inserted here - they
        # call struct, equality and wrapper helpers
        self.output[typedef_index:typedef_index] = self.collection_body_lines()
        # Equality helpers (Task 18.3.5) - inserted first, so they end up after the
        # typedefs and wrappers inserted at the same position below
        self.output[typedef_index:typedef_index] = self.equality_helper_lines()
        self.output[typedef_index:typedef_index] = self.grid_helper_lines()
        self.output[typedef_index:typedef_index] = self.text_helper_lines()
        typedef_lines = self.function_typedef_lines()
        if typedef_lines:
            self.output[typedef_index:typedef_index] = (
                ['// Function types'] + typedef_lines + ['']
            )
        # Wrappers for returned arrays (Task 18.2.4) - after the structs they may hold
        wrapper_lines = self.array_wrapper_lines()
        if wrapper_lines:
            self.output[typedef_index:typedef_index] = (
                ['// Returned arrays'] + wrapper_lines + ['']
            )
        # List types and prototypes (Task 18.5.1) - before the structs; inserted last since
        # this position is earlier than every one above
        self.output[collection_types_index:collection_types_index] = self.collection_section_lines()

        # Return complete C code
        return '\n'.join(self.output)

    # Statements whose temporaries are freed when they finish (Task 18.3.1)
    _STATEMENTS = (ExpressionStmt, VarDeclStmt, AssignmentStmt, ReturnStmt, IfStmt,
                   WhileStmt, ForStmt, MatchStmt, TryStmt, ThrowStmt, AssertStmt, GoWaitStmt,
                   GoStopCheckStmt)

    def visit(self, node: ASTNode) -> str:
        """Visit an AST node and generate C code.

        Args:
            node: AST node to visit

        Returns:
            Generated C code for this node
        """
        if getattr(node, 'as_array_collection', None) is not None and not getattr(node, 'wrapping_list', False):
            return self.array_collection_code(node)    # int[3] as a Collection<int> (45.10)
        if getattr(node, 'as_list', None) is not None and not getattr(node, 'wrapping_list', False):
            return self.list_ext_code(node)          # List<int> xs = Ring() (33.3d2)
        if isinstance(node, (WhileStmt, ForStmt)) and not getattr(node, 'label_open', False) \
                and (getattr(node, 'label', None) or getattr(node, 'has_checks', False) or _counts_passes(node)
                     or self._iteration_limit(node)):
            return self._labelled_loop(node)               # `outer: for ...` (56.3), checks / loop.count (56.4)
        method_name = f'visit_{type(node).__name__}'
        visitor = getattr(self, method_name, self.generic_visit)
        if isinstance(node, self._STATEMENTS) and hasattr(self, 'stmt_temps'):
            # With a string length limit, the runtime names the statement in its errors
            if getattr(self, 'max_length', None) is not None and self.cleanup_scopes:
                self.emit_line(f'fusion_at = {self._where(node)}')
            self.begin_statement()
            site = self.open_fail_site(node) if hasattr(self, 'fail_sites') else None
            locked = self.service_lock_start(node, site)      # a statement on a service: one step (42.52c)
            run = self.service_run_start(node)                # service(x).run - the whole block (42.52d)
            try:
                if getattr(self, 'services_atomic', False) and getattr(node, 'service_atomic', None) in ('store', 'cas'):
                    result = self.atomic_assignment(node)     # an atomic service int (42.52e)
                else:
                    result = visitor(node)
                if locked:
                    self.service_lock_end(node)
                if run:
                    self.locked_services = self.locked_services - {node.service_run}
                if getattr(self, 'list_flushes', None):   # xs[i] = v on a List of your own: set back now (33.3d2)
                    for flush in dict.fromkeys(self.list_flushes):
                        self.emit_line(flush)
                    self.list_flushes.clear()
                return result
            finally:
                self.end_statement()
                if site is not None:
                    self.close_fail_site(site)   # Task 26
        code = visitor(node)
        if isinstance(node, (BinaryExpr, InterpolatedStringExpr)) and hasattr(self, 'fail_sites') \
                and self._makes_limited_string(node):
            # Over [strings] max_length (26.4): the new string is freed as the error goes on
            code = self.checked_code(code, 'fusion_string', 'fusion_str_free(&fusion_r);')
        limit = getattr(node, 'string_limit', None)
        if limit == 'reset':                            # a string with its own limit starts with none (71.1b, D.292)
            code = f'fusion_unlimited_str({code})'
        elif limit is not None:                         # name = value - checked against name.maxLength (D.288)
            free = 'fusion_str_free(&fusion_r);' if hasattr(self, 'is_fresh') and self.is_fresh(node) else ''
            held = self.visit(limit)
            code = self.checked_code(f'fusion_limited_str({code}, ({held}).maxSize, ({held}).encoding, '
                                     f'({held}).unit, {self._where(node)})', 'fusion_string', free)
        check = getattr(node, 'fixed_check', None)
        if check is not None:                           # stored where fixed(n) is written (47.5, D.202)
            kind, limit, collection = check
            # a value made just here (s + t, [1, 2, 3]) that doesn't fit is freed as the error goes on
            fresh = self.is_fresh(node) if hasattr(self, 'is_fresh') else False
            if kind == 'string':
                free = 'fusion_str_free(&fusion_r);' if fresh else ''
                code = self.checked_code(f'fusion_fixed_str({code}, {limit}, {self._where(node)})', 'fusion_string', free)
            else:
                c = self.map_type(collection)
                free = ' '.join(self.free_lines(collection, 'fusion_r')) if fresh else ''
                code = self.checked_code(f'{c}_limit({code}, {limit}, {self._where(node)})', c, free)
        return code

    def generic_visit(self, node: ASTNode) -> str:
        """Handle unknown node types."""
        raise NotImplementedError(f"No visitor for {type(node).__name__}")

    def emit(self, code: str = '') -> None:
        """Emit a line of C code with proper indentation.

        Args:
            code: Code to emit (without indentation)
        """
        if code:
            indent = '    ' * self.indent_level
            self.output.append(f'{indent}{code}')
        else:
            self.output.append('')  # Blank line

    def emit_line(self, code: str) -> None:
        """Emit a line of C code with semicolon.

        Args:
            code: Code to emit (semicolon added automatically)
        """
        self.emit(f'{code};')

    def indent(self) -> None:
        """Increase indentation level."""
        self.indent_level += 1

    def dedent(self) -> None:
        """Decrease indentation level."""
        if self.indent_level > 0:
            self.indent_level -= 1

    def emit_block_start(self) -> None:
        """Emit opening brace and increase indentation."""
        self.emit('{')
        self.indent()

    def emit_block_end(self) -> None:
        """Emit closing brace and decrease indentation."""
        self.dedent()
        self.emit('}')

    def _generate_settings_defines(self) -> None:
        """The project settings the run-time reads, as #defines before it."""
        if getattr(self, 'encoding', 'utf-8') == 'ascii':
            self.emit('#define FUSION_ASCII 1  // [strings] encoding = "ascii" (Task 18.3.2b)')
        if getattr(self, 'max_length', None) is not None:
            self.emit(f'#define FUSION_MAX_LENGTH {self.max_length}  // [strings] maxLength (18.3.4b)')
        if getattr(self, 'size_unit', 'characters') == 'bytes':
            self.emit('#define FUSION_SIZE_BYTES 1  // [strings] sizeUnit = "bytes" (71.1d, D.312)')
        if getattr(self, 'wait_at_exit', False):
            self.emit('#define FUSION_WAIT_AT_EXIT 1  // [build] waitAtExit = true')
        if getattr(self, 'stack_size', 8 * 1024 * 1024) != 8 * 1024 * 1024:
            self.emit(f'#define FUSION_STACK_SIZE {self.stack_size}  // [build] stackSize (35.16a)')
        if getattr(self, 'max_trace_lines', 64) != 64:
            self.emit(f'#define FUSION_TRACE_CAP {self.max_trace_lines}  // [errors] maxTraceLines (0 = max, 70.0)')

    def _generate_includes(self) -> None:
        """Generate #include directives."""
        for include in sorted(self.includes):
            self.emit(f'#include {include}')
        self.emit()  # Blank line

    # Zero value per primitive type, for struct fields with no default (Task 18.2.1). An
    # empty string rather than NULL, so printing a never-set string field is safe
    _ZERO_VALUES = {
        'int': '0', 'float': '0.0f', 'double': '0.0', 'bool': 'false', 'char': "'\\0'",
        'string': 'FUSION_STR("")', 'byte': '0', 'bytes': 'FUSION_STR("")',
        'short': '0', 'long': '0',      # 47.1
        'int128': '0', 'int256': '0',   # 47.7
        'decimal': '((fusion_decimal){0, 0})',   # 47.8
        'money': '((fusion_money){0})',          # 47.2
    }

    # Arrays up to this size whose default isn't all-zero get their defaults spelled out in
    # the initializer; bigger ones are filled in a loop (Task 18.2.3)
    _INLINE_DEFAULTS_LIMIT = 64

    def _generate_struct_definitions(self, program: ProgramNode) -> None:
        """Emit one C typedef per struct (Task 18.2.1):

            typedef struct Point {
                int x;
                int y;
            } Point;

        A string field is a `char*` - it holds a string value exactly like a string variable
        does. Strings can't change at run time yet, so copying the pointer behaves the same
        as copying the text; Task 18.3 gives string fields their own growable buffers.

        An array field is a C array inside the struct (`int scores[3];`), so copying the
        struct copies the array too. C needs a struct defined before another struct can hold
        it, so structs are emitted in dependency order rather than source order (Task
        18.2.3) - semantic analysis has already rejected cycles.
        """
        structs = [d for d in program.declarations if isinstance(d, StructDecl)]
        if not structs:
            return
        by_name = {s.name: s for s in structs}
        ordered, seen = [], set()

        def add(struct):
            if struct.name in seen:
                return
            seen.add(struct.name)
            for field in struct.fields:
                inner = field.field_type
                if isinstance(inner, ArrayType):
                    inner = inner.element_type
                if isinstance(inner, StructType) and inner.name in by_name \
                        and not by_name[inner.name].is_class:      # an object: a pointer
                    add(by_name[inner.name])
            ordered.append(struct)

        for struct in structs:
            add(struct)

        if any(s.is_class for s in ordered):
            self.output.extend(CLASS_RUNTIME.rstrip('\n').split('\n'))
            for struct in ordered:
                if struct.is_interface:          # an interface's identity: an address
                    c_name = self._mangle_function_name(struct.name)
                    self.emit(f'static const char fusion_iface_{c_name}[] = "{struct.name}";')
        self.emit('// Structs')
        for struct in ordered:          # classes point at each other (Task 32.10b)
            if struct.is_class:
                c_name = self._mangle_function_name(struct.name)
                # an interface's value is any object - a void* in C (Task 32.5a)
                self.emit(f'typedef void {c_name};' if struct.is_interface
                          else f'typedef struct {c_name} {c_name};')
        for struct in ordered:
            if struct.is_interface:
                continue
            c_name = self._mangle_function_name(struct.name)
            self.emit(f'typedef struct {c_name} {{')
            self.indent()
            if struct.is_class:
                self.emit_line('int fusion_count')   # how many places hold the object
                self.emit_line('const fusion_class_t* fusion_class')   # its class (32.5a)
            tags = getattr(struct, 'field_tags', None)    # an enum with data: the tag, then a union (35.16b)
            fields = struct.fields[:1] if tags else struct.fields
            for field in fields:
                self._emit_field(field)
            if tags:
                self.emit('union {')
                self.indent()
                for tag in dict.fromkeys(tags.values()):
                    self.emit('struct {')
                    self.indent()
                    for field in struct.fields[1:]:
                        if tags[field.name] == tag:
                            self._emit_field(field)
                    self.dedent()
                    self.emit('};')
                self.dedent()
                self.emit('};')
            self.dedent()
            self.emit(f'}} {c_name};')
        self.emit()

        # Copy/free helpers for structs holding strings (Task 18.3.1); an enum holding
        # itself (Task 25.5) has box helpers around them
        self.output.extend(self.box_prototype_lines())
        helpers = self.struct_helper_lines(ordered)
        if helpers:
            self.output.extend(['// Struct copy and cleanup'] + helpers + self.box_body_lines() + [''])

    def _emit_field(self, field) -> None:
        name = self._field_name(field.name)
        if isinstance(field.field_type, ArrayType):
            element = self.map_type(field.field_type.element_type)
            self.emit_line(f'{element} {name}[{field.field_type.size}]')
        else:
            self.emit_line(f'{self.map_type(field.field_type)} {name}')

    def _field_name(self, name: str) -> str:
        return c_member_name(name)   # fields: only C keywords change (Task 18.4.1)

    def _struct_initializer(self, struct: StructDecl, values) -> str:
        """C99 compound literal building a struct: `(Point){3, 4}` (Task 18.2.1).

        Args:
            struct: The struct being built
            values: One AST expression per field, in field order - or None for a field with
                no value given (it gets its default, or else zero)
        """
        tags = getattr(struct, 'field_tags', None)
        if tags is not None:
            return self._enum_struct_initializer(struct, values)
        parts = []
        for field, value in zip(struct.fields, values):
            if value is None:
                value = field.default_value
            if value is None:
                parts.append(self._default_value_code(field.field_type))
            elif id(value) in getattr(self, 'argument_temps', {}):
                parts.append(self.argument_temps[id(value)])  # already owned (see below)
            else:
                # The struct owns its fields: strings are copied in (Task 18.3.1)
                parts.append(self.owned_value(value, field.field_type))
        return f'({self._mangle_function_name(struct.name)}){{{", ".join(parts)}}}'

    def _enum_struct_initializer(self, struct: StructDecl, values) -> str:
        """An enum with data's value (35.16b): its tag, and only the fields of the value it is - by name, as
        the others share their place in the union: `(fu_Token){.tag = 0, .Number__value = 42}`."""
        tag = values[0] if values and values[0] is not None else struct.fields[0].default_value
        number = getattr(tag, 'value', None)
        parts = [f'.tag = {self.visit(tag)}']
        for field, value in zip(struct.fields[1:], values[1:]):
            if struct.field_tags[field.name] != number:
                continue
            if value is None:
                value = field.default_value
            if value is None:
                code = self._default_value_code(field.field_type)
            elif id(value) in getattr(self, 'argument_temps', {}):
                code = self.argument_temps[id(value)]
            else:
                code = self.owned_value(value, field.field_type)
            parts.append(f'.{self._field_name(field.name)} = {code}')
        return f'({self._mangle_function_name(struct.name)}){{{", ".join(parts)}}}'

    # ========================================================================
    # Default values (Task 18.2.3)
    # ========================================================================

    def _struct_decl(self, type_node: StructType) -> StructDecl:
        return type_node.declaration or getattr(self, 'struct_decls', {})[type_node.name]

    def _is_zero_safe(self, type_node) -> bool:
        """True if C's all-zero value is also the Fusion default for this type. Not for a
        string (zero would be a NULL pointer - Fusion's default is ""), or a struct with a
        field default or a string anywhere inside it."""
        if isinstance(type_node, (ListType, MapType)):
            return False  # a list / map is made when declared - never null (Task 32.10a)
        if self.is_class_type(type_node):
            return True   # an object variable starts as null (Task 32.10b)
        if isinstance(type_node, PrimitiveType):
            return type_node.name not in ('string', 'bytes')
        if isinstance(type_node, EnumType):
            return self.enum_default_value(type_node) == 0   # the first value (Task 25.2)
        if type(type_node).__name__ == 'BoxType':
            return True   # NULL: not in use (Task 25.5)
        if isinstance(type_node, ArrayType):
            return self._is_zero_safe(type_node.element_type)
        if isinstance(type_node, StructType):
            return all_of(f.default_value is None and self._is_zero_safe(f.field_type)
                       for f in self._struct_decl(type_node).fields)
        return True

    def _zero_initializer(self, type_node) -> str:
        """An all-zero C initializer with one level of braces per level of nesting -
        `{0}` for int[3], `{{0}}` for Point[3]. C zero-fills the rest either way, but a bare
        `{0}` for nested data draws GCC's -Wmissing-braces warning."""
        if isinstance(type_node, ArrayType):
            return '{' + self._zero_initializer(type_node.element_type) + '}'
        if isinstance(type_node, StructType) and not self.is_class_type(type_node):
            return '{' + self._zero_initializer(self._struct_decl(type_node).fields[0].field_type) + '}'
        return '0'      # a number - or an object: null (Task 32.10b)

    def _default_value_code(self, type_node) -> str:
        """C initializer for a value nobody gave: zero for numbers, false, '\\0', "" for a
        string, a struct's own field defaults, and an array of default elements."""
        if isinstance(type_node, PrimitiveType):
            return self._ZERO_VALUES.get(type_node.name, '0')
        if isinstance(type_node, EnumType):
            return self.enum_number(self.enum_default_value(type_node))   # its first value
        if type(type_node).__name__ == 'BoxType':
            return 'NULL'   # an enum holding itself, not in use (Task 25.5)
        if type(type_node).__name__ == 'ErrorType':
            return '((fusion_error){0})'   # no error (Task 26)
        if self.is_class_type(type_node):
            return 'NULL'   # no object yet (Task 32.10b)
        if isinstance(type_node, StructType):
            struct = self._struct_decl(type_node)
            return self._struct_initializer(struct, [None] * len(struct.fields))
        if isinstance(type_node, ArrayType):
            if self._is_zero_safe(type_node.element_type):
                return self._zero_initializer(type_node)
            element = self._default_value_code(type_node.element_type)
            return '{' + ', '.join([element] * type_node.size) + '}'
        if isinstance(type_node, ListType) and getattr(type_node, 'start_size', None):
            # int:[10] g - 10 slots of the default value, length 10 (45.3b, D.141)
            element = self._default_value_code(type_node.element_type)
            return f'{self.map_type(type_node)}_filled({type_node.start_size}, {element})'
        if isinstance(type_node, (ListType, MapType)):
            limit = getattr(type_node, 'fixed_max', None)
            if isinstance(limit, int):                  # fixed(14) List<Person> - its n reserved at once (47.5)
                return f'{self.map_type(type_node)}_limit({self.map_type(type_node)}_new(), {limit}, NULL)'
            return f'{self.map_type(type_node)}_new()'   # an empty list / map (18.5, 32.10a)
        return '0'

    # ========================================================================
    # Argument evaluation order (Task 18.2.2)
    # ========================================================================

    def _reference_argument(self, value: ASTNode) -> str:
        """The address of an argument passed by reference - a method's `this` (Task 32.1):
        a variable, field or element itself; any other value (a call's result) is held in a
        temporary for the call, freed after the statement."""
        if self.goes_through_list(value):
            return f'&{self.list_lvalue(value)}'
        if isinstance(value, (IdentifierExpr, MemberExpr, IndexExpr)) and self._in_place(value):
            return f'&({self.visit(value)})'
        kind = value.inferred_type
        temp = self._declare_temp('self', self.map_type(kind), self._default_value_code(kind))
        if self.is_managed(kind):
            code = self.owned_value(value, kind)
            if getattr(self, 'stmt_temps', None):
                self.stmt_temps[-1].append((temp, kind))
        else:
            code = self.visit(value)
        return f'({temp} = {code}, &{temp})'

    @staticmethod
    def _in_place(value: ASTNode) -> bool:
        """Whether a field or element is stored somewhere (a variable's), not part of a
        call's result - `make().corner` has no address."""
        while isinstance(value, (MemberExpr, IndexExpr)):
            value = value.object if isinstance(value, MemberExpr) else value.array
        return isinstance(value, IdentifierExpr)

    def _argument_code(self, value: ASTNode) -> str:
        """C code for one argument: its temporary, if _evaluate_in_written_order stored it
        in one, otherwise the expression itself."""
        temps = getattr(self, 'argument_temps', {})
        return temps.get(id(value)) or self.visit(value)

    # Fields that aren't sub-expressions evaluated at the call: type information, links back
    # to declarations (a function's own body!), and scopes
    _NOT_EVALUATED = ('location', 'inferred_type', 'scope', 'resolved_arguments',
                      'callee_declaration', 'declaration', 'parameters', 'return_type')

    @classmethod
    def _contains(cls, node, node_type) -> bool:
        """True if an expression contains a node of `node_type` anywhere it is evaluated. A
        lambda's body isn't evaluated when the lambda value is created, so it's skipped."""
        if isinstance(node, node_type):
            return True
        if isinstance(node, list):
            return any_of(cls._contains(item, node_type) for item in node)
        if isinstance(node, LambdaExpr):
            return False
        if is_dataclass(node) and isinstance(node, ASTNode):
            return any_of(cls._contains(getattr(node, f.name), node_type)
                       for f in dataclass_fields(node) if f.name not in cls._NOT_EVALUATED)
        return False

    @classmethod
    def _contains_call(cls, node) -> bool:
        """True if an expression contains a call - a call may have side effects (changing an
        array passed to it, printing), so its timing can matter."""
        return cls._contains(node, CallExpr)

    def _order_matters(self, values) -> bool:
        """Whether evaluating these argument expressions in a different order could change
        the result (Task 18.2.2b). A call can change what another argument reads - an array
        or List item, a length (`xs.pop()` next to `xs.length`), an object's field, a module
        variable - so the order is visible when at least one argument contains a call and
        another one is anything but a literal or a local's name (a call can't change a local)."""
        module = getattr(self, 'global_names', {})

        def fixed(v):
            return isinstance(v, LiteralExpr) or (isinstance(v, IdentifierExpr) and v.name not in module)

        calls = sum([1 for v in values if self._contains_call(v)])
        touched = sum([1 for v in values if not fixed(v)])
        return calls >= 1 and touched >= 2

    def _new_temp(self, c_type: str) -> str:
        """Declare a compiler temporary at the top of the C function being generated."""
        self.temp_count = getattr(self, 'temp_count', 0) + 1
        name = f'fusion_arg_{self.temp_count}'
        self.temp_scopes[-1].append(f'{c_type} {name};')
        return name

    def _evaluate_in_written_order(self, node: CallExpr, slot_types: list,
                                   owning: bool = False) -> list:
        """Every call's arguments are evaluated left to right *as written* (Tasks 18.2.2 and
        18.2.2b), but C evaluates a call's arguments in no guaranteed order - and named ones
        have been moved to their parameter's position. So when the order could change the
        result (see _order_matters), each argument is first stored in a temporary, in the
        written order, using C's comma operator (which does guarantee left-to-right):

            f(b = next(), a = next())  ->  (fusion_arg_1 = next(), fusion_arg_2 = next(),
                                            f(fusion_arg_2, fusion_arg_1))

        Array arguments are left in place: they are passed by reference (nothing to
        evaluate early), and C can't copy an array into a temporary.

        Args:
            node: The call (already type-checked - resolved_arguments is set)
            slot_types: The parameter/field type for each entry of resolved_arguments
            owning: True for a struct constructor - its fields own their values, so a
                temporary holds an owned copy (Task 18.3.1); a function only borrows

        Returns:
            The temporary assignments, in written order (empty if none are needed)
        """
        written = [arg.value if isinstance(arg, NamedArgument) else arg for arg in node.arguments]
        if not getattr(self, 'temp_scopes', None) or not self._order_matters(written):
            return []
        assignments = []
        for value in written:
            index = next(i for i, resolved in enumerate(node.resolved_arguments) if resolved is value)
            if isinstance(slot_types[index], ArrayType):
                continue
            code = self.owned_value(value, slot_types[index]) if owning else self.visit(value)
            name = self._new_temp(self.map_type(slot_types[index]))
            assignments.append(f'{name} = {code}')
            self.argument_temps[id(value)] = name
        return assignments

    def _generate_forward_declarations(self, program: ProgramNode) -> None:
        """Generate forward declarations for all functions.

        Args:
            program: Program AST node
        """
        self.emit('// Forward declarations')
        for decl in program.declarations:
            if isinstance(decl, FunctionDecl):
                return_type = self.return_c_type(decl.return_type)
                # Special case: void main() -> int main() in C
                if decl.name == 'main' and return_type == 'void':
                    return_type = 'int'
                func_name = self._mangle_function_name(decl.name)
                params = self._c_parameter_list(decl.parameters)
                if decl.name == 'main':
                    params = 'int argc, char** argv'   # for --headless (fusion_init)
                self.emit(f'{return_type} {func_name}({params});')
        self.emit()  # Blank line

    def collect_helper(self, list_c: str, collection: str, element) -> str:
        """fusion_collect_X: a List of every item a Collection<X>'s iterator() gives (32.4)."""
        helpers = self.__dict__.setdefault('collect_helpers', {})
        name = f'fusion_collect_{list_c}'
        if name not in helpers:
            iterator = collection.replace('Collection<', 'Iterator<', 1)
            c, i = self._mangle_function_name(collection), self._mangle_function_name(iterator)
            helpers[name] = [
                f'static {list_c} {name}(void* c) {{',
                f'    {list_c} l = {list_c}_new();',
                f'    void* it = c ? {c}__iterator(c) : NULL;',
                f'    while (it && {i}__hasNext(it)) {list_c}_add(l, {i}__next(it));',
                f'    fusion_release_{i}(&it);',
                '    return l;',
                '}']
        return name

    def jagg_columns_helper(self, list_c: str, row_type) -> str:
        """fusion_jagg_columns_X (45.15, D.163): a jagged array's columns, each a new array holding
        that slot of every row long enough for it - a row too short is skipped."""
        helpers = self.__dict__.setdefault('collect_helpers', {})
        name = f'fusion_jagg_columns_{list_c}'
        if name not in helpers:
            row_c = self.map_type(row_type)
            element = row_type.element_type
            slot = 'j->data[r]->data[c]'
            value = self.copy_code(element, slot) if self.is_managed(element) else slot
            helpers[name] = [
                f'static {list_c} {name}({list_c} j) {{',
                f'    {list_c} out = {list_c}_new();',
                '    int most = 0;',
                '    for (int r = 0; r < j->len; r++) if (j->data[r]->len > most) most = j->data[r]->len;',
                '    for (int c = 0; c < most; c++) {',
                f'        {row_c} column = {row_c}_new();',
                f'        for (int r = 0; r < j->len; r++) if (c < j->data[r]->len) {row_c}_add(column, {value});',
                f'        {list_c}_add(out, column);',
                '    }',
                '    return out;',
                '}']
        return name

    def collect_helper_lines(self) -> list:
        return [line for lines in getattr(self, 'collect_helpers', {}).values() for line in lines]

    def _c_arguments(self, parameters) -> str:
        """The C names a call passes on for these parameters (a wrapper's call - 32.5a)."""
        names = []
        for p in parameters:
            names.append(p.name)
            names += self.hidden_size_names(p)
        return ', '.join(names)

    @staticmethod
    def hidden_size_names(p) -> list:
        """The hidden C parameters after an array parameter: `int[]` its length; `int[][]` each of
        its sizes, by the names its type holds (45.12c)."""
        kind = p.param_type
        if not isinstance(kind, ArrayType) or kind.size is not None:
            return []
        if kind.dims:
            return list(kind.dims)
        return [array_length_name(p.name)]

    def _generate_class_tables(self, program: ProgramNode) -> None:
        """Each class's table (Task 32.5a): its name, how to free it, and per interface it
        implements the functions that answer it - each through a small wrapper taking the
        interface's value, in the interface's order."""
        classes = [d for d in program.declarations if isinstance(d, StructDecl) and d.is_class
                   and not d.is_interface]
        if not classes:
            return
        self.emit('// Class tables (Task 32.5a)')
        for decl in classes:
            c = self._mangle_function_name(decl.name)
            tables = []
            every = list(getattr(decl, 'interface_impls', {}).items()) + \
                list(getattr(decl, 'virtual_impls', {}).items())         # 32.7
            for iface_name, answers in every:
                i = self._mangle_function_name(iface_name)
                iface = next(d for d in program.declarations
                             if isinstance(d, StructDecl) and d.name == iface_name)
                order = {m.method_name: n for n, m in enumerate(iface.methods)}
                wrappers = ['NULL'] * len(iface.methods)
                for method, answer in answers:
                    if answer is None:
                        wrappers[order[method.method_name]] = 'NULL'     # abstract here (32.7)
                        continue
                    wrapper = f'fusion_wrap_{c}__{i}__{method.method_name}'
                    params = self._c_parameter_list(
                        [ParameterDecl(location=method.location, name='this', default_value=None,
                                       param_type=StructType(location=method.location, name=iface_name))]
                        + list(answer.parameters[1:]))
                    result = self.return_c_type(answer.return_type)
                    call = f'{self._mangle_function_name(answer.name)}({self._c_arguments(answer.parameters)})'
                    body = f'{call};' if result == 'void' else f'return {call};'
                    self.emit(f'static {result} {wrapper}({params}) {{ {body} }}')
                    wrappers[order[method.method_name]] = f'(fusion_fn){wrapper}'
                if wrappers:
                    self.emit(f'static const fusion_fn fusion_fns_{c}__{i}[] = {{ {", ".join(wrappers)} }};')
                tables.append(f'{{ fusion_iface_{i}, {f"fusion_fns_{c}__{i}" if wrappers else "NULL"} }}')
            if tables:
                self.emit(f'static const fusion_itable_t fusion_tables_{c}[] = {{ {", ".join(tables)} }};')
            name = decl.name.replace('\\', '\\\\').replace('"', '\\"')
            self.emit_clone_function(decl)
            self.emit(f'static void* fusion_clone_any_{c}(void* o) {{ return fusion_clone_{c}(({c}*)o); }}')
            self.emit_shallow_function(decl)
            self.emit(f'static void* fusion_shallow_any_{c}(void* o) {{ return fusion_shallow_{c}(({c}*)o); }}')
            parent = f'&fusion_class_{self._mangle_function_name(decl.class_parent)}' \
                if decl.class_parent else 'NULL'                  # 32.7
            self.emit(f'static const fusion_class_t fusion_class_{c} = {{ "{name}", {parent}, '
                      f'fusion_release_any_{c}, fusion_clone_any_{c}, {len(tables)}, '
                      f'{f"fusion_tables_{c}" if tables else "NULL"}, fusion_shallow_any_{c} }};')
        if self.has_to_string():
            # An object as text (32.5b): its toString(), or its class name; null - "null"
            self.emit('static fusion_string fusion_object_text(const void* o) {')
            self.emit('    if (!o) return FUSION_STR("null");')
            self.emit('    const fusion_fn* t = fusion_table_of(o, fusion_iface_fu_ToString);')
            self.emit('    if (t) return ((fusion_string (*)(void*))t[0])((void*)o);')
            self.emit('    return fusion_class_text(o);')
            self.emit('}')
        self.emit()

    def has_to_string(self) -> bool:
        """A class of the program implements ToString (Task 32.5b)."""
        return getattr(self.struct_decls.get('ToString'), 'is_interface', False)

    def _interface_dispatch(self, node) -> None:
        """`Shape.area(Shape this)` - no code of its own (Task 32.5a): it finds the object's
        function in the object's class table and calls it."""
        i = self._mangle_function_name(node.interface_of)
        decl = self.struct_decls.get(node.interface_of)
        index = next(n for n, m in enumerate(decl.methods) if m.method_name == node.method_name)
        result = self.return_c_type(node.return_type)
        name = self._mangle_function_name(node.name)
        params = self._c_parameter_list(node.parameters)
        self.emit(f'{result} {name}({params}) {{')
        call = (f'(({result} (*)({params}))fusion_table_of(this, fusion_iface_{i})[{index}])'
                f'({self._c_arguments(node.parameters)})')
        self.emit(f'    {call};' if result == 'void' else f'    return {call};')
        self.emit('}')
        self.emit()

    def visit_CastExpr(self, node) -> str:
        """`(Shape)aCircle` (Task 32.5a): no check when it always holds; else a CastError while
        the program runs when the object isn't one (a null stays null)."""
        target = self.map_type(node.target)
        code = self.visit(node.operand)
        if not getattr(node, 'checked', False):
            return f'(({target})({code}))'
        test = self._is_test('fusion_c', node.target)
        name = node.target.name.replace('"', '')
        cast = (f'__extension__ ({{ void* fusion_c = (void*)({code}); '
                f'fusion_cast(fusion_c, {test}, {self._where(node)}, "{name}"); }})')
        return self.checked_code(f'(({target}){cast})', target)

    def _is_test(self, code: str, target) -> str:
        decl = target.declaration or self.struct_decls.get(target.name)
        c = self._mangle_function_name(decl.name)
        if decl.is_interface:
            return f'(fusion_table_of({code}, fusion_iface_{c}) != NULL)'
        return f'fusion_is_class({code}, &fusion_class_{c})'

    def visit_IsTypeExpr(self, node) -> str:
        """`x is Circle`, `x is not Shape` (Task 32.5a) - a null is no type: false."""
        test = self._is_test(f'(void*)({self.visit(node.operand)})', node.target)
        return f'(!{test})' if node.negated else test

    def _c_parameter_list(self, parameters) -> str:
        """Build a C parameter list - shared by forward declarations and definitions.

        Array parameters (Task 18.1.2): `int[5] values` stays a C array parameter, `int
        values[5]` (its length is a compile-time constant); `int[] values` accepts any size,
        so it becomes `int* values` plus a hidden length parameter (see array_length_name).

        Args:
            parameters: List of ParameterDecl nodes

        Returns:
            The C parameter list text, or 'void' if there are no parameters
        """
        if not parameters:
            return 'void'
        c_params = []
        for p in parameters:
            if isinstance(p.param_type, ArrayType):
                elem = self.map_type(p.param_type.element_type)
                if p.param_type.size is None:
                    c_params.append(f'{elem}* {p.name}')
                    c_params += [f'int {name}' for name in self.hidden_size_names(p)]
                else:
                    c_params.append(f'{elem} {p.name}[{p.param_type.size}]')
            elif getattr(p, 'by_ref', False):
                c_params.append(f'{self.map_type(p.param_type)}* {p.name}')   # `this` (32.1)
            else:
                c_params.append(f'{self.map_type(p.param_type)} {p.name}')
        return ', '.join(c_params)

    @staticmethod
    def _rename_clashing_locals(program: ProgramNode) -> None:
        """Rename, in the AST, each function's locals and parameters whose names would
        break the generated C (`auto`, `printf`, `fusion_x`) to `fu_` + the name (Task
        18.4.1). Runs after semantic analysis, so error messages keep the Fusion names."""
        skip = ('location', 'inferred_type', 'scope', 'declaration', 'callee_declaration',
                'resolved_arguments')

        def declared(node, names):
            if isinstance(node, list):
                for item in node:
                    declared(item, names)
                return
            if not is_dataclass(node) or isinstance(node, type):
                return   # (also StringExprPart - {name} inside a string)
            if isinstance(node, (VarDeclStmt, ParameterDecl)) and local_needs_renaming(node.name):
                names.add(node.name)
            if isinstance(node, VarDeclStmt) and node.error_name and local_needs_renaming(node.error_name):
                names.add(node.error_name)
            if type(node).__name__ == 'CatchClause' and node.name and local_needs_renaming(node.name):
                names.add(node.name)
            if isinstance(node, ForStmt) and local_needs_renaming(node.variable):
                names.add(node.variable)
            if isinstance(node, MatchPattern):          # case Number(n) (Task 25.4)
                names.update(b for b in node.bindings if local_needs_renaming(b))
            for f in dataclass_fields(node):
                if f.name not in skip:
                    declared(getattr(node, f.name), names)

        def rename(node, names):
            if isinstance(node, list):
                for item in node:
                    rename(item, names)
                return
            if not is_dataclass(node) or isinstance(node, type):
                return   # (also StringExprPart - {name} inside a string)
            if isinstance(node, (VarDeclStmt, ParameterDecl, IdentifierExpr)) and node.name in names:
                node.name = f'fu_{node.name}'
            if isinstance(node, VarDeclStmt) and node.error_name in names:
                node.error_name = f'fu_{node.error_name}'
            if type(node).__name__ == 'CatchClause' and node.name in names:
                node.name = f'fu_{node.name}'
            if isinstance(node, ForStmt) and node.variable in names:
                node.variable = f'fu_{node.variable}'
            if isinstance(node, MatchPattern):
                node.bindings = [f'fu_{b}' if b in names else b for b in node.bindings]
            for f in dataclass_fields(node):
                if f.name not in skip:
                    rename(getattr(node, f.name), names)

        for decl in program.declarations:
            if isinstance(decl, FunctionDecl):
                names = set()
                declared(decl, names)
                if names:
                    rename(decl.parameters, names)
                    rename(decl.body, names)

    def _mangle_function_name(self, name: str) -> str:
        """Mangle function names that conflict with C keywords.

        See c_names.py (Task 12.5).

        Args:
            name: Fusion function name

        Returns:
            C-safe function name
        """
        return mangle_function_name(name)

    # ========================================================================
    # Expression Visitors
    # ========================================================================

    def visit_LiteralExpr(self, node: LiteralExpr) -> str:
        """Generate C code for literal expression.

        Args:
            node: Literal expression node

        Returns:
            C literal representation
        """
        type_hint = node.type_hint
        if getattr(node, 'decimal_literal', None) is not None:
            return self.decimal_literal_code(*node.decimal_literal)     # 1.50 as a decimal (47.8)
        if getattr(node, 'money_literal', None) is not None:
            return f'fusion_money_of({node.money_literal[0]}LL, {node.money_literal[1]})'   # 123.45 as money (47.2)

        if type_hint == 'int':
            if node.value == -2147483648:
                return '(-2147483647 - 1)'
            if not -9223372036854775808 <= node.value <= 9223372036854775807:
                # an int128 / int256 literal (47.7): C has none - a C23 `wb` literal (wide enough), made the type
                kind = 'fusion_int128' if -(1 << 127) <= node.value < (1 << 127) else 'fusion_int256'
                return f'(({kind})({"-" if node.value < 0 else ""}{abs(node.value)}wb))'
            if not -2147483648 <= node.value <= 2147483647:     # a long literal (47.1)
                if node.value == -9223372036854775808:
                    return '(-9223372036854775807LL - 1)'
                return f'({node.value}LL)' if node.value < 0 else f'{node.value}LL'
            return f'({node.value})' if node.value < 0 else str(node.value)

        elif type_hint == 'float':
            if getattr(node, 'as_double', False):      # double d = 0.49 - the number written, not 0.49f
                return repr(float(node.value))
            return f'{node.value}f'  # Add 'f' suffix

        elif type_hint == 'double':
            return str(node.value)

        elif type_hint == 'bool':
            return 'true' if node.value else 'false'

        elif type_hint == 'char':
            # Any Unicode character (Task 18.3.2b): non-ASCII ones by their code point
            if ord(str(node.value)) > 0x7F:
                return f'((fusion_char)0x{ord(str(node.value)):X})'
            escaped = escape_c_text(str(node.value), "'")
            return f"'{escaped}'"

        elif type_hint == 'string':
            # Source text as a string value that is never freed (Task 18.3.1). Non-ASCII
            # text carries its character count (Task 18.3.2b)
            text = str(node.value)
            escaped = escape_c_text(text, '"')
            if all(ord(ch) < 0x80 for ch in text):
                return f'FUSION_STR("{escaped}")'
            return f'FUSION_STRU("{escaped}", {len(text)})'

        elif type_hint == 'null':
            if self.can_be_null_enum(getattr(node, 'inferred_type', None)):
                return self.enum_null_code(node.inferred_type)   # an enum's null (30.11)
            return 'NULL'

        return '0'  # Fallback

    def visit_IdentifierExpr(self, node: IdentifierExpr) -> str:
        """Generate C code for identifier expression.

        Args:
            node: Identifier expression node

        Returns:
            Variable/parameter name
        """
        if getattr(node, 'service_read', False):
            return self.service_read_code(node)       # service int hits - its value (42.52c)
        if getattr(node, 'enum_value', None) is not None:
            return self.visit(node.enum_value)        # JUNE - Months.JUNE (45.17, D.150)
        # A module-level variable (Task 44.1) - its C name keeps it apart from locals and C
        if node.name in getattr(self, 'global_names', {}) and not getattr(node, 'local_shadow', False):
            return self.global_names[node.name]         # ::total too; a local hiding it keeps its own name (47.12)
        # A parameter passed by reference - a method's `this` (Task 32.1) - is a pointer
        if node.name in getattr(self, 'ref_params', ()):
            return f'(*{node.name})'
        # A declared function used as a value (Task 18.1.3) - use its C name, which differs
        # from the Fusion name when it collides with a C keyword
        if isinstance(node.inferred_type, FunctionType) and node.name in getattr(self, 'function_decls', {}):
            return self._mangle_function_name(node.name)
        return node.name

    def visit_BinaryExpr(self, node: BinaryExpr) -> str:
        """Generate C code for binary expression.

        Args:
            node: Binary expression node

        Returns:
            C binary operation expression
        """
        if getattr(node, 'money_op', None):
            return self.money_binary_code(node)         # money's own rules (47.2, c_money.py)
        if self._is_decimal(node.left) or self._is_decimal(node.right):
            return self.decimal_binary_code(node)       # exact (47.8, c_decimal.py)
        # ==, !=, ===, !== - generated per type, never C's raw == on strings, structs or
        # arrays (Task 18.3.5, see c_equality.py)
        if node.operator in EQUALITY_OPERATORS:
            return self.equality_code(node)
        if getattr(node, 'combine', None):
            return self.combine_code(node)          # a + b + c - arrays or Lists (45.4)

        left = self.visit(node.left)
        right = self.visit(node.right)
        op = node.operator

        # Joining bytes makes new bytes (Task 18.3.8) - a fresh value, like a joined string
        if op == '+' and self._is_bytes(node):
            if self._is_bytes(node.left) and self._is_bytes(node.right):
                code = f'fusion_bytes_concat({left}, {right})'
            elif self._is_bytes(node.left):
                code = f'fusion_bytes_append({left}, {right})'
            else:
                code = f'fusion_byte_prepend({left}, {right})'
            if id(node) in self.consumed:
                return code
            return self.fresh_temporary(code, node.inferred_type)

        # Joining strings makes a new string (Task 18.3.2) - held in a temporary unless
        # something takes it over
        if op == '+' and self._is_string(node):
            if self._is_string(node.left) and self._is_string(node.right):
                code = f'fusion_str_concat({left}, {right})'
            elif self._is_string(node.left):
                code = f'fusion_str_concat_char({left}, {right})'
            else:
                code = f'fusion_char_concat_str({left}, {right})'
            if id(node) in self.consumed:
                return code
            return self.fresh_temporary(code, node.inferred_type)

        # Strings order alphabetically (byte order) - equality is handled above
        if self._is_string(node.left) and self._is_string(node.right):
            if op in ('<', '>', '<=', '>='):
                return f'(fusion_str_cmp({left}, {right}) {op} 0)'

        # Map Fusion operators to C operators
        operator_map = {
            # Arithmetic
            '+': '+',
            '-': '-',
            '*': '*',
            '/': '/',
            '%': '%',
            '**': 'pow',  # Power requires math.h

            # Comparison
            '<': '<',
            '>': '>',
            '<=': '<=',
            '>=': '>=',

            # Logical
            'and': '&&',
            'or': '||',
            '&&': '&&',
            '||': '||',
        }

        c_op = operator_map.get(op, op)

        # % on a float or double: C's fmod - the remainder with the sign of the left side (C's % is whole numbers only)
        if op == '%' and any(getattr(getattr(side, 'inferred_type', None), 'name', None) in ('float', 'double')
                             for side in (node.left, node.right)):
            self.includes.add('<math.h>')
            return f'fmod({left}, {right})'

        # Whole-number / and % by zero: a DivideByZeroError, not a crash (Task 26.12)
        if op in ('/', '%') and self.int_division_can_fail(node):
            kind = self.wide_kind(node) or 'int'      # long (47.1), int128 / int256 (47.7)
            function = f'fusion_{"div" if op == "/" else "mod"}_{kind}'
            overflow = 0 if self.wraps(node) else 1
            return self.checked_code(f'{function}({left}, {right}, {overflow}, {self._where(node)})',
                                     self.whole_c_type(kind))

        # Whole-number + - *: an OverflowError when it doesn't fit (Task 27.2b) - or it wraps
        # around (unsafe mode, an unchecked block) - never C's undefined behaviour
        kind = self.wide_kind(node) if op in ('+', '-', '*') else None
        if kind is not None:
            name = {'+': 'add', '-': 'sub', '*': 'mul'}[op]     # done in the widest operand's kind (47.1, 47.7)
            if self.wraps(node):
                return f'fusion_wrap_{name}_{kind}({left}, {right})'
            return self.checked_code(f'fusion_{name}_{kind}({left}, {right}, {self._where(node)})',
                                     self.whole_c_type(kind))
        if op in ('+', '-', '*') and self.whole_number_operands(node):
            name = {'+': 'add', '-': 'sub', '*': 'mul'}[op]
            if self.wraps(node):
                return f'fusion_wrap_{name}({left}, {right})'
            if self.constant_fits(node):
                return f'({left} {c_op} {right})'
            return self.checked_code(f'fusion_{name}_int({left}, {right}, {self._where(node)})', 'int')

        # a ** b (Task 66.3, D.245): a double by C's pow; whole numbers checked - an OverflowError when it
        # doesn't fit, an ArithmeticError for a negative exponent
        if op == '**':
            if getattr(node.inferred_type, 'name', None) == 'double':
                self.includes.add('<math.h>')
                return f'pow((double)({left}), (double)({right}))'
            kind = 'long' if getattr(node.inferred_type, 'name', None) == 'long' else 'int'
            return self.checked_code(f'fusion_pow_{kind}({left}, {right}, {self._where(node)})',
                                     self.whole_c_type(kind))

        # Add parentheses for clarity
        return f'({left} {c_op} {right})'

    def visit_ConditionalExpr(self, node: ConditionalExpr) -> str:
        """`(c) ? a : b` -> C's own `?:` (Task 30.7). A string (or other managed) result: both
        values are made owned - a borrowed one is copied - so the result is always a fresh
        value, stored or freed after the statement like any other."""
        result_type = node.inferred_type
        condition = self.visit(node.condition)
        if not self.is_managed(result_type):
            return f'({condition} ? {self.visit(node.then_value)} : {self.visit(node.else_value)})'
        code = (f'({condition} ? {self.owned_value(node.then_value, result_type)} : '
                f'{self.owned_value(node.else_value, result_type)})')
        return code if id(node) in self.consumed else self.fresh_temporary(code, result_type)

    def visit_UnaryExpr(self, node: UnaryExpr) -> str:
        """Generate C code for unary expression.

        Args:
            node: Unary expression node

        Returns:
            C unary operation expression
        """
        if getattr(node, 'decimal_literal', None) is not None:
            return self.decimal_literal_code(*node.decimal_literal)     # -1.50 (47.8)
        if getattr(node, 'money_literal', None) is not None:
            return f'fusion_money_of({node.money_literal[0]}LL, {node.money_literal[1]})'   # -3.50 as money (47.2)
        if node.operator == '-' and getattr(getattr(node.operand, 'inferred_type', None), 'name', None) == 'money':
            return self.checked_code(f'fusion_money_neg({self.visit(node.operand)}, {self._where(node)})', 'fusion_money')
        if node.operator == '-' and self._is_decimal(node.operand):
            return self.checked_code(f'fusion_decimal_neg({self.visit(node.operand)}, {self._where(node)})',
                                     'fusion_decimal')
        if getattr(node, 'negated_literal', None) is not None:
            # -5000000000, -2147483648: the number written with its minus (47.1)
            return self.visit_LiteralExpr(LiteralExpr(location=node.location, value=node.negated_literal,
                                                      type_hint='int'))
        operand = self.visit(node.operand)
        # -n of the smallest int doesn't fit (Task 27.2b) - nor of the smallest long (47.1)
        kind = self.wide_kind(node) if node.operator == '-' else None
        if kind is not None and type(node.operand).__name__ != 'LiteralExpr':
            if self.wraps(node):
                return f'fusion_wrap_sub_{kind}(0, {operand})'
            return self.checked_code(f'fusion_neg_{kind}({operand}, {self._where(node)})', self.whole_c_type(kind))
        if node.operator == '-' and self.whole_number_operands(node) \
                and type(node.operand).__name__ != 'LiteralExpr':
            if self.wraps(node):
                return f'fusion_wrap_sub(0, {operand})'
            return self.checked_code(f'fusion_neg_int({operand}, {self._where(node)})', 'int')
        op = node.operator

        operator_map = {
            '-': '-',
            '!': '!',
            'not': '!',
        }

        c_op = operator_map.get(op, op)
        return f'({c_op}{operand})'

    @staticmethod
    def _is_decimal(expr) -> bool:
        inferred = getattr(expr, 'inferred_type', None)
        return isinstance(inferred, PrimitiveType) and inferred.name == 'decimal'

    _ROUNDING_C = {'halfEven': 'FUSION_ROUND_HALF_EVEN', 'halfUp': 'FUSION_ROUND_HALF_UP', 'down': 'FUSION_ROUND_DOWN',
                   'up': 'FUSION_ROUND_UP', 'exact': 'FUSION_ROUND_EXACT'}

    def decimal_mode(self) -> str:
        """The project's rounding mode - [numbers] rounding (47.8, D.177), halfEven by default."""
        return self._ROUNDING_C[getattr(self, 'rounding', 'halfEven')]

    def decimal_literal_code(self, number: int, scale: int) -> str:
        value = str(number) if -(1 << 63) < number < (1 << 63) else f'({"-" if number < 0 else ""}{abs(number)}wb)'
        return f'fusion_decimal_make((fusion_int128){value}LL, {scale})' if 'wb' not in value \
            else f'fusion_decimal_make((fusion_int128){value}, {scale})'

    def money_binary_code(self, node) -> str:
        """money + - * and comparing (47.2, D.186): the runtime's checked functions - the currencies the same
        or one empty, else a CurrencyError."""
        left, right, op, kind = self.visit(node.left), self.visit(node.right), node.operator, node.money_op
        where = self._where(node)
        if kind in ('add', 'sub'):
            return self.checked_code(f'fusion_money_{kind}({left}, {right}, {where})', 'fusion_money')
        if kind == 'mul_whole':
            return self.checked_code(f'fusion_money_mul_whole({left}, (fusion_int128)({right}), {where})', 'fusion_money')
        if kind == 'mul_decimal':
            return self.checked_code(f'fusion_money_mul_decimal({left}, {right}, {where})', 'fusion_money')
        if op in ('==', '!=', '===', '!=='):
            equal = f'fusion_money_eq({left}, {right})'
            return equal if op in ('==', '===') else f'(!{equal})'
        return f'({self.checked_code(f"fusion_money_cmp({left}, {right}, {where})", "int")} {op} 0)'

    def decimal_binary_code(self, node) -> str:
        """+ - * / and comparing between decimals (47.8): the runtime's exact functions; every operand is a
        decimal by now (the type checker turned written and whole numbers into decimals)."""
        left, right, op = self.visit(node.left), self.visit(node.right), node.operator
        where = self._where(node)
        if op in ('+', '-'):
            name = 'add' if op == '+' else 'sub'
            return self.checked_code(f'fusion_decimal_{name}({left}, {right}, {where})', 'fusion_decimal')
        if op == '*':
            return self.checked_code(f'fusion_decimal_mul({left}, {right}, {self.decimal_mode()}, {where})', 'fusion_decimal')
        if op == '/':
            return self.checked_code(f'fusion_decimal_div({left}, {right}, {self.decimal_mode()}, {where})', 'fusion_decimal')
        if op in ('===', '!=='):
            op = '==' if op == '===' else '!='
        return f'(fusion_decimal_cmp({left}, {right}) {op} 0)'

    @staticmethod
    def _is_string(expr) -> bool:
        inferred = getattr(expr, 'inferred_type', None)
        return isinstance(inferred, PrimitiveType) and inferred.name == 'string'

    @staticmethod
    def _is_bytes(expr) -> bool:
        inferred = getattr(expr, 'inferred_type', None)
        return isinstance(inferred, PrimitiveType) and inferred.name == 'bytes'

    def visit_CallExpr(self, node: CallExpr) -> str:
        """A call - whose fresh string (or string-holding) result is held in a temporary
        and freed after the statement, unless something takes it over (Task 18.3.1)."""
        code = self._call_code(node)
        can_fail = hasattr(self, 'failing_functions') and self.call_can_fail(node)
        self.check_fail_mark(node, can_fail)       # f()? and [errors] markFailing (67.3)
        if can_fail:
            code = self.checked_call(code, node)   # an error goes on from here (Task 26)
        if self.is_fresh(node) and id(node) not in getattr(self, 'consumed', set()):
            return self.fresh_temporary(code, node.inferred_type)
        return code

    def visit_PassingExpr(self, node) -> str:
        """`byVal a` - a deep copy (a List / Map is copied, not shared); `byRef a` - the value
        itself, shared (Task 32.10a)."""
        kind = node.inferred_type
        if not node.by_val or not self.is_managed(kind):
            if id(node) in self.consumed:
                self.consumed.add(id(node.value))      # taken over: the value moves
            return self.visit(node.value)
        make = self.shallow_code if getattr(node, 'shallow', False) else self.clone_code   # copy(x) shallow (70.1)
        code = make(kind, self.visit(node.value))
        return code if id(node) in self.consumed else self.fresh_temporary(code, kind)

    def visit_NewCollectionExpr(self, node) -> str:
        """List<int>() - an empty list (Task 18.5.1); freed after the statement unless
        something takes it over (it is made on the heap - Task 32.10a)."""
        code = self._default_value_code(node.collection_type)
        return code if id(node) in self.consumed else self.fresh_temporary(code, node.collection_type)

    def _call_code(self, node: CallExpr) -> str:
        """Generate C code for function call expression.

        Args:
            node: Call expression node

        Returns:
            C function call
        """
        # xs.add(5) - a List method (Task 18.5.1); m.has(k) - a Map method (18.5.2)
        if getattr(node, 'to_list', None):
            # c.toList() - a copy of a Collection as a List, through its iterator (32.6)
            iface, receiver = node.to_list
            list_c = self.map_type(node.inferred_type)
            helper = self.collect_helper(list_c, iface, node.inferred_type.element_type)
            needed = self.object_needed(self.visit(receiver), receiver.inferred_type, receiver)
            return f'{helper}((void*)({needed}))'
        if getattr(node, 'grid_expand', None):
            return self._grid_expand_code(node)       # g.expand(ROWS, 1) (45.12d)
        if getattr(node, 'dims_to_list', None):
            return self._many_dims_to_list(node)      # cube.toList() - a List of Lists (45.11)
        if getattr(node, 'list_method', None):
            return self.list_method_code(node)
        if getattr(node, 'map_method', None):
            return self.map_method_code(node)
        if getattr(node, 'csv', None):
            return self.csv_code(node)            # x.toCSV() (Task 32.13)
        if getattr(node, 'array_to_list', False):
            return self.array_to_list_code(node)  # an array's toList() (Task 32.10a.1)

        # A struct constructor, Point(3, 4) (Task 18.2.1) - resolved_arguments has every
        # field, with omitted ones filled in from their defaults by the type checker
        if isinstance(node.callee_declaration, StructDecl):
            struct = node.callee_declaration
            ordered = self._evaluate_in_written_order(
                node, [f.field_type for f in struct.fields], owning=True)
            code = self._struct_initializer(struct, node.resolved_arguments)
            return f'({", ".join(ordered + [code])})' if ordered else code

        # Get function name
        if isinstance(node.callee, IdentifierExpr):
            func_name = node.callee.name
            calls_function_value = isinstance(node.callee.inferred_type, FunctionType)

            # Special handling for built-in functions
            if func_name == 'print':
                return self._generate_print_call(node)
            if func_name == 'write':
                # print without ending the line, shown at once (Task 46.3)
                return f'({self._generate_print_call(node, newline=False)}, fflush(stdout))'
            if func_name == 'len':
                return self._generate_len_call(node)
            if func_name == 'format' and node.callee_declaration is None:
                return self._generate_format_call(node)
            if func_name in self._STRING_BUILTINS and (node.callee_declaration is None
                                                       or getattr(node, 'is_method', False)):
                return self._string_builtin_call(node)

            # Mangle user-defined function names (a variable holding a function keeps its
            # own name - C calls through a function pointer the same way)
            func = func_name if calls_function_value else self._mangle_function_name(func_name)
        else:
            # Calling the result of an expression, e.g. (func(int x) : x * 2)(5)
            func = f'({self.visit(node.callee)})'

        # Generate arguments - resolved_arguments includes any omitted parameters' default
        # values (Task 18.1.1); it's None only when semantic analysis didn't run
        arguments = node.resolved_arguments if node.resolved_arguments is not None else node.arguments
        # The declared function being called, for its parameter types. The type checker
        # records it (callee_declaration); looking it up by name is only a fallback for
        # code generated without semantic analysis
        callee_decl = node.callee_declaration
        if node.resolved_arguments is None and isinstance(node.callee, IdentifierExpr):
            callee_decl = getattr(self, 'function_decls', {}).get(node.callee.name)
        params = callee_decl.parameters if callee_decl else [None] * len(arguments)

        ordered = []
        if node.resolved_arguments is not None:
            if callee_decl is not None:
                slot_types = [p.param_type for p in params]
            else:
                # A call through a function value: its type has the parameter types
                callee_type = getattr(node.callee, 'inferred_type', None)
                slot_types = callee_type.parameter_types if isinstance(callee_type, FunctionType) else None
            if slot_types is not None:
                ordered = self._evaluate_in_written_order(node, slot_types)

        c_args = []
        for param, arg in zip(params, arguments):
            if param is not None and isinstance(param.param_type, ArrayType):
                c_args.extend(self._array_argument(arg, param.param_type, ordered))
            elif param is not None and getattr(param, 'by_ref', False):
                c_args.append(self._reference_argument(arg))   # `this` (Task 32.1)
            elif param is not None and param.name == 'this' and self.is_class_type(param.param_type) \
                    and not (isinstance(arg, IdentifierExpr) and arg.name == 'this'):
                # a method called on an object - null is a NullError (Task 32.10b)
                c_args.append(self.object_needed(self._argument_code(arg), param.param_type, arg))
            else:
                c_args.append(self._argument_code(arg))
        args = ', '.join(c_args)
        if ordered:
            return f'({", ".join(ordered)}, {func}({args}))'

        return f'{func}({args})'

    # String built-ins (Task 18.3.2): Fusion name -> (C function, takes a "file:line" for
    # run-time errors)
    _STRING_BUILTINS = {
        'substring': ('fusion_str_substring', True), 'contains': ('fusion_str_contains', False),
        'indexOf': ('fusion_str_indexOfFrom', False), 'startsWith': ('fusion_str_startsWith', False),
        'endsWith': ('fusion_str_endsWith', False), 'toUpper': ('fusion_str_toUpper', False),
        'toLower': ('fusion_str_toLower', False), 'trim': ('fusion_str_trim', False),
        'toInt': ('fusion_str_toInt', True), 'toFloat': ('fusion_str_toFloat', True),
        'isInt': ('fusion_str_isIntBase', True), 'isFloat': ('fusion_str_isFloat', False),
        'toString': (None, False),
        'typeOf': (None, False),        # Task 32.7
        # Encoding helpers (Task 18.3.2b)
        'lenb': (None, False), 'isAscii': ('fusion_str_isAscii', False),
        'asciiOnly': ('fusion_str_asciiOnly', False), 'charCode': ('fusion_charCode', False),
        'fromCharCode': ('fusion_fromCharCode', True), 'byteAt': ('fusion_str_byteAt', True),
        'byteSize': ('fusion_str_byteSize', True), 'toText': ('fusion_bytes_toText', True),   # 71.2b
        'toEncoding': ('fusion_str_recode', True),   # 71.2d
        'fitsIn': ('fusion_str_fitsIn', True),       # 71.2e
        # Versatile string functions (Task 18.3.6, c_strings.py)
        'isEmpty': ('fusion_str_isEmpty', False), 'isBlank': ('fusion_str_isBlank', False),
        'isDigits': ('fusion_str_isDigits', False), 'isLetters': ('fusion_str_isLetters', False),
        'countOf': ('fusion_str_countOf', False), 'lastIndexOf': ('fusion_str_lastIndexOf', False),
        'containsAny': ('fusion_str_containsAny', False), 'left': ('fusion_str_left', True),
        'right': ('fusion_str_right', True), 'leftBytes': ('fusion_str_leftBytes', True),
        'charsThatFit': ('fusion_str_charsThatFit', True), 'replace': ('fusion_str_replace', True),
        'replaceFirst': ('fusion_str_replaceFirst', True), 'insert': ('fusion_str_insert', True),
        'remove': ('fusion_str_remove', True), 'repeat': ('fusion_str_repeat', True),
        'reverse': ('fusion_str_reverse', False), 'trimStart': ('fusion_str_trimStart', False),
        'trimEnd': ('fusion_str_trimEnd', False), 'capitalize': ('fusion_str_capitalize', False),
        'toTitle': ('fusion_str_toTitle', False), 'padLeft': ('fusion_str_padLeft', True),
        'padRight': ('fusion_str_padRight', True), 'center': ('fusion_str_center', True),
        'truncate': ('fusion_str_truncate', True),
        # Number bases (18.3.6d-1) - fusion_int_* for an int, fusion_str_* for numeric text
        'toHex': ('fusion_int_toHex', True), 'toBinary': ('fusion_int_toBinary', True),
        'toOctal': ('fusion_int_toOctal', True), 'toBase': ('fusion_int_toBase', True),
        'fromHex': ('fusion_str_fromHex', True), 'fromBinary': ('fusion_str_fromBinary', True),
        'fromOctal': ('fusion_str_fromOctal', True), 'parseInt': ('fusion_str_parseInt', True),
        'bytesToHex': ('fusion_str_bytesToHex', True), 'hexToBytes': ('fusion_str_hexToBytes', True),
        'formatNumber': ('fusion_formatNumber', True),   # 18.3.6d-2
        'readText': ('fusion_readText', True), 'readLines': ('fusion_readLines', True),   # 18.5.5
        'writeText': ('fusion_writeText', True), 'appendText': ('fusion_appendText', True),
        'readBytes': ('fusion_readBytes', True), 'writeBytes': ('fusion_writeBytes', True),
        'fileExists': ('fusion_fileExists', False), 'deleteFile': ('fusion_deleteFile', True),
        'listFiles': ('fusion_listFiles', True),   # 35.15
        'readLine': ('fusion_readLine', False), 'isEndOfInput': ('fusion_isEndOfInput', False),
        'exit': ('fusion_exit', False),   # 18.5.4
        'run': ('fusion_run', True),      # 28.1.1
        'split': ('fusion_str_split', False), 'join': ('fusion_str_join', True),   # 18.5.3
        'lines': ('fusion_str_lines', False), 'words': ('fusion_str_words', False),
        'formatMask': ('fusion_str_formatMask', False), 'digitsOnly': ('fusion_str_digitsOnly', False),
        'mask': ('fusion_str_mask', True), 'maskEmail': ('fusion_str_maskEmail', True),   # masking
        'equalsIgnoreCase': ('fusion_str_equalsIgnoreCase', False),   # 18.3.6e
        'compareIgnoreCase': ('fusion_str_compareIgnoreCase', False),
        'compareNatural': ('fusion_str_compareNatural', False),
        # Raw bytes (18.3.8, c_bytes.py) - toBytes picks fusion_<str|char|int|byte>_toBytes
        'toBytes': ('fusion_str_toBytes', False), 'toByte': ('fusion_toByte', True),
        # long and short (47.1): toLong / toShort by the argument's type (fusion_<str|int|long>_...)
        'toLong': ('fusion_str_toLong', True), 'toShort': ('fusion_int_toShort', True),
        'toInt128': ('fusion_str_toInt128', True), 'toInt256': ('fusion_str_toInt256', True),   # 47.7
        'toDecimal': ('fusion_str_toDecimal', True), 'toDouble': ('fusion_decimal_toDouble', False),  # 47.8
        'round': ('fusion_decimal_round', True), 'divide': ('fusion_decimal_divide', True),
        'money': ('fusion_money_make', True),       # money(amount, currency, symbol) (47.2)
        # Wrapping on purpose (Task 27.2d)
        'wrapAdd': ('fusion_wrap_add', False), 'wrapSub': ('fusion_wrap_sub', False),
        'wrapMul': ('fusion_wrap_mul', False),
        'newBytes': ('fusion_newBytes', True), 'slice': ('fusion_bytes_slice', True),
        'getInt': ('fusion_bytes_getInt', True), 'getInt16': ('fusion_bytes_getInt16', True),
        'getUInt16': ('fusion_bytes_getUInt16', True), 'setInt': ('fusion_bytes_setInt', True),
        'setInt16': ('fusion_bytes_setInt16', True), 'isText': ('fusion_bytes_isText', False),
        'rawToHex': ('fusion_bytes_rawToHex', True), 'hexToRaw': ('fusion_str_hexToRaw', True),
    }
    # C name prefix per type, for built-ins whose first argument may have several types
    _TYPE_PREFIX = {'int': 'int', 'string': 'str', 'char': 'char', 'byte': 'byte', 'bytes': 'bytes',
                    'short': 'int', 'long': 'long',     # a short is passed as an int (47.1)
                    'int128': 'int128', 'int256': 'int256', 'decimal': 'decimal', 'money': 'money'}
    _BYTES_OVERLOADS = ('indexOf',)
    _TO_STRING = {'int': 'fusion_int_to_str', 'byte': 'fusion_int_to_str', 'float': 'fusion_double_to_str',
                  'short': 'fusion_int_to_str', 'long': 'fusion_long_to_str',
                  'int128': 'fusion_int128_to_str', 'int256': 'fusion_int256_to_str',
                  'decimal': 'fusion_decimal_to_str', 'money': 'fusion_money_to_str',
                  'double': 'fusion_double_to_str', 'bool': 'fusion_bool_to_str',
                  'char': 'fusion_char_to_str', 'string': 'fusion_str_copy'}

    def _where(self, node) -> str:
        """A C string literal naming a source position, for run-time error messages."""
        location = node.location
        name = os.path.basename(str(getattr(location, 'filename', '')))
        return f'"{escape_c_text(f"{name}:{getattr(location, "line", 0)}", chr(34))}"'

    def _string_builtin_call(self, node: CallExpr) -> str:
        """substring(...), contains(...), toInt(...), ... (Task 18.3.2). Arguments are
        borrowed and evaluated left to right as written."""
        name = node.callee.name
        c_function, needs_where = self._STRING_BUILTINS[name]
        if getattr(node, 'money_call', False):
            # money(amount [, currency [, symbol]]) (47.2): the text borrowed, checked - 3 letters, up to 4 bytes
            codes = [self.visit(arg) for arg in node.arguments]
            codes += ['FUSION_STR("")'] * (3 - len(codes))
            return self.checked_code(f'fusion_money_make({", ".join(codes)}, {self._where(node)})', 'fusion_money')
        if getattr(node, 'rounding_call', None):
            # round(x, places [, mode]) / divide(a, b, places [, mode]) (47.8): the mode an enum Rounding value -
            # its number is the runtime's FUSION_ROUND_* - or the project's [numbers] rounding
            codes = [self.visit(arg) for arg in node.arguments]
            if len(codes) == (2 if name == 'round' else 3):
                codes.append(self.decimal_mode())
            return self.checked_code(f'{c_function}({", ".join(codes)}, {self._where(node)})', 'fusion_decimal')
        if getattr(node, 'recode_call', None):
            # toEncoding / asciiOnly with replacement pairs (71.2d, 71.2d2, 71.2d3 - D.315): `CharacterReplace...
            # pairs` as a C array, the first listed wins - 'table': read in place (written, or a name / field /
            # element); 'list': a List held - its own items; 'temp': a List made for the call (read once)
            func_name, target, fallback, pairs, mode, made = node.recode_call
            text = self.visit(node.arguments[0])
            encoding = self.known_encoding(self.visit(target), node) if target is not None else '0'
            rest = self.visit(fallback) if fallback is not None else ("'?'" if func_name == 'asciiOnly' else '-1')
            where = self._where(node)
            if mode in ('list', 'temp'):
                kind, code = self.map_type(made.inferred_type), self.visit(made)
                if mode == 'list':
                    return self.checked_code(
                        f'fusion_str_recode({text}, {encoding}, (const fusion_char_replace*){kind}_data({code}), '
                        f'{kind}_len({code}), {rest}, {where})', 'fusion_string')
                # a List made for the call: the generator keeps it in a statement temporary and frees it after -
                # here it is only read once, into a local
                self.temp_count = getattr(self, 'temp_count', 0) + 1
                own = f'fusion_pairs_{self.temp_count}'
                return self.checked_code(
                    f'({{ {kind} {own} = {code}; fusion_str_recode({text}, {encoding}, '
                    f'(const fusion_char_replace*){kind}_data({own}), {kind}_len({own}), {rest}, {where}); }})',
                    'fusion_string')
            held = [p for p in pairs if not getattr(p, 'written_pair', False)]
            items = ', '.join([self.visit(p) if p in held else
                              f'{{{self.visit(p.arguments[0])}, {self.visit(p.arguments[1])}}}' for p in pairs])
            kind = self.map_type(held[0].inferred_type) if held else 'fusion_char_replace'
            table = f'(const fusion_char_replace*)(const {kind}[]){{{items}}}' if pairs else 'NULL'
            return self.checked_code(f'fusion_str_recode({text}, {encoding}, {table}, {len(pairs)}, {rest}, '
                                     f'{where})', 'fusion_string')
        if getattr(node, 'encoding_call', None):
            # byteSize / toText / toBytes in an encoding (71.2b): the Encoding's number - given, the string's
            # own, or the project's
            c_function, own, result = node.encoding_call
            codes = [self.visit(arg) for arg in node.arguments]
            if len(codes) == 2:
                codes[1] = self.known_encoding(codes[1], node)
            if len(codes) == 1:
                codes.append(f'fusion_str_encoding({self.visit(own)})' if own is not None
                             else 'FUSION_DEFAULT_ENCODING')
            c_type = {'int': 'int', 'string': 'fusion_string', 'bytes': 'fusion_bytes', 'bool': 'bool'}[result]
            return self.checked_code(f'{c_function}({", ".join(codes)}, {self._where(node)})', c_type)
        if name in ('split', 'join', 'lines', 'words', 'readLines', 'listFiles'):
            self.text_list_helpers()   # made on demand, after List<string> (Task 18.5.3)
        # With any optional arguments filled in by their defaults (Task 18.3.6)
        arguments = list(node.resolved_arguments or node.arguments)
        first_type = getattr(arguments[0], 'inferred_type', None) if arguments else None
        if (isinstance(first_type, EnumType) or self.data_struct(first_type) is not None) \
                and name in ('toString', 'toInt'):
            code = self.visit(arguments[0])
            # Its name (static text, never freed) or its number (Tasks 25.2, 25.4)
            if name == 'toString':
                return self.enum_text_code(first_type, code)        # null: "null" (30.11)
            number = f'({code}).tag' if self.data_struct(first_type) is not None else f'(int)({code})'
            # null has no number: a NullError (Task 30.11)
            return self.checked_code(f'fusion_enum_toInt({number}, {self._where(node)})', 'int')
        if name == 'typeOf':
            # an object: its chain while running (32.7); anything else: its type's name
            code = self.visit(arguments[0])
            if self.is_class_type(first_type):
                return f'fusion_type_of({code})'
            text = escape_c_text(getattr(node, 'type_text', ''), '"')
            return f'((void)({code}), FUSION_STR("{text}"))'
        if name == 'toString' and self.is_class_type(first_type):
            # an object: its toString() (32.5b), else its own class name, or null (32.2f, 32.5a)
            if self.has_to_string():
                return f'fusion_object_text({self.visit(arguments[0])})'
            return f'fusion_class_text({self.visit(arguments[0])})'
        if name == 'toString':
            if self._is_bytes(arguments[0]):
                c_function, needs_where = 'fusion_bytes_toString', True   # must be text (18.3.8)
            else:
                c_function = self._TO_STRING[arguments[0].inferred_type.name]
        # toHex("255"), toBytes('k') - the C function for the first argument's type
        if name in FLEXIBLE_FIRST_ARG:
            allowed = FLEXIBLE_FIRST_ARG[name]
            first = getattr(arguments[0].inferred_type, 'name', allowed[0])
            c_function = f'fusion_{self._TYPE_PREFIX[first if first in allowed else allowed[0]]}_{name}'
        if name in getattr(self, '_BYTES_OVERLOADS', ()) and self._is_bytes(arguments[0]):
            c_function = f'fusion_bytes_{name}'   # indexOf(bytes, pattern)
        if name == 'lenb':
            return f'({self.visit(arguments[0])}).len'   # bytes (Task 18.3.2b)
        codes = [self.visit(arg) for arg in arguments]
        ordered = []
        if name in MUTATING_BUILTINS:
            codes[0] = f'&{codes[0]}'   # setInt(b, ...) changes b in place (18.3.8)
        elif self._order_matters(arguments) and self.temp_scopes:
            for i, (arg, code) in enumerate(zip(arguments, codes)):
                temp = self._new_temp(self.map_type(arg.inferred_type))
                ordered.append(f'{temp} = {code}')
                codes[i] = temp
        if name == 'formatNumber':
            # The number's real precision: 7 significant digits for a float, else 15 (18.3.6d-2)
            float_arg = getattr(arguments[0].inferred_type, 'name', '') == 'float'
            codes.insert(1, '7' if float_arg else '15')
        if needs_where:
            codes.append(self._where(node))
        call = f'{c_function}({", ".join(codes)})'
        return f'({", ".join(ordered)}, {call})' if ordered else call

    def _array_argument(self, arg: ASTNode, param_type: ArrayType, ordered=None) -> list:
        """Lower an argument passed to an array parameter (Task 18.1.2).

        Arrays are passed by reference (C passes a pointer to the first element). An array
        literal becomes a C99 compound literal, `(int[]){1, 2, 3}`, since a bare `{...}` is
        only valid as an initializer. For an `int[]` parameter the array's length follows as
        a second argument: a constant when the size is known, or the caller's own hidden
        length when it is itself forwarding an `int[]` parameter.

        Returns:
            One C argument (`int[N]` parameter) or two (`int[]` parameter: array, length)
        """
        arg_type = arg.inferred_type
        if getattr(arg_type, 'view', False) or getattr(arg_type, 'dims', None):
            return self._many_dims_argument(arg, param_type)     # many dimensions, a view (45.12c)
        if isinstance(arg_type, ListType) and arg_type.array_form:
            # a heap array (45.10): its items and its length. One made by a call is held in a
            # name first - set before the call, so it is made once (its temporary frees it)
            code = self.visit(arg)
            if not isinstance(arg, IdentifierExpr) and ordered is not None:
                alias = self._declare_temp('arr', self.map_type(arg_type), 'NULL')
                ordered.append(f'{alias} = {code}')
                code = alias
            return [f'{code}->data', f'{code}->len']
        if isinstance(arg, ArrayLiteralExpr):
            elem = self.map_type(arg_type.element_type)
            arg_code = f'({elem}[]){self.visit(arg)}'
        else:
            arg_code = self.visit(arg)

        if param_type.size is not None:
            return [arg_code]
        if arg_type.size is not None:
            return [arg_code, str(arg_type.size)]
        # Forwarding an `int[]` parameter: semantic analysis only allows a bare parameter
        # name here, whose hidden length parameter is in scope
        return [arg_code, array_length_name(arg.name)]

    # _generate_len_call: see RuntimeLoweringMixin (c_runtime.py)

    def visit_ArrayLiteralExpr(self, node: ArrayLiteralExpr) -> str:
        """Generate C code for an array literal: [1, 2, 3] -> {1, 2, 3}

        Only valid as a variable initializer in C (`int arr[3] = {1, 2, 3};`), which is
        the only place Task 9 v1's semantic rules allow an array literal to appear -
        whole-array reassignment and array function arguments are both rejected earlier,
        in the semantic analyzer.

        Args:
            node: Array literal expression node

        Returns:
            C brace-initializer list
        """
        # [1, 2, 3] stored as a List (Task 18.5.1)
        if isinstance(node.inferred_type, ListType):
            code = self.list_literal_code(node)
            return code if id(node) in self.consumed else self.fresh_temporary(code, node.inferred_type)
        elements_code = ', '.join([self.visit(el) for el in node.elements])
        # [0x6B, 0x69] stored as bytes builds a bytes value (Task 18.3.8)
        if self._is_bytes(node):
            if not node.elements:
                code = 'fusion_bytes_make(NULL, 0)'
            else:
                code = f'fusion_bytes_make((const uint8_t[]){{{elements_code}}}, {len(node.elements)})'
            return code if id(node) in self.consumed else self.fresh_temporary(code, node.inferred_type)
        return '{' + elements_code + '}'

    def visit_IndexExpr(self, node: IndexExpr) -> str:
        """Generate C code for array indexing: arr[i]

        Args:
            node: Index expression node

        Returns:
            C array index expression (valid as both an rvalue and an assignment lvalue)
        """
        if getattr(node, 'enum_items', None):
            return self.enum_item_code(node)          # SMALL[1] - an enum value's fixed array (47.3)
        if getattr(node, 'dims_slot', None):
            return self._many_dims_slot(node)       # m[1][2] - one position in the flat block (45.12a)
        array_code = self.visit(node.array)
        index_code = self.visit(node.index)
        # Out of range / a missing key is an error that can be caught (Task 26.4)
        checked = lambda code: self.checked_code(code, self.map_type(node.inferred_type))
        # s[i] - one character, bounds-checked (Task 18.3.2)
        if self._is_string(node.array):
            return checked(f'fusion_str_at({array_code}, {index_code}, {self._where(node)})')
        # m[k] - a map's value; a missing key is a run-time error (Task 18.5.2)
        if isinstance(getattr(node.array, 'inferred_type', None), MapType):
            name = self.map_c_name(node.array.inferred_type)
            return checked(f'{name}_get({array_code}, {index_code}, {self._where(node)})')
        # xs[i] - one list element, bounds-checked (Task 18.5.1)
        if isinstance(getattr(node.array, 'inferred_type', None), ListType):
            name = self.list_c_name(node.array.inferred_type)
            return checked(f'{name}_at({array_code}, {index_code}, {self._where(node)})')
        # b[i] - one raw byte, bounds-checked (Task 18.3.8)
        if self._is_bytes(node.array):
            return checked(f'fusion_bytes_at({array_code}, {index_code}, {self._where(node)})')
        # A fixed-size array: the index is checked before the element is touched - outside
        # the array is an IndexError, never a crash or a silent overwrite (Task 27.1)
        index_code = self.checked_array_index(node, index_code)
        # make()[0] - the returned array is inside its wrapper struct (Task 18.2.4)
        if self._returns_array(node.array):
            return f'{array_code}.data[{index_code}]'
        # [1, 2][i] - an array written in place is a C compound literal (Task 27.1b)
        if isinstance(node.array, ArrayLiteralExpr):
            element = self.map_type(node.array.inferred_type.element_type)
            return f'(({element}[]){array_code})[{index_code}]'
        return f'{array_code}[{index_code}]'

    def _many_dims_slot(self, node: IndexExpr) -> str:
        """`cube[1][2][3]` (Task 45.12a): each index checked against its own size (an IndexError
        outside it), then one position in the flat block - [arrays] order sets the steps (D.148)."""
        root, slots, dims, steps = node.dims_slot
        code = self.visit(root)
        if self._returns_array(root):
            code = f'{code}.data'                     # make()[1][2] - inside its wrapper (45.12c)
        return f'{code}[{self._slot_position(slots, dims, steps, node)}]'

    def _slot_position(self, slots, dims, steps, node, extra=()) -> str:
        """The position in the flat block: each given index checked (a held one was checked when it
        was worked out, a loop's counter can't be outside); `extra` adds (code, step) pairs."""
        where = self._where(node)
        parts = []
        for k, (index, size, step) in enumerate(zip(slots, dims, steps)):
            if index is None:
                continue
            code = self.visit(index)
            trusted = type(index).__name__ == 'HeldIndex' or (
                isinstance(index, LiteralExpr) and isinstance(index.value, int)
                and not isinstance(index.value, bool) and isinstance(size, int) and 0 <= index.value < size)
            if not trusted:
                code = self.checked_code(self._index_dim_code(code, size, where, k), 'int')
            parts.append(code if step == 1 else f'({code}) * {step}')
        parts += [code if step == 1 else f'{code} * {step}' for code, step in extra]
        return ' + '.join(parts) or '0'

    def _many_dims_argument(self, arg, param_type) -> list:
        """An array of many dimensions passed (45.12c): itself, then its sizes when the parameter
        takes any size. A view is copied into a temporary first (numbers only - D.149)."""
        kind = arg.inferred_type
        sizes = [str(d) for d in kind.dims] if param_type.dims else [str(kind.size)]
        if getattr(kind, 'view', False):
            code = self._view_into_temp(arg, kind)
        else:
            code = self.visit(arg)
        return [code] if param_type.size is not None else [code] + sizes

    def _view_into_temp(self, arg, kind) -> str:
        """A view's values copied into a temporary array (declared at the top of the function),
        in its own order - a statement expression giving the temporary."""
        root, slots, full = kind.view_info
        self.temp_count = getattr(self, 'temp_count', 0) + 1
        name = f'fusion_part_{self.temp_count}'
        self.temp_scopes[-1].append(f'{self.map_type(kind.element_type)} {name}[{kind.size}];')
        steps, target = arg.view_steps            # worked out with [arrays] order by the checker
        open_dims = [k for k, s in enumerate(slots) if s is None]
        counters = [f'fusion_p{j}' for j in range(len(open_dims))]
        loops = ''.join(f'for (int {c} = 0; {c} < {full[k]}; {c}++) ' for c, k in zip(counters, open_dims))
        source = f'{self.visit(root)}[{self._slot_position(slots, full, steps, arg, zip(counters, [steps[k] for k in open_dims]))}]'
        spot = ' + '.join(c if s == 1 else f'{c} * {s}' for c, s in zip(counters, target))
        return f'__extension__ ({{ {loops}{name}[{spot}] = {source}; {name}; }})'

    def _grid_declaration(self, node) -> None:
        """`int:[2][3][4] g` (45.12d): its sizes in `fusion_dim_g`, its slots in one block on the
        heap - from its values, or each the default value."""
        element = node.var_type.element_type
        T = self.map_type(element)
        start = node.grid_start
        total = 1
        for size in start:
            total *= size
        self.emit_line(f'int fusion_dim_{node.name}[{len(start)}] = {{{", ".join(str(s) for s in start)}}}')
        self.emit_line(f'{T}* {node.name} = ({T}*)fusion_alloc(sizeof({T}) * {total})')
        if node.initializer is not None:
            for i, value in enumerate(node.initializer.elements):
                self.emit_line(f'{node.name}[{i}] = {self.owned_value(value, element)}')
        else:
            fill = self._grid_fill(element)
            self.emit_line(f'for (int fusion_i = 0; fusion_i < {total}; fusion_i++) {node.name}[fusion_i] = {fill}')

    def _heap_block_declaration(self, node, T: str, size: int, managed: bool) -> None:
        """A local array of 3 dimensions (D.154): its slots in a block on the heap, freed when its
        scope ends - the sizes stay known while compiling, so it reads and passes as on the stack."""
        name = node.name
        element = node.var_type.element_type
        self.emit_line(f'{T}* {name} = ({T}*)fusion_alloc(sizeof({T}) * {size})')
        loop = f'for (int fusion_i = 0; fusion_i < {size}; fusion_i++)'
        if getattr(node, 'array_from', None) is not None:
            # int[2][3][4] n = m (45.12e): the slots copied - byVal m: objects copied too
            source, deep = node.array_from
            slot = f'{self.visit(source)}[fusion_i]'
            value = (self.clone_code(element, slot) if deep else self.copy_code(element, slot)) \
                if self.is_managed(element) else slot
            self.emit_line(f'{loop} {name}[fusion_i] = {value}')
        elif self._returns_array(node.initializer):
            # int[2][3][4] c = make(): defaults first (the copy frees the old strings), then copied in
            self.emit_line(f'{loop} {name}[fusion_i] = {self._grid_fill(element)}')
            self.consumed.add(id(node.initializer))
            wrapper = self.array_wrapper_name(node.initializer.inferred_type)
            self.emit_line(f'{wrapper}_copy({name}, {self.visit(node.initializer)})')
        elif node.initializer:
            init_code = self.owned_value(node.initializer, node.var_type)
            self.emit(f'{{ {T} fusion_init[{size}] = {init_code}; '
                      f'{loop} {name}[fusion_i] = fusion_init[fusion_i]; }}')
        else:
            self.emit_line(f'{loop} {name}[fusion_i] = {self._grid_fill(element)}')

    def _grid_fill(self, element) -> str:
        """A new slot's value: the element's default (a struct as a compound literal)."""
        fill = self._default_value_code(element)
        return f'({self.map_type(element)}){fill}' if fill.startswith('{') else fill

    def _grid_expand_code(self, node) -> str:
        """`g.expand(ROWS, 1)` (45.12d): a new block, the slots moved to their places, the new ones
        the default; the sizes updated. A dimension it hasn't or n below 1 is an error."""
        root, ndims, element, order = node.grid_expand
        helper = self._grid_expand_helper(element)
        which, count = (self.visit(a) for a in node.arguments)
        name = self.visit(root)
        from src.semantic.many_dims import walk_sequence
        walk = ', '.join([str(k) for k in walk_sequence(ndims, order)])      # [arrays] order (D.148)
        call = (f'{name} = {helper}({name}, fusion_dim_{root.name}, {ndims}, {which}, {count}, '
                f'(int[]){{{walk}}}, {self._where(node)})')
        return self.checked_code(call, None)

    def _grid_expand_helper(self, element) -> str:
        T = self.map_type(element)
        name = f'fusion_grid_expand_{T.replace("*", "p").replace(" ", "_")}'
        helpers = self.__dict__.setdefault('grid_helpers', {})
        if name in helpers:
            return name
        fill = self._grid_fill(element)
        helpers[name] = [
            f'static {T}* {name}({T}* old, int* dims, int nd, int which, int n, const int* walk, const char* where) {{',
            '    if (which < 0 || which >= nd) { fusion_fail(FUSION_KIND_IndexError, where, '
            '"expand: an array of %d dimensions has no dimension %d", nd, which); return old; }',
            '    if (n < 1) { fusion_fail(FUSION_KIND_IndexError, where, "expand by %d - it grows by 1 or more", n); '
            'return old; }',
            '    int od[3] = {1, 1, 1}, nw[3] = {1, 1, 1}, os[3] = {0, 0, 0}, ns[3] = {0, 0, 0};',
            '    for (int k = 0; k < nd; k++) { od[k] = dims[k]; nw[k] = dims[k]; }',
            '    nw[which] += n;',
            '    int so = 1, sn = 1;              /* the last dimension walked steps 1 ([arrays] order) */',
            '    for (int i = nd - 1; i >= 0; i--) { int k = walk[i]; os[k] = so; ns[k] = sn; so *= od[k]; sn *= nw[k]; }',
            f'    {T}* fresh = ({T}*)fusion_alloc(sizeof({T}) * (size_t)nw[0] * nw[1] * nw[2]);',
            '    for (int a = 0; a < nw[0]; a++) for (int b = 0; b < nw[1]; b++) for (int c = 0; c < nw[2]; c++) {',
            '        int to = a * ns[0] + b * ns[1] + c * ns[2];',
            '        if (a < od[0] && b < od[1] && c < od[2]) fresh[to] = old[a * os[0] + b * os[1] + c * os[2]];',
            f'        else fresh[to] = {fill};',
            '    }',
            '    fusion_dealloc(old);',
            '    for (int k = 0; k < nd; k++) dims[k] = nw[k];',
            '    return fresh;',
            '}', '']
        return name

    def grid_helper_lines(self) -> list:
        lines = [line for helper in getattr(self, 'grid_helpers', {}).values() for line in helper]
        return ['// Growable arrays of many dimensions: expand (Task 45.12d)'] + lines if lines else []

    def _many_dims_to_list(self, node) -> str:
        """`cube.toList()` (45.11): one loop per open dimension, the outer first; a List made at each
        level and added to the one above; the values copied (deep, as an array's toList)."""
        root, slots, full, steps, order = node.dims_to_list
        kinds = [node.inferred_type]
        for _ in order[1:]:
            kinds.append(kinds[-1].element_type)
        names = [self.list_c_name(k) for k in kinds]
        element = kinds[-1].element_type
        counters = [f'fusion_t{j}' for j in range(len(order))]
        fixed = self._slot_position(slots, full, steps, node)
        position = ' + '.join(['fusion_off'] + [c if steps[k] == 1 else f'{c} * {steps[k]}'
                                                for c, k in zip(counters, order)])
        value = f'{self.visit(root)}[{position}]'
        if self.is_managed(element):
            value = self.clone_code(element, value)
        parts = [f'__extension__ ({{ int fusion_off = {fixed};']
        parts.append(f'{names[0]} fusion_l0 = {names[0]}_new();')
        for j, k in enumerate(order):
            parts.append(f'for (int {counters[j]} = 0; {counters[j]} < {full[k]}; {counters[j]}++) {{')
            if j + 1 < len(order):
                parts.append(f'{names[j + 1]} fusion_l{j + 1} = {names[j + 1]}_new();')
        add = f'{names[-1]}_add(fusion_l{len(order) - 1}, {value});'
        if self.is_class_type(element) or isinstance(element, EnumType):
            # D.152: a null slot is skipped - a column all null stays an empty List (the shape kept)
            empty = 'FUSION_ENUM_NULL' if isinstance(element, EnumType) else 'NULL'
            add = f'if ({self.visit(root)}[{position}] != {empty}) {add}'
        parts.append(add)
        for j in reversed(range(len(order))):
            parts.append('}')
            if j > 0:
                parts.append(f'{names[j - 1]}_add(fusion_l{j - 1}, fusion_l{j});')
        parts.append('fusion_l0; })')
        # the call that asked for it holds the new List in a temporary when nothing takes it over
        # (visit_CallExpr) - held here as well it was freed twice (found by 45.6's truth table)
        return ' '.join(parts)

    _DIM_NAMES = (('row', 'rows'), ('column', 'columns'), ('sheet', 'depth'))

    def _index_dim_code(self, code, size, where, dim: int) -> str:
        """One index of an array of 2 or 3 dimensions checked - its error names the dimension."""
        one, many = self._DIM_NAMES[dim]
        return f'fusion_index_dim({code}, {size}, {where}, "{one}", "{many}")'

    def visit_HeldIndex(self, node) -> str:
        return node.c_name           # an index worked out once, or a loop's counter (45.12b)

    def _many_dims_loop(self, node: ForStmt) -> str:
        """`foreach (int[][] sheet in cube)` (45.12b): the indices the view fixes worked out once,
        then a loop over its outer open dimension. The loop variable is a view (no C variable - its
        slots are positions in the root) or, on the last level, each value (a copy for strings)."""
        held, counter = node.dims_loop[:2]
        where = self._where(node)
        self.emit('{')
        self.indent()
        self.push_scope('block')
        for h in held:
            code = self.checked_code(self._index_dim_code(self.visit(h.value), h.size, where, h.dim), 'int')
            self.emit_line(f'int {h.c_name} = {code}')
        i = counter.c_name
        self.emit(f'for (int {i} = 0; {i} < {counter.size}; {i}++) {{')
        self.indent()
        self.push_scope('loop')
        self.push_scope('block')
        item = getattr(node, 'dims_item', None)
        if item is not None:
            root, slots, full, steps = item
            element = root.inferred_type.element_type
            code = f'{self.visit(root)}[{self._slot_position(slots, full, steps, node)}]'
            value = self.copy_code(element, code) if self.is_managed(element) else code
            self.emit_line(f'{self.map_type(element)} {node.variable} = {value}')
            self.register_owned(node.variable, element, node.location)
        self.visit(node.body)
        self.pop_scope()
        self.pop_scope()
        self.dedent()
        self.emit('}')
        self.pop_scope()
        self.dedent()
        self.emit('}')
        return ''

    def _view_copy_code(self, node) -> None:
        """`int[][] sheet = cube[][][3]` (45.12b, D.149): a new array, filled by loops over the open
        dimensions - numbers and strings copied, objects shared, `byVal` copies them too."""
        root, slots, full, steps, target, by_val = node.view_copy
        element = node.var_type.element_type
        managed = self.is_managed(element)
        name = node.name
        self.emit_line(f'{self.map_type(element)} {name}[{node.var_type.size}] = {{0}}')
        self.emit('{')
        self.indent()
        open_dims = [k for k, s in enumerate(slots) if s is None]
        counters = [f'fusion_c{j}' for j in range(len(open_dims))]
        for j, k in enumerate(open_dims):
            self.emit(f'for (int {counters[j]} = 0; {counters[j]} < {full[k]}; {counters[j]}++) {{')
            self.indent()
        source = f'{self.visit(root)}[{self._slot_position(slots, full, steps, node, zip(counters, [steps[k] for k in open_dims]))}]'
        if managed:
            source = self.clone_code(element, source) if by_val else self.copy_code(element, source)
        spot = ' + '.join(c if s == 1 else f'{c} * {s}' for c, s in zip(counters, target))
        self.emit_line(f'{name}[{spot}] = {source}')
        for _ in open_dims:
            self.dedent()
            self.emit('}')
        self.dedent()
        self.emit('}')

    def visit_NamedArgument(self, node: NamedArgument) -> str:
        """A named argument's C code is its value's - normally codegen reads the values from
        CallExpr.resolved_arguments, already in parameter order (Task 18.2.2)."""
        return self.visit(node.value)

    def visit_MemberExpr(self, node: MemberExpr) -> str:
        """Generate C code for struct field access: point.x (Task 18.2.1)

        Valid as both an rvalue and an assignment lvalue.
        """
        if getattr(node, 'length_call', None) is not None:
            return self.visit(node.length_call)       # x.length, x.len (Task 30.8)
        if getattr(node, 'string_max', None) is not None:     # name.maxLength - its own limit, 0 none (71.1b)
            if node.string_max == 'none':
                return 'FUSION_DEFAULT_UNIT' if node.member == 'unit' else '0'
            held = self.visit(node.object)
            return {'maxLength': f'({held}).maxSize', 'unit': f'fusion_str_unit({held})',      # 71.1d (D.312, D.314)
                    'maxChars': f'fusion_str_maxChars({held})', 'maxBytes': f'fusion_str_maxBytes({held})'}[node.member]
        if getattr(node, 'string_encoding', None) is not None:  # name.encoding - its own, else the project's (71.2)
            return f'fusion_str_encoding({self.visit(node.object)})' if node.string_encoding == 'own' \
                else 'FUSION_DEFAULT_ENCODING'
        if getattr(node, 'static_read', None) is not None:
            return self.visit(node.static_read)       # ship.MAX_CREW - the class's static (68.2)
        if getattr(node, 'fusion_type_value', None) is not None:
            return self.fusion_type_code(*node.fusion_type_value)     # FusionType.INT.max (47.4)
        if getattr(node, 'enum_field', None):
            return self.enum_field_code(node)         # p.mass, EARTH.id - the enum's static table (47.3)
        if getattr(node, 'number_constant', None):    # Double.MAX, Float.NAN - GCC's own constants (47.9e)
            kind, name = node.number_constant
            p = 'DBL' if kind == 'double' else 'FLT'
            f = '' if kind == 'double' else 'f'
            return {'MAX': f'__{p}_MAX__', 'MIN': f'(-__{p}_MAX__)', 'EPSILON': f'__{p}_EPSILON__',
                    'INFINITY': f'__builtin_inf{f}()', 'NAN': f'__builtin_nan{f}("")'}[name]
        if getattr(node, 'dims_value', None) is not None:
            return str(node.dims_value)               # m.rows, m.length - known while compiling (45.12a)
        if getattr(node, 'self_view', False):
            return self.visit(node.object)            # e.Employee is e itself (Task 32.8)
        if getattr(node, 'money_field', None):
            # m.value / m.scale read in place; m.currency / m.symbol as new text (47.2)
            code = self.visit(node.object)
            if node.money_field == 'value':
                return f'({code}).value'
            if node.money_field == 'scale':
                return f'((int)({code}).scale)'
            made = f'fusion_money_{node.money_field}({code})'
            if id(node) in self.consumed:
                return made
            return self.fresh_temporary(made, PrimitiveType(location=node.location, name='string'))
        object_type = getattr(node.object, 'inferred_type', None)
        if type(object_type).__name__ == 'ErrorType' and node.member == 'kind':
            return f'fusion_error_kind_text({self.visit(node.object)})'   # err.kind (26.10)
        if type(object_type).__name__ == 'ErrorType' and node.member == 'stackTrace':
            return f'{self.visit(node.object)}.trace'                     # err.stackTrace = err.trace (67.1)
        if type(object_type).__name__ == 'ErrorType' and object_type.declaration is not None \
                and node.member not in ('message', 'code', 'where', 'trace'):
            return self.error_field_code(node)    # err.path (Task 26.9)
        if self.is_class_type(object_type):
            # an object's field - through its pointer; null is a NullError (Task 32.10b)
            code = self.visit(node.object)
            if not (isinstance(node.object, IdentifierExpr) and node.object.name == 'this'):
                code = self.object_needed(code, object_type, node)
            return f'{code}->{self._field_name(node.member)}'
        return f'{self.visit(node.object)}.{self._field_name(node.member)}'

    def visit_ObjectMakeExpr(self, node) -> str:
        """A constructor's new object: fields at their defaults, count 1 (Task 32.10b)."""
        return f'fusion_make_{self._struct_c_name(node.inferred_type)}()'

    # _FORMAT_SPECIFIERS, _format_specifier_for_expr, _generate_print_call,
    # visit_InterpolatedStringExpr, _generate_interpolated_print,
    # _build_interpolation_format: see RuntimeLoweringMixin (c_runtime.py)

    # ========================================================================
    # Statement Visitors
    # ========================================================================

    def visit_ExpressionStmt(self, node: ExpressionStmt) -> str:
        """Generate C code for expression statement.

        Args:
            node: Expression statement node

        Returns:
            Empty string (code emitted directly)
        """
        if getattr(node.expression, 'set_storage', False):
            return ''              # m.setStorage(FLAT) - how it is stored, decided while compiling (45.15)
        if getattr(node, 'go', False):
            self.go_code(node)     # go f(...) - a thread runs the call (42.52b)
            return ''
        expr_code = self.visit(node.expression)
        self.emit_line(expr_code)
        return ''

    def visit_VarDeclStmt(self, node: VarDeclStmt) -> str:
        """Generate C code for variable declaration.

        Args:
            node: Variable declaration node

        Returns:
            Empty string (code emitted directly)
        """
        # A const string (or string-holding) variable is still freed when its block ends,
        # which C's const would forbid - Fusion's own const check already prevents changes
        # a const with a set-up block (form B, Task 32.2d) is changed by it first
        const_keyword = 'const ' if node.is_const and not self.is_managed(node.var_type) \
            and not getattr(node, 'has_setup', False) else ''
        try:
            if getattr(node, 'is_service', False):
                self.service_declaration(node)        # service int hits = 0 (42.52c)
                return ''
            if node.error_name or getattr(node, 'capture_only', False):
                self.capture_declaration(node)        # T x, Error err = f() (Task 26)
                return ''
            return self._var_decl_code(node, const_keyword)
        finally:
            self.register_owned(node.name, node.var_type, node.location)

    def _var_decl_code(self, node: VarDeclStmt, const_keyword: str) -> str:
        """Emit a variable declaration (see visit_VarDeclStmt)."""
        managed = self.is_managed(node.var_type)

        if getattr(node, 'view_copy', None) is not None:
            self._view_copy_code(node)                 # int[] row = m[1] - a copy (45.12b)
            return ''
        if getattr(node, 'grid_start', None) is not None:
            self._grid_declaration(node)               # int:[2][3] g - on the heap (45.12d)
            return ''
        if isinstance(node.var_type, ArrayType):
            # C array declarator puts the size after the name: `int arr[3]`, not `int[3] arr`
            elem_c_type = self.map_type(node.var_type.element_type)
            size = node.var_type.size
            if size is None:
                raise NotImplementedError(
                    f"Internal compiler error: array '{node.name}' at {node.location} has "
                    "no resolved size - semantic analysis must resolve every array's size "
                    "before code generation."
                )
            if getattr(node.var_type, 'heap_block', False):
                self._heap_block_declaration(node, elem_c_type, size, managed)
                return ''
            if getattr(node, 'array_from', None) is not None:
                # int[2][3] n = m (45.12e, D.025): the slots copied - a string copied, an object one
                # more holder (m can't be used after); byVal m: objects copied too
                source, deep = node.array_from
                element = node.var_type.element_type
                slot = f'{self.visit(source)}[fusion_i]'
                value = (self.clone_code(element, slot) if deep else self.copy_code(element, slot)) \
                    if managed else slot
                self.emit_line(f'{elem_c_type} {node.name}[{size}]')
                self.emit_line(f'for (int fusion_i = 0; fusion_i < {size}; fusion_i++) {node.name}[fusion_i] = {value}')
            elif self._returns_array(node.initializer):
                # int[3] a = make() - declared, then the returned array is copied in
                # (Task 18.2.4). Strings start as "" first, since the copy frees the old ones
                wrapper = self.array_wrapper_name(node.initializer.inferred_type)
                if managed:
                    self.emit_line(f'{elem_c_type} {node.name}[{size}] = '
                                   f'{self._default_value_code(node.var_type)}')
                else:
                    self.emit_line(f'{elem_c_type} {node.name}[{size}]')
                self.consumed.add(id(node.initializer))
                self.emit_line(f'{wrapper}_copy({node.name}, {self.visit(node.initializer)})')
            elif node.initializer:
                init_code = self.owned_value(node.initializer, node.var_type)
                self.emit_line(f'{const_keyword}{elem_c_type} {node.name}[{size}] = {init_code}')
            elif self._is_zero_safe(node.var_type.element_type):
                # Zero-initialize, matching Fusion's existing "uninitialized = 0" convention
                # for scalars ({0} zero-fills every element in C, not just the first)
                self.emit_line(f'{const_keyword}{elem_c_type} {node.name}[{size}] = '
                               f'{self._zero_initializer(node.var_type)}')
            elif size <= self._INLINE_DEFAULTS_LIMIT:
                # Strings (and structs with strings or defaults) need each element set - a
                # zero string is a NULL pointer, not "" (Task 18.2.3)
                self.emit_line(f'{const_keyword}{elem_c_type} {node.name}[{size}] = '
                               f'{self._default_value_code(node.var_type)}')
            else:
                # Too many elements to spell out - fill them in a loop
                element = self._default_value_code(node.var_type.element_type)
                self.emit_line(f'{elem_c_type} {node.name}[{size}]')
                self.emit(f'for (int fusion_i = 0; fusion_i < {size}; fusion_i++) {{')
                self.indent()
                self.emit_line(f'{node.name}[fusion_i] = {element}')
                self.dedent()
                self.emit('}')
            return ''

        c_type = self.map_type(node.var_type)
        name = node.name

        # A struct declared without a value starts with every field at its default, or zero
        # (Task 18.2.1)
        if isinstance(node.var_type, StructType) and not node.initializer \
                and not self.is_class_type(node.var_type):      # an object starts as null
            struct = node.var_type.declaration
            init_code = self._struct_initializer(struct, [None] * len(struct.fields))
            self.emit_line(f'{const_keyword}{c_type} {name} = {init_code}')
            return ''

        if node.initializer:
            init_code = self.owned_value(node.initializer, node.var_type)
            self.emit_line(f'{const_keyword}{c_type} {name} = {init_code}')
        elif managed or isinstance(node.var_type, EnumType):
            # A string declared without a value is "" (it used to be an uninitialized
            # pointer); an enum is its first value (Task 25.2)
            self.emit_line(f'{c_type} {name} = {self._default_value_code(node.var_type)}')
        elif isinstance(node.var_type, PrimitiveType) and node.var_type.name != 'void':
            # A number, bool or char declared without a value is 0 / false - never whatever was in memory
            self.emit_line(f'{const_keyword}{c_type} {name} = {self._default_value_code(node.var_type)}')
        else:
            self.emit_line(f'{const_keyword}{c_type} {name}')

        return ''

    def known_encoding(self, code: str, node) -> str:
        """An Encoding given to a string helper - checked to be Fusion's own when the program extends Encoding (71.3)."""
        if not getattr(self, 'encoding_extended', False):
            return code
        return f'fusion_encoding_known({code}, {self._where(node)})'

    def visit_AssignmentStmt(self, node: AssignmentStmt) -> str:
        """Generate C code for assignment statement.

        Args:
            node: Assignment statement node

        Returns:
            Empty string (code emitted directly)
        """
        if getattr(node, 'string_encoding_set', False):  # name.encoding = Encoding.ASCII - checked (71.2)
            self.emit_line(self.checked_code(f'fusion_str_set_encoding(&{self.visit(node.target.object)}, '
                                             f'{self.visit(node.value)}, {self._where(node)})', None))
            return ''
        if getattr(node, 'string_unit_set', False):      # name.unit = SizeUnit.Bytes - checked (71.1d, D.312)
            self.emit_line(self.checked_code(f'fusion_str_set_unit(&{self.visit(node.target.object)}, '
                                             f'{self.visit(node.value)}, {self._where(node)})', None))
            return ''
        if getattr(node, 'string_limit_set', False) and getattr(node, 'from_signature', None):
            # string code { maxLength = 8 } - the argument checked as it arrives (71.1c, D.311)
            self.emit_line(self.checked_code(f'fusion_param_limit(&{self.visit(node.target.object)}, '
                                             f'{self.visit(node.value)}, "{node.from_signature}", '
                                             f'{self._where(node)})', None))
            return ''
        if getattr(node, 'string_limit_set', False):    # name.maxLength = 50 - checked (71.1b, D.294)
            self.emit_line(self.checked_code(f'fusion_str_set_limit(&{self.visit(node.target.object)}, '
                                             f'{self.visit(node.value)}, {self._where(node)})', None))
            return ''
        # m.currency = "ZAR", m.symbol = "R", m.scale = 2, m.value = 100 - checked (47.2)
        if isinstance(node.target, MemberExpr) and getattr(node.target, 'money_field', None):
            field = node.target.money_field
            holder = self.visit(node.target.object)
            value = self.visit(node.value)
            if field == 'value':
                self.emit_line(f'({holder}).value = {value}')
            else:
                self.emit_line(self.checked_code(f'fusion_money_set_{field}(&({holder}), {value}, {self._where(node)})', None))
            return ''
        # b[i] = v - edits the bytes in place, bounds-checked (Task 18.3.8)
        if isinstance(node.target, IndexExpr) and self._is_bytes(node.target.array):
            put = (f'fusion_bytes_put(&{self.visit(node.target.array)}, '
                   f'{self.visit(node.target.index)}, {self.visit(node.value)}, {self._where(node)})')
            self.emit_line(self.checked_code(put, None))   # out of range: an error (Task 26.4)
            return ''
        # s[i] = c - one character of a stored string, in place (Task 29.1)
        if isinstance(node.target, IndexExpr) and self._is_string(node.target.array):
            text = node.target.array
            text_code = self.list_lvalue(text) if self.goes_through_list(text) else self.visit(text)
            limit = getattr(node, 'put_limit', None) or 0       # maxLength / fixed(n), in bytes only (71.1b, 71.1d)
            encoding = 0
            if limit == 'own':                                  # and its encoding (71.2)
                limit, encoding = f'(fusion_str_unit({text_code}) == 1 ? ({text_code}).maxSize : 0)', \
                    f'({text_code}).encoding'
            elif getattr(self, 'size_unit', 'characters') != 'bytes':
                limit = 0                                       # fixed(n) in characters: one for one keeps the count
            put = (f'fusion_str_put(&{text_code}, {self.visit(node.target.index)}, '
                   f'{self.visit(node.value)}, {limit}, {encoding}, {self._where(node)})')
            self.emit_line(self.checked_code(put, None))
            return ''

        # target is an lvalue-producing expression - IdentifierExpr ("x") or IndexExpr
        # ("arr[i]") - both generate valid C lvalue syntax via their own visitor; through a
        # list element (xs[1] = 5, grid[1][0] = 9) it is a pointer to the element (18.5.1)
        if self.goes_through_list(node.target):
            target_code = self.list_lvalue(node.target)
        else:
            target_code = self.visit(node.target)

        # D.139 (52.10): a List / Map never holds null - a null object set into one is refused
        holder = getattr(getattr(node.target, 'array', None), 'inferred_type', None) \
            if isinstance(node.target, IndexExpr) else None
        held = getattr(holder, 'element_type', None) or getattr(holder, 'value_type', None)
        if type(holder).__name__ in ('ListType', 'MapType') and not getattr(holder, 'array_form', False) and \
                isinstance(node.value, (IdentifierExpr, MemberExpr)) and \
                (self.is_class_type(held) or type(held).__name__ == 'EnumType'):
            empty = 'FUSION_ENUM_NULL' if type(held).__name__ == 'EnumType' else 'NULL'
            kind = 'List' if type(holder).__name__ == 'ListType' else 'Map'
            self.emit_line(self.checked_code(
                f'if (({self.visit(node.value)}) == {empty}) fusion_null_fail({self._where(node)}, '
                f'"a {kind} never holds null (D.139)")', None))

        replace = getattr(node, 'many_replace', None)
        if replace in ('grid_values', 'grid_array'):
            # g = [[...]] / g = n on the heap (45.12e part 3b): a new block of the new sizes filled
            # first, then the old slots and block freed, the sizes set
            kind = node.target.inferred_type
            element = kind.element_type
            T = self.map_type(element)
            total = 1
            for size in node.grid_new:
                total *= size
            if replace == 'grid_values':
                fill = ' '.join([f'fusion_new[{i}] = {self.owned_value(v, element)};'
                                for i, v in enumerate(node.value.elements)])
            else:
                source, deep = node.array_from
                slot = f'{self.visit(source)}[fusion_i]'
                value = (self.clone_code(element, slot) if deep else self.copy_code(element, slot)) \
                    if self.is_managed(element) else slot
                fill = f'for (int fusion_i = 0; fusion_i < {total}; fusion_i++) fusion_new[fusion_i] = {value};'
            sizes = ' '.join(f'fusion_dim_{node.target.name}[{k}] = {s};' for k, s in enumerate(node.grid_new))
            free = ' '.join(self.free_lines(kind, target_code))
            self.emit(f'{{ {T}* fusion_new = ({T}*)fusion_alloc(sizeof({T}) * {total}); {fill} {free} '
                      f'{target_code} = fusion_new; {sizes} }}')
            return ''
        if replace in ('values', 'array'):
            # m = [[...]] / m = n / m = byVal n (45.12e): the new slots made first, then the old ones
            # freed and replaced - so m = m is safe
            kind = node.target.inferred_type
            element = kind.element_type
            c_type = self.map_type(element)
            managed = self.is_managed(element)
            if replace == 'values':
                fill = f'{c_type} fusion_new[{kind.size}] = {self.owned_value(node.value, kind)};'
            else:
                source, deep = node.array_from
                slot = f'{self.visit(source)}[fusion_i]'
                value = (self.clone_code(element, slot) if deep else self.copy_code(element, slot)) \
                    if managed else slot
                fill = (f'{c_type} fusion_new[{kind.size}]; '
                        f'for (int fusion_i = 0; fusion_i < {kind.size}; fusion_i++) fusion_new[fusion_i] = {value};')
            free = ' '.join(self.free_lines(element, f'{target_code}[fusion_i]')) if managed else ''
            self.emit(f'{{ {fill} for (int fusion_i = 0; fusion_i < {kind.size}; fusion_i++) '
                      f'{{ {free} {target_code}[fusion_i] = fusion_new[fusion_i]; }} }}')
            return ''

        # A whole array replaced by one a function returned: moved in (Task 18.2.4)
        if self._returns_array(node.value):
            wrapper = self.array_wrapper_name(node.value.inferred_type)
            self.consumed.add(id(node.value))
            self.emit_line(f'{wrapper}_copy({target_code}, {self.visit(node.value)})')
            return ''

        # Replacing a stored string (or string-holding struct): the new value is made first,
        # then the old one is freed (Task 18.3.1). The target's type decides: a Circle or a
        # List may go into a Shape or a Collection variable (Tasks 32.5a, 32.6, 32.7)
        value_type = getattr(node.value, 'inferred_type', None)
        target_type = getattr(node.target, 'inferred_type', None)
        if self.is_class_type(target_type) and self.is_managed(value_type):
            value_type = target_type
        if self.is_managed(value_type):
            self.emit(self.set_code(value_type, target_code,
                                    self.owned_value(node.value, value_type)))
            return ''

        value_code = self.visit(node.value)

        self.emit_line(f'{target_code} = {value_code}')
        return ''

    def visit_ReturnStmt(self, node: ReturnStmt) -> str:
        """Generate C code for return statement.

        Args:
            node: Return statement node

        Returns:
            Empty string (code emitted directly)
        """
        return_type = getattr(self, 'current_return_type', None)
        if getattr(node, 'raises', False):
            # `return Error(...)`: the function fails - its values are freed and the error
            # goes on to the caller (Task 26)
            self.emit_line(self.raise_code(node.value))
            self.emit_finally_for_exit('function', error_pending=True)   # Task 26.3
            self.flush_temps()
            self.emit_frees(self.owned_in_scopes('function'))
            for line in self._fail_action(self.fail_targets[0]):
                self.emit(line)
            return ''
        value_code = None
        if node.value and isinstance(return_type, ArrayType):
            # Returned inside the hidden wrapper struct (Task 18.2.4): a literal fills it
            # directly, another call's result already is one, anything else is copied in
            wrapper = self.array_wrapper_name(return_type)
            if isinstance(node.value, ArrayLiteralExpr):
                value_code = f'({wrapper}){{{self.owned_value(node.value, return_type)}}}'
            elif self._returns_array(node.value):
                self.consumed.add(id(node.value))
                value_code = self.visit(node.value)
            else:
                value_code = f'{wrapper}_from({self.visit(node.value)})'
        owned = self.owned_in_scopes('function') if hasattr(self, 'cleanup_scopes') else []
        leaves_finally = any(True for _ in getattr(self, 'finally_stack', None) or [])
        if node.value is not None and value_code is None:
            moved = self._returned_local(node.value, owned, leaves_finally)
            if moved is not None:
                # `return mine` - a local of this function, never used again: handed to the
                # caller as it is - no copy, no counting, and it isn't freed (Task 32.10e)
                value_code = moved
                owned = [entry for entry in owned if entry[0] != moved]
            else:
                # The caller owns the returned value: a string is copied out (Task 18.3.1)
                value_code = self.owned_value(node.value, return_type)

        # Leaving the function: this statement's temporaries and every owned variable in
        # the function are freed first - after the returned value is safely computed
        if not owned and not self.has_pending_temps() and not leaves_finally:
            self.emit_line(f'return {value_code}' if value_code is not None else self._bare_return())
            return ''
        if value_code is None:
            self.flush_temps()
            self.emit_finally_for_exit('function')   # a try being left runs its finally (26.3)
            self.emit_frees(owned)
            self.emit_line(self._bare_return())
            return ''
        result = self._declare_temp('ret', self.return_c_type(return_type))
        self.emit_line(f'{result} = {value_code}')
        self.flush_temps()
        self.emit_finally_for_exit('function')
        self.emit_frees(owned)
        self.emit_line(f'return {result}')
        return ''

    def _returned_local(self, value, owned: list, leaves_finally: bool):
        """The C name of a local variable being returned that can be moved: one this function
        owns (not a parameter or module variable - a constructor's `this` is one of its
        locals), with no finally to run in between (it could still change it). None otherwise."""
        if leaves_finally or not isinstance(value, IdentifierExpr):
            return None
        name = self.visit(value)
        return name if any(entry[0] == name for entry in owned) else None

    def _bare_return(self) -> str:
        """`return` with no value: in `void main` it is `return 0` - C's main returns an int
        (found by the self-hosted compiler, Task 28.2)."""
        targets = getattr(self, 'fail_targets', None)
        if targets and targets[0].get('kind') == 'function' and targets[0].get('main'):
            return 'return 0'
        return 'return'

    def set_module_variables(self, main) -> None:
        """At the start of main: each module variable gets its value, in the order written
        (Task 44.1). Those owning memory (strings, lists, ...) belong to main's outermost scope,
        so they are freed however main ends - the leak check covers them."""
        for decl in getattr(self, 'module_variables', []):
            c_name = self.global_names[decl.name]
            if isinstance(decl.var_type, ArrayType):
                if decl.initializer is not None:
                    element = self.map_type(decl.var_type.element_type)
                    self.emit_line(f'memcpy({c_name}, ({element}[]){self.visit(decl.initializer)}, '
                                   f'sizeof {c_name})')
                continue
            if decl.initializer is not None:
                target = IdentifierExpr(location=decl.location, name=decl.name,
                                        inferred_type=decl.var_type)
                self.visit(AssignmentStmt(location=decl.location, target=target,
                                          value=decl.initializer))
            else:
                self.emit_line(f'{c_name} = {self._default_value_code(decl.var_type)}')
            for setting in getattr(decl, 'string_settings', None) or []:   # { maxLength = 8 } (71.1c, D.310)
                self.visit(setting)
            self.register_owned(c_name, decl.var_type, decl.location)

    @staticmethod
    def _returns_array(expr) -> bool:
        """True for a call to a function returning an array - whose C value is the hidden
        wrapper struct, not an array (Task 18.2.4)."""
        return isinstance(expr, CallExpr) and isinstance(expr.inferred_type, ArrayType)

    def visit_IfStmt(self, node: IfStmt) -> str:
        """Generate C code for if statement.

        Args:
            node: If statement node

        Returns:
            Empty string (code emitted directly)
        """
        decided = getattr(node, 'decided', None)
        if decided is not None:                # a setting decided it while compiling - one branch built (61.4)
            branch = node.then_branch if decided else node.else_branch
            if branch is not None:
                self.emit('{')
                self.indent()
                self.visit(branch)
                self.dedent()
                self.emit('}')
            return ''
        condition = self._settled_condition(self.visit(node.condition))
        self.emit(f'if ({condition}) {{')
        self.indent()

        # Then branch
        self.visit(node.then_branch)

        # Else branch
        if node.else_branch:
            self.dedent()
            self.emit('} else {')
            self.indent()
            self.visit(node.else_branch)

        self.dedent()
        self.emit('}')

        return ''

    def visit_WhileStmt(self, node: WhileStmt) -> str:
        """Generate C code for while loop.

        Args:
            node: While statement node

        Returns:
            Empty string (code emitted directly)
        """
        condition = self.visit(node.condition)
        if self.has_pending_temps():
            # The condition made temporary strings: evaluate it at the top of each pass,
            # free them, then decide (Task 18.3.1)
            self.emit('while (1) {')
            self.indent()
            settled = self._settled_condition(condition)
            self.emit(f'if (!({settled})) break;')
        else:
            self.emit(f'while ({condition}) {{')
            self.indent()

        self.push_scope('loop')
        self.visit(node.body)
        self.pop_scope()

        self.dedent()
        self.emit('}')

        return ''

    def visit_ForStmt(self, node: ForStmt) -> str:
        """Generate C code for for loop.

        Args:
            node: For statement node

        Returns:
            Empty string (code emitted directly)
        """
        if getattr(node, 'dims_loop', None) is not None:
            return self._many_dims_loop(node)      # over 2 or 3 dimensions (45.12b)
        # for x in xs - a List or an array (Task 18.5.1)
        if getattr(node, 'element_type', None) is not None:
            return self._for_each(node)
        if getattr(node.iterable, 'range_kind', None) is not None:
            return self.decimal_range_loop(node)    # 0.5...2.5 step 0.5 - decimals and money (47.6)

        # Note: The parser creates ForStmt with variable as a string
        # and iterable as a CallExpr to 'range'

        # For MVP, assume iterable is a range() call
        # Extract start, end, step from range() arguments
        if isinstance(node.iterable, CallExpr):
            callee = node.iterable.callee
            if isinstance(callee, IdentifierExpr) and callee.name == 'range':
                args = node.iterable.arguments

                # range(end) or range(start, end) or range(start, end, step)
                if len(args) == 1:
                    start = '0'
                    end = self.visit(args[0])
                    step = '1'
                elif len(args) == 2:
                    start = self.visit(args[0])
                    end = self.visit(args[1])
                    step = '1'
                elif len(args) >= 3:
                    start = self.visit(args[0])
                    end = self.visit(args[1])
                    step = self.visit(args[2])
                else:
                    # Default fallback
                    start = '0'
                    end = '10'
                    step = '1'
            else:
                # Not a range call - fallback
                start = '0'
                end = '10'
                step = '1'
        else:
            # Not a call expression - fallback
            start = '0'
            end = '10'
            step = '1'

        var_name = node.variable

        # A step from a value is checked while running - 0 would never end (33.2g, D.170); a
        # written one was checked by the compiler
        written = isinstance(node.iterable, CallExpr) and len(node.iterable.arguments) >= 3 \
            and self.constant_value(node.iterable.arguments[2]) is not None
        if step != '1' and not written:
            step = self.checked_code(f'fusion_range_step({step}, {self._where(node)})', 'int')

        # Bounds that made temporary strings are worked out (once) first (Task 18.3.1)
        if self.has_pending_temps():
            start, end, step = (self._settled_value(code, 'int') for code in (start, end, step))

        # The end and the step are worked out once, before the first turn (as Python's range) - a
        # written one stays in place; a negative step counts down - while above the end (33.2g)
        args = node.iterable.arguments if isinstance(node.iterable, CallExpr) else []
        end_node = args[0] if len(args) == 1 else (args[1] if len(args) >= 2 else None)
        written_end = end_node is None or self.constant_value(end_node) is not None
        written_step = 1 if len(args) < 3 else self.constant_value(args[2])
        hoisted = []
        self.temp_count = getattr(self, 'temp_count', 0) + 1
        if not written_end:
            hoisted.append(f'int fusion_end_{self.temp_count} = {end};')
            end = f'fusion_end_{self.temp_count}'
        if written_step is None:
            hoisted.append(f'int fusion_step_{self.temp_count} = {step};')
            step = f'fusion_step_{self.temp_count}'
        # `a...b` includes its end (33.2f); range(a, b) leaves it out
        up, down = ('<=', '>=') if getattr(node.iterable, 'inclusive', False) else ('<', '>')
        if written_step is None:
            test = f'{step} > 0 ? {var_name} {up} {end} : {var_name} {down} {end}'
        else:
            test = f'{var_name} {up if written_step > 0 else down} {end}'
        if hoisted:
            self.emit('{')
            self.indent()
            for line in hoisted:
                self.emit(line)
        self.emit(f'for (int {var_name} = {start}; {test}; {var_name} += {step}) {{')
        self.indent()

        self.push_scope('loop')
        self.visit(node.body)
        self.pop_scope()

        self.dedent()
        self.emit('}')
        if hoisted:
            self.dedent()
            self.emit('}')

        return ''

    def _for_each(self, node: ForStmt) -> str:
        """`for x in xs` over a List or an array (Task 18.5.1): x is each element in turn - a
        copy for strings and other managed values, freed at the end of each pass, so the
        body may change the list safely. A list made just for the loop is freed after it."""
        iterable, element = node.iterable, node.element_type
        iterable_type = iterable.inferred_type
        collected = getattr(node, 'collected', None)       # a class's Collection<X> (32.4)
        if collected is not None:
            iterable_type = collected[0]
        watched = None
        self.temp_count = getattr(self, 'temp_count', 0) + 1
        n = self.temp_count
        index = f'fusion_i_{n}'
        self.emit('{')
        self.indent()
        self.push_scope('block')
        if isinstance(iterable_type, (ListType, MapType)):
            list_c = self.map_type(iterable_type)
            if getattr(node, 'jagg_columns', False):
                # a jagged array, columns first (45.15, D.163): a new array per column, from the rows
                # long enough for it - gathered for the loop, freed after it
                helper = self.jagg_columns_helper(list_c, element)
                self.emit_line(f'{list_c} fusion_iter_{n} = {helper}({self.visit(iterable)})')
                self.register_owned(f'fusion_iter_{n}', iterable_type)
                source = f'fusion_iter_{n}->'
            elif collected is not None:
                # its iterator() gives the items, gathered into a List for the loop (32.4)
                helper = self.collect_helper(list_c, collected[1], element)
                # a null collection object is a NullError, as `.` on it is (Rule 4b)
                needed = self.object_needed(self.visit(iterable), iterable.inferred_type, iterable)
                self.emit_line(f'{list_c} fusion_iter_{n} = {helper}((void*)({needed}))')
                self.register_owned(f'fusion_iter_{n}', iterable_type)
                source = f'fusion_iter_{n}->'
            elif isinstance(iterable, (IdentifierExpr, MemberExpr, IndexExpr)):
                if isinstance(iterable_type, ListType):
                    # a List of your own: a copy for the loop, freed after it; Fusion's own: itself, as
                    # before - nothing held (33.3d2)
                    self.emit_line(f'{list_c} fusion_from_{n} = {self.visit(iterable)}')
                    snap = f'fusion_snap_{n}'
                    if getattr(self, 'temp_scopes', None) and getattr(self, 'stmt_temps', None):
                        # declared at the top of the function: freed when the loop ends, on return / break
                        # (its scope) and on an error leaving it (the loop statement's temporaries)
                        snap = self._declare_temp('snap', list_c, 'NULL')
                        self.stmt_temps[-1].append((snap, iterable_type))
                        self.emit_line(f'{snap} = {list_c}_snapOf(fusion_from_{n})')
                    else:
                        self.emit_line(f'{list_c} {snap} = {list_c}_snapOf(fusion_from_{n})')
                    self.register_owned(snap, iterable_type)
                    self.emit_line(f'{list_c} fusion_iter_{n} = {snap} ? {snap} : fusion_from_{n}')
                else:
                    self.emit_line(f'{list_c} fusion_iter_{n} = {self.visit(iterable)}')
                source = f'fusion_iter_{n}->'
                # Elements added or removed while looping: an error, never a skip (27.2e) - the List
                # given, not the copy a List of your own is walked over (33.3d2)
                watched = f'fusion_changes_{n}'
                changes_of = f'fusion_from_{n}->changes' if isinstance(iterable_type, ListType) \
                    else f'fusion_iter_{n}->changes'
                self.emit_line(f'int {watched} = {changes_of}')
            else:
                owned = self.owned_value(iterable, iterable_type)
                if isinstance(iterable_type, ListType):
                    owned = f'{list_c}_viewOwn({owned})'      # a List of your own: a copy (33.3d2)
                self.emit_line(f'{list_c} fusion_iter_{n} = {owned}')
                self.register_owned(f'fusion_iter_{n}', iterable_type)
                source = f'fusion_iter_{n}->'
            items = 'keys' if isinstance(iterable_type, MapType) else 'data'   # a map: its keys
            length, item = f'{source}len', f'{source}{items}[{index}]'
            if getattr(node, 'map_entries', None):
                # each key and value, as an Entry (32.6, D.096)
                item = f'(({self.map_type(element)}){{ {source}keys[{index}], {source}vals[{index}] }})'
        else:
            if isinstance(iterable, ArrayLiteralExpr) and self.is_managed(element):
                # for x in [A(), A()] - made once, before the loop, and freed after it (each
                # pass would otherwise make new ones - Task 32.10c)
                array_code = f'fusion_items_{n}'
                values = ', '.join([self.owned_value(e, element) for e in iterable.elements])
                self.emit_line(f'{self.map_type(element)} {array_code}[{len(iterable.elements)}] = {{{values}}}')
                self.register_owned(array_code, iterable_type)
            elif isinstance(iterable, ArrayLiteralExpr):   # for x in [1, 2, 3]
                array_code = f'(({self.map_type(element)}[]){self.visit(iterable)})'
            else:
                array_code = self.visit(iterable)
            if iterable_type.size is None and isinstance(iterable, IdentifierExpr):
                length = array_length_name(iterable.name)
            else:
                length = str(iterable_type.size)
            item = f'{array_code}[{index}]'
        self.emit(f'for (int {index} = 0; {index} < {length}; {index}++) {{')
        self.indent()
        if watched is not None:
            self.emit(self.loop_change_check(changes_of, watched, iterable_type, node))
        self.push_scope('loop')
        # The loop variable lives in a scope inside the loop's, so break and continue free
        # it too (they free everything inside the loop scope)
        self.push_scope('block')
        value = self.copy_code(element, item) if self.is_managed(element) else item
        self.emit_line(f'{self.map_type(element)} {node.variable} = {value}')
        self.register_owned(node.variable, element, node.location)
        self.visit(node.body)
        self.pop_scope()
        self.pop_scope()
        self.dedent()
        self.emit('}')
        if watched is not None:     # a change in the last pass, too
            self.emit(self.loop_change_check(changes_of, watched, iterable_type, node))
        self.pop_scope()
        self.dedent()
        self.emit('}')
        return ''

    def _labelled_loop(self, node) -> str:
        """A labelled loop (Task 56.3, D.219): its loop scope carries the label; `break outer` jumps past it,
        `continue outer` to the end of its pass - each C label written only when a jump uses it."""
        self.label_count = getattr(self, 'label_count', 0) + 1
        limit = self._iteration_limit(node)
        record = {'name': node.label, 'c': f'fu_loop_{node.label or "pass"}_{self.label_count}',
                  'end_used': False, 'next_used': False, 'checks_used': False, 'checks_depth': None,
                  'counted': bool(getattr(node, 'has_checks', False) or _counts_passes(node) or limit),
                  'limit': limit, 'limit_name': getattr(node, 'limit_name', 'maxIterations'),
                  'where': self._where(node)}
        if record['counted']:
            self.emit(f"long long {record['c']}_pass = 0;")      # loopCounter - one more at each pass (61.1b)
        self.loop_records = getattr(self, 'loop_records', {})
        self.loop_records[getattr(node, 'loop_id', None)] = record
        self.next_loop_label = record
        node.label_open = True
        try:
            self.visit(node)
        finally:
            node.label_open = False
        if record['end_used']:
            self.emit(f"{record['c']}_end: ;")
        return ''

    def _iteration_limit(self, node) -> int:
        """[safety] maxIterations for this loop (Task 56.5, D.218): a while only, without a check >= N of its own;
        0 - no limit."""
        limit = getattr(self, 'max_iterations', 0)
        if not isinstance(node, WhileStmt) or getattr(node, 'own_limit', False):
            limit = 0
        if getattr(node, 'loop_limited', False):          # a `loop` without a sure end (61.2, D.230, D.233)
            own = getattr(self, 'loop_limit', 1000000)
            if own and (not limit or own < limit):
                node.limit_name = 'loopLimit'
                limit = own
        return limit

    def _jump_to_label(self, node, word: str) -> None:
        """`break outer` / `continue outer`: run the finally of every try inside that loop, free what the
        scopes inside it own, then jump."""
        record, depth = self.labelled_loop(node.label)
        self.emit_finally_for_exit('loop', loops_from=depth)
        if word == 'continue' and record['checks_depth'] is not None:
            self._jump_to_checks(record)
            return
        self.emit_frees(self.owned_until_label(node.label))
        if word == 'break':
            record['end_used'] = True
            self.emit_line(f"goto {record['c']}_end")
        else:
            record['next_used'] = True
            self.emit_line(f"goto {record['c']}_next")

    def _jump_to_checks(self, record) -> None:
        """A `continue` in a loop with checks (56.4): free what the pass's own block owns so far, then jump to the
        checks after it - they run after every pass."""
        for scope in reversed(self.cleanup_scopes[record['checks_depth']:]):
            self.emit_frees(list(reversed(scope['vars'])))
        record['checks_used'] = True
        self.emit_line(f"goto {record['c']}_checks")

    def visit_AssertStmt(self, node) -> str:
        """`assert` (62.2, D.238): decided while compiling - nothing; a release build - nothing (its condition not run);
        else a check that raises an AssertionError."""
        if node.decided is not None or getattr(self, 'build_mode', 'debug') == 'release':
            return ''
        condition = self._settled_condition(self.visit(node.condition))
        text = node.message.value if node.message is not None else 'the assert is false'
        self.emit_line(self.checked_code(f'if (!({condition})) fusion_fail(FUSION_KIND_AssertionError, '
                                         f'{self._where(node)}, "{escape_c_text(text, chr(34))}")', None))
        return ''

    def visit_SettingExpr(self, node) -> str:
        """`Fusion.Settings.name` - the setting's value, written into the program (61.4, D.232)."""
        return self.visit(node.literal)

    def visit_LoopCountExpr(self, node) -> str:
        """`loopCounter` / `loopCounter[i]` - the pass counter of the loop the type checker chose (61.1b, D.235)."""
        record = getattr(self, 'loop_records', {}).get(node.target_id)
        if record is None:
            raise NotImplementedError('loopCounter: its loop has no counter')
        return f"{record['c']}_pass"

    def visit_BreakStmt(self, node: BreakStmt) -> str:
        """Generate C code for break statement.

        Args:
            node: Break statement node

        Returns:
            Empty string (code emitted directly)
        """
        if getattr(node, 'label', None):
            self._jump_to_label(node, 'break')
            return ''
        # Inside a match, break ends the match (Task 30.12): finally blocks opened inside it
        # run, what its cases own is freed, then a jump to its end
        target = next((s for s in reversed(getattr(self, 'cleanup_scopes', []))
                       if s['kind'] in ('loop', 'match')), None)
        if target is not None and target['kind'] == 'match':
            self.emit_finally_for_exit('match', from_depth=target['finally_depth'])
            self.emit_frees(self.owned_in_scopes('match'))
            target['used'] = True
            self.emit_line(f"goto {target['label']}")
            return ''
        # Leaving the loop: a try being left runs its finally (26.3); free what the body owns
        self.emit_finally_for_exit('loop')
        if hasattr(self, 'cleanup_scopes'):
            self.emit_frees(self.owned_in_scopes('loop'))
        self.emit_line('break')
        return ''

    def visit_ContinueStmt(self, node: ContinueStmt) -> str:
        """Generate C code for continue statement.

        Args:
            node: Continue statement node

        Returns:
            Empty string (code emitted directly)
        """
        if getattr(node, 'label', None):
            self._jump_to_label(node, 'continue')
            return ''
        loop = next((s for s in reversed(self.cleanup_scopes) if s['kind'] == 'loop'), None)
        record = loop.get('loop_label') if loop is not None else None
        if record is not None and record['checks_depth'] is not None:      # the checks still run (56.4)
            self.emit_finally_for_exit('loop')
            self._jump_to_checks(record)
            return ''
        self.emit_finally_for_exit('loop')
        if hasattr(self, 'cleanup_scopes'):
            self.emit_frees(self.owned_in_scopes('loop'))
        self.emit_line('continue')
        return ''

    def visit_UncheckedStmt(self, node) -> str:
        """unchecked: the arithmetic inside wraps (Task 27.2d) - the checker marked it."""
        self.visit_in_c_block(node.body)
        return ''

    def visit_BlockStmt(self, node: BlockStmt) -> str:
        """Generate C code for block statement.

        Args:
            node: Block statement node

        Returns:
            Empty string (code emitted directly)
        """
        # A block standing alone that must be a C scope of its own - one value's turn in a
        # pack's loop (33.2e2), where each turn declares the same names with other types
        braced = getattr(node, 'braced', False)
        if braced:
            self.emit('{')
            self.indent()
        # A loop's pass, its checks after it (56.4): where a `continue` lands
        record = None
        if getattr(node, 'pass_block', False):
            loop = next(s for s in reversed(self.cleanup_scopes) if s['kind'] == 'loop')
            record = loop['loop_label']
            record['checks_depth'] = len(self.cleanup_scopes)
        # Each block frees its own strings when it ends (Task 18.3.1)
        if hasattr(self, 'cleanup_scopes'):
            self.push_scope('block')
            if getattr(node, 'go_home', 0):
                self.cleanup_scopes[-1]['go_home'] = node.go_home    # threads started here (42.52g)
        for stmt in node.statements:
            self.visit(stmt)
        if hasattr(self, 'cleanup_scopes'):
            self.pop_scope()
        if record is not None:
            record['checks_depth'] = None
            if record['checks_used']:
                self.emit(f"{record['c']}_checks: ;")
        if braced:
            self.dedent()
            self.emit('}')

        return ''

    def _settled_condition(self, condition: str) -> str:
        """If evaluating a condition made temporary strings, store the result in a bool
        and free them before the branch runs (Task 18.3.1)."""
        return self._settled_value(condition, 'bool')

    def _settled_value(self, code: str, c_type: str) -> str:
        if not self.has_pending_temps():
            return code
        name = self._declare_temp('val', c_type)
        self.emit_line(f'{name} = {code}')
        self.flush_temps()
        return name

    # ========================================================================
    # Function & Declaration Visitors
    # ========================================================================

    def visit_FunctionDecl(self, node: FunctionDecl) -> str:
        """Generate C code for function declaration.

        Args:
            node: Function declaration node

        Returns:
            Empty string (code emitted directly)
        """
        if getattr(node, 'interface_of', None):
            self._interface_dispatch(node)       # Task 32.5a
            return ''
        # Generate function signature
        return_type = self.return_c_type(node.return_type)
        func_name = self._mangle_function_name(node.name)
        # [safety] max_call_depth (27.2c): the body becomes NAME__body, NAME counts the calls
        depth_wrapper = None
        if self.max_call_depth is not None and node.name in getattr(self, 'recursive_functions', ()):
            depth_wrapper = func_name
            func_name = f'{func_name}__body'
            self.emit(f'static {return_type} {func_name}({self._c_parameter_list(node.parameters)});')
        self.current_return_type = node.return_type

        # Special case: void main() -> int main() in C
        is_void_main = (node.name == 'main' and return_type == 'void')
        if is_void_main:
            return_type = 'int'

        params = self._c_parameter_list(node.parameters)
        if node.name == 'main':
            params = 'int argc, char** argv'   # the program's arguments: --headless

        # Emit function header
        self.emit(f'{return_type} {func_name}({params}) {{')
        self.indent()

        # Temporaries for argument evaluation order (Task 18.2.2) are found while generating
        # the body, and declared at its top
        if not hasattr(self, 'temp_scopes'):
            self.temp_scopes = []
        self.temp_scopes.append([])
        temp_index = len(self.output)

        # The program starts by setting up the runtime: a UTF-8 console on Windows (18.3.2b),
        # and waiting for a key at the end unless run with --headless
        if node.name == 'main':
            version = getattr(self, 'program_version', '')
            if version:     # [project] version (70.3): `program --version` prints "name version" and ends
                text = version.replace('\\', '\\\\').replace('"', '\\"').replace('\n', '\\n')   # libraries (72.13)
                self.emit('if (argc == 2 && strcmp(argv[1], "--version") == 0) {')
                self.emit(f'    printf("%s\\n", "{text}");')
                self.emit('    return 0;')
                self.emit('}')
            self.emit_line('fusion_init(argc, argv)')
            if getattr(self, 'error_kinds', None):
                self.emit_line('fusion_error_kinds = fusion_error_kind_table')   # Task 26.9
            # main(string... args) - the program's arguments (Task 18.5.4)
            if node.parameters:
                name = node.parameters[0].name
                self.emit_line(f'int {array_length_name(name)} = 0')
                self.emit_line(f'fusion_string* {name} = fusion_program_args(argc, argv, &{array_length_name(name)})')
                self.emit_line(f'(void){name}; (void){array_length_name(name)}')

        # Parameters borrow the caller's values; one the function assigns to gets its own
        # copy first, so the caller's string is never changed or freed (Task 18.3.1)
        if not hasattr(self, 'cleanup_scopes'):
            self.cleanup_scopes, self.stmt_temps, self.consumed = [], [], set()
        self.push_scope('function')
        if hasattr(self, 'fail_targets'):
            # An error nobody captures leaves the function here (Task 26)
            self.fail_targets = [self.function_fail_target(node.name, node.return_type)]
            self.fail_sites, self.finally_stack = [], []
            self.trace_function = node.name             # its lines in a stack trace (67.1)
            if node.name in getattr(self, 'recursive_functions', ()):
                for line in self.stack_check_lines(node):    # endless recursion (27.2c)
                    self.emit(line)
        self.go_group_start(node)       # its threads (42.52b)
        if node.name == 'main':
            self.set_module_variables(node)
        assigned = self.assigned_roots(node.body)
        # A method's `this` is the caller's struct itself, by reference (Task 32.1)
        self.ref_params = {p.name for p in node.parameters if getattr(p, 'by_ref', False)}
        for param in node.parameters:
            if param.name in assigned and not isinstance(param.param_type, ArrayType) \
                    and self.is_managed(param.param_type) and not getattr(param, 'by_ref', False) \
                    and not getattr(param, 'is_service', False):      # a service is changed in place (42.52c)
                self.emit_line(f'{param.name} = {self.copy_code(param.param_type, param.name)}')
                self.register_owned(param.name, param.param_type, param.location)

        # Generate function body
        if node.body:
            if node.is_lambda:
                # Lambda: single expression or return statement
                self._generate_lambda_body(node)
            else:
                # Regular function: block statement
                self.visit(node.body)

        self.pop_scope()

        # Add return 0 for void main()
        if is_void_main:
            self.emit_line('return 0')

        temps = self.temp_scopes.pop()
        if temps:
            indent = '    ' * self.indent_level
            self.output[temp_index:temp_index] = [indent + line for line in temps]

        self.dedent()
        self.emit('}')
        self.emit()  # Blank line after function
        if depth_wrapper is not None:
            for line in self.depth_wrapper_lines(node, depth_wrapper, func_name):
                self.emit(line)

        return ''

    def _generate_lambda_body(self, node: FunctionDecl) -> None:
        """Generate body for lambda function.

        Args:
            node: Function declaration node (lambda)
        """
        # Lambda body is a BlockStmt with single ReturnStmt
        # OR a single expression that should be returned
        body = node.body

        if isinstance(body, BlockStmt):
            # Check if it's a single return statement
            if len(body.statements) == 1 and isinstance(body.statements[0], ReturnStmt):
                # A single return - through visit_ReturnStmt, which also wraps a returned
                # array (`int[3] function f() : [1, 2, 3]`, Task 18.2.4)
                self.visit(body.statements[0])
            else:
                # Multiple statements - treat as regular block
                self.visit(body)
        elif isinstance(body, ReturnStmt):
            # Direct return statement
            self.visit(body)
        else:
            # Single expression - wrap in return (for void functions, this shouldn't happen)
            expr_code = self.visit(body)
            # Check if return type is void
            if isinstance(node.return_type, PrimitiveType) and node.return_type.name == 'void':
                # Expression statement (no return)
                self.emit_line(expr_code)
            else:
                # Return the expression
                self.emit_line(f'return {expr_code}')

    def visit_ParameterDecl(self, node: ParameterDecl) -> str:
        """Generate C code for parameter.

        Note: Parameters are handled inline during function generation.
        This method is here for completeness but typically not called.

        Args:
            node: Parameter declaration node

        Returns:
            Parameter string (type + name)
        """
        c_type = self.map_type(node.param_type)
        return f'{c_type} {node.name}'

    def visit_ProgramNode(self, node: ProgramNode) -> str:
        """Generate C code for entire program.

        This is the main entry point for code generation.
        Already handled by generate() method.

        Args:
            node: Program node

        Returns:
            Empty string (handled by generate())
        """
        # This is handled by generate() method
        return ''

    def visit_LambdaExpr(self, node: LambdaExpr) -> str:
        """Generate C code for lambda expression.

        Note: In MVP, lambdas are only used as function declarations,
        not as first-class values. This method handles the edge case.

        Args:
            node: Lambda expression node

        Returns:
            Function pointer or inline function
        """
        # Lambdas can't capture variables (v1 - enforced by semantic analysis), so each one
        # is lifted to its own private top-level C function, and the lambda expression
        # itself becomes that function's name - a function pointer (Task 18.1.3)
        self.lambda_count = getattr(self, 'lambda_count', 0) + 1
        name = f'fusion_lambda_{self.lambda_count}'
        if not hasattr(self, 'lambda_definitions'):
            self.lambda_definitions = []

        return_type = self.map_type(node.return_type) if node.return_type else 'void'
        params = self._c_parameter_list(node.parameters)
        # Generated into its own buffer, as a function whose body is one return (or
        # expression) statement - so it gets its own temporaries (Task 18.2.2) and string
        # cleanup (Task 18.3.1). A lambda nested in this body is lifted ahead of this one
        if not hasattr(self, 'temp_scopes'):
            self.temp_scopes = []
        if not hasattr(self, 'cleanup_scopes'):
            self.cleanup_scopes, self.stmt_temps, self.consumed = [], [], set()
        saved = (self.output, self.indent_level, getattr(self, 'current_return_type', None),
                 self.cleanup_scopes, self.stmt_temps, getattr(self, 'fail_targets', None),
                 getattr(self, 'fail_sites', None))
        saved_trace_function = getattr(self, 'trace_function', None)
        self.trace_function = f'{saved_trace_function} (a lambda)' if saved_trace_function else 'a lambda'
        self.output, self.indent_level = [], 1
        self.current_return_type = node.return_type
        self.cleanup_scopes, self.stmt_temps = [], []
        self.temp_scopes.append([])
        self.push_scope('function')
        if saved[5] is not None:
            self.fail_targets = [self.function_fail_target(name, node.return_type)]   # Task 26
            self.fail_sites = []
        if return_type == 'void':
            self.visit(ExpressionStmt(location=node.location, expression=node.body))
        else:
            self.visit(ReturnStmt(location=node.location, value=node.body))
        self.pop_scope()
        temps = self.temp_scopes.pop()
        body_lines = self.output
        (self.output, self.indent_level, self.current_return_type,
         self.cleanup_scopes, self.stmt_temps, fail_targets, fail_sites) = saved
        self.trace_function = saved_trace_function
        if fail_targets is not None:
            self.fail_targets, self.fail_sites = fail_targets, fail_sites
        self.lambda_definitions.extend(
            [f'static {return_type} {name}({params}) {{']
            + [f'    {line}' for line in temps]
            + body_lines + ['}', '']
        )
        return name


def runtime_header_text() -> str:
    """runtime/fusion_runtime.h (Task 28.1.3): the part of every generated C file that is the
    same for all programs - the C includes and the run-time. A program built with
    CCodeGenerator(runtime_include=...) #includes it after its settings' #defines."""
    lines = ['// fusion_runtime.h - the C run-time every Fusion program shares (Task 28.1.3)',
             '// Generated from the Python compiler by: python check.py --runtime - do not edit',
             '// A program #defines its settings (FUSION_ASCII, FUSION_MAX_LENGTH) first',
             '#ifndef FUSION_RUNTIME_H', '#define FUSION_RUNTIME_H', '']
    lines += [f'#include {include}' for include in sorted(CCodeGenerator().includes)]
    lines += [''] + RUNTIME_PRELUDE.splitlines() + ['', '#endif  // FUSION_RUNTIME_H']
    return '\n'.join(lines) + '\n'
