"""
AST Node Definitions for Fusion Programming Language

This module defines all Abstract Syntax Tree (AST) node classes used to represent
the structure of Fusion programs during parsing and compilation.

All nodes inherit from ASTNode and support the visitor pattern for tree traversal.
"""

from dataclasses import dataclass, field
from typing import List, Optional, Any, Union
from src.lexer.token import SourceLocation


# ============================================================================
# Base AST Node
# ============================================================================

@dataclass
class ASTNode:
    """Base class for all AST nodes.

    All AST nodes track their source location for error reporting and support
    the visitor pattern for tree traversal.

    Attributes:
        location: Source location (file, line, column) for error reporting
    """
    location: SourceLocation

    def accept(self, visitor):
        """Accept a visitor for tree traversal (visitor pattern).

        Args:
            visitor: Object implementing visit_* methods for each node type

        Returns:
            Result from the visitor's visit method

        Raises:
            NotImplementedError: If visitor doesn't implement the required method
        """
        method_name = f'visit_{self.__class__.__name__}'
        method = getattr(visitor, method_name, None)
        if method:
            return method(self)
        raise NotImplementedError(f"Visitor does not implement {method_name}")


# ============================================================================
# Expression Nodes
# ============================================================================

@dataclass
class LiteralExpr(ASTNode):
    """Literal expression: 42, 3.14, "hello", 'c', true, false, null

    Attributes:
        value: The literal value (int, float, str, bool, None)
        type_hint: String indicating the type ("int", "float", "string", "char", "bool", "null")
        inferred_type: Type resolved by the semantic analyzer (None until type-checked)
    """
    value: Any  # int, float, str, bool, None
    type_hint: str  # "int", "float", "string", "char", "bool", "null"
    inferred_type: Optional['TypeNode'] = None


@dataclass
class IdentifierExpr(ASTNode):
    """Identifier expression: variable_name, function_name

    Attributes:
        name: The identifier name
        inferred_type: Type resolved by the semantic analyzer (None until type-checked)
    """
    name: str
    inferred_type: Optional['TypeNode'] = None


@dataclass
class BinaryExpr(ASTNode):
    """Binary expression: left op right

    Examples: a + b, x == y, i < 10

    Attributes:
        left: Left operand expression
        operator: Binary operator string ("+", "-", "*", "/", "==", "!=", "<", ">", etc.)
        right: Right operand expression
        inferred_type: Type resolved by the semantic analyzer (None until type-checked)
    """
    left: ASTNode
    operator: str  # "+", "-", "*", "/", "==", "!=", "<", ">", "<=", ">=", "and", "or", etc.
    right: ASTNode
    inferred_type: Optional['TypeNode'] = None


@dataclass
class IsNullExpr(ASTNode):
    """A null test (Task 30.11): `x == null`, `x === null`, `x is null`, `x?.null` - and with
    negated, `x != null`, `x !== null`, `x is not null`, `!x?.null` reads as not(...).

    Attributes:
        operand: The value tested
        negated: True for "is not null"
        inferred_type: Always bool once checked
    """
    operand: ASTNode
    negated: bool = False
    inferred_type: Optional['TypeNode'] = None


@dataclass
class CoalesceExpr(ASTNode):
    """`c?.speed ?? 0`, `c ?? Car()` - the value, or the default when it is missing (Task 52.8).
    Rewritten into the conditional operator before checking (src/semantic/null_guards.py)."""
    left: ASTNode
    right: ASTNode
    inferred_type: Optional['TypeNode'] = None


@dataclass
class FallbackExpr(ASTNode):
    """`Config c, Error err = loadConfig("x") ? defaults` (Task 67.3, D.269): the call's value, or the default
    (a value, not a call) when the call failed - its error kept in the capture; only with `[errors] fallback`."""
    call: ASTNode
    default: ASTNode
    inferred_type: Optional['TypeNode'] = None


@dataclass
class ConditionalExpr(ASTNode):
    """The conditional operator (Task 30.7): `(count > 5) ? "big" : "small"` - one line, gives
    the first value when the condition holds, else the second. Only the chosen one runs.

    Attributes:
        condition: The condition (a bool)
        then_value: The value when it holds
        else_value: The value when it doesn't
        inferred_type: The type both values share (set by the type checker)
    """
    condition: ASTNode
    then_value: ASTNode
    else_value: ASTNode
    inferred_type: Optional['TypeNode'] = None


@dataclass
class UnaryExpr(ASTNode):
    """Unary expression: op operand

    Examples: -x, not y, !flag

    Attributes:
        operator: Unary operator string ("-", "not", "!")
        operand: The operand expression
        inferred_type: Type resolved by the semantic analyzer (None until type-checked)
    """
    operator: str  # "-", "not", "!"
    operand: ASTNode
    inferred_type: Optional['TypeNode'] = None


