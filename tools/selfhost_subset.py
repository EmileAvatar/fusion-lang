"""Task 35.12a - list A: the features the self-hosted compiler's own source may use (D.401).

Self-hosting is done on a fixed list, so the compiler being rewritten stops growing (HP.6.6). List A is what
selfhost/ is written in - what it must compile to compile itself (35.13, 35.14, then 35.2). Its source may use
nothing off this list: a feature added here is a decision, made in task/selfhost_subset.md "35.12 The fixed list"
first - not a way round the check.

    python tools/selfhost_subset.py           # the features selfhost/ uses, and any off list A
    python tools/selfhost_subset.py --check   # exit 1 if it uses one off list A (the "subset" check in check.py)
"""
import functools
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / 'tools'))

SOURCE = ROOT / 'selfhost' / 'main.fusion'     # with the modules it imports: lexer, parser, codegen

# A call to a module's own struct (codegen.Ctx(...)) is the walk's 'builtin codegen.Ctx' - one feature here
MODULE_STRUCT = 'feature a module struct made (mod.Name(...))'

LIST_A = {
    # Declarations
    'node ProgramNode', 'node FunctionDecl', 'node ParameterDecl', 'node StructDecl', 'node StructField',
    'node EnumDecl', 'node EnumVariant', 'node ErrorDecl', 'feature public', 'feature variadic parameter',
    'feature T, Error function', 'feature lambda', MODULE_STRUCT,
    # Statements
    'node BlockStmt', 'node VarDeclStmt', 'node AssignmentStmt', 'node ExpressionStmt', 'node IfStmt',
    'node WhileStmt', 'node ForStmt', 'node BreakStmt', 'node ContinueStmt', 'node ReturnStmt', 'node MatchStmt',
    'node MatchCase', 'node MatchPattern', 'feature for over range', 'feature for over collection',
    'feature error capture',
    # Expressions
    'node CallExpr', 'node IdentifierExpr', 'node MemberExpr', 'node IndexExpr', 'node BinaryExpr',
    'node UnaryExpr', 'node LiteralExpr', 'node ArrayLiteralExpr', 'node NewCollectionExpr',
    'node InterpolatedStringExpr', 'node StringTextPart', 'node StringExprPart', 'node StringPositionalPart',
    'node EnumValueExpr', 'node EnumStaticCall', 'node ErrorMakeExpr', 'node ErrorActiveExpr',
    'node SourceLocation', 'call user function',
    'literal int', 'literal string', 'literal bool',
    'op +', 'op -', 'op *', 'op <', 'op <=', 'op >', 'op >=', 'op ==', 'op !=', 'op and', 'op or',
    'unary -', 'unary not',
    # Types
    'node PrimitiveType', 'node ArrayType', 'node ListType', 'node MapType', 'node StructType', 'node EnumType',
    'node ErrorType',
    'type int', 'type bool', 'type string', 'type bytes', 'type void', 'type ArrayType', 'type ListType',
    'type MapType', 'type StructType', 'type EnumType', 'type ErrorType',
    # Built-in functions
    'builtin print', 'builtin len', 'builtin range', 'builtin format', 'builtin exit', 'builtin run',
    'builtin readBytes', 'builtin writeText', 'builtin listFiles', 'builtin lenb', 'builtin toBytes', 'builtin charCode',
    'builtin fromCharCode', 'builtin split', 'builtin slice', 'builtin left', 'builtin right',
    'builtin startsWith', 'builtin endsWith', 'builtin lastIndexOf', 'builtin replace', 'builtin repeat',
    'builtin toUpper', 'builtin toHex', 'builtin toInt', 'builtin toString', 'builtin wrapAdd', 'builtin wrapMul',
    # List / Map methods
    'method .add', 'method .has', 'method .indexOf', 'method .join', 'method .len', 'method .removeAt',
}


@functools.lru_cache(maxsize=1)
def used_features() -> frozenset:
    from example_subset import features_of
    return frozenset(MODULE_STRUCT if f.startswith('builtin ') and '.' in f else f for f in features_of(SOURCE))


def off_the_list() -> list:
    """Each feature selfhost/ uses that list A doesn't hold - empty when it keeps to the list."""
    return sorted(used_features() - LIST_A)


def main(argv) -> int:
    off = off_the_list()
    if '--check' not in argv:
        used = used_features()
        print(f'selfhost/ uses {len(used)} features; list A holds {len(LIST_A)}')
        unused = sorted(LIST_A - used)
        if unused:
            print('on list A, not used now: ' + ', '.join(unused))
    for f in off:
        print(f'[FAIL] selfhost/ uses "{f}" - not on list A (task/selfhost_subset.md "35.12 The fixed list")')
    return 1 if off else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
