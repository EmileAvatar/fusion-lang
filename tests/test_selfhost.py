"""Tests for Task 28 - the Fusion compiler written in Fusion (selfhost/).

The Python compiler builds selfhost/main.fusion once; the tests then run that exe.
- Its lexer (28.2): `--tokens` must print exactly the tokens the Python lexer makes, for
  every tier 1 program (task/selfhost_subset.md) - and for every other example too, as the
  lexer is complete.
- The whole compiler (28.3-28.6): each program in SLICES is built by both compilers; both
  programs must print the same and exit the same, and the selfhost-built one passes the
  leak check (-DFUSION_LEAK_CHECK). SLICES grows one program at a time until it is tier 1.
"""

import shutil
import tempfile

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

from src.lexer import Lexer
from tests.test_runtime_header import TIER_1
from tools.example_files import example_path
from tools.selfhost_build import selfhost_exe
from tools.selfhost_compare import SAME, compare, scoreboard, source_of
from tools.system_names import built_program

ROOT = Path(__file__).resolve().parent.parent

# Spread over every worker (61.5b): the compiler is built once into a shared folder (tools/selfhost_build.py - the
# first worker builds it under a lock, the others wait for it) and each test works in a folder of its own.
@pytest.fixture(scope='session')
def selfhost():
    """The self-hosted compiler built by the Python compiler - once per test run, shared by every worker."""
    return selfhost_exe()


def shown(text: str) -> str:
    """The same escaping as the Fusion lexer's dump (selfhost/lexer/lexer.fusion, shown)."""
    text = text.replace('\\', '\\\\').replace('"', '\\"').replace('\n', '\\n')
    return '"' + text.replace('\t', '\\t').replace('\r', '\\r') + '"'


def python_tokens(path: Path) -> list:
    """The Python lexer's tokens in the selfhost dump format: KIND "value" line:col."""
    lines = []
    for token in Lexer(path.read_text(encoding='utf-8'), str(path)).tokenize():
        value = shown(token.value)
        if token.type.name == 'STRING_LIT':
            tags = {'STRING_PART': 'S', 'INTERP_VAR': 'V', 'INTERP_POS': 'P'}
            value = ' '.join(tags[kind] + shown(text) for kind, text in json.loads(token.value))
        lines.append(f'{token.type.name} {value} {token.location.line}:{token.location.column}')
    return lines


def selfhost_tokens(exe: Path, path: Path) -> list:
    result = subprocess.run([str(exe), str(path), '--tokens'], capture_output=True, timeout=60)
    assert result.returncode == 0, result.stdout + result.stderr
    return result.stdout.decode('utf-8').replace('\r\n', '\n').strip('\n').split('\n')


ALL_EXAMPLES = sorted(p.relative_to(ROOT / 'examples').as_posix()
                      for p in (ROOT / 'examples').rglob('*.fusion'))


@pytest.mark.parametrize('name', ALL_EXAMPLES)
def test_selfhost_lexer_makes_the_python_lexers_tokens(selfhost, name):
    path = ROOT / 'examples' / name
    expected = python_tokens(path)
    actual = selfhost_tokens(selfhost, path)
    for i, (want, got) in enumerate(zip(expected, actual)):
        assert got == want, f'token {i + 1}'
    assert len(actual) == len(expected)


# What no example shows (35.0, 35.0b): a range after a whole number or a decimal, a `#!` first line, a
# Fusion.Settings block first in the file - braced or indented, after a `#!` line too
FIRST_LINES = {
    'range': 'void function main()\n    for i in 1...10 step 2\n        print("{i}")\n'
             '    for x in 0.0...1.0 step 0.5\n        print("{x}")\n',
    'shebang': '#!/usr/bin/env fusion run\nvoid function main()\n    print("hi")\n',
    'settings_braced': 'Fusion.Settings {\n    [strings]\n    maxLength = 10\n}\nvoid function main()\n'
                       '    print("hi")\n',
    'shebang_then_settings': '#!/usr/bin/env fusion run\nFusion.Settings\n    [strings]\n    maxLength = 10\n\n'
                             'void function main()\n    int a = 1...3\n',
    # 35.0c: Windows line ends - every NEWLINE where the Python lexer puts it, the last line's too
    'crlf': 'void function main()\r\n    int a = 1\r\n    if a > 0\r\n        print("{a}")\r\n',
    'crlf_no_last_newline': 'void function main()\r\n    print("hi")',
    'crlf_blank_and_comment': 'void function main()\r\n\r\n    // a comment\r\n    print("hi")  \r\n',
}


@pytest.mark.parametrize('name', sorted(FIRST_LINES))
def test_selfhost_lexer_first_lines_and_ranges(selfhost, name, tmp_path):
    path = tmp_path / f'{name}.fusion'
    path.write_text(FIRST_LINES[name], encoding='utf-8', newline='\n')
    assert selfhost_tokens(selfhost, path) == python_tokens(path)


# The tier 1 programs the selfhost compiler builds so far, in the order they were added
SLICES = ['hello_world',
          # slice 2: functions, parameters, if / while / for range, checked arithmetic, print
          'factorial', 'fizzbuzz', 'max_three', 'sum_array', 'const_demo', 'calculator',
          'syntax_functions_and_blocks',
          # slice 3: string values (owned, copied, freed), floats / chars / bools, format,
          # default and named arguments
          'syntax_strings', 'syntax_variables_and_control_flow', 'syntax_interpolation',
          'syntax_defaults_and_named_args',
          # slice 4: fixed arrays (checked indexes, len, int[] parameters, for over arrays),
          # function values, function types and lambdas
          'arrays_demo', 'functions_demo', 'syntax_lambdas',
          # slice 5: structs (fields, defaults, named construction, copies, strings inside,
          # arrays of structs, returned arrays), equality across types - tier 1 complete
          'structs_demo', 'syntax_structs', 'syntax_equality']
assert sorted(SLICES) == sorted(TIER_1)
# Tier 2 (35.13): List, Map, enums, match - one program at a time
TIER_2_SLICES = ['syntax_lists', 'syntax_maps', 'syntax_enums', 'syntax_enum_data', 'syntax_match']


def run_exe(exe: Path, stderr: bool = False, own_folder: bool = False) -> tuple:
    """own_folder: run in the program's folder - for a program that writes a file (35.14d)"""
    result = subprocess.run([str(exe), '--headless'], capture_output=True, timeout=60,
                            stdin=subprocess.DEVNULL, cwd=str(exe.parent) if own_folder else None)
    out = (result.returncode, result.stdout.decode('utf-8', 'replace').replace('\r\n', '\n'))
    if stderr:         # an error's message and its trace as well (35.14b)
        out += (result.stderr.decode('utf-8', 'replace').replace('\r\n', '\n'),)
    return out


SCOREBOARD = scoreboard()        # 35.1a: every example both compilers build the same (tools/selfhost_compare.py)
assert {f'{example_path(n).parent.name}/{n}' for n in SLICES + TIER_2_SLICES} <= set(SCOREBOARD)


@pytest.mark.parametrize('label', SCOREBOARD)
def test_selfhost_builds_the_program_the_python_compiler_builds(selfhost, label):
    """Built by both, run: the same stdout, stderr and exit code, the self-hosted one under its leak check (D.418) -
    a program on the scoreboard never drops off unnoticed"""
    result = compare(selfhost, source_of(label))
    assert result.state == SAME, f'{label}: {result.state} - {result.detail}'


def both_compilers_agree(selfhost, source: Path, stderr: bool = False, own_folder: bool = False) -> bool:
    """Build `source` with both compilers; the two programs print the same and exit the same."""
    name = source.stem
    with tempfile.TemporaryDirectory() as tmp:
        python_dir, selfhost_dir = Path(tmp) / 'python', Path(tmp) / 'selfhost'
        python_dir.mkdir()
        selfhost_dir.mkdir()
        shutil.copy(source, python_dir)
        shutil.copy(source, selfhost_dir)
        built = subprocess.run([sys.executable, str(ROOT / 'main.py'), str(python_dir / source.name)],
                               capture_output=True, text=True, timeout=120)
        assert built.returncode == 0, built.stderr
        built = subprocess.run([str(selfhost), str(selfhost_dir / source.name), '--leak-check',
                                '--runtime', str(ROOT / 'runtime')],
                               capture_output=True, timeout=120)
        assert built.returncode == 0, built.stdout.decode('utf-8', 'replace')
        expected = run_exe(built_program(python_dir / name), stderr, own_folder)
        actual = run_exe(built_program(selfhost_dir / name), stderr, own_folder)
    assert actual == expected     # same output and exit code - and exit 3 / 4 would be a leak
    return True


# ---------------------------------------------------------------- 35.13a the parser: enums, match, List / Map, byVal

def selfhost_ast(exe: Path, path: Path) -> tuple:
    result = subprocess.run([str(exe), str(path), '--ast'], capture_output=True, timeout=60)
    return result.returncode, result.stdout.decode('utf-8', 'replace').replace('\r\n', '\n').strip()


# name -> (source, the tree --ast prints); each form the Python parser reads, in every block style it allows
AST_CASES = {
    'enum_one_line': ('enum Color: RED, GREEN BLUE\n',
                      '(Enum Color (Value RED - ()) (Value GREEN - ()) (Value BLUE - ()))'),
    'enum_block_values': ('enum Status\n    OK = 200\n    NOT_FOUND = 404\n    TEAPOT\n',
                          '(Enum Status (Value OK 200 ()) (Value NOT_FOUND 404 ()) (Value TEAPOT - ()))'),
    'enum_braces': ('enum Dir {\n    UP, DOWN\n    LEFT\n}\n',
                    '(Enum Dir (Value UP - ()) (Value DOWN - ()) (Value LEFT - ()))'),
    'enum_end': ('enum Dir\n    UP\n    DOWN\nEnd enum\n', '(Enum Dir (Value UP - ()) (Value DOWN - ()))'),
    'enum_data': ('enum Node\n    Num(int value)\n    Add(Node left, Node right)\n    Leaf\n',
                  '(Enum Node (Value Num - ((Param int value -))) (Value Add - ((Param Node left -) (Param Node right -)))'
                  ' (Value Leaf - ()))'),
    'enum_data_lists': ('enum T {\n    Func(List<T> params, T result)\n    Unknown\n}\n',
                        '(Enum T (Value Func - ((Param List<T> params -) (Param T result -))) (Value Unknown - ()))'),
    'match_indented': ('void function f(Light l)\n    match l\n        case RED, YELLOW\n            print("stop")\n'
                       '        case GREEN: print("go")\n',
                       '(Function f void ((Param Light l -)) (Block (Match l (Case (RED YELLOW) (Block (Call print "stop")))'
                       ' (Case (GREEN) (Block (Call print "go"))))))'),
    'match_bindings_else': ('double function f(Shape s)\n    match s\n        case RECT(w, _): return w\n'
                            '        else: return 0.0\n',
                            '(Function f double ((Param Shape s -)) (Block (Match s (Case ((Call RECT w _)) (Block (Return w)))'
                            ' (Else (Block (Return 0.0))))))'),
    'match_braces_default': ("void function f(char c) {\n    match c {\n        case '+', '-' {\n            print(\"op\")\n"
                             "        }\n        case '7': return\n        default: print(\"other\")\n    }\n}\n",
                             "(Function f void ((Param char c -)) (Block (Match c (Case ('+' '-') (Block (Call print \"op\")))"
                             " (Case ('7') (Block (Return -))) (Else (Block (Call print \"other\"))))))"),
    'match_end': ('void function f(int n)\n    match n\n        case 1: print("one")\n    End match\n',
                  '(Function f void ((Param int n -)) (Block (Match n (Case (1) (Block (Call print "one"))))))'),
    'collections': ('void function f()\n    List<int> xs = [1, 2]\n    Map<string, int> m = Map<string, int>()\n'
                    '    List<List<int>> grid = []\n    Map<string, List<string>> groups\n'
                    '    Dictionary<string, int> d\n    List<string> names = List<string>()\n    xs.add(3)\n',
                    '(Function f void () (Block (Var List<int> xs [1 2]) (Var Map<string, int> m (New Map<string, int>))'
                    ' (Var List<List<int>> grid []) (Var Map<string, List<string>> groups -) (Var Map<string, int> d -)'
                    ' (Var List<string> names (New List<string>)) (Call (. xs add) 3)))'),
    'collection_parameter_result': ('List<string> function f(Map<string, int> m, List<int> xs) : []\n',
                                    '(Function f List<string> ((Param Map<string, int> m -) (Param List<int> xs -))'
                                    ' (Block (Return [])))'),
    'passing_words': ('void function f(List<int> a)\n    List<int> b = byVal a\n    g(byRef a, readonly a)\n'
                      '    int byVal = 1\n    print("{byVal}")\n',
                      '(Function f void ((Param List<int> a -)) (Block (Var List<int> b (byVal a))'
                      ' (Call g (byRef a) (readonly a)) (Var int byVal 1) (Call print "{byVal}")))'),
    'less_than_still_compares': ('bool function f(int List, int b)\n    return List < b and b > 2\n',
                                 '(Function f bool ((Param int List -) (Param int b -)) (Block (Return (and (< List b) (> b 2)))))'),
    # 35.14a: import, public, `T, Error function`, a capture, `string... args`
    'imports': ('import lexer\nimport lexer.Token\n\nvoid function main()\n    print("x")\n',
                '(Import lexer)\n(Import lexer.Token)\n(Function main void () (Block (Call print "x")))'),
    'public_declarations': ('public struct P\n    int x\n\npublic enum E: A\n\npublic int function f() : 1\n',
                            '(Struct P (Field int x -))\n(Enum E (Value A - ()))\n(Function f int () (Block (Return 1)))'),
    'fails_function': ('int, Error function f(int x)\n    if x < 0\n        return Error("negative")\n    return x\n\n'
                       'Parsed, Error function g() : h()\n',
                       '(Function f int, Error ((Param int x -)) (Block (If (< x 0) (Block (Return (Call Error "negative"))) -)'
                       ' (Return x)))\n(Function g Parsed, Error () (Block (Return (Call h ))))'),
    'capture': ('void function main(string... args)\n    int v, Error err = f(1)\n    if err\n        print(err.message)\n'
                '    List<int> xs, Error e2 = g()\n',
                '(Function main void ((Param string[] args -)) (Block (Capture int v err (Call f 1))'
                ' (If err (Block (Call print (. err message))) -) (Capture List<int> xs e2 (Call g ))))'),
}


