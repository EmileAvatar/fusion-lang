"""C code for the built-in collections (Task 18.5): List<T> (18.5.1), Map<K, V> (18.5.2).

Each element type gets its own list type and functions, made only when a program uses them
- `List<int>` is a pointer to `fusion_list_int_s { int* data; int len; int cap; int changes;
int count; }` with fusion_list_int_add, _at, _retain, _clone, _free, ... (no boxing, no speed
cost).

A list (or map) is a **reference with a count** (Task 32.10a, user decision 2026-10-29): `b =
a`, passing and returning share it - "copying" it adds 1 to its count (_retain), letting go
takes 1 (_free), and at 0 it is freed with its elements. Inside a struct it is copied with
the struct (_clone, a deep copy) unless the field is `byRef`; `byVal a` copies too. Never
null: a variable always holds a list, empty when declared (_new).

C needs things declared before use, and structs and lists can contain each other, so the
code goes in three places (see CCodeGenerator.generate): forward struct typedefs, list
typedefs and prototypes before the struct definitions; the function bodies after
everything else that is generated on demand.
"""

from ..parser.ast_nodes import (
    ArrayLiteralExpr, BinaryExpr, IdentifierExpr, MemberExpr, IndexExpr, PrimitiveType, StructType,
    ListType, MapType, FunctionType, EnumType,
)

_SORTABLE = ('int', 'float', 'double', 'byte', 'char', 'string', 'bool', 'short', 'long', 'int128', 'int256')


