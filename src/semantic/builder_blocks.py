"""Builder blocks (Task 72.2, D.329): the object's own fields and methods without its name.

    Page p = Page() {               // a set-up block (form B, 32.2d) is a builder block
        title("Report")             // p.title("Report")
        width = 80                  // p.width = 80
    }
    with p {                        // an object that exists
        para("Text")                // p.para("Text")
    }
    RuleSet r = rules { ... }       // a function with no parameters, written without brackets: rules()

Runs before names are resolved (from expand_setup_blocks): a bare name that is the object's field, property or
method becomes `obj.name`. A name that is the object's and also a variable, parameter or function outside the
block is a compile error naming both (D.329 - never a silent pick). Lambdas inside the block are left as written.
"""

import copy
from dataclasses import fields as dataclass_fields, is_dataclass
from typing import Dict, List, Optional, Set

from src.parser.ast_nodes import (
    BlockStmt, CallExpr, ExpressionStmt, FunctionDecl, FunctionType, IdentifierExpr, ListType, MemberExpr, StructDecl,
    StructType, VarDeclStmt,
)
from .errors import SemanticError
from .name_resolver import STD_BUILTINS


def _base(name: str) -> str:
    """A type's class without its type arguments: `Table<int, money>` is `Table`."""
    return name.split('<')[0].strip()


BUILT = 'Built'
_BUILT_SOURCE = """\
/** A class that checks itself when a builder block ends (72.10, D.342): validate() gives an Error when it is wrong */
public interface Built
    Error function validate()
"""
_CHECK_SOURCE = """\
void function fusionBuiltCheck()
    Error fusionCheckError = fusionBuiltObject.validate()
    if fusionCheckError
        throw fusionCheckError
"""
# A class giving `List<Error> function problems()` too (72.16c, D.387): every problem at once - one thrown as it is,
# several in one Error, in the order given; the names inside the `if` are its own, so two checks never clash
_PROBLEMS_SOURCE = """\
void function fusionBuiltCheck()
    List<Error> fusionCheckError = fusionBuiltObject.problems()
    if fusionCheckError.length() == 1
        throw fusionCheckError[0]
    if fusionCheckError.length() > 1
        int fusionProblemCount = fusionCheckError.length()
        string fusionProblemText = "{fusionProblemCount} problems:"
        for fusionProblem in fusionCheckError
            fusionProblemText = fusionProblemText + "\\n  - " + fusionProblem.message
        throw Error(fusionProblemText)
"""


def _uses_built(program) -> bool:
    return any(isinstance(d, StructDecl) and BUILT in (d.interfaces or []) for d in program.declarations)


def add_built_interface(program) -> None:
    """`interface Built { Error function validate() }` (72.10, D.342) - added to a program that implements it; a
    program's own Built stays its own."""
    if any(isinstance(d, StructDecl) and d.name == BUILT for d in program.declarations) or not _uses_built(program):
        return
    from src.lexer.lexer import Lexer
    from src.parser.parser import Parser
    for decl in Parser(Lexer(_BUILT_SOURCE, 'Built').tokenize()).parse_program().declarations:
        decl.added_by_compiler = True
        decl.from_stdlib = True
        program.declarations.insert(0, decl)


def check_statements(make_object, where, problems: bool = False) -> list:
    """`Error e = obj.validate(); if e { throw e }` - the end of a builder block whose class implements Built
    (72.10, D.343): a check that fails is thrown, so try / catch handles it. With `problems()` (72.16c, D.387) that
    is called instead - every problem reported."""
    from src.lexer.lexer import Lexer
    from src.parser.parser import Parser
    source = _PROBLEMS_SOURCE if problems else _CHECK_SOURCE
    function = Parser(Lexer(source, 'Built').tokenize()).parse_program().declarations[0]
    _count[0] += 1
    error_name = f"__builtCheck{_count[0]}"

    def rename(node):
        if isinstance(node, list):
            return [rename(item) for item in node]
        if not is_dataclass(node) or isinstance(node, type) or _frozen(node):
            return node
        if isinstance(node, IdentifierExpr) and node.name == 'fusionBuiltObject':
            return make_object(where)
        if isinstance(node, IdentifierExpr) and node.name == 'fusionCheckError':
            node.name = error_name
        if isinstance(node, VarDeclStmt) and node.name == 'fusionCheckError':
            node.name = error_name
        if hasattr(node, 'location') and not isinstance(node, type):
            try:
                node.location = where
            except Exception:
                pass
        for f in dataclass_fields(node):
            if f.name not in _SKIP:
                _set(node, f.name, rename(getattr(node, f.name)))
        return node
    return rename(function.body.statements)


