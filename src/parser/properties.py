"""Properties (Task 68.1, CLS.011, D.273, D.274) - a mixin of the Parser.

Two forms, the same thing:

    public string Name { get; private set; }          // implicit - written as a field
    property Name: string { get; set; }               // explicit - says plainly it is a property
    property IsReady: bool { get: fuel > 0 }          // computed - `get` only, never stored
    property Fuel: float                              // with bodies - `value` is what `set` is given
        get
            return fuel
        set
            fuel = value
    public string Items[int index] { get { ... } set { ... } }   // indexed - inv.Items[0]
    property Items[int index]: string { ... }

Each property becomes ordinary methods: `get_Name()` and `set_Name(value)` (indexed: the index
parameters first). An auto property (`{ get; set; }`, no bodies) also gets a hidden field `__Name`
that the two read and write, and may take a value: `{ get; set; } = "x"`. `{ get; }` alone is set
only in the constructor. The type checker routes `ship.Name`, `ship.Name = x`, `ship.Name += 1` and
`inv.Items[0]` to the methods (src/semantic/properties.py).
"""
import copy
from dataclasses import dataclass, field
from typing import List, Optional

from src.lexer.token import TokenType
from src.parser.ast_nodes import (
    AssignmentStmt, BlockStmt, FunctionDecl, IdentifierExpr, MemberExpr, ParameterDecl, PrimitiveType,
    ReturnStmt, StructField,
)

LEVELS = {TokenType.PRIVATE: 'private', TokenType.PROTECTED: 'protected', TokenType.INTERNAL: 'internal',
          TokenType.PUBLIC: 'public'}


@dataclass
class PropertyInfo:
    """What the type checker needs about one property: its methods and who may use them."""
    name: str
    owner: str
    getter: Optional[str] = None          # the method's name in the class: get_Name
    setter: Optional[str] = None          # set_Name, or None - read only
    set_level: Optional[str] = None       # private / protected / internal on `set`
    get_level: Optional[str] = None
    backing: Optional[str] = None         # an auto property's hidden field: __Name
    indexed: bool = False
    location: object = None
    index_count: int = 0
    is_static: bool = False               # 68.5 - Ship.Total, its methods static ones
    level: str = 'public'                 # the property's own: public / private / protected / internal

    @property
    def key(self) -> str:
        """Its key in a class's `properties`: `Items`, or `Items[]` for an indexed one."""
        return f'{self.name}[]' if self.indexed else self.name


def property_names(decl) -> set:
    """The names of a class's (or interface's) properties - indexed ones too - and events (68.4): inside the
    class a bare name means `this.Name`."""
    return {info.name for info in getattr(decl, 'properties', {}).values()
            if not info.is_static} | set(getattr(decl, 'events', {}))      # a static one: statics.py (68.5)


@dataclass
class PropertyDecl:
    """A parsed property, before it becomes methods (the class or interface parser takes it)."""
    name: str
    prop_type: object
    location: object
    index_params: List[ParameterDecl] = field(default_factory=list)
    accessors: dict = field(default_factory=dict)      # 'get' / 'set' -> (level, body or None, token)
    default_value: object = None