@dataclass
class CallExpr(ASTNode):
    """Function call expression: func(arg1, arg2, ...)

    Examples: print("hello"), add(5, 3), max(a, b, c)

    Attributes:
        callee: The function expression (usually IdentifierExpr)
        arguments: List of argument expressions, as written - a named argument
            (`crew = 100`) is a NamedArgument wrapping its value (Task 18.2.2)
        inferred_type: Type resolved by the semantic analyzer (None until type-checked)
        resolved_arguments: One value expression per parameter, in parameter order: the
            arguments as written (named ones moved to their parameter's position) plus the
            default value of every omitted parameter - set by the type checker (Tasks
            18.1.1, 18.2.2). None until type-checked; codegen uses it when set, since C has
            no defaults or named arguments
        callee_declaration: For a direct call to a declared function, its FunctionDecl; for
            a struct constructor such as Point(3, 4), the StructDecl (Task 18.2.1) - set by
            the type checker; None for builtins and calls through function values
    """
    callee: ASTNode  # Usually IdentifierExpr
    arguments: List[ASTNode]
    inferred_type: Optional['TypeNode'] = None
    resolved_arguments: Optional[List[ASTNode]] = None
    callee_declaration: Optional[Any] = None


@dataclass
class NamedArgument(ASTNode):
    """A named argument in a call: `crew = 100` in createShip(crew = 100) (Task 18.2.2)

    Only valid as an element of CallExpr.arguments. Works for declared functions and struct
    constructors; not for builtins or calls through function values (a function type has no
    parameter names).

    Attributes:
        name: The parameter (or struct field) name
        value: The argument's value expression
    """
    name: str
    value: ASTNode


@dataclass
class LambdaExpr(ASTNode):
    """Lambda expression: (int x, int y) : x + y, or func(int x) : x * 2

    Inline lambda with colon syntax for single-expression functions.

    Attributes:
        parameters: List of parameter declarations
        return_type: Return type node - not written in the source, so the parser leaves it
            None and the type checker infers it from the body (Task 18.1.3)
        body: Lambda body (single expression or BlockStmt for multi-line)
        inferred_type: Type resolved by the semantic analyzer (None until type-checked)
        scope: The lambda's parameter scope, set by the name resolver so the type checker
            can re-enter it (same pattern as BlockStmt.scope)
    """
    parameters: List['ParameterDecl']
    return_type: Optional['TypeNode']
    body: ASTNode  # Single expression or BlockStmt
    inferred_type: Optional['TypeNode'] = None
    scope: Optional[Any] = None


@dataclass
class ArrayLiteralExpr(ASTNode):
    """Array literal expression: [1, 2, 3]

    Attributes:
        elements: List of element expressions
        inferred_type: Type resolved by the semantic analyzer (an ArrayType, None until
            type-checked)
    """
    elements: List[ASTNode]
    inferred_type: Optional['TypeNode'] = None


@dataclass
class IndexExpr(ASTNode):
    # index None: `cube[][2]` - left out, all of that dimension (Task 45.12b)
    """Array index expression: arr[index]

    Attributes:
        array: The array expression being indexed
        index: The index expression (must resolve to int)
        inferred_type: Type resolved by the semantic analyzer (the array's element type,
            None until type-checked)
    """
    array: ASTNode
    index: ASTNode
    inferred_type: Optional['TypeNode'] = None


@dataclass
class MemberExpr(ASTNode):
    """Struct field access: point.x (Task 18.2.1)

    Attributes:
        object: The expression whose field is read (a struct value)
        member: The field name
        inferred_type: Type resolved by the semantic analyzer (the field's type, None until
            type-checked)
    """
    object: ASTNode
    member: str
    inferred_type: Optional['TypeNode'] = None
    guarded: bool = False   # `c?.name` - the null guard (Task 52.8), rewritten before checking


@dataclass
class EnumValueExpr(ASTNode):
    """One value of an enum: Color.Red (Task 25.2). The parser reads it as a MemberExpr;
    src/semantic/enums.py turns it into this node once it knows Color is an enum.

    Attributes:
        enum_name: The enum's (internal) name, e.g. "Color" or "paint.Color"
        member: The value's name, e.g. "Red"
        declaration: The EnumDecl (set when the node is made)
    """
    enum_name: str
    member: str
    declaration: Optional[Any] = None
    inferred_type: Optional['TypeNode'] = None


@dataclass
class EnumStaticCall(ASTNode):
    """A call on the enum itself: Color.values(), Color.fromString("Red") (Task 25.2), or
    a value with data, Token.Number(42) (Task 25.4) - made from a CallExpr by
    src/semantic/enums.py.

    Attributes:
        enum_name: The enum's (internal) name
        method: "values" or "fromString"
        arguments: The call's arguments
        declaration: The EnumDecl
    """
    enum_name: str
    method: str
    arguments: List[ASTNode]
    declaration: Optional[Any] = None
    inferred_type: Optional['TypeNode'] = None
    resolved_arguments: Optional[List[ASTNode]] = None   # Token.Number(...): one per field


@dataclass
class ErrorMakeExpr(ASTNode):
    """Error("No such file", 404) / FileError("Can't open", path = "x") - an error value
    (Task 26, 26.9). The parser reads it as a call; src/semantic/error_rules.py turns it
    into this node.

    Attributes:
        arguments: message, code, then the type's fields - by position or by name
        declaration: The ErrorDecl of a custom error type (None for Error)
        resolved_arguments: one value per slot (message, code, fields...), after checking
    """
    arguments: List[ASTNode]
    inferred_type: Optional['TypeNode'] = None
    declaration: Optional[Any] = None
    resolved_arguments: Optional[List[ASTNode]] = None


@dataclass
class ErrorActiveExpr(ASTNode):
    """`if err` - true when an Error value holds an error (Task 26); made by the type checker
    where an Error is used as a condition."""
    operand: ASTNode
    inferred_type: Optional['TypeNode'] = None


