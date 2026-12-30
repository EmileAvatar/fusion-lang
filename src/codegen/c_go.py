"""`go f(...)` and the waits the compiler places (Task 42.52b - the service prototype; D.396, D.397).

files/taskSummary2.md truth tables C and D. A function with a `go` keeps its threads in one group
(`fusion_go_g`); each thread a record with a mask - a bit per variable it was given, and a bit for the scope it
belongs to. `plan_waits` runs before the C is written and puts `GoWaitStmt`s into the function's blocks:

- before the first statement that uses a variable a thread was given (reads, changes, calls - D.397), at the go's
  own level and each level out to its home; `go g(x)` itself is not a use - x is copied when the thread starts
- at the end of the block that started it; started in a loop - right after the outermost loop (never at each pass)
- before every `return`, and at the end of the function: every thread (none outlives its function - D.263)

A wait joins those threads in the order started; one failure is thrown as it is, several as one Error - "2 threads
failed:" and a line each (D.396). On an error leaving the function the threads are joined first and their own
errors dropped - the function's error goes on (a prototype limit).
"""

from dataclasses import fields as dataclass_fields, is_dataclass

from .c_runtime import escape_c_text
from src.parser.ast_nodes import (AssignmentStmt, BlockStmt, CallExpr, GoStopCheckStmt, ExpressionStmt, ForStmt, FunctionDecl, GoWaitStmt, IdentifierExpr,
                                  LambdaExpr, ReturnStmt, ServiceGiveStmt, ServiceType, TryStmt,
                                  VarDeclStmt, WhileStmt)
from src.utils.deep import any_of  # a walk that recurses - no C limit (HP.10)

GROUP = 'fusion_go_g'
ALL = 'UINT64_MAX'

