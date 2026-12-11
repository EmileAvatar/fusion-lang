"""Properties (Task 68.1, CLS.011, D.273, D.274) - the type rules, a mixin of the type checker, and the
lowering after it.

The parser gave each property its methods (`get_Name`, `set_Name`; src/parser/properties.py). Here a
use is checked and marked with the call it stands for:

    ship.Name               ship.get_Name()
    ship.Name = "x"         ship.set_Name("x")             (a `+=` is `ship.Name = ship.Name + 1` already)
    inv.Items[0]            inv.get_Items(0)
    inv.Items[0] = "x"      inv.set_Items(0, "x")

Who may: `get` / `set` each public unless written `private set` / `protected set` / `internal set`; with
no `set` it is read only - an auto one (`{ get; }`) is set in its class's constructor (its hidden field).
`lower_properties` then puts each call in its use's place, so every later pass sees plain calls.
"""
from dataclasses import fields as dataclass_fields, is_dataclass

from src.parser.ast_nodes import (AssignmentStmt, CallExpr, ExpressionStmt, IdentifierExpr, IndexExpr,
                                  MemberExpr, PrimitiveType)
from .errors import SemanticError

_SKIP = ('location', 'inferred_type', 'scope', 'declaration', 'callee_declaration')   # resolved_arguments too