@pytest.mark.parametrize('name', sorted(AST_CASES))
def test_selfhost_parser_reads_enums_match_and_collections(selfhost, name, tmp_path):
    source, expected = AST_CASES[name]
    path = tmp_path / f'{name}.fusion'
    path.write_text(source, encoding='utf-8', newline='\n')
    code, out = selfhost_ast(selfhost, path)
    assert code == 0, out
    assert out == expected


@pytest.mark.parametrize('name', ['syntax_enums', 'syntax_enum_data', 'syntax_match', 'syntax_lists', 'syntax_maps'])
def test_selfhost_parser_reads_the_tier_2_examples(selfhost, name):
    code, out = selfhost_ast(selfhost, example_path(name))
    assert code == 0 and out.startswith('('), out


@pytest.mark.parametrize('module', ['main.fusion', 'lexer/lexer.fusion', 'parser/parser.fusion', 'codegen/codegen.fusion'])
def test_selfhost_parser_reads_its_own_source(selfhost, module):
    """35.14a: every file of the compiler's own source parses - imports, `T, Error` functions, captures"""
    code, out = selfhost_ast(selfhost, ROOT / 'selfhost' / module)
    assert code == 0 and out.startswith('('), out[:300]


@pytest.mark.parametrize('source, message', [
    ('void function f(int n)\n    match n\n        print("x")\n', "Expected 'case', 'else' or 'default'"),
    ('void function f()\n    int v, string s = g()\n', "Expected 'Error' or an error type - a second name holds the error"),
    ('enum\n', "Expected the enum's name after 'enum'"),
    ('void function f()\n    Map<string int> m\n', "Expected ',' between the Map's key and value types"),
])
def test_selfhost_parser_errors_name_what_is_missing(selfhost, source, message, tmp_path):
    path = tmp_path / 'bad.fusion'
    path.write_text(source, encoding='utf-8', newline='\n')
    code, out = selfhost_ast(selfhost, path)
    assert code != 0 and message in out, out


# ---------------------------------------------------------------- 35.13b List<T> and 35.13c Map<K, V> in the code generator

LIST_ERROR = 'void function main()\n    List<int> xs = [1, 2]\n    print("start")\n    {}\n    print("never")\n'

# name -> a program; each built by both compilers, the same output and exit code, leak-free
LIST_PROGRAMS = {
    'shared_with_a_function': (
        'void function grow(List<int> xs)\n    xs.add(99)\n\n'
        'List<int> function make(int n)\n    List<int> r = []\n    for i in range(0, n)\n        r.add(i * i)\n    return r\n\n'
        'void function main()\n    List<int> a = [1, 2]\n    grow(a)\n    print("{@1}", a.len())\n'
        '    List<int> b = make(4)\n    print("{@1} {@2}", b[3], b.len())\n    List<int> c = b\n    c.add(5)\n'
        '    print("{@1}", c.len())\n    a.removeAt(0)\n    print("{@1} {@2}", a.indexOf(99), a.contains(2))\n'),
    'structs_strings_nested': (
        'struct Point\n    int x\n    int y\n\nstruct Bag\n    string label\n    List<string> items\n\n'
        'List<string> function names(int n)\n    List<string> r = List<string>()\n    for i in range(0, n)\n'
        '        r.add("n{i}")\n    return r\n\n'
        'int function firstLong(List<string> xs)\n    for i in range(0, xs.len())\n        if len(xs[i]) > 2\n'
        '            return i\n    return -1\n\n'
        'string function find(List<string> xs, string want)\n    for x in names(5)\n        if x == want\n'
        '            return x\n    return "none"\n\n'
        'void function main()\n    List<Point> ps = [Point(1, 2), Point(3, 4)]\n    ps.add(Point(5, 6))\n    ps[1].x = 30\n'
        '    int sum = 0\n    for p in ps\n        sum = sum + p.x\n    print("{@1} {@2}", sum, ps[1] == Point(30, 4))\n'
        '    List<string> ws = names(3)\n    ws[0] = "zero"\n    ws.insert(1, "one")\n    ws.removeAt(2)\n'
        '    print("{@1}", ws.join(","))\n    print("{@1} {@2}", firstLong(ws), find(ws, "n3"))\n'
        '    for w in words("a bb ccc")\n        if w == "bb"\n            continue\n        if w == "ccc"\n            break\n'
        '        print(w)\n    Bag b = Bag("b", ["x"])\n    Bag c = byVal b\n    c.items.add("y")\n'
        '    print("{@1} {@2}", b.items.len(), c.items.len())\n'
        '    List<List<string>> grid = [["a"], ["b", "c"]]\n    grid[1].add("d")\n    List<string> row = grid[1]\n'
        '    print("{@1} {@2} {@3}", row.len(), grid[0][0], len(grid))\n'
        '    List<int> empty\n    print("{@1} {@2}", empty.len(), empty == [])\n'
        '    List<string> sorted = ["pear", "apple", "fig"]\n    sorted.sort()\n    print(sorted.join(" "))\n'
        '    List<double> ds = [2.5, 1.0]\n    ds.sort()\n    print("{@1}", ds[0])\n'
        '    print("{@1}", "x".split("").len())\n    print("{@1}", join(["p", "q"], "-"))\n'),
    'index_outside': LIST_ERROR.format('print("{@1}", xs[3])'),
    'set_outside': LIST_ERROR.format('xs[2] = 1'),
    'insert_outside': LIST_ERROR.format('xs.insert(5, 1)'),
    'remove_outside': LIST_ERROR.format('xs.removeAt(-1)'),
    # 35.13c Map<K, V>
    'maps': 'struct Index\n    string name\n    Map<string, List<int>> places\n\nvoid function note(Map<string, string> m, string k)\n    m[k] = "seen {k}"\n\nMap<int, string> function squares(int n)\n    Map<int, string> r\n    for i in range(0, n)\n        r[i * i] = "sq{i}"\n    return r\n\nvoid function main()\n    Map<string, string> m\n    note(m, "a")\n    note(m, "b")\n    m["a"] = "changed"\n    print("{@1} {@2} {@3}", m["a"], m["b"], m.len())\n    Map<string, string> copy = byVal m\n    copy["c"] = "only in copy"\n    print("{@1} {@2} {@3}", m.len(), copy.len(), m == copy)\n    print("{@1} {@2}", copy.remove("c"), m == copy)\n    Map<int, string> sq = squares(100)\n    print("{@1} {@2} {@3}", sq.len(), sq[81 * 81], sq.has(50))\n    int total = 0\n    for k in sq\n        total = total + k\n    print("{@1}", total)\n    Index ix = Index("i", Map<string, List<int>>())\n    ix.places["x"] = [1]\n    ix.places["x"].add(2)\n    ix.places["y"] = []\n    Index other = byVal ix\n    other.places["x"].add(3)\n    print("{@1} {@2} {@3}", ix.places["x"].len(), other.places["x"].len(), ix.places.keys().toList().join(","))\n    print("{@1}", m.get("zz", "none"))\n    string key = "b"\n    print("{@1}", m["{key}"])\n    m["{key}{key}"] = "bb"\n    print("{@1}", m.get("bb", "?"))\n    for k in squares(3).keys()\n        print("{k}")\n',
    'missing_string_key': 'void function main()\n    Map<string, int> m\n    m["a"] = 1\n    print("{@1}", m["b"])\n',
    'missing_char_key': "void function main()\n    Map<char, int> m\n    print(\"start\")\n    print(\"{@1}\", m['x'])\n",
    'missing_int_key': 'void function main()\n    Map<int, string> m\n    m[1] = "one"\n    print(m[1])\n    print(m[2])\n',
}


@pytest.mark.parametrize('name', sorted(LIST_PROGRAMS))
def test_selfhost_lists_match_the_python_compiler(selfhost, name, tmp_path):
    path = tmp_path / f'{name}.fusion'
    path.write_text(LIST_PROGRAMS[name], encoding='utf-8', newline='\n')
    assert both_compilers_agree(selfhost, path)


# ---------------------------------------------------------------- 35.13d enums and match