GO_LIBRARY = r'''
// ---- go (Task 42.52b): a function's threads, waited for where the compiler places it (D.397, D.396) ----
typedef struct fusion_go_record {
    fusion_thread thread; uint64_t mask; fusion_error error; void* args;
    int stop, done, finished_before; const char* name;      // asked to stop / ended / ended before it was asked (42.52g)
} fusion_go_record;
// A thread's own stop flag (NULL in main) - checked at its safe points (42.52g, D.399)
static FUSION_TLS int* fusion_stop_flag = NULL;
static FUSION_TLS int fusion_stopping = 0;
static inline int fusion_stop_asked(const char* where) {
    if (!fusion_stop_flag || fusion_stopping || !fusion_atomic_get(fusion_stop_flag)) return 0;
    fusion_stopping = 1;              // asked once - its own clean-up runs on
    fusion_fail(FUSION_KIND_CancelledError, where, "the thread was asked to stop - its parent failed");
    return 1;
}
typedef struct { fusion_go_record** items; int n, cap; } fusion_go_group;
static inline fusion_go_record* fusion_go_add(fusion_go_group* g, uint64_t mask, void* args, const char* name) {
    if (g->n == g->cap) {
        g->cap = g->cap ? g->cap * 2 : 8;
        g->items = (fusion_go_record**)realloc(g->items, (size_t)g->cap * sizeof(fusion_go_record*));
        if (!g->items) fusion_fatal("out of memory");
    }
    fusion_go_record* r = (fusion_go_record*)calloc(1, sizeof(fusion_go_record));
    if (!r) fusion_fatal("out of memory");
    r->mask = mask; r->args = args; r->name = name;
    g->items[g->n++] = r;
    return r;
}
// Join every thread whose mask meets `mask`, in the order started; their failures thrown here - one as it is,
// several as one Error, a line each (D.396)
static inline void fusion_go_wait(fusion_go_group* g, uint64_t mask, const char* where) {
    int kept = 0, failed = 0;
    fusion_error first = {0};
    char* text = NULL; int len = 0, room = 0;
    for (int i = 0; i < g->n; i++) {
        fusion_go_record* r = g->items[i];
        if (!(r->mask & mask)) { g->items[kept++] = r; continue; }
        if (fusion_stop_flag)     // a thread waiting for its own: asked to stop, it asks them too (42.52i - a grandchild)
            while (!fusion_atomic_get(&r->done)) {
                if (fusion_atomic_get(fusion_stop_flag)) fusion_atomic_set(&r->stop, 1);
                fusion_thread_pause();
            }
        fusion_thread_join(r->thread);
        if (r->error.active) {
            failed++;
            const char* message = fusion_error_text(r->error);
            int need = 8;
            while (message[need - 8]) need++;
            if (len + need >= room) {
                room = (len + need) * 2 + 64;
                text = (char*)realloc(text, (size_t)room);
                if (!text) fusion_fatal("out of memory");
            }
            len += snprintf(text + len, (size_t)(room - len), "\n  - %s", message);
            if (failed == 1) first = r->error; else fusion_error_free(&r->error);
        }
        free(r);
    }
    g->n = kept;
    if (kept == 0) { free(g->items); g->items = NULL; g->cap = 0; }
    if (failed == 1) fusion_raise(first);
    else if (failed > 1) {
        fusion_error_free(&first);
        char head[64];
        int n = snprintf(head, sizeof head, "%d threads failed:", failed);
        char* all = (char*)malloc((size_t)(n + len + 1));
        if (!all) fusion_fatal("out of memory");
        memcpy(all, head, (size_t)n); memcpy(all + n, text, (size_t)len); all[n + len] = 0;
        fusion_raise_text(0, NULL, where, all, n + len);
        free(all);
    }
    free(text);
}
// ---- service int / long (Task 42.52c): a block - a lock, the handles, the value - freed with its last handle ----
typedef struct { fusion_lock lock; int handles; void (*drop)(void*); } fusion_service_head;
typedef struct { fusion_service_head head; int value; } fusion_service_int;
typedef struct { fusion_service_head head; long long value; } fusion_service_long;
typedef struct { fusion_service_head head; void* value; } fusion_service_obj;     // an object (42.52d)
static inline void* fusion_service_make(size_t size) {
    fusion_service_head* s = (fusion_service_head*)calloc(1, size);
    if (!s) fusion_fatal("out of memory");
    fusion_lock_init(&s->lock);
    s->handles = 1;
    FUSION_OBJECT_MADE();
    return s;
}
static inline fusion_service_int* fusion_service_new_int(int v) {
    fusion_service_int* s = (fusion_service_int*)fusion_service_make(sizeof(fusion_service_int)); s->value = v; return s;
}
static inline fusion_service_long* fusion_service_new_long(long long v) {
    fusion_service_long* s = (fusion_service_long*)fusion_service_make(sizeof(fusion_service_long)); s->value = v; return s;
}
static inline fusion_service_obj* fusion_service_new_obj(void* v, void (*drop)(void*)) {
    fusion_service_obj* s = (fusion_service_obj*)fusion_service_make(sizeof(fusion_service_obj));
    s->value = v; s->head.drop = drop; return s;
}
static inline void* fusion_service_retain(void* s) { fusion_atomic_add(&((fusion_service_head*)s)->handles, 1); return s; }
static inline void fusion_service_release(void* s) {
    fusion_service_head* h = (fusion_service_head*)s;
    if (h && fusion_atomic_sub(&h->handles, 1) == 0) {
        if (h->drop) h->drop(((fusion_service_obj*)h)->value);      // an object's service lets go of it
        fusion_lock_end(&h->lock); FUSION_OBJECT_FREED(); free(h);
    }
}
// A read on its own (in an if, a return ...): one step - the value copied out under the lock
#define fusion_service_get(s) (__extension__ ({ __typeof__(s) fusion_sv = (s); fusion_lock_take(&fusion_sv->head.lock); \
    __typeof__(fusion_sv->value) fusion_sval = fusion_sv->value; fusion_lock_give(&fusion_sv->head.lock); fusion_sval; }))
// The parent's error leaves the blocks that started these threads (D.399, D.400): each asked to stop, all waited for;
// the parent's error goes on, a line per thread added to its message
static inline void fusion_go_stop(fusion_go_group* g, uint64_t mask) {
    int count = 0;
    for (int i = 0; i < g->n; i++) {
        fusion_go_record* r = g->items[i];
        if (!(r->mask & mask)) continue;
        r->finished_before = fusion_atomic_get(&r->done);
        fusion_atomic_set(&r->stop, 1);
        count++;
    }
    if (count == 0) return;
    char* text = NULL; int len = 0, room = 0, kept = 0;
    for (int i = 0; i < g->n; i++) {
        fusion_go_record* r = g->items[i];
        if (!(r->mask & mask)) { g->items[kept++] = r; continue; }
        fusion_thread_join(r->thread);
        const char* how = r->error.active ? (r->error.kind == FUSION_KIND_CancelledError ? "stopped safely" : "failed: ")
                        : r->finished_before ? "had already finished" : "finished";
        const char* message = r->error.active && r->error.kind != FUSION_KIND_CancelledError ? fusion_error_text(r->error) : "";
        int need = 16;
        while (r->name[need - 16]) need++;
        for (int m = 0; message[m]; m++) need++;
        need += 24;
        if (len + need >= room) {
            room = (len + need) * 2 + 64;
            text = (char*)realloc(text, (size_t)room);
            if (!text) fusion_fatal("out of memory");
        }
        len += snprintf(text + len, (size_t)(room - len), "\n  - %s: %s%s", r->name, how, message);
        fusion_error_free(&r->error);
        free(r);
    }
    g->n = kept;
    if (kept == 0) { free(g->items); g->items = NULL; g->cap = 0; }
    if (fusion_failed) {
        const char* old = fusion_error_text(fusion_err);
        int n = 0;
        while (old[n]) n++;
        char head[64];
        int h = snprintf(head, sizeof head, "\nwhile stopping %d thread%s:", count, count == 1 ? "" : "s");
        char* all = (char*)malloc((size_t)(n + h + len + 1));
        if (!all) fusion_fatal("out of memory");
        memcpy(all, old, (size_t)n); memcpy(all + n, head, (size_t)h); memcpy(all + n + h, text, (size_t)len);
        all[n + h + len] = 0;
        fusion_str_free(&fusion_err.message);
        fusion_err.message = fusion_error_string(all, n + h + len);
        free(all);
    }
    free(text);
}
// An error leaving the function: its threads joined first, their own errors dropped - the function's goes on
static inline void fusion_go_quiet(fusion_go_group* g) {
    for (int i = 0; i < g->n; i++) {
        fusion_thread_join(g->items[i]->thread);
        fusion_error_free(&g->items[i]->error);
        free(g->items[i]);
    }
    free(g->items); g->items = NULL; g->n = 0; g->cap = 0;
}
'''