def _frozen(node) -> bool:
    return node.__dataclass_params__.frozen


_SKIP = ('location', 'inferred_type', 'declaration', 'scope', 'callee_declaration', 'resolved_arguments', 'setup')


class Builders:
    """What the program declares: each class / struct's members, and the names outside any block."""

    def __init__(self, program):
        self.types: Dict[str, StructDecl] = {d.name: d for d in program.declarations
                                             if isinstance(d, StructDecl) and not d.is_interface}
        self.functions = {d.name: d for d in program.declarations
                          if isinstance(d, FunctionDecl) and '.' not in d.name}
        self.module_vars = {d.name for d in program.declarations if isinstance(d, VarDeclStmt)}
        self.interfaces: Dict[str, StructDecl] = {d.name: d for d in program.declarations
                                                  if isinstance(d, StructDecl) and d.is_interface}
        self.uses: list = []      # each block bound - (where, object, its type, the names it made obj.name) - 72.16b

    def checks_itself(self, type_name: str) -> bool:
        """Whether a class implements Built - itself, through a parent, or through an interface that builds on it
        (72.10, D.342)."""
        seen, todo = set(), [type_name]
        while todo:
            name = todo.pop()
            if name in seen:
                continue
            seen.add(name)
            if name == BUILT:
                return True
            d = self.types.get(name) or self.interfaces.get(name)
            if d is None:
                continue
            todo.extend(d.interfaces or [])
            for parent in (getattr(d, 'class_parent', None), getattr(d, 'parent', None)):
                if parent:
                    todo.append(parent)
        return False

    def gives_problems(self, type_name: str) -> bool:
        """Whether a Built class also gives `List<Error> function problems()` (72.16c, D.387) - a method taking
        nothing; a field named problems doesn't count."""
        m = self.method(_base(type_name), 'problems')
        return m is not None and not [p for p in m.parameters if p.name != 'this']

    def method(self, type_name: str, name: str) -> Optional[FunctionDecl]:
        """A class's method by its name, its parents' too."""
        seen = set()
        while type_name in self.types and type_name not in seen:
            seen.add(type_name)
            d = self.types[type_name]
            for m in d.methods:
                if m.name.split('.')[-1] == name:
                    return m
            type_name = d.class_parent or d.parent
        return None

    def members(self, type_name: str) -> Set[str]:
        """Fields, properties and methods of a class or struct, with its parents'."""
        found, seen, name = set(), set(), type_name
        while name in self.types and name not in seen:
            seen.add(name)
            d = self.types[name]
            found |= {f.name for f in d.fields}
            found |= set(getattr(d, 'properties', {}) or {})
            found |= {m.name.split('.')[-1] for m in d.methods}
            found.discard('new')
            name = d.class_parent or d.parent
        return found

    def type_of(self, decl: VarDeclStmt) -> Optional[str]:
        """The class or struct a variable holds - written (`Page p`), or the one it is made from (`let p = Page()`)."""
        if isinstance(decl.var_type, StructType) and _base(decl.var_type.name) in self.types:
            return _base(decl.var_type.name)     # a generic class by its own name - Table<int, money> (72.8)
        value = decl.initializer
        if decl.var_type is None and isinstance(value, CallExpr) and isinstance(value.callee, IdentifierExpr) \
                and value.callee.name in self.types:
            return value.callee.name
        return None


def _outside(function: FunctionDecl, builders: Builders) -> Set[str]:
    """Every name a bare word in the function could mean besides the object's: its parameters, every variable
    and loop variable declared in it, the program's functions and module variables, the built-ins - and, in a
    method, its own class's members (a bare name there is already `this.name`)."""
    names = {p.name for p in function.parameters} | set(builders.functions) | builders.module_vars | STD_BUILTINS

    def visit(node):
        if isinstance(node, list):
            for item in node:
                visit(item)
            return
        if not is_dataclass(node) or isinstance(node, type):
            return
        if isinstance(node, VarDeclStmt):
            names.add(node.name)
        if isinstance(getattr(node, 'variable', None), str):
            names.add(node.variable)
        for f in dataclass_fields(node):
            if f.name not in ('location', 'inferred_type', 'declaration', 'scope'):
                visit(getattr(node, f.name))
    visit(function.body)
    this = next((p for p in function.parameters if p.name == 'this'), None)
    if this is not None and isinstance(this.param_type, StructType):
        names |= builders.members(this.param_type.name)
    names.discard('this')
    return names


