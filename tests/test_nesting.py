"""How deep code may go - never a fixed limit of the compiler's own (HP.10, D.413, SET.034).

`[source] nestingBytes` (1 = 255 levels, the default; 2 = 65,535; 4; 8) and `maxNesting` (a number, or "max") set how
deep brackets, call arguments and blocks may go together; one past it is a compile error naming the setting. A flat
chain `a + b + c ...` counts nothing. Python's own limits (its recursion limit, the C limit of `any(...)` over a
generator) no longer decide it: the compile runs on a thread with a large stack (src/utils/deep.py). The self-hosted
compiler counts the same way over its tokens and stops at the same place (tests/test_selfhost.py).
"""
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src.config.project_config import ProjectConfigError, load_project_config   # noqa: E402
from tools.system_names import built_program                    # noqa: E402


def program(kind: str, n: int) -> str:
    """A program nested n deep (brackets, calls, blocks) or a flat chain of n terms; it prints one number."""
    if kind == 'brackets':
        return 'void function main() {\nint x = ' + '(' * n + '1' + ' + 1)' * n + '\nprint("{x}")\n}\n'
    if kind == 'calls':
        return 'int function f(int a) : a + 1\nvoid function main() {\nint x = ' + 'f(' * n + '1' + ')' * n + \
            '\nprint("{x}")\n}\n'
    if kind == 'blocks':
        return 'void function main() {\nint x = 1\n' + 'if x > 0 {\n' * n + 'x = x + 1\n' + '}\n' * n + \
            'print("{x}")\n}\n'
    if kind == 'chain':
        return 'void function main() {\nint x = ' + ' + '.join(['1'] * n) + '\nprint("{x}")\n}\n'
    if kind == 'or':
        return 'void function main() {\nint x = 7\nbool b = ' + ' or '.join(f'x == {i}' for i in range(n)) + \
            '\nprint("{b}")\n}\n'
    if kind == 'text':
        return 'void function main() {\nstring s = ' + ' + '.join(['"a"'] * n) + '\nint n = len(s)\nprint("{n}")\n}\n'
    raise ValueError(kind)


EXPECTED = {'brackets': lambda n: str(n + 1), 'calls': lambda n: str(n + 1), 'blocks': lambda n: '2',
            'chain': lambda n: str(n), 'or': lambda n: 'true', 'text': lambda n: str(n)}


def compile_program(folder: Path, source: str, settings: str = None):
    """Compile with the Python compiler - (exit code, what it printed on stderr)."""
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / 'deep.fusion'
    path.write_text(source, encoding='utf-8', newline='\n')
    if settings is not None:
        (folder / 'settings.toml').write_text(settings, encoding='utf-8', newline='\n')
    built = subprocess.run([sys.executable, str(ROOT / 'main.py'), str(path)], capture_output=True, text=True,
                           timeout=600)
    return built.returncode, built.stderr


def runs(folder: Path) -> str:
    ran = subprocess.run([str(built_program(folder / 'deep'))], capture_output=True, text=True, timeout=60)
    assert ran.returncode == 0, ran.stdout + ran.stderr
    return ran.stdout.strip()


@pytest.mark.parametrize('kind', ['brackets', 'calls', 'blocks'])
def test_255_deep_compiles_and_runs(tmp_path, kind):
    """The default, 1 byte: 255 levels - Python's own limit stopped brackets at 74, calls doubled their work a level"""
    code, err = compile_program(tmp_path, program(kind, 255))
    assert code == 0, err
    assert runs(tmp_path) == EXPECTED[kind](255)


@pytest.mark.parametrize('kind, line', [('brackets', 2), ('calls', 3), ('blocks', 259)])
def test_256_deep_is_an_error_naming_the_setting(tmp_path, kind, line):
    code, err = compile_program(tmp_path, program(kind, 256))
    assert code == 1
    assert f'deep.fusion:{line}:' in err
    assert 'nested 256 deep - [source] nestingBytes = 1 allows 255; set nestingBytes = 2 in settings.toml' in err


