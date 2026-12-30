"""C for enums (Task 25.2).

A plain enum is an int in C, with a typedef for its name and two helpers:

    typedef int fu_Color;
    static fusion_string fu_Color__text(int v)                       its value's name
    static fu_Color fu_Color__fromString(fusion_string s, where)     a name back to a value

Color.Red is just its number; Color.values() is a list built from the numbers.

An enum whose values carry data (Task 25.4) becomes a struct instead - a `tag` (the value's
number), then a union (35.16b, D.405): each value's fields in a struct of their own,
`<Value>__<field>`, so the value is as big as its biggest case, not all of them together.
The union and its structs have no names, so a field is still `v.Number__value`.
lower_data_enums() swaps the enum's type for that struct everywhere; making, copying,
freeing and == look at the tag first, as only the value in use has its fields set.

    Token.Number(42)  ->  (fu_Token){.tag = 0, .Number__value = 42}

A match (Task 25.3) becomes an if / else-if chain, not a C switch. `continue` in a case
acts on the loop around it; `break` jumps to the match's end label (Task 30.12):

    fusion_val_1 = <subject>;                                the subject, evaluated once
    fusion_val_2 = (fusion_val_1 == 0 || ...) ? 1 : ... : 0;  which case runs
    (the statement's temporaries are freed here)
    if (fusion_val_2 == 1) { ... } else if ... else { ... }
"""

from dataclasses import dataclass, fields as dataclass_fields, is_dataclass

from src.parser.ast_nodes import case_guard
from src.parser.ast_nodes import (EnumDecl, EnumStaticCall, EnumType, EnumValueExpr, ListType,
                                  LiteralExpr, MatchStmt, PrimitiveType, StructDecl, StructField,
                                  StructType, TypeNode)
from src.semantic.enums import ENUM_NULL
from .c_names import mangle_function_name, local_c_name, c_member_name
from .c_runtime import escape_c_text
from src.utils.deep import any_of  # a walk that recurses - no C limit (HP.10)


@dataclass
class BoxType(TypeNode):
    """Code generation only (Task 25.5): a field of an enum that holds the enum itself,
    `Add(Expr left, Expr right)` - in C a pointer to a copy on the heap, still a value:
    copying copies what it points to, freeing frees it. NULL while that value isn't the
    one in use."""
    inner: TypeNode = None