class PropertyParsing:
    """The Parser's part for properties."""

    def is_explicit_property(self) -> bool:
        return self.check(TokenType.PROPERTY)

    def parse_explicit_property(self) -> PropertyDecl:
        """`property Name: string { get; set; }` / `property Items[int index]: string { ... }`."""
        self.advance()
        name_token = self.consume(TokenType.IDENTIFIER, "Expected the property's name after 'property'")
        index_params = self._property_index() if self.check(TokenType.LBRACKET) else []
        self.consume(TokenType.COLON, f"Expected ':' and the type after property '{name_token.value}' - "
                                      f"property {name_token.value}: string {{ get; set; }}")
        prop_type = self.parse_type()
        return self.parse_property_rest(prop_type, name_token, index_params)

    def property_follows(self) -> bool:
        """After `Type Name`: `{ get` / `{ set` / `{ private set`, an indented `get` / `set`, or `[` (indexed)."""
        if self.check(TokenType.LBRACKET):
            return True
        offset = 0
        if self.check(TokenType.LBRACE):
            offset = 1
        elif self.check(TokenType.NEWLINE) and self.peek(1).type == TokenType.INDENT:
            offset = 2
        else:
            return False
        while self.peek(offset).type == TokenType.NEWLINE:
            offset += 1
        kind = self.peek(offset).type
        if kind in LEVELS:
            kind = self.peek(offset + 1).type
        return kind in (TokenType.GET, TokenType.SET)

    def _property_index(self) -> List[ParameterDecl]:
        self.consume(TokenType.LBRACKET, "Expected '['")
        params = [self.parse_parameter()]
        while self.match(TokenType.COMMA):
            params.append(self.parse_parameter())
        self.consume(TokenType.RBRACKET, "Expected ']' after the index of the property - Items[int index]")
        return params

    def parse_property_rest(self, prop_type, name_token, index_params=None) -> PropertyDecl:
        """The accessors after the name (and, implicit form, `[int index]`); an auto property's value."""
        name = name_token.value
        if index_params is None:
            index_params = self._property_index() if self.check(TokenType.LBRACKET) else []
        if self.match(TokenType.LBRACE):
            closing = TokenType.RBRACE
        elif self.check(TokenType.NEWLINE) and self.peek(1).type == TokenType.INDENT:
            self.advance()
            self.advance()
            closing = TokenType.DEDENT
        else:
            raise self._property_error(f"Expected the accessors of property '{name}' - {{ get; set; }}, or "
                                       f"`get` and `set` on the lines below")
        accessors = {}
        while True:
            while self.match(TokenType.NEWLINE) or self.match(TokenType.SEMICOLON):
                pass
            if self.match(closing):
                break
            if self.is_at_end():
                raise self._property_error(f"Expected the end of property '{name}'")
            level = None
            if self.peek().type in LEVELS:
                level = LEVELS[self.advance().type]
            if not (self.check(TokenType.GET) or self.check(TokenType.SET)):
                raise self._property_error(f"Property '{name}' holds `get` and `set` - found "
                                           f"'{self.peek().value}'")
            word = self.advance()
            kind = 'get' if word.type == TokenType.GET else 'set'
            if kind in accessors:
                raise self._property_error(f"Property '{name}' has one `{kind}`")
            body = None
            if self.match(TokenType.COLON):            # get: fuel > 0  /  set: fuel = value
                if kind == 'get':
                    expr = self.parse_expression()
                    body = BlockStmt(location=expr.location,
                                     statements=[ReturnStmt(location=expr.location, value=expr)])
                else:
                    start = self.peek().location
                    body = BlockStmt(location=start, statements=[self._accessor_statement(closing)])
            elif self.check(TokenType.LBRACE) or (self.check(TokenType.NEWLINE)
                                                   and self.peek(1).type == TokenType.INDENT):
                while self.check(TokenType.NEWLINE) and self.peek(1).type == TokenType.NEWLINE:
                    self.advance()
                if self.check(TokenType.NEWLINE):
                    self.advance()
                body = self.parse_block_statement()
            accessors[kind] = (level, body, word)
        default_value = None
        if self.match(TokenType.ASSIGN):               # { get; set; } = "x" - an auto property's value
            default_value = self.parse_expression()
        return PropertyDecl(name=name, prop_type=prop_type, location=name_token.location,
                            index_params=index_params, accessors=accessors, default_value=default_value)

    def _accessor_statement(self, closing):
        """`set: fuel = value` - one statement, ended by `;`, the line or the accessors' end."""
        target = self.parse_expression()
        if not self.match(TokenType.ASSIGN):
            from src.parser.ast_nodes import ExpressionStmt
            return ExpressionStmt(location=target.location, expression=target)
        value = self.parse_expression()
        return AssignmentStmt(location=target.location, target=target, value=value)

    def _property_error(self, message):
        from src.parser.parser import ParserError
        return ParserError(self.peek(), message)

    def property_methods(self, prop: PropertyDecl, owner: str, level, in_interface: bool = False,
                         static: bool = False, abstract: bool = False):
        """The property's methods (and an auto one's hidden field): (field or None, [methods], PropertyInfo)."""
        from src.parser.parser import ParserError
        accessors = prop.accessors
        name, where = prop.name, prop.location
        get, set_ = accessors.get('get'), accessors.get('set')
        if get is None:
            raise ParserError(set_[2] if set_ else self.previous(),
                              f"Property '{name}' needs a `get` - a value that can't be read is a method")
        auto = all(body is None for _, body, _ in accessors.values())
        bodies = all(body is not None for _, body, _ in accessors.values())
        if in_interface or abstract:            # 68.5 - an abstract one: the child class gives the bodies
            if not auto:
                raise ParserError(get[2], f"{'An abstract' if abstract else 'An interface' + chr(39) + 's'} "
                                          f"property '{name}' has no bodies - {{ get; set; }}; the class "
                                          f"{'below' if abstract else 'that implements it'} gives them")
            if prop.default_value is not None:
                raise ParserError(get[2], f"Property '{name}' has no bodies here, so no value")
            in_interface = True
        elif not auto and not bodies:
            raise ParserError(get[2], f"Property '{name}': give `get` and `set` both a body, or neither "
                                      f"({{ get; set; }} - Fusion keeps the value)")
        if prop.index_params and static:
            raise ParserError(get[2], f"A static property ('{name}') has no index")
        if prop.index_params and auto and not in_interface:
            raise ParserError(get[2], f"Indexed property '{name}' needs bodies - what [index] reads and "
                                      f"writes: get {{ return items[index] }} set {{ items[index] = value }}")
        if prop.default_value is not None and not auto:
            raise ParserError(get[2], f"Only a property with no bodies takes a value ({{ get; set; }} = ...) "
                                      f"- property '{name}' keeps its own")
        for kind, (lvl, _, token) in accessors.items():
            if lvl == 'public' and level not in (None, True):
                raise ParserError(token, f"`public {kind}` can't be more open than property '{name}'")
        backing = f'__{name}' if auto and not in_interface else None
        this = lambda: IdentifierExpr(location=where, name='this')
        suffix = '_at' if prop.index_params else ''      # Items and Items[int i] may both be (the spec's Inventory)
        info = PropertyInfo(name=name, owner=owner, getter=f'get_{name}{suffix}',
                            setter=f'set_{name}{suffix}' if set_ is not None else None,
                            get_level=get[0], set_level=set_[0] if set_ else None, backing=backing,
                            indexed=bool(prop.index_params), location=where,
                            index_count=len(prop.index_params))
        field_decl = None
        if backing:
            field_decl = StructField(location=where, field_type=copy.deepcopy(prop.prop_type), name=backing,
                                     default_value=prop.default_value)
            field_decl.copying, field_decl.is_internal, field_decl.visibility_written = None, False, True
            field_decl.is_private, field_decl.is_protected, field_decl.setup = True, False, None
            field_decl.property_backing = name
        methods = []
        get_body = get[1]
        if in_interface:
            get_body = None
        elif get_body is None:
            get_body = BlockStmt(location=where, statements=[ReturnStmt(
                location=where, value=IdentifierExpr(location=where, name=backing) if static
                else MemberExpr(location=where, object=this(), member=backing))])     # static: Ship.__X (68.5)
        getter = FunctionDecl(location=where, name=info.getter, return_type=copy.deepcopy(prop.prop_type),
                              parameters=copy.deepcopy(prop.index_params), body=get_body)
        getter.property_of, getter.accessor_level = name, get[0]
        methods.append(getter)
        if set_ is not None:
            set_body = set_[1]
            if in_interface:
                set_body = None
            elif set_body is None:
                set_body = BlockStmt(location=where, statements=[AssignmentStmt(
                    location=where, target=IdentifierExpr(location=where, name=backing) if static
                    else MemberExpr(location=where, object=this(), member=backing),
                    value=IdentifierExpr(location=where, name='value'))])
            value = ParameterDecl(location=where, name='value', default_value=None,
                                  param_type=copy.deepcopy(prop.prop_type))
            setter = FunctionDecl(location=where, name=info.setter,
                                  return_type=PrimitiveType(location=where, name='void'),
                                  parameters=copy.deepcopy(prop.index_params) + [value], body=set_body)
            setter.property_of, setter.accessor_level = name, set_[0]
            methods.append(setter)
        return field_decl, methods, info