@dataclass
class WidenExpr(ASTNode):
    """An int used as a float (Task 27.2f): a float holds whole numbers exactly only up to
    16,777,216. With [numbers] auto_widening = false (the default) the value is checked when
    the program runs - a PrecisionError when it wouldn't be exact. Made by the type checker.
    (int to double is always exact, so it needs none.)"""
    operand: ASTNode
    checked: bool = True
    inferred_type: Optional['TypeNode'] = None


@dataclass
class StringTextPart:
    """A literal text segment within an interpolated string.

    Attributes:
        text: The literal text content
    """
    text: str


@dataclass
class StringExprPart:
    """An interpolated expression segment within an interpolated string.

    Attributes:
        expression: The expression node to evaluate and interpolate
    """
    expression: ASTNode


@dataclass
class StringPositionalPart:
    """A positional placeholder within an interpolated string: {@1}, {@2}, ... (Task 18.2.2b)

    Refers to print's extra arguments by number, starting at 1 - in any order, and as often
    as wanted: print("{@2} before {@1}", a, b).

    Attributes:
        index: The placeholder number (1 = the first argument after the text)
    """
    index: int


@dataclass
class InterpolatedStringExpr(ASTNode):
    """Interpolated string expression: "Hello {name}, you are {age} years old"

    Supports two interpolation syntaxes:
    - Inline: {variable} or a struct field path {point.x} (StringExprPart)
    - Positional: {@1}, {@2}, ... (StringPositionalPart) - print's extra arguments

    Represented as a single ordered list of text/expression segments (rather than two
    parallel arrays) so the structure cannot desync between text and interpolated
    expressions - see files/taskSummary2.md Task 12.4.

    Attributes:
        segments: Ordered list of StringTextPart, StringExprPart and StringPositionalPart
            segments
        inferred_type: Type resolved by the semantic analyzer (always string once resolved)
    """
    segments: List[Union[StringTextPart, StringExprPart, 'StringPositionalPart']]
    inferred_type: Optional['TypeNode'] = None


# ============================================================================
# Statement Nodes
# ============================================================================

@dataclass
class ExpressionStmt(ASTNode):
    """Expression as statement: print(x), func()

    Attributes:
        expression: The expression to execute
        go: `go f(...)` - a thread runs the call (Task 42.52b); the generator makes it a GoStmt
    """
    expression: ASTNode
    go: bool = False


@dataclass
class VarDeclStmt(ASTNode):
    """Variable declaration: int x = 5, const int y = 10

    Attributes:
        var_type: Type node for the variable
        name: Variable name
        initializer: Initial value expression (optional for var, required for const)
        is_const: True if declared with const keyword, False otherwise
    """
    var_type: 'TypeNode'
    name: str
    initializer: Optional[ASTNode]
    is_const: bool = False
    # `Ship s, Error err = loadShip(f)` - the variable that captures an error (Task 26)
    error_name: Optional[str] = None
    error_location: Optional[Any] = None
    error_type: Optional['TypeNode'] = None   # `Ship s, FileError err` (26.10); None: Error
    # A module-level variable other modules may use: `public int rate = 5` (Task 44.1)
    is_public: bool = False
    # `let x = ...` / `var x = ...` (Task 46.1): the type comes from the value - var_type is
    # None until the type checker fills it in. 'let': set once, never changes; 'var': can change
    inferred: Optional[str] = None
    # Form B (Task 32.2d): `Car c = new Car() { c.speed = 4 }` - a block that sets the variable
    # up further; expand_setup_blocks() moves it right after the declaration
    setup: Optional['BlockStmt'] = None
    # `fixed int[10] c` (Task 45.14, D.141): an array whose size never changes
    is_fixed: bool = False
    # `service int hits = 0` (Task 42.52c): a whole number several threads change - each statement one step
    is_service: bool = False


@dataclass
class TemplateDecl(ASTNode):
    """A string template (Task 29.3): `template string greet = "Hello {@1}, from {shop}"`.

    A fixed text that works as a function: greet("Ann") fills {@1} from its arguments and
    reads {shop} when called. src/semantic/templates.py expands every use before the rest of
    the compiler runs, so no later stage sees this node.

    Attributes:
        name: The template's name
        text: The string literal (LiteralExpr or InterpolatedStringExpr)
    """
    name: str
    text: ASTNode
    is_public: bool = False     # templates are private to their module for now


@dataclass
class AssignmentStmt(ASTNode):
    """Assignment statement: x = value

    Attributes:
        target: Target expression (usually IdentifierExpr)
        value: Value expression to assign
    """
    target: ASTNode  # Usually IdentifierExpr
    value: ASTNode
    compound: Optional[str] = None   # `+=`, `++` ... - value is the long form (Task 66.1, D.247)


@dataclass
class LoopCountExpr(ASTNode):
    """`loopCounter` / `loopCounter[1]` - a loop's pass count, read only (Task 61.1b, D.235; was `loop.count`, 56.4).

    index: the written number - 0 the outermost loop in this function; None: `loopCounter` alone, the same as [0]
    own: True for the count `check >= N` compares - the loop the check belongs to
    target_id: the loop it reads (its `loop_id`), set by the type checker"""
    inferred_type: Optional['TypeNode'] = None
    index: Optional[ASTNode] = None
    own: bool = False
    target_id: Optional[int] = None


