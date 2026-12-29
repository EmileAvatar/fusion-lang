"""Name resolution for the Fusion semantic analyzer.

This module implements name resolution to link identifier uses to their declarations,
validate scoping rules, and detect undefined variables/functions.
"""

from typing import Optional, List
from src.parser.ast_nodes import (
    ASTNode, ProgramNode, FunctionDecl, ParameterDecl,
    VarDeclStmt, AssignmentStmt, ReturnStmt, IfStmt, WhileStmt, ForStmt,
    ExpressionStmt, BlockStmt,
    LiteralExpr, IdentifierExpr, BinaryExpr, UnaryExpr, CallExpr, LambdaExpr, NamedArgument,
    InterpolatedStringExpr, StringExprPart, ArrayLiteralExpr, IndexExpr, MemberExpr,
    StructDecl, TypeNode, PrimitiveType, FunctionType, ArrayType, StructType,
    EnumDecl, EnumType, EnumStaticCall, EnumValueExpr, MatchStmt, ErrorType, ErrorMakeExpr, ErrorDecl,
    ErrorActiveExpr, TryStmt, ThrowStmt, UncheckedStmt,
    ListType, MapType, NewCollectionExpr, COLLECTION_TYPE_NAMES, ConditionalExpr, IsNullExpr,
    MatchExpr, PassingExpr, case_guard, GuardStmt,
)
from .symbol_table import SymbolTable
from .symbol import Symbol
from .errors import SemanticError, spelling_from
from .enums import check_enum_declaration
from src.lexer.token import SourceLocation


# Optional trailing arguments of built-in functions (Task 18.3.6): name -> the default value
# of each trailing parameter that may be left out, as (value, type). An omitted argument
# becomes this literal, just like a user function's default (Task 18.1.1)
BUILTIN_DEFAULTS = {
    'indexOf': [(0, 'int')],                 # indexOf(s, part, from = 0)
    'padLeft': [(' ', 'char')],              # padLeft(s, width, fill = ' ')
    'padRight': [(' ', 'char')],
    'center': [(' ', 'char')],
    'toHex': [(0, 'int')],                   # toHex(x, width = 0) - x is an int or numeric text
    'toBinary': [(0, 'int')],
    'toOctal': [(0, 'int')],
    'toBase': [(0, 'int')],                  # toBase(x, base, width = 0)
    'isInt': [(10, 'int')],                  # isInt(s, base = 10)
    'compareNatural': [(False, 'bool')],     # compareNatural(a, b, ignoreCase = false)
    'mask': [('*', 'char')],                 # mask(s, keepStart, keepEnd, with = '*')
    'maskEmail': [(1, 'int'), ('*', 'char')],  # maskEmail(s, keep = 1, with = '*')
    # Raw bytes (18.3.8) - byte order: little-endian unless bigEndian = true
    'toBytes': [(False, 'bool')],            # toBytes(x, bigEndian = false)
    'newBytes': [(0, 'int')],                # newBytes(n, fill = 0)
    'getInt': [(False, 'bool')],             # getInt(b, at, bigEndian = false)
    'getInt16': [(False, 'bool')],
    'getUInt16': [(False, 'bool')],
    'setInt': [(False, 'bool')],             # setInt(b, at, value, bigEndian = false)
    'setInt16': [(False, 'bool')],
}

# Built-ins whose first argument may have more than one type: name -> the type names
# allowed, the first being the declared one (18.3.6d, 18.3.8). The generator calls
# fusion_<int|str|char|byte>_<name> by the argument's type
FLEXIBLE_FIRST_ARG = {
    'toHex': ('int', 'string'), 'toBinary': ('int', 'string'), 'toOctal': ('int', 'string'),
    'toBase': ('int', 'string'), 'toBytes': ('string', 'char', 'int', 'byte'),
    'byteSize': ('string', 'char'),
    'fitsIn': ('string', 'char'),                      # 'x'.fitsIn(Encoding.ASCII) (71.2e)                    # 'e'.byteSize(Encoding.UTF8) (71.2b)
    # long and short (47.1): toInt(text) or toInt(aLong); toLong(text or a whole number); toShort
    'toInt': ('string', 'long', 'int128', 'int256'), 'toLong': ('string', 'int', 'long', 'int128', 'int256'),
    'toShort': ('int', 'long', 'string', 'int128', 'int256'),
    # int128 / int256 (47.7): from text or any whole number - widening, or narrowing checked
    'toInt128': ('string', 'int', 'long', 'int128', 'int256'), 'toInt256': ('string', 'int', 'long', 'int128', 'int256'),
    'toDecimal': ('string', 'int', 'long', 'int128', 'decimal', 'money'),     # 47.8 - never from a float; money (47.2)
}

# Built-ins that change their first argument in place, which must be a variable (or a
# field / element of one): setInt(b, 0, 42) (18.3.8)
MUTATING_BUILTINS = {'setInt', 'setInt16'}

# Standard-library layers (Task 18.5.6, the D lesson - layer the stdlib from day one): a
# built-in's layer is the lowest a project must allow to use it. Every built-in not listed
# here is "alloc" (it takes or makes text, bytes, lists or maps)
CORE_BUILTINS = {'range', 'len', 'charCode', 'fromCharCode', 'toByte', 'wrapAdd', 'wrapSub', 'wrapMul',
                 'toShort'}
STD_BUILTINS = {'print', 'write', 'readLine', 'isEndOfInput', 'exit', 'readText', 'readLines',
                'writeText', 'appendText', 'readBytes', 'writeBytes', 'fileExists', 'listFiles',
                'deleteFile', 'run'}


def builtin_layer(name: str) -> str:
    """The standard-library layer a built-in belongs to: core, alloc or std."""
    if name in CORE_BUILTINS:
        return 'core'
    return 'std' if name in STD_BUILTINS else 'alloc'


# Built-in type classes (Task 18.3.7): `name.toUpper()` and `String.toUpper(name)` both mean
# the built-in toUpper(name). Class name -> the type its methods are called on
TYPE_CLASSES = {'String': 'string', 'Bytes': 'bytes', 'Int': 'int', 'Char': 'char',
                'Float': 'float', 'Double': 'double', 'Byte': 'byte', 'Bool': 'bool',
                'Decimal': 'decimal', 'Money': 'money'}      # d.round(2), Decimal.round(d, 2) (47.8)
# Static members that don't take the class's own type first: Int.parseInt("ff", 16)
CLASS_STATICS = {'Int': {'parseInt', 'fromHex', 'fromBinary', 'fromOctal'},
                 'Char': {'fromCharCode'},
                 'Bytes': {'newBytes', 'hexToRaw', 'toBytes'}}
# Plain functions only - never methods
NOT_METHODS = {'print', 'write', 'range', 'format'}
# The built-in Array class (Task 45.1, D.142): `Array.length(a)` is `a.length()` - every array acts
# as an object of it. Its methods, called through the class with the array first
ARRAY_CLASS = 'Array'
ARRAY_METHODS = ('length', 'len', 'toList', 'toCSV', 'copyPart', 'copyPartAt', 'slice', 'sliceAt')
# Names a program can't give its own type
BUILT_IN_CLASS_NAMES = set(TYPE_CLASSES) | {ARRAY_CLASS}


