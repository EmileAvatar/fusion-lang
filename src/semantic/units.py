"""Units of measure (Task 72.11, D.347-D.356) - the scaffolding, with a toy kind Units.Distance.

    double<Units.Distance> a = 12.5<m>          any unit of the kind - the value keeps the unit written (D.350)
    double<Units.Distance<m>> b = 12.5<m>       the unit part of the type (D.355)
    b = a.to(m)                                 converted by hand; [units] convert = "auto" converts by itself

Runs first of all (after the Currency module is added), before names are resolved: every unit type and value is
lowered to plain Fusion, so nothing after this knows units exist -
- a fixed unit (`double<Units.Distance<m>>`) becomes the number itself (`double`); a conversion between two fixed
  units is a factor worked out while compiling
- a kind (`double<Units.Distance>`) becomes a struct of its value and its unit's number (`UnitsDistanceDouble`),
  with helper functions written here in Fusion (of, in, add, sub, scale, text)
The kinds come from src/stdlib/Fusion/Units/Units.fusion and from the program's own enums that extend `Units`
(a new kind) or `Units.<Kind>` (more units of a kind, D.356) - those enums are data only and are taken out.

Checks (the truth table: files/spec, 72.11): another kind - always an error; another unit of the kind into a fixed
unit - an error under [units] convert = "error" (the default), converted under "auto"; a name in two kinds decided by
where it goes, else an error (D.353); an int never loses a part - an Error while running (D.350).
Why: files/Research/Units/Why_explicit_units.md (the Mars Climate Orbiter, the Gimli Glider).
"""

import os
from dataclasses import fields as dataclass_fields, is_dataclass
from typing import Dict, List, Optional

from src.parser.ast_nodes import (
    AssignmentStmt, BinaryExpr, CallExpr, EnumDecl, FunctionDecl, IdentifierExpr, IndexExpr, InterpolatedStringExpr,
    LiteralExpr,
    MemberExpr, PrimitiveType, ReturnStmt, StringExprPart, StructDecl, StructType, UnaryExpr, UnitLiteralExpr,
    UnitType, VarDeclStmt,
)
from .errors import SemanticError

UNITS_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'stdlib', 'Fusion', 'Units', 'Units.fusion')
_SKIP = ('location', 'inferred_type', 'declaration', 'scope', 'callee_declaration', 'resolved_arguments')


class Kind:
    """A kind of unit: its units in order, each with its factor to the base and the enum it came from."""

    def __init__(self, name: str):
        self.name = name
        self.units: Dict[str, float] = {}
        self.origin: Dict[str, str] = {}
        self.offsets: Dict[str, float] = {}           # a point's offset to the base (degC 273.15 - 72.11h, D.370)
        self.formula = None                          # ('/', 'Distance', 'Time') - a combined kind (72.11g, D.369)
        self.change_of: Optional[str] = None         # TemperatureChange: the point kind it is the change of
        self.change: Optional[str] = None            # Temperature: its change kind

    def index(self, unit: str) -> int:
        return list(self.units).index(unit)

    def offset(self, unit: str) -> float:
        return self.offsets.get(unit, 0.0)

    def affine(self) -> bool:
        return any(self.offsets.values())

    def base_unit(self) -> Optional[str]:
        """The unit every other is converted through - factor 1, no offset (m, s, m/s, m2, K)."""
        for unit, factor in self.units.items():
            if abs(factor - 1.0) < 1e-12 and not self.offset(unit):
                return unit
        return None

    def scales(self) -> Optional[List[int]]:
        """Each unit as a whole number of the smallest - for int values; None when a ratio isn't whole."""
        if self.affine() or self.formula or not self.units:      # combined kinds take double (D.369)
            return None
        smallest = min(self.units.values())
        found = []
        for factor in self.units.values():
            ratio = factor / smallest
            if abs(ratio - round(ratio)) > 1e-9 * ratio:
                return None
            found.append(int(round(ratio)))
        return found


class Desc:
    """What an expression holds: a kind, its unit when known while compiling (None - only while running), int or
    double. A written value `5<g>` whose kind isn't settled yet has kind None and its candidate kinds."""

    def __init__(self, kind: Optional[str], unit: Optional[str], base: str, candidates=None, literal=False):
        self.kind, self.unit, self.base = kind, unit, base
        self.candidates = candidates or []
        self.literal = literal


def _number(node) -> Optional[float]:
    if isinstance(node, LiteralExpr) and isinstance(node.value, (int, float)) and not isinstance(node.value, bool):
        return node.value
    if isinstance(node, UnaryExpr) and node.operator == '-':
        inner = _number(node.operand)
        return None if inner is None else -inner
    return None


def _unit_arg(node) -> Optional[str]:
    """The unit named in .to(...): km, or km/h (72.11g)."""
    if isinstance(node, IdentifierExpr):
        return node.name
    if isinstance(node, BinaryExpr) and node.operator == '/' and isinstance(node.left, IdentifierExpr) \
            and isinstance(node.right, IdentifierExpr):
        return f"{node.left.name}/{node.right.name}"
    return None


def _uses_units(program) -> bool:
    found = []

    def visit(node):
        if found:
            return
        if isinstance(node, list):
            for item in node:
                visit(item)
            return
        if isinstance(node, (UnitType, UnitLiteralExpr)):
            found.append(node)
            return
        if isinstance(node, EnumDecl) and _unit_parent(node):
            found.append(node)
            return
        if isinstance(node, StringExprPart):
            visit(node.expression)
            return
        if not is_dataclass(node) or isinstance(node, type):
            return
        for f in dataclass_fields(node):
            if f.name not in _SKIP:
                visit(getattr(node, f.name))
    visit(program.declarations)
    return bool(found)


def _unit_parent(decl) -> Optional[str]:
    parent = getattr(decl, 'parent', None)
    if isinstance(parent, str) and (parent == 'Units' or parent.startswith('Units.')):
        return parent
    return None