class EnumsMixin:
    """Enum code generation; needs self.enum_decls (generate())."""

    def lower_data_enums(self, program) -> None:
        """Give each enum with data a struct, and use it for every value of the enum."""
        structs = {}
        self.boxed_enums = {}
        for enum in [d for d in program.declarations if isinstance(d, EnumDecl)]:
            if not any(v.fields for v in enum.variants):
                continue
            tag = StructField(location=enum.location, name='tag',     # unset: null (30.11)
                              field_type=PrimitiveType(location=enum.location, name='int'),
                              default_value=LiteralExpr(location=enum.location, value=ENUM_NULL,
                                                        type_hint='int'))
            fields = [tag] + [StructField(location=f.location, name=f'{v.name}__{f.name}',
                                          field_type=f.field_type)
                              for v in enum.variants for f in v.fields]
            struct = StructDecl(location=enum.location, name=enum.name, fields=fields)
            struct.enum_decl = enum
            # which value each field belongs to - its tag number (35.16b: one union, a struct per value)
            struct.field_tags = {f'{v.name}__{f.name}': v.value for v in enum.variants for f in v.fields}
            enum.struct_decl = struct
            structs[enum.name] = struct
        if not structs:
            return
        skip = ('location', 'declaration', 'callee_declaration', 'scope', 'struct_decl', 'enum_decl')

        def convert(node):
            if isinstance(node, EnumType) and node.name in structs:
                return StructType(location=node.location, name=node.name,
                                  declaration=structs[node.name])
            return None

        seen = set()

        def walk(node):
            if isinstance(node, list):
                for i, item in enumerate(node):
                    new = convert(item)
                    if new is not None:
                        node[i] = new
                    walk(node[i])
                return
            if not is_dataclass(node) or isinstance(node, type) or id(node) in seen:
                return
            seen.add(id(node))
            for f in dataclass_fields(node):
                if f.name in skip:
                    continue
                value = getattr(node, f.name)
                new = convert(value)
                if new is not None:
                    setattr(node, f.name, new)
                    value = new
                walk(value)

        walk(program.declarations)
        walk([s.fields for s in structs.values()])
        # A field holding its own enum is boxed (Task 25.5)
        for struct in structs.values():
            for field in struct.fields:
                if isinstance(field.field_type, StructType) and field.field_type.name == struct.name:
                    field.field_type = BoxType(location=field.location, inner=field.field_type)
                    self.boxed_enums[struct.name] = field.field_type.inner
        parts = [part for struct in structs.values() for part in self._box_large_values(struct)]
        program.declarations.extend(parts + list(structs.values()))

    def _box_large_values(self, struct) -> list:
        """A value whose fields take more than `[memory] boxLargerThan` bytes (35.16c, D.405): its fields become
        a struct of their own, `Shape__Big`, and the enum holds one box of it, `Big__` - so every value of the
        enum stays small. Read as `(*v.Big__).field`; copied, freed and compared through the box. Returns
        the new structs."""
        from src.semantic.stack_arrays import size_and_alignment
        limit = getattr(self, 'box_larger_than', 128)
        struct.boxed_values = {}
        made = []
        for variant in struct.enum_decl.variants:
            names = [f'{variant.name}__{f.name}' for f in variant.fields]
            own = [f for f in struct.fields[1:] if f.name in names]
            if not own:
                continue
            part = StructDecl(location=struct.location, name=f'{struct.name}__{variant.name}',
                              fields=[StructField(location=f.location, name=f.name.split('__', 1)[1],
                                                  field_type=f.field_type) for f in own])
            size, _ = size_and_alignment(StructType(location=part.location, name=part.name,
                                                    declaration=part), {})
            if size <= limit:
                continue
            inner = StructType(location=part.location, name=part.name, declaration=part)
            box = StructField(location=struct.location, name=f'{variant.name}__',
                              field_type=BoxType(location=struct.location, inner=inner))
            at = struct.fields.index(own[0])
            struct.fields[at:at + len(own)] = [box]
            for name in names:
                del struct.field_tags[name]
            struct.field_tags[box.name] = variant.value
            struct.boxed_values[variant.name] = part
            self.boxed_enums[part.name] = inner
            made.append(part)
        return made

    def box_prototype_lines(self) -> list:
        lines = []
        for inner in getattr(self, 'boxed_enums', {}).values():
            c = self.map_type(inner)
            lines += [f'static inline struct {c}* fusion_box_make_{c}({c} v);',
                      f'static inline struct {c}* fusion_box_copy_{c}(struct {c}* p);',
                      f'static inline void fusion_box_free_{c}(struct {c}** p);',
                      f'static int fusion_box_eq_{c}(struct {c}* a, struct {c}* b);']
        return ['// Enums holding themselves (Task 25.5)'] + lines + [''] if lines else []

    def box_body_lines(self) -> list:
        """make / copy / free - after the struct's own copy and free helpers."""
        lines = []
        for inner in getattr(self, 'boxed_enums', {}).values():
            c = self.map_type(inner)
            # a large value of numbers only (35.16c) owns nothing but its box: copied as it is, nothing inside freed
            managed = self.is_managed(inner)
            copied = f'fusion_copy_{c}(*p)' if managed else '*p'
            inside = f'fusion_free_{c}(*p); ' if managed else ''
            lines += [
                f'static inline struct {c}* fusion_box_make_{c}({c} v) {{ {c}* p = ({c}*)'
                f'fusion_alloc(sizeof({c})); *p = v; return p; }}',
                f'static inline struct {c}* fusion_box_copy_{c}(struct {c}* p) {{ return p ? '
                f'fusion_box_make_{c}({copied}) : NULL; }}',
                f'static inline void fusion_box_free_{c}(struct {c}** p) {{ if (*p) {{ '
                f'{inside}fusion_dealloc(*p); *p = NULL; }} }}']
        return lines

    def box_equality_lines(self) -> list:
        """== on what two boxes point to - after the equality helpers it may call."""
        lines = []
        for inner in getattr(self, 'boxed_enums', {}).values():
            c = self.map_type(inner)
            same = self.value_equality('(*a)', inner, '(*b)', inner)
            lines.append(f'static int fusion_box_eq_{c}(struct {c}* a, struct {c}* b) {{ '
                         f'if (!a || !b) return a == b; return {same}; }}')
        return lines

    @staticmethod
    def by_tag(struct, lines_of_field, value: str = 'v') -> list:
        """An enum struct's per-field C lines, grouped by the value they belong to - each group run only
        when that value is the one in use (35.16b): `if (v.tag == 0) { ... }`."""
        groups = {}
        for field in struct.fields[1:]:
            groups.setdefault(struct.field_tags[field.name], []).extend(lines_of_field(field))
        result = []
        for tag, lines in groups.items():
            if lines:
                result += [f'    if ({value}.tag == {EnumsMixin.enum_number(tag)}) {{'] + \
                          ['    ' + line for line in lines] + ['    }']
        return result

    @staticmethod
    def data_struct(type_node):
        """The struct of an enum with data, if type_node is one (Task 25.4)."""
        decl = getattr(type_node, 'declaration', None)
        return decl if getattr(decl, 'enum_decl', None) is not None else None

    def enum_c_name(self, type_node) -> str:
        return mangle_function_name(type_node.name)

    @staticmethod
    def enum_number(value: int) -> str:
        return f'({value})' if value < 0 else str(value)

    def enum_default_value(self, type_node: EnumType) -> int:
        """A value nobody gave: null (Task 30.11 - it was the first value); a default enum's default value (71.2,
        D.295 - never null)."""
        decl = getattr(type_node, 'declaration', None)
        if getattr(decl, 'is_default', False):
            return decl.variant(decl.default_variant).value
        return ENUM_NULL

    def enum_section_lines(self, enums) -> list:
        """The typedef and helpers of every enum - right after the runtime, before the list
        types and structs that may hold enums."""
        lines = []
        for enum in enums:
            c = mangle_function_name(enum.name)
            data = getattr(enum, 'struct_decl', None) is not None   # a struct (Task 25.4)
            lines += [f'// enum {enum.name} (Task 25)'] + ([] if data else [f'typedef int {c};'])
            lines += [f'static inline fusion_string {c}__text(int v) {{', '    switch (v) {',
                      '        case FUSION_ENUM_NULL: return FUSION_STR("null");']   # 30.11
            for variant in getattr(enum, 'name_variants', None) or enum.variants:   # a family's every value (71.3)
                shown = getattr(variant, 'text', None)            # the enum's own toString() (47.3)
                shown = variant.name if shown is None else shown
                text = escape_c_text(shown, '"')
                lines.append(f'        case {self.enum_number(variant.value)}: '
                             f'return FUSION_STRU("{text}", {len(shown)});')
            lines += ['    }', '    return FUSION_STR("");', '}']
            if data:
                lines.append('')
                continue
            lines += self.enum_table_lines(enum, c)
            lines += [f'static inline {c} {c}__fromString(fusion_string s, const char* where) {{']
            for variant in enum.variants:
                text = escape_c_text(variant.name, '"')
                size = len(variant.name.encode('utf-8'))
                lines.append(f'    if (s.len == {size} && memcmp(s.data, "{text}", {size}) == 0) '
                             f'return {self.enum_number(variant.value)};')
            lines += [f'    fusion_fail(FUSION_KIND_UnknownValueError, where, "\\"%.*s\\" is not a value of enum '
                      f'{escape_c_text(enum.name, chr(34))}", s.len, s.data);',
                      f'    return {self.enum_number(enum.variants[0].value)};', '}', '']
        return lines

    # ---- an enum as a built-in value struct (Task 47.3, D.188-D.193) ----

    def enum_table_lines(self, enum, c: str) -> list:
        """The enum's name text, fromValue, and - with fields - one static const table of structs (never on the
        heap, nothing freed) with `__at` to reach a value's entry; without fields but given data, a const array
        per value with `__item`."""
        lines = [f'static inline fusion_string {c}__name(int v) {{', '    switch (v) {']
        for variant in getattr(enum, 'name_variants', None) or enum.variants:     # a family's every value (71.3)
            lines.append(f'        case {self.enum_number(variant.value)}: '
                         f'return FUSION_STRU("{escape_c_text(variant.name, chr(34))}", {len(variant.name)});')
        lines += ['    }', '    return FUSION_STR("null");', '}',
                  f'static inline {c} {c}__fromValue(int v, const char* where) {{', '    switch (v) {']
        for variant in enum.variants:
            number = self.enum_number(variant.value)
            lines.append(f'        case {number}: return {number};')
        lines += ['    }', f'    fusion_fail(FUSION_KIND_UnknownValueError, where, "%d is not an id of enum '
                            f'{escape_c_text(enum.name, chr(34))}", v);',
                  f'    return {self.enum_number(enum.variants[0].value)};', '}']
        fields = [f for f in enum.fields if f.field_type.name in self._ENUM_C_FIELDS]
        if fields and all(getattr(v, 'data', None) is not None for v in enum.variants):
            members = ' '.join([f'{self.map_type(f.field_type)} {c_member_name(f.name)};' for f in fields])
            rows = []
            for variant in enum.variants:
                cells = ', '.join([self._enum_constant(variant.data[f.name], f.field_type.name) for f in fields])
                rows.append(f'    {{ {cells} }},')
            lines += [f'typedef struct {{ {members} }} {c}__data;',
                      f'static const {c}__data {c}__table[] = {{'] + rows + ['};',
                      f'static inline const {c}__data* {c}__at(int v, const char* where) {{', '    switch (v) {']
            for i, variant in enumerate(enum.variants):
                lines.append(f'        case {self.enum_number(variant.value)}: return &{c}__table[{i}];')
            lines += ['    }', f'    fusion_fail(FUSION_KIND_NullError, where, "the {escape_c_text(enum.name, chr(34))} '
                                f'value is null - it has no fields");', f'    return &{c}__table[0];', '}']
        kind = getattr(enum, 'items_type', None)
        if kind is not None:
            ctype = self.map_type(PrimitiveType(location=enum.location, name=kind))
            zero = self._enum_constant('' if kind == 'string' else False if kind == 'bool' else 0, kind)
            for variant in enum.variants:
                items = getattr(variant, 'items', None) or []
                cells = ', '.join([self._enum_constant(x, kind) for x in items]) or zero
                lines.append(f'static const {ctype} {c}__items_{variant.name}[] = {{ {cells} }};')
            lines += [f'static inline {ctype} {c}__item(int v, int i, const char* where) {{', '    int n = -1;',
                      f'    const {ctype}* items = NULL;', '    switch (v) {']
            for variant in enum.variants:
                count = len(getattr(variant, 'items', None) or [])
                lines.append(f'        case {self.enum_number(variant.value)}: items = {c}__items_{variant.name}; '
                             f'n = {count}; break;')
            lines += ['    }',
                      f'    if (n < 0) {{ fusion_fail(FUSION_KIND_NullError, where, "the {escape_c_text(enum.name, chr(34))} '
                      f'value is null - it holds nothing"); return {zero}; }}',
                      f'    if (i < 0 || i >= n) {{ fusion_fail(FUSION_KIND_IndexError, where, "index %d is outside the '
                      f'value (it holds %d)", i, n); return {zero}; }}',
                      '    return items[i];', '}']
        return lines + ['']

    _ENUM_C_FIELDS = ('bool', 'char', 'byte', 'short', 'int', 'long', 'int128', 'int256', 'float', 'double', 'string')

    @staticmethod
    def _enum_constant(value, kind: str) -> str:
        """A value worked out when compiling, as a C constant of the field's type."""
        if kind == 'string':
            text = str(value)
            return (f'{{ .data = (char*)"{escape_c_text(text, chr(34))}", .len = {len(text.encode("utf-8"))}, '
                    f'.chars = {len(text)} }}')
        if kind == 'bool':
            return 'true' if value else 'false'
        if kind == 'char':
            return str(ord(value)) if value else '0'
        if kind in ('float', 'double'):
            return repr(float(value)) if value == value else '(0.0/0.0)'
        number = int(value)
        if kind in ('int128', 'int256') and not -(1 << 63) < number < (1 << 63):
            body = f'{abs(number)}wb'
            return f'((fusion_{kind})({"-" if number < 0 else ""}{body}))'
        return f'{number}LL' if kind in ('long', 'int128', 'int256') else str(number)

    def fusion_type_code(self, kind: str, value) -> str:
        """FusionType's min / max / default as a C constant of the type it describes (47.4)."""
        if kind == 'decimal':
            return self.decimal_literal_code(int(value), 0)
        if kind == 'money':
            if value == -(1 << 63):
                return 'fusion_money_of((-9223372036854775807LL - 1), 0)'
            return f'fusion_money_of({int(value)}LL, 0)'
        if kind == 'string':
            return 'FUSION_STR("")'
        if kind == 'long' and value == -(1 << 63):
            return '(-9223372036854775807LL - 1)'
        if kind in ('float', 'double') and value not in (0, 0.0):
            p = 'DBL' if kind == 'double' else 'FLT'
            return f'(-__{p}_MAX__)' if value < 0 else f'__{p}_MAX__'
        if kind == 'int' and value == -(1 << 31):
            return '(-2147483647 - 1)'
        if kind == 'char':
            return f'((fusion_char){int(value)})'       # a code point - U+10FFFF is the last
        return self._enum_constant(value, kind)

    def _enum_of(self, node):
        kind = getattr(node, 'inferred_type', None)
        return getattr(kind, 'declaration', None) or getattr(node, 'declaration', None)

    def enum_field_code(self, node) -> str:
        """`p.mass` - the value's entry in the static table (a null value a NullError); `p.id` the value itself;
        `p.enumTypeName` its name as written (47.3)."""
        decl = self._enum_of(node.object)
        c = mangle_function_name(decl.name)
        value = self.visit(node.object)
        if node.enum_field == 'id':
            return f'({value})'
        if node.enum_field == 'enumTypeName':
            return f'{c}__name({value})'
        entry = self.checked_code(f'{c}__at({value}, {self._where(node)})', f'const {c}__data*')
        return f'({entry})->{c_member_name(node.enum_field)}'

    def enum_item_code(self, node) -> str:
        """`SMALL[1]` - an item of the value's const fixed array, checked (47.3, D.191)."""
        decl = self._enum_of(node.array)
        c = mangle_function_name(decl.name)
        ctype = self.map_type(PrimitiveType(location=node.location, name=decl.items_type))
        return self.checked_code(f'{c}__item({self.visit(node.array)}, {self.visit(node.index)}, '
                                 f'{self._where(node)})', ctype)

    def enum_null_code(self, type_node) -> str:
        """null as a value of an enum (Task 30.11)."""
        struct = self.data_struct(type_node)
        if struct is None:
            return 'FUSION_ENUM_NULL'
        tag = LiteralExpr(location=struct.location, value=ENUM_NULL, type_hint='int')
        return self._struct_initializer(struct, [tag] + [None] * (len(struct.fields) - 1))

    def visit_IsNullExpr(self, node) -> str:
        """x == null / x is null / x?.null (Task 30.11)."""
        if getattr(node, 'both_null', False):
            return '0' if node.negated else '1'           # null == null (Task 32.2g)
        code = self.visit(node.operand)
        if not getattr(node, 'can_be_null', False):
            return f'((void)({code}), {1 if node.negated else 0})'   # never null (a warning)
        operator = '!=' if node.negated else '=='
        if self.is_class_type(node.operand.inferred_type):
            return f'(({code}) {operator} NULL)'          # an object (Task 32.10b)
        kind = node.operand.inferred_type
        if isinstance(kind, PrimitiveType) and kind.name == 'string':
            return f'(({code}).data {operator} NULL)'     # an Iterator's null (D.094)
        if type(kind).__name__ in ('ListType', 'MapType'):
            return f'(({code}) {operator} NULL)'
        if self.data_struct(node.operand.inferred_type) is not None:
            return f'(({code}).tag {operator} FUSION_ENUM_NULL)'
        return f'(({code}) {operator} FUSION_ENUM_NULL)'

    def visit_EnumValueExpr(self, node: EnumValueExpr) -> str:
        number = node.declaration.variant(node.member).value
        struct = getattr(node.declaration, 'struct_decl', None)
        if struct is None:
            return self.enum_number(number)
        # A value without data of an enum with data: its tag, every field at its default
        tag = LiteralExpr(location=node.location, value=number, type_hint='int')
        return self._struct_initializer(struct, [tag] + [None] * (len(struct.fields) - 1))

    def visit_EnumStaticCall(self, node: EnumStaticCall) -> str:
        decl = node.declaration
        c = mangle_function_name(decl.name)
        if node.method in ('values', 'ownValues'):
            list_name = self.list_c_name(node.inferred_type)
            chosen = getattr(decl, 'own_variants', decl.variants) if node.method == 'ownValues' else decl.variants
            numbers = ', '.join([self.enum_number(v.value) for v in chosen])
            if not chosen:                                      # a child adding no values of its own (71.3)
                code = f'{list_name}_from(NULL, 0)'
            else:
                code = f'{list_name}_from(({c}[]){{{numbers}}}, {len(chosen)})'
            if id(node) in getattr(self, 'consumed', set()):
                return code
            return self.fresh_temporary(code, node.inferred_type)   # freed unless stored
        if node.method == 'fromString':   # the text is borrowed; an unknown name fails (26.4)
            return self.checked_code(f'{c}__fromString({self.visit(node.arguments[0])}, '
                                     f'{self._where(node)})', c)
        if node.method == 'fromValue':    # by id; an unknown one fails (47.3, D.193)
            return self.checked_code(f'{c}__fromValue({self.visit(node.arguments[0])}, '
                                     f'{self._where(node)})', c)
        # Token.Number(42) - its tag and its own fields (Task 25.4)
        struct = decl.struct_decl
        variant = decl.variant(node.method)
        given = dict(zip((f'{variant.name}__{f.name}' for f in variant.fields),
                         node.resolved_arguments or node.arguments))
        tag = LiteralExpr(location=node.location, value=variant.value, type_hint='int')
        part = getattr(struct, 'boxed_values', {}).get(variant.name)
        if part is not None:
            # a large value (35.16c): its fields in their own struct, on the heap - the enum holds the box
            inner = self._struct_initializer(part, [given.get(f'{variant.name}__{f.name}') for f in part.fields])
            box = f'fusion_box_make_{self._mangle_function_name(part.name)}({inner})'
            code = (f'({self._mangle_function_name(struct.name)}){{.tag = {self.visit(tag)}, '
                    f'.{self._field_name(variant.name + "__")} = {box}}}')
        else:
            values = [tag] + [given.get(f.name) for f in struct.fields[1:]]
            code = self._struct_initializer(struct, values)
        if not self.is_managed(node.inferred_type) or id(node) in getattr(self, 'consumed', set()):
            return code
        return self.fresh_temporary(code, node.inferred_type)   # freed unless stored

    def visit_MatchStmt(self, node: MatchStmt) -> str:
        subject_type = node.subject.inferred_type
        held = self.data_struct(subject_type) is not None and self.is_fresh(node.subject) \
            and self.is_managed(subject_type)
        # The match's own scope: `break` in a case jumps to its end label (Task 30.12)
        self.match_count = getattr(self, 'match_count', 0) + 1
        self.push_scope('match')
        self.cleanup_scopes[-1].update(label=f'fusion_match_end_{self.match_count}', used=False,
                                       finally_depth=len(getattr(self, 'finally_stack', None) or []))
        if held:
            # A new value with data (a call's result): kept in an owned local while the
            # cases read its data, freed when the match ends - or by a return / break
            subject = self._declare_temp('match', self.map_type(subject_type))
            self.emit_line(f'{subject} = {self.owned_value(node.subject, subject_type)}')
            self.register_owned(subject, subject_type)
        else:
            subject = self._declare_temp('val', self.map_type(subject_type))
            self.emit_line(f'{subject} = {self.visit(node.subject)}')
        guarded = any_of(case_guard(case) is not None for case in node.cases)
        chosen = self._declare_temp('val', 'int')
        if guarded:
            self._guarded_choice(node, subject, subject_type, chosen)
        else:
            choice = '0'
            for number in range(len(node.cases), 0, -1):
                tests = ' || '.join([self._pattern_test(subject, subject_type, p)
                                    for p in node.cases[number - 1].patterns])
                choice = f'({tests}) ? {number} : {choice}'
            self.emit_line(f'{chosen} = {choice}')
            self.flush_temps()          # a temporary subject is no longer needed
        keyword = 'if'
        # Every value has a case: the last one runs whenever the others don't - so C
        # (and GCC's "end of non-void function" check) sees that one always runs
        covers_all = node.else_body is None and getattr(node, 'exhaustive', False) \
            and case_guard(node.cases[-1]) is None
        if covers_all and self.can_be_null_enum(subject_type) and not getattr(node, 'has_null_case', False):
            # Every value has a case, but null has none and there is no else: a NullError
            # (Task 30.11) - checked first, so C still sees one case always run
            test = (f'{subject}.tag' if self.data_struct(subject_type) is not None else subject)
            name = escape_c_text(getattr(subject_type, 'name', 'enum'), '"')
            self.emit(f'if ({test} == FUSION_ENUM_NULL) {{')
            self.indent()
            self.emit_line(self.checked_code(f'fusion_null_fail({self._where(node)}, "a match '
                                             f'on a null {name} with no case for null")', None))
            self.dedent()
            self.emit('}')
        if node.falls:
            self._fall_cases(node, chosen, covers_all)
        else:
            for number, case in enumerate(node.cases, 1):
                if covers_all and number == len(node.cases):
                    self.emit('{' if number == 1 else '} else {')
                else:
                    self.emit(f'{keyword} ({chosen} == {number}) {{')
                self.indent()
                self._case_body(case, subject, subject_type)
                self.dedent()
                keyword = '} else if'
            if node.else_body is not None:
                self.emit('} else {')
                self.indent()
                self.visit(node.else_body)
                self.dedent()
            self.emit('}')
        if self.cleanup_scopes[-1]['used']:
            self.emit(f"{self.cleanup_scopes[-1]['label']}:;")
        self.pop_scope()
        return ''

    def visit_MatchExpr(self, node) -> str:
        """A match that gives a value (Task 46.2) - C's own `?:`, one test per case:

            (fusion_val_3 = n, (fusion_val_3 == 6 || fusion_val_3 == 7) ? "Weekend" : "Weekday")

        The subject is read once. A string (or other managed) result: every value is made
        owned, as `?:` does (Task 30.7). With no `_` the last case is the fallback - every
        value has a case; a null enum with no null case is a NullError, as in a statement."""
        subject_type, result_type = node.subject.inferred_type, node.inferred_type
        subject = self._declare_temp('val', self.map_type(subject_type))
        managed = self.is_managed(result_type)

        def value(expr):
            return self.owned_value(expr, result_type) if managed else self.visit(expr)

        tests = [' || '.join([self._pattern_test(subject, subject_type, p) for p in case.patterns])
                 for case in node.cases]
        values = [value(case.value) for case in node.cases]
        if node.else_body is not None:
            code = value(node.else_body)
        else:
            code, tests, values = values[-1], tests[:-1], values[:-1]
            if self.can_be_null_enum(subject_type) and not getattr(node, 'has_null_case', False):
                test = f'{subject}.tag' if self.data_struct(subject_type) is not None else subject
                name = escape_c_text(getattr(subject_type, 'name', 'enum'), '"')
                fail = self.checked_code(f'fusion_null_fail({self._where(node)}, "a match on a '
                                         f'null {name} with no case for null")', None)
                code = (f'({test} == FUSION_ENUM_NULL ? ({fail}, '
                        f'{self._default_value_code(result_type)}) : {code})')
        for test, choice in zip(reversed(tests), reversed(values)):
            code = f'({test}) ? {choice} : {code}'
        code = f'({subject} = {self.visit(node.subject)}, {code})'
        if managed and id(node) not in self.consumed:
            return self.fresh_temporary(code, result_type)
        return code

    def _fall_cases(self, node, chosen: str, covers_all: bool) -> None:
        """`fall match` (Task 30.13): the matching case runs, then each case below it, until a
        break (which jumps to the match's end) - and the else, which also runs when nothing
        matched. When every value has a case, the last one always runs (null was checked
        first), so C sees it too."""
        for number, case in enumerate(node.cases, 1):
            if covers_all and number == len(node.cases):
                self.emit('{')
            else:
                self.emit(f'if ({chosen} != 0 && {chosen} <= {number}) {{')
            self.indent()
            self.visit(case.body)
            self.dedent()
            self.emit('}')
        if node.else_body is not None:
            self.emit('{')
            self.indent()
            self.visit(node.else_body)
            self.dedent()
            self.emit('}')

    def _guarded_choice(self, node, subject: str, subject_type, chosen: str) -> None:
        """A match with a guard (Task 66.5, D.246): the cases tested in order - a guarded one only when its
        values match, with its names set (`case x if x < 0`, `case Number(n) if n > 9`); the first that holds
        is chosen."""
        self.emit_line(f'{chosen} = 0')
        for number, case in enumerate(node.cases, 1):
            tests = ' || '.join([self._pattern_test(subject, subject_type, p) for p in case.patterns])
            self.emit(f'if ({chosen} == 0 && ({tests})) {{')
            self.indent()
            guard = case_guard(case)
            if guard is None:
                self.emit_line(f'{chosen} = {number}')
            else:
                self.push_scope('block')
                self._declare_bindings(case, subject, subject_type)
                self.emit_line(f'if ({self.visit(guard)}) {chosen} = {number}')
                self.flush_temps()
                self.pop_scope()
            self.dedent()
            self.emit('}')
        self.flush_temps()

    def visit_GuardStmt(self, node) -> str:
        return ''                    # tested before the case is chosen (_guarded_choice)

    def _case_body(self, case, subject: str, subject_type) -> None:
        """A case's body - after `case Number(n)`, n holds a copy of the value's data; after
        `case x if ...`, x a copy of the value."""
        pattern = case.patterns[0]
        if not pattern.bindings and not pattern.binds:
            self.visit(case.body)
            return
        self.push_scope('block')
        self._declare_bindings(case, subject, subject_type)
        self.visit(case.body)
        self.pop_scope()

    def _declare_bindings(self, case, subject: str, subject_type) -> None:
        pattern = case.patterns[0]
        if pattern.binds:
            value = self.copy_code(subject_type, subject) if self.is_managed(subject_type) else subject
            self.emit_line(f'{self.map_type(subject_type)} {pattern.binds} = {value}')
            self.register_owned(pattern.binds, subject_type, case.location)
            return
        if not pattern.bindings:
            return
        struct = self.data_struct(subject_type)
        part = getattr(struct, 'boxed_values', {}).get(pattern.name)
        for name, f in zip(pattern.bindings, struct.enum_decl.variant(pattern.name).fields):
            if name == '_':
                continue
            if part is not None:            # a large value, on the heap (35.16c)
                field = f'(*{subject}.{self._field_name(pattern.name + "__")}).{self._field_name(f.name)}'
                stored = self._stored_field_type(part, f.name)
            else:
                field = f'{subject}.{self._field_name(f"{pattern.name}__{f.name}")}'
                stored = self._stored_field_type(struct, f"{pattern.name}__{f.name}")
            if isinstance(stored, BoxType):
                field = f'(*{field})'               # an enum holding itself (Task 25.5)
            value = self.copy_code(f.field_type, field) if self.is_managed(f.field_type) else field
            self.emit_line(f'{self.map_type(f.field_type)} {name} = {value}')
            self.register_owned(name, f.field_type, case.location)

    @staticmethod
    def _stored_field_type(struct, name: str):
        return next(f.field_type for f in struct.fields if f.name == name)

    def _pattern_test(self, subject: str, subject_type, pattern) -> str:
        if pattern.binds:
            return '1'                   # case x if ... - any value; the guard decides (66.5)
        if pattern.is_null:
            # case null (Task 30.12) - only an enum can be null today
            if not self.can_be_null_enum(subject_type):
                return '0'
            test = f'{subject}.tag' if self.data_struct(subject_type) is not None else subject
            return f'{test} == FUSION_ENUM_NULL'
        if type(subject_type).__name__ == 'ErrorType':
            # case FileError: that type or a subtype (Task 26.10); case Error: any error
            number = self.error_kind_number(getattr(pattern, 'error_declaration', None))
            return f'({subject}.active && fusion_error_is({subject}.kind, {number}))'
        if pattern.name is not None:
            struct = self.data_struct(subject_type)
            enum = struct.enum_decl if struct is not None else subject_type.declaration
            number = self.enum_number(enum.variant(pattern.name).value)
            return f'{subject}.tag == {number}' if struct is not None else f'{subject} == {number}'
        if getattr(pattern, 'range_end', None) is not None:     # case 0...9 (33.2f), case 0.0...0.5 (47.6f)
            if getattr(subject_type, 'name', None) in ('float', 'double'):
                low, high = (self._range_part(v, 'double') for v in (pattern.value, pattern.range_end))
            else:
                low, high = self.visit(pattern.value), self.visit(pattern.range_end)
            return f'({subject} >= {low} && {subject} <= {high})'
        return self.value_equality(subject, subject_type, self.visit(pattern.value),
                                   pattern.value.inferred_type)

    def can_be_null_enum(self, type_node) -> bool:
        return isinstance(type_node, EnumType) or self.data_struct(type_node) is not None

    def enum_text_code(self, type_node, code: str) -> str:
        """An enum value's name as a (static, never freed) fusion_string - for an enum with
        data, the name of the value only (its data is read through match)."""
        if self.data_struct(type_node) is not None:
            return f'{self.enum_c_name(type_node)}__text(({code}).tag)'
        return f'{self.enum_c_name(type_node)}__text({code})'