def builtin_defaults(name: str, parameter_count: int) -> list:
    """The defaults list for a built-in, aligned with its parameters: None for a required
    parameter, a fresh, already-typed LiteralExpr for an optional one."""
    optional = BUILTIN_DEFAULTS.get(name, [])
    location = SourceLocation('<builtin>', 0, 0)
    literals = [LiteralExpr(location=location, value=value, type_hint=type_name,
                            inferred_type=PrimitiveType(location=location, name=type_name))
                for value, type_name in optional]
    return [None] * (parameter_count - len(literals)) + literals



def _holds_generic(type_node) -> bool:
    """Does a List / Map type hold a generic class written with its types (List<Item<string>>)?"""
    if isinstance(type_node, StructType):
        return bool(getattr(type_node, 'generic_base', None))
    if isinstance(type_node, ListType):
        return _holds_generic(type_node.element_type)
    if isinstance(type_node, MapType):
        return _holds_generic(type_node.key_type) or _holds_generic(type_node.value_type)
    return False

class NameResolver:
    """Resolves names and populates the symbol table.

    Performs two-pass resolution:
    - Pass 1: Register all function declarations in global scope
    - Pass 2: Resolve function bodies (parameters, local variables, calls)

    Attributes:
        symbol_table: Symbol table for registering symbols
        errors: List of semantic errors found during resolution
        current_function: Name of currently resolving function (or None)
    """

    def __init__(self, symbol_table: SymbolTable):
        """Initialize name resolver.

        Args:
            symbol_table: Symbol table for symbol registration
        """
        self.symbol_table = symbol_table
        self.errors: List[SemanticError] = []
        self.current_function: Optional[str] = None

        # Scopes of the lambdas currently being resolved, innermost last - used to detect
        # closures (a lambda using a variable of the function around it, Task 18.1.3)
        self.lambda_scopes: List = []

        # Register built-in functions
        self.register_builtins()
        # Every built-in, kept even when a program's own function replaces one: a method call
        # (name.left(3)) always means the built-in (Task 18.3.7)
        self.symbol_table.builtin_symbols = dict(self.symbol_table.global_scope.symbols)

    def register_builtins(self) -> None:
        """Register built-in functions like print and range."""
        # print function: void print(string message)
        builtin_loc = SourceLocation('<builtin>', 0, 0)
        string_type = PrimitiveType(location=builtin_loc, name='string')
        void_type = PrimitiveType(location=builtin_loc, name='void')
        int_type = PrimitiveType(location=builtin_loc, name='int')

        print_type = FunctionType(
            parameter_types=[string_type],
            return_type=void_type,
            location=builtin_loc
        )

        print_symbol = Symbol(
            name='print',
            symbol_type='function',
            data_type=print_type,
            location=builtin_loc
        )

        try:
            self.symbol_table.define(print_symbol)
            # write(...) - print without ending the line (Task 46.3)
            self.symbol_table.define(Symbol(name='write', symbol_type='function',
                                            data_type=print_type, location=builtin_loc))
        except SemanticError:
            # Ignore if already defined (shouldn't happen)
            pass

        # range function: int range(int start, int end) or range(int start, int end, int step)
        # For simplicity, we'll register it as a variadic function with int return type
        # The actual implementation is handled during code generation
        range_type = FunctionType(
            parameter_types=[int_type, int_type, int_type],  # start, end, step
            return_type=int_type,
            location=builtin_loc
        )

        range_symbol = Symbol(
            name='range',
            symbol_type='function',
            data_type=range_type,
            location=builtin_loc
        )

        try:
            self.symbol_table.define(range_symbol)
        except SemanticError:
            # Ignore if already defined (shouldn't happen)
            pass

        # len function: int len(array) - accepts any array type, so the parameter type
        # registered here is a placeholder; TypeChecker.visit_CallExpr special-cases 'len'
        # (like 'range' above) before the generic parameter-type check would ever see it
        len_type = FunctionType(
            parameter_types=[int_type],
            return_type=int_type,
            location=builtin_loc
        )

        len_symbol = Symbol(
            name='len',
            symbol_type='function',
            data_type=len_type,
            location=builtin_loc
        )

        try:
            self.symbol_table.define(len_symbol)
        except SemanticError:
            # Ignore if already defined (shouldn't happen)
            pass

        # String built-ins (Task 18.3.2) - functions rather than methods, consistent with
        # fields-only structs. toString accepts any single value; TypeChecker special-cases it
        bool_type = PrimitiveType(location=builtin_loc, name='bool')
        float_type = PrimitiveType(location=builtin_loc, name='float')
        char_type = PrimitiveType(location=builtin_loc, name='char')
        byte_type = PrimitiveType(location=builtin_loc, name='byte')
        double_type = PrimitiveType(location=builtin_loc, name='double')
        string_list = ListType(location=builtin_loc, element_type=string_type)   # Task 18.5.3
        bytes_type = PrimitiveType(location=builtin_loc, name='bytes')
        void_type = PrimitiveType(location=builtin_loc, name='void')
        # indexOf on bytes (18.3.8): the same name, chosen by the first argument's type
        self.symbol_table.bytes_overloads = {
            'indexOf': FunctionType(parameter_types=[bytes_type, bytes_type, int_type],
                                    return_type=int_type, location=builtin_loc),
        }
        string_builtins = {
            'substring': ([string_type, int_type, int_type], string_type),
            'contains': ([string_type, string_type], bool_type),
            'indexOf': ([string_type, string_type], int_type),
            'startsWith': ([string_type, string_type], bool_type),
            'endsWith': ([string_type, string_type], bool_type),
            'toUpper': ([string_type], string_type),
            'toLower': ([string_type], string_type),
            'trim': ([string_type], string_type),
            'toInt': ([string_type], int_type),
            'toFloat': ([string_type], float_type),
            'isInt': ([string_type], bool_type),
            'isFloat': ([string_type], bool_type),
            'toString': ([string_type], string_type),
            'typeOf': ([string_type], string_type),    # its type's name; an object's chain (32.7)
            'format': ([string_type], string_type),    # like print, returns the text (18.3.3)
            # Encoding helpers (Task 18.3.2b)
            'lenb': ([string_type], int_type),
            'isAscii': ([string_type], bool_type),
            'asciiOnly': ([string_type, char_type], string_type),
            'charCode': ([char_type], int_type),
            'fromCharCode': ([int_type], char_type),
            'byteAt': ([string_type, int_type], int_type),
            # Encodings (71.2b, D.299) - the type checker's own rule: a char or string, an optional Encoding
            'byteSize': ([string_type], int_type),
            'toText': ([bytes_type], string_type),
            'toEncoding': ([string_type], string_type),
            'fitsIn': ([string_type], bool_type),         # its Encoding checked by the type checker (71.2e)   # its Encoding and pairs checked by the type checker (71.2d)
            # Versatile string functions (Task 18.3.6) - optional arguments: BUILTIN_DEFAULTS
            'isEmpty': ([string_type], bool_type),
            'isBlank': ([string_type], bool_type),
            'isDigits': ([string_type], bool_type),
            'isLetters': ([string_type], bool_type),
            'countOf': ([string_type, string_type], int_type),
            'lastIndexOf': ([string_type, string_type], int_type),
            'containsAny': ([string_type, string_type], bool_type),
            'left': ([string_type, int_type], string_type),
            'right': ([string_type, int_type], string_type),
            'leftBytes': ([string_type, int_type], string_type),     # whole characters only (71.2c, D.300)
            'charsThatFit': ([string_type, int_type], int_type),
            'replace': ([string_type, string_type, string_type], string_type),
            'replaceFirst': ([string_type, string_type, string_type], string_type),
            'insert': ([string_type, int_type, string_type], string_type),
            'remove': ([string_type, int_type, int_type], string_type),
            'repeat': ([string_type, int_type], string_type),
            'reverse': ([string_type], string_type),
            'trimStart': ([string_type], string_type),
            'trimEnd': ([string_type], string_type),
            'capitalize': ([string_type], string_type),
            'toTitle': ([string_type], string_type),
            'padLeft': ([string_type, int_type, char_type], string_type),
            'padRight': ([string_type, int_type, char_type], string_type),
            'center': ([string_type, int_type, char_type], string_type),
            'truncate': ([string_type, int_type], string_type),
            # Number bases (18.3.6d-1)
            'toHex': ([int_type, int_type], string_type),
            'toBinary': ([int_type, int_type], string_type),
            'toOctal': ([int_type, int_type], string_type),
            'toBase': ([int_type, int_type, int_type], string_type),
            'fromHex': ([string_type], int_type),
            'fromBinary': ([string_type], int_type),
            'fromOctal': ([string_type], int_type),
            'parseInt': ([string_type, int_type], int_type),
            'bytesToHex': ([string_type], string_type),
            'hexToBytes': ([string_type], string_type),
            # Masking (spec "Masking", 18.3.6f)
            'formatMask': ([string_type, string_type], string_type),
            'digitsOnly': ([string_type], string_type),
            'mask': ([string_type, int_type, int_type, char_type], string_type),
            'maskEmail': ([string_type, int_type, char_type], string_type),
            # Files (18.5.5)
            'readText': ([string_type], string_type),
            'readLines': ([string_type], string_list),
            'writeText': ([string_type, string_type], void_type),
            'appendText': ([string_type, string_type], void_type),
            'readBytes': ([string_type], bytes_type),
            'writeBytes': ([string_type, bytes_type], void_type),
            'fileExists': ([string_type], bool_type),
            'listFiles': ([string_type], string_list),         # 35.15 - the files of a folder, sorted
            'deleteFile': ([string_type], void_type),
            # Console input, exit (18.5.4)
            'readLine': ([], string_type),
            'isEndOfInput': ([], bool_type),
            'exit': ([int_type], void_type),
            # Run another program, wait, its exit code (28.1.1)
            'run': ([string_type], int_type),
            # Text and lists (18.5.3)
            'split': ([string_type, string_type], string_list),
            'join': ([string_list, string_type], string_type),
            'lines': ([string_type], string_list),
            'words': ([string_type], string_list),
            # Compare (18.3.6e) - -1, 0 or 1
            'equalsIgnoreCase': ([string_type, string_type], bool_type),
            'compareIgnoreCase': ([string_type, string_type], int_type),
            'compareNatural': ([string_type, string_type, bool_type], int_type),
            # Number formatting (18.3.6d-2) - n is any number (int, byte and float widen)
            'formatNumber': ([double_type, string_type], string_type),
            # Raw bytes (18.3.8)
            'toBytes': ([string_type, bool_type], bytes_type),
            'toByte': ([int_type], byte_type),
            # long and short (47.1): toLong(text), toShort(n) - checked, never a cut value
            'toLong': ([string_type], PrimitiveType(location=builtin_loc, name='long')),
            'toShort': ([int_type], PrimitiveType(location=builtin_loc, name='short')),
            'toInt128': ([string_type], PrimitiveType(location=builtin_loc, name='int128')),   # 47.7
            'toInt256': ([string_type], PrimitiveType(location=builtin_loc, name='int256')),
            # decimal (47.8): read exactly, round / divide with a mode (the type checker's own rule)
            'toDecimal': ([string_type], PrimitiveType(location=builtin_loc, name='decimal')),
            # money (47.2): money(amount, currency, symbol) - the type checker's own rule
            'money': ([PrimitiveType(location=builtin_loc, name='decimal'), string_type, string_type],
                      PrimitiveType(location=builtin_loc, name='money')),
            'toDouble': ([PrimitiveType(location=builtin_loc, name='decimal')], double_type),
            'round': ([PrimitiveType(location=builtin_loc, name='decimal'), int_type],
                      PrimitiveType(location=builtin_loc, name='decimal')),
            'divide': ([PrimitiveType(location=builtin_loc, name='decimal'),
                        PrimitiveType(location=builtin_loc, name='decimal'), int_type],
                       PrimitiveType(location=builtin_loc, name='decimal')),
            # Whole numbers that wrap around on purpose (Task 27.2d)
            'wrapAdd': ([int_type, int_type], int_type),
            'wrapSub': ([int_type, int_type], int_type),
            'wrapMul': ([int_type, int_type], int_type),
            'newBytes': ([int_type, byte_type], bytes_type),
            'slice': ([bytes_type, int_type, int_type], bytes_type),
            'getInt': ([bytes_type, int_type, bool_type], int_type),
            'getInt16': ([bytes_type, int_type, bool_type], int_type),
            'getUInt16': ([bytes_type, int_type, bool_type], int_type),
            'setInt': ([bytes_type, int_type, int_type, bool_type], void_type),
            'setInt16': ([bytes_type, int_type, int_type, bool_type], void_type),
            'isText': ([bytes_type], bool_type),
            'rawToHex': ([bytes_type], string_type),
            'hexToRaw': ([string_type], bytes_type),
        }
        string_builtins['indexOf'] = ([string_type, string_type, int_type], int_type)
        string_builtins['isInt'] = ([string_type, int_type], bool_type)
        # A program's own function or struct may reuse one of these names (Task 18.3.6 -
        # left, right, remove, ... are everyday names): it replaces the built-in
        self.library_builtins = set(string_builtins) - {'format'}
        for name, (params, result) in string_builtins.items():
            try:
                self.symbol_table.define(Symbol(
                    name=name, symbol_type='function', location=builtin_loc,
                    data_type=FunctionType(parameter_types=params, return_type=result,
                                           location=builtin_loc)))
            except SemanticError:
                pass

    def resolve_program(self, program: ProgramNode) -> List[SemanticError]:
        """Resolve all names in the program (two-pass).

        Args:
            program: Root AST node

        Returns:
            List of semantic errors found (empty if no errors)
        """
        self.errors = []  # Reset errors

        # Pass 1: Register all struct and function declarations. Structs go first, so any
        # function signature can use any struct, wherever it's declared
        self.register_structs(program)
        for decl in program.declarations:
            if isinstance(decl, FunctionDecl):
                self.register_function(decl)

        # Pass 2: Resolve function bodies
        for decl in program.declarations:
            if isinstance(decl, FunctionDecl):
                self.resolve_function(decl)
            elif isinstance(decl, VarDeclStmt):
                # Global variable declaration
                self.resolve_var_decl(decl)

        return self.errors

    # ========================================================================
    # Pass 1: Struct Registration (Task 18.2.1)
    # ========================================================================

    def register_structs(self, program: ProgramNode) -> None:
        """Register every struct, then check their fields - in two loops, so a field (or
        any function signature) can name a struct declared later in the file."""
        structs = [d for d in program.declarations if isinstance(d, StructDecl)]
        for struct in structs:
            self.register_struct(struct)
        for struct in structs:
            self.check_struct(struct)

    def register_enums(self, program: ProgramNode) -> None:
        """Register every enum's name (Task 25) - before the structs, so a struct field
        can hold an enum - and check its values."""
        # JUNE alone - a value of some enum, allowed where that enum is expected (45.17, D.150)
        self.enum_value_names = {}            # a value's name -> the enums that have it
        self.every_enum_value = {v.name for d in program.declarations if isinstance(d, EnumDecl)
                                 for v in d.variants}
        for d in program.declarations:
            if isinstance(d, EnumDecl):
                for v in d.variants:
                    if not v.fields:
                        self.enum_value_names.setdefault(v.name, []).append(d.name)
        for enum in (d for d in program.declarations if isinstance(d, EnumDecl)):
            self.errors.extend(check_enum_declaration(enum))
            if enum.name in ('bytes', 'byte', 'decimal', 'money') or enum.name in BUILT_IN_CLASS_NAMES \
                    or enum.name in COLLECTION_TYPE_NAMES:
                self.errors.append(SemanticError(
                    f"'{enum.name}' is a built-in type - choose another name for the enum",
                    enum.location))
                continue
            try:
                self._replace_library_builtin(enum.name)
                self.symbol_table.define(Symbol(
                    name=enum.name, symbol_type='enum',
                    data_type=EnumType(location=enum.location, name=enum.name, declaration=enum),
                    location=enum.location, declaration=enum))
            except SemanticError as e:
                self.errors.append(e)

    def register_error_types(self, program: ProgramNode) -> None:
        """Register every custom error type's name (Task 26.9) - it can't share a name with a
        struct, function or another type."""
        for decl in (d for d in program.declarations if isinstance(d, ErrorDecl)):
            if decl.name in ('bytes', 'byte', 'decimal', 'money') or decl.name in BUILT_IN_CLASS_NAMES \
                    or decl.name in COLLECTION_TYPE_NAMES:
                self.errors.append(SemanticError(
                    f"'{decl.name}' is a built-in type - choose another name for the error type",
                    decl.location))
                continue
            try:
                self.symbol_table.define(Symbol(
                    name=decl.name, symbol_type='errortype',
                    data_type=ErrorType(location=decl.location, name=decl.name, declaration=decl),
                    location=decl.location, declaration=decl))
            except SemanticError as e:
                self.errors.append(e)

    def register_struct(self, struct: StructDecl) -> None:
        """Register a struct's name in the global scope.

        Sharing the global scope with functions and builtins means a struct can't have the
        same name as a function, another struct, or a builtin (`print`) - the duplicate is
        reported like any other.

        Args:
            struct: Struct declaration node
        """
        if struct.name in ('bytes', 'byte', 'decimal', 'money') or struct.name in BUILT_IN_CLASS_NAMES \
                or struct.name in COLLECTION_TYPE_NAMES:
            self.errors.append(SemanticError(
                f"'{struct.name}' is a built-in type - choose another name for the struct",
                struct.location))
            return
        try:
            self._replace_library_builtin(struct.name)
            self.symbol_table.define(Symbol(
                name=struct.name,
                symbol_type='struct',
                data_type=StructType(location=struct.location, name=struct.name,
                                     declaration=struct),
                location=struct.location,
                declaration=struct
            ))
        except SemanticError as e:
            self.errors.append(e)

    def check_struct(self, struct: StructDecl) -> None:
        """Check a struct's fields.

        Field types: the primitives other than void, other structs (18.2.3 - how deep is
        checked separately, against the project's [structs] limits), and fixed-size arrays
        of either (18.2.3). Function-typed fields aren't planned (a struct holds plain values
        only).

        Args:
            struct: Struct declaration node
        """
        if not struct.fields and not struct.is_class:    # a class may have only functions
            self.errors.append(SemanticError(
                f"Struct '{struct.name}' has no fields - a struct needs at least one",
                struct.location
            ))

        seen = set()
        for field in struct.fields:
            if field.name in seen:
                self.errors.append(SemanticError(
                    f"Struct '{struct.name}' has two fields named '{field.name}'",
                    field.location
                ))
            seen.add(field.name)

            field_type = field.field_type
            if isinstance(field_type, PrimitiveType) and field_type.name == 'void':
                self.errors.append(SemanticError(
                    f"Field '{field.name}' of struct '{struct.name}' can't be void",
                    field.location
                ))
            elif isinstance(field_type, FunctionType):
                self.errors.append(SemanticError(
                    f"Field '{field.name}' of struct '{struct.name}' can't hold a function - "
                    f"structs hold plain values only",
                    field.location
                ))
            elif isinstance(field_type, ArrayType):
                element = field_type.element_type
                if field_type.size is None:
                    self.errors.append(SemanticError(
                        f"Array field '{field.name}' of struct '{struct.name}' needs a size, "
                        f"e.g. {self._type_text(element)}[3] - a struct's size is fixed",
                        field.location
                    ))
                if isinstance(element, FunctionType) or (
                        isinstance(element, PrimitiveType) and element.name == 'void'):
                    self.errors.append(SemanticError(
                        f"Array field '{field.name}' of struct '{struct.name}' can't hold "
                        f"{'functions' if isinstance(element, FunctionType) else 'void'}",
                        field.location
                    ))
                self.resolve_type(field_type)
            elif isinstance(field_type, StructType):
                self.resolve_type(field_type)
            elif isinstance(field_type, (ListType, MapType)) and _holds_generic(field_type):
                self.resolve_type(field_type)      # List<Item<T>> in a generic class's copy - Item<string> made (72.8f)

            # an object field starts as null - a value (an object, a Default one - 32.5b) is fine
            is_object = getattr(getattr(field_type, 'declaration', None), 'is_class', False)
            if field.default_value is not None and isinstance(field_type, (ArrayType, StructType)) \
                    and not is_object:
                self.errors.append(SemanticError(
                    f"Field '{field.name}' of struct '{struct.name}' can't have a default value - "
                    f"an array or struct field already starts with its own defaults (zero, or "
                    f"its fields' defaults)",
                    field.default_value.location
                ))
            elif field.default_value is not None and not self.is_constant_default(field.default_value) \
                    and not getattr(field.default_value, 'made_by_default', False):   # Default (32.5b)
                self.errors.append(SemanticError(
                    f"Default value for field '{field.name}' must be a constant (a "
                    f"literal such as 5, -1, 2.5, \"text\", 'c' or true)",
                    field.default_value.location
                ))

    def _resolve_generic_type(self, type_node: StructType) -> None:
        """`Pair<int, string>` (Task 33.2b, D.166): the generic struct's copy for those types - made once;
        the type then names the copy."""
        host = getattr(self, 'generic_host', None)
        program = getattr(host, 'program', None)
        generic = getattr(program, 'generic_structs', {}).get(type_node.generic_base)
        if generic is None:
            self.errors.append(SemanticError(
                f"Unknown generic type '{type_node.generic_base}' - no struct {type_node.generic_base}<...> is "
                f"declared", type_node.location))
            return
        args = type_node.type_args
        if len(args) != len(generic.type_params):
            self.errors.append(SemanticError(
                f"'{generic.name}' has {len(generic.type_params)} type parameter(s) "
                f"({', '.join(generic.type_params)}) - {len(args)} written", type_node.location))
            return
        for arg in args:
            self.resolve_type(arg)
        instance = host.struct_instance(generic, args, type_node.location)
        type_node.name = instance.name
        type_node.declaration = instance
        type_node.generic_base = None

    def resolve_type(self, type_node: TypeNode) -> None:
        """Check that every struct named in a type exists, and link its declaration
        (Task 18.2.1). Recurses into array element types and function types.

        Args:
            type_node: The type to check
        """
        if isinstance(type_node, StructType) and getattr(type_node, 'generic_base', None):
            self._resolve_generic_type(type_node)                # Pair<int, string> (Task 33.2b)
        elif isinstance(type_node, StructType):
            symbol = self.symbol_table.global_scope.lookup(type_node.name)
            if symbol is not None and symbol.symbol_type == 'struct':
                type_node.declaration = symbol.declaration
            else:
                self.errors.append(SemanticError(
                    f"Unknown type '{type_node.name}'",
                    type_node.location
                ))
        elif isinstance(type_node, ArrayType):
            self.resolve_type(type_node.element_type)
        elif isinstance(type_node, ListType):
            self.resolve_type(type_node.element_type)       # Task 18.5
        elif isinstance(type_node, MapType):
            self.resolve_type(type_node.key_type)
            self.resolve_type(type_node.value_type)
        elif isinstance(type_node, FunctionType):
            for param_type in type_node.parameter_types:
                self.resolve_type(param_type)
            self.resolve_type(type_node.return_type)

    @staticmethod
    def _type_text(type_node: TypeNode) -> str:
        """A short name for a type in messages."""
        return getattr(type_node, 'name', 'int')

    def check_not_struct_name(self, name: str, kind: str, location) -> None:
        """A variable or parameter can't reuse a struct's name - in the generated C it would
        hide the struct's type for the rest of its scope (Task 18.2.1)."""
        symbol = self.symbol_table.global_scope.lookup(name)
        if symbol is not None and symbol.symbol_type == 'struct':
            self.errors.append(SemanticError(
                f"{kind} '{name}' has the same name as struct '{name}' - choose another name",
                location
            ))
        # A name already used further out (47.12, D.200): [source] shadowing = false (default) - an error, which
        # one is meant would be easy to misread (44.1); true - allowed, the nearest wins (::name reaches the module's)
        if self.symbol_table.current_scope is self.symbol_table.global_scope or getattr(self, 'shadowing', False):
            return
        hint = " - choose another name, or [source] shadowing = true lets it hide that one"
        if symbol is not None and getattr(symbol, 'module_variable', False):
            what = 'constant' if getattr(symbol, 'is_const', False) else 'variable'
            self.errors.append(SemanticError(
                f"{kind} '{name}' has the same name as the module {what} '{name}'{hint}", location))
            return
        outer = self._outer_local(name)
        if outer is not None:
            what = {'parameter': 'parameter'}.get(outer.symbol_type, 'variable')
            line = getattr(outer.location, 'line', '?')
            self.errors.append(SemanticError(
                f"{kind} '{name}' has the name of a {what} further out (line {line}){hint}", location))

    def check_field_shadow(self, stmt, name: str, kind: str) -> None:
        """A local with a field's name in a method (47.12, D.200): an error unless [source] shadowing is on - then it
        hides the field, which `this.name` still reaches."""
        owner = getattr(stmt, 'shadows_field', None)
        if owner and not getattr(self, 'shadowing', False):
            self.errors.append(SemanticError(
                f"{kind} in a method of '{owner}' can't have the name of its field '{name}' - choose another name, or "
                f"[source] shadowing = true lets it hide the field (this.{name} reaches it)", stmt.location))

    def _outer_local(self, name: str):
        """A variable or parameter of this name in a scope around the current one - not the module's."""
        scope = self.symbol_table.current_scope.parent
        while scope is not None and scope is not self.symbol_table.global_scope:
            symbol = scope.symbols.get(name)
            if symbol is not None and symbol.symbol_type in ('variable', 'parameter'):
                return symbol
            scope = scope.parent
        return None

    # ========================================================================
    # Pass 1: Function Registration
    # ========================================================================

    def register_function(self, func: FunctionDecl) -> None:
        """Register a function in the global symbol table.

        Args:
            func: Function declaration node
        """
        # Array return values (Task 18.2.4) need a fixed size - the caller has to know how
        # big the returned array is at compile time (growable arrays are Task 18.5)
        if isinstance(func.return_type, ArrayType) and func.return_type.size is None:
            element = self._type_text(func.return_type.element_type)
            self.errors.append(SemanticError(
                f"Function '{func.name}' returns an array, so its return type needs a size "
                f"(e.g. {element}[3]) - the caller needs to know how big the array is",
                func.location
            ))

        self.check_parameter_defaults(func)

        # Struct names in the signature (Task 18.2.1)
        self.resolve_type(func.return_type)
        for param in func.parameters:
            self.resolve_type(param.param_type)

        try:
            # Create function type
            param_types = [param.param_type for param in func.parameters]
            func_type = FunctionType(
                parameter_types=param_types,
                return_type=func.return_type,
                location=func.location
            )

            # Create symbol
            symbol = Symbol(
                name=func.name,
                symbol_type='function',
                data_type=func_type,
                location=func.location,
                declaration=func
            )

            # Add to global scope - replacing a library built-in of the same name
            self._replace_library_builtin(func.name)
            self.symbol_table.define(symbol)

        except SemanticError as e:
            self.errors.append(e)

    def _replace_library_builtin(self, name: str) -> None:
        """Remove a string-library built-in that a program's own top-level function or
        struct is about to replace (Task 18.3.6). Core built-ins (print, len, range) and
        format can't be replaced - reusing them stays a duplicate-declaration error."""
        symbols = self.symbol_table.global_scope.symbols
        existing = symbols.get(name)
        if (existing is not None and name in getattr(self, 'library_builtins', ())
                and existing.location.filename == '<builtin>'):
            del symbols[name]

    def check_parameter_defaults(self, func: FunctionDecl) -> None:
        """Check the rules for parameter default values (Task 18.1.1).

        - Once a parameter has a default, every parameter after it must have one too -
          otherwise a call that omits arguments can't tell which ones were left out.
        - A default must be a compile-time constant: a literal, or a negated number literal.
          C has no default arguments, so codegen copies the default into every call site
          that omits it; a constant reads the same everywhere, while an expression naming a
          parameter or variable would refer to something that doesn't exist at the caller.

        Args:
            func: Function declaration node
        """
        seen_default = None
        for param in func.parameters:
            if param.default_value is None:
                if seen_default is not None:
                    self.errors.append(SemanticError(
                        f"Parameter '{param.name}' needs a default value, because it comes "
                        f"after parameter '{seen_default}', which has one - parameters with "
                        f"defaults must come last",
                        param.location
                    ))
                continue

            seen_default = param.name
            if isinstance(param.param_type, ArrayType):
                self.errors.append(SemanticError(
                    f"Array parameter '{param.name}' can't have a default value",
                    param.location
                ))
            elif not self.is_constant_default(param.default_value):
                self.errors.append(SemanticError(
                    f"Default value for parameter '{param.name}' must be a constant (a "
                    f"literal such as 5, -1, 2.5, \"text\", 'c' or true)",
                    param.default_value.location
                ))

    @staticmethod
    def is_constant_default(expr) -> bool:
        """Return True if expr is allowed as a parameter default: a literal (other than
        null), or a negated int/float literal such as -1."""
        if isinstance(expr, LiteralExpr):
            return expr.type_hint != 'null'
        if isinstance(expr, EnumValueExpr):        # Color.Red (Task 25)
            return True
        if isinstance(expr, UnaryExpr) and expr.operator == '-':
            operand = expr.operand
            return isinstance(operand, LiteralExpr) and operand.type_hint in ('int', 'float', 'double')
        return False

    # ========================================================================
    # Pass 2: Function Body Resolution
    # ========================================================================

    def resolve_function(self, func: FunctionDecl) -> None:
        """Resolve names inside a function body.

        Args:
            func: Function declaration node
        """
        self.current_function = func.name

        # Enter function scope
        self.symbol_table.enter_scope(f"function:{func.name}")

        try:
            # Register parameters
            for param in func.parameters:
                self.register_parameter(param)

            # Resolve function body. If it's a block (the normal case - lambdas can have a
            # single expression body instead), it shares the parameter scope directly
            # rather than nesting a new one - see resolve_block's new_scope docstring.
            if func.body:
                if isinstance(func.body, BlockStmt):
                    self.resolve_block(func.body, new_scope=False)
                else:
                    self.resolve_statement(func.body)

        finally:
            # Always exit scope, even on error
            try:
                self.symbol_table.exit_scope()
            except SemanticError:
                pass  # Scope already exited
            self.current_function = None

    def register_parameter(self, param: ParameterDecl) -> None:
        """Register a function parameter in current scope.

        Args:
            param: Parameter declaration node
        """
        self.check_not_struct_name(param.name, "Parameter", param.location)
        try:
            symbol = Symbol(
                name=param.name,
                symbol_type='parameter',
                data_type=param.param_type,
                location=param.location,
                is_constant=param.is_let       # `let int a` (Task 46.1)
            )
            self.symbol_table.define(symbol)

            # Resolve default value if present
            if param.default_value:
                self.resolve_expression(param.default_value)

        except SemanticError as e:
            self.errors.append(e)

    # ========================================================================
    # Statement Resolution
    # ========================================================================

    def resolve_statement(self, stmt: ASTNode) -> None:
        """Resolve names in a statement.

        Args:
            stmt: Statement node
        """
        if isinstance(stmt, VarDeclStmt):
            self.resolve_var_decl(stmt)
        elif isinstance(stmt, AssignmentStmt):
            self.resolve_assignment(stmt)
        elif isinstance(stmt, ReturnStmt):
            self.resolve_return(stmt)
        elif isinstance(stmt, IfStmt):
            self.resolve_if(stmt)
        elif isinstance(stmt, WhileStmt):
            self.resolve_while(stmt)
        elif isinstance(stmt, ForStmt):
            self.resolve_for(stmt)
        elif isinstance(stmt, BlockStmt):
            self.resolve_block(stmt)
        elif isinstance(stmt, ExpressionStmt):
            self.resolve_expression(stmt.expression)
        elif isinstance(stmt, UncheckedStmt):         # Task 27.2d
            self.resolve_block(stmt.body)
        elif isinstance(stmt, TryStmt):               # Task 26.3
            self.resolve_block(stmt.body)
            for clause in stmt.catches:
                names = [clause.name] if clause.name else []
                self.resolve_block(clause.body, bindings=names)
                error_type = clause.error_type
                if error_type is not None and not isinstance(error_type, ErrorType):
                    self.errors.append(SemanticError(
                        f"'{getattr(error_type, 'name', '?')}' is not an error type",
                        error_type.location))
                    error_type = None
                if clause.name:
                    clause.body.scope.lookup(clause.name).data_type = \
                        error_type or ErrorType(location=clause.body.location)
            if stmt.finally_body is not None:
                self.resolve_block(stmt.finally_body)
        elif isinstance(stmt, ThrowStmt):
            self.resolve_expression(stmt.value)
        elif isinstance(stmt, GuardStmt):             # case x if ... (66.5)
            self.resolve_expression(stmt.condition)
        elif isinstance(stmt, MatchStmt):             # Task 25.3
            self.resolve_expression(stmt.subject)
            for case in stmt.cases:
                # case Number(n): n is a variable of the case's block (Task 25.4) - its type
                # is set by the type checker, which knows the matched enum
                names = [n for p in case.patterns for n in p.bindings if n != '_']
                pattern = case.patterns[0]
                if case_guard(case) is not None and len(case.patterns) == 1 and pattern.name is not None \
                        and not pattern.dotted and not pattern.bindings \
                        and pattern.name not in getattr(self, 'every_enum_value', ()):
                    pattern.binds, pattern.name = pattern.name, None      # case x if x < 0 (66.5, D.246)
                    names.append(pattern.binds)
                self.resolve_block(case.body, bindings=names)
            if stmt.else_body is not None:
                self.resolve_block(stmt.else_body)
        # else: unknown statement type, silently ignore

    def resolve_var_decl(self, stmt: VarDeclStmt) -> None:
        """Resolve variable declaration.

        Args:
            stmt: Variable declaration statement node
        """
        # Check if const has initializer
        if stmt.is_const and not stmt.initializer:
            self.errors.append(SemanticError(
                f"const declaration '{stmt.name}' must have an initializer",
                stmt.location
            ))

        if stmt.var_type is not None:
            self.resolve_type(stmt.var_type)
        self.check_not_struct_name(stmt.name, "Variable", stmt.location)
        self.check_field_shadow(stmt, stmt.name, "A variable")

        # First resolve initializer (if any)
        if stmt.initializer:
            self.resolve_expression(stmt.initializer)

        # Then define the variable
        try:
            # Check if this is a const declaration - or a `let`, fixed once set (Task 46.1)
            is_const = stmt.is_const or stmt.inferred == 'let'

            symbol = Symbol(
                name=stmt.name,
                symbol_type='constant' if stmt.is_const else 'variable',
                data_type=stmt.var_type,          # a let / var: None until its value is checked
                location=stmt.location,
                is_constant=is_const
            )
            symbol.declaration = stmt
            self.symbol_table.define(symbol)
            if stmt.error_name is not None:            # Ship s, Error err = ... (Task 26)
                self.check_not_struct_name(stmt.error_name, "Variable", stmt.error_location)
                error_type = stmt.error_type
                if error_type is not None and not isinstance(error_type, ErrorType):
                    self.errors.append(SemanticError(
                        f"'{getattr(error_type, 'name', '?')}' is not an error type - the "
                        f"variable after ',' captures an error", stmt.error_location))
                    error_type = None
                self.symbol_table.define(Symbol(
                    name=stmt.error_name, symbol_type='variable',
                    data_type=error_type or ErrorType(location=stmt.error_location),
                    location=stmt.error_location))
        except SemanticError as e:
            self.errors.append(e)

    def resolve_assignment(self, stmt: AssignmentStmt) -> None:
        """Resolve assignment (check target exists).

        Args:
            stmt: Assignment statement node
        """
        # Check if target variable is defined
        if isinstance(stmt.target, IdentifierExpr):
            symbol = self.symbol_table.lookup(stmt.target.name)
            if not symbol:
                self.errors.append(SemanticError(
                    f"Undefined variable: '{stmt.target.name}'",
                    stmt.location, fix=spelling_from(self.symbol_table, stmt.target.name)
                ))
        elif isinstance(stmt.target, (MemberExpr, IndexExpr)):
            self.resolve_expression(stmt.target)

        # Resolve value expression
        self.resolve_expression(stmt.value)

    def resolve_return(self, stmt: ReturnStmt) -> None:
        """Resolve return statement.

        Args:
            stmt: Return statement node
        """
        if stmt.value:
            self.resolve_expression(stmt.value)

    def resolve_if(self, stmt: IfStmt) -> None:
        """Resolve if statement.

        Args:
            stmt: If statement node
        """
        self.resolve_expression(stmt.condition)
        self.resolve_statement(stmt.then_branch)
        if stmt.else_branch:
            self.resolve_statement(stmt.else_branch)

    def resolve_while(self, stmt: WhileStmt) -> None:
        """Resolve while loop.

        Args:
            stmt: While statement node
        """
        self.resolve_expression(stmt.condition)
        self.resolve_statement(stmt.body)

    def resolve_for(self, stmt: ForStmt) -> None:
        """Resolve for loop.

        Args:
            stmt: For statement node
        """
        # For MVP, ForStmt has: variable (string), iterable (expr), body (stmt)
        # Block scoping (Task 12.6): the loop variable gets its own scope, one level above
        # the body's own block scope - matches C's `for (int i = ...; ...) { ... }`, where
        # `i` is visible inside the loop (including the body block) but not after it.
        # Stored on stmt.scope so TypeChecker's separate pass can reuse the same, already-
        # populated scope object instead of re-declaring the loop variable itself.
        self.symbol_table.enter_scope(f"for:{id(stmt)}")
        stmt.scope = self.symbol_table.current_scope

        try:
            # Define loop variable with int type (for range() iterables)
            # TODO: For full implementation, infer type from iterable
            int_type = PrimitiveType(location=stmt.location, name='int')
            self.check_not_struct_name(stmt.variable, "Loop variable", stmt.location)
            self.check_field_shadow(stmt, stmt.variable, "A loop variable")
            loop_var_symbol = Symbol(
                name=stmt.variable,
                symbol_type='variable',
                data_type=int_type,
                location=stmt.location
            )
            loop_var_symbol.loop_placeholder = True    # its real type comes in the type checker
            try:
                self.symbol_table.define(loop_var_symbol)
            except SemanticError as e:
                self.errors.append(e)

            # Resolve iterable expression
            self.resolve_expression(stmt.iterable)

            # Resolve loop body (a BlockStmt - creates its own nested scope, parented to
            # this for-scope, so the body can see the loop variable via lookup_recursive)
            self.resolve_statement(stmt.body)
        finally:
            self.symbol_table.exit_scope()

    def resolve_block(self, stmt: BlockStmt, new_scope: bool = True, bindings=()) -> None:
        """Resolve block statement.

        Block scoping (Task 12.6): each block gets its own scope, so a variable declared
        inside an if/while/for body is only visible inside that block - matching what the
        generated C code already does (C's own { } braces are block-scoped natively; this
        was previously a real bug, not just a style choice - Fusion's semantic analyzer
        allowed cross-block visibility that the C output could never actually honor, so
        such programs passed semantic analysis but failed to compile with GCC).

        The scope is stored on stmt.scope so TypeChecker's separate pass over the same
        tree can reuse these exact, already-populated scopes (enter_existing_scope)
        instead of re-declaring every variable a second time.

        Args:
            stmt: Block statement node
            new_scope: Whether this block introduces its own nested scope (the default,
                correct for if/while/for bodies and any other nested block). Pass False
                only for a function's own top-level body, which must share the parameter
                scope directly rather than nest below it - confirmed against real GCC:
                redeclaring a parameter at the top level of a function body is itself a C
                compile error ('redeclared as different kind of symbol'), so nesting
                another scope there would silently let Fusion accept programs that fail
                to compile, again - see resolve_function and semantic_analyzer.py.
        """
        if not new_scope:
            # Share the current (function+parameter) scope - no new nesting
            stmt.scope = self.symbol_table.current_scope
            for statement in stmt.statements:
                self.resolve_statement(statement)
            return

        self.symbol_table.enter_scope(f"block:{id(stmt)}")
        stmt.scope = self.symbol_table.current_scope

        try:
            for name in bindings:                      # case Number(n) (Task 25.4)
                self.check_not_struct_name(name, "Variable", stmt.location)
                try:
                    self.symbol_table.define(Symbol(
                        name=name, symbol_type='variable',
                        data_type=PrimitiveType(location=stmt.location, name='void'),
                        location=stmt.location))
                except SemanticError as e:
                    self.errors.append(e)
            for statement in stmt.statements:
                self.resolve_statement(statement)
        finally:
            self.symbol_table.exit_scope()

    # ========================================================================
    # Expression Resolution
    # ========================================================================

    def resolve_expression(self, expr: ASTNode) -> None:
        """Resolve names in an expression.

        Args:
            expr: Expression node
        """
        if isinstance(expr, IdentifierExpr):
            self.resolve_identifier(expr)
        elif isinstance(expr, BinaryExpr):
            self.resolve_expression(expr.left)
            self.resolve_expression(expr.right)
        elif isinstance(expr, UnaryExpr):
            self.resolve_expression(expr.operand)
        elif isinstance(expr, IsNullExpr):               # Task 30.11
            self.resolve_expression(expr.operand)
        elif type(expr).__name__ in ('CastExpr', 'IsTypeExpr'):   # Task 32.5a
            self.resolve_expression(expr.operand)
            self.resolve_type(expr.target)
        elif isinstance(expr, ConditionalExpr):          # Task 30.7
            self.resolve_expression(expr.condition)
            self.resolve_expression(expr.then_value)
            self.resolve_expression(expr.else_value)
        elif type(expr).__name__ == 'FallbackExpr':      # f() ? default (67.3)
            self.resolve_expression(expr.call)
            self.resolve_expression(expr.default)
        elif type(expr).__name__ == 'ObjectMakeExpr':    # a constructor's new object (32.10b)
            pass
        elif isinstance(expr, PassingExpr):              # byVal a / byRef a (Task 32.10a)
            self.resolve_expression(expr.value)
        elif isinstance(expr, MatchExpr):                # Task 46.2 - an enum case is a bare name
            self.resolve_expression(expr.subject)
            for case in expr.cases:
                for pattern in case.patterns:
                    if pattern.value is not None:
                        self.resolve_expression(pattern.value)
                self.resolve_expression(case.value)
            if expr.else_body is not None:
                self.resolve_expression(expr.else_body)
        elif isinstance(expr, CallExpr):
            self.resolve_call(expr)
        elif isinstance(expr, LambdaExpr):
            self.resolve_lambda(expr)
        elif isinstance(expr, LiteralExpr):
            pass  # Literals don't need resolution
        elif isinstance(expr, InterpolatedStringExpr):
            # Resolve interpolated expressions (skip literal text segments)
            for segment in expr.segments:
                if isinstance(segment, StringExprPart):
                    self.resolve_expression(segment.expression)
        elif isinstance(expr, ArrayLiteralExpr):
            for element in expr.elements:
                self.resolve_expression(element)
        elif isinstance(expr, IndexExpr):
            self.resolve_expression(expr.array)
            if expr.index is not None:                 # cube[][2] - left out (45.12b)
                self.resolve_expression(expr.index)
        elif isinstance(expr, NamedArgument):
            self.resolve_expression(expr.value)
        elif isinstance(expr, (EnumStaticCall, ErrorMakeExpr)):   # Task 25, Task 26
            for argument in expr.arguments:
                self.resolve_expression(argument)
        elif isinstance(expr, MemberExpr):
            # Only the object needs resolving - the field name is checked by the type
            # checker, once the object's struct type is known. `String.toUpper` - a built-in
            # type class, not a variable (Task 18.3.7)
            if not (isinstance(expr.object, IdentifierExpr) and expr.object.name in BUILT_IN_CLASS_NAMES
                    and self.symbol_table.lookup(expr.object.name) is None):
                self.resolve_expression(expr.object)
        # else: unknown expression type, silently ignore

    def resolve_identifier(self, expr: IdentifierExpr) -> None:
        """Check if identifier is defined.

        Args:
            expr: Identifier expression node
        """
        if getattr(expr, 'module_scope', False):            # ::total (47.12, D.200)
            symbol = self.symbol_table.global_scope.lookup(expr.name)
            if symbol is None or not getattr(symbol, 'module_variable', False):
                self.errors.append(SemanticError(
                    f"::{expr.name} - there is no module variable '{expr.name}'", expr.location))
            elif not getattr(self, 'shadowing', False):
                self.errors.append(SemanticError(
                    f"::{expr.name} reaches a module variable hidden by a local - [source] shadowing is off, so nothing "
                    f"hides it: write {expr.name}", expr.location))
            return
        symbol = self.symbol_table.lookup(expr.name)
        if not symbol and expr.name in getattr(self, 'enum_value_names', ()):
            expr.bare_enum = self.enum_value_names[expr.name]   # JUNE - the checker decides where (45.17)
        elif not symbol:
            self.errors.append(SemanticError(
                f"Undefined variable: '{expr.name}'",
                expr.location, fix=spelling_from(self.symbol_table, expr.name)
            ))
        elif self.lambda_scopes and self.is_captured(expr.name):
            self.errors.append(SemanticError(
                f"Lambda uses '{expr.name}' from the surrounding function - closures "
                f"(capturing variables) are not supported yet. Pass '{expr.name}' to the "
                f"lambda as a parameter instead",
                expr.location
            ))

    def is_captured(self, name: str) -> bool:
        """Return True if `name`, used inside the innermost lambda, is defined outside that
        lambda but not at global scope - i.e. using it would make the lambda a closure.

        A closure must keep the captured variable alive after the function that created
        the lambda returns, which needs heap memory and an ownership rule (Task 18.3), so
        v1 lambdas can only use their own parameters and global names (functions).
        """
        lambda_scope = self.lambda_scopes[-1]
        scope = self.symbol_table.current_scope
        while scope is not None:
            if name in scope.symbols:
                return False  # defined inside the lambda (its parameters or deeper)
            if scope is lambda_scope:
                break
            scope = scope.parent
        # Defined outside the lambda - fine only if it's a global (e.g. a function)
        return name not in self.symbol_table.global_scope.symbols

    def resolve_call(self, expr: CallExpr) -> None:
        """Resolve function call.

        Args:
            expr: Call expression node
        """
        # Get function name from callee
        if isinstance(expr.callee, IdentifierExpr):
            func_name = expr.callee.name

            # Check if function is defined
            symbol = self.symbol_table.lookup(func_name)
            if not symbol:
                self.errors.append(SemanticError(
                    f"Undefined function: '{func_name}'",
                    expr.location, fix=spelling_from(self.symbol_table, func_name)
                ))
            elif symbol.symbol_type in ('struct', 'generic_function', 'generic_struct'):
                pass  # A struct constructor, Point(3, 4) (Task 18.2.1); a generic function (33.2a)
            elif symbol.symbol_type != 'function' and not isinstance(symbol.data_type, FunctionType) \
                    and not getattr(symbol, 'loop_placeholder', False):   # a loop's value - typed later (68.4)
                # A variable or parameter holding a function can be called (Task 18.1.3)
                self.errors.append(SemanticError(
                    f"'{func_name}' is not a function",
                    expr.location
                ))
            elif self.lambda_scopes and symbol.symbol_type != 'function' and self.is_captured(func_name):
                self.errors.append(SemanticError(
                    f"Lambda uses '{func_name}' from the surrounding function - closures "
                    f"(capturing variables) are not supported yet",
                    expr.location
                ))
        else:
            # Calling the result of an expression, e.g. (func(int x) : x * 2)(5)
            self.resolve_expression(expr.callee)

        # Resolve arguments
        for arg in expr.arguments:
            self.resolve_expression(arg)

    def resolve_lambda(self, expr: LambdaExpr) -> None:
        """Resolve lambda expression.

        Args:
            expr: Lambda expression node
        """
        # Enter lambda scope - stored on the node so the type checker re-enters the same,
        # already-populated scope (Task 18.1.3)
        self.symbol_table.enter_scope(f"lambda:{id(expr)}")
        expr.scope = self.symbol_table.current_scope
        self.lambda_scopes.append(expr.scope)

        try:
            # Register lambda parameters. A lambda is called through a function value, which
            # carries only parameter types - so its parameters can't have defaults
            for param in expr.parameters:
                self.resolve_type(param.param_type)
                if param.default_value is not None:
                    self.errors.append(SemanticError(
                        f"Lambda parameter '{param.name}' can't have a default value",
                        param.location
                    ))
                self.register_parameter(param)

            # Resolve lambda body - a single expression, or a BlockStmt sharing the
            # parameter scope (via resolve_block, so its .scope is set - fixes Task 15.3)
            if isinstance(expr.body, BlockStmt):
                self.resolve_block(expr.body, new_scope=False)
            else:
                # Single expression body
                self.resolve_expression(expr.body)
        finally:
            self.lambda_scopes.pop()
            try:
                self.symbol_table.exit_scope()
            except SemanticError:
                pass