LOOP_COUNTER = 'loopCounter'     # a name kept by the compiler - never declared (D.235)


@dataclass
class SettingExpr(ASTNode):
    """`Fusion.Settings.maxIterations` / `Fusion.Settings.safety.mode` - a project setting read in the code
    (Task 61.4, D.232): fixed when the program is built, read only. The type checker puts its value in `literal`."""
    path: List[str] = field(default_factory=list)
    inferred_type: Optional['TypeNode'] = None
    literal: Optional[ASTNode] = None


@dataclass
class IfStmt(ASTNode):
    """If statement: if condition { body } else { else_body }

    Attributes:
        condition: Boolean condition expression
        then_branch: Statement to execute if true (usually BlockStmt)
        else_branch: Optional else statement (BlockStmt or another IfStmt for else-if)
    """
    condition: ASTNode
    then_branch: ASTNode  # Usually BlockStmt
    else_branch: Optional[ASTNode]  # BlockStmt or another IfStmt


@dataclass
class CatchClause(ASTNode):
    """`catch FileError e` / `catch e` / `catch` (Tasks 26.3, 26.11).

    Attributes:
        error_type: The error type it catches (None: any error)
        name: The variable that gets the error (None for a bare `catch`)
        body: The catch block
    """
    error_type: Optional['TypeNode'] = None
    name: Optional[str] = None
    body: Optional['BlockStmt'] = None


@dataclass
class TryStmt(ASTNode):
    """try / catch ... / finally (Tasks 26.3, 26.11). An error in the body goes to the first
    catch whose type matches (a parent type catches its subtypes; an untyped catch any
    error); one no catch matches goes on. `finally` always runs - after the body, after a
    catch, when an error passes through, and before a return / break / continue leaves the
    try.

    Attributes:
        body: The try block
        catches: The catch clauses, in order
        finally_body: The finally block, or None
    """
    body: 'BlockStmt'
    catches: List[CatchClause] = field(default_factory=list)
    finally_body: Optional['BlockStmt'] = None


@dataclass
class UncheckedStmt(ASTNode):
    """unchecked + a block (Task 27.2d, user decision 2026-10-17): whole-number arithmetic
    inside wraps around instead of raising an OverflowError - for hashes, checksums, random
    numbers. Array bounds stay checked."""
    body: 'BlockStmt'


@dataclass
class ThrowStmt(ASTNode):
    """throw Error("...") / throw err (Task 26.3) - start an error on its way."""
    value: ASTNode


@dataclass
class MatchPattern(ASTNode):
    """One thing a `case` matches (Task 25.3): an enum value's bare name (`Red`), with the
    names its data is bound to (`Number(n)`, Task 25.4) - or a constant (`'+'`, `42`, "go").

    Attributes:
        name: The enum value's name, for an enum pattern (None for a constant)
        bindings: The names given to the value's data, in field order (Task 25.4)
        value: The constant - a LiteralExpr, or `-` and a number (None for an enum pattern)
    """
    name: Optional[str] = None
    bindings: List[str] = field(default_factory=list)
    value: Optional[ASTNode] = None
    dotted: bool = False      # `case files.FileError` - an error type from a module (26.10)
    is_null: bool = False     # `case null` (Task 30.12)
    binds: Optional[str] = None   # `case x if x < 0` - x takes the matched value (Task 66.5, D.246)


@dataclass
class GuardStmt(ASTNode):
    """`case x if x < 0` - the guard, kept as the first statement of the case's body so it is checked in the
    case's own scope (its names); the C code tests it before choosing the case (Task 66.5, D.246)."""
    condition: ASTNode


def case_guard(case):
    """A case's guard condition, or None."""
    statements = getattr(getattr(case, 'body', None), 'statements', None) or []   # a MatchArm has none
    return statements[0].condition if statements and isinstance(statements[0], GuardStmt) else None


@dataclass
class ObjectMakeExpr(ASTNode):
    """A new object of a class with every field at its default and a count of 1 - the
    first line of the class's constructor `Car.new` (Task 32.10b)."""
    class_type: 'TypeNode'   # a type node, so a module's names are qualified like any type
    inferred_type: Optional['TypeNode'] = None


@dataclass
class PassingExpr(ASTNode):
    """`byVal a` - a copy (deep: a List / Map is copied, not shared) - or `byRef a`, the same
    value shared (Task 32.10a, user decisions 2026-10-28 / 29). In normal code a List / Map
    is shared and a struct copied unless written otherwise. `f(readonly a)` - the caller's
    demand at a call: f borrows it and must not change it (Task 48.3); by_val is False."""
    value: ASTNode
    by_val: bool = True
    inferred_type: Optional['TypeNode'] = None
    is_readonly: bool = False


@dataclass
class CastExpr(ASTNode):
    """`(Shape)aCircle` - a cast, written in front (Task 32.5a, D.082). To a type the value
    always is: no check; to one it may be (an interface back to its class): checked while the
    program runs - a CastError when it isn't; to one it never is: a compile error."""
    target: 'TypeNode'
    operand: ASTNode
    inferred_type: Optional['TypeNode'] = None


