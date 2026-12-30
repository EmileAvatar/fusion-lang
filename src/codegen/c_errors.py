"""C for error handling (Task 26).

No setjmp / longjmp - jumping over C frames would skip Fusion's automatic cleanup. Instead,
like Go, Zig or Rust's `?`, an error travels explicitly:

- a failing function sets the current error (`fusion_raise`) and returns a default value
- right after each call that can fail, the generated C checks `fusion_failed` - inside a
  GCC statement expression, so the check sits exactly after the call, in evaluation order:

      x = __extension__ ({ int fusion_r = fu_parse(s); if (fusion_failed) goto fusion_fail_3; fusion_r; });

- each statement that has such a call gets a failure block after it, which frees the
  statement's temporaries and the values owned so far, then goes on to its target: return
  from the function (the error bubbles up), a capture (`T x, Error err = ...`), or a
  try's catch. An error that reaches the end of main stops the program with its message

try / catch / finally (26.3):

      <body>                         errors go to fusion_catch_N (or fusion_finerr_N)
      goto fusion_tryend_N;
      if (0) { fusion_catch_N: fusion_error err = fusion_take_error(); <catch>; goto fusion_tryend_N; }
      if (0) { fusion_finerr_N: saved = fusion_take_error(); <finally>; fusion_raise(saved); goto <outer>; }
      fusion_tryend_N:; <finally>

  and a return / break / continue leaving the try runs a copy of the finally first.

Which functions can fail is worked out first (failing_functions): one declared `T, Error`
or `Error function`, and - repeated until nothing changes - one calling a function that can
fail, or calling through a function value. Calls that can't fail get no check.

Built-ins (26.4): every run-time error is an Error too. A runtime C function takes a
`where` argument exactly when it can report one - so those calls, s[i] / xs[i] / m[k] /
b[i], element writes and Enum.fromString are checked the same way. (With [strings]
max_length set, every expression making a string can fail.)
"""

from dataclasses import fields as dataclass_fields, is_dataclass

from src.semantic.error_rules import BUILTIN_ERROR_NAMES, BUILTIN_ERROR_TYPES
from .c_names import array_length_name
from .c_runtime import escape_c_text
from src.parser.ast_nodes import (ArrayType, BinaryExpr, CallExpr, ErrorDecl, ErrorMakeExpr, ErrorType,
                                  FunctionDecl, FunctionType, IdentifierExpr, IndexExpr,
                                  InterpolatedStringExpr, LambdaExpr, ListType, MapType,
                                  MemberExpr, PrimitiveType, ThrowStmt)
from src.utils.deep import any_of  # a walk that recurses - no C limit (HP.10)

# List methods whose C function takes `where` - they report errors (Task 26.4)
_FAILING_LIST_METHODS = ('insert', 'removeAt', 'slice', 'removeLast', 'pop', 'copyPart', 'copyPartAt',
                         'sliceAt')
# List methods that call a function given to them - it may fail
_CALLING_LIST_METHODS = ('sortBy', 'filter', 'map', 'reduce')