def _read_enum(decl, kind: Kind, errors, warnings, kinds: Dict[str, Kind]) -> None:
    for variant in decl.variants:
        args = variant.arguments or []
        factor = _number(args[0]) if args else None
        if factor is None or factor <= 0:
            errors.append(SemanticError(f"Unit '{variant.name}' of Units.{kind.name} needs its factor to the base unit "
                                        f"- {variant.name}(0.3048) (D.354)", variant.location))
            continue
        if variant.name in kind.units:
            errors.append(SemanticError(f"Unit '{variant.name}' is already a unit of Units.{kind.name} (from "
                                        f"{kind.origin[variant.name]}) - a library never changes a unit's meaning "
                                        f"(D.356)", variant.location))
            continue
        for other in kinds.values():
            if other is not kind and variant.name in other.units:
                warnings.append(SemanticError(
                    f"Unit '{variant.name}' of Units.{kind.name} is also a unit of Units.{other.name} - allowed, but "
                    f"discouraged: a value written <{variant.name}> needs its kind where it isn't clear (D.353)",
                    variant.location))
        kind.units[variant.name] = factor
        kind.origin[variant.name] = decl.name
        offset = _number(args[1]) if len(args) > 1 else None
        if offset:
            kind.offsets[variant.name] = offset


MARKERS = {'per': 2, 'times': 2, 'changeOf': 1}


def _marker(decl):
    """`per(Distance, Time)`, `times(Distance, Distance)`, `changeOf(Temperature)` - a kind made of others."""
    if len(decl.variants) != 1 or decl.variants[0].name not in MARKERS:
        return None
    args = decl.variants[0].arguments or []
    if len(args) != MARKERS[decl.variants[0].name] or not all(isinstance(a, IdentifierExpr) for a in args):
        return None
    return decl.variants[0].name, [a.name for a in args]


def _new_kind(decl, name: str, kinds: Dict[str, Kind], errors, warnings) -> None:
    kind = kinds[name] = Kind(name)
    marker = _marker(decl)
    if marker is None:
        _read_enum(decl, kind, errors, warnings, kinds)
    elif marker[0] == 'changeOf':
        kind.change_of = marker[1][0]
    else:
        kind.formula = ('/' if marker[0] == 'per' else '*', marker[1][0], marker[1][1])
    kind.location = decl.location


def _derive(kinds: Dict[str, Kind], errors) -> None:
    """The units of the kinds made of others - after every unit is read, so a library's own count too."""
    for kind in kinds.values():
        if kind.change_of is not None:
            point = kinds.get(kind.change_of)
            if point is None or point.formula or point.change_of:
                errors.append(SemanticError(f"Units.{kind.name} is changeOf({kind.change_of}) - no such kind of unit",
                                            kind.location))
                continue
            kind.units = dict(point.units)                  # the same names and factors, no offset
            kind.origin = {u: kind.name for u in kind.units}
            point.change = kind.name
    for kind in kinds.values():
        if kind.formula is None:
            continue
        op, a, b = kind.formula
        first, second = kinds.get(a), kinds.get(b)
        if first is None or second is None or first.formula or second.formula:
            errors.append(SemanticError(f"Units.{kind.name} is made of {a} and {b} - each must be a kind of its own "
                                        f"units", kind.location))
            continue
        if first.affine() or second.affine():
            errors.append(SemanticError(f"Units.{kind.name}: a kind with an offset ({a if first.affine() else b}) "
                                        f"can't be combined", kind.location))
            continue
        if op == '/':
            for ua, fa in first.units.items():
                for ub, fb in second.units.items():
                    kind.units[f"{ua}/{ub}"] = fa / fb
        elif a == b:
            for ua, fa in first.units.items():
                kind.units[f"{ua}2"] = fa * fa
        else:
            errors.append(SemanticError(f"Units.{kind.name} = {a} * {b} - a kind times another isn't built yet; "
                                        f"times(X, X) is", kind.location))
            continue
        kind.origin = {u: kind.name for u in kind.units}


def load_kinds(program, errors, warnings) -> Dict[str, Kind]:
    """Fusion's kinds (Units.fusion), then the program's: `enum X extends Units` a new kind X, `enum X extends
    Units.K` more units of K (D.356). The program's unit enums are taken out - they are data only."""
    from src.lexer.lexer import Lexer
    from src.parser.parser import Parser
    kinds: Dict[str, Kind] = {}
    with open(UNITS_FILE, encoding='utf-8') as f:
        builtin = Parser(Lexer(f.read(), 'Units.fusion').tokenize()).parse_program()
    for decl in builtin.declarations:
        if isinstance(decl, EnumDecl):
            _new_kind(decl, decl.name, kinds, errors, warnings)
    own = [d for d in program.declarations if isinstance(d, EnumDecl) and _unit_parent(d)]
    for decl in own:                                         # new kinds first, so units may be added to them
        if decl.parent == 'Units':
            name = decl.name.split('.')[-1]
            if name in kinds:
                errors.append(SemanticError(f"Units.{name} is already a kind - add units to it with "
                                            f"'enum {decl.name} extends Units.{name}' (D.356)", decl.location))
                continue
            _new_kind(decl, name, kinds, errors, warnings)
    for decl in own:
        if decl.parent != 'Units':
            name = decl.parent[len('Units.'):]
            if name not in kinds:
                errors.append(SemanticError(f"'{decl.name}' extends {decl.parent} - there is no such kind of unit; "
                                            f"the kinds: {', '.join('Units.' + k for k in kinds)}", decl.location))
                continue
            if kinds[name].formula or kinds[name].change_of:
                errors.append(SemanticError(f"Units.{name}'s units are made from its parts - add a unit to them "
                                            f"instead", decl.location))
                continue
            _read_enum(decl, kinds[name], errors, warnings, kinds)
    _derive(kinds, errors)
    program.declarations = [d for d in program.declarations if d not in own]
    return kinds