_SKIP = ('location', 'inferred_type', 'scope', 'declaration', 'callee_declaration', 'resolved_arguments', 'symbol')


def _is_go(node) -> bool:
    return isinstance(node, ExpressionStmt) and getattr(node, 'go', False)


def _children(node):
    if isinstance(node, list):
        return list(node)
    if not is_dataclass(node) or isinstance(node, type):
        return []
    return [getattr(node, f.name) for f in dataclass_fields(node) if f.name not in _SKIP]


def _names(node, out=None, skip_go=True) -> set:
    """The names a statement reads, changes or calls - not inside a `go` (its values are copied at the start)."""
    out = set() if out is None else out
    if isinstance(node, LambdaExpr) or (skip_go and _is_go(node)):
        return out
    if isinstance(node, IdentifierExpr):
        out.add(node.name)
    for child in _children(node):
        _names(child, out, skip_go)
    return out


def _blocks_of(stmt):
    """The blocks directly inside a statement (an if's branches, a loop's body ...) - not inside a lambda."""
    found = []

    def walk(node):
        if isinstance(node, LambdaExpr):
            return
        if isinstance(node, BlockStmt):
            found.append(node)
            return
        for child in _children(node):
            walk(child)
    for child in _children(stmt):
        walk(child)
    return found


class _Planner:
    def __init__(self, function: FunctionDecl, counter):
        self.function, self.counter = function, counter
        self.bits = {}                # a variable's name / a home block's id -> its bit
        self.gos = []                 # (go statement, path: [(block, index), ...] from the body down)
        self.inserts = {}             # id(block) -> {index: mask} - a wait before statement index
        self.ends = {}                # id(block) -> mask - a wait at the block's end
        self.blocks = {}

    def bit(self, key) -> int:
        if key not in self.bits:
            if len(self.bits) >= 63:
                raise NotImplementedError(f"'{self.function.name}' gives its threads more than 63 variables and "
                                          f"scopes - the prototype's limit (42.52)")
            self.bits[key] = len(self.bits)
        return 1 << self.bits[key]

    def find(self, block, path):
        self.blocks[id(block)] = block
        for index, stmt in enumerate(block.statements):
            here = path + [(block, index)]
            if _is_go(stmt):
                self.gos.append((stmt, here))
            for inner in _blocks_of(stmt):
                self.find(inner, here)

    def plan(self):
        self.find(self.function.body, [])
        if not self.gos:
            return False
        for go, path in self.gos:
            call = go.expression
            arguments = call.resolved_arguments if call.resolved_arguments is not None else call.arguments
            given = sorted(_names(arguments, skip_go=False) - self._functions())
            loops = [i for i, (block, index) in enumerate(path) if isinstance(block.statements[index],
                                                                              (WhileStmt, ForStmt))]
            home_level = loops[0] if loops else len(path) - 1
            home_block, home_index = path[home_level]
            mask = self.bit(('home', id(home_block)))
            for name in given:
                mask |= self.bit(name)
            home_block.go_home = getattr(home_block, 'go_home', 0) | self.bit(('home', id(home_block)))
            go.go_mask = mask
            go.go_number = next(self.counter)
            for arg in arguments:      # a plain object promoted for the time: its lock (D.398)
                if getattr(arg, 'go_shared', False) and arg.name not in getattr(self.function, 'service_names', ()):
                    self.function.promoted = getattr(self.function, 'promoted', set()) | {arg.name}
            if loops:      # started in a loop: waited for right after the loop (D.397) - its slot, past the end allowed
                slots = self.inserts.setdefault(id(home_block), {})
                slots[home_index + 1] = slots.get(home_index + 1, 0) | self.bit(('home', id(home_block)))
            else:          # the end of the block that started it
                self.ends[id(home_block)] = self.ends.get(id(home_block), 0) | self.bit(('home', id(home_block)))
            # a wait before the first use of each variable given - at every level out to the home
            for level in range(len(path) - 1, home_level - 1, -1):
                block, index = path[level]
                in_loop = level > home_level
                order = list(range(index + 1, len(block.statements)))
                if in_loop:
                    order += list(range(0, index))      # the next pass runs the statements before it again
                for name in given:
                    for i in order:
                        if name in _names(block.statements[i]):
                            slots = self.inserts.setdefault(id(block), {})
                            slots[i] = slots.get(i, 0) | self.bit(name)
                            break
        self._insert(self.function.body)
        body = self.function.body.statements
        if not (body and isinstance(body[-1], ReturnStmt)):
            body.append(GoWaitStmt(location=self.function.location, mask=ALL))
        self.function.go_group = True
        return True

    def _functions(self) -> set:
        return set(getattr(self, 'function_names', ()))

    def _insert(self, block):
        slots = self.inserts.get(id(block), {})
        out = []
        for index, stmt in enumerate(block.statements):
            for inner in _blocks_of(stmt):
                self._insert(inner)
            if index in slots:
                out.append(GoWaitStmt(location=stmt.location, mask=f'{slots[index]}ULL'))
            if isinstance(stmt, ReturnStmt):
                out.append(GoWaitStmt(location=stmt.location, mask=ALL))
            out.append(stmt)
        if len(block.statements) in slots and not (out and isinstance(out[-1], ReturnStmt)):
            out.append(GoWaitStmt(location=block.location, mask=f'{slots[len(block.statements)]}ULL'))
        end = self.ends.get(id(block))
        if end and block is not self.function.body and not (out and isinstance(out[-1], ReturnStmt)):
            out.append(GoWaitStmt(location=block.location, mask=f'{end}ULL'))
        block.statements[:] = out


