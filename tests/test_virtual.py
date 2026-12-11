"""Task 68.3 - `virtual` (CLS.018, D.276): no job - every function can be overridden with `override` unless it is
`sealed` (D.084). It stays a reserved word, and wherever it is written the message says so."""
import pytest

from src.lexer.lexer import Lexer
from src.parser.parser import Parser, ParserError

MESSAGE = "'virtual' is a reserved word with no job - every function can be overridden already"

PLACES = {
    'before a method': 'class A\n    public virtual void function go()\n        print("a")\n',
    'before a property': 'class A\n    virtual property X: int { get; set; }\n',
    'in an interface': 'interface I\n    virtual void function go()\n',
    'before a function': 'virtual void function go()\n    print("a")\n',
    'a module variable': 'int virtual = 3\n',
    'a local variable': 'void function main()\n    int virtual = 3\n',
}


@pytest.mark.parametrize('source', PLACES.values(), ids=PLACES.keys())
def test_virtual_is_reserved_with_a_message(source):
    with pytest.raises(ParserError) as error:
        Parser(Lexer(source).tokenize()).parse_program()
    assert MESSAGE in str(error.value)


def test_override_without_virtual_works():
    source = ('class A\n    public string function name() : "A"\n\nclass B extends A\n'
              '    override string function name() : "B"\n')
    Parser(Lexer(source).tokenize()).parse_program()
