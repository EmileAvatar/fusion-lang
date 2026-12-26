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

from src.parser.ast_nodes import (BlockStmt, ExpressionStmt, ForStmt, FunctionDecl, GoWaitStmt, IdentifierExpr,
                                  LambdaExpr, ReturnStmt, WhileStmt)

GROUP = 'fusion_go_g'
ALL = 'UINT64_MAX'

GO_LIBRARY = r'''
// ---- go (Task 42.52b): a function's threads, waited for where the compiler places it (D.397, D.396) ----
typedef struct fusion_go_record { fusion_thread thread; uint64_t mask; fusion_error error; void* args; } fusion_go_record;
typedef struct { fusion_go_record** items; int n, cap; } fusion_go_group;
static inline fusion_go_record* fusion_go_add(fusion_go_group* g, uint64_t mask, void* args) {
    if (g->n == g->cap) {
        g->cap = g->cap ? g->cap * 2 : 8;
        g->items = (fusion_go_record**)realloc(g->items, (size_t)g->cap * sizeof(fusion_go_record*));
        if (!g->items) fusion_fatal("out of memory");
    }
    fusion_go_record* r = (fusion_go_record*)calloc(1, sizeof(fusion_go_record));
    if (!r) fusion_fatal("out of memory");
    r->mask = mask; r->args = args;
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
            go.go_mask = mask
            go.go_number = next(self.counter)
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


def plan_waits(program) -> None:
    """Every function with a `go`: its waits put in place (before the C is written)."""
    from itertools import count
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
        if getattr(node, 'go_group', False):
            self.emit_line(f'fusion_go_group {GROUP} = {{0}}')
            if getattr(self, 'fail_targets', None):
                self.fail_targets[0]['go'] = True

    def go_code(self, node) -> None:
        """go f(a, b): the values copied into a block the thread owns; the thread started."""
        call = node.expression
        decl = call.callee_declaration
        n = node.go_number
        arguments = call.resolved_arguments if call.resolved_arguments is not None else call.arguments
        params = list(decl.parameters)
        struct, run = f'fusion_go_{n}_args', f'fusion_go_{n}_run'
        lines = [f'typedef struct {{ {" ".join(f"{self.map_type(p.param_type)} a{i};" for i, p in enumerate(params))}'
                 f' char none; }} {struct};',
                 f'FUSION_THREAD_MAIN({run}, arg) {{',
                 '    fusion_go_record* r = (fusion_go_record*)arg;',
                 f'    {struct}* a = ({struct}*)r->args;',
                 '    char here;',
                 '    fusion_stack_start(&here);',
                 f'    {self._mangle_function_name(decl.name)}({", ".join(f"a->a{i}" for i in range(len(params)))});',
                 '    if (fusion_failed) r->error = fusion_take_error();']
        for i, p in enumerate(params):
            lines += ['    ' + line for line in self.free_lines(p.param_type, f'a->a{i}')]
        lines += ['    free(a);', '    FUSION_THREAD_END;', '}', '']
        self.lambda_definitions.extend(lines)
        values = [self.visit(arg) for arg in arguments]
        self.emit('{')
        self.indent()
        self.emit_line(f'{struct}* fusion_ga = ({struct}*)calloc(1, sizeof({struct}))')
        self.emit_line('if (!fusion_ga) fusion_fatal("out of memory")')
        for i, (p, code) in enumerate(zip(params, values)):
            value = self.copy_code(p.param_type, code) if self.is_managed(p.param_type) else code
            self.emit_line(f'fusion_ga->a{i} = {value}')
        self.emit_line(f'fusion_go_record* fusion_gr = fusion_go_add(&{GROUP}, {node.go_mask}ULL, fusion_ga)')
        self.emit_line(f'fusion_gr->thread = fusion_thread_start({run}, fusion_gr)')
        self.dedent()
        self.emit('}')

    def visit_GoWaitStmt(self, node) -> str:
        self.emit_line(self.checked_code(f'fusion_go_wait(&{GROUP}, {node.mask}, {self._where(node)})', None))
        return ''