def bind(block, make_object, owner: str, type_name: str, builders: Builders, outside: Set[str],
         errors: List[SemanticError]) -> None:
    """Make each bare member name in the block `obj.name`; a name also found outside - a compile error."""
    members = builders.members(type_name) - {owner}
    bound: List[str] = []

    def transform(node):
        if isinstance(node, list):
            return [transform(item) for item in node]
        if not is_dataclass(node) or isinstance(node, type) or _frozen(node):
            return node
        if isinstance(node, FunctionDecl) or getattr(node, 'with_object', None) is not None:
            return node                     # a lambda; a nested `with` block - bound on its own
        if isinstance(node, IdentifierExpr) and node.name in members:
            if node.name in outside:
                errors.append(SemanticError(
                    f"'{node.name}' is {type_name}'s and also a name here - write {owner}.{node.name} for "
                    f"{type_name}'s, or rename the other (D.329)", node.location))
                return node
            if node.name not in bound:
                bound.append(node.name)
            return MemberExpr(location=node.location, object=make_object(node.location), member=node.name)
        for f in dataclass_fields(node):
            if f.name not in _SKIP:
                _set(node, f.name, transform(getattr(node, f.name)))
        return node

    for statement in _nested(block):                       # `section("A") { ... }` - a bare call too
        if isinstance(statement.expression, IdentifierExpr):
            statement.expression = CallExpr(location=statement.expression.location,
                                            callee=statement.expression, arguments=[])
    block.statements = transform(block.statements)
    builders.uses.append((block.location, owner, type_name, bound))      # --expand (72.16b, D.386)
    expand_nested(block, owner, type_name, builders, outside, errors)
    if builders.checks_itself(type_name):           # the object checks itself as its block ends (72.10, D.342-D.344)
        problems = builders.gives_problems(type_name)
        if problems and not _gives_errors(builders.method(_base(type_name), 'problems')):
            errors.append(SemanticError(
                f"{_base(type_name)}'s problems() must give List<Error> - a Built class reports every problem that "
                f"way (D.387)", block.location))
            return
        block.statements = list(block.statements) + check_statements(make_object, block.location, problems=problems)


_count = [0]


def _gives_errors(method) -> bool:
    """`List<Error> function problems()` - its result a List of Error (or an Error type of the program's own)."""
    result = getattr(method, 'return_type', None)
    if not isinstance(result, ListType):
        return False
    element = result.element_type
    return getattr(element, 'name', None) is not None and (
        element.name == 'Error' or element.name.endswith('Error') or type(element).__name__ == 'ErrorType')


def _nested(block):
    """Each `call { ... }` statement directly in a block (not inside a nested builder's own block)."""
    found = []

    def visit(node):
        if isinstance(node, list):
            for item in node:
                visit(item)
            return
        if not is_dataclass(node) or isinstance(node, type) or isinstance(node, FunctionDecl):
            return
        if isinstance(node, ExpressionStmt) and getattr(node, 'builder', None) is not None:
            found.append(node)
            return
        for f in dataclass_fields(node):
            if f.name not in _SKIP:
                visit(getattr(node, f.name))
    visit(block.statements)
    return found


def made_by(call, owner: Optional[str], type_name: Optional[str], builders: Builders) -> Optional[str]:
    """The class a call makes: a function's or a method of the builder's object - its declared result."""
    callee, result = call.callee, None
    if isinstance(callee, IdentifierExpr):
        if callee.name in builders.types:
            return callee.name                                  # a constructor
        if callee.name in builders.functions:
            result = builders.functions[callee.name].return_type
    elif isinstance(callee, MemberExpr) and isinstance(callee.object, IdentifierExpr) \
            and callee.object.name == owner and type_name is not None:
        method = builders.method(type_name, callee.member)
        result = method.return_type if method is not None else None
    return _base(result.name) if isinstance(result, StructType) and _base(result.name) in builders.types else None