# name -> a program, as LIST_PROGRAMS: an enum holding itself (a tree), data on the heap (strings, Lists),
# plain enums (numbers given, values(), fromString, a Map key, a struct field default), match on values;
# the run-time errors - an unknown name, a match on null, toInt() on null, a missing enum key
ENUM_PROGRAMS = {
    # 35.13e: break in a case ends the match (freeing what the case holds), a loop inside a case its own break,
    # continue the loop's; a match on a new string
    'match_break': 'enum Step\n    Go(string place)\n    Stop\n\nstring function label(int i) : "item{i}"\n\nvoid function main()\n    for i in range(0, 5)\n        match i\n            case 1\n                print("one")\n                break\n            case 2\n                string s = "two {i}"\n                if i == 2\n                    print(s)\n                    break\n                print("not here")\n            case 3\n                for k in range(0, 10)\n                    if k == 2\n                        break\n                    print("k{k}")\n                print("three done")\n            default\n                if i == 4\n                    continue\n                print("other {i}")\n        print("after {i}")\n    List<Step> steps = [Step.Go("home"), Step.Stop, Step.Go("work")]\n    for st in steps\n        match st\n            case Go(w)\n                if w == "home"\n                    print("skip home")\n                    break\n                print("go " + w)\n            case Stop: print("stop")\n    for j in range(0, 3)\n        match label(j)\n            case "item1"\n                print("found 1")\n                break\n            default: print(label(j))\n',
    'expr_tree': 'enum Expr\n    Num(int value)\n    Add(Expr left, Expr right)\n    Mul(Expr left, Expr right)\n    Neg(Expr inner)\n\nint function eval(Expr e)\n    match e\n        case Num(v): return v\n        case Add(a, b): return eval(a) + eval(b)\n        case Mul(a, b): return eval(a) * eval(b)\n        case Neg(x): return 0 - eval(x)\n\nstring function show(Expr e)\n    match e\n        case Num(v): return format("{@1}", v)\n        case Add(a, b): return "(" + show(a) + " + " + show(b) + ")"\n        case Mul(a, b): return show(a) + " * " + show(b)\n        case Neg(x): return "-" + show(x)\n\nExpr function build(int n)\n    if n == 0\n        return Expr.Num(1)\n    return Expr.Add(build(n - 1), Expr.Num(n))\n\nvoid function main()\n    Expr e = Expr.Mul(Expr.Add(Expr.Num(2), Expr.Num(3)), Expr.Neg(Expr.Num(4)))\n    print("{@1} = {@2}", show(e), eval(e))\n    Expr copy = byVal e\n    print("{@1}", copy == e)\n    print("{@1}", eval(build(50)))\n    match build(4)\n        case Add(a, b): print("add of {@1}", eval(b))\n        else: print("other")\n    List<Expr> xs = [Expr.Num(7), Expr.Neg(Expr.Num(8))]\n    for x in xs\n        print("{x} {@1}", eval(x))\n    print("{@1} {@2}", Expr.Num(1) == Expr.Num(2), Expr.Neg(Expr.Num(2)) == Expr.Neg(Expr.Num(2)))\n    e = build(2)\n    print(show(e))\n',
    'enum_heap': 'enum Event\n    Login(string user)\n    Tags(List<string> names, int count)\n    Quit\n\nstring function describe(Event e)\n    match e\n        case Login(u): return "login " + u\n        case Tags(ns, c): return format("{@1} tags: {@2}", c, ns.join(","))\n        case Quit: return "quit"\n\nstruct Log\n    List<Event> events\n    string name\n\nvoid function main()\n    List<string> t = ["a", "b"]\n    Event a = Event.Login("ada")\n    Event b = Event.Tags(byVal t, 2)\n    t.add("c")\n    print(describe(b))\n    Log log = Log([a, b, Event.Quit], "main")\n    for e in log.events\n        print(describe(e))\n    Log other = byVal log\n    print("{@1}", other.events == log.events)\n    a = Event.Quit\n    print(describe(a))\n    print("{@1} {@2}", a, b.toString())\n    Event n\n    print("{n}")\n    match Event.Login("bob")\n        case Login(u): print("hello " + u)\n        else: print("no")\n',
    'enum_values': 'enum Level: LOW, MEDIUM, HIGH\nenum Code\n    A = -2\n    B\n    C = 10\n    D\n\nstruct Task\n    string name\n    Level level = Level.MEDIUM\n\nstring function word(Level l)\n    match l\n        case LOW, MEDIUM: return "fine"\n        case HIGH: return "urgent"\n\nvoid function main()\n    for l in Level.values()\n        print("{l} {@1} {@2}", l.toInt(), word(l))\n    for c in Code.values()\n        print("{c}={@1}", c.toInt())\n    Task t = Task("x")\n    print("{@1} {@2}", t.name, t.level)\n    Map<Level, string> names\n    names[Level.HIGH] = "h"\n    names[Level.LOW] = "l"\n    for k in names\n        print("{k}: {@1}", names[k])\n    List<Level> ls = Level.values()\n    print("{@1} {@2}", ls.contains(Level.HIGH), ls.indexOf(Level.MEDIUM))\n    Level x = Level.fromString("HIGH")\n    print("{@1}", x == Level.HIGH)\n    Code d = Code.D\n    match d\n        case A: print("a")\n        case C, D: print("c or d")\n        else: print("b")\n    int n = 3\n    match n\n        case 1, 2: print("small")\n        case 3: print("three")\n        else: print("big")\n    string s = "go"\n    match s\n        case "stop": print("stopping")\n        case "go": print("going")\n        else: print("?")\n',
    'unknown_name': 'enum Color: RED, GREEN\n\nvoid function main()\n    Color c = Color.fromString("PINK")\n    print("{c}")\n',
    'null_match': 'enum Shape\n    CIRCLE(double r)\n    EMPTY\n\nvoid function main()\n    Shape s\n    match s\n        case CIRCLE(r): print("c")\n        case EMPTY: print("e")\n',
    'null_toint': 'enum Color: RED, GREEN\n\nvoid function main()\n    Color c\n    print("{@1}", c.toInt())\n',
    'missing_enum_key': 'enum Color: RED, GREEN\n\nvoid function main()\n    Map<Color, int> m\n    m[Color.RED] = 1\n    print("{@1}", m[Color.GREEN])\n',
}


@pytest.mark.parametrize('name', sorted(ENUM_PROGRAMS))
def test_selfhost_enums_match_the_python_compiler(selfhost, name, tmp_path):
    path = tmp_path / f'{name}.fusion'
    path.write_text(ENUM_PROGRAMS[name], encoding='utf-8', newline='\n')
    assert both_compilers_agree(selfhost, path)


# ---------------------------------------------------------------- 35.14b errors: every failure travels
ERROR_PROGRAMS = {
    # returned (return Error) and run-time errors alike: caught by a capture, or printed with their trace at main;
    # strings, Lists, structs and enums worked out before the failure freed on the way (the leak check)
    'captured_and_uncaught': 'string, Error function pick(List<string> xs, int i)\n    if i < 0\n        return Error("negative")\n    return "got " + xs[i]\n\nstring function name(int n) : "n{n}"\n\nstring, Error function both(List<string> xs, int i)\n    return name(1) + pick(xs, i)\n\nvoid function main()\n    List<string> xs = ["a"]\n    string s, Error err = pick(xs, 5)\n    if err\n        print("caught: " + err.message)\n    string t, Error e2 = both(xs, -1)\n    if e2\n        print("caught: " + e2.message)\n    print(pick(xs, 0))\n    print(pick(xs, 3))\n',
    'failing_conditions_and_loops': 'enum Kind\n    A\n    B\n\nstring function name(int n) : "n{n}"\n\nint function at(List<int> ns, int i) : ns[i]\n\nint, Error function chain(List<int> ns, int i)\n    string s = name(1)\n    if at(ns, 0) > 5\n        return 1\n    else if at(ns, i) > 0\n        return 2\n    return 3\n\nint, Error function looping(List<int> ns)\n    int i = 0\n    string s = name(2)\n    while at(ns, i) > 0\n        string t = name(i)\n        i = i + 1\n    return i\n\nList<int> function grab(List<List<int>> ls, int i) : ls[i]\n\nint, Error function each(List<List<int>> ls, int i)\n    int total = 0\n    for n in grab(ls, i)\n        total = total + n\n    return total\n\nKind function kindAt(List<Kind> ks, int i) : ks[i]\n\nstring, Error function which(List<Kind> ks, int i)\n    match kindAt(ks, i)\n        case A: return "a"\n        case B: return "b"\n\nvoid function main()\n    List<int> ns = [1, 2]\n    int a, Error e1 = chain(ns, 4)\n    print("1 {a} {e1.message}")\n    int b, Error e2 = looping(ns)\n    print("2 {b} {e2.message}")\n    int c, Error e3 = each([[1, 2], [3]], 2)\n    print("3 {c} {e3.message}")\n    int d, Error e4 = each([[1, 2], [3]], 1)\n    print("4 {d}")\n    string w, Error e5 = which([Kind.A], 3)\n    print("5 {w}|{e5.message}")\n',
    'trace_through_functions': 'int function deep(List<int> ns, int i)\n    string s = "held"\n    return ns[i]\n\nint function mid(List<int> ns)\n    List<string> keep = ["k"]\n    return deep(ns, 3) + 1\n\nvoid function main()\n    List<int> ns = [1]\n    string t = "t"\n    for i in range(0, 3)\n        string inside = "x{i}"\n        if i == 2\n            int v = mid(ns)\n            print("{v}")\n        print(inside)\n',
    'values_in_flight': 'struct Pair\n    string a\n    string b\n\nenum Shape\n    Circle(string label, int r)\n    Square(string label)\n\nstring, Error function pick(List<string> xs, int i)\n    if i < 0\n        return Error("negative", 7)\n    return "got " + xs[i]\n\nstring function name(int n) : "n{n}"\n\nList<string>, Error function many(List<string> xs, int i)\n    return [name(1), name(2), pick(xs, i), name(3)]\n\nPair, Error function pair(List<string> xs, int i)\n    return Pair(name(4), pick(xs, i))\n\nShape, Error function shape(List<string> xs, int i)\n    return Shape.Circle(name(5) + pick(xs, i), 3)\n\nint function idx(List<int> ns, int i)\n    string held = name(9)\n    return ns[i] + len(held)\n\nint function key(Map<string, int> m, string k)\n    for x in ["p", "q"]\n        string inLoop = x + name(1)\n        if x == "q"\n            return m[k]\n    return 0\n\nstring, Error function inMatch(Shape s, List<string> xs)\n    match s\n        case Circle(label, r)\n            string t = label + pick(xs, r)\n            return t\n        case Square(label): return label\n\nint function rem(List<string> xs)\n    string w = name(3)\n    xs.removeAt(5)\n    return 1\n\nvoid function main()\n    List<string> xs = ["a"]\n    string s, Error err = name(1) + pick(xs, 9) + name(2)\n    print("1 {s}|{err.message}")\n    string s2, Error e2 = name(1) + pick(xs, -1)\n    print("2 {e2.message} {e2.code}")\n    List<string> ys, Error e3 = many(xs, 4)\n    int n3 = ys.len()\n    print("3 {n3} {e3.message}")\n    List<string> ok, Error e4 = many(xs, 0)\n    int n4 = ok.len()\n    bool b4 = not e4\n    print("4 {n4} {b4}")\n    Pair p, Error e5 = pair(xs, 2)\n    print("5 {p.a}|{e5.message}")\n    Shape sh, Error e6 = shape(xs, 8)\n    print("6 {e6.message}")\n    int v, Error e7 = idx([1, 2], 5)\n    print("7 {v} {e7.message}")\n    Map<string, int> m = Map<string, int>()\n    m["x"] = 1\n    int k, Error e8 = key(m, "nope")\n    print("8 {k} {e8.message}")\n    string f, Error e9 = format("{@1} and {@2}", name(1), pick(xs, 3))\n    print("9 {f}|{e9.message}")\n    string g, Error e10 = inMatch(Shape.Circle("c", 6), xs)\n    print("10 {e10.message}")\n    string h, Error e11 = inMatch(Shape.Square("sq"), xs)\n    bool b11 = not e11\n    print("11 {h} {b11}")\n    int n, Error e12 = rem(xs)\n    print("12 {n} {e12.message}")\n    print(name(7) + pick(xs, -2))\n',
}


@pytest.mark.parametrize('name', sorted(ERROR_PROGRAMS))
def test_selfhost_errors_match_the_python_compiler(selfhost, name, tmp_path):
    path = tmp_path / f'{name}.fusion'
    path.write_text(ERROR_PROGRAMS[name], encoding='utf-8', newline='\n')
    assert both_compilers_agree(selfhost, path, stderr=True)


@pytest.mark.parametrize('source, message', [
    ('int function f()\n    return Error("no")\n\nvoid function main()\n    print("x")\n',
     'return Error(...) is for a function that can fail'),
    ('void function main()\n    string s, Error e = "a"\n    print(e.text)\n', "an Error has no field 'text'"),
])
def test_selfhost_error_mistakes_are_named(selfhost, source, message, tmp_path):
    path = tmp_path / 'bad.fusion'
    path.write_text(source, encoding='utf-8', newline='\n')
    built = subprocess.run([str(selfhost), str(path), '--runtime', str(ROOT / 'runtime')], capture_output=True, timeout=60)
    out = built.stdout.decode('utf-8', 'replace') + built.stderr.decode('utf-8', 'replace')
    assert built.returncode != 0 and message in out, out