ERRORS_LIBRARY = r'''
// ---- Errors (Task 26) - an error travels in fusion_err while fusion_failed is set ----
// (fusion_error, fusion_err and fusion_failed are declared at the top of the runtime)
static inline fusion_error fusion_error_make_kind(fusion_string message, int code, fusion_string where,
                                                int kind, void* extra) {
    fusion_error e; e.active = 1; e.code = code; e.message = message; e.where = where; e.runtime = 0;
    e.trace = FUSION_STR("");
    e.kind = kind; e.extra = extra;
    return e;
}
static inline fusion_error fusion_error_make(fusion_string message, int code, fusion_string where) {
    return fusion_error_make_kind(message, code, where, 0, NULL);
}
static inline fusion_error fusion_error_copy(fusion_error e) {
    e.message = fusion_str_copy(e.message); e.where = fusion_str_copy(e.where); e.trace = fusion_str_copy(e.trace);
    if (e.extra) e.extra = fusion_error_kinds[e.kind].copy(e.extra);
    return e;
}
static inline void fusion_error_free(fusion_error* e) {
    fusion_str_free(&e->message); fusion_str_free(&e->where); fusion_str_free(&e->trace); e->active = 0; e->code = 0;
    if (e->extra) fusion_error_kinds[e->kind].free(e->extra);
    e->extra = NULL; e->kind = 0;
}
// err.kind - the name of the error's type, "FileError" (Task 26.10)
static inline fusion_string fusion_error_kind_text(fusion_error e) {
    const char* name = e.kind > 0 && fusion_error_kinds ? fusion_error_kinds[e.kind].name : "Error";
    int n = 0;
    while (name[n]) n++;
    fusion_string s = {.data = (char*)name, .len = n, .chars = n};
    return s;
}
// A fixed-size array's index (Task 27.1): outside the array is an IndexError, and the
// element at 0 is used instead - the generated code jumps away before touching it
static inline int fusion_index(int i, int length, const char* where) {
    if (i < 0 || i >= length) {
        fusion_fail(FUSION_KIND_IndexError, where, "index %d is outside the array (length %d)", i, length);
        return 0;
    }
    return i;
}
// An array of 2 or 3 dimensions (45.12): the error names the dimension - "row 5 is outside (rows 2)"
static inline int fusion_index_dim(int i, int length, const char* where, const char* one, const char* many) {
    if (i < 0 || i >= length) {
        fusion_fail(FUSION_KIND_IndexError, where, "%s %d is outside (%s %d)", one, i, many, length);
        return 0;
    }
    return i;
}
// Whole-number division (Task 26.12): by zero is a DivideByZeroError, not a crash.
// -2147483648 / -1 doesn't fit: an OverflowError (27.2b), or it wraps when not checked
static inline int fusion_div_int(int a, int b, int check, const char* where) {
    if (b == 0) { fusion_fail(FUSION_KIND_DivideByZeroError, where, "%d / 0: division by zero", a); return 0; }
    if (b == -1) {
        if (check && a == -2147483647 - 1) {
            fusion_fail(FUSION_KIND_OverflowError, where, "%d / -1 doesn't fit in an int", a);
            return 0;
        }
        return (int)(0u - (unsigned)a);
    }
    return a / b;
}
static inline int fusion_mod_int(int a, int b, int check, const char* where) {
    (void)check;
    if (b == 0) { fusion_fail(FUSION_KIND_DivideByZeroError, where, "%d %% 0: division by zero", a); return 0; }
    if (b == -1) return 0;
    return a % b;
}
// Whole-number + - * (Task 27.2b, user decision 2026-10-17): a result that doesn't fit in an
// int is an OverflowError - never a silently changed value. GCC's overflow builtins compile
// to the operation and one jump
static inline int fusion_add_int(int a, int b, const char* where) {
    int r;
    if (__builtin_add_overflow(a, b, &r)) { fusion_fail(FUSION_KIND_OverflowError, where, "%d + %d doesn't fit in an int", a, b); return 0; }
    return r;
}
static inline int fusion_sub_int(int a, int b, const char* where) {
    int r;
    if (__builtin_sub_overflow(a, b, &r)) { fusion_fail(FUSION_KIND_OverflowError, where, "%d - %d doesn't fit in an int", a, b); return 0; }
    return r;
}
static inline int fusion_mul_int(int a, int b, const char* where) {
    int r;
    if (__builtin_mul_overflow(a, b, &r)) { fusion_fail(FUSION_KIND_OverflowError, where, "%d * %d doesn't fit in an int", a, b); return 0; }
    return r;
}
static inline int fusion_neg_int(int a, const char* where) {
    if (a == -2147483647 - 1) { fusion_fail(FUSION_KIND_OverflowError, where, "-(%d) doesn't fit in an int", a); return 0; }
    return -a;
}
// Wrapping around on purpose (wrapAdd ..., an unchecked block, unsafe mode - Task 27.2d):
// done on unsigned numbers, so it is defined - never C's undefined behaviour
static inline int fusion_wrap_add(int a, int b) { return (int)((unsigned)a + (unsigned)b); }
static inline int fusion_wrap_sub(int a, int b) { return (int)((unsigned)a - (unsigned)b); }
static inline int fusion_wrap_mul(int a, int b) { return (int)((unsigned)a * (unsigned)b); }
// An int used as a float (Task 27.2f): it must fit exactly - [numbers] auto_widening = false
static inline float fusion_int_to_float(int x, const char* where) {
    float f = (float)x;
    if ((double)f != (double)x) {
        fusion_fail(FUSION_KIND_PrecisionError, where, "%d can't be stored exactly in a float "
                    "(it would become %.0f) - use a double, or set [numbers] autoWidening = true",
                    x, (double)f);
    }
    return f;
}
// long (47.1): 64 bits, the same checks as an int - an OverflowError, never a changed value
#define FUSION_LONG_MIN (-9223372036854775807LL - 1)
static inline long long fusion_div_long(long long a, long long b, int check, const char* where) {
    if (b == 0) { fusion_fail(FUSION_KIND_DivideByZeroError, where, "%lld / 0: division by zero", a); return 0; }
    if (b == -1) {
        if (check && a == FUSION_LONG_MIN) {
            fusion_fail(FUSION_KIND_OverflowError, where, "%lld / -1 doesn't fit in a long", a);
            return 0;
        }
        return (long long)(0ull - (unsigned long long)a);
    }
    return a / b;
}
static inline long long fusion_mod_long(long long a, long long b, int check, const char* where) {
    (void)check;
    if (b == 0) { fusion_fail(FUSION_KIND_DivideByZeroError, where, "%lld %% 0: division by zero", a); return 0; }
    if (b == -1) return 0;
    return a % b;
}
static inline long long fusion_add_long(long long a, long long b, const char* where) {
    long long r;
    if (__builtin_add_overflow(a, b, &r)) { fusion_fail(FUSION_KIND_OverflowError, where, "%lld + %lld doesn't fit in a long", a, b); return 0; }
    return r;
}
static inline long long fusion_sub_long(long long a, long long b, const char* where) {
    long long r;
    if (__builtin_sub_overflow(a, b, &r)) { fusion_fail(FUSION_KIND_OverflowError, where, "%lld - %lld doesn't fit in a long", a, b); return 0; }
    return r;
}
static inline long long fusion_mul_long(long long a, long long b, const char* where) {
    long long r;
    if (__builtin_mul_overflow(a, b, &r)) { fusion_fail(FUSION_KIND_OverflowError, where, "%lld * %lld doesn't fit in a long", a, b); return 0; }
    return r;
}
static inline long long fusion_neg_long(long long a, const char* where) {
    if (a == FUSION_LONG_MIN) { fusion_fail(FUSION_KIND_OverflowError, where, "-(%lld) doesn't fit in a long", a); return 0; }
    return -a;
}
// a ** b on whole numbers (Task 66.3, D.245): by squaring, each step checked - an OverflowError when it
// doesn't fit; a negative exponent an ArithmeticError (a fraction - a double is needed)
static inline long long fusion_pow_long(long long a, long long b, const char* where) {
    long long r = 1, base = a, e = b;
    if (b < 0) { fusion_fail(FUSION_KIND_ArithmeticError, where, "%lld ** %lld: a negative power is a fraction - use a double", a, b); return 0; }
    while (e > 0) {
        if ((e & 1) && __builtin_mul_overflow(r, base, &r)) goto too_big;
        e >>= 1;
        if (e > 0 && __builtin_mul_overflow(base, base, &base)) goto too_big;
    }
    return r;
too_big:
    fusion_fail(FUSION_KIND_OverflowError, where, "%lld ** %lld doesn't fit in a long", a, b);
    return 0;
}
static inline int fusion_pow_int(int a, int b, const char* where) {
    int r = 1, base = a, e = b;
    if (b < 0) { fusion_fail(FUSION_KIND_ArithmeticError, where, "%d ** %d: a negative power is a fraction - use a double", a, b); return 0; }
    while (e > 0) {
        if ((e & 1) && __builtin_mul_overflow(r, base, &r)) goto too_big;
        e >>= 1;
        if (e > 0 && __builtin_mul_overflow(base, base, &base)) goto too_big;
    }
    return r;
too_big:
    fusion_fail(FUSION_KIND_OverflowError, where, "%d ** %d doesn't fit in an int", a, b);
    return 0;
}
static inline long long fusion_wrap_add_long(long long a, long long b) { return (long long)((unsigned long long)a + (unsigned long long)b); }
static inline long long fusion_wrap_sub_long(long long a, long long b) { return (long long)((unsigned long long)a - (unsigned long long)b); }
static inline long long fusion_wrap_mul_long(long long a, long long b) { return (long long)((unsigned long long)a * (unsigned long long)b); }
// A long used as a float or a double: it must fit exactly (as 27.2f for an int)
static inline float fusion_long_to_float(long long x, const char* where) {
    float f = (float)x;
    if ((long double)f != (long double)x) {
        fusion_fail(FUSION_KIND_PrecisionError, where, "%lld can't be stored exactly in a float "
                    "(it would become %.0f) - set [numbers] autoWidening = true to allow it", x, (double)f);
    }
    return f;
}
static inline double fusion_long_to_double(long long x, const char* where) {
    double d = (double)x;
    if ((long double)d != (long double)x) {
        fusion_fail(FUSION_KIND_PrecisionError, where, "%lld can't be stored exactly in a double "
                    "(it would become %.0f) - set [numbers] autoWidening = true to allow it", x, d);
    }
    return d;
}
// Narrowing, always written (47.1, D.003): toInt(long), toShort(n) - an OverflowError when it doesn't fit
static inline int fusion_long_toInt(long long n, const char* where) {
    if (n < -2147483647LL - 1 || n > 2147483647LL) { fusion_fail(FUSION_KIND_OverflowError, where, "%lld doesn't fit in an int (-2147483648 to 2147483647)", n); return 0; }
    return (int)n;
}
static inline short fusion_long_toShort(long long n, const char* where) {
    if (n < -32768LL || n > 32767LL) { fusion_fail(FUSION_KIND_OverflowError, where, "%lld doesn't fit in a short (-32768 to 32767)", n); return 0; }
    return (short)n;
}
static inline short fusion_int_toShort(int n, const char* where) { return fusion_long_toShort(n, where); }
static inline long long fusion_int_toLong(int n, const char* where) { (void)where; return n; }
static inline long long fusion_long_toLong(long long n, const char* where) { (void)where; return n; }
static inline fusion_string fusion_long_to_str(long long value) { char buf[24]; int n = snprintf(buf, sizeof buf, "%lld", value); return fusion_str_make(buf, n); }
// Text to a long / short: the whole text a number that fits, or a NumberFormatError
static inline bool fusion_parse_long(fusion_string s, long long* out) {
    int i = 0; unsigned long long value = 0; int negative = 0;
    if (i < s.len && (s.data[i] == '+' || s.data[i] == '-')) negative = s.data[i++] == '-';
    if (i >= s.len) return false;
    for (; i < s.len; i++) {
        if (s.data[i] < '0' || s.data[i] > '9') return false;
        if (value > 922337203685477580ULL) return false;
        value = value * 10 + (unsigned long long)(s.data[i] - '0');
        if (value > 9223372036854775808ULL) return false;
    }
    if (!negative && value > 9223372036854775807ULL) return false;
    *out = negative ? (long long)(0ull - value) : (long long)value;
    return true;
}
static inline long long fusion_str_toLong(fusion_string s, const char* where) {
    long long v;
    if (!fusion_parse_long(s, &v)) { fusion_fail(FUSION_KIND_NumberFormatError, where, "'%.*s' is not a whole number that fits in a long", s.len, s.data); return 0; }
    return v;
}
static inline short fusion_str_toShort(fusion_string s, const char* where) {
    long long v;
    if (!fusion_parse_long(s, &v) || v < -32768LL || v > 32767LL) { fusion_fail(FUSION_KIND_NumberFormatError, where, "'%.*s' is not a whole number that fits in a short (-32768 to 32767)", s.len, s.data); return 0; }
    return (short)v;
}
// Two errors are equal when they are the same type with the same code and message
static inline bool fusion_error_eq(fusion_error a, fusion_error b) {
    return a.active == b.active && a.kind == b.kind && a.code == b.code && fusion_str_eq(a.message, b.message);
}
// Fusion's own error types (Task 26.12); main sets the table with the program's own types
static const fusion_error_kind fusion_builtin_kinds[] = {
/*FUSION_BUILTIN_KIND_ROWS*/};
static const fusion_error_kind* fusion_error_kinds = fusion_builtin_kinds;
// Is an error of type `kind` a `target` (that type or one of its subtypes)? (Task 26.9)
static inline int fusion_error_is(int kind, int target) {
    while (kind > 0) {
        if (kind == target) return 1;
        kind = fusion_error_kinds ? fusion_error_kinds[kind].parent : 0;
    }
    return kind == target;
}
static inline void fusion_error_set(fusion_error* dst, fusion_error v) { fusion_error_free(dst); *dst = v; }
static inline const char* fusion_error_text(fusion_error e) { return e.message.data ? e.message.data : ""; }
// Start an error on its way (an Error holding none changes nothing)
static inline void fusion_raise(fusion_error e) {
    if (!e.active || fusion_failed) { fusion_error_free(&e); return; }   // the first one travels
    fusion_error_free(&fusion_err); fusion_err = e; fusion_failed = 1;
    fusion_trace_n = 0; fusion_trace_dropped = 0;   // its trace starts here (67.1) - one it already has is kept,
                                                    // the new lines added
}
// A run-time error (fusion_runtime_error): its text, and where it happened
static inline fusion_string fusion_error_string(const char* text, int len) {
    // Built directly - an error's own text is never held to [strings] max_length
    fusion_string r = {0};
    r.data = (char*)fusion_alloc((size_t)len + 1);
    if (len > 0) memcpy(r.data, text, (size_t)len);
    r.data[len] = '\0'; r.len = len; r.chars = fusion_utf8_count(text, len); r.owned = 1;
    return r;
}
static inline void fusion_raise_text(int kind, void* extra, const char* where, const char* text, int len) {
    fusion_error e = fusion_error_make_kind(fusion_error_string(text, len), 0, FUSION_STR(""), kind, extra);
    if (where) {
        int n = 0;
        while (where[n]) n++;
        e.where = fusion_error_string(where, n);
    }
    e.runtime = 1;
    fusion_raise(e);
}
// Fusion's FileError holds a path (Task 26.12) - its subtypes share this data
typedef struct fusion_errdata_fu_FileError { fusion_string path; } fusion_errdata_fu_FileError;
static inline void* fusion_errdata_fu_FileError_new(fusion_string path) {
    fusion_errdata_fu_FileError* d = (fusion_errdata_fu_FileError*)fusion_alloc(sizeof *d);
    d->path = path;
    return d;
}
static void* fusion_errdata_fu_FileError_copy(void* p) {
    fusion_errdata_fu_FileError* r = (fusion_errdata_fu_FileError*)fusion_alloc(sizeof *r);
    r->path = fusion_str_copy(((fusion_errdata_fu_FileError*)p)->path);
    return r;
}
static void fusion_errdata_fu_FileError_free(void* p) {
    fusion_str_free(&((fusion_errdata_fu_FileError*)p)->path);
    fusion_dealloc(p);
}
static inline fusion_errdata_fu_FileError* fusion_errdata_fu_FileError_of(fusion_error e) {
    static fusion_errdata_fu_FileError none = {{0}};
    if (e.extra && fusion_error_is(e.kind, FUSION_KIND_FileError)) return (fusion_errdata_fu_FileError*)e.extra;
    none.path = FUSION_STR("");
    return &none;
}
static inline size_t fusion_cstr_size(const char* s) { size_t n = 0; while (s[n]) n++; return n; }
// The trace as text (67.1): "at main (shop.fusion:12)" one per line, innermost first, after any it had; a line
// repeated says so (70.0): "at f (x.fusion:3) - repeated 9996 more times"
static inline fusion_string fusion_trace_text(fusion_string before) {
    size_t size = (size_t)before.len + 48;
    for (int i = 0; i < fusion_trace_n; i++)
        size += fusion_cstr_size(fusion_trace[i].fn) + fusion_cstr_size(fusion_trace[i].at) + 48;
    char* buf = (char*)fusion_alloc(size);
    int len = 0;
    if (before.len > 0) { memcpy(buf, before.data, (size_t)before.len); len = before.len; }
    for (int i = 0; i < fusion_trace_n; i++) {
        len += snprintf(buf + len, size - (size_t)len, "%sat %s (%s)", len ? "\n" : "", fusion_trace[i].fn,
                        fusion_trace[i].at);
        if (fusion_trace[i].repeats > 0)
            len += snprintf(buf + len, size - (size_t)len, " - repeated %d more time%s", fusion_trace[i].repeats,
                            fusion_trace[i].repeats == 1 ? "" : "s");
    }
    if (fusion_trace_dropped > 0)
        len += snprintf(buf + len, size - (size_t)len, "\n... %d more", fusion_trace_dropped);
    fusion_str_free(&before);
    fusion_string r = {0}; r.data = buf; r.len = len; r.chars = fusion_utf8_count(buf, len); r.owned = 1;
    return r;
}
// Take the travelling error - it stops travelling (none: an Error holding none)
static inline fusion_error fusion_take_error(void) {
    fusion_error e = fusion_err; fusion_err = (fusion_error){0}; fusion_failed = 0;
    if (e.active && fusion_trace_n > 0) e.trace = fusion_trace_text(e.trace);
    fusion_trace_n = 0; fusion_trace_dropped = 0;
    return e;
}
// An error nobody caught reached the end of main: stop, like a run-time error
static inline void fusion_uncaught(void) {
    fusion_error e = fusion_take_error();
    fflush(stdout);
    fprintf(stderr, "%s%s%s: %s\n", e.runtime ? "Runtime error" : "Error", e.where.len ? " at " : "",
            e.where.len ? e.where.data : "", fusion_error_text(e));
    if (e.trace.len > 0) {                                    // the stack trace, indented (67.1)
        fputs("  ", stderr);
        for (int i = 0; i < e.trace.len; i++) {
            fputc(e.trace.data[i], stderr);
            if (e.trace.data[i] == '\n') fputs("  ", stderr);
        }
        fputc('\n', stderr);
    }
    fusion_error_free(&e);
    exit(1);
}
'''