def expand_nested(block, owner, type_name, builders: Builders, outside: Set[str], errors) -> None:
    """`section("A") { para("x") }` (72.2e): the block builds the object the call returns -
    `{ Section made = section("A"); <the block, its bare names made's> }`."""
    for statement in _nested(block):
        call, inner = statement.expression, statement.builder
        statement.builder = None
        made = made_by(call, owner, type_name, builders) if isinstance(call, CallExpr) else None
        if made is None:
            errors.append(SemanticError(
                "A builder block goes after a call that makes an object of a class - its result type written "
                "(D.329)", statement.location))
            continue
        if not builders.types[made].is_class:
            errors.append(SemanticError(
                f"A builder block can't build '{made}' - a struct is a value, its copy would be built; "
                f"hold it in a variable and use its set-up block (D.329)", statement.location))
            continue
        _count[0] += 1
        name = f"__built{_count[0]}"
        if getattr(builders.types[made], 'type_params', None):     # State<S, E> - its type from the call (72.8f)
            holder = VarDeclStmt(location=statement.location, var_type=None, name=name, initializer=call,
                                 inferred='let')
        else:
            holder = VarDeclStmt(location=statement.location, var_type=StructType(location=statement.location,
                                                                                    name=made),
                                 name=name, initializer=call)
        bind(inner, lambda where, n=name: IdentifierExpr(location=where, name=n), name, made, builders,
             outside, errors)
        replacement = BlockStmt(location=statement.location, statements=[holder, inner])
        statement.expression = None
        statement.replaced_by = replacement
    _swap(block)


def _swap(node):
    """Put each expanded `call { }` statement's block in its place."""
    if isinstance(node, list):
        return [_swap(item) for item in node]
    if not is_dataclass(node) or isinstance(node, type) or isinstance(node, FunctionDecl) or _frozen(node):
        return node
    if isinstance(node, ExpressionStmt) and getattr(node, 'replaced_by', None) is not None:
        return node.replaced_by
    for f in dataclass_fields(node):
        if f.name not in _SKIP:
            _set(node, f.name, _swap(getattr(node, f.name)))
    return node


def _set(node, name, value) -> None:
    """Set a field only when it changed - a frozen node (a source location) is never touched."""
    if getattr(node, name) is not value:
        setattr(node, name, value)


def call_without_brackets(decl: VarDeclStmt, builders: Builders, outside: Set[str]) -> None:
    """`RuleSet r = rules { ... }` (72.2d): a function with no parameters, written alone as the value of a
    variable that is not a function type and has a builder block, is called."""
    value = decl.initializer
    if isinstance(value, IdentifierExpr) and value.name in builders.functions \
            and not builders.functions[value.name].parameters and not isinstance(decl.var_type, FunctionType) \
            and value.name not in (outside - set(builders.functions)):
        decl.initializer = CallExpr(location=value.location, callee=value, arguments=[])


def bind_declaration(decl: VarDeclStmt, function: FunctionDecl, builders: Builders,
                     errors: List[SemanticError]) -> None:
    """A local's set-up block is a builder block for its class or struct (72.2a)."""
    outside = _outside(function, builders)
    call_without_brackets(decl, builders, outside)
    type_name = builders.type_of(decl)
    if type_name is not None:
        bind(decl.setup, lambda where: IdentifierExpr(location=where, name=decl.name), decl.name, type_name,
             builders, outside, errors)


def with_type(name: str, function: FunctionDecl, builders: Builders) -> Optional[str]:
    """The class or struct `with name` works on: a parameter, a local, `this`, or a field of this class."""
    for p in function.parameters:
        if p.name == name and isinstance(p.param_type, StructType):
            return _base(p.param_type.name)
    found = []

    def visit(node):
        if isinstance(node, list):
            for item in node:
                visit(item)
            return
        if not is_dataclass(node) or isinstance(node, type):
            return
        if isinstance(node, VarDeclStmt) and node.name == name:
            found.append(builders.type_of(node))
        for f in dataclass_fields(node):
            if f.name not in ('location', 'inferred_type', 'declaration', 'scope'):
                visit(getattr(node, f.name))
    visit(function.body)
    if found:
        return found[0] if len(set(found)) == 1 else None
    this = next((p for p in function.parameters if p.name == 'this'), None)
    if this is not None and isinstance(this.param_type, StructType) and this.param_type.name in builders.types:
        for f in builders.types[this.param_type.name].fields:
            if f.name == name and isinstance(f.field_type, StructType):
                return _base(f.field_type.name)
    return None


