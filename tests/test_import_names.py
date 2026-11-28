"""Task 63 - importing only some names (L10.1, MOD.005, D.241-D.243).

    import geometry { square, circle as c }     // each as `import geometry.square` - no prefix
    from geometry import cube                   // Python's form - the same
    import                                      // a block - indented, or in { }; one import per line is the default
        money.Price
        SQL as Q
"""
import pytest

from src.parser.parser import ParserError
from tests.test_modules import errors, parse_file, run_project

GEOMETRY = {'geometry/shapes.fusion': ('public int function square(int n) : n * n\n'
                                       'public int function circle(int r) : 3 * r * r\n'
                                       'public int function cube(int n) : n * n * n\n'
                                       'internal int function secret() : 42\n'),
            'money/price.fusion': 'public struct Price\n    int cents\n'}

USE = 'void function main()\n    int a = square(3)\n    int b = circle(2)\n    print("{a} {b}")\n'


def project(imports: str, body: str = USE) -> dict:
    return dict(GEOMETRY, **{'main.fusion': imports + '\n\n' + body})


# ---- the forms (spec 150's truth table) ----

@pytest.mark.parametrize('imports', [
    'import geometry { square, circle }',
    'from geometry import square, circle',
    'import geometry {\n    square,\n    circle\n}',
    'import\n    geometry { square }\n    geometry.circle',
    'import {\n    geometry { square }\n    geometry.circle\n}',
    'import geometry.square\nimport geometry.circle',              # one per line - the default, as before
])
def test_each_form(tmp_path, imports):
    assert run_project(str(tmp_path), project(imports)) == ['9 12']


def test_renaming(tmp_path):
    body = 'void function main()\n    int a = sq(3)\n    int b = c(2)\n    int d = k(2)\n    print("{a} {b} {d}")\n'
    assert run_project(str(tmp_path), project('import geometry { square as sq, circle as c }\n'
                                              'from geometry import cube as k', body)) == ['9 12 8']


def test_a_renamed_name_is_not_known_by_its_own_name(tmp_path):
    assert "Undefined function: 'square'" in errors(str(tmp_path), project('import geometry { square as sq }'))


def test_a_block_with_a_type_and_a_module(tmp_path):
    body = 'void function main()\n    Price p = Price(5)\n    int a = geometry.cube(2)\n    print("{@1} {a}")\n'
    files = project('import\n    money.Price\n    geometry', body.replace('"{@1} {a}")', '"{@1} {a}", p.cents)'))
    assert run_project(str(tmp_path), files) == ['5 8']


def test_from_import_star(tmp_path):
    assert run_project(str(tmp_path), project('from geometry import *')) == ['9 12']


# ---- errors ----

@pytest.mark.parametrize('imports, message', [
    ('import geometry { square, triangle }', "Module 'geometry' has no 'triangle' - it has circle, cube, square"),
    ('import geometry { secret }', "secret"),
    ('import geometry { square }\n\nint function square(int n) : n', "'square' is imported from geometry and also "
                                                                      "declared here"),
])
def test_import_errors(tmp_path, imports, message):
    assert message in errors(str(tmp_path), project(imports))


@pytest.mark.parametrize('source, message', [
    ('import geometry { }', "Empty { } - name what to import"),
    ('import geometry { square, square }', "'square' is imported twice in this line"),
    ('import geometry { square', "Expected ',' or '}' after a name"),
    ('from geometry square', "Expected 'import' and the names after the module"),
    ('from geometry import', "Name what to import"),
    ('import\nvoid function main()\n    print("x")', "or the imports indented on the lines below it"),
    ('import {\n}', "An import block holds at least one import"),
])
def test_parse_errors(source, message):
    with pytest.raises(ParserError, match=message.replace('(', r'\(').replace('{', r'\{').replace('}', r'\}')):
        parse_file(source + '\n\nvoid function main()\n    print("x")\n', 'main.fusion')


def test_from_is_still_a_name():
    program = parse_file('void function main()\n    int from = 1\n    print("{from}")\n', 'main.fusion')
    assert program.imports == []