@dataclass
class IsTypeExpr(ASTNode):
    """`x is Circle`, `x is not Shape` - what an object is while the program runs (Task 32.5a).
    A null is no type: false."""
    operand: ASTNode
    target: 'TypeNode'
    negated: bool = False
    inferred_type: Optional['TypeNode'] = None


@dataclass
class MatchArm(ASTNode):
    """`6, 7 : "Weekend"` - one case of a match that gives a value (Task 46.2)."""
    patterns: List[MatchPattern]
    value: ASTNode


@dataclass
class MatchExpr(ASTNode):
    """A match that gives a value - form A (Task 46.2, user decisions 2026-10-29):

        string day = match n { 6, 7 : "Weekend", _ : "Weekday" }

    Each case is one value (no code - a function call may fetch it); `_` or `else` is
    anything else; never falls through; every possible value must be covered.

    Attributes:
        subject: The value matched
        cases: The cases, in order
        else_body: The value for anything else (`_` / `else`), or None
    """
    subject: ASTNode
    cases: List[MatchArm]
    else_body: Optional[ASTNode] = None
    inferred_type: Optional['TypeNode'] = None


@dataclass
class MatchCase(ASTNode):
    """`case A, B` and its body (Task 25.3)."""
    patterns: List[MatchPattern]
    body: 'BlockStmt'


@dataclass
class MatchStmt(ASTNode):
    """match subject / case ... / else ... (Task 25.3). No fall-through: exactly one case
    (or the else) runs; `break` ends the match, `case null` takes a null (Task 30.12). On an enum every value must be covered unless there is an `else`;
    on an int, char or string an `else` is required.

    Attributes:
        subject: The value matched
        cases: The cases, in order
        else_body: The `else` block, or None
    """
    subject: ASTNode
    cases: List[MatchCase]
    else_body: Optional['BlockStmt'] = None
    falls: bool = False       # `fall match`: falls through until break (Task 30.13)


@dataclass
class WhileStmt(ASTNode):
    """While loop: while condition { body }

    Attributes:
        condition: Loop condition expression
        body: Loop body statement (usually BlockStmt)
    """
    condition: ASTNode
    body: ASTNode
    label: Optional[str] = None   # `outer: while ...` (Task 56.3, D.219)


@dataclass
class ForStmt(ASTNode):
    """For loop: for variable in iterable { body }

    Attributes:
        variable: Loop variable name
        iterable: Iterable expression (range, list, etc.)
        body: Loop body statement (usually BlockStmt)
        scope: The loop variable's Scope (src.semantic.symbol.Scope), populated by
            NameResolver and reused by TypeChecker - block scoping (Task 12.6) means the
            loop variable itself is scoped to the loop, not the whole function. Typed as
            Any rather than importing Scope, which would create a circular import
            (symbol.py already imports from this module).
    """
    variable: str
    iterable: ASTNode
    body: ASTNode
    label: Optional[str] = None   # `outer: for ...` (Task 56.3, D.219)
    scope: Any = None


@dataclass
class ReturnStmt(ASTNode):
    """Return statement: return value

    Attributes:
        value: Value expression to return (None for void returns)
    """
    value: Optional[ASTNode]


@dataclass
class AssertStmt(ASTNode):
    """`assert cond, "message"` (Task 62.2, D.238): all constants - checked while compiling (decided True / False);
    otherwise checked while running in a debug build, left out of a release build."""
    condition: ASTNode
    message: Optional[ASTNode] = None
    decided: Optional[bool] = None


@dataclass
class BreakStmt(ASTNode):
    """Break statement: break

    Exits the innermost loop immediately - or the loop named: `break outer` (Task 56.3, D.219).
    `exit loop` / `exit loop outer` in a check is one too, marked exit_loop (56.4); the break that ends a loop
    after a check's block is marked generated.
    """
    label: Optional[str] = None
    exit_loop: bool = False
    generated: bool = False


@dataclass
class ContinueStmt(ASTNode):
    """Continue statement: continue

    Skips to the next iteration of the innermost loop - or of the loop named: `continue outer` (56.3).
    """
    label: Optional[str] = None


@dataclass
class GoWaitStmt(ASTNode):
    """A wait for threads, placed by the compiler (Task 42.52b, D.397) - never written; `mask` the C bits of the
    threads waited for (src/codegen/c_go.py). Their failures are thrown here (D.396)."""
    mask: str = 'UINT64_MAX'


@dataclass
class BlockStmt(ASTNode):
    """Block statement: { stmt1; stmt2; ... }

    Represents a sequence of statements enclosed in braces or indentation.

    Attributes:
        statements: List of statements in the block
        scope: This block's Scope (src.semantic.symbol.Scope), populated by NameResolver
            and reused by TypeChecker so both passes see the same block-scoped symbols
            (Task 12.6 - block-level/lexical scoping). None until NameResolver runs; code
            that constructs a BlockStmt directly without running NameResolver first (some
            unit tests do) gets function/isolated-scope behavior as a fallback - see
            TypeChecker.visit_BlockStmt. Typed as Any rather than importing Scope, which
            would create a circular import (symbol.py already imports from this module).
    """
    statements: List[ASTNode]
    scope: Any = None


# ============================================================================
# Declaration Nodes
# ============================================================================