@pytest.mark.parametrize('kind, n', [('chain', 3000), ('or', 1000), ('text', 2000)])
def test_a_flat_chain_costs_no_depth(tmp_path, kind, n):
    """`1 + 1 + ...` 3,000 terms at the default - the Python compiler stopped at 489 (and a constant check took
    minutes: worked out again at every step)"""
    code, err = compile_program(tmp_path, program(kind, n))
    assert code == 0, err
    assert runs(tmp_path) == EXPECTED[kind](n)


@pytest.mark.parametrize('kind', ['brackets', 'calls', 'blocks'])
def test_two_bytes_lets_1000_through(tmp_path, kind):
    code, err = compile_program(tmp_path, program(kind, 1000), '[source]\nnestingBytes = 2\n')
    assert code == 0, err
    assert runs(tmp_path) == EXPECTED[kind](1000)


def test_max_nesting_sets_a_specific_limit(tmp_path):
    """A safety-critical project's own limit - 64 lets 64 through and stops at 65, naming maxNesting"""
    settings = '[source]\nmaxNesting = 64\n'
    code, err = compile_program(tmp_path / 'a', program('brackets', 64), settings)
    assert code == 0, err
    code, err = compile_program(tmp_path / 'b', program('brackets', 65), settings)
    assert code == 1
    assert 'nested 65 deep - [source] maxNesting = 64 allows 64; set maxNesting larger in settings.toml' in err


def test_the_message_at_8_bytes_names_no_larger_size(tmp_path):
    """At 8 bytes there is no larger size to name - maxNesting is the one that stops it"""
    code, err = compile_program(tmp_path, program('brackets', 11), '[source]\nnestingBytes = 8\nmaxNesting = 10\n')
    assert code == 1 and 'maxNesting = 10 allows 10' in err


@pytest.mark.parametrize('settings, words', [
    ('nestingBytes = 3', 'nestingBytes must be 1'),
    ('nestingBytes = true', 'nestingBytes must be 1'),
    ('nestingBytes = "2"', 'nestingBytes must be 1'),
    ('maxNesting = 0', 'maxNesting must be a whole number of 1 or more'),
    ('maxNesting = "lots"', 'maxNesting must be a whole number'),
    ('maxNesting = 256', 'maxNesting = 256 is more than source.nestingBytes = 1 holds (255)'),
    ('nestingBytes = 2\nmaxNesting = 70000', 'more than source.nestingBytes = 2 holds (65,535)'),
])
def test_a_bad_setting_is_an_error(tmp_path, settings, words):
    (tmp_path / 'settings.toml').write_text(f'[source]\n{settings}\n', encoding='utf-8')
    with pytest.raises(ProjectConfigError, match='source'):
        load_project_config(str(tmp_path / 'main.fusion'))
    try:
        load_project_config(str(tmp_path / 'main.fusion'))
    except ProjectConfigError as error:
        assert words in str(error)


def test_the_limit_from_the_settings():
    from src.config.project_config import SourceConfig
    assert SourceConfig().nesting_limit == 255
    assert SourceConfig(nesting_bytes=2).nesting_limit == 65535
    assert SourceConfig(nesting_bytes=4).nesting_limit == 4294967295
    assert SourceConfig(nesting_bytes=8).nesting_limit == 18446744073709551615
    assert SourceConfig(nesting_bytes=2, max_nesting=1000).nesting_limit == 1000


def test_a_walk_with_any_of_goes_past_pythons_c_limit():
    """Python 3.13 stops recursion through `any(...)` over a generator at about 1,000 levels on Windows; any_of is a
    Python loop - 50,000 levels on the large stack run_deep gives"""
    from src.utils.deep import any_of, run_deep

    class Node:
        def __init__(self, inner):
            self.inner = inner

    def deepest(node):
        return node is None or any_of(deepest(x) for x in [node.inner])

    def work():
        chain = None
        for _ in range(50_000):
            chain = Node(chain)
        return deepest(chain)

    assert run_deep(work, 255) is True