# ---------------------------------------------------------------- 35.14c modules: one file a module (D.403)
# A program of three modules - an enum, a struct and functions shared; m.f, m.Type, `import m.Name` then Name alone, a
# local hiding a module's name, and an error's trace through the modules (util.pick, shapes.deep)
MODULE_PROGRAM = {
    'main.fusion': 'import util\nimport util.Level\nimport shapes\nimport shapes.Shape\n\nstring function wrap(string s) : "main " + s\n\nvoid function main() {\n    util.Box b = util.Box("b", 3)\n    print(util.wrap(b.label))\n    print(wrap("x"))\n    print(util.twice("t"))\n    string inner = "local"\n    print(inner)\n    Level l = Level.HIGH\n    util.Level l2 = util.Level.LOW\n    print("{l} {l2}")\n    Shape c = shapes.circle("c")\n    print(shapes.describe(c))\n    print(shapes.describe(Shape.Square(4)))\n    List<Shape> all = [c, shapes.Shape.Square(5)]\n    print(shapes.describe(all[1]))\n    int v, Error e = util.pick([1], -1)\n    print("{v} {e.message}")\n    int d = shapes.deep([1])\n    print("{d}")\n}\n',
    'util/util.fusion': 'public struct Box {\n    string label\n    int size\n}\n\npublic enum Level {\n    LOW\n    HIGH\n}\n\nstring function inner(string s) : "[" + s + "]"\n\npublic string function wrap(string s) : inner(s)\n\npublic int, Error function pick(List<int> ns, int i) {\n    if i < 0 {\n        return Error("negative")\n    }\n    return ns[i]\n}\n\n// a parameter with a function\'s name hides it\npublic string function twice(string wrap) : wrap + wrap\n',
    'shapes/shapes.fusion': 'import util\nimport util.Box\n\npublic enum Shape {\n    Circle(Box box, int r)\n    Square(int side)\n}\n\npublic string function describe(Shape s) {\n    match s {\n        case Circle(box, r): return util.wrap(box.label) + " r={r}"\n        case Square(side): return util.wrap("square") + " {side}"\n    }\n}\n\npublic Shape function circle(string label) : Shape.Circle(Box(label, 1), 2)\n\npublic int function deep(List<int> ns) : util.pick(ns, 9)\n',
}


def write_program(folder: Path, files: dict) -> Path:
    for rel, text in files.items():
        (folder / rel).parent.mkdir(parents=True, exist_ok=True)
        (folder / rel).write_text(text, encoding='utf-8', newline='\n')
    return folder / 'main.fusion'


def test_selfhost_modules_match_the_python_compiler(selfhost, tmp_path):
    python_main = write_program(tmp_path / 'python', MODULE_PROGRAM)
    selfhost_main = write_program(tmp_path / 'selfhost', MODULE_PROGRAM)
    built = subprocess.run([sys.executable, str(ROOT / 'main.py'), str(python_main)], capture_output=True, text=True,
                           timeout=120)
    assert built.returncode == 0, built.stdout + built.stderr
    built = subprocess.run([str(selfhost), str(selfhost_main), '--leak-check', '--runtime', str(ROOT / 'runtime')],
                           capture_output=True, timeout=120)
    assert built.returncode == 0, built.stdout.decode('utf-8', 'replace')
    expected = run_exe(built_program(python_main), stderr=True)
    assert run_exe(built_program(selfhost_main), stderr=True) == expected
    assert expected[0] == 1 and 'at shapes.deep (shapes.fusion:' in expected[2]


# 35.15d - a module a folder: two files of util, each using the other's names (a private function, a struct), a file
# that isn't .fusion left out, and a trace naming the file the function is in
SPLIT_MODULE_PROGRAM = {
    'main.fusion': 'import util\n\nvoid function main() {\n    util.Box b = util.make("b")\n    print(util.show(b))\n    int v = util.fail(2)\n    print("{v}")\n}\n',
    'util/a.fusion': 'public struct Box {\n    string label\n    int size\n}\n\npublic string function show(Box b) : bracket(b.label) + " {b.size}"\n\npublic int function fail(int n) : limited(n)\n',
    'util/b.fusion': 'string function bracket(string s) : "[" + s + "]"\n\npublic Box function make(string label) : Box(label, 7)\n\nint, Error function limited(int n) {\n    if n > 1 {\n        return Error("too big")\n    }\n    return n\n}\n',
    'util/notes.txt': 'not Fusion\n',
}


def test_selfhost_module_of_two_files(selfhost, tmp_path):
    python_main = write_program(tmp_path / 'python', SPLIT_MODULE_PROGRAM)
    selfhost_main = write_program(tmp_path / 'selfhost', SPLIT_MODULE_PROGRAM)
    built = subprocess.run([sys.executable, str(ROOT / 'main.py'), str(python_main)], capture_output=True, text=True,
                           timeout=120)
    assert built.returncode == 0, built.stdout + built.stderr
    built = subprocess.run([str(selfhost), str(selfhost_main), '--leak-check', '--runtime', str(ROOT / 'runtime')],
                           capture_output=True, timeout=120)
    assert built.returncode == 0, built.stdout.decode('utf-8', 'replace')
    expected = run_exe(built_program(python_main), stderr=True)
    assert run_exe(built_program(selfhost_main), stderr=True) == expected
    assert '[b] 7' in expected[1] and 'b.fusion:' in expected[2], expected


def test_selfhost_names_a_missing_module(selfhost, tmp_path):
    main = write_program(tmp_path, {'main.fusion': 'import nowhere\n\nvoid function main()\n    print("x")\n'})
    built = subprocess.run([str(selfhost), str(main), '--runtime', str(ROOT / 'runtime')], capture_output=True, timeout=60)
    out = built.stdout.decode('utf-8', 'replace')
    assert built.returncode != 0 and "module 'nowhere' not found" in out, out


# ---------------------------------------------------------------- 35.14d the program's and the library's built-ins
# Each called as the compiler's own source calls it - as a function, and as a method; the program's arguments, a file
# written and read back, a command run, a file that isn't there captured, and exit's code
BUILTINS_PROGRAM = 'void function main(string... args) {\n    int n = len(args)\n    print("args {n}")\n    for i in range(0, len(args)) {\n        string a = args[i]\n        print(a)\n    }\n    string s = "Hello, world"\n    print(toString(lenb("\u00e91")))\n    bytes b = toBytes(s)\n    int first = b[0]\n    int bl = len(b)\n    print("{first} {bl}")\n    string part = toString(slice(b, 7, 5))\n    print(part)\n    print(toString(charCode(\'A\')))\n    char c = fromCharCode(66)\n    print("" + c)\n    print(left(s, 5) + "|" + right(s, 5))\n    bool sw = startsWith(s, "Hell")\n    bool ew = endsWith(s, "xx")\n    print("{sw} {ew}")\n    print(toString(lastIndexOf(s, "o")))\n    print(replace(s, "o", "0"))\n    print(repeat("ab", 3))\n    print(toUpper(s))\n    print(toHex(255) + " " + toHex(255).toUpper())\n    print(toString(toInt("42") + 1))\n    print(toString(wrapMul(wrapAdd(2147483647, 1), 3)))\n    writeText("out.txt", "written\\n")\n    bytes back = readBytes("out.txt")\n    print(toString(back))\n    int code = run("exit 3")\n    print(toString(code))\n    bytes none, Error err = readBytes("no_such_file.txt")\n    print(err.message)\n    exit(4)\n}\n'


def test_selfhost_builtins_match_the_python_compiler(selfhost, tmp_path):
    path = tmp_path / 'builtins.fusion'
    path.write_text(BUILTINS_PROGRAM, encoding='utf-8', newline='\n')
    assert both_compilers_agree(selfhost, path, stderr=True, own_folder=True)


# ---------------------------------------------------------------- 35.15 listFiles - a folder's files, sorted
LIST_FILES_PROGRAM = 'void function main() {\n    writeText("fusion_lf_b.txt", "b")\n    writeText("fusion_lf_a.txt", "a")\n    List<string> names = listFiles(".")\n    for n in names {\n        if startsWith(n, "fusion_lf_") {\n            print(n)\n        }\n    }\n    List<string> none, Error err = listFiles("no_such_folder")\n    print(err.message)\n}\n'


def test_selfhost_list_files_matches_the_python_compiler(selfhost, tmp_path):
    path = tmp_path / 'listfiles.fusion'
    path.write_text(LIST_FILES_PROGRAM, encoding='utf-8', newline='\n')
    assert both_compilers_agree(selfhost, path, stderr=True, own_folder=True)


# ---------------------------------------------------------------- 35.2 the bootstrap: it compiles itself, twice
def bootstrap(compiler: Path, folder: Path) -> Path:
    """selfhost/ copied into `folder` and built there by `compiler` - the new compiler's main.exe (its C beside it)"""
    shutil.copytree(ROOT / 'selfhost', folder, ignore=shutil.ignore_patterns('*.exe', '*.c', 'prototype', 'main', 'stage2'))
    built = subprocess.run([str(compiler), str(folder / 'main.fusion'), '--runtime', str(ROOT / 'runtime')],
                           capture_output=True, timeout=300)
    assert built.returncode == 0, built.stdout.decode('utf-8', 'replace')
    return built_program(folder / 'main')


def test_selfhost_compiles_itself_twice_to_the_same_c(selfhost, tmp_path):
    """The Python-built compiler builds selfhost/ (stage 2); stage 2 builds it again (stage 3) - the C each wrote is
    the same, byte for byte: the compiler written in Fusion reproduces itself (HP.6.6, D.401)"""
    stage2 = bootstrap(selfhost, tmp_path / 'stage2')
    stage3 = bootstrap(stage2, tmp_path / 'stage3')
    assert stage3.exists()
    assert (tmp_path / 'stage2' / 'main.c').read_bytes() == (tmp_path / 'stage3' / 'main.c').read_bytes()


# ---------------------------------------------------------------- 35.16b an enum with data a C union (D.405)
# Values with strings, a List and the enum itself: made, copied, compared and freed through the tag - the selfhost
# build with its leak check, the same output as the Python compiler's
UNION_PROGRAM = 'enum Token {\n    Number(int value)\n    Name(string text, List<int> uses)\n    Pair(Token left, Token right)\n    Empty\n}\n\nstring function show(Token t) {\n    match t {\n        case Number(v): return "n{v}"\n        case Name(s, u): return format("s{@1}:{@2}", s, u.len())\n        case Pair(a, b): return "(" + show(a) + "," + show(b) + ")"\n        case Empty: return "empty"\n    }\n}\n\nvoid function main() {\n    Token a = Token.Number(4)\n    Token b = Token.Name("x", [1, 2])\n    Token p = Token.Pair(a, b)\n    Token q = p\n    q = Token.Name("y", [3])\n    print(show(p) + " " + show(q))\n    print(show(Token.Empty))\n    bool same = a == Token.Number(4)\n    bool diff = b == Token.Name("x", [1])\n    bool pairs = p == Token.Pair(Token.Number(4), Token.Name("x", [1, 2]))\n    print("{same} {diff} {pairs}")\n}\n'


def test_selfhost_enum_with_data_is_a_union(selfhost, tmp_path):
    path = tmp_path / 'union.fusion'
    path.write_text(UNION_PROGRAM, encoding='utf-8', newline='\n')
    assert both_compilers_agree(selfhost, path)
    built = subprocess.run([str(selfhost), str(path), '--runtime', str(ROOT / 'runtime')], capture_output=True,
                           timeout=120)
    assert built.returncode == 0
    c = (tmp_path / 'union.c').read_text(encoding='utf-8')
    assert 'union {' in c and 'Number__value;' in c