def _chain(decl) -> list:
    chain = []
    while decl is not None and decl not in chain:
        chain.insert(0, decl)
        decl = decl.parent_declaration
    return chain


# The rows of Fusion's own error types in the table of error types (Task 26.12)
BUILTIN_KIND_ROWS = ['{"Error", -1, NULL, NULL}'] + [
    f'{{"{name}", {0 if parent == "Error" else BUILTIN_ERROR_NAMES.index(parent) + 1}, '
    + ('fusion_errdata_fu_FileError_copy, fusion_errdata_fu_FileError_free' if
       name == 'FileError' or parent == 'FileError' else 'NULL, NULL') + '}'
    for name, parent, _, _ in BUILTIN_ERROR_TYPES]

ERRORS_LIBRARY = ERRORS_LIBRARY.replace(
    '/*FUSION_BUILTIN_KIND_ROWS*/', ''.join(f'    {row},\n' for row in BUILTIN_KIND_ROWS))

# Their numbers, for the runtime: FUSION_KIND_IndexError ... (declared at its top)
BUILTIN_KIND_DEFINES = ''.join(f'#define FUSION_KIND_{name} {number}\n'
                               for number, name in enumerate(BUILTIN_ERROR_NAMES, 1))


class ErrorsMixin:
    """Error code generation; generate() sets failing_functions, fail_targets, fail_sites."""

    # ------------------------------------------------------------------ which calls can fail

    def find_recursive_functions(self, program) -> set:
        """The functions that can call themselves (Task 27.2c): those on a cycle of calls - a
        call through a function value counts as a call to every function used as a value."""
        functions = {d.name: d for d in program.declarations if isinstance(d, FunctionDecl)}
        as_values = set()
        calls = {name: set() for name in functions}

        def walk(node, owner, callee_ids):
            if isinstance(node, list):
                for item in node:
                    walk(item, owner, callee_ids)
                return
            if not is_dataclass(node) or isinstance(node, type):
                return
            if isinstance(node, CallExpr):
                callee_ids.add(id(node.callee))
                declaration = getattr(node, 'callee_declaration', None)
                if isinstance(declaration, FunctionDecl) and declaration.name in functions:
                    calls[owner].add(declaration.name)
                elif not isinstance(node.callee, IdentifierExpr) or \
                        isinstance(getattr(node.callee, 'inferred_type', None), FunctionType):
                    calls[owner].add('*values*')
            if isinstance(node, IdentifierExpr) and node.name in functions and id(node) not in callee_ids:
                as_values.add(node.name)
            for f in dataclass_fields(node):
                if f.name not in ('location', 'inferred_type', 'scope', 'declaration',
                                  'callee_declaration', 'resolved_arguments'):
                    walk(getattr(node, f.name), owner, callee_ids)

        for name, decl in functions.items():
            walk(decl.body, name, set())
        for name in calls:
            if '*values*' in calls[name]:
                calls[name] = (calls[name] - {'*values*'}) | as_values

        def reaches(start, target):
            seen, todo = set(), list(calls.get(start, ()))
            while todo:
                name = todo.pop()
                if name == target:
                    return True
                if name not in seen:
                    seen.add(name)
                    todo.extend(calls.get(name, ()))
            return False

        return {name for name in functions if name != 'main' and reaches(name, name)}

    def stack_check_lines(self, node) -> list:
        """At the start of a function that can call itself: a full stack is a
        StackOverflowError, not a crash (Task 27.2c)."""
        message = escape_c_text(f"{node.name.split('.')[-1]}() went too deep - the stack is "
                                f"full (does it call itself without end?)", '"')
        return [f'if (fusion_stack_low()) {{',
                f'    fusion_fail(FUSION_KIND_StackOverflowError, {self._where(node)}, "{message}");'] + \
               ['    ' + line for line in self._fail_action(self.fail_targets[0])] + ['}']

    def depth_wrapper_lines(self, node, c_name: str, body_name: str) -> list:
        """[safety] maxCallDepth = a number: the function counts its calls (Task 27.2c)."""
        return_type = self.return_c_type(node.return_type)
        params = self._c_parameter_list(node.parameters)
        names = []
        for p in node.parameters:
            names.append(p.name)
            names += self.hidden_size_names(p)
        call = f'{body_name}({", ".join(names)})'
        void = return_type == 'void'
        message = escape_c_text(f"{node.name.split('.')[-1]}() went past "
                                f"[safety] maxCallDepth = {self.max_call_depth} calls", '"')
        lines = [f'{return_type} {c_name}({params}) {{',
                 f'    if (fusion_call_depth >= {self.max_call_depth}) {{',
                 f'        fusion_fail(FUSION_KIND_StackOverflowError, {self._where(node)}, "{message}");']
        lines += ['        ' + line for line in self._fail_action(
            self.function_fail_target(node.name, node.return_type))] + ['    }',
                 '    fusion_call_depth++;']
        if void:
            lines += [f'    {call};', '    fusion_call_depth--;', '}', '']
        else:
            lines += [f'    {return_type} fusion_result = {call};', '    fusion_call_depth--;',
                      '    return fusion_result;', '}', '']
        return lines

    def find_failing_functions(self, program) -> set:
        """The functions that can fail. A call through a function value can fail only when
        some function that can fail is used as a value, or some lambda can fail
        (self.value_calls_fail) - so programs without errors get no checks at all."""
        functions = [d for d in program.declarations if isinstance(d, FunctionDecl)]
        self.value_calls_fail = False
        self.collection_options = getattr(program, 'collection_options', False)   # 32.14
        # An interface's function (Task 32.5a) can fail when a function answering it can; an
        # Iterator's next() of a primitive past the end is an IndexError (D.094)
        answers = {}
        for d in program.declarations:
            for iface, pairs in list(getattr(d, 'interface_impls', {}).items()) + \
                    list(getattr(d, 'virtual_impls', {}).items()):
                for method, answer in pairs:
                    if answer is not None and answer is not method:
                        answers.setdefault(method.name, set()).add(answer.name)
        declared = {d.name: d for d in program.declarations if type(d).__name__ == 'StructDecl'}
        for f in functions:
            iface = declared.get(getattr(f, 'interface_of', None) or '')
            if iface is not None and iface.name.startswith('Iterator<') and f.method_name == 'next' \
                    and not self.nullable_item(iface.element_type):
                f.returns_error = True
        # A function that can call itself can fail: a StackOverflowError (Task 27.2c)
        self.recursive_functions = self.find_recursive_functions(program)
        while True:
            failing = {f.name for f in functions if getattr(f, 'returns_error', False)} \
                | self.recursive_functions
            changed = True
            while changed:
                changed = False
                for f in functions:
                    if f.name not in failing and getattr(f, 'interface_of', None) \
                            and answers.get(f.name, set()) & failing:
                        failing.add(f.name)
                        changed = True
                        continue
                    if f.name not in failing and self._calls_failing(f.body, failing):
                        failing.add(f.name)
                        changed = True
            values_fail = self._failing_values(program.declarations, failing)
            if values_fail == self.value_calls_fail:
                return failing
            self.value_calls_fail = values_fail

    def _failing_values(self, declarations, failing) -> bool:
        callees, found = set(), [False]

        def walk(node):
            if found[0] or isinstance(node, type):
                return
            if isinstance(node, list):
                for item in node:
                    walk(item)
                return
            if not is_dataclass(node):
                return
            if isinstance(node, CallExpr):
                callees.add(id(node.callee))
            if isinstance(node, IdentifierExpr) and node.name in failing and id(node) not in callees:
                found[0] = True       # a function that can fail, used as a value
                return
            if isinstance(node, LambdaExpr) and self._calls_failing(node.body, failing):
                found[0] = True       # a lambda that can fail
                return
            for f in dataclass_fields(node):
                if f.name not in ('location', 'inferred_type', 'scope', 'declaration',
                                  'callee_declaration', 'resolved_arguments'):
                    walk(getattr(node, f.name))

        walk([d.body for d in declarations if isinstance(d, FunctionDecl)])
        return found[0]

    def _calls_failing(self, node, failing) -> bool:
        if isinstance(node, list):
            return any_of(self._calls_failing(item, failing) for item in node)
        if not is_dataclass(node) or isinstance(node, type) or isinstance(node, LambdaExpr):
            return False   # a lambda is its own function
        if self.expr_can_fail(node, failing):
            return True
        if isinstance(node, ThrowStmt) or getattr(node, 'raises', False) or type(node).__name__ in ('GoWaitStmt', 'GoStopCheckStmt'):
            return True    # throw, or `return Error(...)` in any function (Task 26.7)
        if getattr(node, 'string_limit_set', False) or getattr(node, 'string_encoding_set', False) \
                or getattr(node, 'string_unit_set', False) \
                or getattr(node, 'string_limit', 'reset') != 'reset':
            return True    # a string's own maxLength / encoding - a CapacityError, an EncodingError (71.1b, 71.1c)
        if type(node).__name__ == 'AssertStmt' and node.decided is None                 and getattr(self, 'build_mode', 'debug') != 'release':
            return True    # an assert checked while running - an AssertionError (62.2, D.238)
        if type(node).__name__ == 'MatchStmt' and node.else_body is None \
                and getattr(node, 'exhaustive', False) and not getattr(node, 'has_null_case', False) \
                and self.can_be_null_enum(getattr(node.subject, 'inferred_type', None)):
            return True    # a null enum has no case and no else: a NullError (Task 30.11)
        if type(node).__name__ == 'ForStmt' and isinstance(
                getattr(node.iterable, 'inferred_type', None), (ListType, MapType)) and \
                type(node.iterable).__name__ in ('IdentifierExpr', 'MemberExpr', 'IndexExpr'):
            return True    # the list may change while looping (Task 27.2e)
        if isinstance(node, CallExpr) and isinstance(node.callee, IdentifierExpr):
            # walk only the arguments - the callee is a name, not a call
            return self._calls_failing(node.arguments, failing)
        return any_of(self._calls_failing(getattr(node, f.name), failing)
                   for f in dataclass_fields(node)
                   if f.name not in ('location', 'inferred_type', 'scope', 'declaration',
                                     'callee_declaration', 'resolved_arguments'))

    def expr_can_fail(self, node, failing=None) -> bool:
        """True for an expression that can raise an error (Task 26.4)."""
        if isinstance(node, CallExpr):
            return self.call_can_fail(node, failing)
        if isinstance(node, MemberExpr) and self._null_checked(node.object):
            return True                     # a null object is a NullError (Task 32.10b)
        if isinstance(node, IndexExpr):
            kind = getattr(node.array, 'inferred_type', None)
            return isinstance(kind, (ListType, MapType, ArrayType)) or (
                isinstance(kind, PrimitiveType) and kind.name in ('string', 'bytes'))
        if type(node).__name__ == 'WidenExpr':
            return True                     # an int that may not fit a float (27.2f)
        if type(node).__name__ == 'EnumStaticCall':
            return node.method == 'fromString'
        if isinstance(node, BinaryExpr) and self.int_division_can_fail(node):
            return True
        if type(node).__name__ in ('BinaryExpr', 'UnaryExpr') and node.operator in ('+', '-', '*') \
                and self.whole_number_operands(node) and not self.wraps(node) \
                and not self.constant_fits(node):
            return not (type(node).__name__ == 'UnaryExpr'
                        and type(node.operand).__name__ == 'LiteralExpr')   # -5 is just a number
        if isinstance(node, (BinaryExpr, InterpolatedStringExpr)):
            return self._makes_limited_string(node)
        return False

    def array_length_code(self, array):
        """C code for a fixed-size array's length: its size, or an `int[]` parameter's hidden
        length - None when unknown."""
        kind = getattr(array, 'inferred_type', None)
        if isinstance(kind, ArrayType) and kind.size is not None:
            return str(kind.size)
        if isinstance(array, IdentifierExpr):
            return array_length_name(array.name)
        return None

    def checked_array_index(self, node, index_code: str) -> str:
        """`a[i]` on a fixed-size array: i checked against its length (Task 27.1) - left as
        it is when i is a number written in the source and inside the array."""
        length = self.array_length_code(node.array)
        if length is None:
            return index_code
        index = node.index
        if type(index).__name__ == 'LiteralExpr' and isinstance(index.value, int) \
                and length.isdigit() and 0 <= index.value < int(length):
            return index_code
        return self.checked_code(f'fusion_index({index_code}, {length}, {self._where(node)})', 'int')

    def loop_change_check(self, now: str, before: str, iterable_type, node) -> str:
        """A for loop over a List / Map whose elements were added or removed meanwhile: a
        ModifiedWhileLoopingError (Task 27.2e, user decision 2026-10-17)."""
        what = 'Map' if isinstance(iterable_type, MapType) else 'List'
        if getattr(iterable_type, 'array_form', False):
            what = 'array'                              # a growable array (45.7)
        change = 'a key was added or removed' if what == 'Map' else 'an element was added or removed'
        return (f'if ({now} != {before}) {{ fusion_fail(FUSION_KIND_ModifiedWhileLoopingError, '
                f'{self._where(node)}, "the {what} changed while a for loop went over it ({change} '
                f'inside the loop)"); goto {self.fail_label()}; }}')

    @staticmethod
    def whole_number_operands(node) -> bool:
        """int (or byte, short) arithmetic - its result is an int (Task 27.2b, 47.1)."""
        whole = ('int', 'byte', 'short')
        operands = [node.operand] if type(node).__name__ == 'UnaryExpr' else [node.left, node.right]
        return all(getattr(getattr(o, 'inferred_type', None), 'name', None) in whole for o in operands)

    @staticmethod
    def wide_kind(node):
        """Whole-number arithmetic with a long, int128 or int256 in it - the kind it is done in, its result's
        type (47.1, 47.7); None for int arithmetic or anything else."""
        from .c_wide import widest_whole
        operands = [node.operand] if type(node).__name__ == 'UnaryExpr' else [node.left, node.right]
        kind = widest_whole([getattr(getattr(o, 'inferred_type', None), 'name', None) for o in operands])
        return kind if kind in ('long', 'int128', 'int256') else None

    @staticmethod
    def whole_c_type(kind: str) -> str:
        return {'int': 'int', 'long': 'long long', 'int128': 'fusion_int128', 'int256': 'fusion_int256'}[kind]

    def wraps(self, node) -> bool:
        """Arithmetic that wraps around: [numbers] overflowWrap (Task 32.0 - it was [safety]
        mode = "unsafe"), or inside an unchecked block."""
        return getattr(self, 'overflow_wrap', False) or getattr(node, 'unchecked', False)

    @staticmethod
    def constant_value(node):
        """The value of whole-number arithmetic made only of numbers written in the source
        (60 * 60 * 24), or None."""
        return ErrorsMixin._constant(node)[0]

    @staticmethod
    def _constant(node):
        """(the value or None, whether every step fits an int) - worked out once a node and kept on it, so a long
        chain `1 + 2 + ... ` is one walk, not one a step (HP.10: 3,000 terms took minutes)."""
        kept = getattr(node, '_constant_kept', None)
        if kept is not None:
            return kept
        kind = type(node).__name__
        result = (None, False)
        if kind == 'LiteralExpr' and isinstance(node.value, int) and not isinstance(node.value, bool):
            result = (node.value, True)
        elif kind == 'UnaryExpr' and node.operator == '-':
            inner, fits = ErrorsMixin._constant(node.operand)
            result = (None, False) if inner is None else (-inner, fits)
        elif kind == 'BinaryExpr' and node.operator in ('+', '-', '*'):
            left, left_fits = ErrorsMixin._constant(node.left)
            right, right_fits = ErrorsMixin._constant(node.right)
            if left is not None and right is not None:
                value = {'+': left + right, '-': left - right, '*': left * right}[node.operator]
                result = (value, left_fits and right_fits and -2147483648 <= value <= 2147483647)
        try:
            node._constant_kept = result
        except AttributeError:
            pass                                  # a node that can't hold it - worked out again next time
        return result

    @staticmethod
    def constant_fits(node) -> bool:
        """Numbers written in the source whose result (and every step) fits - nothing to check."""
        if type(node).__name__ != 'BinaryExpr':
            return False
        value, fits = ErrorsMixin._constant(node)
        return value is not None and fits

    @staticmethod
    def int_division_can_fail(node) -> bool:
        """Whole numbers divided (/ or %) by something that may be zero (Task 26.12) - a
        written number other than 0 can't be."""
        if node.operator not in ('/', '%'):
            return False
        whole = ('int', 'byte', 'short', 'long', 'int128', 'int256')
        if getattr(getattr(node.left, 'inferred_type', None), 'name', None) not in whole or \
                getattr(getattr(node.right, 'inferred_type', None), 'name', None) not in whole:
            return False
        right = node.right
        return not (type(right).__name__ == 'LiteralExpr' and right.value not in (0, -1))

    def _makes_limited_string(self, node) -> bool:
        """With [strings] maxLength set, a new string can be too long."""
        kind = getattr(node, 'inferred_type', None)
        return getattr(self, 'max_length', None) is not None and isinstance(kind, PrimitiveType) \
            and kind.name == 'string' and (not isinstance(node, BinaryExpr) or node.operator == '+')

    def _null_checked(self, value) -> bool:
        """An object used through `.` - checked for null, unless it is `this`."""
        return self.is_class_type(getattr(value, 'inferred_type', None)) and \
            not (isinstance(value, IdentifierExpr) and value.name == 'this')

    def call_can_fail(self, node: CallExpr, failing=None) -> bool:
        failing = self.failing_functions if failing is None else failing
        declaration = getattr(node, 'callee_declaration', None)
        if isinstance(declaration, FunctionDecl):
            params, arguments = declaration.parameters, node.arguments
            if getattr(node, 'struct_method', False) and params and params[0].name == 'this' \
                    and arguments and self._null_checked(arguments[0]):
                return True                 # a method called on a null object (Task 32.10b)
            return declaration.name in failing
        list_method = getattr(node, 'list_method', None)
        if list_method in _FAILING_LIST_METHODS:
            return True
        # D.139 (52.10): a List never holds null - adding an object or an enum may be refused
        if list_method in ('add', 'insert'):
            element = getattr(getattr(node, 'list_type', None), 'element_type', None)
            if self.is_class_type(element) or type(element).__name__ == 'EnumType':
                return True
        # options (Task 32.14): a change may be refused - checked once a program uses them
        if getattr(self, 'collection_options', False) and (
                list_method in ('add', 'insert', 'removeAt', 'remove', 'clear', 'sort', 'sortBy')
                or getattr(node, 'map_method', None) in ('remove', 'clear')):
            return True
        if list_method in _CALLING_LIST_METHODS:
            return getattr(self, 'value_calls_fail', True)
        if list_method is not None or getattr(node, 'map_method', None):
            return False
        if isinstance(node.callee, IdentifierExpr) and node.callee.name in self._STRING_BUILTINS \
                and not isinstance(getattr(node.callee, 'inferred_type', None), FunctionType):
            name = node.callee.name
            arguments = node.resolved_arguments or node.arguments
            if name == 'toString' and arguments and self._is_bytes(arguments[0]):
                return True                       # bytes that aren't valid text
            return self._STRING_BUILTINS[name][1] or self._makes_limited_string(node)
        if not isinstance(node.callee, IdentifierExpr) or \
                isinstance(getattr(node.callee, 'inferred_type', None), FunctionType):
            # A call through a function value - it may be a function that fails
            return getattr(self, 'value_calls_fail', True)
        return False

    # ------------------------------------------------------------------ failure targets and sites

    def function_fail_target(self, name: str, return_type) -> dict:
        return {'kind': 'function', 'main': name == 'main', 'return_type': return_type,
                'scope_index': len(self.cleanup_scopes) - 1, 'temp_level': 0}

    def open_fail_site(self, node=None) -> dict:
        site = {'label': None, 'target': None, 'temps': self.stmt_temps[-1], 'node': node,
                'function': getattr(self, 'trace_function', None),
                'owned': [len(scope['vars']) for scope in self.cleanup_scopes]}
        self.fail_sites.append(site)
        return site

    def fail_label(self) -> str:
        """The label a failing call in the current statement jumps to."""
        site = self.fail_sites[-1]
        if site['label'] is None:
            self.fail_count = getattr(self, 'fail_count', 0) + 1
            site['label'] = f'fusion_fail_{self.fail_count}'
            site['target'] = self.fail_targets[-1]
            site['target']['used'] = True     # a try's catch / finally path is needed
        return site['label']

    def close_fail_site(self, site: dict) -> None:
        """The statement's failure block: free what it and the code before it hold, then
        go on to the target."""
        self.fail_sites.pop()
        if site['label'] is None:
            return
        target = site['target']
        self.emit('if (0) {')
        self.indent()
        self.emit(f'{site["label"]}:;')
        if site.get('unlock'):
            self.emit(site['unlock'])     # the service the statement locked (42.52c)
        homes = 0
        for index in range(len(site['owned']) - 1, target['scope_index'] - 1, -1):
            homes |= self.cleanup_scopes[index].get('go_home', 0)
        if homes:
            # the error leaves blocks that started threads: they are asked to stop and waited for, before what they
            # borrow is freed; the parent's error lists them (42.52g, D.399, D.400)
            self.emit(f'fusion_go_stop(&fusion_go_g, {homes}ULL);')
        if getattr(self, 'stack_traces', True) and site.get('node') is not None and site.get('function'):
            # Task 67.1: the error passed this function, at this statement
            name = escape_c_text(site['function'], '"')
            self.emit(f'fusion_trace_add("{name}", {self._where(site["node"])});')
        for temps in self.stmt_temps[target['temp_level']:] + [site['temps']]:
            for name, type_node in temps:
                for line in self.free_lines(type_node, name):
                    self.emit(line)
        for index in range(len(site['owned']) - 1, target['scope_index'] - 1, -1):
            for name, type_node in reversed(self.cleanup_scopes[index]['vars'][:site['owned'][index]]):
                for line in self.free_lines(type_node, name):
                    self.emit(line)
        for line in self._fail_action(target):
            self.emit(line)
        self.dedent()
        self.emit('}')

    def _fail_action(self, target: dict) -> list:
        if target['kind'] != 'function':
            return [f'goto {target["label"]};']
        if target.get('go'):            # its threads joined first (42.52b)
            return ['fusion_go_quiet(&fusion_go_g);'] + self._fail_action(dict(target, go=False))
        if target['main']:
            return ['fusion_uncaught();', 'return 1;']
        return_type = target['return_type']
        if return_type is None or (isinstance(return_type, PrimitiveType) and return_type.name == 'void'):
            return ['return;']
        if isinstance(return_type, ArrayType):
            wrapper = self.array_wrapper_name(return_type)
            return [f'return ({wrapper}){{{self._default_value_code(return_type)}}};']
        return [f'return {self._default_value_code(return_type)};']

    def checked_call(self, code: str, node) -> str:
        """A call (or another expression) that can fail, checked right after it runs."""
        result = node.inferred_type
        if result is None or (isinstance(result, PrimitiveType) and result.name == 'void'):
            return self.checked_code(code, None)
        # A new value a failed call still handed back is freed before the error goes on
        free = ' '.join(self.free_lines(result, 'fusion_r')) \
            if not isinstance(result, ArrayType) and self.is_fresh(node) else ''
        return self.checked_code(code, self.return_c_type(result), free)

    def checked_code(self, code: str, c_type, free: str = '') -> str:
        """`code` with a check right after it - c_type is its C type, None for no value;
        `free` frees fusion_r when it fails."""
        if not getattr(self, 'fail_sites', None):
            return code     # not inside a statement (nothing can fail there)
        label = self.fail_label()
        if c_type is None:
            return f'__extension__ ({{ {code}; if (fusion_failed) goto {label}; }})'
        on_fail = f'{{ {free} goto {label}; }}' if free else f'goto {label};'
        return (f'__extension__ ({{ {c_type} fusion_r = {code}; '
                f'if (fusion_failed) {on_fail} fusion_r; }})')

    # ------------------------------------------------------------------ error types (26.9, 26.12)

    def error_kind_number(self, decl) -> int:
        if decl is None:
            return 0
        if decl.builtin:
            return BUILTIN_ERROR_NAMES.index(decl.name) + 1
        return self.error_kinds[decl.name]

    @staticmethod
    def _data_decl(decl):
        """The error type whose struct holds decl's fields: the nearest in its line with
        fields of its own (a type adding none shares its parent's) - None when it has none."""
        for d in reversed(_chain(decl)):
            if d.fields:
                return d
        return None

    def _errdata(self, decl) -> str:
        return f'fusion_errdata_{self._mangle_function_name(decl.name)}'

    def _errfield_path(self, decl, field_owner, field) -> str:
        """Where a field sits in decl's data: a parent's fields are inside `base`."""
        holders = [d for d in _chain(self._data_decl(decl)) if d.fields]
        depth = len(holders) - 1 - holders.index(field_owner)
        return 'base.' * depth + self._field_name(field.name)

    def error_type_section_lines(self, program) -> list:
        """Per error type with fields of its own: a struct (the parent's data first, as
        `base`, so a subtype's data is also its parent's) and make / copy / free / read
        helpers - then the table of every error type, set as main starts. Fusion's own
        FileError data is in the runtime (c_errors ERRORS_LIBRARY)."""
        decls = [d for d in program.declarations if isinstance(d, ErrorDecl) and not d.builtin]
        self.error_kinds = {}
        ordered = []
        for decl in decls:
            for d in _chain(decl):
                if d not in ordered and not d.builtin:
                    ordered.append(d)
        for number, decl in enumerate(ordered, len(BUILTIN_ERROR_NAMES) + 1):
            self.error_kinds[decl.name] = number
        if not ordered:
            return []
        lines = ['// Error types (Task 26.9)']
        for decl in (d for d in ordered if d.fields):
            data, parent_data = self._errdata(decl), self._data_decl(decl.parent_declaration)
            lines.append(f'typedef struct {data} {{')
            if parent_data is not None:
                lines.append(f'    {self._errdata(parent_data)} base;')
            for f in decl.fields:
                lines.append(f'    {self.map_type(f.field_type)} {self._field_name(f.name)};')
            lines.append(f'}} {data};')
        for decl in (d for d in ordered if d.fields):
            lines += self._error_data_helpers(decl)
        lines.append('static const fusion_error_kind fusion_error_kind_table[] = {')
        lines += ['    ' + row + ',' for row in BUILTIN_KIND_ROWS]
        for decl in ordered:
            holder = self._data_decl(decl)
            functions = f'{self._errdata(holder)}_copy, {self._errdata(holder)}_free' \
                if holder is not None else 'NULL, NULL'
            # err.kind: the name as written, without the module (files.MyError -> MyError)
            lines.append(f'    {{"{decl.name.split(".")[-1]}", '
                         f'{self.error_kind_number(decl.parent_declaration)}, {functions}}},')
        lines += ['};', '']
        return lines

    def _error_data_helpers(self, decl) -> list:
        data, number = self._errdata(decl), self.error_kind_number(decl)
        fields = [(d, f) for d in _chain(decl) for f in d.fields]
        params = ', '.join([f'{self.map_type(f.field_type)} {self._field_name(f.name)}'
                           for _, f in fields]) or 'void'
        lines = [f'static inline void* {data}_new({params}) {{',
                 f'    {data}* d = ({data}*)fusion_alloc(sizeof({data}));',
                 f'    memset(d, 0, sizeof({data}));']
        for owner, f in fields:
            lines.append(f'    d->{self._errfield_path(decl, owner, f)} = {self._field_name(f.name)};')
        lines += ['    return d;', '}',
                  f'static void* {data}_copy(void* p) {{',
                  f'    {data}* r = ({data}*)fusion_alloc(sizeof({data}));',
                  f'    *r = *({data}*)p;']
        for owner, f in fields:
            if self.is_managed(f.field_type):
                path = self._errfield_path(decl, owner, f)
                lines.append(f'    r->{path} = {self.copy_code(f.field_type, "r->" + path)};')
        lines += ['    return r;', '}',
                  f'static void {data}_free(void* p) {{',
                  f'    {data}* d = ({data}*)p;']
        for owner, f in fields:
            for line in self.free_lines(f.field_type, 'd->' + self._errfield_path(decl, owner, f)):
                lines.append('    ' + line)
        lines += ['    (void)d;', '    fusion_dealloc(p);', '}',
                  # Reading a field: from this type or a subtype - else the field's default
                  f'static inline {data}* {data}_of(fusion_error e) {{',
                  f'    static {data} none; static int ready = 0;',
                  f'    if (e.extra && fusion_error_is(e.kind, {number})) return ({data}*)e.extra;',
                  '    if (!ready) {',
                  '        memset(&none, 0, sizeof none);']
        for owner, f in fields:
            default = self.visit(f.default_value) if f.default_value is not None \
                else self._default_value_code(f.field_type)
            lines.append(f'        none.{self._errfield_path(decl, owner, f)} = {default};')
        lines += ['        ready = 1;', '    }', '    return &none;', '}']
        return lines

    # ------------------------------------------------------------------ Error values

    def visit_ErrorMakeExpr(self, node) -> str:
        string = PrimitiveType(location=node.location, name='string')
        values = list(node.resolved_arguments or node.arguments)
        message = self.owned_value(values[0], string)
        code = self.visit(values[1]) if len(values) > 1 and values[1] is not None else '0'
        where = f'FUSION_STR({self._where(node)})'
        decl = node.declaration
        if decl is None:
            made = f'fusion_error_make({message}, {code}, {where})'
        else:
            # An error type: its number, and its fields on the heap (Tasks 26.9, 26.12)
            fields = [f for d in _chain(decl) for f in d.fields]
            holder = self._data_decl(decl)
            data = ', '.join([self.owned_value(v, f.field_type) for v, f in zip(values[2:], fields)])
            extra = f'{self._errdata(holder)}_new({data})' if holder is not None else 'NULL'
            made = (f'fusion_error_make_kind({message}, {code}, {where}, '
                    f'{self.error_kind_number(decl)}, {extra})')
        if id(node) in getattr(self, 'consumed', set()):
            return made
        return self.fresh_temporary(made, node.inferred_type)

    def error_field_code(self, node) -> str:
        """err.path - a custom error type's field (read only); the field's default when the
        error held is another type (Task 26.9)."""
        error_type = node.object.inferred_type
        decl = error_type.declaration
        owner = next(d for d in reversed(_chain(decl)) if any(f.name == node.member for f in d.fields))
        field = next(f for f in owner.fields if f.name == node.member)
        holder = self._data_decl(decl)
        return f'{self._errdata(holder)}_of({self.visit(node.object)})->{self._errfield_path(decl, owner, field)}'

    def visit_WidenExpr(self, node) -> str:
        """An int used as a float, checked to fit exactly (Task 27.2f) - a long as a float or a
        double too (47.1)."""
        source = getattr(getattr(node.operand, 'inferred_type', None), 'name', 'int')    # never int128 / int256
        target = getattr(getattr(node, 'inferred_type', None), 'name', 'float')
        if target == 'decimal':        # a whole number as a decimal, scale 0 - always exact (47.8)
            return f'fusion_decimal_of_whole({self.visit(node.operand)})'
        if target == 'money':          # a whole number (scale 0) or written-number arithmetic (47.2)
            if source == 'decimal':
                return self.checked_code(f'fusion_money_from_decimal({self.visit(node.operand)}, '
                                         f'{self._where(node)})', 'fusion_money')
            return f'fusion_money_of((int64_t)({self.visit(node.operand)}), 0)'
        function = f'fusion_{"long" if source == "long" else "int"}_to_{target}'
        return self.checked_code(f'{function}({self.visit(node.operand)}, {self._where(node)})', target)

    def visit_ErrorActiveExpr(self, node) -> str:
        return f'(({self.visit(node.operand)}).active)'

    def raise_code(self, value) -> str:
        """`return Error(...)` in a function that can fail: start the error on its way - its first trace line this
        function's return (67.1)."""
        code = f'fusion_raise({self.owned_value(value, ErrorType(location=value.location))})'
        function = getattr(self, 'trace_function', None)
        if getattr(self, 'stack_traces', True) and function:
            name = escape_c_text(function, '"')
            code += f'; if (fusion_failed) fusion_trace_add("{name}", {self._where(value)})'
        return code

    # ------------------------------------------------------------------ try / catch / finally

    def _loop_count(self) -> int:
        return sum(1 for scope in self.cleanup_scopes if scope['kind'] == 'loop')

    def visit_TryStmt(self, node) -> str:
        self.fail_count = getattr(self, 'fail_count', 0) + 1
        n = self.fail_count
        catch_label, fin_label, end_label = f'fusion_catch_{n}', f'fusion_finerr_{n}', f'fusion_tryend_{n}'
        finally_body = node.finally_body
        if finally_body is not None:
            self.finally_stack.append({'body': finally_body, 'loops': self._loop_count(),
                                       'targets': len(self.fail_targets)})
        target = catch_label if node.catches else fin_label
        body_target = {'kind': 'try', 'label': target, 'scope_index': len(self.cleanup_scopes),
                       'temp_level': len(self.stmt_temps)}
        self.fail_targets.append(body_target)
        self.visit_in_c_block(node.body)
        self.fail_targets.pop()
        self.emit_line(f'goto {end_label}')
        # Only paths something can jump to are written (no unused labels)
        catch_used = bool(node.catches) and body_target.get('used')
        finally_used = not node.catches and body_target.get('used')

        if catch_used:
            self.emit('if (0) {')
            self.indent()
            self.emit(f'{catch_label}:;')
            catch_target = {'kind': 'try', 'label': fin_label,
                            'scope_index': len(self.cleanup_scopes),
                            'temp_level': len(self.stmt_temps)}
            if finally_body is not None:
                # An error in the catch still runs the finally
                self.fail_targets.append(catch_target)
            # The first catch whose type matches the error takes it (Task 26.11)
            catches_all = False
            for clause in node.catches:
                decl = getattr(clause.error_type, 'declaration', None)
                if clause.error_type is None or decl is None:
                    catches_all = True
                    self.emit('{')
                else:
                    self.emit(f'if (fusion_error_is(fusion_err.kind, {self.error_kind_number(decl)})) {{')
                self.indent()
                self.push_scope('block')
                name = clause.name or f'fusion_caught_{n}'
                self.emit_line(f'fusion_error {name} = fusion_take_error()')
                self.register_owned(name, ErrorType(location=node.location), node.location)
                self.visit(clause.body)
                self.pop_scope()
                self.emit_line(f'goto {end_label}')
                self.dedent()
                self.emit('}')
                if catches_all:
                    break
            if finally_body is not None:
                self.fail_targets.pop()
                finally_used = finally_used or catch_target.get('used')
            if not catches_all:
                # No catch matched: the error goes on - through the finally, if there is one
                if finally_body is not None:
                    self.emit_line(f'goto {fin_label}')
                    finally_used = True
                else:
                    self.emit_line(f'goto {self.fail_label()}')
            self.dedent()
            self.emit('}')

        if finally_body is not None:
            self.finally_stack.pop()
        if finally_used:
            # An error passing through: run the finally, then send the error on
            self.emit('if (0) {')
            self.indent()
            self.emit(f'{fin_label}:;')
            self.push_scope('block')
            saved = f'fusion_saved_{n}'
            self.emit_line(f'fusion_error {saved} = fusion_take_error()')
            self.register_owned(saved, ErrorType(location=node.location), node.location)
            self.visit_in_c_block(finally_body)
            self.emit_line(f'fusion_raise({saved}); {saved} = (fusion_error){{0}}')
            self.pop_scope()
            self.emit_line(f'goto {self.fail_label()}')
            self.dedent()
            self.emit('}')
        self.emit(f'{end_label}:;')
        if finally_body is not None:
            self.visit_in_c_block(finally_body)
        return ''

    def visit_ThrowStmt(self, node) -> str:
        self.emit_line(f'fusion_raise({self.owned_value(node.value, ErrorType(location=node.location))})')
        if isinstance(node.value, ErrorMakeExpr):
            self.emit_line(f'goto {self.fail_label()}')        # always an error
        else:
            self.emit_line(f'if (fusion_failed) goto {self.fail_label()}')   # err may hold none
        return ''

    def visit_in_c_block(self, block) -> None:
        """A block in braces of its own: names declared inside don't clash with a sibling
        block's in C (`try` after `try`, a finally copied in twice)."""
        self.emit('{')
        self.indent()
        self.visit(block)
        self.dedent()
        self.emit('}')

    def emit_finally_for_exit(self, leaving: str, error_pending: bool = False,
                              from_depth: int = None, loops_from: int = None) -> None:
        """Before a return (leaving 'function') or a break / continue (leaving 'loop'):
        run the finally of every try being left, innermost first. While one runs, it is no
        longer "being left", and errors in it go to the targets outside its try."""
        if not getattr(self, 'finally_stack', None):
            return
        loops = self._loop_count()
        entries = [e for e in self.finally_stack if leaving == 'function' or e['loops'] == loops]
        if from_depth is not None:
            entries = self.finally_stack[from_depth:]     # break leaving a match (30.12)
        if loops_from is not None:                        # `break outer`: every try inside that loop (56.3)
            entries = [e for e in self.finally_stack if e['loops'] >= loops_from]
        if not entries:
            return
        saved_stack, saved_targets = self.finally_stack, self.fail_targets
        holder = None
        if error_pending:
            self.fail_count = getattr(self, 'fail_count', 0) + 1
            holder = f'fusion_pending_{self.fail_count}'
            self.emit_line(f'fusion_error {holder} = fusion_take_error()')
        try:
            for entry in reversed(entries):
                index = saved_stack.index(entry)
                self.finally_stack = saved_stack[:index]
                self.fail_targets = saved_targets[:entry['targets']]
                self.visit_in_c_block(entry['body'])
        finally:
            self.finally_stack, self.fail_targets = saved_stack, saved_targets
        if holder:
            self.emit_line(f'fusion_raise({holder})')

    # ------------------------------------------------------------------ capturing

    def capture_declaration(self, node) -> None:
        """`Ship s, Error err = loadShip(f)` / `Error e = save(s)`: any error the right side
        raises is taken into the Error variable instead of travelling on."""
        self.fail_count = getattr(self, 'fail_count', 0) + 1
        label = f'fusion_cap_{self.fail_count}'
        error_type = ErrorType(location=node.location)
        capture_only = getattr(node, 'capture_only', False)
        error_name = node.name if capture_only else node.error_name
        if not capture_only:
            self.emit_line(f'{self.map_type(node.var_type)} {node.name} = '
                           f'{self._default_value_code(node.var_type)}')
        self.emit_line(f'fusion_error {error_name} = ((fusion_error){{0}})')
        self.fail_targets.append({'kind': 'capture', 'label': label,
                                  'scope_index': len(self.cleanup_scopes),
                                  'temp_level': len(self.stmt_temps)})
        if type(node.initializer).__name__ == 'FallbackExpr':
            node.initializer.capture_into = error_name     # f() ? default: its error kept here (67.3)
        try:
            if capture_only:
                code = self.visit(node.initializer)
                if code:
                    self.emit_line(f'(void)({code})' if not code.startswith('__extension__') else code)
            else:
                self.emit_line(f'{node.name} = {self.owned_value(node.initializer, node.var_type)}')
        finally:
            self.fail_targets.pop()
        self.emit(f'if (0) {{ {label}: {error_name} = fusion_take_error(); }}')
        if not capture_only:
            self.register_owned(error_name, error_type, node.location)

    # ------------------------------------------------------------------ ? after a call (67.3, D.269)

    def visit_FallbackExpr(self, node) -> str:
        """`Config c, Error err = loadConfig("x") ? defaults` (D.269): the call's value, or - when it (or anything
        in it) failed - the default, the error kept in the captured variable (never lost). A failure inside the
        call jumps to this expression's own label instead of the statement's. A managed result is owned either
        way."""
        result = node.inferred_type
        managed = self.is_managed(result)
        self.fail_count = getattr(self, 'fail_count', 0) + 1
        n = self.fail_count
        label, done, value = f'fusion_fb_{n}', f'fusion_fbd_{n}', f'fusion_fv_{n}'
        self.fail_sites.append({'label': label, 'target': {'kind': 'fallback', 'used': True},
                                'temps': self.stmt_temps[-1] if self.stmt_temps else [], 'node': None,
                                'function': None, 'owned': [len(s['vars']) for s in self.cleanup_scopes]})
        try:
            call = self.owned_value(node.call, result) if managed else self.visit(node.call)
        finally:
            self.fail_sites.pop()
        default = self.owned_value(node.default, result) if managed else self.visit(node.default)
        into = getattr(node, 'capture_into', None)
        keep = (f'fusion_error_set(&{into}, fusion_take_error());' if into else
                '{ fusion_error fusion_dropped = fusion_take_error(); fusion_error_free(&fusion_dropped); }')
        code = (f'__extension__ ({{ {self.return_c_type(result)} {value} = {call}; goto {done}; '
                f'{label}: __attribute__((unused)); {keep} '
                f'{value} = {default}; {done}:; {value}; }})')
        if managed and id(node) not in self.consumed:
            return self.fresh_temporary(code, result)
        return code

    def check_fail_mark(self, node, can_fail: bool) -> None:
        """`f()?` (67.3, D.269): a mark on a call that can't fail is a warning; with [errors] markFailing a call
        of the program's own whose error can leave this function, unmarked, is one too."""
        if getattr(node, 'fail_mark', False):
            if not can_fail:
                self.warn("'?' after a call that can't fail - nothing can leave here", node,
                          "remove the '?'")
            return
        if not getattr(self, 'mark_failing', False) or not can_fail or not self.fail_targets:
            return
        site_target = (self.fail_sites[-1].get('target') or {}) if self.fail_sites else {}
        if self.fail_targets[-1]['kind'] != 'function' or site_target.get('kind') == 'fallback':
            return                      # caught by a try, captured, or given a default
        if not isinstance(getattr(node, 'callee_declaration', None), FunctionDecl):
            return
        where = (getattr(getattr(node, 'location', None), 'filename', '') or '').replace('\\', '/')
        if '/stdlib/' in where or where.startswith('<'):
            return                      # Fusion's own library code
        name = node.callee_declaration.name
        self.warn(f"'{name}' can fail and its error leaves here unmarked ([errors] markFailing)", node,
                  f"write '{name}(...)?', capture the error, or call it inside a try")

    def warn(self, message: str, node, fix: str = None) -> None:
        """A warning found while writing the C (67.3) - main.py shows it with the others."""
        if not hasattr(self, 'warnings'):
            self.warnings = []
        entry = (message, getattr(node, 'location', None), fix)
        if entry not in self.warnings:          # a call written once may be visited twice
            self.warnings.append(entry)
