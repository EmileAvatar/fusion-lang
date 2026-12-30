"""Type checking for the Fusion semantic analyzer.

This module implements type checking to validate type compatibility in expressions,
assignments, function calls, and return statements.
"""

from typing import Optional, List
from src.parser.ast_nodes import (
    ASTNode, ProgramNode, FunctionDecl, ParameterDecl,
    VarDeclStmt, AssignmentStmt, ReturnStmt, IfStmt, WhileStmt, ForStmt,
    BreakStmt, ContinueStmt, ExpressionStmt, BlockStmt,
    LiteralExpr, IdentifierExpr, BinaryExpr, UnaryExpr, CallExpr, LambdaExpr, NamedArgument,
    InterpolatedStringExpr, StringExprPart, StringPositionalPart, ArrayLiteralExpr, IndexExpr, MemberExpr,
    StructDecl, StructField, TypeNode, PrimitiveType, FunctionType, ArrayType, StructType,
    ListType, MapType, NewCollectionExpr, ConditionalExpr, LoopCountExpr,
    EnumType, EnumValueExpr, EnumStaticCall, ErrorType, ErrorActiveExpr, WidenExpr,
    PassingExpr, ObjectMakeExpr,
)
from src.config.project_config import StructsConfig, StringsConfig
from .symbol_table import SymbolTable
from .number_patterns import number_pattern_problem
from .name_resolver import builtin_layer
from .collection_rules import CollectionRulesMixin
from .many_dims import ManyDimsMixin
from .generics import GenericsMixin
from .ranges import RangesMixin, range_kind
from .loop_counter import resolve_loop_count
from .settings_in_code import setting_type, constant_value, has_setting
from .comptime import assert_value
from .enums import EnumRulesMixin, ENUM_METHODS
from .error_rules import ErrorRulesMixin
from .struct_parents import StructParentRulesMixin, flat_field_names
from .inferred import InferredRulesMixin, set_later, not_yet_set
from .properties import EventRulesMixin, PropertyRulesMixin
from .string_limits import StringLimitsMixin
from .encoding_helpers import ENCODING_CALLS, EncodingHelpersMixin
from .enums import is_default_enum
from .name_resolver import (BUILTIN_DEFAULTS, FLEXIBLE_FIRST_ARG, MUTATING_BUILTINS,
                            TYPE_CLASSES, CLASS_STATICS, NOT_METHODS, ARRAY_CLASS,
                            ARRAY_METHODS, builtin_defaults)
from .symbol import Symbol
from .errors import SemanticError, spelling_from
from src.lexer.token import SourceLocation
from src.utils.deep import all_of, any_of  # a walk that recurses - no C limit (HP.10)


# Marks a struct field that has no written default but can still be left out of a
# constructor: an array or struct field starts with its own defaults (Task 18.2.3)
IMPLICIT_DEFAULT = object()


def field_default(field: StructField):
    """The default for a struct field in a constructor call: its written default, the
    IMPLICIT_DEFAULT marker for an array or struct field, or None if it must be given."""
    if field.default_value is not None:
        return field.default_value
    if isinstance(field.field_type, (ArrayType, StructType)):
        return IMPLICIT_DEFAULT
    return None