def prepare_services(program) -> None:
    """Each service (42.52c) given its C type - a pointer to its block - and each use of it marked: read or changed
    in place (`service_read`), or passed on as itself (`service_handle`, set by the checks)."""
    for decl in program.declarations:
        names = getattr(decl, 'service_names', None)
        if not isinstance(decl, FunctionDecl) or not names:
            continue
        for param in decl.parameters:
            if getattr(param, 'is_service', False) and not isinstance(param.param_type, ServiceType):
                param.param_type = ServiceType(location=param.location, inner=param.param_type)
        for node in _all_nodes(decl.body):
            if isinstance(node, VarDeclStmt) and node.is_service and not isinstance(node.var_type, ServiceType):
                node.var_type = ServiceType(location=node.location, inner=node.var_type)
            elif isinstance(node, IdentifierExpr) and node.name in names and not getattr(node, 'service_handle', False):
                node.service_read = True
            elif isinstance(node, TryStmt) and getattr(node, 'service_run', None) and node.finally_body is not None \
                    and not node.finally_body.statements:
                node.finally_body.statements.append(ServiceGiveStmt(location=node.location, name=node.service_run))


def plan_atomics(program) -> bool:
    """42.52e (Concurrency.md 3.11 rule 2 - the compiler chooses): a `service int` / `long` whose every statement is
    one step on it becomes an atomic, no lock - an assignment to it not reading it a store ('store'); one reading it
    once and calling nothing, so it may be worked out again, a compare-and-swap loop ('cas'); any other statement
    reading it once a load ('load'). One statement that doesn't fit, or a run block on one, and every number service
    keeps its lock - a value changed both ways would lose updates, so the choice is the whole program's."""
    marks = []
    for decl in program.declarations:
        if not isinstance(decl, FunctionDecl) or not getattr(decl, 'service_names', None):
            continue
        numbers = {p.name for p in decl.parameters if getattr(p, 'is_service', False) and _number(p.param_type)}
        for node in _all_nodes(decl.body):
            if isinstance(node, VarDeclStmt) and node.is_service and _number(node.var_type):
                numbers.add(node.name)
        for node in _all_nodes(decl.body):
            if isinstance(node, TryStmt) and getattr(node, 'service_run', None) in numbers:
                return False
            name = getattr(node, 'service_lock', None)
            if name not in numbers:
                continue
            target = node.target if isinstance(node, AssignmentStmt) else None
            parts = [node.value] if target is not None else [node]
            reads = [n for part in parts for n in _all_nodes(part) if isinstance(n, IdentifierExpr) and n.name == name
                     and n is not target and not getattr(n, 'service_handle', False)]
            if isinstance(target, IdentifierExpr) and target.name == name:
                if not reads:
                    marks.append((node, 'store', None))
                elif len(reads) == 1 and not any_of(isinstance(n, CallExpr) for n in _all_nodes(node.value)):
                    marks.append((node, 'cas', reads[0]))
                else:
                    return False
            elif len(reads) == 1:
                marks.append((node, 'load', None))
            else:
                return False
    for node, how, old in marks:
        node.service_atomic = how
        if old is not None:
            old.atomic_old = True
    return True