def test_selfhost_large_value_on_the_heap(selfhost, tmp_path):
    """A value over boxLargerThan (128 bytes) in its own struct, the enum holding its box - as the Python compiler
    (35.16c, tests/test_large_values.py)"""
    from tests.test_large_values import LARGE
    path = tmp_path / 'large.fusion'
    path.write_text(LARGE, encoding='utf-8', newline='\n')
    assert both_compilers_agree(selfhost, path)
    built = subprocess.run([str(selfhost), str(path), '--runtime', str(ROOT / 'runtime'), '--leak-check'],
                           capture_output=True, timeout=120)
    assert built.returncode == 0
    c = (tmp_path / 'large.c').read_text(encoding='utf-8')
    for value in ('Label', 'Grid', 'Pair'):
        assert f'struct fu_Shape__{value}* {value}__;' in c
    assert 'Circle__radius;' in c


def test_selfhost_node_is_small(selfhost, tmp_path):
    """The self-hosted compiler's own tree: a Node as big as its biggest case, not every case together (35.16b -
    about 1.5 KB before)"""
    probe = tmp_path / 'size.c'
    probe.write_text(f'#define main fusion_real_main\n#include "{(selfhost.parent / "main.c").as_posix()}"\n#undef main\n'
                     'int main(void) { printf("%d\\n", (int)sizeof(fu_parser__Node)); return 0; }\n', encoding='utf-8')
    exe = built_program(tmp_path / 'size')
    built = subprocess.run(['gcc', '-w', '-I', str(ROOT / 'runtime'), str(probe), '-o', str(exe), '-lm'],
                           capture_output=True, text=True, timeout=120)
    assert built.returncode == 0, built.stderr
    size = int(subprocess.run([str(exe)], capture_output=True, text=True, timeout=30).stdout)
    assert size < 128, size


# ---------------------------------------------------------------- HP.10 how deep code may go (D.413)

@pytest.mark.parametrize('kind, n', [('brackets', 255), ('calls', 255), ('blocks', 255), ('chain', 1000),
                                     ('or', 300)])
def test_selfhost_goes_as_deep_as_the_python_compiler(selfhost, kind, n, tmp_path):
    """255 levels at the default and a flat chain - its own stack 256 MB (selfhost/settings.toml), about 54 KB a level"""
    from tests.test_nesting import program
    path = tmp_path / 'deep.fusion'
    path.write_text(program(kind, n), encoding='utf-8', newline='\n')
    assert both_compilers_agree(selfhost, path)


@pytest.mark.parametrize('kind, line', [('brackets', 2), ('calls', 3), ('blocks', 259)])
def test_selfhost_stops_at_256_as_the_python_compiler(selfhost, kind, line, tmp_path):
    """The same message at the same place - counted over the tokens (parser.fusion nestingCheck), no recursion"""
    from tests.test_nesting import program
    path = tmp_path / 'deep.fusion'
    path.write_text(program(kind, 256), encoding='utf-8', newline='\n')
    built = subprocess.run([str(selfhost), str(path), '--runtime', str(ROOT / 'runtime')], capture_output=True,
                           timeout=120)
    message = (built.stdout + built.stderr).decode('utf-8', 'replace')
    assert built.returncode != 0
    assert f'deep.fusion:{line}:' in message
    assert 'nested 256 deep - [source] nestingBytes = 1 allows 255; set nestingBytes = 2 in settings.toml' in message
    python = subprocess.run([sys.executable, str(ROOT / 'main.py'), str(path)], capture_output=True, text=True,
                            timeout=120)
    import re
    where = re.compile(r'deep\.fusion:(\d+):(\d+):')
    assert where.search(python.stderr).groups() == where.search(message).groups()    # the same line and column


# ---------------------------------------------------------------- 35.1b numbers

# Each program built by both compilers and run: the same stdout, stderr and exit code (D.418) - the run-time errors
# (an overflow, dividing by 0, a key not there) included
NUMBER_PROGRAMS = {
    'long_values': 'void function main()\n    long p = 8100000000\n    int i = 5\n    long t = p * 2 + i\n'
                   '    long w = i\n    print("{p} {t} {w} {@1} {@2}", -p, p / 1000)\n',
    'long_overflow': 'void function main()\n    long l = 9223372036854775807\n    long m = l + 1\n    print("{m}")\n',
    'long_divide_by_zero': 'long function twice(long x) : x * 2\n\nvoid function main()\n    int i = 4\n'
                           '    print("{@1} {@2}", twice(i), twice(8100000000))\n    long a = 7\n    long b = 0\n'
                           '    print("{@1}", a / b)\n',
    'long_extremes': 'void function main()\n    long low = -9223372036854775808\n    int least = -2147483648\n'
                     '    print("{low} {least}")\n',
    'short_values': 'void function main()\n    short y = 2026\n    int n = y + 1\n    short low = -32768\n'
                    '    print("{y} {n} {low}")\n',
    'hex_long': 'void function main()\n    long big = 0xFFFF_FFFF_FFFF\n    print("{big}")\n',
    'casts': 'void function main()\n    long p = 8100000000\n    int b = toInt(p / 10000)\n    short s = toShort(b / 1000)\n'
             '    double d = toDouble(b)\n    print("{b} {s} {d} {@1} {@2}", toLong("-9223372036854775808"), toLong(7))\n',
    'cast_too_big': 'void function main()\n    long p = 8100000000\n    int b = toInt(p)\n    print("{b}")\n',
    'short_too_big': 'void function main()\n    int n = 40000\n    short s = toShort(n)\n    print("{s}")\n',
    'long_collections': 'void function main()\n    Map<long, string> ids\n    ids[9000000000] = "nine"\n'
                        '    List<long> sizes = [8100000000, 5, 2000000]\n    sizes.sort()\n'
                        '    print("{@1} {@2} {@3}", ids[9000000000], sizes[0], sizes[2])\n    print("{@1}", ids[5])\n',
    'long_struct': 'struct City\n    string name\n    long people = 0\n    short year\n\nvoid function main()\n'
                   '    City c = City(name = "x", people = 8100000000, year = 2026)\n    long more = c.people + 1\n'
                   '    print("{@1} {@2} {more}", c.people, c.year)\n',
    'long_compare_text': 'void function main()\n    long l = 5\n    int i = 5\n    string s = toString(l)\n'
                         '    print("{@1} {@2} {s}", l == i, l > 4)\n',
    'power': 'void function main()\n    int k = 2 ** 10\n    double r = 2.0 ** 0.5\n    long big = 3 ** 30L\n'
             '    long l = 10\n    print("{k} {r} {big} {@1} {@2} {@3}", 2 ** 3 ** 2, -2 ** 2, l ** 12)\n',
    'power_overflow': 'void function main()\n    int ten = 10\n    int never = ten ** 20\n    print("{never}")\n',
    'power_negative': 'void function main()\n    int e = -1\n    int x = 2 ** e\n    print("{x}")\n',
    'remainder_decimals': 'void function main()\n    double a = 7.5\n    float f = 7.5\n'
                          '    print("{@1} {@2} {@3}", a % 2.0, -a % 2.0, f % 2.0)\n',
    'numbers_as_conditions': 'void function main()\n    int count = 3\n    int errors = 0\n    int found = -1\n'
                             '    bool ready = true\n    if count and ready\n        print("go")\n    if not errors\n'
                             '        print("no errors")\n    if found\n        print("found")\n    else\n'
                             '        print("not found")\n    int left = 3\n    while left\n        left = left - 1\n'
                             '    long big = 5\n    double d = 0.5\n    if big and d\n        print("{left}")\n'
                             '    if count == true\n        print("count")\n',
    'named_values': 'void function main()\n    print("{@1} {@2} {@3}", Double.MAX > 1e308, Float.EPSILON > 0.0, '
                    'Double.INFINITY > Double.MAX)\n    double n = Double.NAN\n    print("{@1} {@2}", n == n, Double.MIN < 0.0)\n',
    'bytes_set': 'void function main()\n    bytes d = toBytes("kkk")\n    d[1] = 0x69\n    d[2] = toByte(106)\n'
                 '    int x = d[1]\n    print("{x} {@1}", toString(d))\n    byte b = toByte(300)\n',
    'int128_int256': 'void function main()\n    int128 m = 170141183460469231731687303715884105727\n    int256 big = 2\n'
                     '    print("{m} {@1}", big * m)\n    print("{@1}", toInt(m))\n',
}


@pytest.mark.parametrize('name', sorted(NUMBER_PROGRAMS))
def test_selfhost_numbers_as_the_python_compiler(selfhost, name, tmp_path):
    path = tmp_path / f'{name}.fusion'
    path.write_text(NUMBER_PROGRAMS[name], encoding='utf-8', newline='\n')
    assert both_compilers_agree(selfhost, path, stderr=True)


# 35.1c classes: each program built by both compilers - stdout, stderr and the exit code the same (D.418);
# a null object both ways (Rule 4b): used without a check a NullError, checked with `is null` it runs on
COUNTER = ('class Counter\n    public string name\n    int n = 3\n    constructor(string name)\n'
           '        this.name = name\n    void function bump()\n        n = n + 1\n    int function get() : n\n')
CLASS_PROGRAMS = {
    'class_methods': COUNTER + 'void function main()\n    Counter c = Counter("a")\n    c.bump()\n'
                     '    c.bump()\n    print("{c.name} {@1}", c.get())\n',
    'class_no_constructor': 'class Note\n    public string text = "hi"\n    public int size\n\n'
                            'void function main()\n    Note n = Note()\n    Note m = new Note()\n    m.text = "x"\n'
                            '    print("[{n.text}] {n.size} {m.text}")\n',
    'class_null_used': COUNTER + 'void function main()\n    Counter c\n    c.bump()\n    print("not here")\n',
    'class_null_checked': COUNTER + 'void function main()\n    Counter c\n    if c is null\n'
                          '        c = Counter("late")\n    if c is not null\n        print(c.name)\n',
    'class_null_field': COUNTER + 'void function main()\n    Counter c\n    print(c.name)\n',
    'class_holds_object': 'class Engine\n    public string kind = "V8"\nclass Car\n    public Engine engine\n'
                          '    constructor()\n        engine = Engine()\n\nvoid function main()\n    Car a = Car()\n'
                          '    Car b = byVal a\n    b.engine.kind = "V6"\n    Car c = byRef a\n    c.engine.kind = "V12"\n'
                          '    print("{a.engine.kind} {b.engine.kind} {@1} {@2}", a == c, a == b)\n',
    'class_chained_constructor': 'class P\n    public int x\n    public int y = 1\n    constructor(int x)\n'
                                 '        this.x = x\n    constructor(int x, int y)\n        this(x)\n        this.y = y\n\n'
                                 'void function main()\n    P a = P(4)\n    P b = P(5, 6)\n    print("{a.x} {a.y} {b.x} {b.y}")\n',
    'class_constructor_fails': 'class Big\n    public int v\n    constructor(int v)\n        this.v = v * 1000000000\n\n'
                               'void function main()\n    Big b = Big(7)\n    print("{b.v}")\n',
    'class_method_fails': COUNTER + 'void function main()\n    Counter c = Counter("x")\n    for i in range(0, 3)\n'
                          '        c.bump()\n    print("{@1}", c.get() / (c.get() - 6))\n',
    'class_in_a_list': COUNTER + 'void function main()\n    List<Counter> cs = []\n    cs.add(Counter("a"))\n'
                       '    cs.add(Counter("b"))\n    cs[1].bump()\n    for c in cs\n        print("{c.name} {@1}", c.get())\n',
    'class_passed_and_returned': COUNTER + 'Counter function make(string n)\n    Counter c = Counter(n)\n'
                                 '    c.bump()\n    return c\n\nvoid function twice(Counter c)\n    c.bump()\n    c.bump()\n\n'
                                 'void function main()\n    Counter c = make("m")\n    twice(c)\n    print("{@1}", make("k").get())\n'
                                 '    print("{c.name} {@1}", c.get())\n',
}


