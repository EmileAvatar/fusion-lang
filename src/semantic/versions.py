"""Versions (72.13, D.361-D.365): the built-in `interface Version { string function getVersion() }` and one Version
object per library whose version the code reads (`Tax.Version.getVersion()`), and the program's own
(`Version.getVersion()` - from `[project] version`).

The module loader reads each library's version (its module line or package.toml), checks its form and the build's
`[libraries]` pin, and renames `Tax.Version` to the internal name `Tax.Version`, recording it in
`program.version_uses` (module id -> its version, "" none). Here, before names are resolved: the program's own bare
`Version` is renamed to `Fusion.App.Version` (a program may import nothing, so the loader may never see it), then the
interface, one small class holding the text, and a module variable per Version used are added - nothing for a
program that reads no version. A version is a string, kept as written (D.363); Fusion gives no ordering on it.
"""

from dataclasses import fields, is_dataclass

from src.parser.ast_nodes import FunctionDecl, IdentifierExpr, MemberExpr, VarDeclStmt

VERSION = 'Version'
APP_VERSION = 'Fusion.App.Version'
HOLDER = 'FusionVersionText'

_SOURCE = """\
/** A library's or the program's version (72.13, D.362): "1.4.2", as written - "" when none is stated */
public interface Version
    string function getVersion()

class FusionVersionText implements Version
    private string text = ""
    constructor(string t)
        text = t
    public string function getVersion()
        return text

Version fusionVersionObject = FusionVersionText("")
"""


def _declares(program, name: str) -> bool:
    return any(getattr(d, 'name', None) == name for d in program.declarations)


def _rename_own(node, seen) -> bool:
    """`Version.getVersion()` in the program's own code -> Fusion.App.Version; True when one was found."""
    if id(node) in seen:
        return False
    seen.add(id(node))
    found = False
    if isinstance(node, list):
        for item in node:
            found |= _rename_own(item, seen)
        return found
    if not is_dataclass(node) or isinstance(node, type):
        return False
    if isinstance(node, MemberExpr) and isinstance(node.object, IdentifierExpr) and node.object.name == VERSION:
        node.object.name = APP_VERSION
        found = True
    for f in fields(node):
        if f.name in ('location', 'inferred_type', 'declaration', 'callee_declaration', 'scope'):
            continue
        found |= _rename_own(getattr(node, f.name), seen)
    return found


def _locals_named(function: FunctionDecl) -> bool:
    """A function with a parameter or a local named Version keeps its own."""
    if any(p.name == VERSION for p in function.parameters):
        return True
    stack = [function.body]
    while stack:
        node = stack.pop()
        if isinstance(node, list):
            stack.extend(node)
        elif is_dataclass(node) and not isinstance(node, type):
            if isinstance(node, VarDeclStmt) and node.name == VERSION:
                return True
            stack.extend(getattr(node, f.name) for f in fields(node) if f.name not in ('location', 'inferred_type'))
    return False


def add_versions(program, app_version: str) -> None:
    """Add the Version interface and the Version objects the program's code reads (72.13)."""
    uses = dict(getattr(program, 'version_uses', None) or {})
    if not _declares(program, VERSION):                      # a program's own Version stays its own
        seen: set = set()
        for decl in program.declarations:
            if getattr(decl, 'from_stdlib', False) or getattr(decl, 'module_id', ''):
                continue                                     # a library's own was renamed by the loader
            if isinstance(decl, FunctionDecl) and _locals_named(decl):
                continue
            if _rename_own(decl, seen):
                uses[''] = app_version or ''
    if not uses:
        return
    parsed = _parse()
    added = []
    if not _declares(program, VERSION):                      # the interface and its method
        added += [d for d in parsed if d.name == VERSION or getattr(d, 'method_of', None) == VERSION]
    if not _declares(program, HOLDER):                       # the class holding the text, its constructor, getVersion
        added += [d for d in parsed if d.name == HOLDER or getattr(d, 'method_of', None) == HOLDER]
    for module_id, version in sorted(uses.items()):
        variable = next(d for d in _parse() if isinstance(d, VarDeclStmt))
        variable.name = f'{module_id}.{VERSION}' if module_id else APP_VERSION
        variable.initializer.arguments[0].value = version
        added.append(variable)
    for decl in added:
        decl.added_by_compiler = True
        decl.from_stdlib = True
    program.declarations[0:0] = added


def _parse() -> list:
    from src.lexer.lexer import Lexer
    from src.parser.parser import Parser
    return Parser(Lexer(_SOURCE, VERSION).tokenize()).parse_program().declarations