def _number(kind) -> bool:
    inner = kind.inner if isinstance(kind, ServiceType) else kind
    return getattr(inner, 'name', None) in ('int', 'long')


def _all_nodes(node):
    if isinstance(node, LambdaExpr):
        return
    if is_dataclass(node) and not isinstance(node, type):
        yield node
    for child in _children(node):
        yield from _all_nodes(child)


def _stop_checks(program) -> None:
    """Every function a thread can run - a go's function and all it calls: a safe point at its start and at each
    loop pass (42.52g, D.399). A program without go gets none."""
    functions = {d.name: d for d in program.declarations if isinstance(d, FunctionDecl)}
    todo = [n.expression.callee_declaration.name for d in functions.values() if isinstance(d.body, BlockStmt)
            for n in _all_nodes(d.body) if _is_go(n) and getattr(n.expression, 'callee_declaration', None)]
    seen = set()
    while todo:
        name = todo.pop()
        decl = functions.get(name)
        if name in seen or decl is None or not isinstance(decl.body, BlockStmt) or decl.is_lambda:
            continue
        seen.add(name)
        for node in _all_nodes(decl.body):
            if isinstance(node, CallExpr) and isinstance(getattr(node, 'callee_declaration', None), FunctionDecl):
                todo.append(node.callee_declaration.name)
        if getattr(decl, 'stop_checks', False):
            continue
        decl.stop_checks = True
        decl.body.statements.insert(0, GoStopCheckStmt(location=decl.location))
        for node in list(_all_nodes(decl.body)):
            if isinstance(node, (ForStmt, WhileStmt)) and isinstance(node.body, BlockStmt):
                node.body.statements.insert(0, GoStopCheckStmt(location=node.location))