# 35.1c2 inheritance: a child laid out as its parent, methods written again chosen by the object's own class
ANIMALS = ('class Animal\n    public string name\n    protected int legs = 4\n    constructor(string name)\n        this.name = name\n'
           '    string function sound() : "..."\n    string function describe() : name + " says " + sound()\n'
           '    int function legCount() : legs\n'
           'class Dog inherits Animal\n    constructor(string name)\n        super(name)\n'
           '    override string function sound() : "woof"\n'
           'class Puppy extends Dog\n    public int age = 1\n    constructor(string name, int age)\n        super(name)\n'
           '        this.age = age\n    override string function sound() : super.sound() + "!"\n'
           'class Bird inherits Animal\n    constructor(string name)\n        super(name)\n        legs = 2\n')
CLASS_PROGRAMS.update({
    'inherit_dispatch': ANIMALS + 'void function main()\n    List<Animal> all = []\n    all.add(Animal("a"))\n'
                        '    all.add(Dog("d"))\n    all.add(Puppy("p", 3))\n    all.add(Bird("b"))\n    for x in all\n'
                        '        print("{@1} {@2} {@3}", x.describe(), x.legCount(), typeOf(x))\n',
    'inherit_held_as_parent': ANIMALS + 'void function main()\n    Animal a = Puppy("p", 2)\n    Animal c = byVal a\n'
                              '    print("{@1} {@2} {@3}", a.sound(), c.sound(), typeOf(c))\n    Puppy p = Puppy("q", 5)\n'
                              '    p.name = "r"\n    print("{p.name} {p.age} {@1}", p.describe())\n',
    'inherit_passed': ANIMALS + 'string function speak(Animal a) : a.sound()\n\nvoid function main()\n'
                      '    Dog d = Dog("x")\n    print(speak(d))\n    print(speak(Puppy("y", 1)))\n    print(typeOf(Animal("z")))\n',
    'inherit_super_fails': 'class Base\n    public int v\n    constructor(int v)\n        this.v = v * 1000000000\n'
                           'class Child inherits Base\n    constructor(int v)\n        super(v)\n\n'
                           'void function main()\n    Child c = Child(9)\n    print("{c.v}")\n',
})

# 35.1c3: printing an object, constructors chosen by type, statics, consts, properties
CLASS_PROGRAMS.update({
    'class_printed': 'class A\n    public int x\nclass B inherits A\n    public int y\n\nvoid function main()\n    A a = B()\n    A n\n    print("{a} {n}")\n    print(toString(a))\n    string s = "v: " + toString(n)\n    print(s)\n    print("{@1}", a)\n',
    'constructor_by_type': 'class Val\n    public string what\n    constructor(int x)\n        what = "int"\n    constructor(string s)\n        what = "string " + s\n    constructor(double d)\n        what = "double"\n\nvoid function main()\n    print(Val(1).what)\n    print(Val("a").what)\n    print(Val(2.5).what)\n',
    'class_statics': 'class Car\n    public string name\n    public int speed\n    public static int made\n    public const static Car BASIC = new Car("Basic")\n    public const static Car FAST = new Car("Fast") {\n        FAST.speed = 200\n    }\n    public const static Car SPECIAL\n    static {\n        SPECIAL = new Car("Special")\n        BASIC.speed = 50\n    }\n\n    constructor(string name)\n        this.name = name\n        made = made + 1\n\n    static string function summary() : format("{@1} cars made", made)\n\nvoid function main()\n    print("{Car.BASIC.name} {Car.BASIC.speed} / {Car.FAST.speed} / {Car.SPECIAL.name}")\n    print(Car.summary())\n',
    'class_consts': 'class Ship\n    public const int MAX_CREW = 100\n    public const int CREW_AND_GUESTS = MAX_CREW * 2\n    public const string KIND = "ship"\n    public static const double RATE = 1.5\n    public int crew = 5\n\n    public int function room() : MAX_CREW - crew\n\nvoid function main()\n    Ship s = Ship()\n    print("{@1} {@2} {@3} {@4}", Ship.MAX_CREW, Ship.CREW_AND_GUESTS, Ship.KIND, Ship.RATE)\n    print("{@1} {@2}", s.room(), s.MAX_CREW)\n',
    'class_properties': 'class Ship\n    public string Name { get; private set; }\n    property Speed: int { get; set; } = 10\n    property Id: int { get; }\n    private int fuel = 50\n    property Fuel: int\n        get\n            return fuel\n        set\n            if value < 0\n                fuel = 0\n            else\n                fuel = value\n    property IsReady: bool { get: fuel > 0 }\n\n    constructor(string name)\n        Name = name\n        Id = 7\n\n    void function boost()\n        Speed = Speed + 1\n        Fuel = Fuel - 10\n\nclass Inventory\n    private List<string> items = ["sword", "shield"]\n    property Items[int index]: string { get { return items[index] } set { items[index] = value } }\n\nvoid function main()\n    Ship s = Ship("Ada")\n    s.Speed = s.Speed + 5\n    s.boost()\n    print("{@1} {@2} {@3} {@4} {@5}", s.Name, s.Id, s.Speed, s.Fuel, s.IsReady)\n    s.Fuel = -3\n    print("{@1} {@2}", s.Fuel, s.IsReady)\n    Inventory bag = Inventory()\n    bag.Items[1] = "bow"\n    print(bag.Items[0] + " and " + bag.Items[1])\n    print(bag.Items[5])\n',
})
# 35.1c4: interfaces (dispatch, `is`, casts and a CastError), events, `+=` and the other compound assignments
CLASS_PROGRAMS.update({
    'interfaces_dispatch_is_cast': 'interface Shape\n    float function area()\n    string function name()\n\nclass Circle implements Shape\n    public float r\n    constructor(float r)\n        this.r = r\n    float function area() : 3.0 * r * r\n    string function name() : "circle"\n\nclass Square implements Shape\n    float side\n    constructor(float side)\n        this.side = side\n    float function area() : side * side\n    string function name() : "square"\n\nclass Big inherits Square\n    constructor(float side)\n        super(side * 10.0)\n    override string function name() : "big"\n\nstring function describe(Shape s) : format("{@1} {@2}", s.name(), s.area())\n\nvoid function main()\n    List<Shape> shapes = [Circle(1.0), Square(2.0), Big(1.0)]\n    for s in shapes\n        print("{@1} {@2} {@3}", s.name(), s.area(), typeOf(s))\n    Shape first = shapes[0]\n    Shape third = shapes[2]\n    print(describe(Square(3.0)))\n    print("{@1} {@2} {@3} {@4}", first is Circle, first is Square, third is Square, third is not Shape)\n    if first is Circle\n        Circle c = (Circle)first\n        print("radius {@1}", c.r)\n    Shape copy = byVal third\n    print(copy.name())\n    Square q = (Square)first\n    print("not reached")\n',
    'events_added_fired_removed': 'class Button\n    public string label = "OK"\n    public event (Button) : void clicked\n\n    public void function press()\n        print("[{label} pressed]")\n        clicked(this)\n\nvoid function sayHello(Button source)\n    print("hello from {source.label}")\n\nvoid function logPress(Button source)\n    print("log: {source.label} was pressed")\n\nvoid function main()\n    Button ok = Button()\n    ok.press()\n    ok.clicked += sayHello\n    ok.clicked += logPress\n    ok.clicked += func(Button b) : print("a lambda sees {b.label}")\n    ok.press()\n    ok.clicked -= sayHello\n    ok.press()\n',
    'events_and_compound_assignment': 'class Counter\n    public int hits\n    public event (Counter, int) : void changed\n\n    public void function bump(int by)\n        hits += by\n        changed(this, hits)\n\n\nvoid function once(Counter c, int n)\n    print("once {n}")\n    c.changed -= once\n\nvoid function big(Counter c, int n)\n    print("big {n}")\n    int[2] a = [1, 2]\n    if n > 20\n        print("{@1}", a[n])\n\nvoid function main()\n    Counter c = Counter()\n    c.changed += once\n    c.changed += big\n    c.changed -= sayNothing\n    c.bump(5)\n    c.bump(10)\n    int x = 7\n    x *= 3\n    x -= 1\n    x %= 6\n    string s = "a"\n    s += "bc"\n    double d = 2.0\n    d **= 3\n    d /= 4.0\n    print("{x} {s} {d}")\n    c.bump(30)\n\nvoid function sayNothing(Counter c, int n)\n    print("never")\n',
})

@pytest.mark.parametrize('name', sorted(CLASS_PROGRAMS))
def test_selfhost_classes_as_the_python_compiler(selfhost, name, tmp_path):
    path = tmp_path / f'{name}.fusion'
    path.write_text(CLASS_PROGRAMS[name], encoding='utf-8', newline='\n')
    assert both_compilers_agree(selfhost, path, stderr=True)


# 35.1d: errors - try / catch / finally / throw (35.1d1)
TRY_PROGRAMS = {
    'try_finally_on_every_way_out': 'int function pick(List<int> xs, int i)\n    try\n        return xs[i]\n    catch IndexError e\n        print("pick: {e.kind}")\n        return -1\n    finally\n        print("pick done {i}")\n\nstring function label(int n)\n    string s = "n" + toString(n)\n    try\n        if n > 2\n            return s + "!"\n        s = s + "?"\n    finally\n        print("label finally {s}")\n    return s\n\nvoid function inner(int n)\n    try\n        List<int> xs = [1]\n        print("{@1}", xs[n])\n    catch NullError e\n        print("not this one")\n    finally\n        print("inner finally {n}")\n\nvoid function main()\n    List<int> xs = [10, 20]\n    print("{@1} {@2}", pick(xs, 1), pick(xs, 7))\n    print(label(1))\n    print(label(5))\n    for i in range(0, 5)\n        try\n            if i == 1\n                continue\n            if i == 3\n                break\n            print("body {i}")\n        finally\n            print("finally {i}")\n    try\n        inner(4)\n    catch LookupError e\n        print("outer caught {e.kind}: {e}")\n    try\n        try\n            throw Error("deep", 9)\n        catch e\n            print("rethrow {e.code}")\n            throw e\n    catch e2\n        print("got {e2} {e2.code} {e2.kind}")\n    try\n        int zero = 0\n        print("{@1}", 5 / zero)\n    catch ArithmeticError e\n        string msg = "math: " + e.message\n        print(msg)\n        List<int> ys = [1]\n        print("{@1}", ys[3])\n    catch e\n        print("never")\n',
    'try_error_through_finallies': 'void function low(int n)\n    string s = "held"\n    try\n        List<int> xs = [1]\n        print("{s} {@1}", xs[n])\n    catch NullError e\n        print("no")\n    finally\n        print("low finally")\n\nvoid function mid()\n    try\n        low(3)\n    finally\n        print("mid finally")\n\nvoid function main()\n    mid()\n    print("not reached")\n',
}

# 35.1d2: error types - fields, defaults, made by position or name, returned, thrown, caught, matched, captured
TRY_PROGRAMS['error_types_made_caught_matched'] = 'struct Setting\n    string name\n    int value\n\nerror Timeout\n\nerror SettingError\n    string line\n\nerror NoNameError : SettingError\n    message = "A setting needs a name"\n    code = 3\n\nerror DeepError : NoNameError\n    int depth = 2\n    string why\n\nSetting, Error function parseSetting(string line)\n    List<string> parts = split(line, "=")\n    if parts.len() != 2\n        return SettingError("Not \'name=value\'", 1, line)\n    if parts[0] == ""\n        return NoNameError(line = line)\n    if parts[0] == "deep"\n        return DeepError(line = line, why = "too deep", code = 9)\n    int value = toInt(parts[1])\n    return Setting(parts[0], value)\n\nvoid function wait(int n)\n    if n > 2\n        throw Timeout("waited {n}")\n\nvoid function main()\n    for line in ["width=80", "depth", "=5", "size=12x", "deep=1"]\n        Setting s, err = parseSetting(line)\n        match err\n            case DeepError: print("deep ({@1}): {err} {err.why} {err.depth} \'{err.line}\' {err.kind}", err.code)\n            case NoNameError: print("skip ({@1}): {err} - \'{err.line}\'", err.code)\n            case SettingError: print("skip ({@1}): {err}: {err.line}", err.code)\n            case NumberFormatError: print("skip: {err.kind}: {err}")\n            else: print("{s.name} = {s.value}")\n    Setting n, SettingError typed = parseSetting("x")\n    print("typed: {typed} \'{typed.line}\' {typed.kind}")\n    int m, SettingError other = toInt("zz")\n    print("other: {other.kind} \'{other.line}\'")\n    try\n        wait(1)\n        wait(5)\n    catch Timeout t\n        print("{t.kind}: {t} at code {@1}", t.code)\n    try\n        print("{@1}", toInt("4x"))\n    catch FormatError e\n        print("{e.kind}: {e}")\n    Error any = DeepError(line = "k", why = "kept")\n    SettingError mid = DeepError("m", 4, "l", 7, "w")\n    print("{any} / {mid} {mid.line} {@1}", mid.code)\n    try\n        throw NoNameError(line = "last")\n    catch SettingError e\n        print("caught as parent: {e} {e.line} {e.kind}")\n    wait(3)\n'