class Lowering:
    """Lowers every unit type and value of a program to plain Fusion (see the module's doc)."""

    def __init__(self, program, kinds: Dict[str, Kind], convert: str, errors, warnings):
        self.program, self.kinds, self.convert = program, kinds, convert
        self.errors, self.warnings = errors, warnings
        self.needed = set()                       # (kind, base) whose struct and helpers are written
        self.exact_needed = False
        self.functions: Dict[str, FunctionDecl] = {}
        self.fields: Dict[str, Dict[str, object]] = {}
        self.module_vars: Dict[str, object] = {}
        self.scope: Dict[str, object] = {}
        self.this_class: Optional[str] = None
        self.result_type = None

    # ---- the types ----------------------------------------------------------------------------------------------

    def desc_of_type(self, t) -> Optional[Desc]:
        if isinstance(t, UnitType):
            return Desc(t.kind, t.unit, t.base.name if isinstance(t.base, PrimitiveType) else 'double')
        return None

    def check_type(self, t) -> None:
        if not isinstance(t, UnitType):
            return
        base = t.base.name if isinstance(t.base, PrimitiveType) else '?'
        if base not in ('int', 'double'):
            self.errors.append(SemanticError(f"A unit goes on an int or a double - {base}<Units.{t.kind}> isn't "
                                             f"built yet", t.location))
        if t.kind not in self.kinds:
            self.errors.append(SemanticError(f"Units.{t.kind} is not a kind of unit - the kinds: "
                                             f"{', '.join('Units.' + k for k in self.kinds)}", t.location))
        elif t.unit is not None and t.unit not in self.kinds[t.kind].units:
            self.errors.append(SemanticError(self._unknown(t.unit, t.kind), t.location))

    def plain_type(self, t):
        """The type a unit type becomes: the number itself for a fixed unit, the kind's struct for any unit."""
        if not isinstance(t, UnitType):
            return t
        self.check_type(t)
        base = t.base.name if isinstance(t.base, PrimitiveType) else 'double'
        if t.unit is not None or t.kind not in self.kinds or base not in ('int', 'double'):
            return PrimitiveType(location=t.location, name=base)
        self.needed.add((t.kind, base))
        return StructType(location=t.location, name=self.struct_name(t.kind, base))

    def struct_name(self, kind: str, base: str) -> str:
        return f"Units{kind}{base.capitalize()}"

    def helper(self, kind: str, base: str, what: str) -> str:
        return f"units{kind}{base.capitalize()}{what}"

    def _unknown(self, unit: str, kind: str) -> str:
        return (f"'{unit}' is not a unit of Units.{kind} - its units: {', '.join(self.kinds[kind].units)} "
                f"(a library may add more - D.356)")

    # ---- what an expression holds -------------------------------------------------------------------------------

    def desc(self, node) -> Optional[Desc]:
        if isinstance(node, UnitLiteralExpr):
            base = 'int' if isinstance(node.value, LiteralExpr) and node.value.type_hint == 'int' else 'double'
            if node.kind is not None:
                return Desc(node.kind, node.unit, base, literal=True)
            found = [k for k, kind in self.kinds.items() if node.unit in kind.units]
            if len(found) == 1:
                return Desc(found[0], node.unit, base, literal=True)
            return Desc(None, node.unit, base, candidates=found, literal=True)
        if isinstance(node, IdentifierExpr):
            t = self.scope.get(node.name)
            if t is None and self.this_class is not None:
                t = self.fields.get(self.this_class, {}).get(node.name)
            if t is None:
                t = self.module_vars.get(node.name)
            return self.desc_of_type(t)
        if isinstance(node, MemberExpr):
            owner = self.class_of(node.object)
            if owner is not None:
                return self.desc_of_type(self.fields.get(owner, {}).get(node.member))
            return None
        if isinstance(node, CallExpr):
            callee = node.callee
            if isinstance(callee, MemberExpr) and callee.member == 'to':
                inner = self.desc(callee.object)
                if inner is not None and len(node.arguments) == 1 and _unit_arg(node.arguments[0]):
                    return Desc(inner.kind, _unit_arg(node.arguments[0]), inner.base)
            function = self.function_of(callee)
            if function is not None:
                return self.desc_of_type(function.return_type)
            return None
        if isinstance(node, BinaryExpr) and node.operator in ('+', '-', '*', '/'):
            left, right = self.desc(node.left), self.desc(node.right)
            made = self.result_desc(node.operator, left, right)
            if made is not None:
                return made
            if node.operator in ('+', '-'):
                return left
            return left or (right if node.operator == '*' else None)
        return None

    # ---- combined kinds (72.11g, D.369) and points with their change (72.11h, D.370) ---------------------------

    def combine(self, op: str, a: Optional[str], b: Optional[str]):
        """(the result's kind, whether it is the kind's own formula) for `a op b` - None when no kind names it."""
        for kind in self.kinds.values():
            if kind.formula is None or a is None or b is None:
                continue
            f, x, y = kind.formula
            if f == '/':
                if op == '/' and a == x and b == y:
                    return kind.name, True                           # Distance / Time - a Speed
                if op == '*' and ((a == kind.name and b == y) or (a == y and b == kind.name)):
                    return x, False                                  # Speed * Time - a Distance
                if op == '/' and a == x and b == kind.name:
                    return y, False                                  # Distance / Speed - a Time
            else:
                if op == '*' and ((a == x and b == y) or (a == y and b == x)):
                    return kind.name, True                           # Distance * Distance - an Area
                if op == '/' and a == kind.name and b in (x, y):
                    return (y if b == x else x), False               # Area / Distance - a Distance
        return None

    def _pick(self, d: Optional[Desc], prefer: Optional[str]) -> Optional[Desc]:
        if d is None or d.kind is not None:
            return d
        if prefer is not None and prefer in d.candidates:
            return Desc(prefer, d.unit, d.base, literal=True)
        return None

    def result_desc(self, op: str, left: Optional[Desc], right: Optional[Desc]) -> Optional[Desc]:
        """What `left op right` holds when it makes another kind - a combined one, or a point and its change."""
        if left is None or right is None:
            return None
        if op in ('*', '/'):
            made = self.combine(op, left.kind, right.kind)
            if made is None:
                return None
            kind, direct = made
            if left.unit is None or right.unit is None:
                return Desc(kind, None, 'double')
            if direct:
                return Desc(kind, self._combined_unit(op, left, right), 'double')
            return Desc(kind, self.kinds[kind].base_unit(), 'double')
        point = self.kinds.get(left.kind) if left.kind else None
        if point is not None and point.change is not None:
            right = self._pick(right, point.change)
            if right is not None and right.kind == point.change:
                return Desc(point.name, left.unit, left.base)              # a point and a change - a point
            if right is not None and right.kind == point.name and op == '-':
                return Desc(point.change, left.unit, left.base)            # two points - their change
        change = self.kinds.get(left.kind) if left.kind else None
        if change is not None and change.change_of is not None and op == '+':
            right = self._pick(right, change.change_of)
            if right is not None and right.kind == change.change_of:
                return Desc(right.kind, right.unit, right.base)            # a change and a point - a point
        return None

    def _combined_unit(self, op: str, left: Desc, right: Desc) -> str:
        if op == '/':
            return f"{left.unit}/{right.unit}"
        return f"{left.unit}2"

    def lower_combined(self, node, left: Desc, right: Desc):
        """`d / t`, `w * l`, `today - yesterday`, `today + rise` - None when the operands make no other kind."""
        op, where = node.operator, node.location
        if op in ('*', '/'):
            if left.kind is None or right.kind is None:
                return None
            made = self.combine(op, left.kind, right.kind)
            if made is None:
                return None
            kind, direct = made
            if left.base != 'double' or right.base != 'double':
                self.errors.append(SemanticError(f"Units.{left.kind} {op} Units.{right.kind} - combined units take "
                                                 f"double values (D.369)", where))
                return LiteralExpr(location=where, value=0.0, type_hint='double')     # said - checking goes on
            if direct and left.unit is not None and right.unit is not None:
                if op == '/':
                    right_number = self.number(node.right, right)
                else:
                    right_number = self.as_fixed(node.right, right, left.unit, where)   # m * cm - in m first
                return BinaryExpr(location=where, left=self.number(node.left, left), operator=op, right=right_number)
            first, second = self.kinds[left.kind].base_unit(), self.kinds[right.kind].base_unit()
            base = self.kinds[kind].base_unit()
            if first is None or second is None or base is None:
                missing = [k for k, u in ((left.kind, first), (right.kind, second), (kind, base)) if u is None]
                missing.sort(key=lambda k: self.kinds[k].formula is not None)   # the root: Time, not Speed
                roots = [p for k in missing if self.kinds[k].formula for p in self.kinds[k].formula[1:]
                         if self.kinds[p].base_unit() is None]
                missing = roots + missing
                self.errors.append(SemanticError(
                    f"Units.{left.kind} {op} Units.{right.kind} - Units.{missing[0]} has no unit of factor 1.0 (its "
                    f"base unit, as m or s) to work in; declare one (D.369)", where))
                return LiteralExpr(location=where, value=0.0, type_hint='double')
            value = BinaryExpr(location=where, left=self.as_fixed(node.left, left, first, where), operator=op,
                               right=self.as_fixed(node.right, right, second, where))
            if left.unit is not None and right.unit is not None:
                return value
            self.needed.add((kind, 'double'))
            return self.call(self.helper(kind, 'double', 'Of'), [value, self.unit_number(kind, base, where)], where)
        # + and - : a point and its change (72.11h, D.370)
        if left.kind is None and right.kind is not None:
            other = self.kinds[right.kind]
            left = self._pick(left, other.change or other.change_of) or self.settle(left, right.kind, where)
            if left is None:
                return node
        point = self.kinds.get(left.kind) if left.kind else None
        if point is None or (point.change is None and point.change_of is None):
            return None
        if point.change_of is not None:                       # a change first
            right = self._pick(right, point.change_of) or right
            if right.kind == point.change_of:
                if op == '-':
                    self.errors.append(SemanticError(
                        f"A Units.{left.kind} minus a Units.{right.kind} - a change minus a point means nothing; write "
                        f"the point first (D.370)", where))
                    return node
                swapped = BinaryExpr(location=where, left=node.right, operator='+', right=node.left)
                return self.lower_combined(swapped, right, left)
            return None
        right = self._pick(right, point.change) or right
        if right.kind is None:
            right = self.settle(right, point.change, where)
            if right is None:
                return node
        if right.kind == point.name and op == '+':
            self.errors.append(SemanticError(
                f"Two Units.{point.name} values added - a point plus a point means nothing (20 degC + 20 degC isn't "
                f"40 degC); add a Units.{point.change} (D.370)", where))
            return node
        if right.kind not in (point.name, point.change):
            return None
        if left.base != 'double' or right.base != 'double':
            self.errors.append(SemanticError(f"Units.{point.name} takes double values (an offset loses a part)", where))
            return node
        result = point.change if right.kind == point.name else point.name
        if left.unit is not None:
            return BinaryExpr(location=where, left=self.number(node.left, left), operator=op,
                              right=self.as_fixed(node.right, right, left.unit, where))
        self.needed.update({(point.name, 'double'), (right.kind, 'double'), (result, 'double')})
        lowered = self.lower(node.left)
        unit = MemberExpr(location=where, object=lowered, member='unit')
        other = self.call(self.helper(right.kind, 'double', 'In'), [self.as_any(node.right, right, where), unit], where)
        value = BinaryExpr(location=where, left=MemberExpr(location=where, object=lowered, member='value'),
                           operator=op, right=other)
        return self.call(self.helper(result, 'double', 'Of'), [value, unit], where)

    def class_of(self, node) -> Optional[str]:
        """The class or struct an expression is - a variable, parameter or `this` with its type written, or an
        element of a List or array of them."""
        if isinstance(node, IndexExpr):
            t = self.type_of_name(node.array)
            element = getattr(t, 'element_type', None)
            return element.name if isinstance(element, StructType) else None
        if isinstance(node, IdentifierExpr):
            if node.name == 'this':
                return self.this_class
            t = self.scope.get(node.name) or self.module_vars.get(node.name)
            if t is None and self.this_class is not None:
                t = self.fields.get(self.this_class, {}).get(node.name)
            if isinstance(t, StructType):
                return t.name
        return None

    def type_of_name(self, node):
        if not isinstance(node, IdentifierExpr):
            return None
        t = self.scope.get(node.name) or self.module_vars.get(node.name)
        if t is None and self.this_class is not None:
            t = self.fields.get(self.this_class, {}).get(node.name)
        return t

    def function_of(self, callee) -> Optional[FunctionDecl]:
        if isinstance(callee, IdentifierExpr):
            return self.functions.get(callee.name) or (
                self.functions.get(f"{self.this_class}.{callee.name}") if self.this_class else None)
        if isinstance(callee, MemberExpr):
            owner = self.class_of(callee.object)
            if owner is not None:
                return self.functions.get(f"{owner}.{callee.member}")
        return None

    # ---- lowering -----------------------------------------------------------------------------------------------

    def settle(self, d: Desc, kind: Optional[str], where) -> Optional[Desc]:
        """A written value's kind decided by where it goes (D.353)."""
        if d.kind is not None:
            return d
        if kind is not None and kind in d.candidates:
            return Desc(kind, d.unit, d.base, literal=True)
        if not d.candidates:
            known = ', '.join(f"Units.{k}" for k in self.kinds)
            self.errors.append(SemanticError(f"'{d.unit}' is not a unit of any kind ({known}) - a library may add it "
                                             f"(D.356)", where))
        else:
            self.errors.append(SemanticError(
                f"'{d.unit}' is a unit of {' and '.join('Units.' + k for k in d.candidates)} - write the kind: "
                f"<{d.candidates[0]}.{d.unit}> (D.353)", where))
        return None

    def number(self, node, d: Desc):
        """A value as a plain number in its own unit (a fixed unit or a written value)."""
        if isinstance(node, UnitLiteralExpr):
            literal = node.value
            if d.base == 'double' and isinstance(literal, LiteralExpr) and literal.type_hint in ('int', 'float'):
                literal = LiteralExpr(location=literal.location, value=float(literal.value), type_hint='double')
            return literal
        return self.lower(node)

    def scale(self, expr, d: Desc, to_unit: str, where):
        """A plain number in unit d.unit, as a number in to_unit - a factor worked out while compiling."""
        if d.unit == to_unit:
            return expr
        kind = self.kinds[d.kind]
        if d.base == 'double' and (kind.offset(d.unit) or kind.offset(to_unit)):     # a point: degC -> degF
            fa, fb = kind.units[d.unit], kind.units[to_unit]
            shift = (kind.offset(d.unit) - kind.offset(to_unit)) / fb
            value = _number(expr)
            if value is not None:
                folded = round(value * fa / fb + shift, 10) + 0.0     # 32 degF is 0 degC, not 7e-15
                return LiteralExpr(location=where, value=folded, type_hint='double')
            scaled = BinaryExpr(location=where, left=expr, operator='*',
                                right=LiteralExpr(location=where, value=fa / fb, type_hint='double'))
            return BinaryExpr(location=where, left=scaled, operator='+',
                              right=LiteralExpr(location=where, value=shift, type_hint='double'))
        if d.base == 'double':
            ratio = kind.units[d.unit] / kind.units[to_unit]
            value = _number(expr)
            if value is not None:
                return LiteralExpr(location=where, value=value * ratio, type_hint='double')
            return BinaryExpr(location=where, left=expr, operator='*',
                              right=LiteralExpr(location=where, value=ratio, type_hint='double'))
        scales = kind.scales()
        if scales is None:
            self.errors.append(SemanticError(f"Units.{d.kind} has units that aren't whole multiples of each other - "
                                             f"an int value can't be converted; use double", where))
            return expr
        a, b = scales[kind.index(d.unit)], scales[kind.index(to_unit)]
        value = _number(expr)
        if value is not None:
            if (value * a) % b != 0:
                self.errors.append(SemanticError(
                    f"{int(value)} {d.unit} is not a whole number of {to_unit} - an int never loses a part; use a "
                    f"double (D.350)", where))
                return expr
            return LiteralExpr(location=where, value=int(value * a // b), type_hint='int')
        self.exact_needed = True
        return CallExpr(location=where, callee=IdentifierExpr(location=where, name='unitsExact'),
                        arguments=[expr, LiteralExpr(location=where, value=a, type_hint='int'),
                                   LiteralExpr(location=where, value=b, type_hint='int'),
                                   LiteralExpr(location=where, value=f" {d.unit} in {to_unit}", type_hint='string')])

    def call(self, name, args, where):
        return CallExpr(location=where, callee=IdentifierExpr(location=where, name=name), arguments=args)

    def unit_number(self, kind: str, unit: str, where):
        return LiteralExpr(location=where, value=self.kinds[kind].index(unit), type_hint='int')

    def as_fixed(self, node, d: Desc, unit: str, where):
        """Any unit value as a plain number in `unit` (D.350 - the right side in the left's unit)."""
        if d.unit is not None:
            return self.scale(self.number(node, d), d, unit, where)
        self.needed.add((d.kind, d.base))
        return self.call(self.helper(d.kind, d.base, 'In'), [self.lower(node), self.unit_number(d.kind, unit, where)],
                         where)

    def as_any(self, node, d: Desc, where):
        """Any unit value as the kind's struct."""
        self.needed.add((d.kind, d.base))
        if d.unit is None:
            return self.lower(node)
        return self.call(self.helper(d.kind, d.base, 'Of'),
                         [self.number(node, d), self.unit_number(d.kind, d.unit, where)], where)

    def into(self, node, target: Optional[Desc], where, what: str):
        """A value going into a place of type `target` (a declaration, an assignment, an argument, a return)."""
        d = self.desc(node)
        if target is None:
            if d is not None:
                self.errors.append(SemanticError(
                    f"A value with a unit going into {what} with none - declare it with its unit "
                    f"(double<Units.{d.kind or d.candidates[0] if (d.kind or d.candidates) else 'Distance'}>) or take "
                    f"its number with .value (D.355)", where))
            return self.lower(node)
        if target.kind not in self.kinds:
            return self.lower(node)
        if d is None:
            if _number(node) is not None:
                self.errors.append(SemanticError(
                    f"A number without its unit going into {what} of Units.{target.kind} - write its unit: "
                    f"{node.value}<{target.unit or list(self.kinds[target.kind].units)[0]}> (D.349)", where))
            return self.lower(node)
        d = self.settle(d, target.kind, where)
        if d is None:
            return self.lower(node)
        if d.kind != target.kind:
            self.errors.append(SemanticError(
                f"A Units.{d.kind} value going into {what} of Units.{target.kind} - another kind is never converted "
                f"(D.355)", where))
            return self.lower(node)
        if d.unit is not None and d.unit not in self.kinds[d.kind].units:
            self.errors.append(SemanticError(self._unknown(d.unit, d.kind), where))
            return self.lower(node)
        if d.base != target.base:
            self.errors.append(SemanticError(
                f"A {d.base} value going into {what} of {target.base}<Units.{target.kind}> - write it as a "
                f"{target.base}", where))
            return self.lower(node)
        if target.unit is None:
            return self.as_any(node, d, where)
        if d.unit == target.unit:
            return self.number(node, d)
        if self.convert != 'auto':
            shown = d.unit if d.unit is not None else 'a unit known only while running'
            self.errors.append(SemanticError(
                f"A value in {shown} going into {what} of Units.{target.kind}<{target.unit}> - convert it by hand: "
                f".to({target.unit}) ([units] convert = \"error\", D.355)", where))
            return self.lower(node)
        return self.as_fixed(node, d, target.unit, where)

    def text(self, node, d: Desc, where):
        """A unit value as text - `12.5 m`."""
        if d.unit is None:
            self.needed.add((d.kind, d.base))
            return self.call(self.helper(d.kind, d.base, 'Text'), [self.lower(node)], where)
        return BinaryExpr(location=where, left=self.call('toString', [self.number(node, d)], where), operator='+',
                          right=LiteralExpr(location=where, value=f" {d.unit}", type_hint='string'))

    def lower(self, node):
        """An expression with its unit values lowered."""
        if isinstance(node, list):
            return [self.lower(item) for item in node]
        if isinstance(node, UnitLiteralExpr):
            d = self.settle(self.desc(node), None, node.location)
            if d is None:
                return node.value
            if node.unit not in self.kinds[d.kind].units:
                self.errors.append(SemanticError(self._unknown(node.unit, d.kind), node.location))
            return self.number(node, d)
        if isinstance(node, MemberExpr) and node.member in ('value', 'unit'):
            d = self.desc(node.object)
            if d is not None and d.kind is not None:
                if node.member == 'value':
                    if d.unit is not None:
                        return self.number(node.object, d)
                    return MemberExpr(location=node.location, object=self.lower(node.object), member='value')
                if d.unit is not None:
                    return LiteralExpr(location=node.location, value=d.unit, type_hint='string')
                self.needed.add((d.kind, d.base))
                return self.call(f"units{d.kind}Name",
                                 [MemberExpr(location=node.location, object=self.lower(node.object), member='unit')],
                                 node.location)
        if isinstance(node, CallExpr):
            return self.lower_call(node)
        if isinstance(node, BinaryExpr):
            return self.lower_binary(node)
        if isinstance(node, InterpolatedStringExpr):
            for part in node.segments:
                if isinstance(part, StringExprPart):
                    d = self.desc(part.expression)
                    if d is not None and d.kind is None:
                        d = self.settle(d, None, node.location)
                    part.expression = self.text(part.expression, d, node.location) if d is not None \
                        else self.lower(part.expression)
            return node
        if isinstance(node, StringExprPart):
            node.expression = self.lower(node.expression)
            return node
        if not is_dataclass(node) or isinstance(node, type) or node.__dataclass_params__.frozen:
            return node
        if isinstance(node, FunctionDecl):              # a lambda - its own body
            self.lower_body(node)
            return node
        for f in dataclass_fields(node):
            if f.name not in _SKIP:
                value = getattr(node, f.name)
                lowered = self.lower(value)
                if lowered is not value:
                    setattr(node, f.name, lowered)
        return node

    def lower_call(self, node):
        callee = node.callee
        if isinstance(callee, MemberExpr) and callee.member == 'to':
            d = self.desc(callee.object)
            if d is not None:
                if len(node.arguments) != 1 or not _unit_arg(node.arguments[0]):
                    self.errors.append(SemanticError("to(...) takes the unit - a.to(km), v.to(km/h) (D.355)",
                                                     node.location))
                    return node
                d = self.settle(d, None, node.location)
                if d is None:
                    return node
                unit = _unit_arg(node.arguments[0])
                if unit not in self.kinds[d.kind].units:
                    self.errors.append(SemanticError(self._unknown(unit, d.kind), node.location))
                    return node
                return self.as_fixed(callee.object, d, unit, node.location)
        if isinstance(callee, IdentifierExpr) and callee.name in ('print', 'println') and node.arguments:
            first = node.arguments[0]
            d = self.desc(first)
            if d is not None:
                d = self.settle(d, None, node.location)
                if d is not None:
                    node.arguments = [self.text(first, d, node.location)] + self.lower(node.arguments[1:])
                    return node
        function = self.function_of(callee)
        if function is not None:
            params = [p for p in function.parameters if p.name != 'this']
            lowered = []
            for i, arg in enumerate(node.arguments):
                target = self.desc_of_type(getattr(params[i], 'param_type', None)) if i < len(params) else None
                if target is None and self.desc(arg) is None:
                    lowered.append(self.lower(arg))
                else:
                    lowered.append(self.into(arg, target, getattr(arg, 'location', node.location),
                                             f"parameter '{params[i].name}'" if i < len(params) else "an argument"))
            node.arguments = lowered
            node.callee = self.lower(callee)
            return node
        node.callee = self.lower(callee)
        node.arguments = self.lower(node.arguments)
        return node

    def lower_binary(self, node):
        left, right = self.desc(node.left), self.desc(node.right)
        if left is None and right is None:
            node.left, node.right = self.lower(node.left), self.lower(node.right)
            return node
        op, where = node.operator, node.location
        if left is not None and right is not None:
            made = self.lower_combined(node, left, right)
            if made is not None:
                return made
        if op in ('*', '/'):
            if left is not None and right is not None:
                self.errors.append(SemanticError(
                    f"Units.{left.kind or '?'} {op} Units.{right.kind or '?'} - no kind of unit is made of them; the "
                    f"combined kinds: {self._combined_list()} (D.369)", where))
                return node
            if left is None and op == '/':
                self.errors.append(SemanticError("A number divided by a unit value - no kind of unit is a number "
                                                 "over one (D.369); use .value", where))
                return node
            d, value, number = (left, node.left, node.right) if left is not None else (right, node.right, node.left)
            d = self.settle(d, None, where)
            if d is None:
                return node
            if d.unit is not None:
                plain = self.number(value, d)
                node.left, node.right = (plain, self.lower(number)) if left is not None else (self.lower(number), plain)
                return node
            self.needed.add((d.kind, d.base))
            return self.call(self.helper(d.kind, d.base, 'Times' if op == '*' else 'Divide'),
                             [self.lower(value), self.lower(number)], where)
        if left is None or right is None:
            self.errors.append(SemanticError(
                f"A number and a unit value with '{op}' - give the number its unit (2.0<m>) or use .value (D.349)",
                where))
            return node
        if left.kind is None and right.kind is not None:
            left = self.settle(left, right.kind, where)
        if right.kind is None and left is not None and left.kind is not None:
            right = self.settle(right, left.kind, where)
        if left is None or right is None:
            return node
        if left.kind is None:
            left = self.settle(left, None, where)
            right = left and self.settle(right, left.kind, where)
            if left is None or right is None:
                return node
        if left.kind != right.kind:
            self.errors.append(SemanticError(
                f"Units.{left.kind} {op} Units.{right.kind} - another kind is never converted (D.355)", where))
            return node
        if left.base != right.base:
            self.errors.append(SemanticError(f"An int and a double unit value with '{op}' - write both alike", where))
            return node
        if left.unit is not None:                                  # the left's unit - the right converted (D.350)
            return BinaryExpr(location=where, left=self.number(node.left, left), operator=op,
                              right=self.as_fixed(node.right, right, left.unit, where))
        self.needed.add((left.kind, left.base))
        lowered_left = self.lower(node.left)
        if op in ('+', '-'):
            return self.call(self.helper(left.kind, left.base, 'Add' if op == '+' else 'Sub'),
                             [lowered_left, self.as_any(node.right, right, where)], where)
        same_unit = self.call(self.helper(left.kind, left.base, 'In'),
                              [self.as_any(node.right, right, where),
                               MemberExpr(location=where, object=self.lower(node.left), member='unit')], where)
        return BinaryExpr(location=where, left=MemberExpr(location=where, object=lowered_left, member='value'),
                          operator=op, right=same_unit)

    def _combined_list(self) -> str:
        made = [f"Units.{k.name} = {k.formula[1]} {k.formula[0]} {k.formula[2]}" for k in self.kinds.values()
                if k.formula]
        return ', '.join(made) or 'none'

    def lower_statement(self, node):
        if isinstance(node, VarDeclStmt):
            target = self.desc_of_type(node.var_type)
            if node.initializer is not None:
                if node.var_type is None and self.desc(node.initializer) is not None:
                    self.errors.append(SemanticError(
                        f"'{node.name}' holds a value with a unit - declare its type with the unit "
                        f"(double<Units.Distance> {node.name}) (D.355)", node.location))
                node.initializer = self.into(node.initializer, target, node.location, f"'{node.name}'") \
                    if (target is not None or self.desc(node.initializer) is not None) and node.var_type is not None \
                    else self.lower(node.initializer)
            self.scope[node.name] = node.var_type
            node.var_type = self.plain_type(node.var_type)
            if node.setup is not None:
                self.lower_block(node.setup)
            return node
        if isinstance(node, AssignmentStmt):
            target = self.desc(node.target)
            if target is not None or self.desc(node.value) is not None:
                node.value = self.into(node.value, target, node.location, self.place_name(node.target))
            else:
                node.value = self.lower(node.value)
            node.target = self.lower(node.target)
            return node
        if isinstance(node, ReturnStmt) and node.value is not None:
            if self.result_type is not None or self.desc(node.value) is not None:
                node.value = self.into(node.value, self.result_type, node.location, "the function's result")
            else:
                node.value = self.lower(node.value)
            return node
        return None

    def place_name(self, target) -> str:
        if isinstance(target, IdentifierExpr):
            return f"'{target.name}'"
        if isinstance(target, MemberExpr):
            return f"'{target.member}'"
        return "a place"

    def lower_block(self, node):
        """Statements anywhere in a function body."""
        if isinstance(node, list):
            for item in node:
                self.lower_block(item)
            return
        if not is_dataclass(node) or isinstance(node, type) or node.__dataclass_params__.frozen:
            return
        if self.lower_statement(node) is not None:
            return
        if isinstance(getattr(node, 'variable', None), str):          # for r in routes - r a Route
            element = getattr(self.type_of_name(getattr(node, 'iterable', None)), 'element_type', None)
            if element is not None:
                self.scope[node.variable] = element
        if isinstance(node, FunctionDecl):
            self.lower_body(node)
            return
        for f in dataclass_fields(node):
            if f.name in _SKIP:
                continue
            value = getattr(node, f.name)
            if isinstance(value, list):
                for i, item in enumerate(value):
                    if self.is_statement(item):
                        self.lower_block(item)
                    else:
                        value[i] = self.lower(item)
            elif self.is_statement(value):
                self.lower_block(value)
            elif value is not None and is_dataclass(value):
                lowered = self.lower(value)
                if lowered is not value:
                    setattr(node, f.name, lowered)

    @staticmethod
    def is_statement(node) -> bool:
        name = type(node).__name__
        return is_dataclass(node) and (name.endswith('Stmt') or name.endswith('Block'))

    def lower_body(self, function: FunctionDecl):
        saved = (dict(self.scope), self.result_type)
        for p in function.parameters:
            self.scope[p.name] = p.param_type
        self.result_type = self.desc_of_type(function.return_type)
        if function.body is not None:
            self.lower_block(function.body)
        self.scope, self.result_type = saved

    def lower_signature(self, function: FunctionDecl):
        for p in function.parameters:
            p.param_type = self.plain_type(p.param_type)
        function.return_type = self.plain_type(function.return_type)

    def run(self) -> None:
        decls = self.program.declarations
        for d in decls:
            if isinstance(d, FunctionDecl):
                self.functions[d.name] = d
            elif isinstance(d, StructDecl):
                self.fields[d.name] = {f.name: f.field_type for f in d.fields}
                for m in d.methods + d.static_methods:
                    self.functions[m.name if '.' in m.name else f"{d.name}.{m.name}"] = m
            elif isinstance(d, VarDeclStmt):
                self.module_vars[d.name] = d.var_type
        for d in decls:
            if isinstance(d, FunctionDecl):
                self.this_class = None
                self.lower_body(d)
            elif isinstance(d, StructDecl):
                self.this_class = d.name
                for f in d.fields:
                    if f.default_value is not None:
                        f.default_value = self.into(f.default_value, self.desc_of_type(f.field_type), f.location,
                                                    f"field '{f.name}'")
                for m in d.methods + d.static_methods:
                    self.lower_body(m)
                self.this_class = None
            elif isinstance(d, VarDeclStmt):
                self.lower_statement(d)
        signatures = {id(m) for m in self.functions.values()}
        for m in self.functions.values():
            self.lower_signature(m)
        for d in decls:
            if isinstance(d, FunctionDecl) and id(d) not in signatures:
                self.lower_signature(d)
            if isinstance(d, StructDecl):
                for f in d.fields:
                    f.field_type = self.plain_type(f.field_type)
        self.add_helpers()

    # ---- the helpers, written in Fusion ---------------------------------------------------------------------------

    def add_helpers(self) -> None:
        from src.lexer.lexer import Lexer
        from src.parser.parser import Parser
        parts = []
        if self.exact_needed or any(base == 'int' for _, base in self.needed):
            parts.append(EXACT)
        for kind_name in sorted({k for k, _ in self.needed}):
            kind = self.kinds[kind_name]
            names = list(kind.units)
            lines = [f"string function units{kind_name}Name(int u)"]
            lines += [f"    if u == {i}\n        return \"{n}\"" for i, n in enumerate(names)]
            lines.append("    return \"?\"")
            parts.append('\n'.join(lines))
            lines = [f"double function units{kind_name}Factor(int u)"]
            lines += [f"    if u == {i}\n        return {repr(float(kind.units[n]))}" for i, n in enumerate(names)]
            lines.append("    return 1.0")
            parts.append('\n'.join(lines))
            lines = [f"double function units{kind_name}Offset(int u)"]          # a point's offset (72.11h)
            lines += [f"    if u == {i}\n        return {repr(float(kind.offset(n)))}" for i, n in enumerate(names)
                      if kind.offset(n)]
            lines.append("    return 0.0")
            parts.append('\n'.join(lines))
            scales = kind.scales()
            if scales is not None:
                lines = [f"int function units{kind_name}Scale(int u)"]
                lines += [f"    if u == {i}\n        return {s}" for i, s in enumerate(scales)]
                lines.append("    return 1")
                parts.append('\n'.join(lines))
        for kind_name, base in sorted(self.needed):
            parts.append(HELPERS_INT if base == 'int' else HELPERS_DOUBLE)
            parts[-1] = parts[-1].replace('KIND', kind_name).replace('STRUCT', self.struct_name(kind_name, base)) \
                .replace('PRE', f"units{kind_name}{base.capitalize()}")
        if not parts:
            return
        source = '\n\n'.join(parts) + '\n'
        added = Parser(Lexer(source, 'Units').tokenize()).parse_program().declarations
        for decl in added:
            decl.from_stdlib = True
            decl.added_by_compiler = True
        self.program.declarations[:0] = added


EXACT = '''int function unitsExact(int n, int from, int to, string what)
    if (n * from) % to != 0
        throw Error("{n}" + what + " is not a whole number - an int never loses a part; use a double (D.350)")
    return n * from / to'''

HELPERS_DOUBLE = '''struct STRUCT
    double value
    int unit

STRUCT function PREOf(double v, int u)
    return STRUCT(v, u)

double function PREIn(STRUCT q, int u)
    if q.unit == u
        return q.value
    return (q.value * unitsKINDFactor(q.unit) + unitsKINDOffset(q.unit) - unitsKINDOffset(u)) / unitsKINDFactor(u)

STRUCT function PREAdd(STRUCT a, STRUCT b)
    return STRUCT(a.value + PREIn(b, a.unit), a.unit)

STRUCT function PRESub(STRUCT a, STRUCT b)
    return STRUCT(a.value - PREIn(b, a.unit), a.unit)

STRUCT function PRETimes(STRUCT q, double k)
    return STRUCT(q.value * k, q.unit)

STRUCT function PREDivide(STRUCT q, double k)
    return STRUCT(q.value / k, q.unit)

string function PREText(STRUCT q)
    return toString(q.value) + " " + unitsKINDName(q.unit)'''

HELPERS_INT = '''struct STRUCT
    int value
    int unit

STRUCT function PREOf(int v, int u)
    return STRUCT(v, u)

int function PREIn(STRUCT q, int u)
    if q.unit == u
        return q.value
    return unitsExact(q.value, unitsKINDScale(q.unit), unitsKINDScale(u), " " + unitsKINDName(q.unit) + " in " + unitsKINDName(u))

STRUCT function PREAdd(STRUCT a, STRUCT b)
    return STRUCT(a.value + PREIn(b, a.unit), a.unit)

STRUCT function PRESub(STRUCT a, STRUCT b)
    return STRUCT(a.value - PREIn(b, a.unit), a.unit)

STRUCT function PRETimes(STRUCT q, int k)
    return STRUCT(q.value * k, q.unit)

STRUCT function PREDivide(STRUCT q, int k)
    return STRUCT(unitsExact(q.value, 1, k, " divided by " + toString(k)), q.unit)

string function PREText(STRUCT q)
    return toString(q.value) + " " + unitsKINDName(q.unit)'''


def expand_units(program, convert: str = 'error'):
    """(errors, warnings) - every unit type and value lowered to plain Fusion (72.11)."""
    errors: List[SemanticError] = []
    warnings: List[SemanticError] = []
    if not _uses_units(program):
        return errors, warnings
    kinds = load_kinds(program, errors, warnings)
    Lowering(program, kinds, convert, errors, warnings).run()
    return errors, warnings