@dataclass
class ParameterDecl(ASTNode):
    """Function parameter declaration: int x = default_value

    Attributes:
        param_type: Parameter type node
        name: Parameter name
        default_value: Optional default value expression
    """
    param_type: 'TypeNode'
    name: str
    default_value: Optional[ASTNode]
    is_variadic: bool = False   # `string... args` - main's arguments (Task 18.5.4)
    by_ref: bool = False        # the caller's value itself, not a copy - a method's `this` (32.1)
    is_let: bool = False        # `let int a` - can't be changed inside the function (Task 46.1)
    by_val: bool = False        # `byVal List<int> xs` - the function gets a copy (32.10a)
    written_by_ref: bool = False    # `byRef List<int> xs` - shared, as without it (32.10a)
    is_readonly: bool = False   # `readonly Car c` - read, never changed through it (32.2e)
    is_service: bool = False    # `service int hits` - the caller's service, shared with its threads (42.52c)


@dataclass
class FunctionDecl(ASTNode):
    """Function declaration: int function add(int a, int b) { return a + b }

    Supports both regular functions and inline lambdas.

    Attributes:
        return_type: Return type node
        name: Function name
        parameters: List of parameter declarations
        body: Function body (BlockStmt or single expression for lambdas)
        is_lambda: True for inline lambdas with ":" syntax
    """
    return_type: 'TypeNode'
    name: str
    parameters: List[ParameterDecl]
    body: ASTNode  # BlockStmt or single expression (for lambdas)
    is_lambda: bool = False  # True for inline lambdas with ":"
    is_public: bool = False  # `public` - other modules may use it (Task 18.4.3)
    returns_error: bool = False  # `Ship, Error function` / `Error function` - can fail (Task 26)
    returns_readonly: bool = False  # `readonly Engine function getEngine()` - the caller gets a
                                    # read-only borrow (Task 50.1, D.110)
    # `T function first<T>(List<T> items)` (Task 33, D.166): the type parameters written in <...>;
    # None when none are written (T, K, V in the signature still make it generic)
    type_params: Optional[List[str]] = None
    # <T extends Vehicle implements Comparable> (33.2d, D.167): {name: (extends type or None, [interfaces])}
    type_conditions: Optional[dict] = None


@dataclass
class StructField(ASTNode):
    """One field of a struct declaration: int x, or int hp = 100 (Task 18.2.1)

    Attributes:
        field_type: The field's type node
        name: Field name
        default_value: Optional constant default (same rule as parameter defaults)
    """
    field_type: 'TypeNode'
    name: str
    default_value: Optional[ASTNode] = None
    # `byRef List<string> log` - shared when the struct is copied; a struct's List / Map is
    # otherwise copied with it (Task 32.10a)
    by_ref: bool = False


@dataclass
class StructDecl(ASTNode):
    """Struct declaration (Task 18.2.1): a pure value type - fields only, no methods.

    The compiler generates the only constructor, Point(3, 4), with arguments in field order.

    Attributes:
        name: Struct name, which is also the type name
        fields: The fields, in declaration order
    """
    name: str
    fields: List[StructField]
    is_public: bool = False  # `public` - other modules may use it (Task 18.4.3)
    # Methods written inside the struct (Task 32.1) - each also a top-level FunctionDecl named
    # `Struct.method`, its first parameter `this` (by reference)
    methods: List['FunctionDecl'] = field(default_factory=list)
    # The struct it builds on (Task 32.8): `struct Employee implements Person`. Semantic
    # analysis gives it a first field named Person holding the Person part
    parent: Optional[str] = None
    # `class Car` (Task 32.10b): the same declaration, but its objects live on the heap with a
    # count, a variable holds a reference (null until set), and `Car(...)` calls the
    # constructor - the function `Car.new`, one of the methods
    is_class: bool = False
    # A class's statics (Task 32.2c): fields that belong to the class (each a StructField with
    # is_static, and maybe a form B block), static methods (no `this`), the form C block
    static_fields: List['StructField'] = field(default_factory=list)
    static_methods: List['FunctionDecl'] = field(default_factory=list)
    static_block: Optional['BlockStmt'] = None
    # `interface Shape` (Task 32.5a): a class-like declaration with function signatures only -
    # a value of it is an object of a class that implements it. `interfaces`: what a class
    # implements, or what an interface builds on (`interface D implements A, B, C`)
    is_interface: bool = False
    interfaces: List[str] = field(default_factory=list)
    # `class Manager inherits Employee` (Task 32.7): one parent class; `abstract class` can't
    # be made, `sealed class` can't be inherited (D.084)
    class_parent: Optional[str] = None
    is_abstract: bool = False
    is_sealed: bool = False


@dataclass
class ErrorDecl(ASTNode):
    """A custom error type (Task 26.9, user decisions 2026-10-16):

        error FileError                     error FileNotFound : FileError
            string path                         message = "File not found"
            int attempts = 1                    bool wasDeleted

    Every error type is an Error: it has message, code and where, plus its parent's fields
    and its own.

    Attributes:
        name: The type's name
        parent: The parent error type's name ("Error" when none is written)
        fields: Its own fields (not the parent's)
        default_message: `message = "..."` - used when none is given (None: required)
        default_code: `code = ...` - used when none is given (None: 0)
    """
    name: str
    parent: str = 'Error'
    fields: List['StructField'] = field(default_factory=list)
    default_message: Optional[ASTNode] = None
    default_code: Optional[ASTNode] = None
    is_public: bool = False  # `public` - other modules may use it (Task 18.4.3)
    parent_declaration: Optional[Any] = None   # set by the name resolver
    builtin: bool = False    # one of Fusion's own error types (Task 26.12)