@pytest.mark.parametrize('name', sorted(TRY_PROGRAMS))
def test_selfhost_try_as_the_python_compiler(selfhost, name, tmp_path):
    path = tmp_path / f'{name}.fusion'
    path.write_text(TRY_PROGRAMS[name], encoding='utf-8', newline='\n')
    assert both_compilers_agree(selfhost, path, stderr=True)


# ---------------------------------------------------------------- 35.1e null: `null`, `?.`, `?.null`, `??`, `case null`
# Both ways (Rule 4b): with a check the code runs on - a guard skips a call, a guarded test is false, `??` gives the
# default, `case null` takes the null; without one, the null is a NullError a catch handles. A Default is never null.
NULL_PROGRAMS = {
    'null_with_and_without_checks': 'enum Light\n    RED\n    GREEN\n\nclass Node\n    public string label\n    public Node next\n    constructor(string l)\n        this.label = l\n    string function shout()\n        return label + "!"\n\nclass Config implements Default\n    public int size = 3\n    constructor()\n        size = 7\n\nNode function nothing()\n    return null\n\nint function length(Node n)\n    if n is null\n        return 0\n    return 1 + length(n.next)\n\nstring function describe(Light l)\n    match l\n        case null: return "unset"\n        else: return "set {l}"\n\nvoid function main()\n    Node a = Node("a")\n    a.next = Node("b")\n    Node none = null\n    // with checks: the code runs on\n    print(none?.label ?? "no label")\n    print(a?.next?.label ?? "-")\n    print(a.next?.next?.label ?? "end")\n    string s = none?.shout() ?? "quiet"\n    print(s)\n    print(a?.shout() ?? "quiet")\n    none?.shout()\n    if a?.next?.label == "b"\n        print("chain ok")\n    if none?.label == "x" or a is not null\n        print("or ok")\n    int count = 0\n    while a?.label == "a" and count < 3\n        count = count + 1\n    print("{@1} rounds, {@2} nodes", count, length(a))\n    Node picked = none ?? Node("new")\n    print(picked.label)\n    Light l\n    print(describe(l))\n    print("{l} {@1} {@2}", l?.null, l == null)\n    l = Light.GREEN\n    print(describe(l))\n    match l\n        case null: print("unset")\n        case RED: print("stop")\n        case GREEN: print("go")\n    l = null\n    match l\n        case RED: print("stop")\n        case GREEN: print("go")\n        case null: print("unset")\n    Config c\n    print("{@1}", c.size)\n    c.size = 1\n    c = null\n    print("{@1}", c.size)\n    // without checks: a NullError a catch handles\n    try\n        print(none.label)\n    catch NullError e\n        print("caught: {e}")\n    try\n        Light m = null\n        match m\n            case RED: print("stop")\n            case GREEN: print("go")\n    catch NullError e\n        print("caught: {e}")\n    try\n        print(nothing().shout())\n    catch NullError e\n        print("caught: {e}")\n',
}


@pytest.mark.parametrize('name', sorted(NULL_PROGRAMS))
def test_selfhost_null_as_the_python_compiler(selfhost, name, tmp_path):
    path = tmp_path / f'{name}.fusion'
    path.write_text(NULL_PROGRAMS[name], encoding='utf-8', newline='\n')
    assert both_compilers_agree(selfhost, path, stderr=True)


NULL_HEAD = 'class Car\n    public int speed\n    Car function same()\n        return this\n\n'


@pytest.mark.parametrize('source, message', [
    (NULL_HEAD + 'void function main()\n    Car c = null\n    int s = c?.speed\n', "'?.speed' may be missing - give a default with ??"),
    (NULL_HEAD + 'void function main()\n    Car c = Car()\n    if !(c?.speed > 5)\n        print("x")\n', "'!' around a ?. test"),
    (NULL_HEAD + 'void function main()\n    Car c = Car()\n    int s = c.same()?.speed ?? 0\n', "'?.' after a call"),
    (NULL_HEAD + 'void function main()\n    int s = Car() ?? Car()\n', "'??' after a call"),
    ('void function main()\n    string s = null\n', 'a string is never null'),
    (NULL_HEAD + 'void function main()\n    Car c = Car()\n    match c\n        else: print("x")\n', 'match works on an enum'),
])
def test_selfhost_null_mistakes_are_named(selfhost, source, message, tmp_path):
    path = tmp_path / 'bad.fusion'
    path.write_text(source, encoding='utf-8', newline='\n')
    built = subprocess.run([str(selfhost), str(path), '--runtime', str(ROOT / 'runtime')], capture_output=True, timeout=60)
    out = built.stdout.decode('utf-8', 'replace') + built.stderr.decode('utf-8', 'replace')
    assert built.returncode != 0 and message in out, out


# ---------------------------------------------------------------- 35.1f the smaller syntax: `? :`, `elif`, `++`, `unchecked`,
# `fall match` (35.1f1) ...
SYNTAX_PROGRAMS = {}
SYNTAX_PROGRAMS['choice_elif_steps_unchecked_fall'] = 'enum Size\n    S\n    M\n    L\n\nclass Box\n    public string label\n    public int count\n    constructor(string l)\n        this.label = l\n\nstring function sizeName(int n) : (n > 10) ? "big " + toString(n) : (n > 5) ? "mid" : "small " + toString(n)\n\nvoid function main()\n    Box a = Box("a")\n    Box none = null\n    for n in [3, 7, 20]\n        print(sizeName(n))\n    Box pick = (a.count == 0) ? a : Box("other")\n    print(pick.label)\n    Box made = (a.count > 0) ? a : Box("new")\n    print(made.label)\n    string said = (none?.count > 0) ? "some" : "none"\n    print(said)\n    int k = 0\n    for n in [1, 2, 3, 4]\n        if n == 1\n            print("one")\n        elif n == 2\n            print("two")\n        elif n == 3 {\n            print("three")\n        } else\n            print("more")\n    a.count++\n    a.count++\n    a.count--\n    int[2] pair = [5, 6]\n    pair[1]++\n    k--\n    print("{@1} {@2} {k}", a.count, pair[1])\n    long big = 9223372036854775807\n    long seed = 7\n    unchecked\n        big = big + 1\n        seed = seed * 6364136223846793005 + 1442695040888963407\n        k = k * 2147483647\n    print("{big} {seed} {k}")\n    for s in [Size.S, Size.M, Size.L]\n        fall match s\n            case L: print("L")\n            case M\n                print("M")\n                if s == Size.M\n                    break\n            case S: print("S")\n    for n in [1, 2, 9]\n        fall match n\n            case 1: print("one")\n            case 2: print("two")\n            else: print("rest")\n'