class TypeChecker(CollectionRulesMixin, EnumRulesMixin, ErrorRulesMixin, StructParentRulesMixin,
                  InferredRulesMixin, ManyDimsMixin, GenericsMixin, RangesMixin, PropertyRulesMixin,
                  EventRulesMixin, StringLimitsMixin, EncodingHelpersMixin):
    """Type checks the AST using visitor pattern.

    Validates type compatibility in expressions, assignments, function calls,
    and return statements. Collects all type errors and returns them for reporting.

    Attributes:
        symbol_table: Symbol table for looking up variable/function types
        current_function_return_type: Expected return type of current function
        errors: List of semantic errors found during type checking
        warnings: List of warnings (e.g. a long string in a struct field, Task 18.2.1)
        structs_config: The project's [structs] settings (settings.toml)
    """

    def __init__(self, symbol_table: SymbolTable, structs_config: Optional[StructsConfig] = None,
                 strings_config: Optional[StringsConfig] = None, stdlib_config=None):
        """Initialize type checker.

        Args:
            symbol_table: Symbol table for symbol lookup
            structs_config: The project's [structs] settings - defaults if not given
        """
        self.symbol_table = symbol_table
        # The project's standard-library layer: core < alloc < std (Task 18.5.6)
        self.stdlib_layer = getattr(stdlib_config, 'layer', 'std')
        self.layer_errors_at = set()
        self.current_function_return_type: Optional[TypeNode] = None
        self.current_function_returns_error = False   # `T, Error function` (Task 26)
        self.unchecked_depth = 0                      # inside unchecked blocks (Task 27.2d)
        self.errors: List[SemanticError] = []
        self.warnings: List[SemanticError] = []
        self.structs_config = structs_config or StructsConfig()
        self.strings_config = strings_config or StringsConfig()
        self.checked_literals = set()  # literals already checked against max_length

        # ids of interpolated strings that are print's or format's own text - the only place
        # {@N} placeholders can appear (Task 18.3.3)
        self.placeholder_texts = set()

        # ids of calls whose returned array is used in a supported way (Task 18.2.4) - see
        # visit_CallExpr
        self.allowed_array_calls = set()
        # Receivers of method calls, already checked - id -> type (Task 18.3.7)
        self.checked_receivers = {}
        # [conditions] numbers (Task 30.9): "positive" / "nonzero" / "off"
        self.number_conditions = 'positive'

    def check_program(self, program: ProgramNode) -> List[SemanticError]:
        """Type check entire program.

        Args:
            program: Root AST node

        Returns:
            List of semantic errors found (empty if no errors)
        """
        self.errors = []  # Reset errors
        for decl in program.declarations:
            self.visit(decl)
        return self.errors

    def visit(self, node: ASTNode) -> Optional[TypeNode]:
        """Dispatch to appropriate visit method based on node type.

        For expression nodes (anything with an `inferred_type` field), the resolved type
        is also written back onto the node itself, so later compiler stages - the code
        generator in particular - can read the type instead of re-deriving or guessing it.
        See files/taskSummary2.md Task 12.1/12.2.

        Args:
            node: AST node to visit

        Returns:
            Type of the expression, or None for statements

        Raises:
            NotImplementedError: If no visitor method exists for node type
        """
        if id(node) in self.checked_receivers:
            return self.checked_receivers.pop(id(node))   # a method's receiver (18.3.7)
        method_name = f'visit_{node.__class__.__name__}'
        method = getattr(self, method_name, self.generic_visit)
        result = method(node)
        if isinstance(result, TypeNode) and self.stdlib_layer == 'core':
            self.require_type_layer(result, getattr(node, 'location', None))   # Task 18.5.6
        if isinstance(result, TypeNode) and hasattr(node, 'inferred_type'):
            node.inferred_type = result
        if getattr(node, 'sugar_holes', None) or getattr(node, 'sugar_in', None):
            self._check_notation(node)              # 72.15 - what the parser couldn't see (D.335, D.336 A)
        return result

    def _check_notation(self, node) -> None:
        """A notation's typed holes whose values the parser couldn't type, and `in <Type>` where it couldn't see the
        builder block's type (72.15, D.335, D.336 A) - checked now the types are known."""
        from src.parser.parser import type_text
        for named, name, kind, value in getattr(node, 'sugar_holes', None) or ():
            while isinstance(value, WidenExpr):         # widened in place (int -> money) - the value's own type
                value = value.operand
            actual = getattr(value, 'inferred_type', None)
            if actual is not None and not self._notation_type_fits(kind, actual):
                self.errors.append(SemanticError(
                    f"{named} takes {{{name}: {kind}}} - here it is {type_text(actual)}", value.location))
        where = getattr(node, 'sugar_in', None)
        if where:
            types, named = where
            actual = self._method_receiver_type(node)
            if actual is None or not any_of(self._notation_type_fits(t, actual) for t in types):
                self.errors.append(SemanticError(
                    f"{named} is written for a {' / '.join(types)} block - here it isn't inside one (D.335)",
                    node.location))

    def _method_receiver_type(self, node):
        """The type of the object a method call is made on, or None for a call that isn't a method's: `obj.f(x)`,
        or once lowered `Module.Class.f(obj, x)` - the object's own type, else the class named."""
        callee = getattr(node, 'callee', None)
        if isinstance(callee, MemberExpr):
            receiver = callee.object
        elif isinstance(callee, IdentifierExpr) and callee.name.count('.') >= 1 and getattr(node, 'arguments', None):
            receiver = node.arguments[0]
            owner = callee.name.rsplit('.', 1)[0]
            symbol = self.symbol_table.global_scope.lookup(owner)
            if symbol is None or symbol.symbol_type != 'struct':
                return None
            fallback = StructType(location=node.location, name=owner)
        else:
            return None
        actual = getattr(receiver, 'inferred_type', None)
        if actual is None and isinstance(receiver, IdentifierExpr):   # a receiver visited before - by its name
            symbol = self.symbol_table.lookup(receiver.name)
            actual = getattr(symbol, 'data_type', None) if symbol is not None else None
        return actual if actual is not None or isinstance(callee, MemberExpr) else fallback

    def _notation_type_fits(self, kind: str, actual) -> bool:
        """A value of `actual`'s type where a notation names `kind` - the same type or a class building on it."""
        from src.parser.parser import type_text
        text = type_text(actual)
        own = text.split('<')[0].split('__')[0].strip()   # a generic class's copy by its own name (72.8)
        if text == kind or own == kind or own.split('.')[-1] == kind.split('.')[-1]:
            return True
        decl, seen = self.struct_declaration(actual), set()
        while decl is not None and getattr(decl, 'parent', None) and decl.parent not in seen:
            seen.add(decl.parent)
            if decl.parent.split('.')[-1] == kind.split('.')[-1]:
                return True
            symbol = self.symbol_table.global_scope.lookup(decl.parent)
            decl = symbol.declaration if symbol is not None and symbol.symbol_type == 'struct' else None
        return False        # a primitive only its own type - as the parser decides for a value it can see

    def generic_visit(self, node: ASTNode):
        """Fallback for unhandled node types.

        Args:
            node: Unhandled AST node

        Raises:
            NotImplementedError: Always raised for unhandled nodes
        """
        raise NotImplementedError(f"No visitor for {node.__class__.__name__}")

    # ========================================================================
    # Type Compatibility and Helper Methods
    # ========================================================================

    def _check_range_step(self, node) -> None:
        """A range's step (Task 33.2g, D.170): `range(a, b, 0)` written - an error (never ends); in
        `0...13 step 5` with every number written, a step that doesn't land on the end is a warning
        (only 0 5 10 run) - an error with [ranges] strictStep."""
        from src.parser.parser import Parser
        args = node.arguments
        if len(args) == 3 and Parser._written_int(args[2]) == 0:
            self.errors.append(SemanticError("A range's step can't be 0 - the loop would never end",
                                             args[2].location))
            return
        numbers = getattr(node, 'range_numbers', None)
        if numbers is None:
            return
        first, last, stride = numbers
        if (last - first) % stride == 0:
            return
        strict = getattr(self, 'strict_step', False)
        reached = first + (last - first) // stride * stride
        message = (f"{first}...{last} step {stride} doesn't land on {last} - the last value is {reached}"
                   f"{'' if strict else ' ([ranges] strictStep makes this an error)'}")
        (self.errors if strict else self.warnings).append(SemanticError(message, node.location))

    def list_implementation(self, expected, actual):
        """The class of `actual` when it implements `expected`, a List<E> (33.3d2, D.175) - else None."""
        if not isinstance(expected, ListType) or getattr(expected, 'growable', False) \
                or getattr(expected, 'array_form', False) or not isinstance(actual, StructType):
            return None
        decl = self.struct_declaration(actual)
        element = getattr(decl, 'list_element', None)
        if element is None or not self.types_equal(element, expected.element_type):
            return None
        return decl

    def types_compatible(self, expected: TypeNode, actual: TypeNode) -> bool:
        """Check if two types are compatible (assignment/parameter passing).

        Args:
            expected: Expected target type
            actual: Actual source type

        Returns:
            True if actual can be used where expected is required
        """
        # Exact match
        if self.types_equal(expected, actual):
            return True
        # `exact long id` - only a long; nothing widened into it - a number as written still goes in (72.12, Q.212)
        if getattr(expected, 'exact', False) and not getattr(actual, 'written', False):
            return False

        # An error type where its parent (or Error) is expected (Task 26.9)
        if isinstance(expected, ErrorType) and isinstance(actual, ErrorType):
            from .error_rules import is_error_subtype
            return is_error_subtype(actual.declaration, expected.declaration)

        # An object where an interface it implements is expected (Task 32.5a)
        if self.implements_interface(actual, expected):
            return True
        # A List<X> where Collection<X> is expected - its own implementation (32.6, D.090)
        if isinstance(actual, ListType) and getattr(self.struct_declaration(expected), 'is_interface', False):
            from src.parser.parser import type_text
            if expected.name == f'Collection<{type_text(actual.element_type)}>':
                return True
        # An array where Collection<X> is expected - its own implementation, removing blocked (45.10, D.090)
        if isinstance(actual, ArrayType) and getattr(self.struct_declaration(expected), 'is_interface', False):
            from src.parser.parser import type_text
            if expected.name == f'Collection<{type_text(actual.element_type)}>':
                return True
        # A Map<K, V> where Collection<Entry<K, V>> is expected - its entries (32.6, D.092)
        if isinstance(actual, MapType) and getattr(self.struct_declaration(expected), 'is_interface', False):
            from src.parser.parser import type_text
            if expected.name == f'Collection<Entry<{type_text(actual.key_type)}, {type_text(actual.value_type)}>>':
                return True
        # A child enum's value where its parent's is expected (71.3, D.296)
        if isinstance(expected, EnumType) and isinstance(actual, EnumType):
            from .enum_parents import enum_extends
            if enum_extends(getattr(actual, 'declaration', None), getattr(expected, 'declaration', None)):
                return True
        # A child class where its parent (or the parent's parent ...) is expected (32.7)
        if self.is_descendant(actual, expected):
            return True
        # A List of your own where a List<E> is expected (33.3d2, D.175): List<int> xs = Ring()
        if self.list_implementation(expected, actual) is not None:
            return True

        # Numeric promotions (byte -> int -> float -> double)
        if self.is_numeric_promotion(expected, actual):
            return True

        # A byte takes an int literal 0-255 (0x6B, 105); any other int needs toByte(n),
        # which checks the range - a value is never cut silently (Task 18.3.8)
        if isinstance(expected, PrimitiveType) and expected.name == 'byte' \
                and getattr(actual, 'fits_byte', False):
            return True
        # A short the same way: an int literal -32768...32767; any other int needs toShort(n) (47.1)
        if isinstance(expected, PrimitiveType) and expected.name == 'short' \
                and getattr(actual, 'fits_short', False):
            return True

        # Arrays: element types compatible (allowing numeric promotion), and sizes match
        # if both are known (an unresolved size, still None, is treated as "don't know
        # yet" rather than a mismatch)
        if isinstance(expected, ArrayType) and isinstance(actual, ArrayType):
            if not self.types_compatible(expected.element_type, actual.element_type):
                return False
            if expected.size is not None and actual.size is not None:
                return expected.size == actual.size
            return True
        # A heap array (45.10) where an `int[]` of any size is expected - a parameter: its
        # items and length are passed
        if isinstance(expected, ArrayType) and expected.size is None and isinstance(actual, ListType) \
                and actual.array_form:
            return self.types_equal(expected.element_type, actual.element_type)

        return False

    def types_equal(self, type1: TypeNode, type2: TypeNode) -> bool:
        """Check if two types are exactly equal.

        Args:
            type1: First type
            type2: Second type

        Returns:
            True if types are identical
        """
        if isinstance(type1, PrimitiveType) and isinstance(type2, PrimitiveType):
            return type1.name == type2.name

        if isinstance(type1, FunctionType) and isinstance(type2, FunctionType):
            # Check return types match
            if not self.types_equal(type1.return_type, type2.return_type):
                return False
            # Check parameter counts match
            if len(type1.parameter_types) != len(type2.parameter_types):
                return False
            # Check each parameter type matches
            for p1, p2 in zip(type1.parameter_types, type2.parameter_types):
                if not self.types_equal(p1, p2):
                    return False
            return True

        if isinstance(type1, ArrayType) and isinstance(type2, ArrayType):
            return self.types_equal(type1.element_type, type2.element_type) and \
                type1.size == type2.size and type1.dims == type2.dims       # int[2][3] (45.12)

        # Enums: the same enum, by name (Task 25.2)
        if isinstance(type1, EnumType) and isinstance(type2, EnumType):
            return type1.name == type2.name

        if isinstance(type1, ErrorType) and isinstance(type2, ErrorType):
            return type1.name == type2.name   # Task 26

        # Structs: same struct, by name (Task 18.2.1)
        if isinstance(type1, StructType) and isinstance(type2, StructType):
            return type1.name == type2.name

        # Collections (Task 18.5): the same element (key, value) types
        if isinstance(type1, ListType) and isinstance(type2, ListType):
            return self.types_equal(type1.element_type, type2.element_type) \
                and type1.array_form == type2.array_form \
                and type1.growable == type2.growable          # an array is not a List (45.10, 45.3)
        if isinstance(type1, MapType) and isinstance(type2, MapType):
            return self.types_equal(type1.key_type, type2.key_type) and \
                self.types_equal(type1.value_type, type2.value_type)

        return False

    def is_numeric_promotion(self, target: TypeNode, source: TypeNode) -> bool:
        """Check if source can be promoted to target (int->float->double).

        Args:
            target: Target type
            source: Source type

        Returns:
            True if promotion is valid
        """
        if not isinstance(target, PrimitiveType) or not isinstance(source, PrimitiveType):
            return False

        # Promotion hierarchy: byte -> short -> int -> long -> float -> double (47.1). A long
        # (or an int) stored as a float or double is checked to fit exactly (widen_to_float)
        # int128 / int256 (47.7) widen from every smaller whole number, never into a float or double
        # (they hold more digits than a double can - toDouble later, with a check)
        promotions = {
            'decimal': ['byte', 'short', 'int', 'long', 'int128', 'decimal'],    # exact (47.8)
            'int256': ['byte', 'short', 'int', 'long', 'int128', 'int256'],
            'int128': ['byte', 'short', 'int', 'long', 'int128'],
            'double': ['byte', 'short', 'int', 'long', 'float', 'double'],
            'float': ['byte', 'short', 'int', 'long', 'float'],
            'long': ['byte', 'short', 'int', 'long'],
            'int': ['byte', 'short', 'int'],
            'short': ['byte', 'short'],
            'byte': ['byte'],
        }

        return source.name in promotions.get(target.name, [])

    def get_wider_type(self, type1: TypeNode, type2: TypeNode) -> TypeNode:
        """Get the wider of two numeric types (for arithmetic result type).

        Args:
            type1: First type
            type2: Second type

        Returns:
            Wider type (double > float > int)
        """
        if not isinstance(type1, PrimitiveType) or not isinstance(type2, PrimitiveType):
            return PrimitiveType(location=type1.location, name='void')
        if 'decimal' in (type1.name, type2.name):       # a decimal with a whole number is a decimal (47.8)
            return PrimitiveType(location=type1.location, name='decimal')

        # Width hierarchy: double > float > long > int > short, byte. Arithmetic on bytes and
        # shorts gives an int, as in C# and Java (Task 18.3.8, 47.1); an int with a long a long
        widths = {'double': 6, 'float': 5, 'int256': 4, 'int128': 3, 'long': 2, 'int': 1, 'short': 0, 'byte': 0}
        width1 = widths.get(type1.name, 0)
        width2 = widths.get(type2.name, 0)

        wider = type1 if width1 >= width2 else type2
        # A fresh type, so a literal's "fits in a byte" mark never reaches the result:
        # 100 + 200 is not a byte literal
        return PrimitiveType(location=wider.location,
                             name='int' if wider.name in ('byte', 'short') else wider.name)

    def power_type(self, node, left_type, right_type) -> TypeNode:
        """`a ** b` (Task 66.3, D.245): whole numbers give a whole number (int, or long with a long), checked
        for overflow; a float or double on either side gives a double; a negative whole exponent an error."""
        names = [getattr(left_type, 'name', None), getattr(right_type, 'name', None)]
        for side, kind in ((node.left, left_type), (node.right, right_type)):
            if not self.is_numeric_type(kind):
                self.errors.append(SemanticError(
                    f"'**' works on numbers - got {self.type_to_string(kind)}", side.location))
                return PrimitiveType(location=node.location, name='int')
        later = [n for n in names if n in ('decimal', 'money', 'int128', 'int256')]
        if later:
            self.errors.append(SemanticError(
                f"'**' on a {later[0]} comes later - multiply it out, or use a long or a double", node.location))
            return PrimitiveType(location=node.location, name=later[0])
        if set(names) & {'float', 'double'}:
            self.written_as_double(node.left)
            self.written_as_double(node.right)
            return PrimitiveType(location=node.location, name='double')
        exponent = node.right
        negative = isinstance(exponent, UnaryExpr) and exponent.operator == '-' \
            and isinstance(exponent.operand, LiteralExpr)
        if negative or (isinstance(exponent, LiteralExpr) and isinstance(exponent.value, int)
                        and not isinstance(exponent.value, bool) and exponent.value < 0):
            self.errors.append(SemanticError(
                "A whole number to a negative power is a fraction - write a double: 2.0 ** -1 (D.245)",
                exponent.location))
        wider = self.get_wider_type(left_type, right_type)
        return PrimitiveType(location=node.location, name='long' if wider.name == 'long' else 'int')

    def is_numeric_type(self, type_node: TypeNode) -> bool:
        """Check if type is numeric (int, float, double).

        Args:
            type_node: Type to check

        Returns:
            True if numeric type
        """
        if not isinstance(type_node, PrimitiveType):
            return False
        return type_node.name in ['int', 'float', 'double', 'byte', 'short', 'long', 'int128', 'int256', 'decimal']

    @staticmethod
    def _is_string_type(type_node: TypeNode) -> bool:
        return isinstance(type_node, PrimitiveType) and type_node.name == 'string'

    @staticmethod
    def _is_bytes_type(type_node: TypeNode) -> bool:
        return isinstance(type_node, PrimitiveType) and type_node.name == 'bytes'

    def _check_bytes_literal(self, node: ArrayLiteralExpr) -> TypeNode:
        """`bytes b = [0x6B, 0x6B, 0x69]` (Task 18.3.8): every element a byte or an int
        literal 0-255. Marks the literal as a bytes value for the generator."""
        for element in node.elements:
            element_type = self.visit(element)
            if not self.types_compatible(PrimitiveType(location=element.location, name='byte'),
                                         element_type):
                self.errors.append(SemanticError(
                    f"A bytes element must be a byte (0-255), got "
                    f"{self.type_to_string(element_type)} - use toByte(n) to convert an int "
                    f"with a check", element.location))
        node.inferred_type = PrimitiveType(location=node.location, name='bytes')
        return node.inferred_type

    def _visit_value_for(self, expected: TypeNode, value: ASTNode) -> TypeNode:
        """Visit a value about to be stored as `expected`, then check a `fixed(n)` size (47.5)."""
        result = self._visit_value_for_type(expected, value)
        self.check_fixed_value(expected, value)
        return result

    def check_fixed_value(self, expected, value) -> None:
        """A value stored where `fixed(n)` is written (47.5, D.020, D.202): written text or a written List past n - a
        compile error; anything else checked while running (`fixed_check` - a CapacityError); never cut."""
        limit = getattr(expected, 'fixed_max', None)
        if not isinstance(limit, int):
            return
        if isinstance(expected, PrimitiveType) and expected.name == 'string':
            if isinstance(value, LiteralExpr) and value.type_hint == 'string':
                unit = self.project_unit()                          # characters by default (D.312)
                count = self.text_size(value, unit)
                if count > limit:
                    self.errors.append(SemanticError(
                        f"\"{value.value}\" takes {count} {unit} - this string holds at most {limit} {unit} "
                        f"(fixed({limit}))", value.location))
                return
            value.fixed_check = ('string', limit, None)
        elif isinstance(expected, (ListType, MapType)):
            if isinstance(value, ArrayLiteralExpr) and len(value.elements) > limit:
                self.errors.append(SemanticError(
                    f"{len(value.elements)} values - this {'List' if isinstance(expected, ListType) else 'Map'} "
                    f"holds at most {limit} (fixed({limit}))", value.location))
                return
            value.fixed_check = ('collection', limit, expected)      # the limit set on it (and checked) when stored

    def _visit_value_for_type(self, expected: TypeNode, value: ASTNode) -> TypeNode:
        """Visit a value about to be stored as `expected` - an array literal stored as
        bytes is a bytes literal (Task 18.3.8); an int stored as a float is widened (27.2f)."""
        if self._is_bytes_type(expected) and isinstance(value, ArrayLiteralExpr):
            return self._check_bytes_literal(value)
        if isinstance(expected, ListType) and isinstance(value, ArrayLiteralExpr):
            return self._check_list_literal(value, expected)
        if isinstance(value, LiteralExpr) and isinstance(expected, PrimitiveType) \
                and not getattr(self, 'comparing', False):
            # A string in either quotes (71.2f, D.305): 'x' where a string is expected is a string; written text of
            # two or more characters given to a char an error
            if expected.name == 'string' and value.type_hint == 'char':
                value.type_hint = 'string'
            elif expected.name == 'char' and value.type_hint == 'string' and len(str(value.value)) != 1:
                self.errors.append(SemanticError(
                    f"'{value.value}' is {len(str(value.value))} characters - a char holds one; "
                    "declare it a string", value.location))
                value.inferred_type = expected
                return expected
        if isinstance(value, LiteralExpr) and value.type_hint == 'null':
            # null (Task 30.11): an enum can hold it (class objects later, Task 32)
            if isinstance(expected, (ListType, MapType, ArrayType)):
                self.errors.append(SemanticError(self.null_collection(expected), value.location))
            elif is_default_enum(expected):
                decl = expected.declaration                      # never null (71.2, D.295)
                self.errors.append(SemanticError(
                    f"'{decl.name}' is a default enum - never null; given nothing it is "
                    f"{decl.name}.{decl.default_variant} (D.295)", value.location))
            elif isinstance(expected, PrimitiveType) and expected.name == 'string' \
                    and self.strings_config.null_becomes_empty:
                value.type_hint, value.value = 'string', ''     # [strings] nullBecomesEmpty (52.12)
            elif not isinstance(expected, EnumType) and not self.is_class(expected):
                hint = (' - or [strings] nullBecomesEmpty = true makes it ""'
                        if isinstance(expected, PrimitiveType) and expected.name == 'string' else '')
                self.errors.append(SemanticError(
                    f"A {self.type_to_string(expected)} can't be null - only a class object or "
                    f"an enum can{hint}", value.location))
            value.inferred_type = expected
            return expected
        value.stored_as = expected       # Garage<Car> g = Garage(): a generic's types from here (D.171, 33.5)
        result = self.visit(value)
        if isinstance(result, ArrayType) and getattr(self.struct_declaration(expected), 'is_interface', False) \
                and self.types_compatible(expected, result):
            # int[3] given as a Collection<int> (45.10, D.090): a copy of its values - a stack array can't
            # outlive its function; nothing changes through it, so the copy never differs
            if getattr(result, 'dims', None) or getattr(result, 'view', False):
                self.errors.append(SemanticError(
                    f"An array of many dimensions as a {self.type_to_string(expected)} comes later - give "
                    f"its toList() (45.10)", value.location))
            else:
                value.as_array_collection = result
            return expected
        impl = self.list_implementation(expected, result)
        if impl is not None:             # List<int> xs = Ring(): the code generator wraps it in a List (33.3d2)
            value.as_list, value.list_class, value.list_class_type = expected, impl, result
            value.inferred_type = expected
            return expected
        if getattr(value, 'new_array', False) and isinstance(expected, ListType) \
                and expected.growable and self.types_equal(expected.element_type, result.element_type):
            value.inferred_type = expected      # int:[] g = a + b - a new array, made growable (45.4, 45.5)
            return expected
        if getattr(expected, 'exact', False) and not getattr(result, 'written', False) \
                and not self.types_equal(expected, result):
            return result                       # `exact money` - an int variable not widened into it (72.12, Q.212)
        self.widen_to_float(value, result, expected)
        if isinstance(expected, PrimitiveType) and expected.name == 'double':
            self.written_as_double(value)                      # double d = 0.49 - not the float 0.49f
        if isinstance(expected, PrimitiveType) and expected.name == 'decimal':
            result = self.to_decimal(value, result)            # 1.50, 7 - exact (47.8)
        if isinstance(expected, PrimitiveType) and expected.name == 'money':
            result = self.to_money(value, result)              # 123.45 - its places kept (47.2)
        return self.as_parent_part(value, result, expected) or result

    def null_collection(self, expected) -> str:
        """An array, List or Map is never null - empty instead, and no setting changes it (D.138)."""
        section = ('arrays' if isinstance(expected, ArrayType)
                   else 'lists' if isinstance(expected, ListType) else 'maps')
        empty = '' if isinstance(expected, ArrayType) else ' - clear() empties it'
        kind = {'arrays': 'an array', 'lists': 'a List', 'maps': 'a Map'}[section]
        return (f"{self.type_to_string(expected)} can't be null - {kind} is empty when declared"
                f"{empty}; it is never null (D.138)")

    _FLOAT_EXACT = 16777216   # 2^24: every whole number up to here fits a float exactly

    def to_decimal(self, value, value_type):
        """A value used as a decimal (47.8): a written number keeps its places exactly (1.50 is 150 at
        scale 2); a whole number becomes a decimal of scale 0; a float or double is an error - it isn't
        exact (toDecimal(text) reads one exactly). The value's node is changed in place; returns its type."""
        name = getattr(value_type, 'name', None)
        decimal = PrimitiveType(location=value.location, name='decimal')
        if name == 'decimal':
            return value_type
        if isinstance(value, BinaryExpr) and value.operator in ('+', '-', '*', '/') \
                and name in ('float', 'double', 'byte', 'short', 'int', 'long', 'int128'):
            # 1.00 / 3, 2 * 0.5 stored as a decimal: done as a decimal - each side made one (47.8)
            left = self.to_decimal(value.left, value.left.inferred_type)
            right = self.to_decimal(value.right, value.right.inferred_type)
            if getattr(left, 'name', None) == 'decimal' and getattr(right, 'name', None) == 'decimal':
                value.inferred_type = decimal
                return decimal
            return value_type
        literal, negative = value, False
        if isinstance(value, UnaryExpr) and value.operator == '-':
            literal, negative = value.operand, True
        if isinstance(literal, LiteralExpr) and literal.type_hint in ('float', 'double') \
                and getattr(literal, 'written', None):
            from src.lexer.literals import decimal_digits       # 1.25e2 is 125.00, 1.5e-3 is 0.0015 (47.9a)
            number, places = decimal_digits(literal.written)
            if places > 18:
                self.errors.append(SemanticError(
                    f"{literal.written} has {places} places - a decimal holds up to 18", value.location))
            number = number * (-1 if negative else 1)
            if abs(number) >= 10 ** 38:
                self.errors.append(SemanticError(
                    f"{literal.written} has more than 38 digits - more than a decimal holds", value.location))
            value.decimal_literal = (number, places)
            value.inferred_type = decimal
            return decimal
        if name in ('byte', 'short', 'int', 'long', 'int128'):
            import copy
            inner = copy.copy(value)
            value.__class__ = WidenExpr
            value.__dict__.clear()
            value.__dict__.update(WidenExpr(location=inner.location, operand=inner, inferred_type=decimal).__dict__)
            return decimal
        if name in ('float', 'double'):
            self.errors.append(SemanticError(
                f"A {name} can't become a decimal exactly - write the number (1.50), or toDecimal(text)",
                value.location))
            return decimal
        if name == 'int256':
            self.errors.append(SemanticError(
                "An int256 doesn't fit in a decimal (38 digits) - toInt128(x) first", value.location))
            return decimal
        return value_type

    MONEY_FIELDS = {'value': 'long', 'scale': 'int', 'currency': 'string', 'symbol': 'string'}   # 47.2

    def to_money(self, value, value_type):
        """A value used as money (47.2): a written number keeps its places (123.45 is 12345 at scale 2); a
        whole number is money of scale 0; written-number arithmetic is worked out as a decimal, then made
        money; a decimal or float variable is an error - money(d) makes money from a decimal."""
        name = getattr(value_type, 'name', None)
        money = PrimitiveType(location=value.location, name='money')
        if name == 'money':
            return value_type
        literal = value.operand if isinstance(value, UnaryExpr) and value.operator == '-' else value
        if isinstance(literal, LiteralExpr) and literal.type_hint in ('float', 'double') \
                and getattr(literal, 'written', None):
            self.to_decimal(value, value_type)
            number, scale = value.decimal_literal
            if not -(1 << 63) <= number < (1 << 63):
                self.errors.append(SemanticError(
                    f"{literal.written} doesn't fit in money (a long of its smallest steps)", value.location))
            value.decimal_literal = None
            value.money_literal = (number, scale)
            value.inferred_type = money
            return money
        if name in ('byte', 'short', 'int', 'long') or (isinstance(value, BinaryExpr) and name in ('float', 'double')):
            source = self.to_decimal(value, value_type) if name in ('float', 'double') else value_type
            if getattr(source, 'name', None) not in ('decimal', 'byte', 'short', 'int', 'long'):
                return value_type
            import copy
            inner = copy.copy(value)
            value.__class__ = WidenExpr
            value.__dict__.clear()
            value.__dict__.update(WidenExpr(location=inner.location, operand=inner, inferred_type=money).__dict__)
            return money
        if name in ('decimal', 'float', 'double', 'int128', 'int256'):
            self.errors.append(SemanticError(
                f"A {name} doesn't become money by itself - money(x) makes it, with its currency", value.location))
            return money
        return value_type

    def money_operation(self, node, left_type, right_type):
        """+ - * and comparing with money (47.2, D.183, D.186) - the result type, or None for an operator
        that isn't money's. Dividing is the Currency module's (47.2b)."""
        op = node.operator
        bool_type = PrimitiveType(location=node.location, name='bool')
        money = PrimitiveType(location=node.location, name='money')
        if op == '*':
            if getattr(left_type, 'name', None) != 'money':      # 3 * m - money on the left
                node.left, node.right = node.right, node.left
                left_type, right_type = right_type, left_type
            other = getattr(right_type, 'name', None)
            if other in ('byte', 'short', 'int', 'long'):
                node.money_op = 'mul_whole'
            elif other == 'money':
                self.errors.append(SemanticError("money * money has no meaning - multiply by a number", node.location))
            else:
                kind = self.to_decimal(node.right, right_type)
                if getattr(kind, 'name', None) != 'decimal':
                    self.errors.append(SemanticError(
                        f"money * {self.type_to_string(right_type)} - multiply by a whole number or a decimal",
                        node.location))
                node.money_op = 'mul_decimal'
            return money
        if op == '/' and getattr(left_type, 'name', None) == 'money' \
                and getattr(right_type, 'name', None) in ('byte', 'short', 'int') \
                and self.symbol_table.lookup('Currency') is not None:
            # m / n is Currency.divide(m, n) - the money's own places, rounded once (47.2b, D.186)
            call = CallExpr(location=node.location, arguments=[node.left, node.right],
                            callee=IdentifierExpr(location=node.location, name='Currency.divide'))
            node.__class__ = CallExpr
            node.__dict__.clear()
            node.__dict__.update(call.__dict__)
            return self.visit(node)
        if op in ('/', '%'):
            self.errors.append(SemanticError(
                f"'{op}' on money - divide by a whole number (m / 3), or split(m, 3) for parts that add up; "
                f"toDecimal(m) gives the amount as a decimal", node.location))
            return money
        left_type = self.to_money(node.left, left_type)
        right_type = self.to_money(node.right, right_type)
        for side, kind in ((node.left, left_type), (node.right, right_type)):
            if getattr(kind, 'name', None) != 'money':
                self.errors.append(SemanticError(
                    f"money {op} {self.type_to_string(kind)} - both sides must be money (a written amount "
                    f"is money)", side.location))
        if op in ('+', '-'):
            node.money_op = 'add' if op == '+' else 'sub'
            return money
        node.money_op = 'compare'
        return bool_type

    def _check_money_call(self, node):
        """money(amount [, currency [, symbol]]) (47.2, D.180): the amount a decimal (a written number, a
        whole number or a decimal); the currency 3 letters (ISO 4217) or "", the symbol up to 4 bytes."""
        args = node.arguments
        if not 1 <= len(args) <= 3:
            self.errors.append(SemanticError(
                f"money takes an amount, then a currency and a symbol if wanted - got {len(args)} argument(s)",
                node.location))
        for i, arg in enumerate(args):
            if i == 0:
                kind = self.to_decimal(arg, self.visit(arg))
                if getattr(kind, 'name', None) != 'decimal':
                    self.errors.append(SemanticError(
                        f"money's amount is a number, got {self.type_to_string(kind)}", arg.location))
                continue
            kind = self.visit(arg)
            if not self._is_string_type(kind):
                self.errors.append(SemanticError(
                    f"money's {'currency' if i == 1 else 'symbol'} is text, got {self.type_to_string(kind)}",
                    arg.location))
            elif isinstance(arg, LiteralExpr) and isinstance(arg.value, str):
                if i == 1 and not (arg.value == '' or (len(arg.value) == 3 and arg.value.isalpha() and arg.value.isupper())):
                    self.errors.append(SemanticError(
                        f"'{arg.value}' isn't a currency code - 3 capital letters (ISO 4217), or \"\" for none",
                        arg.location))
                if i == 2 and len(arg.value.encode('utf-8')) > 4:
                    self.errors.append(SemanticError(
                        f"the symbol '{arg.value}' is {len(arg.value.encode('utf-8'))} bytes - money keeps up to "
                        f"4 (D.184)", arg.location))
        node.money_call = True
        node.resolved_arguments = list(args)
        return PrimitiveType(location=node.location, name='money')

    def _check_rounding_call(self, node, func_name: str):
        """round(x, places [, mode]) and divide(a, b, places [, mode]) on decimals (47.8, D.177): the mode a
        value of the built-in enum Rounding - written alone (halfUp) - or the project's [numbers] rounding."""
        args = node.arguments
        numbers = 1 if func_name == 'round' else 2
        if not numbers + 1 <= len(args) <= numbers + 2:
            self.errors.append(SemanticError(
                f"{func_name} takes {'x, places' if numbers == 1 else 'a, b, places'} and an optional rounding "
                f"mode, got {len(args)} argument(s)", node.location))
        decimal = PrimitiveType(location=node.location, name='decimal')
        for i, arg in enumerate(args):
            if i < numbers:
                kind = self.to_decimal(arg, self.visit(arg))
                if getattr(kind, 'name', None) != 'decimal':
                    self.errors.append(SemanticError(
                        f"Argument {i + 1} to '{func_name}': expected a decimal, got {self.type_to_string(kind)}",
                        arg.location))
            elif i == numbers:
                kind = self.visit(arg)
                if not (isinstance(kind, PrimitiveType) and kind.name in ('int', 'byte', 'short')):
                    self.errors.append(SemanticError(
                        f"Argument {i + 1} to '{func_name}': the places, a whole number from 0 to 18", arg.location))
            else:
                symbol = self.symbol_table.lookup('Rounding')
                decl = getattr(symbol, 'declaration', None)
                kind = self._visit_value_for(self.enum_type(decl, arg.location), arg) if decl is not None \
                    else self.visit(arg)
                if getattr(kind, 'name', None) != 'Rounding':
                    self.errors.append(SemanticError(
                        f"Argument {i + 1} to '{func_name}': a rounding mode - halfEven, halfUp, down, up or exact",
                        arg.location))
        node.rounding_call = func_name
        node.resolved_arguments = list(args)
        node.inferred_type = decimal
        return decimal

    @staticmethod
    def written_as_double(value) -> None:
        """A number written with places (0.49, -0.1) used as a double is written in C as a double: as a float
        (0.49f) it would hold 0.49000000953674316 - a float's digits, not the number written."""
        literal = value.operand if isinstance(value, UnaryExpr) and value.operator == '-' else value
        if isinstance(literal, LiteralExpr) and literal.type_hint == 'float':
            literal.as_double = True

    def widen_to_float(self, value, value_type, target_type) -> None:
        """An int (or byte) used as a float (Task 27.2f, user decision 2026-10-17): with
        [numbers] auto_widening = false (the default) it must fit exactly - a written number
        that doesn't is a compile error, any other value is checked while the program runs.
        With true it widens automatically, and gets a warning."""
        if not (isinstance(target_type, PrimitiveType) and isinstance(value_type, PrimitiveType)):
            return
        # An int (byte, short) as a float, or a long as a float or a double (47.1: a double
        # holds whole numbers exactly only up to 2^53)
        if not ((target_type.name == 'float' and value_type.name in ('int', 'byte', 'short', 'long'))
                or (target_type.name == 'double' and value_type.name == 'long')):
            return
        if isinstance(value, LiteralExpr) and isinstance(value.value, int):
            import struct
            code = 'f' if target_type.name == 'float' else 'd'
            exact = struct.unpack(code, struct.pack(code, float(value.value)))[0] == value.value
            if exact:
                return
            limit = '16,777,216' if target_type.name == 'float' else '9,007,199,254,740,992'
            better = ' - use a double' if target_type.name == 'float' and value_type.name != 'long' else ''
            problem = (f"{value.value} can't be stored exactly in a {target_type.name} (a "
                       f"{target_type.name} holds whole numbers exactly only up to {limit}){better}")
            if getattr(self, 'auto_widening', False):
                self.warnings.append(SemanticError(problem + " ([numbers] autoWidening = true)",
                                                   value.location))
            else:
                self.errors.append(SemanticError(
                    problem + ", or set [numbers] autoWidening = true", value.location))
            return
        if value_type.name in ('byte', 'short'):
            return                   # 0-255 and -32768...32767 always fit
        if getattr(self, 'auto_widening', False):
            limit = '16,777,216' if target_type.name == 'float' else '9,007,199,254,740,992'
            self.warnings.append(SemanticError(
                f"A{'n' if value_type.name == 'int' else ''} {value_type.name} becomes a "
                f"{target_type.name} here and may lose precision above {limit} "
                f"([numbers] autoWidening = true)", value.location))
            return
        # Checked while running: the node becomes WidenExpr(the value), in place
        import copy
        inner = copy.copy(value)
        value.__class__ = WidenExpr
        value.__dict__.clear()
        value.__dict__.update(WidenExpr(location=inner.location, operand=inner,
                                        inferred_type=target_type).__dict__)

    def is_bool_type(self, type_node: TypeNode) -> bool:
        """Check if type is bool.

        Args:
            type_node: Type to check

        Returns:
            True if bool type
        """
        return isinstance(type_node, PrimitiveType) and type_node.name == 'bool'

    def type_to_string(self, type_node: TypeNode) -> str:
        """Convert type node to string for error messages.

        Args:
            type_node: Type node

        Returns:
            String representation of type
        """
        if getattr(type_node, 'exact', False):              # `exact long` - said in messages (72.12, Q.212)
            type_node.exact = False
            try:
                return 'exact ' + self.type_to_string(type_node)
            finally:
                type_node.exact = True
        if isinstance(type_node, PrimitiveType):
            return type_node.name
        if isinstance(type_node, FunctionType):
            params = ", ".join([self.type_to_string(p) for p in type_node.parameter_types])
            ret = self.type_to_string(type_node.return_type)
            return f"({params}) -> {ret}"
        if isinstance(type_node, ArrayType) and type_node.dims:      # int[2][3], int[][] (45.12)
            return self.type_to_string(type_node.element_type) + ''.join(
                f"[{d}]" if isinstance(d, int) else '[]' for d in type_node.dims)
        if isinstance(type_node, ArrayType):
            size_str = str(type_node.size) if type_node.size is not None else ''
            return f"{self.type_to_string(type_node.element_type)}[{size_str}]"
        if isinstance(type_node, StructType) and getattr(type_node.declaration, 'generic_of', None):
            decl = type_node.declaration                    # Pair<int, string> - a generic's copy (33.2b)
            return f"{decl.generic_of}<{', '.join(decl.generic_types)}>"
        if isinstance(type_node, (StructType, EnumType, ErrorType)):
            return type_node.name
        if isinstance(type_node, ListType) and type_node.jagged:
            # a jagged array (45.15): its rows are int:[] - shown as it is written
            return f"{self.type_to_string(type_node.element_type.element_type)}:[][] (jagged)"
        if isinstance(type_node, ListType) and type_node.growable:
            return f"{self.type_to_string(type_node.element_type)}:[]"    # growable (45.3)
        if isinstance(type_node, ListType) and type_node.array_form:
            return f"{self.type_to_string(type_node.element_type)}[]"     # a heap array (45.10)
        if isinstance(type_node, ListType):
            return f"List<{self.type_to_string(type_node.element_type)}>"
        if isinstance(type_node, MapType):
            return (f"Map<{self.type_to_string(type_node.key_type)}, "
                    f"{self.type_to_string(type_node.value_type)}>")
        return "unknown"

    def struct_declaration(self, type_node: TypeNode) -> Optional[StructDecl]:
        """The StructDecl for a struct type, looked up by name (Task 18.2.1) - or None if
        the type isn't a known struct. Looked up rather than read from type_node.declaration
        so it works no matter which pass created the type node."""
        if not isinstance(type_node, StructType):
            return None
        symbol = self.symbol_table.global_scope.lookup(type_node.name)
        if symbol is not None and symbol.symbol_type == 'struct':
            return symbol.declaration
        return None

    def check_string_field_value(self, struct_name: str, field: StructField, value: ASTNode) -> None:
        """Apply the project's string-length rules to a value going into a string field
        (Task 18.2.1, [structs] in settings.toml):

        - longer than string_warn_length: kept in full, with a warning (a guideline only)

        Only a string literal's length is known at compile time. The hard limit for every
        string is [strings] max_length (Task 18.3.4b - see visit_LiteralExpr).
        """
        if not (isinstance(field.field_type, PrimitiveType) and field.field_type.name == 'string'):
            return
        if not (isinstance(value, LiteralExpr) and value.type_hint == 'string'):
            return
        length = len(value.value)
        warn_length = self.structs_config.string_warn_length
        if warn_length and length > warn_length:
            self.warnings.append(SemanticError(
                f"String for field '{field.name}' of struct '{struct_name}' has {length} "
                f"characters (the project's stringWarnLength guideline is {warn_length}) - "
                f"kept in full",
                value.location
            ))

    # ========================================================================
    # Expression Visitors
    # ========================================================================

    def visit_LoopCountExpr(self, node) -> TypeNode:
        """`loopCounter` / `loopCounter[1]` - a loop's pass count, a long (Task 61.1b, D.235)."""
        return resolve_loop_count(self, node)

    def visit_SettingExpr(self, node) -> TypeNode:
        """`Fusion.Settings.name` - a setting's value, fixed when the program is built (Task 61.4, D.232)."""
        return setting_type(self, node)

    def enter_loop(self, node) -> None:
        """A loop's body is checked: it joins the loops around (`loopCounter[i]`, D.235) - each loop an id."""
        if getattr(node, 'loop_id', None) is None:
            TypeChecker.loops_made = getattr(TypeChecker, 'loops_made', 0) + 1
            node.loop_id = TypeChecker.loops_made
        self.loop_stack = getattr(self, 'loop_stack', [])
        self.loop_stack.append(node)
        self.loop_depth = getattr(self, 'loop_depth', 0) + 1

    def leave_loop(self) -> None:
        self.loop_stack.pop()
        self.loop_depth -= 1

    def visit_LiteralExpr(self, node: LiteralExpr) -> TypeNode:
        """The type of a literal - marked `written` (a number as written goes into an `exact` type, Q.212)."""
        literal_type = self._literal_type(node)
        if node.type_hint in ('int', 'float', 'double') or getattr(node, 'suffix', None):
            literal_type.written = True
        return literal_type

    def _literal_type(self, node: LiteralExpr) -> TypeNode:
        """Return the type of a literal.

        Args:
            node: Literal expression node

        Returns:
            Type of the literal
        """
        # 19.99m money, 0.155dec decimal - the type in the value, for let / var (47.9d, D.196)
        suffix = getattr(node, 'suffix', None)
        if suffix in ('m', 'dec') and not getattr(node, 'suffix_done', False):
            node.suffix_done = True
            written = PrimitiveType(location=node.location, name=node.type_hint)
            return self.to_money(node, written) if suffix == 'm' else self.to_decimal(node, written)
        if getattr(node, 'money_literal', None) is not None:
            return PrimitiveType(location=node.location, name='money')
        if getattr(node, 'decimal_literal', None) is not None:
            return PrimitiveType(location=node.location, name='decimal')
        # Map literal type hints to actual types
        type_map = {
            'int': 'int',
            'float': 'float',
            'double': 'double',
            'string': 'string',
            'char': 'char',
            'bool': 'bool',
            'null': 'void'  # null is treated as void type
        }
        type_name = type_map.get(node.type_hint, 'void')
        if type_name == 'int' and isinstance(node.value, int) and not isinstance(node.value, bool):
            if not -2147483648 <= node.value <= 2147483647:
                # Past an int's range: a long (47.1), then an int128 and an int256 (47.7); past an
                # int256's an error, never a cut value
                for name, bits in (('long', 64), ('int128', 128), ('int256', 256)):
                    if -(1 << (bits - 1)) <= node.value < (1 << (bits - 1)):
                        return PrimitiveType(location=node.location, name=name)
                self.errors.append(SemanticError(
                    f"{node.value} doesn't fit in an int256 (the widest whole number, 256 bits)", node.location))
                return PrimitiveType(location=node.location, name='int256')
            literal_type = PrimitiveType(location=node.location, name='int')
            if 0 <= node.value <= 255:
                literal_type.fits_byte = True   # may be stored as a byte (Task 18.3.8)
            if -32768 <= node.value <= 32767:
                literal_type.fits_short = True  # may be stored as a short (47.1)
            return literal_type

        # [strings] max_length applies to source text too (Task 18.3.4b): too long is an error,
        # never a cut
        max_length = self.strings_config.max_length
        unit = self.project_unit()                                  # characters by default (D.312)
        size = self.text_size(node, unit) if node.type_hint == 'string' else 0
        if node.type_hint == 'string' and max_length is not None and size > max_length \
                and id(node) not in self.checked_literals:
            self.checked_literals.add(id(node))
            self.errors.append(SemanticError(
                f"String takes {size} {unit}, more than the project's "
                f"maxLength of {max_length} {unit} ([strings] in settings.toml)", node.location))

        # A project using ascii encoding can only hold ASCII text (Task 18.3.2b)
        if self.strings_config.encoding == 'ascii' and node.type_hint in ('string', 'char'):
            for ch in str(node.value):
                if ord(ch) > 0x7F:
                    self.errors.append(SemanticError(
                        f"{'String' if node.type_hint == 'string' else 'Char'} literal contains "
                        f"U+{ord(ch):04X}, but the project uses ascii encoding "
                        f"([strings] encoding = \"ascii\" in settings.toml)",
                        node.location))
                    break
        return PrimitiveType(location=node.location, name=type_name)

    def one_slot(self, expr):
        """A one-slot array read as its slot (D.236, Task 61.1a): `best` where a single value is
        expected becomes `best[0]` - an array of one dimension written `int[1]`. Reading only: a
        write still needs [0]. Anything else comes back unchanged."""
        if not isinstance(expr, IdentifierExpr):
            return expr
        symbol = self.symbol_table.lookup(expr.name)
        data_type = getattr(symbol, 'data_type', None) if symbol else None
        if isinstance(data_type, ArrayType) and data_type.one_slot and data_type.size == 1 \
                and not data_type.dims and not data_type.growable:
            return IndexExpr(location=expr.location, array=expr,
                             index=LiteralExpr(location=expr.location, value=0, type_hint='int'))
        return expr

    @staticmethod
    def takes_value(type_node) -> bool:
        """A single value is expected here - not an array or a collection (D.236)."""
        return type_node is not None and not isinstance(type_node, (ArrayType, ListType, MapType))

    def visit_IdentifierExpr(self, node: IdentifierExpr) -> TypeNode:
        """Look up identifier type in symbol table.

        Args:
            node: Identifier expression node

        Returns:
            Type of the identifier (void if undefined for error recovery)
        """
        if getattr(node, 'bare_enum', False) and self.symbol_table.lookup(node.name) is None:
            return self.enum_value_alone(node)             # OK alone - write Status.OK (D.199)
        symbol = self.scoped_lookup(node)
        if not symbol:
            self.errors.append(SemanticError(
                f"Undefined variable: '{node.name}'",
                node.location, fix=spelling_from(self.symbol_table, node.name)
            ))
            return PrimitiveType(location=node.location, name='void')

        if symbol.symbol_type == 'struct':
            self.errors.append(SemanticError(
                f"'{node.name}' is a struct type, not a value - create one with "
                f"{node.name}(...)",
                node.location
            ))
            return PrimitiveType(location=node.location, name='void')

        # A named function used as a value, e.g. apply(tripler, 5) (Task 18.1.3)
        if symbol.symbol_type == 'function':
            if not isinstance(symbol.declaration, FunctionDecl):
                self.errors.append(SemanticError(
                    f"Built-in function '{node.name}' can't be used as a value",
                    node.location
                ))
            elif any(isinstance(p.param_type, ArrayType) for p in symbol.declaration.parameters):
                self.errors.append(SemanticError(
                    f"Function '{node.name}' has array parameters, so it can't be used as a "
                    f"value yet",
                    node.location
                ))
            elif isinstance(symbol.declaration.return_type, ArrayType):
                self.errors.append(SemanticError(
                    f"Function '{node.name}' returns an array, so it can't be used as a "
                    f"value yet",
                    node.location
                ))
        self._check_static_access(node.name, symbol, node.location)
        if symbol.data_type is None:
            # a let / var whose first value comes later (Task 46.1)
            self.errors.append(SemanticError(not_yet_set(node.name), node.location))
            return PrimitiveType(location=node.location, name='void')
        return symbol.data_type

    def _check_function_type_supported(self, type_node: TypeNode, location) -> None:
        """Reject function types v1 can't lower to C (Task 18.1.3): an array parameter
        needs a hidden length argument, which a plain function value can't carry yet."""
        if isinstance(type_node, FunctionType):
            for param_type in type_node.parameter_types:
                if isinstance(param_type, ArrayType):
                    self.errors.append(SemanticError(
                        "Function types can't have array parameters yet",
                        location
                    ))
                self._check_function_type_supported(param_type, location)
            if isinstance(type_node.return_type, ArrayType):
                self.errors.append(SemanticError(
                    "Function types can't return arrays yet",
                    location
                ))
            self._check_function_type_supported(type_node.return_type, location)

    def visit_BinaryExpr(self, node: BinaryExpr) -> TypeNode:
        """Check binary operation type compatibility.

        Args:
            node: Binary expression node

        Returns:
            Result type of the binary operation
        """
        node.unchecked = self.unchecked_depth > 0     # wraps instead of checking (27.2d)
        if not isinstance(node.left, ArrayLiteralExpr) and not isinstance(node.right, ArrayLiteralExpr):
            node.left = self.one_slot(node.left)       # best + 1 - a one-slot array's slot (D.236)
            node.right = self.one_slot(node.right)
        # In a comparison a literal takes the other side's type: xs == [1, 2] (Task 18.5.1)
        if node.operator in ('==', '!=', '===', '!==') and isinstance(node.left, ArrayLiteralExpr) \
                and not isinstance(node.right, ArrayLiteralExpr):
            right_type = self.visit(node.right)
            left_type = self._visit_value_for(right_type, node.left)
        elif node.operator in ('==', '!=', '===', '!=='):
            left_type = self.visit(node.left)
            self.comparing = True                          # 'a' == "ab" stays a char and a string (71.2f)
            try:
                right_type = self._visit_value_for(left_type, node.right)
            finally:
                self.comparing = False
        elif node.operator == '+' and isinstance(node.right, ArrayLiteralExpr) \
                and not isinstance(node.left, ArrayLiteralExpr):
            left_type = self.visit(node.left)              # xs + [3]: the literal a List too (45.4)
            right_type = (self._visit_value_for(left_type, node.right) if isinstance(left_type, ListType)
                          and not left_type.array_form else self.visit(node.right))
        elif node.operator == '+' and isinstance(node.left, ArrayLiteralExpr) \
                and not isinstance(node.right, ArrayLiteralExpr):
            right_type = self.visit(node.right)
            left_type = (self._visit_value_for(right_type, node.left) if isinstance(right_type, ListType)
                         and not right_type.array_form else self.visit(node.left))
        else:
            left_type = self.visit(node.left)
            right_type = self.visit(node.right)

        if node.operator == '+':
            combined = self.combine_type(node, left_type, right_type)     # a + b + c (45.4)
            if combined is not None:
                return combined

        # Joining strings (Task 18.3.2): string + string, string + char, char + string.
        # Numbers are joined with interpolation instead ("{a}{b}") - never `"1" + 1`
        if node.operator == '+' and (self._is_string_type(left_type) or self._is_string_type(right_type)):
            joinable = ('string', 'char')
            for operand, operand_type in ((node.left, left_type), (node.right, right_type)):
                if not (isinstance(operand_type, PrimitiveType) and operand_type.name in joinable):
                    self.errors.append(SemanticError(
                        f"Can't join a string and {self.type_to_string(operand_type)} with '+' - "
                        f"use interpolation instead, e.g. \"{{name}}{{count}}\"",
                        operand.location
                    ))
            return PrimitiveType(location=node.location, name='string')

        # Joining bytes (Task 18.3.8): bytes + bytes, bytes + byte (append), byte + bytes
        if node.operator == '+' and (self._is_bytes_type(left_type) or self._is_bytes_type(right_type)):
            byte = PrimitiveType(location=node.location, name='byte')
            for operand, operand_type in ((node.left, left_type), (node.right, right_type)):
                if not (self._is_bytes_type(operand_type) or self.types_compatible(byte, operand_type)):
                    self.errors.append(SemanticError(
                        f"Can't join bytes and {self.type_to_string(operand_type)} with '+' - "
                        f"use toBytes(...) first, or toByte(n) for a single byte",
                        operand.location))
            return PrimitiveType(location=node.location, name='bytes')

        if node.operator == '**':
            return self.power_type(node, left_type, right_type)

        # An int beside a float becomes a float (Task 27.2f)
        if node.operator in ('+', '-', '*', '/', '%', '<', '>', '<=', '>=', '==', '!='):
            self.widen_to_float(node.left, left_type, right_type)
            self.widen_to_float(node.right, right_type, left_type)
            # money (47.2): its own rules - + - * and comparing; the currencies checked while running
            if 'money' in (getattr(left_type, 'name', None), getattr(right_type, 'name', None)):
                return self.money_operation(node, left_type, right_type)
            # A decimal beside a written number or a whole number: the other side becomes a decimal (47.8)
            if 'decimal' in (getattr(left_type, 'name', None), getattr(right_type, 'name', None)):
                left_type = self.to_decimal(node.left, left_type)
                right_type = self.to_decimal(node.right, right_type)
                if node.operator == '%':
                    self.errors.append(SemanticError(
                        "'%' isn't defined on a decimal - divide(a, b, places) or round(x, places)", node.location))
            # An int128 / int256 beside a float or double: more digits than a double holds (47.7)
            names = {getattr(left_type, 'name', None), getattr(right_type, 'name', None)}
            wide = names & {'int128', 'int256'}
            if wide and names & {'float', 'double'}:
                self.errors.append(SemanticError(
                    f"An {sorted(wide)[0]} and a {sorted(names & {'float', 'double'})[0]} can't be mixed - "
                    f"the {sorted(wide)[0]} holds more digits than a double keeps; convert one first",
                    node.location))
            # A written number beside a double is a double - d + 0.1, d > 0.49 - not the float 0.1f
            if 'double' in names:
                self.written_as_double(node.left)
                self.written_as_double(node.right)

        # Arithmetic operators: int/float/double + int/float/double
        if node.operator in ['+', '-', '*', '/', '%']:
            if not self.is_numeric_type(left_type):
                self.errors.append(SemanticError(
                    f"Left operand of '{node.operator}' must be numeric, got {self.type_to_string(left_type)}",
                    node.left.location
                ))
            if not self.is_numeric_type(right_type):
                self.errors.append(SemanticError(
                    f"Right operand of '{node.operator}' must be numeric, got {self.type_to_string(right_type)}",
                    node.right.location
                ))
            # Result type is the wider of the two
            return self.get_wider_type(left_type, right_type)

        # Equality operators (Task 18.3.5): ==, !=, ===, !==
        if node.operator in ['==', '!=', '===', '!==']:
            self._check_equality(node, left_type, right_type)
            return PrimitiveType(location=node.location, name='bool')

        # Comparison operators: comparable types -> bool
        if node.operator in ['<', '>', '<=', '>=']:
            if self._is_string_type(left_type) and self._is_string_type(right_type):
                pass  # strings order alphabetically (Task 18.3.1)
            else:
                # For ordering comparisons, require numeric types (or two strings)
                if not self.is_numeric_type(left_type):
                    self.errors.append(SemanticError(
                        f"Left operand of '{node.operator}' must be numeric, got {self.type_to_string(left_type)}",
                        node.left.location
                    ))
                if not self.is_numeric_type(right_type):
                    self.errors.append(SemanticError(
                        f"Right operand of '{node.operator}' must be numeric, got {self.type_to_string(right_type)}",
                        node.right.location
                    ))
            return PrimitiveType(location=node.location, name='bool')

        # Logical operators: bool and bool -> bool
        if node.operator in ['and', 'or', '&&', '||']:
            # `err and ...` - an Error means "there is an error" (Task 26)
            if isinstance(left_type, ErrorType):
                node.left = ErrorActiveExpr(location=node.left.location, operand=node.left)
                left_type = self.visit(node.left)
            if isinstance(right_type, ErrorType):
                node.right = ErrorActiveExpr(location=node.right.location, operand=node.right)
                right_type = self.visit(node.right)
            if not self.is_bool_type(left_type):
                self.errors.append(SemanticError(
                    f"Left operand of '{node.operator}' must be bool, got {self.type_to_string(left_type)}",
                    node.left.location
                ))
            if not self.is_bool_type(right_type):
                self.errors.append(SemanticError(
                    f"Right operand of '{node.operator}' must be bool, got {self.type_to_string(right_type)}",
                    node.right.location
                ))
            return PrimitiveType(location=node.location, name='bool')

        # Unknown operator - return void for error recovery
        return PrimitiveType(location=node.location, name='void')

    # The named special values of the decimal number types (47.9e): MAX the largest, MIN the most negative (as C#),
    # EPSILON the gap between 1 and the next number (C's DBL_EPSILON), INFINITY and NAN - never written as numbers
    NUMBER_CONSTANTS = {'Double': 'double', 'Float': 'float'}
    NUMBER_CONSTANT_NAMES = ('MAX', 'MIN', 'EPSILON', 'INFINITY', 'NAN')

    def number_constant(self, node) -> TypeNode:
        kind = self.NUMBER_CONSTANTS[node.object.name]
        if node.member not in self.NUMBER_CONSTANT_NAMES:
            self.errors.append(SemanticError(
                f"{node.object.name} has no value '{node.member}' - it has {', '.join(self.NUMBER_CONSTANT_NAMES)}",
                node.location))
            return PrimitiveType(location=node.location, name='void')
        node.number_constant = (kind, node.member)
        return PrimitiveType(location=node.location, name=kind)

    def scoped_lookup(self, node):
        """The symbol a name means (47.12, D.200): `::total` - the module's; `total` - the nearest. A local that hides
        a module variable is marked `local_shadow`, so the C uses the local's name, not the module's."""
        if getattr(node, 'module_scope', False):
            return self.symbol_table.global_scope.lookup(node.name)
        symbol = self.symbol_table.lookup(node.name)
        if symbol is not None and not getattr(symbol, 'module_variable', False):
            outer = self.symbol_table.global_scope.lookup(node.name)
            if outer is not None and getattr(outer, 'module_variable', False):
                node.local_shadow = True
        return symbol

    def user_method(self, name: str, receiver_type: TypeNode):
        """The program's own function `name` when it can be called as a method on a value of
        receiver_type (Task 44.2): its first parameter takes that value. Otherwise None."""
        symbol = self.symbol_table.global_scope.lookup(name)
        decl = getattr(symbol, 'declaration', None) if symbol is not None else None
        if symbol is None or symbol.symbol_type != 'function' or not isinstance(decl, FunctionDecl) \
                or not decl.parameters:
            return None
        first = decl.parameters[0].param_type
        if self.types_compatible(first, receiver_type) or self.parent_path(receiver_type, first):
            return decl
        return None

    def _call_as_function(self, node: CallExpr, receiver) -> None:
        """`x.f(a)` -> `f(x, a)` for the program's own function f (Task 44.2) - checked from
        here on as the ordinary call it is; the receiver is passed first."""
        node.callee = IdentifierExpr(location=node.callee.location, name=node.callee.member)
        node.arguments = [receiver] + list(node.arguments)

    def _rewrite_method_call(self, node: CallExpr) -> Optional[str]:
        """Turn a method call on a built-in type into the built-in call (Task 18.3.7):
        `x.f(a)` -> `f(x, a)`, `String.f(a)` -> `f(a)`. Leaves a call through a struct's
        function-valued field (`p.callback(1)`) alone. Returns an error message, or None."""
        member, receiver = node.callee.member, node.callee.object
        builtins = self.symbol_table.builtin_symbols
        static_class = None
        if isinstance(receiver, IdentifierExpr) and receiver.name in TYPE_CLASSES \
                and self.symbol_table.lookup(receiver.name) is None:
            static_class = receiver.name
            receiver_type = PrimitiveType(location=receiver.location, name=TYPE_CLASSES[static_class])
        else:
            receiver_type = self.visit(receiver)
            self.checked_receivers[id(receiver)] = receiver_type   # checked once, not again
            # A struct's own method (Task 32.1) comes first: p.move(1, 2) is
            # Point.move(p, 1, 2), with p passed by reference as `this`
            struct = self.struct_declaration(receiver_type)
            method = next((m for m in getattr(struct, 'methods', None) or []
                           if getattr(m, 'method_name', None) == member), None)
            inherited = self.inherited_method(receiver, struct, member) \
                if method is None and getattr(struct, 'parent', None) else None
            if inherited is not None:
                receiver, struct, method = inherited     # e.greet() is Person.greet(e.Person)
            if method is None and getattr(struct, 'inherited', None):
                method = struct.inherited.get(member)   # a parent class's function (32.7)
            owner = getattr(method, 'method_of', None) or getattr(struct, 'name', None)
            if method is not None and not self.member_owner_ok(method, owner):
                self.checked_receivers.pop(id(receiver), None)
                if getattr(method, 'is_protected', False):
                    return (f"Function '{member}' of class '{owner}' is protected - only "
                            f"{owner} and the classes that inherit it can call it")
                return (f"Function '{member}' of class '{owner}' is private - only "
                        f"{owner}'s own functions can call it")
            if method is not None and getattr(method, 'is_internal', False) \
                    and not self.same_place(struct):
                self.checked_receivers.pop(id(receiver), None)
                return self.internal_text(f"Function '{member}' of class '{struct.name}'", struct)
            if method is not None:
                if getattr(method, 'changes_this', False) and not struct.is_class:
                    root = self._root_variable(receiver)
                    symbol = self.symbol_table.lookup(root.name) if root is not None else None
                    if self._is_fixed(symbol, root.name):
                        self.checked_receivers.pop(id(receiver), None)
                        return (f"Method '{member}' changes the {struct.name} - '{root.name}' "
                                f"is a constant")
                # a virtual function: through its look-up, so the object's own runs (32.7)
                called = getattr(method, 'virtual_dispatcher', None) or method
                node.callee = IdentifierExpr(location=node.callee.location, name=called.name)
                node.arguments = [receiver] + list(node.arguments)
                node.struct_method = True     # (not is_method - that means a built-in)
                return None
            # The program's own function, called as a method (Task 44.2): x.f(a) is f(x, a).
            # A List / Map method (checked before this) and an enum's own toString / toInt come
            # first; like a plain call, it replaces a library function of the same name. (A
            # struct field can't hold a function, so a field never competes)
            if self.user_method(member, receiver_type) is not None \
                    and not (isinstance(receiver_type, EnumType) and member in ENUM_METHODS):
                self._call_as_function(node, receiver)
                return None
            if isinstance(receiver_type, EnumType):
                decl = receiver_type.declaration
                own = next((m for m in getattr(decl, 'methods', None) or [] if m.method_name == member), None)
                if own is not None:              # p.gravity(80) is Planet.gravity(p, 80) (47.3, D.192)
                    node.callee = IdentifierExpr(location=node.callee.location, name=own.name)
                    node.arguments = [receiver] + list(node.arguments)
                    node.struct_method = True
                    return None
                # An enum value's methods: c.toString(), c.toInt(), c.value() - its id (Task 25.2, 47.3)
                if member not in ENUM_METHODS:
                    self.checked_receivers.pop(id(receiver), None)
                    return (f"An enum value has no method '{member}' (it has "
                            f"{', '.join(ENUM_METHODS + tuple(m.method_name for m in getattr(decl, 'methods', None) or []))})")
                node.callee = IdentifierExpr(location=node.callee.location,
                                             name='toInt' if member == 'value' else member)
                node.arguments = [receiver] + list(node.arguments)
                node.is_method = True
                return None
            if not isinstance(receiver_type, PrimitiveType) or receiver_type.name == 'void':
                return None   # a struct field holding a function, or an earlier error
        class_name = next((c for c, t in TYPE_CLASSES.items() if t == receiver_type.name), None)
        if class_name is None or member in NOT_METHODS or member not in builtins \
                or not self._is_class_member(class_name, receiver_type, member, static_class is not None):
            self.checked_receivers.pop(id(receiver), None)
            return f"{class_name or self.type_to_string(receiver_type)} has no method '{member}'"
        node.callee = IdentifierExpr(location=node.callee.location, name=member)
        if static_class is None:
            node.arguments = [receiver] + list(node.arguments)
        node.is_method = True
        return None

    def _is_class_member(self, class_name: str, receiver_type: TypeNode, member: str,
                         static: bool) -> bool:
        """A built-in belongs to a type's class when it takes that type first (len and
        toString take any value), or - called through the class - is one of its statics."""
        # A static that makes a value of its class (Char.fromCharCode, Int.parseInt) belongs to
        # that class only - not Int.fromCharCode or 65.fromCharCode(). toBytes is both a
        # Bytes static and a method of the types it converts
        owner = next((c for c, members in CLASS_STATICS.items()
                      if member in members and member != 'toBytes'), None)
        if owner is not None:
            return static and owner == class_name
        if static and member in CLASS_STATICS.get(class_name, ()):
            return True
        if member == 'toString':
            return True
        if member == 'len':
            return receiver_type.name in ('string', 'bytes')
        if member in FLEXIBLE_FIRST_ARG:
            return receiver_type.name in FLEXIBLE_FIRST_ARG[member] or (
                receiver_type.name == 'byte' and 'int' in FLEXIBLE_FIRST_ARG[member])
        if member in getattr(self.symbol_table, 'bytes_overloads', {}) and receiver_type.name == 'bytes':
            return True
        params = self.symbol_table.builtin_symbols[member].data_type.parameter_types
        if not params:
            return False
        first = params[0]
        if isinstance(first, PrimitiveType) and first.name == receiver_type.name:
            return True
        # A number type's own conversions: Int has formatNumber (it takes a double)
        return receiver_type.name in ('int', 'byte', 'float') and self.types_compatible(first, receiver_type) \
            and isinstance(first, PrimitiveType) and first.name in ('double', 'float')

    _NUMBER_TYPES = ('int', 'float', 'double', 'byte', 'short', 'long', 'int128', 'int256', 'decimal')

    def _check_equality(self, node: BinaryExpr, left_type: TypeNode, right_type: TypeNode) -> None:
        """The equality operators (Task 18.3.5, user decisions 2026-10-07):

        - `==` / `!=` compare values, across types only through a small fixed table (see
          `_equality_problem`); any other pair is an error
        - `===` / `!==` also compare the type: on two different types the result is always
          the same, so it's a warning, and the node is marked `never_equal` for the generator
        """
        if self._is_void(left_type) or self._is_void(right_type):
            return  # an error was already reported for an operand
        if getattr(left_type, 'dims', None) or getattr(right_type, 'dims', None):
            self.check_many_dims_equality(node, left_type, right_type)     # many dimensions (45.12c)
            return
        if getattr(left_type, 'jagged', False) or getattr(right_type, 'jagged', False):
            self.errors.append(SemanticError(
                "Comparing jagged arrays comes later - compare them row by row", node.location))   # 45.15
            return
        strict = node.operator in ('===', '!==')
        if strict and not self._same_type_for_strict(left_type, right_type):
            node.never_equal = True
            always = 'false' if node.operator == '===' else 'true'
            self.warnings.append(SemanticError(
                f"'{node.operator}' is always {always} here: "
                f"{self.type_to_string(left_type)} and {self.type_to_string(right_type)} are "
                f"different types (use '==' to compare values across types)",
                node.location
            ))
            return
        problem = self._equality_problem(left_type, right_type)
        if problem:
            self.errors.append(SemanticError(
                f"Can't compare {self.type_to_string(left_type)} with "
                f"{self.type_to_string(right_type)} using '{node.operator}': {problem}",
                node.location
            ))

    @staticmethod
    def _is_void(type_node: TypeNode) -> bool:
        return isinstance(type_node, PrimitiveType) and type_node.name == 'void'

    def _same_type_for_strict(self, left: TypeNode, right: TypeNode) -> bool:
        """Same type for `===`: arrays only need the same element type - their sizes are
        compared when the program runs, like their elements."""
        if isinstance(left, ArrayType) and isinstance(right, ArrayType):
            return self._same_type_for_strict(left.element_type, right.element_type)
        return self.types_equal(left, right)

    def _equality_problem(self, left: TypeNode, right: TypeNode) -> Optional[str]:
        """None when `==` can compare the two types, else the reason it can't. Across types
        only: a number and text (numeric text equals the number), a char and a string (a
        one-character string equals the char), int / float / double by value. Never
        "truthiness": a bool only equals a bool."""
        if isinstance(left, PrimitiveType) and isinstance(right, PrimitiveType):
            names = (left.name, right.name)
            if all(n in self._NUMBER_TYPES for n in names):
                return None
            if left.name == right.name and left.name in ('string', 'char', 'bool', 'bytes'):
                return None
            if set(names) == {'string', 'char'}:
                return None
            if 'string' in names and any(n in self._NUMBER_TYPES for n in names):
                return None
            if 'bool' in names:
                return "a bool only equals a bool (no truthiness)"
            return "these types never compare equal - convert one first"
        if isinstance(left, MapType) and isinstance(right, MapType):
            # Maps: the same keys with equal values, in any order (Task 18.5.2)
            if not self.types_equal(left.key_type, right.key_type):
                return "their keys are different types"
            problem = self._equality_problem(left.value_type, right.value_type)
            return f"their values can't be compared ({problem})" if problem else None
        if isinstance(left, ListType) and isinstance(right, ListType):
            # Lists: element by element, same length (Task 18.5.1)
            problem = self._equality_problem(left.element_type, right.element_type)
            return f"their elements can't be compared ({problem})" if problem else None
        if isinstance(left, ArrayType) and isinstance(right, ArrayType):
            if isinstance(left.element_type, ArrayType) or isinstance(right.element_type, ArrayType):
                return "arrays of arrays can't be compared yet"
            problem = self._equality_problem(left.element_type, right.element_type)
            return f"their elements can't be compared ({problem})" if problem else None
        if isinstance(left, StructType) and isinstance(right, StructType):
            left_struct, right_struct = self.struct_declaration(left), self.struct_declaration(right)
            if left_struct is None or right_struct is None:
                return "unknown struct"
            if [f.name for f in left_struct.fields] != [f.name for f in right_struct.fields]:
                return (f"structs {left_struct.name} and {right_struct.name} have different "
                        f"fields - they compare only with the same field names in the same order")
            for left_field, right_field in zip(left_struct.fields, right_struct.fields):
                problem = self._equality_problem(left_field.field_type, right_field.field_type)
                if problem:
                    return f"field '{left_field.name}' can't be compared ({problem})"
            return None
        if isinstance(left, EnumType) or isinstance(right, EnumType):
            # Enums: only values of the same enum (Task 25.2) - toInt() for the number
            if isinstance(left, EnumType) and isinstance(right, EnumType) and left.name != right.name:
                from .enum_parents import enum_extends          # a parent and its child compare (71.3)
                l_decl, r_decl = getattr(left, 'declaration', None), getattr(right, 'declaration', None)
                if l_decl is not None and r_decl is not None and \
                        (enum_extends(l_decl, r_decl) or enum_extends(r_decl, l_decl)):
                    return None
            if isinstance(left, EnumType) and isinstance(right, EnumType) and left.name == right.name:
                # The data too (Task 25.4) - an enum inside itself (25.5) is checked once
                checking = self.__dict__.setdefault('_enums_being_compared', set())
                if left.name in checking:
                    return None
                checking.add(left.name)
                try:
                    for variant in left.declaration.variants:
                        for f in variant.fields:
                            problem = self._equality_problem(f.field_type, f.field_type)
                            if problem:
                                return f"field '{f.name}' of '{variant.name}' can't be compared ({problem})"
                finally:
                    checking.discard(left.name)
                return None
            return "an enum value only equals a value of the same enum (use toInt() for its number)"
        if isinstance(left, FunctionType) or isinstance(right, FunctionType):
            return "functions can't be compared"
        return "these types never compare equal"

    def visit_IsNullExpr(self, node) -> TypeNode:
        """`x == null`, `x is null`, `x?.null` (Task 30.11). Only an enum can be null today
        (class objects with Task 32); on anything else the answer is always the same - a
        warning, not an error, since a library may still hand over a null one day."""
        node.operand = self.one_slot(node.operand)          # one?.size - its slot (D.236)
        operand_type = self.visit(node.operand)
        if isinstance(node.operand, LiteralExpr) and node.operand.type_hint == 'null':
            node.both_null = True                 # `null == null` - true (Task 32.2g)
            return PrimitiveType(location=node.location, name='bool')
        node.can_be_null = (isinstance(operand_type, EnumType) and not is_default_enum(operand_type)) or (
            self.is_class(operand_type) and not self.is_default_type(operand_type)) or (   # 32.5b
            # a string, List or Map from an Iterator's next() past the end (D.094)
            isinstance(operand_type, (ListType, MapType))
            or (isinstance(operand_type, PrimitiveType) and operand_type.name == 'string'))
        if getattr(node, 'from_guard', False) and (
                isinstance(operand_type, (ListType, MapType, ArrayType))
                or (isinstance(operand_type, PrimitiveType) and operand_type.name == 'string')):
            node.can_be_null = False               # 52.13: never null (D.138) - ?. does nothing
            self.warnings.append(SemanticError(
                f"A {self.type_to_string(operand_type)} is never null - '?.' / '??' does nothing "
                f"here (D.138)", node.location))
            return PrimitiveType(location=node.location, name='bool')
        if not node.can_be_null and not (isinstance(operand_type, PrimitiveType)
                                         and operand_type.name == 'void'):
            self.warnings.append(SemanticError(
                f"A {self.type_to_string(operand_type)} is never null - this test is always "
                f"{'true' if node.negated else 'false'}", node.location))
        return PrimitiveType(location=node.location, name='bool')

    def is_descendant(self, actual, expected) -> bool:
        """A class value of `actual` can be used as the class `expected` (Task 32.7)."""
        target = self.struct_declaration(expected)
        if not getattr(target, 'is_class', False) or target.is_interface:
            return False
        return target.name in getattr(self.struct_declaration(actual), 'ancestors', ())

    def member_owner_ok(self, member, owner_name: str) -> bool:
        """private: the class that declared it; protected: that class and its children
        (Task 32.7)."""
        here = getattr(self, 'current_class', None)
        if getattr(member, 'is_protected', False):
            decl = self.struct_named(here) if here else None
            return here == owner_name or owner_name in getattr(decl, 'ancestors', ())
        if getattr(member, 'is_private', False):
            return here == owner_name
        return True

    def is_default_type(self, type_node) -> bool:
        """A class implementing Default - its variables are never null (Task 32.5b)."""
        decl = self.struct_declaration(type_node)
        return not getattr(decl, 'is_interface', True) and 'Default' in getattr(decl, 'all_interfaces', ())

    def _super_call(self, node, parent) -> TypeNode:
        """super(...) (Task 32.7): the parent constructor the arguments choose, run on this
        object - its code as `Employee.init(this, ...)`."""
        made = self.choose_constructor(node, parent)
        void = PrimitiveType(location=node.location, name='void')
        if made is None:
            return void
        if getattr(made, 'is_private', False):
            self.errors.append(SemanticError(f"The constructor of class '{parent.name}' is "
                                              f"private - a class can't inherit with it", node.location))
            return void
        if getattr(made, 'init', None) is None:
            self.errors.append(SemanticError(f"super(...) can't use a constructor of "
                                              f"{parent.name} that starts with this(...) - not yet",
                                              node.location))
            return void
        node.super_call = False
        node.callee = IdentifierExpr(location=node.location, name=made.init.name)
        node.arguments = [IdentifierExpr(location=node.location, name='this')] + list(node.arguments)
        node.resolved_arguments = None
        return self.visit_CallExpr(node)

    def implements_interface(self, actual, expected) -> bool:
        """An object of `actual` (a class or an interface) can be used as the interface
        `expected` (Task 32.5a)."""
        target = self.struct_declaration(expected)
        if not getattr(target, 'is_interface', False):
            return False
        from .interfaces import implements
        return implements(self.struct_declaration(actual), target.name)

    def _object_kind(self, type_node) -> str:
        """'interface', 'class', or '' for anything that isn't an object."""
        decl = self.struct_declaration(type_node)
        if getattr(decl, 'is_interface', False):
            return 'interface'
        return 'class' if getattr(decl, 'is_class', False) else ''

    def _may_be(self, operand_type, target) -> str:
        """Can a value of operand_type be a target? 'always', 'maybe' (checked while the
        program runs) or 'never' (Task 32.5a)."""
        if self.types_equal(target, operand_type) or self.implements_interface(operand_type, target):
            return 'always'
        target_kind, operand_kind = self._object_kind(target), self._object_kind(operand_type)
        if target_kind == 'class' and operand_kind == 'class' and self.is_descendant(operand_type, target):
            return 'always'                 # a Manager is always an Employee (32.7; found with 33.3b)
        if target_kind == 'interface' and operand_kind == 'interface':
            return 'maybe'                  # some class may implement both
        if target_kind == 'class' and operand_kind == 'interface':
            return 'maybe' if self.implements_interface(target, operand_type) else 'never'
        if target_kind == 'class' and operand_kind == 'class' and self.is_descendant(target, operand_type):
            return 'maybe'                  # an Employee that may be a Manager (32.7)
        if target_kind == 'interface' and operand_kind == 'class':
            decl = self.struct_declaration(operand_type)
            children = [d for d in self._all_classes() if decl.name in getattr(d, 'ancestors', ())]
            if any_of(self.implements_interface(StructType(location=d.location, name=d.name), target)
                   for d in children):
                return 'maybe'              # a child of it implements it (32.7)
        return 'never'

    def _all_classes(self):
        return [s.declaration for s in self.symbol_table.global_scope.symbols.values()
                if s.symbol_type == 'struct' and getattr(s.declaration, 'is_class', False)
                and not s.declaration.is_interface]

    def visit_CastExpr(self, node) -> TypeNode:
        """`(Shape)aCircle` (Task 32.5a, D.082): to what the value always is - no check; to what
        it may be (an interface back to its class) - a CastError while running when it isn't;
        to what it never is - a compile error (D.086)."""
        operand_type = self.visit(node.operand)
        target = node.target
        if not self._object_kind(target) or not self._object_kind(operand_type):
            if isinstance(target, PrimitiveType) and self.is_numeric_type(operand_type):
                self.errors.append(SemanticError(
                    f"A cast between numbers comes later - use to{target.name.capitalize()}(x) for now",
                    node.location))
            else:
                self.errors.append(SemanticError(
                    f"Can't cast a {self.type_to_string(operand_type)} to "
                    f"{self.type_to_string(target)} - a cast changes an object's type only "
                    f"(to an interface it implements, or back to its class)", node.location))
            return target
        answer = self._may_be(operand_type, target)
        if answer == 'never':
            self.errors.append(SemanticError(
                f"A {self.type_to_string(operand_type)} is never a {self.type_to_string(target)} - "
                f"the cast would always fail", node.location))
        node.checked = answer == 'maybe'
        return target

    def visit_IsTypeExpr(self, node) -> TypeNode:
        """`x is Circle`, `x is not Shape` (Task 32.5a): what an object is while the program
        runs; a null is false."""
        operand_type = self.visit(node.operand)
        if not self._object_kind(operand_type):
            self.errors.append(SemanticError(
                f"Only an object has a type to test - a {self.type_to_string(operand_type)} is "
                f"always a {self.type_to_string(operand_type)}", node.location))
        elif not self._object_kind(node.target):
            self.errors.append(SemanticError(
                f"'is' tests for a class or an interface - {self.type_to_string(node.target)} is "
                f"neither", node.location))
        elif self._may_be(operand_type, node.target) == 'never':
            self.errors.append(SemanticError(
                f"A {self.type_to_string(operand_type)} is never a "
                f"{self.type_to_string(node.target)} - this test is always "
                f"{'true' if node.negated else 'false'}", node.location))
        return PrimitiveType(location=node.location, name='bool')

    def visit_ConditionalExpr(self, node: ConditionalExpr) -> TypeNode:
        """`(c) ? a : b` (Task 30.7): the condition is a bool, and both values have one type -
        the result's. An array can't be one of the values yet (an array is returned inside a
        hidden struct in C)."""
        condition_type = self.visit(node.condition)
        if not self.is_bool_type(condition_type):
            self.errors.append(SemanticError(
                f"The condition of '? :' must be bool, got {self.type_to_string(condition_type)}",
                node.condition.location))
        then_type = self.visit(node.then_value)
        else_type = self._visit_value_for(then_type, node.else_value)
        if isinstance(then_type, ArrayType) or isinstance(else_type, ArrayType):
            self.errors.append(SemanticError(
                "'? :' can't give an array yet - use an if / else", node.location))
            return then_type
        if not (self.types_compatible(then_type, else_type) and self.types_compatible(else_type, then_type)):
            self.errors.append(SemanticError(
                f"The two values of '? :' must have the same type, got "
                f"{self.type_to_string(then_type)} and {self.type_to_string(else_type)}",
                node.location))
        return then_type

    def visit_FallbackExpr(self, node) -> TypeNode:
        """`loadConfig("x") ? defaults` (67.3, D.269): the call's value, or the default when it failed - one
        type; the call must give a value. Allowed only with [errors] fallback (error_rules)."""
        call_type = self.visit(node.call)
        if call_type is None or (isinstance(call_type, PrimitiveType) and call_type.name == 'void'):
            self.errors.append(SemanticError(
                "'? value' after a call that gives nothing - there is no value to replace", node.location,
                fix="call it on its own, or capture its error: 'Error e = f()'"))
            self.visit(node.default)
            return call_type
        default_type = self._visit_value_for(call_type, node.default)
        if isinstance(call_type, ArrayType):
            self.errors.append(SemanticError(
                "'? value' can't give an array yet - capture the error: 'T[] a, Error e = f()'", node.location))
        elif not self.types_compatible(call_type, default_type):
            self.errors.append(SemanticError(
                f"The default after '?' must be a {self.type_to_string(call_type)} - what the call gives - got "
                f"{self.type_to_string(default_type)}", node.default.location))
        return call_type

    def visit_UnaryExpr(self, node: UnaryExpr) -> TypeNode:
        """Check unary operation type.

        Args:
            node: Unary expression node

        Returns:
            Result type of the unary operation
        """
        node.operand = self.one_slot(node.operand)        # -best (D.236)
        operand = node.operand
        if node.operator == '-' and isinstance(operand, LiteralExpr) and operand.type_hint == 'int' \
                and isinstance(operand.value, int) and not isinstance(operand.value, bool):
            # A minus on a written whole number is part of the number (47.1): -9223372036854775808 is
            # a long, -2147483648 an int, -32768 fits a short
            negated = LiteralExpr(location=node.location, value=-operand.value, type_hint='int')
            result = self.visit(negated)
            operand.inferred_type = result
            node.negated_literal = -operand.value
            node.unchecked = self.unchecked_depth > 0
            return result
        operand_type = self.visit(node.operand)
        node.unchecked = self.unchecked_depth > 0     # Task 27.2d

        if node.operator == '-':
            if getattr(operand_type, 'name', None) == 'money':
                return operand_type                          # -m (47.2)
            if not self.is_numeric_type(operand_type):
                self.errors.append(SemanticError(
                    f"Unary minus requires numeric type, got {self.type_to_string(operand_type)}",
                    node.operand.location
                ))
            if isinstance(operand_type, PrimitiveType):
                # A fresh type: -1 is not a byte literal (Task 18.3.8), and -byte is an int
                name = 'int' if operand_type.name == 'byte' else operand_type.name
                return PrimitiveType(location=node.location, name=name)
            return operand_type

        if node.operator in ['not', '!']:
            if isinstance(operand_type, ErrorType):           # `not err` (Task 26)
                node.operand = ErrorActiveExpr(location=node.operand.location, operand=node.operand)
                operand_type = self.visit(node.operand)
            if not self.is_bool_type(operand_type):
                self.errors.append(SemanticError(
                    f"Logical not requires bool type, got {self.type_to_string(operand_type)}",
                    node.operand.location
                ))
            return PrimitiveType(location=node.location, name='bool')

        # Unknown operator - return void for error recovery
        return PrimitiveType(location=node.location, name='void')

    # Where the array a function returns can be used (Task 18.2.4) - anywhere else, the
    # call is an error with this hint
    _ARRAY_CALL_USES = ("store it in a variable (int[3] a = make()), assign it to an array "
                        "(a = make()), index it directly (make()[0]), or return it")

    def _allow_array_call(self, expr: ASTNode) -> None:
        """Mark a call as being in a place where a returned array is supported."""
        if isinstance(expr, CallExpr):
            self.allowed_array_calls.add(id(expr))

    def visit_CallExpr(self, node: CallExpr) -> TypeNode:
        """Check a call, then check that a returned array is used in a supported place
        (Task 18.2.4). C returns the array inside a hidden struct, which can be copied into
        an array or indexed - but not passed on by reference or printed whole."""
        self._money_method_call(node)               # m.convert(...) -> Currency.convert(m, ...) (47.2b)
        fired = self.event_fire(node)               # clicked(this) - the class fires its event (68.4, D.277)
        if fired is not None:
            return fired
        result = self._visit_call(node)
        self._copy_by_val_arguments(node)          # `byVal List<int> xs` (Task 32.10a)
        if isinstance(result, ArrayType) and id(node) not in self.allowed_array_calls:
            name = node.callee.name if isinstance(node.callee, IdentifierExpr) else "this function"
            self.errors.append(SemanticError(
                f"The array returned by '{name}' can't be used here - {self._ARRAY_CALL_USES}",
                node.location
            ))
        return result

    LENGTH_NAMES = ('len', 'length')

    def _money_method_call(self, node) -> None:
        """A method on money - m.convert(...), m.round(2), m.split(3) ... - is the Currency module's static of that
        name with the money first (47.2b, D.186): the call is rewritten in place."""
        from .currency import CURRENCY_METHODS
        callee = node.callee
        if not (isinstance(callee, MemberExpr) and callee.member in CURRENCY_METHODS
                and isinstance(callee.object, (IdentifierExpr, MemberExpr, IndexExpr, CallExpr))
                and self.symbol_table.lookup('Currency') is not None):
            return
        if getattr(self.visit(callee.object), 'name', None) != 'money':
            return
        node.arguments = [callee.object] + list(node.arguments)
        # the statics pass has already named Currency's static functions `Currency.<name>` (32.2c)
        node.callee = IdentifierExpr(location=callee.location, name=f'Currency.{callee.member}')

    # ------------------------------------------------------------------ classes (32.10b)

    def is_class(self, type_node) -> bool:
        """A class's type: its objects live on the heap, a variable holds a reference."""
        return getattr(self.struct_declaration(type_node), 'is_class', False)

    def holds_objects(self, type_node) -> bool:
        """A class object, or a List / Map / array holding them."""
        if isinstance(type_node, ListType):
            return self.holds_objects(type_node.element_type)
        if isinstance(type_node, MapType):
            return self.holds_objects(type_node.value_type)
        if isinstance(type_node, ArrayType):
            return self.holds_objects(type_node.element_type)
        return self.is_class(type_node)

    def no_object_copies(self, type_node, location) -> None:
        """A copy of objects (Task 32.5b, D.088): a new object with each field copied byVal -
        unless the class has a nocopy field, or its objects can form a circle; Cloneable and a
        clone() of its own copy those."""
        problem = self.copy_problem(type_node, set())
        if problem:
            self.errors.append(SemanticError(
                f"A copy of a {self.type_to_string(type_node)} can't be made - {problem}", location))

    def copy_problem(self, type_node, seen) -> Optional[str]:
        """Why objects of this type can't be copied, or None."""
        if isinstance(type_node, (ListType, ArrayType)):
            return self.copy_problem(type_node.element_type, seen)
        if isinstance(type_node, MapType):
            return self.copy_problem(type_node.value_type, seen)
        decl = self.struct_declaration(type_node)
        if not getattr(decl, 'is_class', False) or decl.is_interface:
            return None                  # an interface's object: its own class decides, running
        if getattr(decl, 'clone_method', None) is not None:
            return None                  # Cloneable: its own clone()
        if decl.name in seen:
            return (f"{decl.name} objects can hold each other in a circle, so the copy would "
                    f"never end (implement Cloneable with {decl.name} function clone())")
        fixed = next((f for f in decl.fields if getattr(f, 'copying', None) == 'nocopy'), None)
        if fixed is not None:
            return (f"{decl.name}'s field '{fixed.name}' is nocopy (implement Cloneable with "
                    f"{decl.name} function clone() to make it)")
        seen = seen | {decl.name}
        for field in decl.fields:
            problem = self.copy_problem(field.field_type, seen)
            if problem:
                return problem
        return None

    def _through_object(self, expr) -> bool:
        """A field or element reached through a class object - changing it changes the
        object, not the variable, so a let / const variable doesn't stop it."""
        while isinstance(expr, (MemberExpr, IndexExpr)):
            if self.is_class(getattr(expr, 'inferred_type', None)):
                return True
            expr = expr.object if isinstance(expr, MemberExpr) else expr.array
        return self.is_class(getattr(expr, 'inferred_type', None))

    def _static_through_object(self, node: MemberExpr, struct):
        """`ship.MAX_CREW` - a static of the object's class (or a parent's) read through an
        object (68.2, D.275): the static's own variable; a const one can't be changed."""
        seen = set()
        while struct is not None and struct.name not in seen:
            seen.add(struct.name)
            prop = next((i for i in getattr(struct, 'properties', {}).values()
                         if getattr(i, 'is_static', False) and i.name == node.member), None)
            if prop is not None:                              # ship.Total - a static property (68.5)
                node.static_read = CallExpr(location=node.location, arguments=[], callee=IdentifierExpr(
                    location=node.location, name=f'{struct.name}.{prop.getter}'))
                return self.visit(node.static_read)
            field_decl = next((f for f in struct.static_fields if f.name == node.member), None)
            if field_decl is not None:
                if field_decl.is_const and getattr(self, '_assign_target', None) is node:
                    self.errors.append(SemanticError(
                        f"'{struct.name}.{node.member}' is const - it can't be changed",
                        node.location))
                node.static_read = IdentifierExpr(location=node.location,
                                                  name=f'{struct.name}.{node.member}')
                return self.visit(node.static_read)
            parent = getattr(struct, 'class_parent', None)
            struct = self.struct_named(parent) if parent else None
        return None

    def _check_static_access(self, name: str, symbol, location) -> None:
        """A private static (the default for a field) is used only by its class's own
        functions and set-up (Task 32.2c)."""
        decl = getattr(symbol, 'declaration', None)
        owner = getattr(decl, 'static_of', None)
        if owner and getattr(decl, 'static_private', False) \
                and getattr(self, 'current_class', None) != owner:
            self.errors.append(SemanticError(
                f"Static '{name}' is private - only {owner}'s own functions can use it (write "
                f"'public' before it to share it)", location))
        elif owner and getattr(decl, 'static_internal', False) \
                and not self.same_place(decl.static_class):
            self.errors.append(SemanticError(
                self.internal_text(f"Static '{name}'", decl.static_class), location))

    def same_place(self, decl) -> bool:
        """Whether the code being checked may use an `internal` member of decl's class: it
        is in the same module, or in the same namespace (Task 32.2h)."""
        here = getattr(self, 'current_place', ('', None))
        module, namespace = getattr(decl, 'module_id', ''), getattr(decl, 'namespace', None)
        return here[0] == module or (namespace is not None and here[1] == namespace)

    @staticmethod
    def internal_text(what: str, decl) -> str:
        namespace = getattr(decl, 'namespace', None)
        where = f"namespace {namespace}" if namespace else \
            f"module {getattr(decl, 'module_id', '') or 'the main file'}"
        return (f"{what} is internal - only its {where} can use it (write 'public' before it "
                f"to share it)")

    def _check_private_field(self, node, struct) -> None:
        """A class's private field (the default) is used only by the class's own functions -
        Task 32.2a, files/Classes.md section 1."""
        owner = self.struct_declaration(getattr(node.object, 'inferred_type', None)) or struct
        if not getattr(owner, 'is_class', False):
            return
        field = next((f for f in owner.fields if f.name == node.member), None)
        declared = getattr(field, 'owner', None) or owner.name      # a parent's field (32.7)
        if field is not None and not self.member_owner_ok(field, declared):
            if getattr(field, 'is_protected', False):
                self.errors.append(SemanticError(
                    f"Field '{node.member}' of class '{declared}' is protected - only {declared} "
                    f"and the classes that inherit it can use it", node.location))
            else:
                self.errors.append(SemanticError(
                    f"Field '{node.member}' of class '{declared}' is private - only {declared}'s "
                    f"own functions can use it (write 'public' before it to share it)",
                    node.location))
        elif getattr(field, 'is_internal', False) and not self.same_place(owner):
            self.errors.append(SemanticError(
                self.internal_text(f"Field '{node.member}' of class '{owner.name}'", owner),
                node.location))

    def constructor_text(self, decl, constructor) -> str:
        """Car(string name, int speed) - a constructor as written in a message."""
        return f"{decl.name}({', '.join([f'{self.type_to_string(p.param_type)} {p.name}' for p in constructor.parameters])})"

    def choose_constructor(self, node: CallExpr, decl):
        """The constructor a call `Car(...)` means (Task 32.2b): the one whose parameters
        take the arguments - by their number, then their types; when several do, the one
        whose types match exactly. None (with an error) when none does, or two equally."""
        constructors = [m for m in decl.methods if getattr(m, 'is_constructor', False)]
        if len(constructors) == 1:
            return constructors[0]
        if any(isinstance(a, NamedArgument) for a in node.arguments):
            self.errors.append(SemanticError(
                f"Named values with several constructors come later - give the values in order "
                f"to {decl.name}(...)", node.location))
            return None
        given = []
        for arg in node.arguments:
            if isinstance(arg, LiteralExpr) and arg.type_hint == 'null':
                given.append((arg, 'null'))
            elif isinstance(arg, ArrayLiteralExpr):
                given.append((arg, 'list'))
            else:
                kind = self.visit(arg)
                self.checked_receivers[id(arg)] = kind      # checked once, not again
                given.append((arg, kind))

        def fits(constructor, exact: bool) -> bool:
            params = constructor.parameters
            required = sum(1 for p in params if p.default_value is None)
            if not required <= len(given) <= len(params):
                return False
            for (arg, kind), param in zip(given, params):
                want = param.param_type
                if kind == 'null':
                    ok = self.is_class(want) or isinstance(want, EnumType)
                elif kind == 'list':
                    ok = isinstance(want, (ListType, ArrayType)) and not exact
                elif exact:
                    ok = self.types_equal(want, kind)
                else:
                    ok = self.types_compatible(want, kind) or bool(self.parent_path(kind, want))
                if not ok:
                    return False
            return True

        fitting = [c for c in constructors if fits(c, False)]
        if len(fitting) > 1:
            exact = [c for c in fitting if fits(c, True)]
            fitting = exact if len(exact) == 1 else fitting
        if len(fitting) == 1:
            return fitting[0]
        shown = ', '.join([self.constructor_text(decl, c) for c in (fitting or constructors)])
        given_text = ', '.join([k if isinstance(k, str) else self.type_to_string(k) for _, k in given])
        if fitting:
            message = (f"{decl.name}({given_text}) could be more than one constructor: {shown} - "
                       f"make the values' types clear")
        else:
            message = f"No constructor of '{decl.name}' takes ({given_text}) - its constructors: {shown}"
        self.errors.append(SemanticError(message, node.location))
        return None

    def visit_ObjectMakeExpr(self, node: ObjectMakeExpr) -> TypeNode:
        name = node.class_type.name
        return StructType(location=node.location, name=name, declaration=self.struct_named(name))

    # ------------------------------------------------------------------ byVal / byRef (32.10a)

    @staticmethod
    def _is_collection(type_node) -> bool:
        return isinstance(type_node, (ListType, MapType))

    def visit_PassingExpr(self, node: PassingExpr) -> TypeNode:
        """`byVal a` - a copy (a List / Map is copied, not shared); `byRef a` - shared, which a
        List / Map already is in normal code. A struct is always copied for now: `byRef` on
        one waits for [structs] allowReference (user decision 2026-10-28)."""
        value_type = self.visit(node.value)
        if node.by_val and self.holds_objects(value_type) and not getattr(node, 'shallow', False):
            self.no_object_copies(value_type, node.location)          # D.088 (32.5b)
        if node.is_readonly:
            if isinstance(value_type, PrimitiveType):          # a warning since 50.4 (D.113)
                self.warnings.append(SemanticError(
                    f"readonly does nothing here - a {self.type_to_string(value_type)} is "
                    f"copied anyway (readonly is for a value the function could change)",
                    node.location))
            return value_type
        if not node.by_val and not self._is_collection(value_type) \
                and not self.is_class(value_type) \
                and not getattr(self.struct_declaration(value_type), 'is_interface', False) \
                and not (isinstance(value_type, PrimitiveType) and value_type.name == 'void'):
            self.errors.append(SemanticError(
                f"byRef works on a List, a Map or an object; a value of type "
                f"{self.type_to_string(value_type)} is copied - sharing one comes later",
                node.location))
        return value_type

    def _copy_by_val_arguments(self, node: CallExpr) -> None:
        """A `byVal` List / Map parameter gets a copy: its argument becomes `byVal arg`."""
        decl = getattr(node, 'callee_declaration', None)
        arguments = getattr(node, 'resolved_arguments', None)
        if not isinstance(decl, FunctionDecl) or not arguments:
            return
        for i, param in enumerate(decl.parameters[:len(arguments)]):
            value = arguments[i]
            if value is None or not param.by_val or not self._is_collection(param.param_type) \
                    or isinstance(value, PassingExpr):
                continue
            if self.holds_objects(param.param_type):
                self.no_object_copies(param.param_type, value.location)
                continue
            wrapper = PassingExpr(location=value.location, value=value, by_val=True)
            wrapper.inferred_type = param.param_type
            arguments[i] = wrapper
            node.arguments = [wrapper if a is value else a for a in node.arguments]

    def _has_length(self, value_type) -> bool:
        """Whether `.len` / `.length` work on a value of this type (Task 30.8)."""
        return isinstance(value_type, (ArrayType, ListType, MapType)) or (
            isinstance(value_type, PrimitiveType) and value_type.name in ('string', 'bytes'))

    def _length_sugar(self, node: CallExpr) -> None:
        """`x.length()` / `x.len()` on a string, bytes, array, list or map is `len(x)` (Task 30.8 -
        length is quick typing for len). The program's own `length` / `len` function, called as
        a method (44.2), comes first."""
        member, receiver = node.callee.member, node.callee.object
        if isinstance(receiver, IdentifierExpr) and self.symbol_table.lookup(receiver.name) is None:
            return                                    # String.len - a type class, not a value
        receiver_type = self.visit(receiver)
        self.checked_receivers[id(receiver)] = receiver_type   # checked once, not again
        if not self._has_length(receiver_type) or self.user_method(member, receiver_type) is not None:
            return
        if isinstance(receiver_type, (ListType, MapType)):
            node.callee.member = 'len'                # the List / Map method
        else:
            node.callee = IdentifierExpr(location=node.callee.location, name='len')
            node.arguments = [receiver]
            node.is_method = True

    def _is_array_class_call(self, node: CallExpr) -> bool:
        """`Array.length(a)` - a call through the built-in Array class (Task 45.1), unless the
        program has its own `Array` name."""
        callee = node.callee
        return isinstance(callee, MemberExpr) and isinstance(callee.object, IdentifierExpr) \
            and callee.object.name == ARRAY_CLASS and self.symbol_table.lookup(ARRAY_CLASS) is None

    def _array_class_call(self, node: CallExpr) -> Optional[str]:
        """`Array.f(a, x)` is the method call `a.f(x)` (D.142): every array acts as an object
        of the Array class, so both forms mean the same. Returns an error message, or None."""
        member = node.callee.member
        if member not in ARRAY_METHODS:
            return f"Array has no method '{member}' (it has {', '.join(ARRAY_METHODS)})"
        if not node.arguments:
            return f"Array.{member} needs the array first: Array.{member}(numbers)"
        array = node.arguments[0]
        array_type = self.visit(array)
        if not isinstance(array_type, ArrayType) and not (isinstance(array_type, ListType)
                                                          and array_type.array_form):
            return (f"Array.{member} works on an array, not {self.type_to_string(array_type)}"
                    f" - write x.{member}() for it")
        self.checked_receivers[id(array)] = array_type          # checked once, not again
        node.callee = MemberExpr(location=node.callee.location, object=array, member=member)
        node.arguments = list(node.arguments[1:])
        return None

    def _visit_call(self, node: CallExpr) -> TypeNode:
        """Check function call argument types.

        Args:
            node: Call expression node

        Returns:
            Return type of the function
        """
        if self._is_array_class_call(node):
            problem = self._array_class_call(node)
            if problem is not None:
                self.errors.append(SemanticError(problem, node.location))
                return PrimitiveType(location=node.location, name='void')
        if isinstance(node.callee, MemberExpr) and node.callee.member in self.LENGTH_NAMES \
                and not node.arguments:
            self._length_sugar(node)
        # an array's toList() - a List copy (Task 32.10a.1)
        if isinstance(node.callee, MemberExpr) and node.callee.member == 'toList':
            result = self.array_to_list_call(node)
            if result is not None:
                return result
        # x.toCSV() on a struct, or an array or List of them (Task 32.13)
        if isinstance(node.callee, MemberExpr) and node.callee.member == 'toCSV':
            result = self.csv_call(node)
            if result is not None:
                return result
        # xs.add(5) - a List method (Task 18.5.1)
        if isinstance(node.callee, MemberExpr):
            result = self._collection_method_call(node)
            if result is not None:
                return result

        # name.toUpper(), String.toUpper(name), 255.toHex() (Task 18.3.7) - rewritten to the
        # built-in call toUpper(name)
        if isinstance(node.callee, MemberExpr):
            problem = self._rewrite_method_call(node)
            if problem:
                self.errors.append(SemanticError(problem, node.location))
                return PrimitiveType(location=node.location, name='void')

        # Calling the result of an expression, e.g. (func(int x) : x * 2)(5) (Task 18.1.3)
        if not isinstance(node.callee, IdentifierExpr):
            callee_type = self.visit(node.callee)
            if self._reject_named_arguments(node, "a function value"):
                return callee_type.return_type if isinstance(callee_type, FunctionType) else \
                    PrimitiveType(location=node.location, name='void')
            return self._check_function_value_call(node, callee_type, "function value")

        func_name = node.callee.name

        # Look up function - a method always means the built-in (Task 18.3.7)
        if getattr(node, 'is_method', False):
            symbol = self.symbol_table.builtin_symbols[func_name]
        else:
            symbol = self.symbol_table.lookup(func_name)
        if not symbol:
            self.errors.append(SemanticError(
                f"Undefined function: '{func_name}'",
                node.location, fix=spelling_from(self.symbol_table, func_name)
            ))
            return PrimitiveType(location=node.location, name='void')

        if symbol.symbol_type in ('generic_function', 'generic_struct'):
            return self.generic_call(node, symbol.declaration)       # first(xs), Pair(1, "a") - a copy per type (33.2)

        if symbol.symbol_type == 'struct' and getattr(symbol.declaration, 'is_interface', False):
            self.errors.append(SemanticError(
                f"'{func_name}' is an interface - it can't be made; make an object of a class "
                f"that implements it", node.location))
            return StructType(location=node.location, name=symbol.declaration.name,
                              declaration=symbol.declaration)

        if symbol.symbol_type == 'struct' and getattr(node, 'super_call', False):
            return self._super_call(node, symbol.declaration)             # Task 32.7
        if symbol.symbol_type == 'struct' and getattr(symbol.declaration, 'is_abstract', False):
            self.errors.append(SemanticError(
                f"Class '{func_name}' is abstract - it can't be made; make an object of a "
                f"class that inherits it", node.location))
            return StructType(location=node.location, name=symbol.declaration.name,
                              declaration=symbol.declaration)

        if symbol.symbol_type == 'struct' and getattr(symbol.declaration, 'is_class', False):
            # Car("Honda") / new Car("Honda") - the constructor, Car.new (Task 32.10b); a
            # private one only inside the class (Task 32.2a)
            name = symbol.declaration.name
            made = self.choose_constructor(node, symbol.declaration)
            if made is None:
                for arg in node.arguments:
                    self.checked_receivers.pop(id(arg), None)
                return StructType(location=node.location, name=name, declaration=symbol.declaration)
            if getattr(made, 'is_private', False) and getattr(self, 'current_class', None) != name \
                    and not getattr(node, 'made_by_default', False):        # Default (32.5b)
                self.errors.append(SemanticError(
                    f"The constructor of class '{name}' is private - only {name} itself makes "
                    f"{name} objects", node.location))
            elif getattr(made, 'is_internal', False) and not self.same_place(symbol.declaration):
                self.errors.append(SemanticError(self.internal_text(
                    f"The constructor of class '{name}'", symbol.declaration), node.location))
            node.callee = IdentifierExpr(location=node.callee.location, name=made.name)
            return self._visit_call(node)
        if symbol.symbol_type == 'struct':
            struct = symbol.declaration
            self.flatten_parent_arguments(node, struct)      # Task 32.8
            if self._has_named_arguments(node):
                self._check_named_call(
                    node, f"struct '{struct.name}'", 'field',
                    [(f.name, f.field_type, field_default(f)) for f in struct.fields], struct=struct)
                node.callee_declaration = struct
                return StructType(location=node.location, name=struct.name, declaration=struct)
            return self._check_struct_construction(node, struct)

        if symbol.symbol_type != 'function':
            # A variable or parameter holding a function (Task 18.1.3)
            if isinstance(symbol.data_type, FunctionType):
                node.callee.inferred_type = symbol.data_type
                if self._reject_named_arguments(node, f"'{func_name}' (a function variable)"):
                    return symbol.data_type.return_type
                return self._check_function_value_call(node, symbol.data_type, f"'{func_name}'")
            self.errors.append(SemanticError(
                f"'{func_name}' is not a function",
                node.location
            ))
            return PrimitiveType(location=node.location, name='void')

        # Get function type
        func_type = symbol.data_type
        if not isinstance(func_type, FunctionType):
            return PrimitiveType(location=node.location, name='void')

        # A built-in belongs to a standard-library layer (Task 18.5.6)
        if symbol.declaration is None and symbol.symbol_type == 'function':
            self.require_layer(builtin_layer(func_name), f"'{func_name}'", node.location)

        # Named arguments (Task 18.2.2) need the declared parameter names - builtins have none
        declaration = symbol.declaration if isinstance(symbol.declaration, FunctionDecl) else None
        if self._has_named_arguments(node):
            if declaration is None:
                self._reject_named_arguments(node, f"built-in function '{func_name}'")
                return func_type.return_type
            self._check_named_call(
                node, f"'{func_name}'", 'parameter',
                [(p.name, p.param_type, p.default_value) for p in declaration.parameters],
                func_name=func_name)
            node.callee_declaration = declaration
            self.parameter_limits_at_call(node, declaration)      # string code { maxLength = 8 } (71.1c)
            return func_type.return_type

        if declaration is None and func_name in ('round', 'divide'):
            return self._check_rounding_call(node, func_name)      # decimals (47.8)
        if declaration is None and func_name in ENCODING_CALLS and self.is_encoding_call(node, func_name):
            return self.check_encoding_call(node, func_name)       # byteSize, toText, toBytes(e) (71.2b)
        if declaration is None and func_name == 'money':
            return self._check_money_call(node)                    # money(123.45, "ZAR", "R") (47.2)

        # print(text, ...) - extra arguments fill {@1}, {@2}, ... placeholders (Task 18.2.2b);
        # format(text, ...) builds the same text as a string (18.3.3)
        if func_name in ('print', 'write', 'format') and node.arguments:
            return self._check_print_call(node, func_type, func_name)

        # Check argument count
        # Special case for range() function: accepts 2 or 3 arguments
        if func_name == 'range':
            actual_count = len(node.arguments)
            if actual_count < 2 or actual_count > 3:
                self.errors.append(SemanticError(
                    f"Function 'range' expects 2 or 3 argument(s), got {actual_count}",
                    node.location
                ))
                return func_type.return_type
            # For range(), only check the arguments that were provided
            written_range = getattr(node, 'written_range', False)       # `a...b` (33.2f)
            node.arguments = [self.one_slot(arg) if i < len(func_type.parameter_types)
                              and self.takes_value(func_type.parameter_types[i]) else arg
                              for i, arg in enumerate(node.arguments)]  # show(best) (D.236)
            types = [self.visit(arg) for arg in node.arguments]
            kind = range_kind(types) if written_range else None
            if kind is not None:                    # 0.5...2.5 step 0.5 - decimals and money (47.6)
                self.check_decimal_range(node, types, kind)
                return func_type.return_type
            for i, arg in enumerate(node.arguments):
                if i < len(func_type.parameter_types):
                    actual_type = types[i]
                    expected_type = func_type.parameter_types[i]
                    if written_range and not self.types_compatible(expected_type, actual_type):
                        self.errors.append(SemanticError(
                            f"A range ... counts whole numbers - this end is "
                            f"{self.type_to_string(actual_type)}", arg.location))
                        break                       # one message for the range, not one per end
                    if not self.types_compatible(expected_type, actual_type):
                        self.errors.append(SemanticError(
                            f"Argument {i+1} to 'range': expected {self.type_to_string(expected_type)}, "
                            f"got {self.type_to_string(actual_type)}",
                            arg.location
                        ))
            self._check_range_step(node)
            return func_type.return_type

        # Special case for len(): accepts exactly one array argument, of any element type.
        # The registered FunctionType's parameter type is just a placeholder (see
        # register_builtins in name_resolver.py) since the type system has no generics -
        # this is where the actual argument type is checked instead.
        if func_name == 'len':
            if len(node.arguments) != 1:
                self.errors.append(SemanticError(
                    f"Function 'len' expects 1 argument, got {len(node.arguments)}",
                    node.location
                ))
                return func_type.return_type
            arg_type = self.visit(node.arguments[0])
            if not isinstance(arg_type, (ArrayType, ListType, MapType)) and not self._is_string_type(arg_type) \
                    and not self._is_bytes_type(arg_type):
                self.errors.append(SemanticError(
                    f"Function 'len' expects an array, a string or bytes, got "
                    f"{self.type_to_string(arg_type)}",
                    node.arguments[0].location
                ))
            return func_type.return_type

        # typeOf(x) - the type's name; an object's whole chain, top type first, while the
        # program runs: Person.Employee.Manager (Task 32.7)
        if func_name == 'typeOf':
            if len(node.arguments) != 1:
                self.errors.append(SemanticError(
                    f"Function 'typeOf' expects 1 argument, got {len(node.arguments)}", node.location))
                return func_type.return_type
            arg_type = self.visit(node.arguments[0])
            node.type_text = self.type_to_string(arg_type)
            node.resolved_arguments = list(node.arguments)
            return func_type.return_type

        # toString(x) - any single value: int, float, double, bool, char, string (18.3.2)
        if func_name == 'toString':
            if len(node.arguments) != 1:
                self.errors.append(SemanticError(
                    f"Function 'toString' expects 1 argument, got {len(node.arguments)}",
                    node.location))
                return func_type.return_type
            arg_type = self.visit(node.arguments[0])
            if self.is_class_object(arg_type):          # its class name (Task 32.2f)
                self.warn_object_text(arg_type, node.arguments[0].location)
                node.resolved_arguments = list(node.arguments)
                return func_type.return_type
            if (not isinstance(arg_type, (PrimitiveType, EnumType))
                    or getattr(arg_type, 'name', '') == 'void'):
                self.errors.append(SemanticError(
                    f"Function 'toString' expects a single value (int, float, double, bool, "
                    f"char, string or an enum value), got {self.type_to_string(arg_type)}",
                    node.arguments[0].location))
            node.resolved_arguments = list(node.arguments)
            return func_type.return_type

        # indexOf(bytes, pattern) - a built-in chosen by its first argument (Task 18.3.8)
        first_type = None
        is_builtin = symbol.declaration is None
        if is_builtin and node.arguments and func_name in getattr(self.symbol_table, 'bytes_overloads', {}):
            first_type = self.visit(node.arguments[0])
            if self._is_bytes_type(first_type):
                func_type = self.symbol_table.bytes_overloads[func_name]

        # f(int... numbers): the values left over become one List (Task 33.2e)
        if declaration is not None:
            self.pack_variadic(node, declaration)
        # Trailing parameters with defaults may be omitted (Task 18.1.1) - for a built-in,
        # its optional arguments (Task 18.3.6)
        expected_count = len(func_type.parameter_types)
        if declaration:
            defaults = [p.default_value for p in declaration.parameters]
        elif symbol.declaration is None and func_name in BUILTIN_DEFAULTS:
            defaults = builtin_defaults(func_name, expected_count)
        else:
            defaults = []
        required_count = sum(1 for d in defaults if d is None) if defaults else expected_count
        actual_count = len(node.arguments)
        if actual_count < required_count or actual_count > expected_count:
            if required_count == expected_count:
                expected_text = f"{expected_count} argument(s)"
            else:
                expected_text = f"{required_count} to {expected_count} arguments"
            self.errors.append(SemanticError(
                f"Function '{func_name}' expects {expected_text}, got {actual_count}",
                node.location
            ))
            return func_type.return_type

        node.arguments = [self.one_slot(arg) if (i > 0 or first_type is None)
                          and self.takes_value(expected) else arg
                          for i, (arg, expected) in enumerate(zip(node.arguments, func_type.parameter_types))] \
            + node.arguments[len(func_type.parameter_types):]           # twice(best) (D.236)
        # C has no default arguments - record the full argument list for codegen, with each
        # omitted argument replaced by its parameter's (constant) default value
        node.resolved_arguments = list(node.arguments) + defaults[actual_count:]
        # A direct call to a declared function - codegen reads its parameters from here
        node.callee_declaration = declaration
        self.parameter_limits_at_call(node, declaration)          # string code { maxLength = 8 } (71.1c)

        # An interpolated string can only be print's own argument (Task 15.10)
        if func_name == 'print' and node.arguments and isinstance(node.arguments[0], InterpolatedStringExpr):
            self.print_interpolation = node.arguments[0]

        # Check each argument type
        for i, (arg, expected_type) in enumerate(zip(node.arguments, func_type.parameter_types)):
            actual_type = first_type if (i == 0 and first_type is not None) \
                else self._visit_value_for(expected_type, arg)
            if (i == 0 and is_builtin and func_name in FLEXIBLE_FIRST_ARG
                    and isinstance(actual_type, PrimitiveType)
                    and actual_type.name in FLEXIBLE_FIRST_ARG[func_name]):
                continue  # toHex("255"), toBytes('k') (Tasks 18.3.6d, 18.3.8)
            if i == 0 and is_builtin and func_name in ENUM_METHODS and isinstance(actual_type, EnumType):
                continue  # toString(c) gives its name, toInt(c) its number (Task 25.2)
            if i == 0 and is_builtin and func_name in MUTATING_BUILTINS:
                self._check_changeable(arg, func_name)
            if isinstance(expected_type, ArrayType):
                self._check_array_argument(func_name, i, arg, expected_type, actual_type)
            elif not self.types_compatible(expected_type, actual_type):
                self.errors.append(SemanticError(
                    f"Argument {i+1} to '{func_name}': expected {self.type_to_string(expected_type)}, "
                    f"got {self.type_to_string(actual_type)}",
                    arg.location
                ))

        # formatNumber(n, "#,##0.00") - a pattern written in the source is checked now; one
        # built while running is checked then (Task 18.3.6d-2)
        if is_builtin and func_name == 'formatNumber' and len(node.arguments) == 2:
            pattern = node.arguments[1]
            if isinstance(pattern, LiteralExpr) and pattern.type_hint == 'string':
                problem = number_pattern_problem(str(pattern.value))
                if problem:
                    self.errors.append(SemanticError(
                        f"Invalid number pattern \"{pattern.value}\": {problem}",
                        pattern.location))

        return func_type.return_type

    _LAYER_ORDER = {'core': 0, 'alloc': 1, 'std': 2}

    def require_layer(self, layer: str, what: str, location) -> None:
        """Report `what` when it needs a higher standard-library layer than the project's
        [stdlib] layer (Task 18.5.6) - once per place in the source."""
        if self._LAYER_ORDER[layer] <= self._LAYER_ORDER[self.stdlib_layer]:
            return
        key = (what, str(location))
        if key in self.layer_errors_at:
            return
        self.layer_errors_at.add(key)
        self.errors.append(SemanticError(
            f"{what} needs the {layer} layer, but this project uses {self.stdlib_layer} "
            f"([stdlib] layer in settings.toml)", location))

    def require_type_layer(self, type_node, location) -> None:
        """Text, bytes, lists and maps live on the heap - the alloc layer."""
        if isinstance(type_node, PrimitiveType) and type_node.name in ('string', 'bytes'):
            self.require_layer('alloc', 'text' if type_node.name == 'string' else 'bytes', location)
        elif isinstance(type_node, (ListType, MapType)):
            self.require_layer('alloc', 'a List' if isinstance(type_node, ListType) else 'a Map', location)
        elif isinstance(type_node, ArrayType):
            self.require_type_layer(type_node.element_type, location)

    def _check_changeable(self, arg: ASTNode, func_name: str) -> None:
        """A built-in that changes its first argument in place (setInt, Task 18.3.8) needs a
        variable - or a field or element of one - that isn't const."""
        root = self._root_variable(arg) if isinstance(arg, (IdentifierExpr, MemberExpr, IndexExpr)) else None
        if root is None:
            self.errors.append(SemanticError(
                f"'{func_name}' changes its first argument, so it must be a variable (or a "
                f"field or element of one)", arg.location))
            return
        symbol = self.symbol_table.lookup(root.name)
        if self._is_fixed(symbol, root.name):
            self.errors.append(SemanticError(
                f"'{func_name}' can't change constant '{root.name}'", arg.location))

    def _check_print_call(self, node: CallExpr, func_type: FunctionType,
                          name: str = 'print') -> TypeNode:
        """Check print(text, arg1, arg2, ...) (Task 18.2.2b).

        The text's {@N} placeholders refer to the arguments after it, by number from 1 - in
        any order and as often as wanted. Every argument must be printable. An argument that
        no placeholder uses is only a warning: a translated message may leave one out.

        Returns:
            print's return type (void)
        """
        node.arguments = [self.one_slot(arg) for arg in node.arguments]     # print(best) (D.236)
        text, extras = node.arguments[0], node.arguments[1:]

        # {@N} placeholders only mean something in print's or format's own text
        if isinstance(text, InterpolatedStringExpr):
            self.placeholder_texts.add(id(text))
        string_type = func_type.parameter_types[0]
        text_type = self._visit_value_for_type(string_type, text)       # print('x') - a string (71.2f)
        if not self.types_compatible(string_type, text_type):
            self.errors.append(SemanticError(
                f"Argument 1 to '{name}': expected {self.type_to_string(string_type)}, got "
                f"{self.type_to_string(text_type)}",
                text.location
            ))

        positions = []
        if isinstance(text, InterpolatedStringExpr):
            positions = [s.index for s in text.segments if isinstance(s, StringPositionalPart)]

        if extras and not positions:
            self.errors.append(SemanticError(
                f"{name}() was given {len(extras)} argument(s) after its text, but the text has "
                f"no {{@1}}-style placeholders to use them",
                node.location
            ))
        for index in sorted(set(positions)):
            if index < 1:
                self.errors.append(SemanticError(
                    f"{{@{index}}} isn't a valid placeholder - they start at {{@1}}",
                    text.location
                ))
            elif index > len(extras):
                self.errors.append(SemanticError(
                    f"{{@{index}}} has no matching argument - {name}() was given {len(extras)} "
                    f"argument(s) after its text",
                    text.location
                ))

        for number, extra in enumerate(extras, start=1):
            extra_type = self.visit(extra)
            problem = self.printable_problem(extra_type)   # a struct prints its fields (32.8)
            if problem:
                self.errors.append(SemanticError(problem, extra.location))
            self.warn_object_text(extra_type, extra.location)  # an object: its name (32.2f)
            if positions and number not in positions:
                self.warnings.append(SemanticError(
                    f"Argument {number + 1} to {name}() isn't used - no {{@{number}}} placeholder "
                    f"in the text",
                    extra.location
                ))

        node.resolved_arguments = list(node.arguments)
        return func_type.return_type

    @staticmethod
    def _has_named_arguments(node: CallExpr) -> bool:
        return any(isinstance(arg, NamedArgument) for arg in node.arguments)

    def _reject_named_arguments(self, node: CallExpr, description: str) -> bool:
        """Report named arguments where they can't work (Task 18.2.2): builtins and calls
        through function values have no parameter names to match. Returns True (after
        visiting the argument values, for error recovery) if any were found."""
        if not self._has_named_arguments(node):
            return False
        for arg in node.arguments:
            if isinstance(arg, NamedArgument):
                self.errors.append(SemanticError(
                    f"Named argument '{arg.name}' can't be used when calling {description} - "
                    f"it has no parameter names to match; pass the arguments in order",
                    arg.location
                ))
            self.visit(arg.value if isinstance(arg, NamedArgument) else arg)
        return True

    def _check_named_call(self, node: CallExpr, owner: str, kind: str, slots: list,
                          func_name: str = None, struct: StructDecl = None) -> None:
        """Match a call's arguments to parameters (or struct fields) when some are named
        (Task 18.2.2): `createShip("Discovery", crew = 80)`, `Point(y = 4, x = 3)`.

        - positional arguments fill the first slots, in order, and must all come before any
          named argument
        - a named argument fills the slot with that name, in any order
        - any slot with a default may be left out - not only trailing ones
        - errors: unknown name, the same slot given twice, a slot with no default left out

        On success, node.resolved_arguments holds one value per slot in declaration order -
        what codegen emits, since C has no named arguments.

        Args:
            node: The call
            owner: How to name the callee in messages ("'f'" or "struct 'Point'")
            kind: 'parameter' or 'field'
            slots: (name, type, default_value) per parameter/field, in declaration order
            func_name: The function's name, for array-argument checks
            struct: The struct being constructed, for string-field length rules
        """
        names = [name for name, _, _ in slots]
        bound = [None] * len(slots)
        bound_by_name = [False] * len(slots)
        ok = True
        seen_named = False
        # Sentence-start form of the owner, for messages that begin with it
        owner_title = owner[0].upper() + owner[1:]

        def fail(message, location, value):
            nonlocal ok
            ok = False
            self.errors.append(SemanticError(message, location))
            self.visit(value)  # still type-check it, for error recovery

        for position, arg in enumerate(node.arguments):
            if isinstance(arg, NamedArgument):
                seen_named = True
                if arg.name not in names:
                    fail(f"{owner_title} has no {kind} named '{arg.name}' (its {kind}s: "
                         f"{', '.join(names)})", arg.location, arg.value)
                elif bound[names.index(arg.name)] is not None:
                    how = "" if bound_by_name[names.index(arg.name)] else " (by position and by name)"
                    fail(f"{kind.capitalize()} '{arg.name}' of {owner} is given twice{how}",
                         arg.location, arg.value)
                else:
                    bound[names.index(arg.name)] = arg.value
                    bound_by_name[names.index(arg.name)] = True
            elif seen_named:
                fail(f"Argument {position + 1} to {owner} has no name but comes after a named "
                     f"argument - arguments without names must come first", arg.location, arg)
            elif position >= len(slots):
                fail(f"{owner_title} has {len(slots)} {kind}(s), got an argument {position + 1}",
                     arg.location, arg)
            else:
                bound[position] = arg

        # A missing slot is only worth reporting when every argument matched - after an
        # unknown or misplaced one, "missing" is usually just a side effect of that mistake
        all_matched = ok
        for index, (name, _, default) in enumerate(slots):
            if all_matched and bound[index] is None and default is None:
                ok = False
                self.errors.append(SemanticError(
                    f"Missing argument for {kind} '{name}' of {owner}", node.location))

        for index, value in enumerate(bound):
            if value is None:
                continue
            name, expected_type, _ = slots[index]
            actual_type = self._visit_value_for(expected_type, value)
            if isinstance(expected_type, ArrayType) and func_name is not None:
                self._check_array_argument(func_name, index, value, expected_type, actual_type)
            elif isinstance(expected_type, ArrayType) and struct is not None:
                if not self._check_array_field_value(struct, struct.fields[index], value, actual_type):
                    ok = False
            elif not self.types_compatible(expected_type, actual_type):
                ok = False
                self.errors.append(SemanticError(
                    f"Argument '{name}' to {owner}: expected "
                    f"{self.type_to_string(expected_type)}, got {self.type_to_string(actual_type)}",
                    value.location
                ))
            if struct is not None:
                self.check_string_field_value(struct.name, struct.fields[index], value)

        if ok:
            # An omitted array/struct field stays None: codegen gives it its own defaults
            node.resolved_arguments = [
                value if value is not None
                else (None if slots[index][2] is IMPLICIT_DEFAULT else slots[index][2])
                for index, value in enumerate(bound)
            ]

    def _check_struct_construction(self, node: CallExpr, struct: StructDecl) -> TypeNode:
        """Check a generated struct constructor call: Point(3, 4) (Task 18.2.1).

        Arguments are matched to fields in declaration order. A field with a default - or an
        array or struct field, which starts with its own defaults (18.2.3) - can be left off
        when no field after it is given, so every field up to the last one without a default
        is required. Same int -> float promotion as function arguments.

        Returns:
            The struct type
        """
        struct_type = StructType(location=node.location, name=struct.name, declaration=struct)
        fields = struct.fields
        required = max(([i + 1 for i, f in enumerate(fields) if field_default(f) is None]), default=0)
        actual_count = len(node.arguments)

        if actual_count < required or actual_count > len(fields):
            if required == len(fields):
                expected_text = f"{len(fields)} argument(s)"
            else:
                expected_text = f"{required} to {len(fields)} arguments"
            self.errors.append(SemanticError(
                f"Struct '{struct.name}' expects {expected_text} (one per field, in order: "
                f"{', '.join(f.name for f in fields)}), got {actual_count}",
                node.location
            ))
            for arg in node.arguments:
                self.visit(arg)
            return struct_type

        for i, (arg, field) in enumerate(zip(node.arguments, fields)):
            actual_type = self._visit_value_for(field.field_type, arg)
            if isinstance(field.field_type, ArrayType):
                self._check_array_field_value(struct, field, arg, actual_type)
            elif not self.types_compatible(field.field_type, actual_type):
                self.errors.append(SemanticError(
                    f"Argument {i+1} to '{struct.name}' (field '{field.name}'): expected "
                    f"{self.type_to_string(field.field_type)}, got "
                    f"{self.type_to_string(actual_type)}",
                    arg.location
                ))
            self.check_string_field_value(struct.name, field, arg)

        # C needs every field - fill in the omitted fields' defaults, as for function calls
        node.resolved_arguments = list(node.arguments) + [f.default_value for f in fields[actual_count:]]
        node.callee_declaration = struct
        return struct_type

    def _check_array_field_value(self, struct: StructDecl, field: StructField, value: ASTNode,
                                 actual_type: TypeNode) -> bool:
        """Check the value given for an array field in a constructor (Task 18.2.3).

        Like initializing an array variable, it must be an array literal of exactly the
        field's size - C can't initialize one array from another, and whether that should
        copy or share is still undecided (see _check_array_var_decl).

        Returns:
            True if the value is acceptable
        """
        expected: ArrayType = field.field_type

        def error(message: str) -> bool:
            self.errors.append(SemanticError(
                f"Field '{field.name}' of struct '{struct.name}': {message}", value.location))
            return False

        if not isinstance(value, ArrayLiteralExpr):
            return error(f"needs an array literal here (e.g. [1, 2, 3]) - copying an existing "
                         f"array into a field isn't supported yet; set its elements one by one")
        if len(value.elements) != expected.size:
            return error(f"expected {expected.size} element(s), got {len(value.elements)}")
        if value.elements and not self.types_compatible(expected.element_type, actual_type.element_type):
            return error(f"expected elements of type {self.type_to_string(expected.element_type)}, "
                         f"got {self.type_to_string(actual_type.element_type)}")
        return True

    @staticmethod
    def _root_variable(expr: ASTNode) -> Optional[IdentifierExpr]:
        """The variable at the base of `a`, `a.b[i].c`, ... - or None if it isn't a variable
        (e.g. a function's return value). Used for const checks (Task 18.2.3)."""
        while isinstance(expr, (MemberExpr, IndexExpr)):
            expr = expr.object if isinstance(expr, MemberExpr) else expr.array
        return expr if isinstance(expr, IdentifierExpr) else None

    def check_struct_nesting(self, structs: List[StructDecl]) -> None:
        """Check how deeply structs nest, against the project's [structs] settings (Task
        18.2.3), and reject a struct that contains itself.

        Depth counts levels of structs: plain fields only = 1; holding a struct of depth 1 =
        2, and so on. An array of structs counts like one struct. Each problem is reported
        once, on the struct where it starts, rather than on every struct that contains it.
        """
        by_name = {s.name: s for s in structs}

        def children(struct, parts=True):
            for field in struct.fields:
                if not parts and getattr(field, 'is_parent', False):
                    continue
                field_type = field.field_type
                if isinstance(field_type, ArrayType):
                    field_type = field_type.element_type
                if isinstance(field_type, StructType) and field_type.name in by_name:
                    yield field_type.name

        # A struct containing itself (directly or through others) would be infinitely large
        finished, reported, found_cycle = set(), set(), False

        def walk(name, path):
            nonlocal found_cycle
            if name in finished:
                return
            if name in path:
                cycle = path[path.index(name):] + [name]
                found_cycle = True
                key = frozenset(cycle)
                if key not in reported:
                    reported.add(key)
                    self.errors.append(SemanticError(
                        f"Struct '{name}' contains itself ({' -> '.join(cycle)}) - a struct "
                        f"can't hold itself, directly or through other structs, because it "
                        f"would be infinitely large",
                        by_name[name].location
                    ))
                return
            path.append(name)
            for child in children(by_name[name]):
                walk(child, path)
            path.pop()
            finished.add(name)

        for name in by_name:
            walk(name, [])
        if found_cycle:
            return  # depth is meaningless for a cycle

        chains = {}

        def chain(name):
            """The deepest nesting chain starting at this struct, e.g. [Scene, Shape, Point]."""
            if name not in chains:
                struct = by_name[name]
                deepest = max(([chain(c) for c in children(struct, parts=False)]), key=len, default=[])
                chains[name] = [name] + deepest
                if struct.parent in by_name:   # building on a struct isn't nesting (Task 32.8)
                    inherited = [name] + chain(struct.parent)[1:]
                    if len(inherited) > len(chains[name]):
                        chains[name] = inherited
            return chains[name]

        max_depth = self.structs_config.max_nesting_depth
        warn_depth = self.structs_config.warn_nesting_depth
        for struct in structs:
            path = chain(struct.name)
            depth = len(path)
            child_depth = depth - 1
            if depth > max_depth and child_depth <= max_depth:
                self.errors.append(SemanticError(
                    f"Struct '{struct.name}' is nested {depth} levels deep "
                    f"({' -> '.join(path)}) - the project allows {max_depth} "
                    f"([structs] maxNestingDepth in settings.toml)",
                    struct.location
                ))
            elif warn_depth and warn_depth <= depth <= max_depth and child_depth < warn_depth:
                self.warnings.append(SemanticError(
                    f"Struct '{struct.name}' is nested {depth} levels deep "
                    f"({' -> '.join(path)}) - the project warns from {warn_depth} levels "
                    f"([structs] warnNestingDepth in settings.toml)",
                    struct.location
                ))

    def _check_function_value_call(self, node: CallExpr, callee_type: TypeNode,
                                   description: str) -> TypeNode:
        """Check a call through a function value - a variable, parameter, or expression
        holding a function (Task 18.1.3). A function value carries only its type, so every
        argument must be given (no defaults).

        Returns:
            The function's return type (void for error recovery)
        """
        if not isinstance(callee_type, FunctionType):
            self.errors.append(SemanticError(
                f"Cannot call a value of type {self.type_to_string(callee_type)}",
                node.location
            ))
            return PrimitiveType(location=node.location, name='void')

        expected_count = len(callee_type.parameter_types)
        if len(node.arguments) != expected_count:
            self.errors.append(SemanticError(
                f"Calling {description} expects {expected_count} argument(s), got "
                f"{len(node.arguments)}",
                node.location
            ))
            return callee_type.return_type

        for i, (arg, expected_type) in enumerate(zip(node.arguments, callee_type.parameter_types)):
            actual_type = self.visit(arg)
            if not self.types_compatible(expected_type, actual_type):
                self.errors.append(SemanticError(
                    f"Argument {i+1} to {description}: expected "
                    f"{self.type_to_string(expected_type)}, got {self.type_to_string(actual_type)}",
                    arg.location
                ))
        node.resolved_arguments = list(node.arguments)
        return callee_type.return_type

    def _check_array_argument(self, func_name: str, index: int, arg: ASTNode,
                              expected: ArrayType, actual: TypeNode) -> None:
        """Check an argument passed to an array parameter (Task 18.1.2).

        Arrays are passed by reference - the function works on the caller's array - so the
        rules are stricter than for assignment:
        - element types must match exactly: no int -> float promotion, since C can't read
          an int array's memory as floats
        - an `int[5]` parameter needs an argument whose size is known to be 5; an `int[]`
          parameter accepts any size (its length is passed alongside it)
        - a const array can't be passed, because the function could change its elements
          (a read-only parameter form doesn't exist yet)
        """
        def error(message: str) -> None:
            self.errors.append(SemanticError(f"Argument {index+1} to '{func_name}': {message}",
                                             arg.location))

        if expected.dims or getattr(actual, 'dims', None):
            self.check_many_dims_argument(error, arg, expected, actual)    # many dimensions (45.12c)
            return

        if isinstance(actual, ListType) and actual.array_form:
            # a heap array (45.10): its items and length - an int[] parameter takes any size
            if expected.size is not None:
                error(f"expected {self.type_to_string(expected)}, got an array whose size is only known "
                      f"while running - make the parameter {self.type_to_string(expected.element_type)}[]")
            elif not self.types_equal(expected.element_type, actual.element_type):
                error(f"expected an array of {self.type_to_string(expected.element_type)}, got an "
                      f"array of {self.type_to_string(actual.element_type)} (array element types "
                      f"must match exactly)")
            return
        if not isinstance(actual, ArrayType):
            error(f"expected {self.type_to_string(expected)}, got {self.type_to_string(actual)}")
            return
        if isinstance(arg, ArrayLiteralExpr) and not arg.elements:
            error("an empty array literal can't be passed")
            return
        if not self.types_equal(expected.element_type, actual.element_type):
            error(f"expected an array of {self.type_to_string(expected.element_type)}, got an "
                  f"array of {self.type_to_string(actual.element_type)} (array element types "
                  f"must match exactly)")
            return
        if expected.size is not None:
            if actual.size is None:
                error(f"expected an array of exactly {expected.size} elements, but this "
                      f"array's size is only known at run time")
                return
            if actual.size != expected.size:
                error(f"expected an array of exactly {expected.size} elements, got "
                      f"{actual.size}")
                return
        root = self._root_variable(arg)
        if root is not None:
            symbol = self.symbol_table.lookup(root.name)
            if symbol and symbol.is_constant:
                what = f"const array '{root.name}'" if root is arg else \
                    f"an array inside const '{root.name}'"
                error(f"{what} can't be passed to a function, because the function could change "
                      f"its elements")

    def visit_NamedArgument(self, node: NamedArgument) -> TypeNode:
        """A named argument's type is its value's type. Normally reached only through
        _check_named_call / _reject_named_arguments, which visit the value directly."""
        return self.visit(node.value)

    def visit_LambdaExpr(self, node: LambdaExpr) -> TypeNode:
        """Check lambda expression.

        Args:
            node: Lambda expression node

        Returns:
            Function type of the lambda
        """
        # Re-enter the lambda's own scope (populated by the name resolver), so its
        # parameters are visible in the body
        if node.scope is not None:
            self.symbol_table.enter_existing_scope(node.scope)
        old_return_type = self.current_function_return_type
        try:
            for param in node.parameters:
                if isinstance(param.param_type, ArrayType):
                    self.errors.append(SemanticError(
                        f"Lambda parameter '{param.name}' can't be an array yet",
                        param.location
                    ))
                self.visit(param)

            # The return type isn't written in the source: infer it from a single-expression
            # body (Task 18.1.3). A block body (built directly as an AST, not parsed) keeps
            # any return type it was given, or is void
            self.current_function_return_type = node.return_type
            outer_loops, self.loop_stack = getattr(self, 'loop_stack', []), []    # its own frame (D.235)
            try:
                body_type = self.visit(node.body)
            finally:
                self.loop_stack = outer_loops
            if node.return_type is None:
                if isinstance(node.body, BlockStmt) or body_type is None:
                    node.return_type = PrimitiveType(location=node.location, name='void')
                elif isinstance(body_type, ArrayType):
                    self.errors.append(SemanticError(
                        "A lambda can't return an array yet - use a named function",
                        node.location
                    ))
                    node.return_type = PrimitiveType(location=node.location, name='void')
                else:
                    node.return_type = body_type
        finally:
            self.current_function_return_type = old_return_type
            if node.scope is not None:
                self.symbol_table.exit_scope()

        return FunctionType(
            parameter_types=[param.param_type for param in node.parameters],
            return_type=node.return_type,
            location=node.location
        )

    def visit_InterpolatedStringExpr(self, node: InterpolatedStringExpr) -> TypeNode:
        """Check interpolated string expression.

        Args:
            node: Interpolated string expression node

        Returns:
            String type
        """
        # "x is {x}" is an ordinary string value anywhere since Task 18.3.3 (it used to work
        # only inside print - Task 15.10). {@N} placeholders still need print/format, which
        # supply the arguments they refer to
        if id(node) not in self.placeholder_texts and any(
                isinstance(s, StringPositionalPart) for s in node.segments):
            self.errors.append(SemanticError(
                "{@1}-style placeholders only work in the text given to print(...) or "
                "format(...) - they refer to the arguments that follow it",
                node.location
            ))

        # Type check each interpolated expression segment (this also populates each
        # expression's inferred_type, which the code generator reads to pick the
        # correct format specifier - see Task 12.3)
        for segment in node.segments:
            if isinstance(segment, StringExprPart):
                segment.expression = self.one_slot(segment.expression)     # "{best}" (D.236)
                expr_type = self.visit(segment.expression)
                if isinstance(expr_type, (EnumType, ErrorType)):
                    continue   # an enum value prints its name (25.2), an Error its message (26)
                # Only single values can be printed - a whole array (Task 15.9, used to crash
                # codegen), struct, or function has no printf format. (void is the error-
                # recovery type - its own error, e.g. an undefined variable, is already
                # reported)
                problem = self.printable_problem(expr_type)  # a struct prints its fields (32.8)
                if problem:
                    self.errors.append(SemanticError(problem, segment.expression.location))
                self.warn_object_text(expr_type, segment.expression.location)   # 32.2f

        return PrimitiveType(location=node.location, name='string')

    def visit_ArrayLiteralExpr(self, node: ArrayLiteralExpr) -> TypeNode:
        """Check array literal and infer its element type.

        Args:
            node: Array literal expression node

        Returns:
            ArrayType with the inferred element type and the literal's length. An empty
            literal's element type is unknown ('void') until matched against a declared
            array type in visit_VarDeclStmt.
        """
        if not node.elements:
            return ArrayType(
                location=node.location,
                element_type=PrimitiveType(location=node.location, name='void'),
                size=0
            )

        element_types = [self.visit(el) for el in node.elements]
        # D.140 (52.11): an array slot of an object type may be null - `[car1, null, car3]`;
        # the slots' type comes from the others (all null: from the declared type, as [] does)
        nulls = [i for i, el in enumerate(node.elements)
                 if isinstance(el, LiteralExpr) and el.type_hint == 'null']
        given = [i for i in range(len(node.elements)) if i not in nulls]
        if nulls:
            if not given:
                return ArrayType(location=node.location,
                                 element_type=PrimitiveType(location=node.location, name='void'),
                                 size=len(node.elements))
            first = element_types[given[0]]
            if not (self.is_class(first) or (isinstance(first, EnumType) and not is_default_enum(first))
                    or getattr(self.struct_declaration(first), 'is_interface', False)):
                self.errors.append(SemanticError(
                    f"A {self.type_to_string(first)} array slot can't be null - only an array of "
                    f"objects or enums may hold null (D.140)", node.elements[nulls[0]].location))
            element_types = [element_types[given[0]] if i in nulls else t
                             for i, t in enumerate(element_types)]
        result_type = element_types[0]

        for i, elem_type in enumerate(element_types[1:], start=1):
            if self.is_numeric_type(result_type) and self.is_numeric_type(elem_type):
                result_type = self.get_wider_type(result_type, elem_type)
            elif not self.types_equal(result_type, elem_type):
                self.errors.append(SemanticError(
                    f"Array elements must have consistent types: element 0 is "
                    f"{self.type_to_string(result_type)}, element {i} is "
                    f"{self.type_to_string(elem_type)}",
                    node.elements[i].location
                ))

        return ArrayType(
            location=node.location,
            element_type=result_type,
            size=len(node.elements)
        )

    def visit_IndexExpr(self, node: IndexExpr) -> TypeNode:
        """Check array index expression: arr[i]

        Args:
            node: Index expression node

        Returns:
            The array's element type (void for error recovery if the target isn't an array)
        """
        if isinstance(node.array, MemberExpr) and node.index is not None:
            indexed = self.property_index_read(node)              # inv.Items[0] (68.1, D.274)
            if indexed is not None:
                return indexed
        self.several_indexes_error(node)                          # a[1, 2] - only a property's
        self._allow_array_call(node.array)  # make()[0] (Task 18.2.4)
        array_type = self.visit(node.array)
        if isinstance(array_type, EnumType) and node.index is not None:
            return self.enum_item_type(node, array_type)        # an enum value's fixed array (47.3, D.191)
        if node.index is None:              # cube[][2] - a view (45.12b, D.149)
            if isinstance(array_type, ArrayType) and array_type.dims:
                return self.many_dims_index(node, array_type, None)
            self.errors.append(SemanticError(
                "[] - an index left out - works on arrays of 2 and 3 dimensions: cube[][2]", node.location))
            return PrimitiveType(location=node.location, name='void')
        index_type = self.visit(node.index)

        # s[i] reads one character of a string - bounds-checked at run time (18.3.2)
        if self._is_string_type(array_type):
            if not (isinstance(index_type, PrimitiveType) and index_type.name == 'int'):
                self.errors.append(SemanticError(
                    f"String index must be int, got {self.type_to_string(index_type)}",
                    node.index.location))
            return PrimitiveType(location=node.location, name='char')

        # m[k] - the value for a key (Task 18.5.2); reading a missing key is a run-time error
        if isinstance(array_type, MapType):
            if not self.types_compatible(array_type.key_type, index_type):
                self.errors.append(SemanticError(
                    f"Map key must be {self.type_to_string(array_type.key_type)}, got "
                    f"{self.type_to_string(index_type)}", node.index.location))
            return array_type.value_type

        # xs[i] - one element of a List, bounds-checked (Task 18.5.1)
        if isinstance(array_type, ListType):
            if not (isinstance(index_type, PrimitiveType) and index_type.name == 'int'):
                self.errors.append(SemanticError(
                    f"List index must be int, got {self.type_to_string(index_type)}",
                    node.index.location))
            return array_type.element_type

        # b[i] reads (or, as a target, writes) one byte - bounds-checked (Task 18.3.8)
        if self._is_bytes_type(array_type):
            if not (isinstance(index_type, PrimitiveType) and index_type.name == 'int'):
                self.errors.append(SemanticError(
                    f"Bytes index must be int, got {self.type_to_string(index_type)}",
                    node.index.location))
            return PrimitiveType(location=node.location, name='byte')

        if not isinstance(array_type, ArrayType):
            self.errors.append(SemanticError(
                f"Cannot index non-array type '{self.type_to_string(array_type)}'",
                node.array.location
            ))
            return PrimitiveType(location=node.location, name='void')
        if array_type.dims:
            return self.many_dims_index(node, array_type, index_type)    # m[1][2] (Task 45.12a)

        if not (isinstance(index_type, PrimitiveType) and index_type.name == 'int'):
            self.errors.append(SemanticError(
                f"Array index must be int, got {self.type_to_string(index_type)}",
                node.index.location
            ))

        return array_type.element_type

    def visit_MemberExpr(self, node: MemberExpr) -> TypeNode:
        """Check struct field access: point.x (Task 18.2.1)

        Returns:
            The field's type (void for error recovery)
        """
        read = self.property_read(node)                         # ship.Name - its get (68.1, D.273)
        if read is None:
            read = self.event_read(node)                        # ok.clicked alone - an error (68.4)
        if read is not None:
            return read
        if isinstance(node.object, IdentifierExpr) and node.object.name in self.NUMBER_CONSTANTS \
                and self.symbol_table.lookup(node.object.name) is None:
            return self.number_constant(node)                   # Double.MAX, Float.NAN (47.9e)
        if node.member not in self.LENGTH_NAMES:
            node.object = self.one_slot(node.object)            # one.size - its slot's field (D.236)
        object_type = self.visit(node.object)
        setting = self.string_setting_read(node, object_type)  # name.maxLength (71.1b)
        if setting is not None:
            return setting
        if isinstance(object_type, EnumType):
            return self.enum_field_type(node, object_type)      # p.mass, p.id, p.enumTypeName (47.3)
        if isinstance(object_type, ErrorType):
            return self.error_member_type(node, object_type)   # err.message, err.path (Task 26)
        if isinstance(object_type, ArrayType) and object_type.dims:
            sizes = self.many_dims_member(node, object_type)    # m.rows, m.length (Task 45.12a)
            if sizes is not None:
                return sizes
        if self.slot_length(node, object_type):                 # cube[1][2][3].length: -1 (45.12b)
            return PrimitiveType(location=node.location, name='int')
        jagged = self.jagged_member(node, object_type)          # j.rows, j[r].columns (45.15, D.163)
        if jagged is not None:
            return jagged
        if getattr(object_type, 'name', None) == 'money' and isinstance(object_type, PrimitiveType):
            kind = self.MONEY_FIELDS.get(node.member)              # m.value, m.scale, m.currency, m.symbol (47.2)
            if kind is None:
                self.errors.append(SemanticError(
                    f"money has no field '{node.member}' - value, scale, currency, symbol", node.location))
                kind = 'void'
            node.money_field = node.member
            return PrimitiveType(location=node.location, name=kind)
        struct = self.struct_declaration(object_type)
        if struct is None and node.member in self.LENGTH_NAMES and self._has_length(object_type):
            # `x.length` / `x.len` without brackets (Task 30.8): checked as the call x.len(),
            # which the generator emits in this node's place
            call = CallExpr(location=node.location,
                            callee=MemberExpr(location=node.location, object=node.object,
                                              member=node.member),
                            arguments=[])
            self.checked_receivers[id(node.object)] = object_type
            node.length_call = call
            return self.visit(call)
        if struct is None:
            self.errors.append(SemanticError(
                f"Cannot read field '{node.member}' of a value of type "
                f"{self.type_to_string(object_type)} - only structs have fields",
                node.location
            ))
            return PrimitiveType(location=node.location, name='void')

        member_type = self.struct_member_type(node, struct, object_type)   # Task 32.8
        if member_type is not None:
            self._check_private_field(node, struct)
            return member_type
        static = self._static_through_object(node, struct)
        if static is not None:
            return static

        fields = flat_field_names(struct, self.struct_named)
        if struct.is_interface or not fields:
            # an interface (Collection<string>) or a type without fields: say what it is and what it has -
            # never "Struct ... (its fields: )" with an empty list (2026-12-29)
            kind = 'interface' if struct.is_interface else ('class' if struct.is_class else 'struct')
            methods = sorted({m.name.split('.')[-1] for m in getattr(struct, 'methods', []) or []
                              if not m.name.split('.')[-1].startswith(('get_', 'set_', '__'))})
            has = f"its functions: {', '.join(methods)}" if methods else 'it has no fields or functions'
            self.errors.append(SemanticError(
                f"{kind.capitalize()} '{struct.name}' has no field or function '{node.member}' ({has})",
                node.location))
            return PrimitiveType(location=node.location, name='void')
        self.errors.append(SemanticError(
            f"Struct '{struct.name}' has no field '{node.member}' (its fields: "
            f"{', '.join(fields)})",
            node.location
        ))
        return PrimitiveType(location=node.location, name='void')

    # ========================================================================
    # Statement Visitors
    # ========================================================================

    def visit_ExpressionStmt(self, node: ExpressionStmt) -> None:
        """Check expression statement.

        Args:
            node: Expression statement node
        """
        self._allow_array_call(node.expression)  # calling make() and ignoring the result
        self.visit(node.expression)

    def visit_VarDeclStmt(self, node: VarDeclStmt) -> None:
        """Check variable declaration type matches initializer.

        Args:
            node: Variable declaration statement node
        """
        if node.initializer is not None and not node.inferred and self.takes_value(node.var_type):
            node.initializer = self.one_slot(node.initializer)      # int n = best (D.236)
        if node.inferred and not self.check_inferred_declaration(node):
            return      # `let x` / `var x` with no value yet, or a value with no type (46.1)
        self._check_collection_type(node.var_type, node.location)   # Task 18.5
        if isinstance(node.var_type, ErrorType) and node.initializer is not None \
                and node.error_name is None:
            # `Error e = save(ship)` - an expression that isn't an Error: capture its error
            # (Task 26); `Error e = Error("x")` - an ordinary Error value
            init_type = self.visit(node.initializer)
            node.capture_only = not isinstance(init_type, ErrorType)
            return
        if isinstance(node.var_type, ArrayType) and not node.var_type.dims \
                and node.initializer is not None and self.is_view_value(node.initializer):
            self.check_view_copy(node)                     # int[] row = m[1] - a copy (45.12b, D.149)
            return
        if isinstance(node.var_type, ArrayType) and node.initializer is not None \
                and self.check_array_from_name(node):
            return                                         # int[2][3] n = m / byVal m (45.12e, D.025)
        if isinstance(node.var_type, ArrayType) and node.var_type.dims:
            self.check_many_dims_declaration(node)         # int[2][3] m (Task 45.12a)
            return
        if isinstance(node.var_type, ArrayType):
            self._check_array_var_decl(node)
            return

        if isinstance(node.var_type, FunctionType):
            self._check_function_type_supported(node.var_type, node.location)
            # No null functions yet - calling one would crash (nullability is Task 14)
            if node.initializer is None:
                self.errors.append(SemanticError(
                    f"Function variable '{node.name}' must be initialized with a function",
                    node.location
                ))
                return

        start_size = getattr(node.var_type, 'start_size', None)
        if start_size is not None and node.initializer is not None:
            # int:[3] g = [1, 2, 3] - the size and the values agree, as int[3] a = [...] (45.3b)
            count = len(node.initializer.elements) if isinstance(node.initializer, ArrayLiteralExpr) else None
            if count != start_size:
                given = f"{count} values" if count is not None else "a value of another size"
                self.errors.append(SemanticError(
                    f"'{node.name}' is {self.type_to_string(node.var_type.element_type)}:[{start_size}] but is "
                    f"given {given} - give its size or its values (int:[] {node.name} = [...])", node.location))
        if node.initializer:
            init_type = self._visit_value_for(node.var_type, node.initializer)
            self.string_limit_declared(node)               # name.maxLength set in this function (71.1b)
            if not self.types_compatible(node.var_type, init_type):
                self.errors.append(SemanticError(
                    f"Cannot assign {self.type_to_string(init_type)} to variable of type {self.type_to_string(node.var_type)}",
                    node.location
                ))

    def _check_array_var_decl(self, node: VarDeclStmt) -> None:
        """Check an array variable declaration and resolve its size if not given explicitly.

        Fixed-size arrays only (Task 9 v1): the size must come from an explicit `[N]` in
        the type, an array literal initializer, or both (in which case they must agree).
        If the type didn't specify a size, it's set here from the initializer's length -
        the same "mutate the shared type node in place" pattern used for `inferred_type`.

        Args:
            node: Variable declaration statement node (node.var_type is an ArrayType)
        """
        array_type: ArrayType = node.var_type
        if isinstance(node.initializer, LiteralExpr) and node.initializer.type_hint == 'null':
            self.errors.append(SemanticError(self.null_collection(array_type),
                                             node.initializer.location))
            return

        if not node.initializer:
            if array_type.size is None and getattr(node, 'is_fixed', False):
                self.errors.append(SemanticError(
                    f"fixed needs its size - fixed {self.type_to_string(array_type.element_type)}[3] "
                    f"{node.name}, or its values: fixed {self.type_to_string(array_type.element_type)}[] "
                    f"{node.name} = [...] (D.141)", node.location))
            elif array_type.size is None:
                array_type.size = 0       # `int[] e` - an empty array, size 0 (Task 45.2, D.141)
            return

        self._allow_array_call(node.initializer)  # int[3] a = make() (Task 18.2.4)
        init_type = self.visit(node.initializer)
        if not isinstance(init_type, ArrayType):
            self.errors.append(SemanticError(
                f"Cannot initialize array '{node.name}' with non-array value of type "
                f"{self.type_to_string(init_type)}",
                node.location
            ))
            return

        # An array returned by a function is copied in (Task 18.2.4)
        if isinstance(node.initializer, CallExpr):
            if node.is_const:
                self.errors.append(SemanticError(
                    f"const array '{node.name}' must be initialized with an array literal - "
                    f"copying a returned array into a const array isn't supported yet",
                    node.location
                ))
            if array_type.size is None:
                array_type.size = init_type.size
            self._check_array_copy(f"array '{node.name}'", array_type, init_type, node.location)
            return

        # Only an array literal can initialize an array. `int[] b = a` used to pass this
        # check and then fail in GCC ("invalid initializer"), since C can't initialize one
        # array from another - and whether it should copy or share is an undecided design
        # question, more pressing now that array parameters exist (Task 18.1.2)
        if not isinstance(node.initializer, ArrayLiteralExpr):
            self.errors.append(SemanticError(
                f"Array '{node.name}' must be initialized with an array literal (e.g. "
                f"[1, 2, 3]) - initializing an array from another array isn't supported yet; "
                f"copy the elements one by one",
                node.location
            ))
            return

        if array_type.size is None:
            array_type.size = init_type.size
        elif init_type.size is not None and array_type.size != init_type.size:
            self.errors.append(SemanticError(
                f"Array '{node.name}' declared with size {array_type.size} but initializer "
                f"has {init_type.size} element(s)",
                node.location
            ))

        # Every slot null - `Car[] cars = [null, null]` (D.140): the declared type gives them
        all_null = all(isinstance(el, LiteralExpr) and el.type_hint == 'null'
                       for el in node.initializer.elements) and node.initializer.elements
        if all_null:
            held = array_type.element_type
            if self.is_class(held) or (isinstance(held, EnumType) and not is_default_enum(held)) \
                    or getattr(self.struct_declaration(held), 'is_interface', False):
                init_type.element_type = held
                node.initializer.inferred_type = ArrayType(location=init_type.location,
                                                           element_type=held, size=init_type.size)
            else:
                self.errors.append(SemanticError(
                    f"A {self.type_to_string(held)} array slot can't be null - only an array of "
                    f"objects or enums may hold null (D.140)", node.location))
            return
        # Skip the element-type check for an empty literal - there's nothing to compare. A short or
        # byte array takes written numbers that each fit (`short[2] s = [1, -2]`, 47.1)
        elements = getattr(node.initializer, 'elements', None) or []
        held = getattr(array_type.element_type, 'name', None)
        if held in ('decimal', 'money') and elements:
            for element in elements:       # decimal[2] a = [1.1, 2.2] - each written number exact (47.8, 47.2)
                convert = self.to_decimal if held == 'decimal' else self.to_money
                convert(element, getattr(element, 'inferred_type', None))
            init_type.element_type = array_type.element_type
        each_fits = bool(elements) and all_of(
            self.types_compatible(array_type.element_type, getattr(e, 'inferred_type', None)) for e in elements)
        if init_type.size and not each_fits \
                and not self.types_compatible(array_type.element_type, init_type.element_type):
            self.errors.append(SemanticError(
                f"Cannot initialize {self.type_to_string(array_type.element_type)}[] with "
                f"elements of type {self.type_to_string(init_type.element_type)}",
                node.location
            ))

    def visit_AssignmentStmt(self, node: AssignmentStmt) -> None:
        """Check assignment type compatibility.

        Assignment target is either a plain variable (IdentifierExpr) or an array element
        (IndexExpr, e.g. arr[i] = value) - Task 9 v1 does not support reassigning an array
        as a whole (arr = [...] after declaration), since a C array isn't assignable that
        way once declared; only per-element assignment is allowed.

        Args:
            node: Assignment statement node
        """
        self._assign_target = node.target                  # `ship.MAX_CREW = 5` - an error (68.2)
        if isinstance(node.target, MemberExpr) and self.event_change(node):
            return                                          # ok.clicked += h (68.4, D.277)
        if node.compound:                                 # `c += 5`, `i++` (Task 66.1, 66.2, D.247)
            name = getattr(self._typed_once(node.target), 'name', None)
            if node.compound in ('++', '--') and name is not None \
                    and name not in ('int', 'long', 'short', 'byte', 'int128', 'int256'):
                self.errors.append(SemanticError(
                    f"'{node.compound}' works on whole numbers only - this is a {name}; write "
                    f"x = x {node.compound[0]} 1 (D.247)", node.location))
                return
            if name in ('short', 'byte') and not getattr(node, 'narrowed', False):
                # a short's `s * 2` is an int - back to a short, checked: past its range an OverflowError
                node.narrowed = True
                convert = 'toShort' if name == 'short' else 'toByte'
                node.value = CallExpr(location=node.value.location,
                                      callee=IdentifierExpr(location=node.value.location, name=convert),
                                      arguments=[node.value])
        if isinstance(node.target, MemberExpr) and self.string_setting_write(node):
            return                                          # name.maxLength = 50 (71.1b, D.291)
        if isinstance(node.target, (MemberExpr, IndexExpr)) and self.property_write(node):
            return                                          # ship.Name = x - its set (68.1, D.273)
        # `s = null` on a Default type (32.5b): the old object goes, a new default one comes
        if isinstance(node.value, LiteralExpr) and node.value.type_hint == 'null' \
                and isinstance(node.target, (IdentifierExpr, MemberExpr)):
            kind = self._typed_once(node.target)
            if self.is_default_type(kind):
                from .interfaces import default_object
                node.value = default_object(kind.name, node.value.location)
        if isinstance(node.target, IdentifierExpr):
            target = self.symbol_table.lookup(node.target.name)
            if self.takes_value(getattr(target, 'data_type', None)):
                node.value = self.one_slot(node.value)       # n = best (D.236)
            elif self.one_slot(node.target) is not node.target \
                    and not isinstance(node.value, (ArrayLiteralExpr, CallExpr)) \
                    and self.takes_value(self.visit(node.value)):
                name = node.target.name
                self.errors.append(SemanticError(
                    f"'{name}' is a one-slot array - it is read as its slot, but a write names the slot: "
                    f"{name}[0] = ... (D.236)", node.location))
                return
        elif isinstance(node.target, IndexExpr):
            node.value = self.one_slot(node.value)           # xs[2] = best (D.236)
        if isinstance(node.target, IdentifierExpr):
            self._check_identifier_assignment(node)
        elif isinstance(node.target, IndexExpr):
            self._check_index_assignment(node)
        elif isinstance(node.target, MemberExpr):
            if self.enum_field_assigned(node.target):          # EARTH.mass = 1.0 (47.3, D.190)
                return
            self._check_member_assignment(node)
            self.string_field_assigned(node)               # c.name = x - the field's own limit (71.1c)
        elif type(node.target).__name__ == 'SettingExpr':
            self.errors.append(SemanticError(
                "Fusion.Settings is read only - it says how the app is built; an app keeps its own settings "
                "in its own code (D.232)", node.target.location))
        elif isinstance(node.target, LoopCountExpr):
            self.errors.append(SemanticError(
                "'loopCounter' is read only - the compiler counts the passes (D.235)", node.target.location))
        else:
            self.errors.append(SemanticError(
                "Assignment target must be an identifier, array index, or struct field",
                node.target.location
            ))

    def _check_identifier_assignment(self, node: AssignmentStmt) -> None:
        """Check assignment to a plain variable: x = value"""
        target_name = node.target.name

        symbol = self.scoped_lookup(node.target)
        if not symbol:
            self.errors.append(SemanticError(
                f"Undefined variable: '{target_name}'",
                node.location, fix=spelling_from(self.symbol_table, target_name)
            ))
            return

        self._check_static_access(target_name, symbol, node.location)    # Task 32.2c
        if symbol.data_type is not None:
            node.target.inferred_type = symbol.data_type   # the code generator sets by it (32.6)
        if symbol.data_type is None and isinstance(getattr(symbol, 'declaration', None), VarDeclStmt):
            self.first_value(node, symbol)     # `let total` ... `total = 100` (Task 46.1)
            return
        later = set_later(symbol)              # its one assignment - check_set_once checks it

        if isinstance(symbol.data_type, ArrayType) and isinstance(node.value, LiteralExpr) \
                and node.value.type_hint == 'null':
            self.errors.append(SemanticError(self.null_collection(symbol.data_type),
                                             node.value.location))
            return
        if isinstance(symbol.data_type, (ArrayType, ListType)) \
                and getattr(getattr(symbol, 'declaration', None), 'is_fixed', False) \
                        and not isinstance(node.value, CallExpr if isinstance(symbol.data_type, ArrayType) else type(None)):
            self.errors.append(SemanticError(                      # D.141 (45.14, 45.10)
                f"'{target_name}' is fixed - its size never changes; set its slots ({target_name}[i] = ...), "
                f"or declare it without fixed", node.location))
            node.target.many_ok_target = True                      # not "used as a whole" as well
            return
        if isinstance(symbol.data_type, ArrayType) and symbol.data_type.dims:
            if symbol.is_constant and not later:
                self.errors.append(SemanticError(f"Cannot assign to constant: '{target_name}'", node.location))
            self.check_many_dims_replace(node, symbol)      # m = [[...]] / n / make() (45.12e)
            return
        if isinstance(symbol.data_type, ArrayType):
            # A whole array can be replaced by one a function returns (Task 18.2.4) - copied
            # element by element. From another array variable it still isn't supported
            if isinstance(node.value, CallExpr):
                if symbol.is_constant and not later:
                    self.errors.append(SemanticError(
                        f"Cannot assign to constant: '{target_name}'", node.location))
                self._allow_array_call(node.value)
                value_type = self.visit(node.value)
                self._check_array_copy(f"array '{target_name}'", symbol.data_type, value_type,
                                       node.location)
                return
            self.errors.append(SemanticError(
                f"Cannot reassign array '{target_name}' as a whole - assign to individual "
                f"elements instead (e.g. {target_name}[i] = value), or assign the array a "
                f"function returns ({target_name} = make())",
                node.location
            ))
            return

        if symbol.is_constant and not later:
            if symbol.symbol_type == 'parameter':        # `let int a` (Task 46.1)
                message = f"'{target_name}' is a let parameter - it can't change in the function"
            elif getattr(getattr(symbol, 'declaration', None), 'inferred', None) == 'let':
                message = f"'{target_name}' is a let - it can't change once set"
            else:
                message = f"Cannot assign to constant: '{target_name}'"
            self.errors.append(SemanticError(message, node.location))

        value_type = self._visit_value_for(symbol.data_type, node.value)
        self.string_limit_assigned(node, symbol)           # a string with its own limit (71.1b, D.288)
        if not self.types_compatible(symbol.data_type, value_type):
            self.errors.append(SemanticError(
                f"Cannot assign {self.type_to_string(value_type)} to variable of type {self.type_to_string(symbol.data_type)}",
                node.location
            ))

    def _check_index_assignment(self, node: AssignmentStmt) -> None:
        """Check assignment to an array element: arr[i] = value"""
        target: IndexExpr = node.target

        # visit_IndexExpr validates the array/index types and returns the element type
        element_type = self.visit(target)

        if self._is_string_type(getattr(target.array, 'inferred_type', None)):
            self._check_string_put(node, element_type)
            return

        # The array may be a variable, or a field of one (`p.scores[0] = 1`, Task 18.2.3)
        root = self._root_variable(target.array)
        if root is not None:
            array_symbol = self.symbol_table.lookup(root.name)
            if self._is_fixed(array_symbol, root.name):
                if root is target.array:
                    message = f"Cannot assign to element of constant array '{root.name}'"
                else:
                    message = f"Cannot assign to an element of an array inside constant '{root.name}'"
                self.errors.append(SemanticError(message, node.location))

        value_type = self._visit_value_for(element_type, node.value)
        if not self.types_compatible(element_type, value_type):
            hint = ''
            if isinstance(element_type, PrimitiveType) and element_type.name == 'byte':
                hint = " - a byte holds 0-255; use toByte(n) to convert an int with a check"
            self.errors.append(SemanticError(
                f"Cannot assign {self.type_to_string(value_type)} to array element of type "
                f"{self.type_to_string(element_type)}{hint}",
                node.location
            ))

    def _check_string_put(self, node: AssignmentStmt, element_type) -> None:
        """`s[i] = c` changes one character of a stored string (Task 29.1): the string must
        be held by a variable (or its field / element) that isn't const, and the value is a
        char."""
        target: IndexExpr = node.target
        root = self._root_variable(target.array)
        symbol = self.symbol_table.lookup(root.name) if root is not None else None
        if root is None:
            self.errors.append(SemanticError(
                "Only a stored string can be changed in place - keep it in a variable first",
                node.location))
        elif self._is_fixed(symbol, root.name):
            if root is target.array:
                message = (f"Cannot change a character of constant '{root.name}' - a const "
                           f"string is fixed")
            else:
                message = (f"Cannot change a string inside constant '{root.name}' - "
                           f"everything in a const is fixed")
            self.errors.append(SemanticError(message, node.location))
        elif isinstance(target.array, MemberExpr) and not self.structs_config.string_mutable:
            self.errors.append(SemanticError(
                f"String field '{target.array.member}' can't be changed after the struct is "
                f"created - the project sets [structs] stringMutable = false",
                node.location))
        # its limit, as a character of another size can change the text's bytes (71.1b): maxLength or fixed(n)
        if self.has_own_settings(target.array):                    # a local, module variable, field, parameter (71.1c)
            node.put_limit = 'own'
        elif isinstance(getattr(getattr(target.array, 'inferred_type', None), 'fixed_max', None), int):
            node.put_limit = target.array.inferred_type.fixed_max
        value_type = self.visit(node.value)
        if not self.types_compatible(element_type, value_type):
            self.errors.append(SemanticError(
                f"Cannot assign {self.type_to_string(value_type)} to a character of a string "
                f"- s[i] holds a char ('X')", node.location))

    def _check_member_assignment(self, node: AssignmentStmt) -> None:
        """Check assignment to a struct field: point.x = value (Task 18.2.1)

        The struct must be stored in a variable (not, say, a function's return value, which
        C can't assign into), which must not be const. A string field can't be changed after
        construction when the project sets [structs] string_mutable = false.
        """
        target: MemberExpr = node.target
        field_type = self.visit(target)

        if isinstance(field_type, ArrayType):
            if isinstance(node.value, CallExpr):
                # Replaced by an array a function returns (Task 18.2.4)
                root = self._root_variable(target.object)
                symbol = self.symbol_table.lookup(root.name) if root is not None else None
                if root is None:
                    self.errors.append(SemanticError(
                        f"Can only assign to field '{target.member}' of a struct stored in a "
                        f"variable", node.location))
                elif self._is_fixed(symbol, root.name):
                    self.errors.append(SemanticError(
                        f"Cannot assign to field '{target.member}' of constant '{root.name}'",
                        node.location))
                self._allow_array_call(node.value)
                value_type = self.visit(node.value)
                self._check_array_copy(f"field '{target.member}'", field_type, value_type,
                                       node.location)
                return
            self.errors.append(SemanticError(
                f"Cannot assign array field '{target.member}' as a whole - assign its elements "
                f"instead (e.g. ...{target.member}[i] = value)",
                node.location
            ))
            return

        root = self._root_variable(target.object)
        through_object = self._through_object(target.object)    # Task 32.10b
        if root is None and not through_object:
            self.errors.append(SemanticError(
                f"Can only assign to field '{target.member}' of a struct stored in a variable",
                node.location
            ))
        elif root is not None and not through_object:
            symbol = self.symbol_table.lookup(root.name)
            if self._is_fixed(symbol, root.name):
                self.errors.append(SemanticError(
                    f"Cannot assign to field '{target.member}' of constant '{root.name}'",
                    node.location
                ))

        struct = self.struct_declaration(getattr(target.object, 'inferred_type', None))
        field = next((f for f in struct.fields if f.name == target.member), None) if struct else None
        if field is not None and isinstance(field_type, PrimitiveType) and field_type.name == 'string' \
                and not self.structs_config.string_mutable:
            self.errors.append(SemanticError(
                f"String field '{field.name}' of struct '{struct.name}' can't be changed after "
                f"the struct is created - the project sets [structs] stringMutable = false",
                node.location
            ))

        value_type = self._visit_value_for(field_type, node.value)
        if not self.types_compatible(field_type, value_type):
            self.errors.append(SemanticError(
                f"Cannot assign {self.type_to_string(value_type)} to field '{target.member}' "
                f"of type {self.type_to_string(field_type)}",
                node.location
            ))
        if field is not None:
            self.check_string_field_value(struct.name, field, node.value)

    def _check_array_copy(self, target: str, expected: ArrayType, actual: TypeNode,
                          location) -> bool:
        """Check that an array value can be copied into `expected` element by element
        (Task 18.2.4): same element type exactly (the copy is byte-for-byte, so no int ->
        float promotion), and the same, known size.

        Returns:
            True if it can
        """
        if not isinstance(actual, ArrayType):
            self.errors.append(SemanticError(
                f"Cannot copy {self.type_to_string(actual)} into {target} of type "
                f"{self.type_to_string(expected)}", location))
            return False
        if not self.types_equal(expected.element_type, actual.element_type):
            self.errors.append(SemanticError(
                f"Cannot copy {self.type_to_string(actual)} into {target} of type "
                f"{self.type_to_string(expected)} - element types must match exactly",
                location))
            return False
        if actual.size is None:
            self.errors.append(SemanticError(
                f"Cannot copy into {target}: the array's size is only known at run time",
                location))
            return False
        if expected.size != actual.size:
            self.errors.append(SemanticError(
                f"Cannot copy {self.type_to_string(actual)} into {target} of type "
                f"{self.type_to_string(expected)} - the sizes differ", location))
            return False
        return True

    def _check_array_return(self, node: ReturnStmt) -> None:
        """Check `return <value>` in a function returning a fixed-size array (Task 18.2.4).

        The value can be an array literal of exactly the right size (numbers may be
        promoted, as in any array literal), or any array of exactly the same type and size -
        a variable, parameter, struct field, or another call returning one. It's copied.
        """
        expected: ArrayType = self.current_function_return_type
        self._allow_array_call(node.value)
        actual = self.visit(node.value)
        if expected.size is None:
            return  # the unsized return type is already reported by the name resolver
        if isinstance(node.value, ArrayLiteralExpr):
            if len(node.value.elements) != expected.size:
                self.errors.append(SemanticError(
                    f"Returned array has {len(node.value.elements)} element(s), but the "
                    f"function returns {self.type_to_string(expected)}", node.location))
            elif node.value.elements and not self.types_compatible(expected.element_type,
                                                                    actual.element_type):
                self.errors.append(SemanticError(
                    f"Returned array has elements of type "
                    f"{self.type_to_string(actual.element_type)}, but the function returns "
                    f"{self.type_to_string(expected)}", node.location))
            return
        self._check_array_copy("the returned array", expected, actual, node.location)

    def visit_ReturnStmt(self, node: ReturnStmt) -> None:
        """Check return type matches function return type.

        Args:
            node: Return statement node
        """
        if not self.current_function_return_type:
            self.errors.append(SemanticError(
                "Return statement outside function",
                node.location
            ))
            return

        if node.value and isinstance(self.current_function_return_type, ArrayType):
            self._check_array_return(node)
        elif node.value:
            if self.takes_value(self.current_function_return_type):
                node.value = self.one_slot(node.value)       # return best (D.236)
            return_type = self._visit_value_for(self.current_function_return_type, node.value)
            if isinstance(return_type, ErrorType):
                # `return Error(...)` - the function fails. Allowed in any function: `, Error`
                # in the signature is only a marker (user decision 2026-10-16, Task 26.7)
                node.raises = True
                return
            if not self.types_compatible(self.current_function_return_type, return_type):
                self.errors.append(SemanticError(
                    f"Return type {self.type_to_string(return_type)} does not match function return type {self.type_to_string(self.current_function_return_type)}",
                    node.location
                ))
        else:
            # No return value (empty return statement)
            if not isinstance(self.current_function_return_type, PrimitiveType) or \
               self.current_function_return_type.name != 'void':
                self.errors.append(SemanticError(
                    f"Function must return {self.type_to_string(self.current_function_return_type)}",
                    node.location
                ))

    def visit_IfStmt(self, node: IfStmt) -> None:
        """Check if statement condition is bool.

        Args:
            node: If statement node
        """
        node.condition = self.numbers_as_bool(self.one_slot(node.condition))     # `if count` (Task 30.9)
        condition_type = self.condition_type(node, 'condition')   # `if err` (Task 26)
        if not self.is_bool_type(condition_type):
            self.errors.append(SemanticError(
                f"If condition must be bool, got {self.type_to_string(condition_type)}",
                node.condition.location
            ))
        elif has_setting(node.condition):
            decided = constant_value(node.condition)        # if Fusion.Settings.safety.mode == "fast" (D.232)
            if isinstance(decided, bool):
                node.decided = decided                      # only that branch is built

        # Check branches
        self.visit(node.then_branch)
        if node.else_branch:
            self.visit(node.else_branch)

    def visit_GuardStmt(self, node) -> None:
        """`case x if x < 0` - the guard is a condition (Task 66.5, D.246)."""
        node.condition = self.numbers_as_bool(self.one_slot(node.condition))
        condition_type = self.visit(node.condition)
        if not self.is_bool_type(condition_type):
            self.errors.append(SemanticError(
                f"A case's guard (case x if ...) must be bool, got {self.type_to_string(condition_type)}",
                node.condition.location))

    def numbers_as_bool(self, condition):
        """Numbers as conditions (Task 30.9, [conditions] numbers): in an `if` / `while`
        condition - and inside its `and` / `or` / `not` - a number becomes `n > 0`
        ("positive", the default) or `n != 0` ("nonzero"); `count == true` compares by the same
        rule. "off": nothing changes, and a number is the usual "must be bool" error. Only
        conditions - `bool b = count` stays an error. Returns the (possibly new) condition."""
        if self.number_conditions not in ('positive', 'nonzero'):
            return condition
        if isinstance(condition, BinaryExpr) and condition.operator in ('and', 'or', '&&', '||'):
            condition.left = self.numbers_as_bool(condition.left)
            condition.right = self.numbers_as_bool(condition.right)
            return condition
        if isinstance(condition, UnaryExpr) and condition.operator in ('not', '!'):
            condition.operand = self.numbers_as_bool(condition.operand)
            return condition
        if isinstance(condition, BinaryExpr) and condition.operator in ('==', '!='):
            # `count == true` - the number side by the same rule (`===` stays strict)
            left, right = self._typed_once(condition.left), self._typed_once(condition.right)
            if self.is_bool_type(right) and self.is_numeric_type(left):
                condition.left = self._number_test(condition.left)
            elif self.is_bool_type(left) and self.is_numeric_type(right):
                condition.right = self._number_test(condition.right)
            return condition
        if self.is_numeric_type(self._typed_once(condition)):
            return self._number_test(condition)
        return condition

    def _typed_once(self, expr):
        """An expression's type, remembered so checking it again doesn't repeat its errors."""
        result = self.visit(expr)
        self.checked_receivers[id(expr)] = result
        return result

    def _number_test(self, expr) -> BinaryExpr:
        operator = '>' if self.number_conditions == 'positive' else '!='
        return BinaryExpr(location=expr.location, left=expr, operator=operator,
                          right=LiteralExpr(location=expr.location, value=0, type_hint='int'))

    def visit_WidenExpr(self, node) -> TypeNode:
        if getattr(getattr(node, 'operand', None), 'inferred_type', None) is None:
            self.visit(node.operand)
        target = getattr(node, 'inferred_type', None)
        return target if isinstance(target, PrimitiveType) else PrimitiveType(location=node.location, name='float')

    def visit_UncheckedStmt(self, node) -> None:
        """unchecked: arithmetic inside wraps around (Task 27.2d)."""
        self.unchecked_depth += 1
        try:
            self.visit(node.body)
        finally:
            self.unchecked_depth -= 1

    def visit_WhileStmt(self, node: WhileStmt) -> None:
        """Check while loop condition is bool.

        Args:
            node: While statement node
        """
        node.condition = self.numbers_as_bool(self.one_slot(node.condition))     # `while left` (Task 30.9)
        condition_type = self.condition_type(node, 'condition')   # `while not err` (Task 26)
        if not self.is_bool_type(condition_type):
            self.errors.append(SemanticError(
                f"While condition must be bool, got {self.type_to_string(condition_type)}",
                node.condition.location
            ))

        # Check body
        self.enter_loop(node)                                    # loopCounter (61.1b)
        try:
            self.visit(node.body)
        finally:
            self.leave_loop()

    def visit_ForStmt(self, node: ForStmt) -> None:
        """Check for loop (basic check for now).

        Args:
            node: For statement node
        """
        # range(...), a List or an array - the loop variable gets the element type (18.5.1)
        self._check_for_iterable(node)

        # Note: the loop variable lives in its own scope (node.scope, populated by
        # NameResolver - see Task 12.6), one level above the body's own block scope. No
        # explicit enter/exit needed here: node.body is a BlockStmt, and visit_BlockStmt
        # reuses node.body.scope, whose .parent chain already includes this for-scope -
        # that's enough for lookup_recursive to find the loop variable from inside the body.

        # Check body - an array of many dimensions looped over can't expand inside (45.12d, D.058)
        loop = getattr(node, 'dims_loop', None)
        looped = getattr(self, 'looped_grids', [])
        self.looped_grids = looped
        root = loop[2] if loop is not None and len(loop) > 2 else None
        if root is not None:
            looped.append(root)
        self.enter_loop(node)                                    # loopCounter (61.1b)
        try:
            self.visit(node.body)
        finally:
            self.leave_loop()
            if root is not None:
                looped.pop()

    def visit_BlockStmt(self, node: BlockStmt) -> None:
        """Check all statements in block.

        Block scoping (Task 12.6): reuses the exact Scope object NameResolver already
        created and populated for this block (node.scope), so lookups here see the same
        symbols NameResolver saw, without redeclaring anything. Falls back to creating a
        fresh scope if node.scope is unset, which happens when code constructs/type-checks
        a BlockStmt directly without running NameResolver first (some unit tests do); the
        fresh scope still chains to whatever the caller's current scope is via `parent`,
        so lookups to anything already in scope keep working.

        Args:
            node: Block statement node
        """
        if node.scope is not None:
            self.symbol_table.enter_existing_scope(node.scope)
        else:
            self.symbol_table.enter_scope(f"block:{id(node)}")

        sets_up = getattr(node, 'sets_up', None)      # form B on a local (Task 32.2d)
        if sets_up is not None:
            self.setting_up = getattr(self, 'setting_up', ()) + (sets_up,)
        try:
            for stmt in node.statements:
                self.visit(stmt)
        finally:
            self.symbol_table.exit_scope()
            if sets_up is not None:
                self.setting_up = self.setting_up[:-1]

    def is_class_object(self, type_node) -> bool:
        return getattr(self.struct_declaration(type_node), 'is_class', False)

    def _is_fixed(self, symbol, name: str) -> bool:
        """A const / let that can't change here. Its own set-up block (form B) may still
        change it - the object is still being set up (user, 2026-10-30)."""
        return symbol is not None and symbol.is_constant \
            and name not in getattr(self, 'setting_up', ())

    def visit_AssertStmt(self, node) -> None:
        """`assert cond, "message"` (Task 62.2, D.238): a bool condition and written text; all constants - decided
        here, a false one a compile error with its message."""
        node.condition = self.numbers_as_bool(self.one_slot(node.condition))
        condition_type = self.visit(node.condition)
        if not self.is_bool_type(condition_type):
            self.errors.append(SemanticError(
                f"An assert's condition must be bool, got {self.type_to_string(condition_type)}",
                node.condition.location))
            return
        if node.message is not None and not (isinstance(node.message, LiteralExpr)
                                             and node.message.type_hint == 'string'):
            self.errors.append(SemanticError(
                "An assert's message is written text - assert total > 0, \"no total\" (D.238)", node.message.location))
            return
        values = getattr(self, 'const_values', None)
        node.decided = assert_value(node.condition, values) if values is not None else None
        if node.decided is False:
            said = f" - {node.message.value}" if node.message is not None else ""
            self.errors.append(SemanticError(
                f"This assert is false while compiling{said} (D.238)", node.location))

    def visit_BreakStmt(self, node: BreakStmt) -> None:
        """Check break statement.

        Args:
            node: Break statement node
        """
        # Break statements are validated by ControlFlowValidator
        # No type checking needed here
        pass

    def visit_ContinueStmt(self, node: ContinueStmt) -> None:
        """Check continue statement.

        Args:
            node: Continue statement node
        """
        # Continue statements are validated by ControlFlowValidator
        # No type checking needed here
        pass

    # ========================================================================
    # Declaration Visitors
    # ========================================================================

    def visit_FunctionDecl(self, node: FunctionDecl) -> None:
        """Check function declaration.

        NOTE: This visitor is not used when called from SemanticAnalyzer,
        which manually manages scopes. This is only used for standalone
        type checking in tests.

        Args:
            node: Function declaration node
        """
        # Set current function return type
        old_return_type = self.current_function_return_type
        self.current_function_return_type = node.return_type
        old_limits, self.string_limits = getattr(self, 'string_limits', {}), getattr(node, 'string_limits', {})

        # Enter function scope (parameters are registered here by NameResolver)
        self.symbol_table.enter_scope(f"function:{node.name}")

        try:
            # Check parameters
            for param in node.parameters:
                self.visit(param)

            # Check body
            self.visit(node.body)
        finally:
            # Always exit scope
            try:
                self.symbol_table.exit_scope()
            except:
                pass  # Scope already exited

        self.current_function_return_type = old_return_type
        self.string_limits = old_limits

    def visit_ParameterDecl(self, node: ParameterDecl) -> None:
        """Check parameter declaration.

        Args:
            node: Parameter declaration node
        """
        self._check_function_type_supported(node.param_type, node.location)
        self._check_collection_type(node.param_type, node.location)   # Task 18.5
        if node.written_by_ref and not self._is_collection(node.param_type):
            self.errors.append(SemanticError(
                f"byRef works on a List or Map parameter (shared already); a parameter of "
                f"type {self.type_to_string(node.param_type)} that changes the caller's value "
                f"comes later", node.location))

        # Check default value type if present
        if node.default_value:
            default_type = self.visit(node.default_value)
            if not self.types_compatible(node.param_type, default_type):
                self.errors.append(SemanticError(
                    f"Default value type {self.type_to_string(default_type)} does not match parameter type {self.type_to_string(node.param_type)}",
                    node.location
                ))

    def visit_StructDecl(self, node: StructDecl) -> None:
        """Check a struct's field defaults (Task 18.2.1): each must suit its field's type,
        and string defaults follow the project's string-length rules."""
        for field in node.fields + node.static_fields:
            if getattr(field.default_value, 'made_by_default', False):
                continue        # Settings() for a Default type - the code generator calls it (32.5b)
            if field in node.static_fields:
                continue
            # Array and struct fields can't have defaults - already reported by the name
            # resolver, so don't add a second, type-mismatch error (Task 18.2.3)
            if field.default_value is None or isinstance(field.field_type, (ArrayType, StructType)):
                continue
            default_type = self._visit_value_for(field.field_type, field.default_value)   # 0.00 into money (72.12)
            if not self.types_compatible(field.field_type, default_type):
                self.errors.append(SemanticError(
                    f"Default value for field '{field.name}' of struct '{node.name}': expected "
                    f"{self.type_to_string(field.field_type)}, got "
                    f"{self.type_to_string(default_type)}",
                    field.default_value.location
                ))
            self.check_string_field_value(node.name, field, field.default_value)

    def visit_ProgramNode(self, node: ProgramNode) -> None:
        """Check program (handled by check_program).

        Args:
            node: Program node
        """
        for decl in node.declarations:
            self.visit(decl)