class PropertyRulesMixin:
    """The type checker's part for properties."""

    def property_of(self, struct, key):
        """(PropertyInfo, the class or interface declaring it) - through parents and interfaces - or (None, None).
        key: `Name`, or `Items[]` for an indexed one."""
        todo, seen = [struct], set()
        while todo:
            decl = todo.pop(0)
            if decl is None or decl.name in seen:
                continue
            seen.add(decl.name)
            info = getattr(decl, 'properties', {}).get(key)
            if info is not None:
                return info, decl
            parent = getattr(decl, 'class_parent', None)
            if parent:
                todo.append(self.struct_named(parent))
            for name in getattr(decl, 'interfaces', None) or ():
                if isinstance(name, str):
                    todo.append(self.struct_named(name))
        return None, None

    def _properties_on(self, member_expr):
        """The plain and the indexed property a `x.Name` may name, each (info, owner) or None - x checked once.
        None for both when Name is no property's name."""
        if not isinstance(member_expr, MemberExpr) or member_expr.member not in getattr(self, 'property_names', ()):
            return None, None
        object_type = self._typed_once(member_expr.object)
        struct = self.struct_declaration(object_type)
        if struct is None:
            return None, None
        plain = self.property_of(struct, member_expr.member)
        indexed = self.property_of(struct, member_expr.member + '[]')
        plain, indexed = (plain if plain[0] else None), (indexed if indexed[0] else None)
        if plain or indexed:
            member_expr.object.inferred_type = object_type
        return plain, indexed

    def _accessor_allowed(self, info, owner, kind: str, location) -> bool:
        own = info.get_level if kind == 'get' else info.set_level
        level = own or getattr(info, 'level', 'public')
        written = f"{level} {kind}" if own else level
        verb = 'read' if kind == 'get' else 'set'
        here = getattr(self, 'current_class', None)
        if level == 'private' and here != owner.name:
            self.errors.append(SemanticError(
                f"Property '{info.name}' of class '{owner.name}' can be {verb} only inside {owner.name} "
                f"({written})", location))
            return False
        if level == 'protected':
            decl = self.struct_named(here) if here else None
            if here != owner.name and owner.name not in getattr(decl, 'ancestors', ()):
                self.errors.append(SemanticError(
                    f"Property '{info.name}' of class '{owner.name}' can be {verb} only in {owner.name} and "
                    f"the classes that inherit it ({written})", location))
                return False
        if level == 'internal' and not self.same_place(owner):
            self.errors.append(SemanticError(
                self.internal_text(f"The {kind} of property '{info.name}' of class '{owner.name}'", owner), location))
            return False
        return True

    def _accessor_call(self, member_expr, method: str, arguments):
        call = CallExpr(location=member_expr.location, arguments=arguments,
                        callee=MemberExpr(location=member_expr.location, object=member_expr.object, member=method))
        self.checked_receivers[id(member_expr.object)] = member_expr.object.inferred_type
        return call

    def _indexes(self, node: IndexExpr, info, owner):
        """The index values of `grid.Cell[5, 3]` - as many as the property takes, or None (an error)."""
        indexes = [node.index] + list(getattr(node, 'more_indexes', None) or [])
        if len(indexes) != info.index_count:
            self.errors.append(SemanticError(
                f"Property '{info.name}' of class '{owner.name}' takes {info.index_count} "
                f"ind{'ex' if info.index_count == 1 else 'exes'} - found {len(indexes)}", node.location))
            return None
        return indexes

    def several_indexes_error(self, node: IndexExpr) -> None:
        if getattr(node, 'more_indexes', None):
            self.errors.append(SemanticError(
                "Several indexes in one [ ] are for an indexed property (grid.Cell[5, 3]) - an array's: "
                "a[i][j]", node.location))

    def property_read(self, node: MemberExpr):
        """`ship.Name` - its get; None when Name isn't a property."""
        plain, indexed = self._properties_on(node)
        if plain is None:
            if indexed is None:
                return None
            info, owner = indexed
            self.errors.append(SemanticError(
                f"Property '{info.name}' of class '{owner.name}' takes an index - {info.name}[i]", node.location))
            return PrimitiveType(location=node.location, name='void')
        info, owner = plain
        self._accessor_allowed(info, owner, 'get', node.location)
        node.property_call = self._accessor_call(node, info.getter, [])
        return self.visit(node.property_call)

    def property_index_read(self, node: IndexExpr):
        """`inv.Items[0]` - its get with the index; None when Items has no indexed property
        (a plain one giving a List is read, then indexed, as any value)."""
        plain, indexed = self._properties_on(node.array)
        if indexed is None:
            return None
        info, owner = indexed
        self._accessor_allowed(info, owner, 'get', node.location)
        indexes = self._indexes(node, info, owner)
        if indexes is None:
            return PrimitiveType(location=node.location, name='void')
        node.property_call = self._accessor_call(node.array, info.getter, indexes)
        return self.visit(node.property_call)

    def property_write(self, node: AssignmentStmt) -> bool:
        """`ship.Name = x` / `inv.Items[0] = x` - its set; False when the target isn't a property."""
        target, index = node.target, []
        if isinstance(target, IndexExpr) and isinstance(target.array, MemberExpr):
            plain, indexed = self._properties_on(target.array)
            if indexed is None:
                return False                          # a plain property's List: get, then its element set
            (info, owner), member = indexed, target.array
            index = self._indexes(target, info, owner)
            if index is None:
                return True
        elif isinstance(target, MemberExpr):
            plain, indexed = self._properties_on(target)
            if plain is None:
                if indexed is None:
                    return False
                info, owner = indexed
                self.errors.append(SemanticError(
                    f"Property '{info.name}' of class '{owner.name}' takes an index - {info.name}[i] = ...",
                    node.location))
                return True
            (info, owner), member = plain, target
        else:
            return False
        if info.setter is None:
            in_constructor = getattr(self, 'current_constructor_of', None) == owner.name
            on_this = isinstance(member.object, IdentifierExpr) and member.object.name == 'this'
            if info.backing and in_constructor and on_this:
                member.member = info.backing          # { get; } - set once, in the constructor
                return False
            self.errors.append(SemanticError(
                f"Property '{info.name}' of class '{owner.name}' has no set - it is read only"
                + (" (set in its constructor)" if info.backing else ""), node.location))
            return True
        if not self._accessor_allowed(info, owner, 'set', node.location):
            return True
        call = self._accessor_call(member, info.setter, index + [node.value])
        self.visit(call)
        node.property_call = ExpressionStmt(location=node.location, expression=call)
        return True