def bind_with(block, function: FunctionDecl, builders: Builders, errors: List[SemanticError]) -> None:
    """`with obj { ... }` (72.2c): the same bare names, on an object that already exists."""
    target = block.with_object
    type_name = with_type(target.name, function, builders)
    if type_name is None:
        errors.append(SemanticError(
            f"'with {target.name}' needs to know its class - '{target.name}' must be a parameter, a local with its "
            f"type written or made by a constructor, a field, or this (D.329)", target.location))
        return
    outside = _outside(function, builders)
    if target.name == 'this':
        outside -= builders.members(type_name)      # `with this` - the method's own members are the same object's
    bind(block, lambda where: copy.deepcopy(target), target.name, type_name, builders, outside, errors)


def short_enum_names(program) -> List[SemanticError]:
    """Short names in a DSL's block (72.8f, D.368): in a declaration whose generic type takes enums -
    `StateMachine<DoorState, DoorEvent> door = machine "Door" start Closed { state Closed { on Lock go Locked } }` -
    a bare name that is a value of one of those enums is that value (`DoorState.Closed`), an exception to D.199 as a
    match's case is. A name in both enums must be written in full (`DoorEvent.Open`); outside the declaration, full
    names as anywhere. A local, a parameter or a function of that name keeps it."""
    from src.parser.ast_nodes import EnumDecl, FunctionDecl, MemberExpr, ParameterDecl, VarDeclStmt
    errors: List[SemanticError] = []
    enums = {d.name: [v.name for v in d.variants] for d in program.declarations if isinstance(d, EnumDecl)}
    if not enums:
        return errors
    functions = {d.name for d in program.declarations if isinstance(d, FunctionDecl)}

    def declared(node, found: Set[str]) -> Set[str]:
        if isinstance(node, list):
            for item in node:
                declared(item, found)
        elif is_dataclass(node) and not isinstance(node, type):
            if isinstance(node, (VarDeclStmt, ParameterDecl)):
                found.add(node.name)
            for f in dataclass_fields(node):
                declared(getattr(node, f.name), found)
        return found

    def shorten(node, names: Dict[str, List[str]], kept: Set[str]):
        if isinstance(node, list):
            for i, item in enumerate(node):
                node[i] = shorten(item, names, kept)
            return node
        if isinstance(node, IdentifierExpr) and node.name in names and node.name not in kept \
                and not getattr(node, 'type_args', None):
            owners = names[node.name]
            if len(owners) > 1:
                errors.append(SemanticError(
                    f"'{node.name}' is a {' and a '.join(owners)} - write which: "
                    f"{' or '.join(o + '.' + node.name for o in owners)} (D.368)", node.location))
                return node
            return MemberExpr(location=node.location, object=IdentifierExpr(location=node.location, name=owners[0]),
                              member=node.name)
        if isinstance(node, MemberExpr):                  # DoorState.Open - the member is a name, not a value
            node.object = shorten(node.object, names, kept)
            return node
        if is_dataclass(node) and not isinstance(node, type):
            for f in dataclass_fields(node):
                if f.name in ('location', 'declaration', 'callee_declaration', 'var_type'):
                    continue
                value = getattr(node, f.name)
                if isinstance(value, list) or (is_dataclass(value) and not isinstance(value, type)):
                    setattr(node, f.name, shorten(value, names, kept))
            builder = getattr(node, 'builder', None)       # a nested block kept outside the dataclass fields
            if builder is not None:
                node.builder = shorten(builder, names, kept)
        return node

    def visit(node, kept: Set[str]):
        if isinstance(node, list):
            for item in node:
                visit(item, kept)
            return
        if not is_dataclass(node) or isinstance(node, type):
            return
        if isinstance(node, FunctionDecl):
            kept = declared(node.parameters, set()) | declared(node.body, set()) | functions
        if isinstance(node, VarDeclStmt) and isinstance(node.var_type, StructType) \
                and getattr(node.var_type, 'type_args', None):
            names: Dict[str, List[str]] = {}
            for arg in node.var_type.type_args:
                enum = getattr(arg, 'name', None)
                for value in enums.get(enum, []):
                    if enum not in names.setdefault(value, []):
                        names[value].append(enum)
            if names:
                node.initializer = shorten(node.initializer, names, kept)
                node.setup = shorten(node.setup, names, kept)
                return
        for f in dataclass_fields(node):
            visit(getattr(node, f.name), kept)

    visit(program.declarations, set())
    return errors