SYNTAX_PROGRAMS['loops_checks_labels_counters'] = 'int function spin()\n    int n = 0\n    loop\n        n = n + 1\n        if n < 0\n            break\n    return n\n\nvoid function main()\n    List<string> names = ["ann", "bob", "cy"]\n    rows: for name in names\n        string upper = toUpper(name)\n        for i in 1...3\n            string tag = "{upper}{i}"\n            if i == 2 and name == "ann"\n                continue rows\n            if name == "bob"\n                break rows\n            print(tag)\n    print("after rows")\n    int k = 0\n    do\n        k++\n        string note = "k{k}"\n        if k == 2\n            continue\n        print(note)\n    while k < 4\n    found: while true\n        for x in 1...4\n            for y in 1...4\n                if x * y == 6\n                    print("6 = {x} x {y} at {@1}.{@2}.{@3}", loopCounter[0], loopCounter[1], loopCounter[2])\n                    break found\n    int total = 0\n    loop\n        total = total + 5\n    with\n        check 3\n            print("third pass: {total}")\n        check total >= 20\n            print("stops at {total} after {loopCounter}")\n    for i in 1...6\n        total = total - 1\n    with\n        check 2 total % 2 == 0\n            print("even {total} at pass {loopCounter}")\n    try\n        print("{@1}", spin())\n    catch LoopLimitError e\n        print("caught: {e}")\n    outer: for a in 1...3\n        for b in 1...3\n            int sum = a + b\n        with\n            check a + b == 5\n                print("5 = {a} + {b}")\n                exit loop outer\n'
SYNTAX_PROGRAMS['module_vars_consts_assert_let'] = 'const int LIMIT = 3\nconst string TITLE = "tally"\nint count = 0\nstring last = "none"\nList<string> log = []\n\nvoid function note(string what) {\n    count = count + 1\n    last = what\n    log.add(what)\n}\n\nint function checkedHalf(int n) {\n    assert n >= 0\n    assert n % 2 == 0, "an even number"\n    return n / 2\n}\n\nint function grow(let int start, var int step) {\n    step = step * 2\n    return start + step\n}\n\nvoid function main() {\n    note("a")\n    note("b")\n    print("{TITLE}: {count} of {LIMIT}, last {last}, log {@1}", log.len())\n    let name = "Ann"\n    var total = 0\n    total = total + LIMIT\n    let size\n    if total > 2 {\n        size = "big"\n    } else {\n        size = "small"\n    }\n    print("{name} {total} {size} {@1}", grow(1, 3))\n    print("{@1}", checkedHalf(8))\n    try {\n        int odd = checkedHalf(3)\n        print("{odd}")\n    } catch AssertionError e {\n        print("caught: {e}")\n    }\n    try {\n        int neg = checkedHalf(-2)\n        print("{neg}")\n    } catch AssertionError e {\n        print("caught: {e}")\n    }\n}\n'
SYNTAX_PROGRAMS['const_array_sizes'] = 'const int COLS = ROWS + 1\nconst int ROWS = 2\nconst int CELLS = ROWS * COLS - 1\n\nclass Board\n    public const int SIDE = 3\n    public const int AREA = SIDE * SIDE\n\n    public int function edge() : SIDE\n\nvoid function main()\n    int[CELLS] flat\n    int[ROWS][COLS] grid\n    int[Board.AREA] squares\n    grid[1][2] = 7\n    grid[0][1] = 4\n    flat[4] = 9\n    squares[8] = 1\n    int sum = 0\n    for r in 0...ROWS - 1\n        for c in 0...COLS - 1\n            sum = sum + grid[r][c]\n    Board b = Board()\n    print("{@1} {@2} {@3} {sum}", flat.length, squares.length, b.edge())\n    try\n        int i = 3\n        print("{@1}", flat[i + 2])\n    catch IndexError e\n        print("caught: {e}")\n'
SYNTAX_PROGRAMS['settings_marks_fallbacks'] = '// settings first in the file\nFusion.Settings\n{\n    errors.fallback = true      // f() ? default allowed\n    loopLimit = 5000\n}\n\nclass Guest\n    public string name = "guest"\n\nstring, Error function lookup(string key)\n    if key == ""\n        return Error("no key")\n    return "value of " + key\n\nint, Error function parsed(string text)\n    return toInt(text)?\n\nGuest, Error function guestFor(string key)\n    if key == "x"\n        return Error("no guest {key}")\n    Guest g = Guest()\n    g.name = key\n    return g\n\nstring, Error function both(string a, string b)\n    string first = lookup(a)?\n    int n = parsed(b)?\n    return "{first} / {n}"\n\nint function spin()\n    int k = 0\n    loop\n        k = k + 1\n        if k < 0\n            break\n    return k\n\nvoid function main()\n    long limit = Fusion.Settings.loopLimit\n    bool fallback = Fusion.Settings.errors.fallback\n    string mode = Fusion.Settings.build.mode\n    print("{limit} {fallback} {mode}")\n    string s, Error e1 = lookup("") ? "none"\n    print("{s} - {e1.message}")\n    string t, Error e2 = lookup("k") ? "none"\n    if e2\n        print("{t} - failed")\n    else\n        print("{t} - fine")\n    int n, Error e3 = parsed("12x") ? -1\n    print("{n} - {e3.message}")\n    Guest g, Error e4 = guestFor("x") ? Guest()\n    print("{g.name} - {e4.message}")\n    print(both("a", "7")?)\n    string r, Error e5 = both("", "7")\n    print("captured: {e5.message}")\n    try\n        print("{@1}", spin())\n    catch LoopLimitError e\n        print("caught: {e}")\n'
SYNTAX_PROGRAMS['return_err_passing_widening'] = 'struct Box\n    long size\n    double weight\n\nint, Error function inner(int n)\n    if n < 0\n        return Error("negative {n}", 7)\n    return n * 2\n\nint, Error function outer(int n)\n    int v, Error err = inner(n)\n    if err\n        return err\n    return v + 1\n\nstring, Error function passOn(int n)\n    int v, Error err = inner(n)\n    return err\n\nvoid function grow(List<int> xs)\n    xs.add(99)\n\nvoid function ownGrow(byVal List<int> xs)\n    xs.add(1)\n    print("own {@1}", xs.len())\n\nint function total(readonly List<int> xs)\n    int sum = 0\n    for x in xs\n        sum = sum + x\n    return sum\n\nvoid function shift(byRef List<int> p)\n    p.add(10)\n\nList<int> function copied(List<int> xs) : byVal xs\n\nlong function twice(long n) : n * 2\n\ndouble function half(double d) : d / 2\n\nvoid function main()\n    print("{@1}", outer(3))\n    int a, Error e = outer(-2)\n    print("{e.message} {e.code}")\n    string b, Error e2 = passOn(4)\n    print("[{b}] {@1}", e2.message)\n    List<int> xs = [1, 2]\n    grow(byVal xs)\n    ownGrow(xs)\n    grow(xs)\n    print("{@1} {@2}", xs.len(), total(readonly xs))\n    shift(byRef xs)\n    List<int> ys = byVal xs\n    ys.add(5)\n    List<int> zs = copied(xs)\n    zs.add(6)\n    zs.add(7)\n    print("{@1} {@2} {@3}", xs.len(), ys.len(), zs.len())\n    int i = 7\n    byte small = 200\n    long l = i\n    double d = i\n    Box x = Box(i, small)\n    List<double> ds = []\n    ds.add(i)\n    print("{l} {d} {@1} {@2} {@3} {@4} {@5}", twice(i), half(i), x.size, x.weight, ds[0])\n    short sh = 300\n    long big = 123456\n    float f1 = small\n    float f2 = sh\n    float f3 = big\n    double d1 = sh\n    double d2 = big\n    print("{f1} {f2} {f3} {d1} {d2}")\n    long far = 9007199254740993\n    try\n        double lost = far\n        print("{lost}")\n    catch failed\n        print("caught: {failed}")\n'
SYNTAX_PROGRAMS['generic_functions'] = 'T function first<T>(List<T> items) : items[0]\nT function last(List<T> items) : items[items.len() - 1]\nV function valueOf<K, V>(Map<K, V> m, K key) : m[key]\nT1 function second<T, T1>(List<T> a, List<T1> b) : b[0]\nT function firstOfBoth<T>(List<T> a, List<T> b) : first(a)\nvoid function show<T>(List<T> items)\n    for x in items\n        print("item {x}")\nList<T> function keep<T>(List<T> items, (T) : bool test)\n    List<T> kept = []\n    for x in items\n        if test(x)\n            kept.add(x)\n    return kept\nint function count<T>(List<T> items) : items.len()\nList<T> function both(T a, T b)\n    List<T> made = [a, b]\n    return made\n\nvoid function main()\n    List<int> numbers = [3, 1, 2]\n    List<string> names = ["Ada", "Bo"]\n    print("{@1} {@2} {@3}", first(numbers), first(names), last(names))\n    print("{@1}", first<int>(numbers))\n    Map<string, int> ages\n    ages["Ada"] = 36\n    print("{@1} {@2}", valueOf(ages, "Ada"), second(numbers, names))\n    print(firstOfBoth(names, names))\n    show(numbers)\n    List<int> big = keep(numbers, (int n) : n > 1)\n    print("{@1} {@2}", count(big), count(names))\n    List<string> pair = both("x", "y")\n    print("{@1} {@2}", pair.len(), pair[1])\n    List<double> none = []\n    try\n        print("{@1}", first(none))\n    catch failed\n        print("caught: {failed}")\n    print("{@1}", first(none))\n'
SYNTAX_PROGRAMS['struct_methods_generic_structs'] = 'Fusion.Settings\n{\n    structs.functions = true\n}\n\nstruct Account\n    string owner\n    int balance\n    void function deposit(int n)\n        balance = balance + n\n    void function twice(int n)\n        deposit(n)\n        deposit(n)\n    void function rename(string who)\n        owner = who\n    string function show() : format("{@1} has {@2}", owner, balance)\n    bool function rich() : balance > 100\n\nstruct Pair<A, B>\n    A first\n    B second\n    A function left() : first\n    void function swapIn(A x)\n        first = x\n\nstruct Box<T>\n    T item\n    T function get() : item\n    void function put(T x)\n        item = x\n\nstruct Wrap<T>\n    Box<T> inner\n    int uses\n    T function peek() : inner.get()\n\nstruct Counter<T>\n    T tag\n    int n\n    void function bump(int by)\n        n = n * by\n\nvoid function topUp(Account a)\n    a.deposit(5)\n    print(a.show())\n\nPair<string, int> function make(string s) : Pair(s, 7)\n\nT function unbox<T>(Box<T> b) : b.item\n\nvoid function main()\n    Account a = Account("Ann", 10)\n    a.deposit(20)\n    a.twice(50)\n    print(a.show())\n    a.rename("Bea")\n    if a.rich()\n        print("rich")\n    topUp(a)\n    print(a.show())\n    Pair<int, string> p = Pair(1, "one")\n    Pair<int, string> q = Pair<int, string>(2, "two")\n    q.swapIn(5)\n    print("{@1} {@2} {@3} {@4}", p.first, p.second, q.left(), p.left())\n    Pair<string, int> r = make("hi")\n    List<Pair<int, string>> all = [p, q]\n    print("{@1} {@2} {@3}", r.first, r.second, all.len())\n    var b = Box(3)\n    b.put(4)\n    var s = Box("hat")\n    Wrap<string> w = Wrap(Box("in"), 1)\n    print("{@1} {@2} {@3} {@4}", b.get(), s.get(), w.peek(), unbox(b))\n    Counter<string> c = Counter("x", 2000000000)\n    try\n        c.bump(2)\n    catch failed\n        print("caught: {failed}")\n    c.bump(2)\n'

@pytest.mark.parametrize('name', sorted(SYNTAX_PROGRAMS))
def test_selfhost_syntax_as_the_python_compiler(selfhost, name, tmp_path):
    path = tmp_path / f'{name}.fusion'
    path.write_text(SYNTAX_PROGRAMS[name], encoding='utf-8', newline='\n')
    assert both_compilers_agree(selfhost, path, stderr=True)


@pytest.mark.parametrize('source, message', [
    ('void function main()\n    int n = 3\n    int k = (n > 2) ? 1\n', "':' between the two values of '? :'"),
    ('void function main()\n    for i in 1...3\n        exit loop\n', "'exit loop' belongs in a loop's check"),
    ('void function main()\n    for i in 1...3\n        continue outer\n', "no loop labelled 'outer'"),
    ('void function main()\n    int n = 0\n    loop\n        n = n + 1\n    with\n        print("x")\n', "only check lines go in a loop's 'with' part"),
    ('const int LIMIT = 3\n\nvoid function main()\n    LIMIT = 4\n', "'LIMIT' is a const"),
    ('void function main()\n    let size\n    print("x")\n', "'size' needs a type or a value"),
    ('void function main()\n    int n = 3\n    int[n] a\n', "the array size 'n' is not a whole-number const"),
    ('int, Error function f() : 1\n\nvoid function main()\n    int v, Error e = f() ? 2\n', "is off for this project"),
    ('Fusion.Settings\n    fallback = true\n\nint, Error function f() : 1\n\nvoid function main()\n    int v = f() ? 2\n', "needs its error captured"),
    ('Fusion.Settings\n    fallback = true\n\nint, Error function f() : 1\nint function g() : 2\n\nvoid function main()\n    int v, Error e = f() ? g()\n', "not a function call"),
    ('void function main()\n    print(Fusion.Settings.nothere)\n', "Fusion.Settings.nothere: no such setting"),
    ('void function main()\n    print(Fusion.Settings.mode)\n', "'mode' is in"),
    ('Fusion.Settings {\n    nothere = 1\n}\n\nvoid function main()\n    print("x")\n', "no setting named 'nothere'"),
    ('Fusion.Settings {\n    fallback = 5\n}\n\nvoid function main()\n    print("x")\n', "can't read the value of 'fallback'"),
    ('int function pick(int i) : i\n\nvoid function main()\n    int[3] a = [1, 2, 3]\n    a[pick(1)] += 5\n', "'+=' needs a plain target"),
    ('int function pick(int i) : i\n\nvoid function main()\n    int[3] a = [1, 2, 3]\n    a[pick(1)]--\n', "'--' needs a plain target"),
    ('void function main()\n    long l = 8\n    int n = l\n', "'n' must be int, got long"),
    ('T function make<T>() : make()\n\nvoid function main()\n    int n = make()\n', "can't be worked out from the values"),
    ('int function plain(int n) : n\n\nvoid function main()\n    print("{@1}", plain<int>(3))\n', "is not generic"),
    ('struct Pair<A, B>\n    A first\n    B second\n\nvoid function main()\n    var p = Pair<int>(1, 2)\n    print("{@1}", p.first)\n', "'Pair' has 2 type parameter(s) (A, B) - 1 written"),
    ('struct Pair<A, B>\n    A first\n    B second\n\nvoid function main()\n    Pair<int> p\n    print("{@1}", p.first)\n', "'Pair' has 2 type parameter(s) (A, B) - 1 written"),
    ('struct Box<T>\n    T item\n    int n\n\nvoid function main()\n    var b = Box()\n    print("{@1}", b.n)\n', "'Box' is generic - give a value for each field (2)"),
])
def test_selfhost_syntax_mistakes_are_named(selfhost, source, message, tmp_path):
    path = tmp_path / 'bad.fusion'
    path.write_text(source, encoding='utf-8', newline='\n')
    built = subprocess.run([str(selfhost), str(path), '--runtime', str(ROOT / 'runtime')], capture_output=True, timeout=60)
    out = built.stdout.decode('utf-8', 'replace') + built.stderr.decode('utf-8', 'replace')
    assert built.returncode != 0 and message in out, out


def test_selfhost_settings_table_is_current():
    """selfhost/codegen/settingsTable.fusion is written from files/fusionSettings.xml (35.1f4)."""
    done = subprocess.run([sys.executable, str(ROOT / 'tools' / 'selfhost_settings.py'), '--check'], capture_output=True, text=True)
    assert done.returncode == 0, done.stdout + done.stderr