@dataclass
class EnumVariant(ASTNode):
    """One value of an enum (Task 25): `Red`, `OK = 200`, or with data `Number(int value)`.

    Attributes:
        name: The value's name
        value: Its integer value - written (`= 200`), or the previous one + 1 (from 0);
            filled in by the parser
        explicit_value: True when the source wrote `= n`
        fields: The data it carries (Task 25.4) - empty for a plain value
        arguments: The fixed data it is given (Task 47.3, D.188): `EARTH(5.976e24, 6.37814e6, "Earth")` -
            None when nothing is written; filled into the enum's fields, or a const fixed array
    """
    name: str
    value: int = 0
    explicit_value: bool = False
    fields: List[StructField] = field(default_factory=list)
    arguments: Optional[List[ASTNode]] = None


@dataclass
class EnumDecl(ASTNode):
    """An enum declaration (Task 25), in any block style or on one line:

        enum Color: Red Green Blue          enum Status
                                                OK = 200
                                                NotFound = 404

    Attributes:
        name: The enum's name, which is also the type name
        variants: Its values, in declaration order
        fields: An enum as a built-in value struct (Task 47.3, D.188-D.192): each value's fixed data -
            `public const double mass`; private when `public` isn't written
        methods: Its functions - `Planet.gravity`, `this` (the value) first; moved into the program by
            normalize_enums
        constructor: `private Enum(double m, ...)` - (parameters, body), or None
        to_string: Its own `toString()` - worked out for each value when compiling, or None
    """
    name: str
    variants: List[EnumVariant]
    is_public: bool = False  # `public` - other modules may use it (Task 18.4.3)
    fields: List[StructField] = field(default_factory=list)
    methods: List[ASTNode] = field(default_factory=list)
    constructor: Optional[tuple] = None
    is_default: bool = False                 # `default enum` - never null (71.2, D.295)
    default_variant: Optional[str] = None    # the value marked `default` - when none is given
    to_string: Optional[ASTNode] = None

    def variant(self, name: str) -> Optional[EnumVariant]:
        return next((v for v in self.variants if v.name == name), None)


@dataclass
class ProgramNode(ASTNode):
    """Root node of the AST representing the entire program.

    Attributes:
        declarations: List of top-level declarations (functions, structs, etc.)
        imports: The file's `import` lines (Task 18.4.2) - resolved by src/modules/loader.py
    """
    declarations: List[ASTNode]  # FunctionDecl, StructDecl, etc.
    imports: List['ImportDecl'] = field(default_factory=list)
    namespace: Optional[str] = None   # `namespace Core.Collections` (Task 32.2h)
    module: Optional[str] = None      # `module Database` (Task 57.1) - checked against the folder (D.204)
    module_version: Optional[str] = None   # `module Tax version "1.4.2"` (72.13, D.361)
    script: bool = False             # statements at the top - a script's own main made of them (Task 58.1, D.222)
    notation_uses: List['NotationUse'] = field(default_factory=list)   # 72.16 (D.385, D.386)
    builder_uses: list = field(default_factory=list)   # each builder block bound - (where, object, type, names) - 72.16b


@dataclass
class NotationUse:
    """One notation used in the source (72.16, D.385, D.386) - plain text, never compiled: `named` - the notation
    as messages name it, `package` - where it was declared, `written` - the source matched, `became` - the Fusion it
    became, `holes` - each hole value's location (as text) and the hole's name; `deprecated` - the notation's
    `@deprecated` text ('' with none given), None when it isn't (72.16d), `declared_in` - its file."""
    named: str
    package: str
    location: object
    written: str
    became: str
    holes: dict
    deprecated: Optional[str] = None
    declared_in: str = ''


@dataclass
class ImportDecl(ASTNode):
    """An import line (Task 18.4.2): `import money`, `import money.Price`,
    `import money.*`, `import lib.utils as libutils`.

    Attributes:
        path: The dotted path, without a trailing `*` (["money", "Price"])
        star: True for `import money.*`
        alias: The name given with `as`, or None
    """
    path: List[str]
    star: bool = False
    alias: Optional[str] = None
    root: Optional[str] = None   # `import "C:/vendor".SQL.Database` - the folder holding it (Task 57.3, D.213)
    dsl: bool = False            # `import dsl com.myshop.Pricing` - its sugar used in this file (72.3, D.332)


# ============================================================================
# Type Nodes
# ============================================================================

@dataclass
class TypeNode(ASTNode):
    """Base class for type nodes.

    Type nodes represent type information in the AST (variable types,
    function return types, parameter types, etc.)
    """
    pass


@dataclass
class PrimitiveType(TypeNode):
    """Primitive type: int, float, string, bool, char, void

    Attributes:
        name: Type name ("int", "float", "string", "bool", "char", "void")
    """
    name: str  # "int", "float", "string", "bool", "char", "void"


@dataclass
class UnitType(TypeNode):
    """A number with a unit of measure (72.11, D.348, D.355): `double<Units.Distance>` - any unit of the kind;
    `double<Units.Distance<m>>` - the unit part of the type. Lowered to plain Fusion by src/semantic/units.py
    before names are resolved.

    Attributes:
        base: the number's type - int or double
        kind: the kind's name without `Units.` (`Distance`)
        unit: the fixed unit (`m`), or None - any unit of the kind
    """
    base: TypeNode
    kind: str
    unit: Optional[str] = None