class EventRulesMixin:
    """The type checker's part for events (68.4, D.277): `ok.clicked += h`, `-= h`, `clicked(this)`."""

    def event_of(self, struct, name):
        """(EventInfo, the class declaring it) - through parents - or (None, None)."""
        seen = set()
        while struct is not None and struct.name not in seen:
            seen.add(struct.name)
            info = getattr(struct, 'events', {}).get(name)
            if info is not None:
                return info, struct
            parent = getattr(struct, 'class_parent', None)
            struct = self.struct_named(parent) if parent else None
        return None, None

    def _event_on(self, member_expr):
        if not isinstance(member_expr, MemberExpr) or member_expr.member not in getattr(self, 'event_names', ()):
            return None, None
        object_type = self._typed_once(member_expr.object)
        struct = self.struct_declaration(object_type)
        info, owner = self.event_of(struct, member_expr.member) if struct is not None else (None, None)
        if info is not None:
            member_expr.object.inferred_type = object_type
        return info, owner

    def _event_allowed(self, info, owner, location) -> bool:
        here = getattr(self, 'current_class', None)
        if info.level == 'private' and here != owner.name:
            self.errors.append(SemanticError(
                f"Event '{info.name}' of class '{owner.name}' is private - only {owner.name} adds its handlers",
                location))
            return False
        if info.level == 'protected':
            decl = self.struct_named(here) if here else None
            if here != owner.name and owner.name not in getattr(decl, 'ancestors', ()):
                self.errors.append(SemanticError(
                    f"Event '{info.name}' of class '{owner.name}' is protected - only {owner.name} and the "
                    f"classes that inherit it add its handlers", location))
                return False
        if info.level == 'internal' and not self.same_place(owner):
            self.errors.append(SemanticError(
                self.internal_text(f"Event '{info.name}' of class '{owner.name}'", owner), location))
            return False
        return True

    def event_read(self, node: MemberExpr):
        """`ok.clicked` on its own - an error: an event is added to, taken from and fired, never read."""
        info, owner = self._event_on(node)
        if info is None:
            return None
        self.errors.append(SemanticError(
            f"Event '{info.name}' of class '{owner.name}' isn't a value - add a handler with "
            f"{info.name} += f, take it off with -= f; {owner.name} fires it: {info.name}(...)", node.location))
        return PrimitiveType(location=node.location, name='void')

    def event_fire(self, node: CallExpr):
        """`clicked(this)` - inside the class only (D.277); None when the callee isn't an event."""
        info, owner = self._event_on(node.callee)
        if info is None:
            return None
        if getattr(self, 'current_class', None) != owner.name:
            self.errors.append(SemanticError(
                f"Only {owner.name} fires its event '{info.name}' - from outside, add a handler: "
                f"{info.name} += f", node.location))
            return PrimitiveType(location=node.location, name='void')
        node.property_call = self._accessor_call(node.callee, info.firer, node.arguments)
        return self.visit(node.property_call)

    def event_change(self, node: AssignmentStmt) -> bool:
        """`ok.clicked += h` / `-= h`; `= x` an error. False when the target isn't an event."""
        info, owner = self._event_on(node.target)
        if info is None:
            return False
        if node.compound not in ('+=', '-='):
            self.errors.append(SemanticError(
                f"Event '{info.name}' of class '{owner.name}' is changed with += (add a handler) and -= "
                f"(take one off)", node.location))
            return True
        if not self._event_allowed(info, owner, node.location):
            return True
        handler = node.value.right                    # `c += h` arrived as `c = c + h`
        given = self._typed_once(handler)
        if info.event_type is not None and not self.types_compatible(info.event_type, given):
            self.checked_receivers.pop(id(handler), None)
            self.errors.append(SemanticError(
                f"A handler of event '{info.name}' takes {self.type_to_string(info.event_type)} - got "
                f"{self.type_to_string(given)}", handler.location))
            return True
        method = info.adder if node.compound == '+=' else info.remover
        call = self._accessor_call(node.target, method, [handler])
        self.visit(call)
        node.property_call = ExpressionStmt(location=node.location, expression=call)
        return True


def lower_properties(program) -> None:
    """Each checked property use becomes its call (68.1) - before the passes after type checking."""
    def replace(node):
        while getattr(node, 'property_call', None) is not None:
            node = node.property_call
        return node

    seen = set()

    def walk(node):
        if isinstance(node, list):
            for i, item in enumerate(node):
                node[i] = replace(item)
                walk(node[i])
            return
        if not is_dataclass(node) or isinstance(node, type) or id(node) in seen:
            return
        seen.add(id(node))
        for f in dataclass_fields(node):
            if f.name in _SKIP:
                continue
            value = getattr(node, f.name)
            if isinstance(value, list):
                walk(value)
                continue
            new = replace(value)
            if new is not value:
                setattr(node, f.name, new)
            walk(new)
    walk(program)