# ---------------------------------------------------------------------------------------- events (68.4, D.277)

@dataclass
class EventInfo:
    """An event: `public event (Button) : void clicked` - a list of handlers the class owns.
    `ok.clicked += h` -> add_clicked(h), `-= h` -> remove_clicked(h), `clicked(this)` (the class only) ->
    fire_clicked(this): each handler, in the order added, over a copy - one removed while it runs is safe."""
    name: str
    owner: str
    adder: str
    remover: str
    firer: str
    level: str = 'public'
    location: object = None
    event_type: object = None             # the handlers' function type


class EventParsing:
    """The Parser's part for events."""

    def is_event(self) -> bool:
        return self.check(TokenType.IDENTIFIER) and self.peek().value == 'event' \
            and self.peek(1).type == TokenType.LPAREN

    def parse_event(self, owner: str, written):
        """`event (Button) -> void clicked` (or `: void`): (its hidden List field, [its methods], EventInfo)."""
        from src.parser.parser import ParserError
        from src.parser.ast_nodes import (ExpressionStmt, ForStmt, CallExpr, FunctionType, ListType,
                                          PassingExpr)
        self.advance()
        event_type = self.parse_type()
        name_token = self.consume(TokenType.IDENTIFIER, "Expected the event's name after its type - "
                                                        "event (Button) -> void clicked")
        name, where = name_token.value, name_token.location
        if not isinstance(event_type, FunctionType):
            raise ParserError(name_token, f"An event's type is a function type - event (Button) -> void {name}")
        if not (isinstance(event_type.return_type, PrimitiveType) and event_type.return_type.name == 'void'):
            raise ParserError(name_token, f"Event '{name}': its handlers return nothing - (Button) -> void")
        if self.check(TokenType.ASSIGN):
            raise ParserError(self.peek(), f"Event '{name}' starts with no handlers - add them with +=")
        level = {True: 'public', False: 'private', 'internal': 'internal', 'protected': 'protected',
                 None: 'public'}[written]
        store = f'__{name}'
        this = lambda: IdentifierExpr(location=where, name='this')
        handlers = lambda: MemberExpr(location=where, object=this(), member=store)
        field_decl = StructField(location=where, name=store, default_value=None,
                                 field_type=ListType(location=where, element_type=copy.deepcopy(event_type)))
        field_decl.copying, field_decl.is_internal, field_decl.visibility_written = None, False, True
        field_decl.is_private, field_decl.is_protected, field_decl.setup = True, False, None
        field_decl.event_store = name

        def handler_param():
            return ParameterDecl(location=where, name='handler', default_value=None,
                                 param_type=copy.deepcopy(event_type))

        def list_call(method):
            return BlockStmt(location=where, statements=[ExpressionStmt(location=where, expression=CallExpr(
                location=where, callee=MemberExpr(location=where, object=handlers(), member=method),
                arguments=[IdentifierExpr(location=where, name='handler')]))])

        void = lambda: PrimitiveType(location=where, name='void')
        adder = FunctionDecl(location=where, name=f'add_{name}', parameters=[handler_param()],
                             return_type=void(), body=list_call('add'))
        remover = FunctionDecl(location=where, name=f'remove_{name}', parameters=[handler_param()],
                               return_type=void(), body=list_call('remove'))
        params = [ParameterDecl(location=where, name=f'__value{i + 1}', default_value=None, param_type=copy.deepcopy(t))
                  for i, t in enumerate(event_type.parameter_types)]
        each = CallExpr(location=where, callee=IdentifierExpr(location=where, name='__handler'),
                        arguments=[IdentifierExpr(location=where, name=p.name) for p in params])
        loop = ForStmt(location=where, variable='__handler',
                       iterable=PassingExpr(location=where, value=handlers(), by_val=True),
                       body=BlockStmt(location=where, statements=[ExpressionStmt(location=where, expression=each)]))
        firer = FunctionDecl(location=where, name=f'fire_{name}', parameters=params, return_type=void(),
                             body=BlockStmt(location=where, statements=[loop]))
        for method, private in ((adder, level == 'private'), (remover, level == 'private'), (firer, True)):
            method.is_override = method.is_sealed = method.is_abstract = False
            method.is_private = private
            method.is_protected = level == 'protected' and method is not firer
            method.is_internal = level == 'internal' and method is not firer
            method.visibility_written = True
            method.copying, method.is_static = None, False
            method.event_of = name
        info = EventInfo(name=name, owner=owner, adder=adder.name, remover=remover.name, firer=firer.name,
                         level=level, location=where, event_type=copy.deepcopy(event_type))
        return field_decl, [adder, remover, firer], info