def plan_waits(program) -> None:
    """Every function with a `go`: its waits put in place (before the C is written)."""
    from itertools import count
    _stop_checks(program)
    counter = count(1)
    names = {d.name for d in program.declarations if isinstance(d, FunctionDecl)}
    for decl in program.declarations:
        if isinstance(decl, FunctionDecl) and isinstance(decl.body, BlockStmt) and not decl.is_lambda \
                and not getattr(decl, 'go_group', False):      # planned once, even if the C is written twice
            planner = _Planner(decl, counter)
            planner.function_names = names
            planner.plan()


class GoCodegenMixin:
    """The C for `go` and the waits - mixed into CCodeGenerator."""

    def go_group_start(self, node) -> None:
        self.service_names_here = getattr(node, 'service_names', set())
        self.promoted_here = getattr(node, 'promoted', set())
        if getattr(node, 'go_group', False):
            self.emit_line(f'fusion_go_group {GROUP} = {{0}}')
            if getattr(self, 'fail_targets', None):
                self.fail_targets[0]['go'] = True
        for name in sorted(self.promoted_here):     # a plain object promoted for the time: one lock (D.398)
            self.emit_line(f'fusion_lock fusion_promo_{name}')
            self.emit_line(f'fusion_lock_init(&fusion_promo_{name})')

    def go_code(self, node) -> None:
        """go f(a, b): the values copied into a block the thread owns; the thread started. A shared value (an
        object, List or Map promoted for the time, or an object's service - table C rows 2-4): the thread's whole
        call one request, under its lock; `byVal x` - the thread's own deep copy (row 5)."""
        call = node.expression
        decl = call.callee_declaration
        n = node.go_number
        arguments = call.resolved_arguments if call.resolved_arguments is not None else call.arguments
        params = list(decl.parameters)
        struct, run = f'fusion_go_{n}_args', f'fusion_go_{n}_run'
        fields, call_args, frees, values, lock = [], [], [], [], None
        for i, (p, arg) in enumerate(zip(params, arguments)):
            kind = p.param_type
            if getattr(arg, 'go_shared', False) and arg.name in self.service_names_here:
                fields.append(f'fusion_service_obj* a{i};')        # an object's service: another handle
                call_args.append(f'(({self.map_type(kind)})(a->a{i}->value))')
                frees.append(f'fusion_service_release(a->a{i});')
                values.append(f'(fusion_service_obj*)fusion_service_retain({arg.name})')
                lock = f'&a->a{i}->head.lock'
                continue
            fields.append(f'{self.map_type(kind)} a{i};')
            call_args.append(f'a->a{i}')
            if getattr(arg, 'go_shared', False):                     # promoted: borrowed, the parent waits
                values.append(self.visit(arg))
                fields.append(f'fusion_lock* lock{i};')
                values.append(None)
                lock = f'a->lock{i}'
                continue
            if type(arg).__name__ == 'PassingExpr' and arg.by_val and self.is_managed(kind):
                values.append(self.clone_code(kind, self.visit(arg.value)))     # the thread's own deep copy
            else:
                code = self.visit(arg)
                values.append(self.copy_code(kind, code) if self.is_managed(kind) else code)
            frees += self.free_lines(kind, f'a->a{i}')
        lines = [f'typedef struct {{ {" ".join(fields)} char none; }} {struct};',
                 f'FUSION_THREAD_MAIN({run}, arg) {{',
                 '    fusion_go_record* r = (fusion_go_record*)arg;',
                 f'    {struct}* a = ({struct}*)r->args;',
                 '    char here;',
                 '    fusion_stack_start(&here);',
                 '    fusion_stop_flag = &r->stop;']
        if lock:
            lines.append(f'    fusion_lock_take({lock});')
        lines += [f'    {self._mangle_function_name(decl.name)}({", ".join(call_args)});',
                  '    if (fusion_failed) r->error = fusion_take_error();']
        if lock:
            lines.append(f'    fusion_lock_give({lock});')
        lines += ['    ' + line for line in frees]
        lines += ['    free(a);', '    fusion_atomic_set(&r->done, 1);', '    FUSION_THREAD_END;', '}', '']
        self.lambda_definitions.extend(lines)
        self.emit('{')
        self.indent()
        self.emit_line(f'{struct}* fusion_ga = ({struct}*)calloc(1, sizeof({struct}))')
        self.emit_line('if (!fusion_ga) fusion_fatal("out of memory")')
        index = 0
        for i, arg in enumerate(arguments[:len(params)]):
            self.emit_line(f'fusion_ga->a{i} = {values[index]}')
            index += 1
            if index < len(values) and values[index] is None:
                self.emit_line(f'fusion_ga->lock{i} = &fusion_promo_{arg.name}')
                index += 1
        where = self._where(node)[1:-1] if self._where(node).startswith('"') else ''
        title = escape_c_text(f'{decl.name} ({where})', '"')
        self.emit_line(f'fusion_go_record* fusion_gr = fusion_go_add(&{GROUP}, {node.go_mask}ULL, fusion_ga, "{title}")')
        self.emit_line(f'fusion_gr->thread = fusion_thread_start({run}, fusion_gr)')
        self.dedent()
        self.emit('}')

    # ---------------------------------------------------------------- service int / long (42.52c)

    def service_c_type(self, kind) -> str:
        if self.is_class_type(kind.inner):
            return 'fusion_service_obj'                        # an object's service (42.52d)
        return f'fusion_service_{kind.inner.name}'

    def service_read_code(self, node) -> str:
        """A service used as its value: in place under the statement's lock, or one locked read on its own (a
        number - an object is only ever used under its lock, the checks make sure)."""
        kind = node.inferred_type
        if self.is_class_type(kind):
            return f'(({self.map_type(kind)})({node.name}->value))'
        if getattr(node, 'atomic_old', False):
            return 'fusion_old'                                # the value the compare-and-swap loop read (42.52e)
        if node.name in getattr(self, 'locked_services', ()):
            return f'({node.name}->value)'
        if getattr(self, 'services_atomic', False):
            return f'fusion_atomic_get(&{node.name}->value)'  # one load - no lock (42.52e)
        return f'fusion_service_get({node.name})'

    def service_declaration(self, node) -> None:
        kind = node.var_type
        if self.is_class_type(kind.inner):
            value = self.owned_value(node.initializer, kind.inner)
            self.emit_line(f'fusion_service_obj* {node.name} = fusion_service_new_obj({value}, '
                           f'{self.service_drop(kind.inner)})')                         # freed: visit_VarDeclStmt
            return
        self.emit_line(f'{self.service_c_type(kind)}* {node.name} = '
                       f'fusion_service_new_{kind.inner.name}({self.visit(node.initializer)})')   # freed: visit_VarDeclStmt

    def service_drop(self, kind) -> str:
        """The function an object's service lets go of its object with - one per class."""
        c = self._struct_c_name(kind)
        name = f'fusion_service_drop_{c}'
        made = self.__dict__.setdefault('service_drops', set())
        if name not in made:
            made.add(name)
            self.lambda_definitions.extend([
                f'static void {name}(void* p) {{ {self.map_type(kind)} o = ({self.map_type(kind)})p; '
                f'{" ".join(self.free_lines(kind, "o"))} }}', ''])
        return name

    def service_run_start(self, node) -> bool:
        """service(x).run (table B): the lock taken for the whole block; the finally gives it back."""
        name = getattr(node, 'service_run', None)
        if name is None:
            return False
        self.emit(f'fusion_lock_take(&{name}->head.lock);')
        self.locked_services = getattr(self, 'locked_services', set()) | {name}
        return True

    def visit_ServiceGiveStmt(self, node) -> str:
        self.emit(f'fusion_lock_give(&{node.name}->head.lock);')
        return ''

    def service_lock_start(self, node, site) -> bool:
        """A statement on one service: its lock taken for the statement - and given back on the way out, the
        failure block too (table A: one step)."""
        name = getattr(node, 'service_lock', None)
        if getattr(self, 'services_atomic', False) and getattr(node, 'service_atomic', None):
            return False                                       # an atomic - no lock (42.52e)
        if name is None or name not in getattr(self, 'service_names_here', ()) \
                or name in getattr(self, 'locked_services', ()):      # inside its run block - locked already
            return False
        self.emit(f'fusion_lock_take(&{name}->head.lock);')
        self.locked_services = getattr(self, 'locked_services', set()) | {name}
        if site is not None:
            site['unlock'] = f'fusion_lock_give(&{name}->head.lock);'
        return True

    def atomic_assignment(self, node) -> str:
        """`hits = v` - one atomic store; `hits += v` and the like - read, work out, and swap in only if no other
        thread changed it meanwhile, else again (the checks - an overflow - as in any statement)."""
        name = node.target.name
        if node.service_atomic == 'store':
            self.emit_line(f'fusion_atomic_set(&{name}->value, {self.visit(node.value)})')
            return ''
        self.emit('{')
        self.indent()
        self.emit_line(f'__typeof__({name}->value) fusion_old = fusion_atomic_get(&{name}->value), fusion_new')
        self.emit('do {')
        self.indent()
        self.emit_line(f'fusion_new = {self.visit(node.value)}')
        self.dedent()
        self.emit(f'}} while (!__atomic_compare_exchange_n(&{name}->value, &fusion_old, fusion_new, 0, '
                  f'__ATOMIC_SEQ_CST, __ATOMIC_SEQ_CST));')
        self.dedent()
        self.emit('}')
        return ''

    def service_lock_end(self, node) -> None:
        name = node.service_lock
        self.emit(f'fusion_lock_give(&{name}->head.lock);')
        self.locked_services = self.locked_services - {name}

    def visit_GoStopCheckStmt(self, node) -> str:
        self.emit_line(f'if (fusion_stop_asked({self._where(node)})) goto {self.fail_label()}')
        return ''

    def visit_GoWaitStmt(self, node) -> str:
        self.emit_line(self.checked_code(f'fusion_go_wait(&{GROUP}, {node.mask}, {self._where(node)})', None))
        return ''