class CollectionsMixin:
    """List code generation; needs self.list_types / list_protos / list_bodies (generate())."""

    # ------------------------------------------------------------------ names and types

    def _list_key(self, element) -> str:
        if isinstance(element, PrimitiveType):
            return element.name
        if isinstance(element, StructType):
            return self._struct_c_name(element)
        if isinstance(element, EnumType):
            return self.map_type(element)                   # Task 25.2
        if type(element).__name__ == 'ErrorType':
            return 'error'                                  # Task 26
        if isinstance(element, ListType):
            return 'list_' + self._list_key(element.element_type)
        if isinstance(element, MapType):
            return f'map_{self._list_key(element.key_type)}__{self._list_key(element.value_type)}'
        if isinstance(element, FunctionType):
            name = self.function_typedef_name(element)       # an event's handlers (68.4) - fusion_fn_1
            if not hasattr(self, 'early_function_typedefs'):
                self.early_function_typedefs = set()
            self.early_function_typedefs.add(name)           # written before the List types that hold it
            return name
        raise NotImplementedError(f"Internal compiler error: a List of {type(element).__name__}")

    def list_c_name(self, list_type: ListType) -> str:
        """The C type of a List<T>; makes its code the first time."""
        # a heap array (45.10) has its own C type: the same block, but an object slot may be null
        prefix = 'fusion_array_' if getattr(list_type, 'array_form', False) else 'fusion_list_'
        name = prefix + self._list_key(list_type.element_type)
        if name not in self.list_types:
            if isinstance(list_type.element_type, (ListType, MapType)):
                self.map_type(list_type.element_type)      # the inner collection's typedef first
            self.list_types[name] = list_type
            self._make_list_code(name, list_type.element_type)
        return name

    def collection_section_lines(self) -> list:
        """Forward struct typedefs, list typedefs and prototypes - before the structs."""
        if not self.list_types:
            return []
        lines = ['// Lists (Task 18.5.1) - types and prototypes']
        for struct in getattr(self, 'struct_decls', {}).values():
            c = self._struct_c_name(StructType(location=struct.location, name=struct.name,
                                               declaration=struct))
            # an interface's value is any object - void in C (Task 32.5a)
            lines.append(f'typedef void {c};' if getattr(struct, 'is_interface', False)
                         else f'typedef struct {c} {c};')
        early = getattr(self, 'early_function_typedefs', set())
        for signature, name in getattr(self, 'function_typedefs', {}).items():
            if name in early:                                # a List of functions' element (68.4)
                lines.append('typedef ' + signature.replace('(*)', f'(*{name})', 1) + ';')
        for name, kind in self.list_types.items():
            # count: how many places hold it (Task 32.10a); changes: elements added /
            # removed - a for loop going over it checks it (Task 27.2e)
            if isinstance(kind, MapType):
                lines.append(f'typedef struct {name}_s {{ int count; const void* fusion_class; '
                             f'{self.map_type(kind.key_type)}* keys; '
                             f'{self.map_type(kind.value_type)}* vals; int len; int cap; '
                             f'int* slots; int nslots; int changes; int flags; int max; }} {name}_s;')
                lines.append(f'static const void* {name}_class(void);')
            else:
                element_c = self.map_type(kind.element_type)
                # count and fusion_class first - laid out like an object, so a List is a
                # Collection<T> value (Task 32.6)
                # ext / ops: a List of your own behind it (33.3d2, D.175) - its core five through ops; held:
                # what get gave (a borrowed read), pending: an element changed in place, set back by flush;
                # snap: a copy for reading many at once
                lines.append(f'typedef struct {name}_ops_s {{ int (*len)(void*); {element_c} (*get)(void*, int); '
                             f'void (*set)(void*, int, {element_c}); void (*insert)(void*, int, {element_c}); '
                             f'void (*removeAt)(void*, int); void (*release)(void**); }} {name}_ops;')
                lines.append(f'typedef struct {name}_s {{ int count; const void* fusion_class; '
                             f'{element_c}* data; int len; int cap; int changes; int flags; int max; void* ext; '
                             f'const {name}_ops* ops; {element_c}* held; int heldAt; int pending; int pendingSlot; '
                             f'struct {name}_s* snap; }} {name}_s;')
                lines.append(f'static const void* {name}_class(void);')
            lines.append(f'typedef {name}_s* {name};')
        lines += self.list_protos + ['']
        return lines

    def list_class_lines(self) -> list:
        """Per List type (Task 32.6, D.090): when the program uses Collection<X> for its element
        type, a class table answering Collection<X> - the List's own functions - and an iterator
        object answering Iterator<X>; else no table. After the forward declarations."""
        from .c_names import mangle_function_name
        from src.parser.parser import type_text
        lines = []
        for name, kind in self.list_types.items():
            if isinstance(kind, MapType):
                lines += self.map_class_lines(name, kind)
                continue
            element = kind.element_type
            collection = f'Collection<{type_text(element)}>'
            if not getattr(self.struct_decls.get(collection), 'is_interface', False):
                lines += [f'static const void* {name}_class(void) {{ return NULL; }}']
                continue
            iterator = f'Iterator<{type_text(element)}>'
            C, I = mangle_function_name(collection), mangle_function_name(iterator)
            T = self.map_type(element)
            copy = (lambda code: self.copy_code(element, code)) if self.is_managed(element) else (lambda code: code)
            it = f'{name}_iter'
            kind_name = f'{type_text(element)}[]' if name.startswith('fusion_array_') else f'List<{type_text(element)}>'
            lines += [
                f'// {kind and "List"}<{type_text(element)}> as a Collection and its iterator (Task 32.6)',
                f'typedef struct {{ int fusion_count; const fusion_class_t* fusion_class; {name} l; int at; }} {it};',
                f'static const fusion_class_t fusion_class_{it};',
                f'static void {it}_release(void** p) {{ {it}* o = ({it}*)*p; *p = NULL; '
                f'if (!o || --o->fusion_count > 0) return; FUSION_OBJECT_FREED(); {name}_free(&o->l); fusion_dealloc(o); }}',
                f'static void* {it}_clone(void* p) {{ {it}* o = ({it}*)p; {it}* r = ({it}*)fusion_alloc(sizeof({it})); '
                f'*r = *o; r->fusion_count = 1; r->l = {name}_retain(o->l); FUSION_OBJECT_MADE(); return r; }}',
                f'static bool {it}_hasNext(void* p) {{ {it}* o = ({it}*)p; return o->at < o->l->len; }}',
                f'static {T} {it}_next(void* p) {{ {it}* o = ({it}*)p; '
                # past the end (D.094): null - a string, List, Map, object or enum - never an
                # error; a primitive (int, double ...) can't be null: an IndexError
                f'if (o->at >= o->l->len) {self._past_the_end(element)} '
                f'{T} v = {copy("o->l->data[o->at]")}; o->at++; return v; }}',
                f'static const fusion_fn {it}_fns[] = {{ (fusion_fn){it}_hasNext, (fusion_fn){it}_next }};',
                f'static const fusion_itable_t {it}_tables[] = {{ {{ fusion_iface_{I}, {it}_fns }} }};',
                f'static const fusion_class_t fusion_class_{it} = {{ "{iterator} of a List", NULL, {it}_release, {it}_clone, 1, {it}_tables, NULL }};',
                f'static void* {name}_c_iterator(void* p) {{ {it}* o = ({it}*)fusion_alloc(sizeof({it})); '
                f'o->fusion_count = 1; o->fusion_class = &fusion_class_{it}; o->l = {name}_retain(({name})p); '
                f'o->at = 0; FUSION_OBJECT_MADE(); return o; }}',
            ] + (self._array_collection_changes(name, element, C, I) if name.startswith('fusion_array_') else [
                f'static bool {name}_c_add(void* p, {T} v) {{ {name}_add(({name})p, {copy("v")}); return true; }}',
                f'static bool {name}_c_remove(void* p, {T} v) {{ return {name}_remove(({name})p, v); }}',
                f'static int {name}_c_length(void* p) {{ return (({name})p)->len; }}',
                f'static bool {name}_c_isEmpty(void* p) {{ return (({name})p)->len == 0; }}',
                f'static bool {name}_c_contains(void* p, {T} v) {{ return {name}_contains(({name})p, v); }}',
                f'static bool {name}_c_addAll(void* p, void* items) {{ void* i = {C}__iterator(items); bool any = false; '
                f'while ({I}__hasNext(i)) {{ {name}_add(({name})p, {I}__next(i)); any = true; }} '
                f'fusion_release_{I}(&i); return any; }}',
                f'static bool {name}_c_removeAll(void* p, void* items) {{ {name} l = ({name})p; bool any = false; '
                f'for (int k = l->len - 1; k >= 0; k--) if ({C}__contains(items, l->data[k])) '
                f'{{ {name}_removeAt(l, k, NULL); any = true; }} return any; }}',
                f'static bool {name}_c_keepOnly(void* p, void* items) {{ {name} l = ({name})p; bool any = false; '
                f'for (int k = l->len - 1; k >= 0; k--) if (!{C}__contains(items, l->data[k])) '
                f'{{ {name}_removeAt(l, k, NULL); any = true; }} return any; }}',
                f'static void {name}_c_clear(void* p) {{ {name}_clear(({name})p); }}']) + [
                f'static void {name}_c_release(void** p) {{ {name}_free(({name}*)p); }}',
                f'static void* {name}_c_clone(void* p) {{ return {name}_clone(({name})p); }}',
                f'static const fusion_fn {name}_c_fns[] = {{ (fusion_fn){name}_c_iterator, (fusion_fn){name}_c_add, '
                f'(fusion_fn){name}_c_remove, (fusion_fn){name}_c_length, (fusion_fn){name}_c_isEmpty, '
                f'(fusion_fn){name}_c_contains, (fusion_fn){name}_c_addAll, (fusion_fn){name}_c_removeAll, '
                f'(fusion_fn){name}_c_keepOnly, (fusion_fn){name}_c_clear }};',
                f'static const fusion_itable_t {name}_c_tables[] = {{ {{ fusion_iface_{C}, {name}_c_fns }} }};',
                f'static const fusion_class_t fusion_class_{name} = {{ "{kind_name}", NULL, '
                f'{name}_c_release, {name}_c_clone, 1, {name}_c_tables, NULL }};',
                f'static const void* {name}_class(void) {{ return &fusion_class_{name}; }}',
            ]
        return lines

    def _array_collection_changes(self, name: str, element, C: str, I: str) -> list:
        """An array as a Collection (45.10, D.090): its own implementation - removing refused (a ReadOnlyError); adding
        grows a growable array, and is refused on a fixed array's copy (flag 8: an array keeps its size)."""
        T = self.map_type(element)
        copy = (lambda code: self.copy_code(element, code)) if self.is_managed(element) else (lambda code: code)
        keeps = ('fusion_fail(FUSION_KIND_ReadOnlyError, NULL, "an array keeps its items - %s isn\'t possible on an '
                 'array (D.090)", "{what}");')
        size = ('fusion_fail(FUSION_KIND_ReadOnlyError, NULL, "an array keeps its size - %s isn\'t possible on an '
                'array (D.090)", "{what}");')
        return [
            f'static bool {name}_c_add(void* p, {T} v) {{ {name} l = ({name})p; if (l->flags & 8) {{ '
            f'{size.format(what="add")} return false; }} {name}_add(l, {copy("v")}); return true; }}',
            f'static bool {name}_c_remove(void* p, {T} v) {{ (void)p; (void)v; {keeps.format(what="remove")} return false; }}',
            f'static int {name}_c_length(void* p) {{ return (({name})p)->len; }}',
            f'static bool {name}_c_isEmpty(void* p) {{ return (({name})p)->len == 0; }}',
            f'static bool {name}_c_contains(void* p, {T} v) {{ return {name}_contains(({name})p, v); }}',
            f'static bool {name}_c_addAll(void* p, void* items) {{ {name} l = ({name})p; if (l->flags & 8) {{ '
            f'{size.format(what="addAll")} return false; }} void* i = {C}__iterator(items); bool any = false; '
            f'while ({I}__hasNext(i)) {{ {name}_add(l, {I}__next(i)); any = true; }} fusion_release_{I}(&i); return any; }}',
            f'static bool {name}_c_removeAll(void* p, void* items) {{ (void)p; (void)items; '
            f'{keeps.format(what="removeAll")} return false; }}',
            f'static bool {name}_c_keepOnly(void* p, void* items) {{ (void)p; (void)items; '
            f'{keeps.format(what="keepOnly")} return false; }}',
            f'static void {name}_c_clear(void* p) {{ (void)p; {keeps.format(what="clear")} }}']

    def map_class_lines(self, name: str, kind) -> list:
        """A Map<K, V> (Task 32.6, D.092, D.095): a Collection<Entry<K, V>> of its entries, and
        the borrowed views keys() / values() - Collection<K> / Collection<V> objects looking
        into the Map itself. One iterator type for the three: what it gives depends on its class."""
        from .c_names import mangle_function_name
        from src.parser.parser import type_text
        K, V = kind.key_type, kind.value_type
        kt, vt = self.map_type(K), self.map_type(V)
        entry_name = f'Entry<{type_text(K)}, {type_text(V)}>'
        entry = StructType(location=None, name=entry_name, declaration=self.struct_decls.get(entry_name))
        if entry.declaration is None:
            return [f'static const void* {name}_class(void) {{ return NULL; }}']
        E = self.map_type(entry)
        ckeys = lambda c: self.copy_code(K, c) if self.is_managed(K) else c
        cvals = lambda c: self.copy_code(V, c) if self.is_managed(V) else c
        free_v = ' '.join(self.free_lines(V, '(*slot)'))
        free_e = ' '.join(self.free_lines(entry, 'e'))
        eq_v = lambda a, b: self.value_equality(a, V, b, V)
        coll = {part: mangle_function_name(f'Collection<{t}>') for part, t in
                (('e', entry_name), ('k', type_text(K)), ('v', type_text(V)))}
        itr = {part: mangle_function_name(f'Iterator<{t}>') for part, t in
               (('e', entry_name), ('k', type_text(K)), ('v', type_text(V)))}
        it, view = f'{name}_iter', f'{name}_view'
        lines = [
            f'// Map<{type_text(K)}, {type_text(V)}> as a Collection of entries, its keys() / values() (32.6)',
            f'typedef struct {{ int fusion_count; const fusion_class_t* fusion_class; {name} m; int at; }} {it};',
            f'typedef struct {{ int fusion_count; const fusion_class_t* fusion_class; {name} m; }} {view};',
            f'static void {it}_release(void** p) {{ {it}* o = ({it}*)*p; *p = NULL; if (!o || --o->fusion_count > 0) return; '
            f'FUSION_OBJECT_FREED(); {name}_free(&o->m); fusion_dealloc(o); }}',
            f'static void* {it}_clone(void* p) {{ {it}* r = ({it}*)fusion_alloc(sizeof({it})); *r = *({it}*)p; '
            f'r->fusion_count = 1; r->m = {name}_retain(r->m); FUSION_OBJECT_MADE(); return r; }}',
            f'static void {view}_release(void** p) {{ {view}* o = ({view}*)*p; *p = NULL; if (!o || --o->fusion_count > 0) return; '
            f'FUSION_OBJECT_FREED(); {name}_free(&o->m); fusion_dealloc(o); }}',
            f'static void* {view}_clone(void* p) {{ {view}* r = ({view}*)fusion_alloc(sizeof({view})); *r = *({view}*)p; '
            f'r->fusion_count = 1; r->m = {name}_retain(r->m); FUSION_OBJECT_MADE(); return r; }}',
            f'static bool {it}_hasNext(void* p) {{ {it}* o = ({it}*)p; return o->at < o->m->len; }}',
            f'static {E} {it}_next_e(void* p) {{ {it}* o = ({it}*)p; if (o->at >= o->m->len) {self._past_the_end(entry)} '
            f'{E} e = {{ {ckeys("o->m->keys[o->at]")}, {cvals("o->m->vals[o->at]")} }}; o->at++; return e; }}',
            f'static {kt} {it}_next_k(void* p) {{ {it}* o = ({it}*)p; if (o->at >= o->m->len) {self._past_the_end(K)} '
            f'{kt} v = {ckeys("o->m->keys[o->at]")}; o->at++; return v; }}',
            f'static {vt} {it}_next_v(void* p) {{ {it}* o = ({it}*)p; if (o->at >= o->m->len) {self._past_the_end(V)} '
            f'{vt} v = {cvals("o->m->vals[o->at]")}; o->at++; return v; }}',
        ]
        for part in ('e', 'k', 'v'):
            lines += [
                f'static const fusion_fn {it}_{part}_fns[] = {{ (fusion_fn){it}_hasNext, (fusion_fn){it}_next_{part} }};',
                f'static const fusion_itable_t {it}_{part}_tables[] = {{ {{ fusion_iface_{itr[part]}, {it}_{part}_fns }} }};',
                f'static const fusion_class_t fusion_class_{it}_{part} = {{ "an Iterator of a Map", NULL, {it}_release, '
                f'{it}_clone, 1, {it}_{part}_tables, NULL }};',
                f'static void* {name}_{part}_iterator(void* p) {{ {name} m = ({name})p; '
                f'{"" if part == "e" else "m = ((" + view + "*)p)->m; "}'
                f'{it}* o = ({it}*)fusion_alloc(sizeof({it})); o->fusion_count = 1; o->fusion_class = &fusion_class_{it}_{part}; '
                f'o->m = {name}_retain(m); o->at = 0; FUSION_OBJECT_MADE(); return o; }}',
            ]
        M = f'{name} m = ({name})p;'
        W = f'{name} m = (({view}*)p)->m;'
        lines += [
            # the entries
            f'static bool {name}_e_add(void* p, {E} e) {{ {M} {vt}* slot = {name}_put(m, e.key); {free_v} *slot = {cvals("e.value")}; return true; }}',
            f'static bool {name}_e_remove(void* p, {E} e) {{ {M} int i = {name}_find(m, e.key); '
            f'if (i < 0 || !({eq_v("m->vals[i]", "e.value")})) return false; return {name}_remove(m, e.key); }}',
            f'static bool {name}_e_contains(void* p, {E} e) {{ {M} int i = {name}_find(m, e.key); '
            f'return i >= 0 && ({eq_v("m->vals[i]", "e.value")}); }}',
            f'static int {name}_e_length(void* p) {{ return (({name})p)->len; }}',
            f'static bool {name}_e_isEmpty(void* p) {{ return (({name})p)->len == 0; }}',
            f'static bool {name}_e_addAll(void* p, void* items) {{ void* i = {coll["e"]}__iterator(items); bool any = false; '
            f'while ({itr["e"]}__hasNext(i)) {{ {E} e = {itr["e"]}__next(i); {name}_e_add(p, e); {free_e} any = true; }} '
            f'fusion_release_{itr["e"]}(&i); return any; }}',
            f'static bool {name}_e_removeAll(void* p, void* items) {{ {M} bool any = false; for (int k = m->len - 1; k >= 0; k--) '
            f'{{ {E} e = {{ m->keys[k], m->vals[k] }}; if ({coll["e"]}__contains(items, e)) {{ {name}_remove(m, m->keys[k]); any = true; }} }} return any; }}',
            f'static bool {name}_e_keepOnly(void* p, void* items) {{ {M} bool any = false; for (int k = m->len - 1; k >= 0; k--) '
            f'{{ {E} e = {{ m->keys[k], m->vals[k] }}; if (!{coll["e"]}__contains(items, e)) {{ {name}_remove(m, m->keys[k]); any = true; }} }} return any; }}',
            f'static void {name}_e_clear(void* p) {{ {name}_clear(({name})p); }}',
            # the keys view - removing a key removes its entry; a key can't be added alone
            f'static bool {name}_k_add(void* p, {kt} k) {{ (void)p; (void)k; return false; }}',
            f'static bool {name}_k_remove(void* p, {kt} k) {{ {W} return {name}_remove(m, k); }}',
            f'static bool {name}_k_contains(void* p, {kt} k) {{ {W} return {name}_has(m, k); }}',
            f'static int {name}_k_length(void* p) {{ {W} return m->len; }}',
            f'static bool {name}_k_isEmpty(void* p) {{ {W} return m->len == 0; }}',
            f'static bool {name}_k_addAll(void* p, void* items) {{ (void)p; (void)items; return false; }}',
            f'static bool {name}_k_removeAll(void* p, void* items) {{ {W} bool any = false; for (int k = m->len - 1; k >= 0; k--) '
            f'if ({coll["k"]}__contains(items, m->keys[k])) {{ {name}_remove(m, m->keys[k]); any = true; }} return any; }}',
            f'static bool {name}_k_keepOnly(void* p, void* items) {{ {W} bool any = false; for (int k = m->len - 1; k >= 0; k--) '
            f'if (!{coll["k"]}__contains(items, m->keys[k])) {{ {name}_remove(m, m->keys[k]); any = true; }} return any; }}',
            f'static void {name}_k_clear(void* p) {{ {W} {name}_clear(m); }}',
            # the values view - removing a value removes its first entry
            f'static bool {name}_v_add(void* p, {vt} v) {{ (void)p; (void)v; return false; }}',
            f'static bool {name}_v_remove(void* p, {vt} v) {{ {W} for (int k = 0; k < m->len; k++) '
            f'if ({eq_v("m->vals[k]", "v")}) return {name}_remove(m, m->keys[k]); return false; }}',
            f'static bool {name}_v_contains(void* p, {vt} v) {{ {W} for (int k = 0; k < m->len; k++) '
            f'if ({eq_v("m->vals[k]", "v")}) return true; return false; }}',
            f'static int {name}_v_length(void* p) {{ {W} return m->len; }}',
            f'static bool {name}_v_isEmpty(void* p) {{ {W} return m->len == 0; }}',
            f'static bool {name}_v_addAll(void* p, void* items) {{ (void)p; (void)items; return false; }}',
            f'static bool {name}_v_removeAll(void* p, void* items) {{ {W} bool any = false; for (int k = m->len - 1; k >= 0; k--) '
            f'if ({coll["v"]}__contains(items, m->vals[k])) {{ {name}_remove(m, m->keys[k]); any = true; }} return any; }}',
            f'static bool {name}_v_keepOnly(void* p, void* items) {{ {W} bool any = false; for (int k = m->len - 1; k >= 0; k--) '
            f'if (!{coll["v"]}__contains(items, m->vals[k])) {{ {name}_remove(m, m->keys[k]); any = true; }} return any; }}',
            f'static void {name}_v_clear(void* p) {{ {W} {name}_clear(m); }}',
            f'static void {name}_c_release(void** p) {{ {name}_free(({name}*)p); }}',
            f'static void* {name}_c_clone(void* p) {{ return {name}_clone(({name})p); }}',
        ]
        for part, cls, release, clone, label in (
                ('e', f'fusion_class_{name}', f'{name}_c_release', f'{name}_c_clone', f'Map<{type_text(K)}, {type_text(V)}>'),
                ('k', f'fusion_class_{name}_keys', f'{view}_release', f'{view}_clone', 'the keys of a Map'),
                ('v', f'fusion_class_{name}_values', f'{view}_release', f'{view}_clone', 'the values of a Map')):
            fns = ', '.join(f'(fusion_fn){name}_{part}_{f}' for f in
                            ('iterator', 'add', 'remove', 'length', 'isEmpty', 'contains', 'addAll',
                             'removeAll', 'keepOnly', 'clear'))
            lines += [f'static const fusion_fn {name}_{part}_fns[] = {{ {fns} }};',
                      f'static const fusion_itable_t {name}_{part}_tables[] = {{ {{ fusion_iface_{coll[part]}, {name}_{part}_fns }} }};',
                      f'static const fusion_class_t {cls} = {{ "{label}", NULL, {release}, {clone}, 1, {name}_{part}_tables, NULL }};']
        for part, which in (('k', 'keys'), ('v', 'values')):
            lines.append(f'static inline void* {name}_{which}View({name} m) {{ {view}* o = ({view}*)fusion_alloc(sizeof({view})); '
                         f'o->fusion_count = 1; o->fusion_class = &fusion_class_{name}_{which}; o->m = {name}_retain(m); '
                         f'FUSION_OBJECT_MADE(); return o; }}')
        lines.append(f'static const void* {name}_class(void) {{ return &fusion_class_{name}; }}')
        return lines

    def _option_checks(self, functions: dict, name: str, element, T: str, is_map: bool) -> None:
        """noDuplicates / noNull / readOnly (Task 32.14): the option functions, and a check at
        the start of each function that changes the List / Map - a DuplicateError, NullError or
        ReadOnlyError; a value refused is freed."""
        functions[f'void {name}_noDuplicates({name} l)'] = ['l->flags |= 1;']
        functions[f'void {name}_noNull({name} l)'] = ['l->flags |= 2;']
        functions[f'void {name}_readOnly({name} l)'] = ['l->flags |= 4;']
        # fixed(n) (47.5, D.202): at most n - checked when stored, the n reserved once, past it a CapacityError
        what = 'Map' if is_map else 'List'
        functions[f'{name} {name}_limit({name} l, int n, const char* where)'] = [
            f'if (l->len > n) {{ fusion_fail(FUSION_KIND_CapacityError, where, "the {what} has %d - it holds at most '
            f'%d (fixed(%d))", l->len, n, n); return l; }}',
            'l->max = n;'] + ([] if is_map else [f'{name}_grow(l, n);']) + ['return l;']
        read_only = (f'if (l->flags & 4) {{ fusion_fail(FUSION_KIND_ReadOnlyError, NULL, '
                     f'"the {"Map" if is_map else "List"} is read only"); return{{}}; }}')
        if isinstance(element, PrimitiveType) and element.name == 'string':
            is_null = 'v.data == NULL'
        elif self.is_class_type(element) or isinstance(element, (ListType, MapType)):
            is_null = 'v == NULL'
        elif isinstance(element, EnumType):
            is_null = 'v == FUSION_ENUM_NULL'
        else:
            is_null = None
        if name.startswith('fusion_array_'):
            is_null = None                  # a heap array's slot may be null (D.140, 45.10)
        free_v = ' '.join(self.free_lines(element, 'v'))
        for signature in list(functions):
            method = signature.split(f'{name}_', 1)[1].split('(', 1)[0]
            if method not in (('remove', 'clear') if is_map else
                              ('add', 'insert', 'removeAt', 'remove', 'clear', 'sortBy')):
                continue
            result = '' if signature.startswith('void ') else ' false'
            m = 'm' if is_map else 'l'
            refused = read_only.replace('l->flags', f'{m}->flags').replace('return{}', f'return{result}')
            if not is_map and method in ('add', 'insert'):
                refused = refused.replace('fusion_fail(', f'{free_v} fusion_fail(', 1)   # v is ours
            checks = [refused]
            if not is_map and method in ('add', 'insert'):
                checks.append(f'if (l->max && l->len >= l->max) {{ {free_v} fusion_fail(FUSION_KIND_CapacityError, '
                              f'NULL, "the List holds at most %d (fixed(%d))", l->max, l->max); return{result}; }}')
                if is_null is not None:
                    checks.append(f'if ({is_null}) {{ {free_v} fusion_fail(FUSION_KIND_NullError, '
                                  f'NULL, "a List never holds null (D.139)"); return; }}')   # 52.10
                checks.append(f'if ((l->flags & 1) && {name}_contains(l, v)) {{ {free_v} fusion_fail('
                              f'FUSION_KIND_DuplicateError, NULL, "the List has it already (noDuplicates)"); return; }}')
            functions[signature] = checks + functions[signature]

    def nullable_item(self, element) -> bool:
        """An Iterator's next() gives null past the end for this type (D.094)."""
        return isinstance(element, (ListType, MapType, EnumType)) or self.is_class_type(element) or (
            isinstance(element, PrimitiveType) and element.name == 'string')

    def _past_the_end(self, element) -> str:
        if isinstance(element, PrimitiveType) and element.name == 'string':
            return 'return (fusion_string){0};'
        if self.nullable_item(element):
            return f'return {self.error_value(element)};'
        return (f'{{ fusion_fail(FUSION_KIND_IndexError, NULL, "next() past the end of the List - '
                f'check hasNext() first"); return {self.error_value(element)}; }}')

    def collection_body_lines(self) -> list:
        return (['// Lists (Task 18.5.1) - functions'] + self.list_bodies + ['']) if self.list_bodies else []

    # ------------------------------------------------------------------ the C for one list type

    def _make_list_code(self, name: str, element) -> None:
        T = self.map_type(element)
        managed = self.is_managed(element)
        none = self.error_value(element)       # what a failed call gives back

        def copy(code):
            return self.copy_code(element, code) if managed else code

        def clone(code):
            return self.clone_code(element, code) if managed else code

        def free(lvalue):
            return ' '.join(self.free_lines(element, lvalue))

        what = 'array' if name.startswith('fusion_array_') else 'list'     # a heap array (45.10)
        skip = ('FUSION_ENUM_NULL' if isinstance(element, EnumType)
                else 'NULL' if self.is_class_type(element) else None)        # toList skips these (D.152)
        eq =self.value_equality('a->data[i]', element, 'b->data[i]', element)
        eq_v = self.value_equality('l->data[i]', element, 'v', element)
        functions = {
            f'{name} {name}_new(void)': [
                f'{name} r = ({name})fusion_alloc(sizeof({name}_s));',
                f'memset(r, 0, sizeof({name}_s));',
                'r->count = 1;',
                f'r->fusion_class = {name}_class();      // its table - a Collection<T> (32.6)',
                'return r;'],
            # int:[10] g (45.3b): n slots, each a copy of the default value
            f'{name} {name}_filled(int n, {T} v)': [
                f'{name} r = {name}_new();',
                f'{name}_grow(r, n);',
                f'for (int i = 0; i < n; i++) r->data[i] = {copy("v")};',
                'r->len = n;',
                'return r;'],
            f'{name} {name}_from({T} const* items, int n)': self._held_null_check(element, name) + [
                f'{name} r = {name}_new();',
                f'if (n > 0) {{ r->data = ({T}*)fusion_alloc(sizeof({T}) * (size_t)n); '
                f'memcpy(r->data, items, sizeof({T}) * (size_t)n); r->len = r->cap = n; }}',
                'return r;'],
            f'void {name}_grow({name} l, int need)': [
                'if (need <= l->cap) return;',
                'int cap = l->cap < 4 ? 4 : l->cap;',
                'while (cap < need) { if (cap > 536870911) fusion_fatal("a List '
                'can\'t hold more than 536,870,911 elements"); cap *= 2; }',
                f'{T}* data = ({T}*)fusion_alloc(sizeof({T}) * (size_t)cap);',
                f'if (l->len > 0) memcpy(data, l->data, sizeof({T}) * (size_t)l->len);',
                'if (l->data) fusion_dealloc(l->data);',
                'l->data = data; l->cap = cap;'],
            # one more holder - the list is shared (Task 32.10a)
            f'{name} {name}_retain({name} l)': ['if (l) l->count++;', 'return l;'],
            # a new list with copies of the elements - deep (byVal, a struct's copy)
            f'{name} {name}_clone({name} v)': [
                f'if (FUSION_UNLIKELY(v->ext)) {{ {name} s = {name}_view(v); {name} c = {name}_clone(s); {name}_free(&s); return c; }}',
                f'{name} r = {name}_new();',
                f'{name}_grow(r, v->len);',
                f'for (int i = 0; i < v->len; i++) r->data[i] = {clone("v->data[i]")};',
                'r->len = v->len;',
                'return r;'],
            # copy(x) shallow (70.1): a new list - its Lists, Maps and objects shared (counted), the rest copied
            f'{name} {name}_copy_shallow({name} v)': [
                f'if (FUSION_UNLIKELY(v->ext)) {{ {name} s = {name}_view(v); {name} c = {name}_copy_shallow(s); {name}_free(&s); return c; }}',
                f'{name} r = {name}_new();',
                f'{name}_grow(r, v->len);',
                f'for (int i = 0; i < v->len; i++) r->data[i] = {self.share_code(element, "v->data[i]") if managed else "v->data[i]"};',
                'r->len = v->len;',
                'return r;'],
            # one holder less; the last one frees it and its elements
            f'void {name}_free({name}* l)': [
                f'{name} b = *l;',
                '*l = NULL;',
                'if (!b || --b->count > 0) return;',
                (f'for (int i = 0; i < b->len; i++) {{ {free("b->data[i]")} }}' if managed else ''),
                f'if (FUSION_UNLIKELY(b->ext)) {{ {name}_flush(b); b->ops->release(&b->ext); {name}_free(&b->snap); }}',
                (f'if (b->held) {{ for (int k = 0; k < 4; k++) {{ {free("b->held[k]")} }} fusion_dealloc(b->held); }}'
                 if managed else 'if (b->held) fusion_dealloc(b->held);'),
                'if (b->data) fusion_dealloc(b->data);',
                'fusion_dealloc(b);'],
            f'void {name}_set({name}* dst, {name} value)': [
                f'{name} old = *dst;', '*dst = value;', f'{name}_free(&old);'],
            f'void {name}_add({name} l, {T} v)': [
                f'if (FUSION_UNLIKELY(l->ext)) {{ {name}_flush(l); l->ops->insert(l->ext, l->ops->len(l->ext), v); {free("v")} '
                'l->changes++; return; }',
                f'{name}_grow(l, l->len + 1);', 'l->data[l->len++] = v;', 'l->changes++;'],
            f'void {name}_insert({name} l, int i, {T} v, const char* where)': [
                f'if (FUSION_UNLIKELY(l->ext)) {{ {name}_flush(l); l->ops->insert(l->ext, i, v); {free("v")} l->changes++; return; }}',
                'if (i < 0 || i > l->len) { fusion_fail(FUSION_KIND_IndexError, where, "insert(position %d) is '
                f'outside the list (length %d)", i, l->len); {free("v")} return; }}',
                f'{name}_grow(l, l->len + 1);',
                f'memmove(l->data + i + 1, l->data + i, sizeof({T}) * (size_t)(l->len - i));',
                'l->data[i] = v; l->len++; l->changes++;'],
            f'void {name}_removeAt({name} l, int i, const char* where)': [
                f'if (FUSION_UNLIKELY(l->ext)) {{ {name}_flush(l); l->ops->removeAt(l->ext, i); l->changes++; return; }}',
                'if (i < 0 || i >= l->len) { fusion_fail(FUSION_KIND_IndexError, where, "removeAt(%d) is outside '
                'the list (length %d)", i, l->len); return; }',
                (free('l->data[i]') if managed else ''),
                f'memmove(l->data + i, l->data + i + 1, sizeof({T}) * (size_t)(l->len - i - 1));',
                'l->len--; l->changes++;'],
            # a growable array's end (45.3): the last item given back (the caller owns it),
            # an empty one an IndexError
            f'{T} {name}_removeLast({name} l, const char* where)': [
                'if (l->len == 0) { fusion_fail(FUSION_KIND_IndexError, where, "removeLast on an empty '
                f'{what}"); return {none}; }}',
                'l->len--; l->changes++;',
                'return l->data[l->len];'],
            f'void {name}_clear({name} l)': [
                f'if (FUSION_UNLIKELY(l->ext)) {{ {name}_flush(l); while (!fusion_failed && l->ops->len(l->ext) > 0) '
                'l->ops->removeAt(l->ext, l->ops->len(l->ext) - 1); l->changes++; return; }',
                (f'for (int i = 0; i < l->len; i++) {{ {free("l->data[i]")} }}' if managed else ''),
                'l->len = 0; l->changes++;'],
            f'{T} {name}_at({name} l, int i, const char* where)': [
                f'if (FUSION_UNLIKELY(l->ext)) {{ {name}_flush(l); return *{name}_hold(l, l->ops->get(l->ext, i)); }}',
                'if (i < 0 || i >= l->len) { fusion_fail(FUSION_KIND_IndexError, where, "index %d is outside the '
                f'{what} (length %d)", i, l->len); return {none}; }}',
                'return l->data[i];'],
            f'{T}* {name}_ptr({name} l, int i, const char* where)': [
                f'if (FUSION_UNLIKELY(l->ext)) {{ {name}_flush(l); {T}* p = {name}_hold(l, l->ops->get(l->ext, i)); '
                'l->pending = i + 1; l->pendingSlot = (int)(p - l->held); return p; }',
                'if (i < 0 || i >= l->len) { fusion_fail(FUSION_KIND_IndexError, where, "index %d is outside the '
                f'{what} (length %d)", i, l->len); static {T} none; memset(&none, 0, sizeof none); return &none; }}',
                'return &l->data[i];'],
            f'bool {name}_eq({name} a, {name} b)': [
                f'if (FUSION_UNLIKELY(a->ext || b->ext)) {{ {name} x = {name}_view(a), y = {name}_view(b); bool r = {name}_eq(x, y); '
                f'{name}_free(&x); {name}_free(&y); return r; }}',
                'if (a->len != b->len) return false;',
                f'for (int i = 0; i < a->len; i++) if (!{eq}) return false;',
                'return true;'],
            f'int {name}_indexOf({name} l, {T} v)': [
                f'if (FUSION_UNLIKELY(l->ext)) {{ {name} s = {name}_view(l); int r = {name}_indexOf(s, v); {name}_free(&s); return r; }}',
                f'for (int i = 0; i < l->len; i++) if ({eq_v}) return i;',
                'return -1;'],
            f'bool {name}_contains({name} l, {T} v)': [f'return {name}_indexOf(l, v) >= 0;'],
            f'bool {name}_remove({name} l, {T} v)': [
                f'int i = {name}_indexOf(l, v);',
                'if (i < 0) return false;',
                f'{name}_removeAt(l, i, NULL);',
                'return true;'],
            # copyPart(start, count) (45.5, D.046): a count past the end stops there; a start
            # outside is an IndexError. Items copied (a string copied, an object shared)
            f'{name} {name}_part({T} const* items, int n, int start, int count, const char* where)': [
                'if (start < 0 || start >= n) { fusion_fail(FUSION_KIND_IndexError, where, "copyPart: start %d '
                f'is outside the {what} (length %d)", start, n); return NULL; }}',
                'if (count < 0) { fusion_fail(FUSION_KIND_IndexError, where, "copyPart: count %d is below 0", '
                'count); return NULL; }',
                'if (count > n - start) count = n - start;',
                f'{name} r = {name}_new();',
                f'{name}_grow(r, count);',
                f'for (int i = 0; i < count; i++) r->data[i] = {copy("items[start + i]")};',
                'r->len = count;',
                'return r;'],
            # copyPartAt(start, end): end included, past the end stops there; start after end reversed
            f'{name} {name}_partAt({T} const* items, int n, int start, int end, const char* where)': [
                'if (start < 0 || start >= n) { fusion_fail(FUSION_KIND_IndexError, where, "copyPartAt: start %d '
                f'is outside the {what} (length %d)", start, n); return NULL; }}',
                'if (end < 0) { fusion_fail(FUSION_KIND_IndexError, where, "copyPartAt: end %d is below 0", end); '
                'return NULL; }',
                'if (end >= n) end = n - 1;',
                'int step = start <= end ? 1 : -1;',
                'int count = (end - start) * step + 1;',
                f'{name} r = {name}_new();',
                f'{name}_grow(r, count);',
                f'for (int i = 0; i < count; i++) r->data[i] = {copy("items[start + i * step]")};',
                'r->len = count;',
                'return r;'],
            # a + b (45.4): another one's items added at the end, copied as slice does
            f'void {name}_append({name} l, {T} const* items, int n)': [
                f'if (FUSION_UNLIKELY(l->ext)) {{ {name}_flush(l); for (int i = 0; i < n && !fusion_failed; i++) '
                'l->ops->insert(l->ext, l->ops->len(l->ext), items[i]); l->changes++; return; }',
                f'{name}_grow(l, l->len + n);',
                f'for (int i = 0; i < n; i++) l->data[l->len + i] = {copy("items[i]")};',
                'l->len += n; l->changes++;'],
            # an array's toList() - a new list with copies of the elements (Task 32.10a.1)
            # an object or enum slot that is null is skipped (D.152) - a List never holds null (D.139)
            f'{name} {name}_copyFrom({T} const* items, int n)': [
                f'{name} r = {name}_new();',
                f'{name}_grow(r, n);',
                'int k = 0;',
                (f'for (int i = 0; i < n; i++) if (items[i] != {skip}) r->data[k++] = {clone("items[i]")};'
                 if skip else f'for (int i = 0; i < n; i++) r->data[k++] = {clone("items[i]")};'),
                'r->len = k;',
                'return r;'],
            f'{name} {name}_filter({name} l, bool (*keep)({T}))': [
                f'if (FUSION_UNLIKELY(l->ext)) {{ {name} s = {name}_view(l); {name} r = {name}_filter(s, keep); {name}_free(&s); return r; }}',
                f'{name} r = {name}_new();',
                f'for (int i = 0; i < l->len; i++) if (keep(l->data[i])) {name}_add(r, {copy("l->data[i]")});',
                'return r;'],
            # Stable merge sort: equal elements keep their order
            f'void {name}_msort({T}* a, {T}* tmp, int n, int (*cmp)({T}, {T}))': [
                'if (n < 2) return;',
                'int h = n / 2;',
                f'{name}_msort(a, tmp, h, cmp); {name}_msort(a + h, tmp, n - h, cmp);',
                'int i = 0, j = h, k = 0;',
                'while (i < h && j < n) tmp[k++] = cmp(a[j], a[i]) < 0 ? a[j++] : a[i++];',
                'while (i < h) tmp[k++] = a[i++];',
                'while (j < n) tmp[k++] = a[j++];',
                f'memcpy(a, tmp, sizeof({T}) * (size_t)n);'],
            f'void {name}_sortBy({name} l, int (*cmp)({T}, {T}))': [
                f'if (FUSION_UNLIKELY(l->ext)) {{ {name} s = {name}_view(l); {name}_sortBy(s, cmp); for (int i = 0; i < s->len && '
                f'!fusion_failed; i++) l->ops->set(l->ext, i, s->data[i]); {name}_free(&s); return; }}',
                'if (l->len < 2) return;',
                f'{T}* tmp = ({T}*)fusion_alloc(sizeof({T}) * (size_t)l->len);',
                f'{name}_msort(l->data, tmp, l->len, cmp);',
                'fusion_dealloc(tmp);'],
            # an array's values for a Collection (45.10): strings copied, objects shared
            f'{name} {name}_shallow({T} const* items, int n)': [
                f'{name} r = {name}_new();', f'{name}_grow(r, n);',
                f'for (int i = 0; i < n; i++) r->data[i] = {copy("items[i]")};', 'r->len = n;', 'return r;'],
            # a List of your own behind a List<E> (33.3d2, D.175): o and its core five (ops)
            f'{name} {name}_ext(void* o, const {name}_ops* ops)': [
                f'{name} r = {name}_new();', 'r->ext = o; r->ops = ops;', 'return r;'],
            # what get gave, kept a while so it can be handed out borrowed as an element is (4 at a time)
            f'{T}* {name}_hold({name} l, {T} v)': [
                f'if (!l->held) {{ l->held = ({T}*)fusion_alloc(sizeof({T}) * 4); memset(l->held, 0, sizeof({T}) * 4); }}',
                'int k = l->heldAt; l->heldAt = (k + 1) % 4;',
                (free('l->held[k]') if managed else ''),
                'l->held[k] = v;', 'return &l->held[k];'],
            # an element changed in place (xs[i] = v, xs[i].x = 5): set back - after the statement, or first
            # thing in the next operation on it
            f'void {name}_flush({name} l)': [
                'if (FUSION_LIKELY(!l || !l->ext || !l->pending)) return;',
                'int i = l->pending - 1; l->pending = 0;',
                'l->ops->set(l->ext, i, l->held[l->pendingSlot]);'],
            # one more holder of a List as Fusion's own: itself, or a copy of a List of your own
            f'{name} {name}_view({name} l)': [
                f'if (!l || !l->ext) return {name}_retain(l);',
                f'{name}_flush(l);',
                'int n = l->ops->len(l->ext);',
                f'{name} r = {name}_new();', f'{name}_grow(r, n);',
                'for (int i = 0; i < n && !fusion_failed; i++) r->data[r->len++] = l->ops->get(l->ext, i);',
                'return r;'],
            f'{name} {name}_snapOf({name} l)': [
                f'return (l && l->ext) ? {name}_view(l) : NULL;'],
            f'{name} {name}_viewOwn({name} l)': [
                'if (!l || !l->ext) return l;', f'{name} r = {name}_view(l);', f'{name}_free(&l);', 'return r;'],
            f'int {name}_len({name} l)': [
                f'if (FUSION_UNLIKELY(l->ext)) {{ {name}_flush(l); return l->ops->len(l->ext); }}', 'return l->len;'],
            f'{T}* {name}_data({name} l)': [
                'if (FUSION_LIKELY(!l->ext)) return l->data;',
                f'{name}_free(&l->snap);', f'l->snap = {name}_view(l);', 'return l->snap->data;'],
        }
        if isinstance(element, PrimitiveType) and element.name in _SORTABLE:
            order = ('fusion_str_cmp(a, b)' if element.name == 'string'
                     else '(a > b) - (a < b)')
            functions[f'int {name}_order({T} a, {T} b)'] = [f'return {order};']
            functions[f'void {name}_sort({name} l)'] = [f'{name}_sortBy(l, {name}_order);']
        self._option_checks(functions, name, element, T, is_map=False)      # Task 32.14
        for signature, body in functions.items():
            self.list_protos.append(f'static inline {signature};')
            self.list_bodies += [f'static inline {signature} {{'] + \
                [f'    {line}' for line in body if line] + ['}']

    def array_collection_code(self, node) -> str:
        """`int[3]` given as a Collection<int> (45.10, D.090): its values in an array block - strings copied, objects
        shared, as a List's copy - marked fixed (flag 8), so adding through the Collection is refused as removing is."""
        kind = node.as_array_collection
        block = ListType(location=node.location, element_type=kind.element_type)
        block.array_form = True
        name = self.list_c_name(block)
        node.wrapping_list = True
        try:
            items, count = self._array_operand(node, kind)
        finally:
            node.wrapping_list = False
        code = f'__extension__ ({{ {name} fusion_c = {name}_shallow({items}, {count}); fusion_c->flags |= 8; fusion_c; }})'
        return code if id(node) in self.consumed else self.fresh_temporary(code, block)

    def list_ext_code(self, node) -> str:
        """`List<int> xs = Ring()` (33.3d2, D.175): a List block around the object - its core five reached
        through a table made once per List type and class (`fusion_list_int_ops_fu_Ring__int`)."""
        name = self.map_type(node.as_list)
        kind, decl = node.list_class_type, node.list_class
        c = self._struct_c_name(kind)
        ops = f'{name}_ops_{c}'
        if ops not in self.list_ext_done:
            self.list_ext_done.add(ops)
            T = self.map_type(node.as_list.element_type)
            m = {n: self._mangle_function_name(f'{decl.name}.{n}') for n in ('len', 'get', 'set', 'insert', 'removeAt')}
            self.list_ext_lines += [
                f'// {decl.name} as a List (33.3d2): its core five',
                f'static int {ops}_len(void* o) {{ return {m["len"]}(({c}*)o); }}',
                f'static {T} {ops}_get(void* o, int i) {{ return {m["get"]}(({c}*)o, i); }}',
                f'static void {ops}_set(void* o, int i, {T} v) {{ {m["set"]}(({c}*)o, i, v); }}',
                f'static void {ops}_insert(void* o, int i, {T} v) {{ {m["insert"]}(({c}*)o, i, v); }}',
                f'static void {ops}_removeAt(void* o, int i) {{ {m["removeAt"]}(({c}*)o, i); }}',
                f'static void {ops}_release(void** p) {{ fusion_release_{c}(({c}**)p); }}',
                f'static const {name}_ops {ops} = {{ {ops}_len, {ops}_get, {ops}_set, {ops}_insert, '
                f'{ops}_removeAt, {ops}_release }};', '']
        node.wrapping_list, saved = True, node.inferred_type
        node.inferred_type = kind
        was_consumed = id(node) in self.consumed
        try:
            obj = self.owned_value(node, kind)             # the List holds the object
        finally:
            node.wrapping_list, node.inferred_type = False, saved
            if not was_consumed:
                # the object went into the List - the List itself is still the caller's to store or free
                self.consumed.discard(id(node))
        code = f'{name}_ext((void*)({obj}), &{ops})'
        # a new List: stored, or freed after the statement as any fresh value is
        return code if id(node) in self.consumed else self.fresh_temporary(code, node.as_list)

    def list_map_helper(self, source: ListType, result: ListType) -> str:
        """`xs.map(f)`: a list of what f returns for each element."""
        name = f'{self.list_c_name(source)}_map_{self._list_key(result.element_type)}'
        if name not in self.list_extras:
            self.list_extras.add(name)
            S, R = self.map_type(source.element_type), self.map_type(result.element_type)
            src, dst = self.list_c_name(source), self.list_c_name(result)
            signature = f'{dst} {name}({src} l, {R} (*f)({S}))'
            self.list_protos.append(f'static inline {signature};')
            self.list_bodies += [f'static inline {signature} {{',
                                 f'    {dst} r = {dst}_new();',
                                 f'    {src} s = {src}_view(l);     // a List of your own: a copy (33.3d2)',
                                 f'    for (int i = 0; i < s->len; i++) {dst}_add(r, f(s->data[i]));',
                                 f'    {src}_free(&s);', '    return r;', '}']
        return name

    def list_reduce_helper(self, source: ListType, value_type) -> str:
        """`xs.reduce(start, f)`: the running value starts as a copy of `start`; each step's
        result replaces it (the old one is freed)."""
        key = self._list_key(value_type)
        name = f'{self.list_c_name(source)}_reduce_{key}'
        if name not in self.list_extras:
            self.list_extras.add(name)
            S, V = self.map_type(source.element_type), self.map_type(value_type)
            src = self.list_c_name(source)
            managed = self.is_managed(value_type)
            signature = f'{V} {name}({src} l, {V} start, {V} (*f)({V}, {S}))'
            step = (f'{V} next = f(acc, s->data[i]); {" ".join(self.free_lines(value_type, "acc"))} acc = next;'
                    if managed else 'acc = f(acc, s->data[i]);')
            self.list_protos.append(f'static inline {signature};')
            self.list_bodies += [f'static inline {signature} {{',
                                 f'    {V} acc = {self.copy_code(value_type, "start") if managed else "start"};',
                                 f'    {src} s = {src}_view(l);     // a List of your own: a copy (33.3d2)',
                                 f'    for (int i = 0; i < s->len; i++) {{ {step} }}',
                                 f'    {src}_free(&s);', '    return acc;', '}']
        return name

    # ------------------------------------------------------------------ expressions

    def _held_null_check(self, element, name) -> list:
        """D.139 (52.10): the C lines refusing a null item of a List made from items - every
        item freed (they were the List's), then a NullError. A heap array's slot may be null
        (D.140, 45.10) - nothing to refuse."""
        if name.startswith('fusion_array_'):
            return []
        if self.is_class_type(element):
            is_null = 'items[i] == NULL'
        elif type(element).__name__ == 'EnumType':
            is_null = 'items[i] == FUSION_ENUM_NULL'
        else:
            return []
        frees = ' '.join(self.free_lines(element, 'v'))
        return [f'for (int i = 0; i < n; i++) if ({is_null}) {{ '
                f'for (int j = 0; j < n; j++) {{ {self.map_type(element)} v = items[j]; {frees} }} '
                f'fusion_fail(FUSION_KIND_NullError, NULL, "a List never holds null (D.139)"); '
                f'return {name}_new(); }}']

    def list_literal_code(self, node: ArrayLiteralExpr) -> str:
        list_type = node.inferred_type
        name = self.list_c_name(list_type)
        if not node.elements:
            return f'{name}_new()'
        element = list_type.element_type
        items = ', '.join([self.owned_value(e, element) for e in node.elements])
        code = f'{name}_from(({self.map_type(element)}[]){{{items}}}, {len(node.elements)})'
        if self._held_null_check(element, name):            # a null item is refused (52.10)
            return self.checked_code(code, self.map_type(list_type),
                                     ' '.join(self.free_lines(list_type, 'fusion_r')))
        return code

    def list_lvalue(self, expr, final: bool = True) -> str:
        """A C lvalue for a target that goes through a list element or a map value: xs[1] = 5,
        grid[1][0] = 9, people[0].name = "x", ages["Ada"] = 36. Only the final `m[k] = v`
        adds a missing key; a key on the way (`m["a"][0] = 5`) must already be there."""
        inner_type = getattr(getattr(expr, 'array', None), 'inferred_type', None)
        if isinstance(expr, IndexExpr) and isinstance(inner_type, ListType):
            name = self.list_c_name(inner_type)
            pointer = (f'{name}_ptr({self.list_lvalue(expr.array, False)}, {self.visit(expr.index)}, '
                       f'{self._where(expr)})')
            if isinstance(expr.array, (IdentifierExpr, MemberExpr)) and hasattr(self, 'list_flushes'):
                # a List of your own: the changed element set back once the statement is done (33.3d2)
                self.list_flushes.append(f'{name}_flush({self.visit(expr.array)})')
            return f'(*{self.checked_code(pointer, self.map_type(inner_type.element_type) + "*")})'
        if isinstance(expr, IndexExpr) and isinstance(inner_type, MapType):
            name = self.map_c_name(inner_type)
            base = self.list_lvalue(expr.array, False)
            if final:
                put = f'{name}_put({base}, {self.visit(expr.index)})'
                if getattr(self, 'collection_options', False):      # a fixed(n) Map may refuse a new key (47.5)
                    put = self.checked_code(put, self.map_type(inner_type.value_type) + '*')
                return f'(*{put})'
            pointer = f'{name}_ptr({base}, {self.visit(expr.index)}, {self._where(expr)})'
            return f'(*{self.checked_code(pointer, self.map_type(inner_type.value_type) + "*")})'
        if isinstance(expr, IndexExpr):
            return f'{self.list_lvalue(expr.array, False)}[{self.visit(expr.index)}]'
        if isinstance(expr, MemberExpr):
            if self.is_class_type(getattr(expr.object, 'inferred_type', None)):
                return self.visit(expr)             # an object's field (Task 32.10b)
            return f'{self.list_lvalue(expr.object, False)}.{self._field_name(expr.member)}'
        return self.visit(expr)

    @staticmethod
    def goes_through_list(expr) -> bool:
        """True for a target through a list element or a map value."""
        while isinstance(expr, (IndexExpr, MemberExpr)):
            inner = expr.array if isinstance(expr, IndexExpr) else expr.object
            if isinstance(expr, IndexExpr) and isinstance(getattr(inner, 'inferred_type', None),
                                                          (ListType, MapType)):
                return True
            expr = inner
        return False

    def _part_code(self, node, name: str, where: str) -> str:
        """`xs.copyPart(start, count)` / `copyPartAt(start, end)` (45.5): the receiver's items and
        length - a List or heap array held once in a name - then the part copied."""
        receiver = node.callee.object
        kind = receiver.inferred_type
        function = f'{name}_partAt' if node.list_method in ('copyPartAt', 'sliceAt') else f'{name}_part'
        first, second = (self.visit(a) for a in node.arguments)
        if isinstance(kind, ListType):
            return (f'__extension__ ({{ {self.map_type(kind)} fusion_p = {self.visit(receiver)}; '
                    f'{function}({self.map_type(kind)}_data(fusion_p), {self.map_type(kind)}_len(fusion_p), '
                    f'{first}, {second}, {where}); }})')
        items, count = self._array_operand(receiver, kind)
        return f'{function}({items}, {count}, {first}, {second}, {where})'

    def combine_code(self, node) -> str:
        """`a + b + c` (45.4): one new block, each part's items added in turn, left to right. A part
        on the heap is held once in a name; one made here (a call, a literal) frees itself after
        the statement, as any fresh value does."""
        name = self.list_c_name(node.inferred_type)
        parts = []

        def flatten(expr):
            if isinstance(expr, BinaryExpr) and getattr(expr, 'combine', None):
                flatten(expr.left)
                flatten(expr.right)
            else:
                parts.append(expr)
        flatten(node)
        steps = []
        for number, part in enumerate(parts, start=1):
            kind = part.inferred_type
            if isinstance(kind, ListType):
                held = f'fusion_part_{number}'
                steps.append(f'{self.map_type(kind)} {held} = {self.visit(part)}; '
                             f'{name}_append(fusion_r, {self.map_type(kind)}_data({held}), '
                             f'{self.map_type(kind)}_len({held}));')
            else:
                items, count = self._array_operand(part, kind)
                steps.append(f'{name}_append(fusion_r, {items}, {count});')
        code = (f'__extension__ ({{ {name} fusion_r = {name}_new(); ' + ' '.join(steps) + ' fusion_r; })')
        if id(node) in self.consumed:
            return code
        return self.fresh_temporary(code, node.inferred_type)

    def array_to_list_code(self, node) -> str:
        """`scores.toList()` on an array - a new List with copies of the elements."""
        receiver = node.callee.object
        kind = receiver.inferred_type
        if getattr(kind, 'array_form', False) and not isinstance(receiver, IdentifierExpr):
            # a heap array made by a call (45.10): held once, in one expression
            code = self.visit(receiver)
            return (f'__extension__ ({{ {self.map_type(kind)} fusion_a = {code}; '
                    f'{self.list_c_name(node.list_type)}_copyFrom(fusion_a->data, fusion_a->len); }})')
        items, count = self._array_operand(receiver, kind)
        return f'{self.list_c_name(node.list_type)}_copyFrom({items}, {count})'

    def list_method_code(self, node) -> str:
        """C for `xs.method(args)` (Task 18.5.1)."""
        method, list_type = node.list_method, node.list_type
        name = self.list_c_name(list_type)
        element = list_type.element_type
        receiver = node.callee.object
        args = node.arguments
        where = self._where(node)
        if method in ('copyPart', 'slice', 'copyPartAt', 'sliceAt'):
            return self._part_code(node, name, where)
        target = self.visit(receiver)       # the list itself - shared, changed in place
        if method == 'add':
            return f'{name}_add({target}, {self.owned_value(args[0], element)})'
        if method == 'insert':
            return f'{name}_insert({target}, {self.visit(args[0])}, {self.owned_value(args[1], element)}, {where})'
        if method in ('removeLast', 'pop'):             # a growable array (45.3)
            return f'{name}_removeLast({target}, {where})'
        if method == 'removeAt':
            return f'{name}_removeAt({target}, {self.visit(args[0])}, {where})'
        if method in ('noDuplicates', 'noNull', 'readOnly'):
            return f'{name}_{method}({target})'           # Task 32.14
        if method in ('clear', 'sort'):
            return f'{name}_{method}({target})'
        if method == 'sortBy':
            return f'{name}_sortBy({target}, {self.visit(args[0])})'
        if method in ('contains', 'indexOf', 'remove'):
            return f'{name}_{method}({target}, {self.visit(args[0])})'
        if method == 'len':
            return f'{name}_len({target})'          # a List of your own: its len() (33.3d2)
        if method == 'slice':
            return f'{name}_slice({target}, {self.visit(args[0])}, {self.visit(args[1])}, {where})'
        if method == 'toList':
            # a copy (deep, as byVal) - or with false the same list, shared (Task 32.10a.1)
            if not args:
                return f'{name}_clone({target})'
            return f'({self.visit(args[0])} ? {name}_clone({target}) : {name}_retain({target}))'
        if method == 'filter':
            return f'{name}_filter({target}, {self.visit(args[0])})'
        if method == 'join':
            self.text_list_helpers()
            return f'fusion_str_join({target}, {self.visit(args[0])}, {where})'
        if method == 'map':
            helper = self.list_map_helper(list_type, node.inferred_type)
            return f'{helper}({target}, {self.visit(args[0])})'
        if method == 'reduce':
            helper = self.list_reduce_helper(list_type, node.inferred_type)
            return f'{helper}({target}, {self.visit(args[0])}, {self.visit(args[1])})'
        raise NotImplementedError(f"Internal compiler error: List method '{method}'")

    # ------------------------------------------------------------------ Map<K, V> (18.5.2)

    def map_c_name(self, map_type) -> str:
        """The C type of a Map<K, V>; makes its code the first time."""
        name = 'fusion_' + self._list_key(map_type)
        if name not in self.list_types:
            for part in (map_type.key_type, map_type.value_type):
                if isinstance(part, (ListType, MapType)):
                    self.map_type(part)            # inner collection types first
            self.list_types[name] = map_type
            self._make_map_code(name, map_type.key_type, map_type.value_type)
        return name

    def _make_map_code(self, name: str, key, value) -> None:
        """An insertion-ordered hash map: entries in keys[] / vals[] (the order they were
        added), and an open-addressing index slots[] holding entry number + 1 (0 = empty)."""
        K, V = self.map_type(key), self.map_type(value)
        key_managed, value_managed = self.is_managed(key), self.is_managed(value)
        none = self.error_value(value)         # what a failed get gives back
        keys_list = self.list_c_name(ListType(location=None, element_type=key))
        values_list = self.list_c_name(ListType(location=None, element_type=value))

        def kcopy(code):
            return self.copy_code(key, code) if key_managed else code

        def vcopy(code):
            return self.copy_code(value, code) if value_managed else code

        def kclone(code):
            return self.clone_code(key, code) if key_managed else code

        def vclone(code):
            return self.clone_code(value, code) if value_managed else code

        def free_entry(i):
            parts = []
            if key_managed:
                parts += self.free_lines(key, f'm->keys[{i}]')
            if value_managed:
                parts += self.free_lines(value, f'm->vals[{i}]')
            return ' '.join(parts)

        if isinstance(key, EnumType):                       # Task 25.2
            hash_body = ['return (uint32_t)k * 2654435761u;']
            missing = (f'fusion_fail(FUSION_KIND_KeyError, where, "key %s is not in the map", '
                       f'{self.enum_text_code(key, "k")}.data);')
        elif key.name == 'string':
            hash_body = ['uint32_t h = 2166136261u;',
                         'for (int i = 0; i < k.len; i++) { h ^= (unsigned char)k.data[i]; h *= 16777619u; }',
                         'return h;']
            missing = ('fusion_fail(FUSION_KIND_KeyError, where, "key \\"%.*s\\" is not in the map", k.len, k.data);')
        elif key.name == 'long':                            # 47.1: both halves count
            hash_body = ['unsigned long long u = (unsigned long long)k;',
                         'return (uint32_t)(u ^ (u >> 32)) * 2654435761u;']
            missing = 'fusion_fail(FUSION_KIND_KeyError, where, "key %lld is not in the map", k);'
        elif key.name in ('int128', 'int256'):              # 47.7: every 64-bit part counts
            parts = 2 if key.name == 'int128' else 4
            hash_body = [f'fusion_u{key.name} u = (fusion_u{key.name})k; unsigned long long h = 0;',
                         f'for (int i = 0; i < {parts}; i++) {{ h ^= (unsigned long long)u; u >>= 64; }}',
                         'return (uint32_t)(h ^ (h >> 32)) * 2654435761u;']
            missing = (f'fusion_fail(FUSION_KIND_KeyError, where, "key %s is not in the map", '
                       f'fusion_{key.name}_text(k).bytes);')
        else:
            hash_body = ['return (uint32_t)k * 2654435761u;']
            missing = ('fusion_fail(FUSION_KIND_KeyError, where, "key %d is not in the map", (int)k);'
                       if key.name in ('int', 'short')
                       else 'fusion_fail(FUSION_KIND_KeyError, where, "key \'%s\' is not in the map", fusion_char_text(k).bytes);')
        key_eq = self.value_equality('m->keys[e - 1]', key, 'k', key)
        value_eq = self.value_equality('a->vals[i]', value, 'b->vals[j]', value)
        functions = {
            f'uint32_t {name}_hash({K} k)': hash_body,
            f'{name} {name}_new(void)': [
                f'{name} r = ({name})fusion_alloc(sizeof({name}_s));',
                f'memset(r, 0, sizeof({name}_s));',
                'r->count = 1;',
                f'r->fusion_class = {name}_class();      // a Collection<Entry<K, V>> (32.6)',
                'return r;'],
            f'{name} {name}_retain({name} m)': ['if (m) m->count++;', 'return m;'],
            f'int {name}_find({name} m, {K} k)': [
                'if (m->nslots == 0) return -1;',
                'uint32_t mask = (uint32_t)m->nslots - 1;',
                f'for (uint32_t s = {name}_hash(k) & mask;; s = (s + 1) & mask) {{',
                '    int e = m->slots[s];',
                '    if (e == 0) return -1;',
                f'    if ({key_eq}) return e - 1;',
                '}'],
            f'void {name}_index({name} m, int nslots)': [
                'if (m->slots) fusion_dealloc(m->slots);',
                'm->slots = (int*)fusion_alloc(sizeof(int) * (size_t)nslots);',
                'memset(m->slots, 0, sizeof(int) * (size_t)nslots);',
                'm->nslots = nslots;',
                'uint32_t mask = (uint32_t)nslots - 1;',
                f'for (int i = 0; i < m->len; i++) {{ uint32_t s = {name}_hash(m->keys[i]) & mask; '
                'while (m->slots[s]) s = (s + 1) & mask; m->slots[s] = i + 1; }'],
            f'{V}* {name}_put({name} m, {K} k)': [
                f'int i = {name}_find(m, k);',
                'if (i >= 0) return &m->vals[i];',
                f'if (m->max && m->len >= m->max) {{ static {V} spare; fusion_fail(FUSION_KIND_CapacityError, NULL, '
                f'"the Map holds at most %d keys (fixed(%d))", m->max, m->max); return &spare; }}',   # 47.5
                'if (m->len == m->cap) {',
                '    int cap = m->cap < 8 ? 8 : m->cap * 2;',
                f'    {K}* keys = ({K}*)fusion_alloc(sizeof({K}) * (size_t)cap);',
                f'    {V}* vals = ({V}*)fusion_alloc(sizeof({V}) * (size_t)cap);',
                f'    if (m->len > 0) {{ memcpy(keys, m->keys, sizeof({K}) * (size_t)m->len); '
                f'memcpy(vals, m->vals, sizeof({V}) * (size_t)m->len); }}',
                '    if (m->keys) { fusion_dealloc(m->keys); fusion_dealloc(m->vals); }',
                '    m->keys = keys; m->vals = vals; m->cap = cap;',
                '}',
                f'm->keys[m->len] = {kcopy("k")};',
                f'm->vals[m->len] = {self._default_value_code(value)};',
                'm->len++; m->changes++;',
                f'if (m->len * 2 > m->nslots) {name}_index(m, m->nslots < 16 ? 16 : m->nslots * 2);',
                'else {',
                '    uint32_t mask = (uint32_t)m->nslots - 1;',
                f'    uint32_t s = {name}_hash(k) & mask;',
                '    while (m->slots[s]) s = (s + 1) & mask;',
                '    m->slots[s] = m->len;',
                '}',
                'return &m->vals[m->len - 1];'],
            f'{V}* {name}_ptr({name} m, {K} k, const char* where)': [
                f'int i = {name}_find(m, k);',
                f'if (i < 0) {{ {missing} static {V} none; memset(&none, 0, sizeof none); return &none; }}',
                'return &m->vals[i];'],
            f'{V} {name}_get({name} m, {K} k, const char* where)': [
                f'int i = {name}_find(m, k);',
                f'if (i < 0) {{ {missing} return {none}; }}',
                'return m->vals[i];'],
            f'{V} {name}_getOr({name} m, {K} k, {V} otherwise)': [
                f'int i = {name}_find(m, k);',
                'return i < 0 ? otherwise : m->vals[i];'],
            f'bool {name}_has({name} m, {K} k)': [f'return {name}_find(m, k) >= 0;'],
            f'bool {name}_remove({name} m, {K} k)': [
                f'int i = {name}_find(m, k);',
                'if (i < 0) return false;',
                free_entry('i'),
                f'memmove(m->keys + i, m->keys + i + 1, sizeof({K}) * (size_t)(m->len - i - 1));',
                f'memmove(m->vals + i, m->vals + i + 1, sizeof({V}) * (size_t)(m->len - i - 1));',
                'm->len--; m->changes++;',
                f'{name}_index(m, m->nslots);',
                'return true;'],
            f'void {name}_clear({name} m)': [
                f'for (int i = 0; i < m->len; i++) {{ {free_entry("i")} }}' if (key_managed or value_managed) else '',
                'm->len = 0; m->changes++;',
                'if (m->slots) memset(m->slots, 0, sizeof(int) * (size_t)m->nslots);'],
            f'{name} {name}_clone({name} v)': [
                f'{name} r = {name}_new();',
                'if (v->len == 0) return r;',
                f'r->keys = ({K}*)fusion_alloc(sizeof({K}) * (size_t)v->len);',
                f'r->vals = ({V}*)fusion_alloc(sizeof({V}) * (size_t)v->len);',
                f'for (int i = 0; i < v->len; i++) {{ r->keys[i] = {kclone("v->keys[i]")}; r->vals[i] = {vclone("v->vals[i]")}; }}',
                'r->len = r->cap = v->len;',
                f'{name}_index(r, v->nslots);',
                'return r;'],
            # copy(x) shallow (70.1): a new map - its values' Lists, Maps and objects shared (counted)
            f'{name} {name}_copy_shallow({name} v)': [
                f'{name} r = {name}_new();',
                'if (v->len == 0) return r;',
                f'r->keys = ({K}*)fusion_alloc(sizeof({K}) * (size_t)v->len);',
                f'r->vals = ({V}*)fusion_alloc(sizeof({V}) * (size_t)v->len);',
                f'for (int i = 0; i < v->len; i++) {{ r->keys[i] = {kcopy("v->keys[i]")}; '
                f'r->vals[i] = {self.share_code(value, "v->vals[i]") if value_managed else "v->vals[i]"}; }}',
                'r->len = r->cap = v->len;',
                f'{name}_index(r, v->nslots);',
                'return r;'],
            f'void {name}_free({name}* mp)': [
                f'{name} m = *mp;',
                '*mp = NULL;',
                'if (!m || --m->count > 0) return;',
                f'for (int i = 0; i < m->len; i++) {{ {free_entry("i")} }}' if (key_managed or value_managed) else '',
                'if (m->keys) { fusion_dealloc(m->keys); fusion_dealloc(m->vals); }',
                'if (m->slots) fusion_dealloc(m->slots);',
                'fusion_dealloc(m);'],
            f'void {name}_set({name}* dst, {name} value)': [
                f'{name} old = *dst;', '*dst = value;', f'{name}_free(&old);'],
            f'{keys_list} {name}_keys({name} m)': [
                f'{keys_list} r = {keys_list}_new();',
                f'for (int i = 0; i < m->len; i++) {keys_list}_add(r, {kcopy("m->keys[i]")});',
                'return r;'],
            f'{values_list} {name}_values({name} m)': [
                f'{values_list} r = {values_list}_new();',
                f'for (int i = 0; i < m->len; i++) {values_list}_add(r, {vcopy("m->vals[i]")});',
                'return r;'],
            f'bool {name}_eq({name} a, {name} b)': [
                'if (a->len != b->len) return false;',
                'for (int i = 0; i < a->len; i++) {',
                f'    int j = {name}_find(b, a->keys[i]);',
                f'    if (j < 0 || !{value_eq}) return false;',
                '}',
                'return true;'],
        }
        self._option_checks(functions, name, value, V, is_map=True)        # Task 32.14
        for signature, body in functions.items():
            self.list_protos.append(f'static inline {signature};')
            self.list_bodies += [f'static inline {signature} {{'] + \
                [f'    {line}' for line in body if line] + ['}']

    def map_method_code(self, node) -> str:
        """C for `m.method(args)` (Task 18.5.2)."""
        method, map_type = node.map_method, node.map_type
        name = self.map_c_name(map_type)
        receiver, args = node.callee.object, node.arguments
        target = self.visit(receiver)       # the map itself - shared, changed in place
        if method == 'len':
            return f'({target})->len'
        if method == 'clear':
            return f'{name}_clear({target})'
        if method == 'get':
            return f'{name}_getOr({target}, {self.visit(args[0])}, {self.visit(args[1])})'
        if method in ('keys', 'values'):
            return f'{name}_{method}View({target})'      # a borrowed view (32.6, D.095)
        if method in ('noNull', 'readOnly'):
            return f'{name}_{method}({target})'           # Task 32.14
        return f'{name}_{method}({target}, {self.visit(args[0])})'   # has, remove

    # ------------------------------------------------------------------ text <-> lists (18.5.3)

    def text_list_helpers(self) -> None:
        """split / join / lines / words - made the first time a program uses one, after
        List<string>'s own functions (they return or take a List<string>)."""
        if 'text_lists' in self.list_extras:
            return
        self.list_extras.add('text_lists')
        lst = self.list_c_name(ListType(location=None, element_type=PrimitiveType(location=None, name='string')))
        functions = {
            # Every piece between separators ("a,,b" -> a, "", b); "" splits into characters
            f'{lst} fusion_str_split(fusion_string s, fusion_string sep)': [
                f'{lst} r = {lst}_new();',
                'if (sep.len == 0) {',
                '    for (int i = 0; i < s.len; ) { int n = fusion_utf8_size((unsigned char)s.data[i]); '
                f'{lst}_add(r, fusion_str_make(s.data + i, n)); i += n; }}',
                '    return r;',
                '}',
                'int from = 0;',
                'for (int i = fusion_find(s, 0, sep.data, sep.len); i >= 0; i = fusion_find(s, from, sep.data, sep.len)) {',
                f'    {lst}_add(r, fusion_str_make(s.data + from, i - from));',
                '    from = i + sep.len;',
                '}',
                f'{lst}_add(r, fusion_str_make(s.data + from, s.len - from));',
                'return r;'],
            f'fusion_string fusion_str_join({lst} whole, fusion_string sep, const char* where)': [
                f'{lst} parts = {lst}_view(whole);     // a List of your own: a copy (33.3d2)',
                'long long len = 0;',
                'for (int i = 0; i < parts->len; i++) len += parts->data[i].len + (i > 0 ? sep.len : 0);',
                'int total = fusion_checked_size(len, "join", where), o = 0;',
                f'if (total < 0) {{ {lst}_free(&parts); return FUSION_STR(""); }}',
                'char* out = (char*)fusion_alloc((size_t)total + 1);',
                'for (int i = 0; i < parts->len; i++) {',
                '    if (i > 0) { memcpy(out + o, sep.data, (size_t)sep.len); o += sep.len; }',
                '    memcpy(out + o, parts->data[i].data, (size_t)parts->data[i].len); o += parts->data[i].len;',
                '}',
                f'{lst}_free(&parts);',
                'return fusion_str_take(out, total);'],
            # Lines without their "\n" (or "\r\n"); a last newline doesn't make an empty line
            f'{lst} fusion_str_lines(fusion_string s)': [
                f'{lst} r = {lst}_new();',
                'int from = 0;',
                'for (int i = 0; i <= s.len; i++) {',
                '    if (i < s.len && s.data[i] != \'\\n\') continue;',
                '    if (i == s.len && from == s.len) break;',
                '    int end = i;',
                '    if (end > from && s.data[end - 1] == \'\\r\') end--;',
                f'    {lst}_add(r, fusion_str_make(s.data + from, end - from));',
                '    from = i + 1;',
                '}',
                'return r;'],
            # readLines(path): the file's text split into lines (Task 18.5.5)
            f'{lst} fusion_readLines(fusion_string path, const char* where)': [
                'fusion_string text = fusion_readText(path, where);',
                f'{lst} r = fusion_str_lines(text);',
                'fusion_str_free(&text);',
                'return r;'],
            # listFiles(folder) (35.15, D.404): the run-time's sorted names, in a List<string>
            f'{lst} fusion_listFiles(fusion_string folder, const char* where)': [
                'int n = 0;',
                'fusion_string* names = fusion_list_folder(folder, &n, where);',
                f'{lst} r = {lst}_new();',
                f'for (int i = 0; i < n; i++) {lst}_add(r, names[i]);',
                'free(names);',
                'return r;'],
            # Words between runs of spaces, tabs and newlines - never an empty word
            f'{lst} fusion_str_words(fusion_string s)': [
                f'{lst} r = {lst}_new();',
                'int i = 0;',
                'while (i < s.len) {',
                '    while (i < s.len && fusion_is_space(s.data[i])) i++;',
                '    int start = i;',
                '    while (i < s.len && !fusion_is_space(s.data[i])) i++;',
                f'    if (i > start) {lst}_add(r, fusion_str_make(s.data + start, i - start));',
                '}',
                'return r;'],
        }
        for signature, body in functions.items():
            self.list_protos.append(f'static inline {signature};')
            self.list_bodies += [f'static inline {signature} {{'] + [f'    {line}' for line in body] + ['}']