@dataclass
class UnitLiteralExpr(ASTNode):
    """A number with its unit (72.11, D.349): `12.5<m>`, `5<Mass.g>` - the kind written only where a name is in
    two kinds (D.353). Lowered by src/semantic/units.py.

    Attributes:
        value: the number - a LiteralExpr
        unit: the unit's name (`m`)
        kind: the kind written before it, or None
    """
    value: ASTNode
    unit: str
    kind: Optional[str] = None
    inferred_type: Optional['TypeNode'] = None


@dataclass
class FunctionType(TypeNode):
    """Function type (for lambdas and function pointers): (int, int) -> int

    Attributes:
        parameter_types: List of parameter type nodes
        return_type: Return type node
    """
    parameter_types: List[TypeNode]
    return_type: TypeNode


@dataclass
class ArrayType(TypeNode):
    """Array type: int[], int[5], float[10]

    Fixed-size only (Task 9 v1) - size is either given explicitly (`int[5]`) or left
    unresolved (`int[]`, size=None) until the semantic analyzer infers it from an array
    literal initializer. Not nullable, not a function parameter/return type yet - see
    files/taskSummary2.md Task 9 for the deferred nullable-array design.

    Attributes:
        element_type: Type of each array element
        size: Number of elements, or None until resolved by the semantic analyzer
    """
    element_type: TypeNode
    size: Optional[int] = None
    # int[2][3][4] (Task 45.12, D.143): the size of each dimension, rows first; None for one
    # dimension. `size` is then every slot - the array is one flat block (FLAT, D.144)
    dims: Optional[List[Optional[int]]] = None
    growable: bool = False      # int:[2][3][4] g - on the heap, it grows with expand (Task 45.12d)
    one_slot: bool = False      # written `int[1]` - read as its slot where a value is expected (D.236)


@dataclass
class ListType(TypeNode):
    """A growable list: List<int> (Task 18.5.1) - a value; copies are independent.

    array_form: a plain array that gets a new size (Task 45.10, D.141) - the same counted block on
    the heap, but it acts as an array: written `int[]`, no add, an object slot may be null."""
    element_type: TypeNode
    array_form: bool = False
    growable: bool = False      # `int:[]` / `int[[]]` - grows and shrinks at its end (Task 45.3)
    start_size: Optional[int] = None    # `int:[10]` - 10 slots made ahead, length 10 (45.3b, D.141)
    # a jagged array (45.15, D.153): `int:[][] j` + `j.setStorage(JAGG)` - a block of rows, each row a
    # growable array (`int:[]`) of its own length
    jagged: bool = False


@dataclass
class MapType(TypeNode):
    """A key -> value map: Map<string, int>, also written Dictionary<...> (Task 18.5.2)."""
    key_type: TypeNode
    value_type: TypeNode


# Built-in generic collection types, by the name used in source (Task 18.5)
COLLECTION_TYPE_NAMES = ('List', 'Map', 'Dictionary')


@dataclass
class NewCollectionExpr(ASTNode):
    """An empty collection: List<int>(), Map<string, int>() (Task 18.5)."""
    collection_type: TypeNode
    inferred_type: Optional['TypeNode'] = None


@dataclass
class StructType(TypeNode):
    """A struct used as a type: Point p (Task 18.2.1)

    The parser only knows the name - a plain identifier in a type position. The name
    resolver checks that a struct of that name exists and links its declaration here.

    Attributes:
        name: The struct's name
        declaration: The StructDecl, set by the name resolver (None until then)
    """
    name: str
    declaration: Optional[Any] = None


@dataclass
class ErrorType(TypeNode):
    """The built-in Error type (Task 26): message, code, where - or a custom error type
    (26.9), whose ErrorDecl is in `declaration`. The parser reads an error type's name as a
    struct name; src/semantic/error_rules.py replaces it with this."""
    name: str = 'Error'
    declaration: Optional[Any] = None   # the ErrorDecl of a custom error type


@dataclass
class EnumType(TypeNode):
    """An enum used as a type: Color c (Task 25.2). The parser can't tell an enum name from
    a struct name, so it makes a StructType; src/semantic/enums.py replaces it with this.

    Attributes:
        name: The enum's (internal) name
        declaration: The EnumDecl
    """
    name: str
    declaration: Optional[Any] = None


@dataclass
class ServiceType(TypeNode):
    """A service's type in the C writer only (Task 42.52c): `service int hits` - a pointer to its block (a lock, the
    handles, the value). The checks see `int`; src/codegen/c_go.py puts this in place before the C is written."""
    inner: 'TypeNode' = None


@dataclass
class ServiceGiveStmt(ASTNode):
    """The end of a `service(x).run` block (Task 42.52d): its lock given back - in the block's finally, so on every
    way out. Put in place by src/codegen/c_go.py, never written."""
    name: str = ''


@dataclass
class GoStopCheckStmt(ASTNode):
    """A safe point in a function a thread can run (Task 42.52g, D.399): asked to stop, the thread raises a
    CancelledError here and unwinds - finally blocks, frees, services given back. Put in place by
    src/codegen/c_go.py at each such function's start and each loop pass, never written."""

