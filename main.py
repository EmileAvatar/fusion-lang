#!/usr/bin/env python3
"""Fusion compiler main entry point.

This is the main entry point for the Fusion compiler. It performs:
1. Lexical analysis (tokenization)
2. Parsing (AST construction)
3. Semantic analysis (type checking, name resolution, validation)
4. Code generation (C code)
5. Compilation (GCC)

Usage:
    python main.py <source.fusion>
    python main.py run <script.fusion> [arguments]     (Task 58.3 - build once, then run it)
"""

import sys
import os
import subprocess
import hashlib
import io
import json
from contextlib import redirect_stderr

# The compiler itself is imported only when something is built (compile_file, print_interfaces) - a script whose
# kept program is current starts without it (Task 58.4: 0.25 s -> about 0.05 s)


# What the last compile_file used - `run` keeps it with the program (Task 58.3)
LAST_BUILD = {'files': [], 'settings': None}


# How errors and warnings are shown (Task 67.2): "text" on stderr, or "json" - JSON Lines on stdout (--errors json)
ERRORS_MODE = {'mode': 'text'}


def compile_file(source_path: str, out_base: str = None, expand_only: bool = False) -> int:
    """Compile a Fusion source file.

    Args:
        source_path: Path to the Fusion source file

    Returns:
        0 on success, 1 on error

    Every error and warning goes through one Reporter (src/utils/diagnostics.py - Task 67.2): the same form,
    file:line:col: error: message, a fix: line where one is known.
    """
    from src.utils.diagnostics import Diagnostic, Reporter
    report = Reporter(ERRORS_MODE['mode'])
    from src.modules import load_program, make_file_parser
    from src.lexer import Lexer
    from src.parser.parser import Parser, ParserError
    from src.semantic import SemanticAnalyzer
    from src.codegen import CCodeGenerator
    from src.config import load_project_config, ProjectConfigError
    # Read source
    try:
        with open(source_path, 'r', encoding='utf-8') as f:
            source = f.read()
    except FileNotFoundError:
        report.show(Diagnostic('error', f"File not found: {source_path}", source_path, stage='file'))
        return 1
    except Exception as e:
        report.show(Diagnostic('error', f"Can't read the file: {e}", source_path, stage='file'))
        return 1

    # Project settings (Tasks 12.12, 31, 58.2) - a Fusion.Settings block first in the file, or settings.toml (or
    # .yaml / .json / .ini) next to the source file or in the current directory; none: every default - nothing is
    # written (D.227)
    try:
        project_config = load_project_config(source_path)
    except ProjectConfigError as e:
        report.errors([e], 'settings')
        return 1
    for message in project_config.messages:
        print(f"  [OK] Settings: {message}", file=sys.stderr)
    report.warnings(project_config.warnings, 'settings')
    if project_config.source_path:
        print(f"  [OK] Settings from {os.path.basename(project_config.source_path)}", file=sys.stderr)

    # Lexical analysis
    print(f"[1/3] Lexical analysis...", file=sys.stderr)
    lexer = Lexer(
        source,
        source_path,
        tab_width=project_config.indentation.tab_width,
        allow_mixed=project_config.indentation.allow_mixed,
        allow_unicode_identifiers=project_config.source.allow_unicode_identifiers,
    )
    try:
        tokens = lexer.tokenize()
    except Exception as e:
        if getattr(e, 'location', None) is not None:          # a LexerError raised - its own place and message
            report.errors([e], 'lexer')
            report.summary()
        else:
            report.show(Diagnostic('error', f"The lexer stopped: {e}", source_path, stage='lexer'))
        return 1

    # Lexer warnings (e.g. mixed tabs/spaces) - shown, never dropped (Task 15.7 / 19.6.4)
    report.warnings(lexer.diagnostics.warnings, 'lexer')

    if lexer.diagnostics.errors:
        report.errors(lexer.diagnostics.errors, 'lexer')
        report.summary()
        return 1

    print(f"  [OK] Generated {len(tokens)} tokens", file=sys.stderr)

    # Parsing
    print(f"[2/3] Parsing...", file=sys.stderr)
    file_parser = make_file_parser(project_config, source_path)     # the modules' files - and `import dsl` (72.3)
    from src.modules.loader import dsl_sugar_source
    from src.parser.parser import set_nesting
    set_nesting(project_config.source)                  # [source] nestingBytes / maxNesting (HP.10, D.413)
    from src.utils.deep import BASE_RECURSION, CALLS_PER_LEVEL
    sys.setrecursionlimit(BASE_RECURSION + CALLS_PER_LEVEL * min(project_config.source.nesting_limit, 10_000_000))
    parser = Parser(tokens, sugar_source=dsl_sugar_source(source_path, project_config.libraries, file_parser.lex))
    try:
        ast = parser.parse_program()
    except ParserError as e:
        report.errors([e], 'parser')
        report.summary()
        return 1
    except Exception as e:
        report.show(Diagnostic('error', f"The parser stopped: {e}", source_path, stage='parser'))
        return 1

    print(f"  [OK] Parsed {len(ast.declarations)} declarations", file=sys.stderr)

    # Modules (Task 18.4): load every imported module folder once and merge them in - every program goes
    # through it, for the main file's checks and Fusion's own full names (Fusion.Core.print - 57.5)
    had_imports = bool(ast.imports)
    ast, import_errors = load_program(source_path, ast, file_parser, project_config.libraries,
                                      project_config.library_versions)       # [libraries] versions (72.13)
    LAST_BUILD['files'] = list(getattr(ast, 'source_files', []))
    LAST_BUILD['settings'] = project_config.source_path if project_config.source_path and \
        os.path.isfile(project_config.source_path) else None
    if import_errors:
        report.errors(import_errors, 'modules')
        report.summary()
        return 1
    if had_imports:
        print(f"  [OK] Loaded the imported modules", file=sys.stderr)

    # Semantic analysis
    print(f"[3/5] Semantic analysis...", file=sys.stderr)
    analyzer = SemanticAnalyzer.for_project(project_config)
    success = analyzer.analyze(ast)

    if expand_only:                                     # --expand (72.16b, D.386): what each notation became
        from src.modules.expand import expansion_lines
        print('\n'.join(expansion_lines(ast, source_path)))
    report.errors(analyzer.get_errors(), 'semantic')
    report.warnings(analyzer.get_warnings(), 'semantic')          # warnings even on success
    if not success or analyzer.get_warnings():
        report.summary()
    if not success:
        return 1

    # [safety] mode = "strict" (Task 32.0): every warning is an error - absolute strictness
    if project_config.safety_mode == 'strict':
        count = (len(analyzer.get_warnings()) + len(lexer.diagnostics.warnings)
                 + len(project_config.warnings))
        if count:
            print(f"\n{count} warning(s) - errors in strict mode ([safety] mode = \"strict\")",
                  file=sys.stderr)
            return 1

    print(f"  [OK] Semantic analysis passed", file=sys.stderr)
    if expand_only:
        return 0

    # Code generation
    print(f"[4/5] Code generation...", file=sys.stderr)
    generator = CCodeGenerator(encoding=project_config.strings.encoding,
                               max_length=project_config.strings.max_length,
                               safety_mode=project_config.safety_mode,
                               max_call_depth=project_config.max_call_depth,
                               wait_at_exit=project_config.build.wait_at_exit,
                               stack_size=project_config.build.stack_size,
                               overflow_wrap=project_config.numbers.overflow_wrap)
    generator.rounding = project_config.numbers.rounding      # [numbers] rounding (47.8)
    generator.box_larger_than = project_config.memory.box_larger_than   # [memory] boxLargerThan (35.16c)
    generator.size_unit = project_config.strings.size_unit    # [strings] sizeUnit (71.1d)
    generator.max_iterations = project_config.max_iterations    # [safety] maxIterations (56.5)
    generator.loop_limit = project_config.loop_limit            # [safety] loopLimit (61.2)
    generator.build_mode = project_config.build.mode            # [build] mode - release: no running asserts (62.3)
    generator.stack_traces = project_config.errors.stack_traces  # [errors] stackTraces (67.1)
    generator.mark_failing = project_config.errors.mark_failing  # [errors] markFailing (67.3)
    generator.max_trace_lines = project_config.errors.max_trace_lines  # [errors] maxTraceLines (70.0)
    generator.strings_move = project_config.strings.assignment == 'move'  # [strings] assignment (70.2)
    # [project] name / version (70.3): set, the program answers --version with "name version"
    program_name = project_config.project_name or os.path.splitext(os.path.basename(source_path))[0]
    generator.program_version = (f'{program_name} {project_config.project_version}'
                                 if project_config.project_version else '')
    if generator.program_version and project_config.version_libraries:    # [project] versionLibraries (72.13, D.365)
        stated = getattr(ast, 'module_versions', None) or {}
        width = max((len(m) for m in stated), default=0)
        generator.program_version += ''.join(f'\n  {m.ljust(width)}  {v or "(no version)"}'
                                             for m, v in sorted(stated.items()))
    try:
        c_code = generator.generate(ast)
    except Exception as e:
        report.show(Diagnostic('error', f"Code generation stopped: {e} - a compiler bug, please report it",
                               source_path, stage='codegen'))
        return 1
    # Warnings only the C writer can see - which calls can fail (67.3)
    late = [Diagnostic('warning', message, getattr(where, 'filename', source_path) or source_path,
                       getattr(where, 'line', 0), getattr(where, 'column', 0), 'codegen', fix)
            for message, where, fix in getattr(generator, 'warnings', [])]
    if late:
        report.warnings(late, 'codegen')
        report.summary()
        if project_config.safety_mode == 'strict':
            print(f"\n{len(late)} warning(s) - errors in strict mode ([safety] mode = \"strict\")", file=sys.stderr)
            return 1

    # Write C code to file
    c_file = (out_base + '.c') if out_base else source_path.replace('.fusion', '.c')
    try:
        with open(c_file, 'w', encoding='utf-8') as f:
            f.write(c_code)
        print(f"  [OK] Generated C code: {c_file}", file=sys.stderr)
    except Exception as e:
        report.show(Diagnostic('error', f"Can't write the C file: {e}", c_file, stage='codegen'))
        return 1

    # Compile C code with GCC
    print(f"[5/5] Compiling C code...", file=sys.stderr)
    exe_suffix = '.exe' if sys.platform == 'win32' else ''
    exe_file = (out_base + exe_suffix) if out_base else source_path.replace('.fusion', exe_suffix)
    if project_config.project_name and not out_base:     # [project] name - the program's file (70.3)
        exe_file = os.path.join(os.path.dirname(source_path), project_config.project_name + exe_suffix)

    gcc_result = compile_c_to_executable(c_file, exe_file, report, project_config.build.stack_size)
    if gcc_result != 0:
        return 1

    print(f"\n[OK] Compilation successful!", file=sys.stderr)
    print(f"  Executable: {exe_file}", file=sys.stderr)
    print(f"  Run with: {exe_file}", file=sys.stderr)

    return 0


def stack_flags(stack_size: int, system: str = sys.platform) -> list:
    """The link flag giving the main thread its stack ([build] stackSize, 35.16a, D.405).
    [OS] the main thread's stack - windows: set when linking (`--stack`; its own is 1 MB); macos: set when linking
    (`-stack_size`, a multiple of the 16 KB page); linux / other Unix: no flag - the program sets its own limit as
    it starts (fusion_stack_start, setrlimit; the system's own is usually 8 MB)"""
    if system == 'win32':
        return [f'-Wl,--stack,{stack_size}']
    if system == 'darwin':
        page = 16 * 1024
        return [f'-Wl,-stack_size,{hex((stack_size + page - 1) // page * page)}']
    return []


GCC_TIMEOUT = 600   # seconds - a guard against a GCC that hangs, not a limit on a program's size (HP.10)


def compile_c_to_executable(c_file: str, exe_file: str, report=None, stack_size: int = 8 * 1024 * 1024) -> int:
    """Compile C file to executable using GCC.

    Args:
        c_file: Path to C source file
        exe_file: Path to output executable

    Returns:
        0 on success, 1 on error
    """
    # GCC command
    gcc_cmd = ['gcc', c_file, '-o', exe_file, '-lm'] + ([] if os.name == 'nt' else ['-pthread'])   # threads (42.52a)
    gcc_cmd += stack_flags(stack_size)      # [build] stackSize - 8 MB unless set (35.16a; [OS] in stack_flags)

    try:
        result = subprocess.run(
            gcc_cmd,
            capture_output=True,
            text=True,
            timeout=GCC_TIMEOUT       # generated code of thousands of lines takes GCC long (HP.10 - no small limit)
        )

        if result.returncode != 0:
            if 'FUSION_NEEDS_GCC14' in result.stderr:          # HP.1: a GCC without _BitInt - one clear line
                _gcc_error(report, f"Fusion needs GCC 14 or newer (C23 _BitInt, for int256 and decimal) - "
                                   f"found GCC {_gcc_version()}", c_file,
                           "install GCC 14 or newer and put it on PATH (CLAUDE.md: Setting up a new machine)")
                return 1
            if not result.stderr.strip() or 'internal compiler error' in result.stderr \
                    or 'Segmentation fault' in result.stderr:
                # GCC itself stopped with no message - on code nested very deep it runs out of its own stack (HP.10:
                # about 6,000 nested calls on Windows). [OS] GCC's stack - windows: fixed when GCC was built; linux /
                # macos / other: GCC raises its own limit at start, so it goes much further
                _gcc_error(report, "GCC stopped without a message - most likely it ran out of its own stack on code "
                                   "nested very deep (thousands of levels)", c_file,
                           "split the deepest expression into parts - a variable for an inner value")
                return 1
            # The C Fusion wrote didn't compile - a compiler bug: GCC's own messages follow
            _gcc_error(report, f"GCC could not compile the C code - a compiler bug, please report it:\n"
                               f"{result.stderr.rstrip()}", c_file)
            return 1

        print(f"  [OK] Compiled to executable: {exe_file}", file=sys.stderr)
        return 0

    except FileNotFoundError:
        _gcc_error(report, "GCC not found", c_file, "install GCC and put it on PATH (CLAUDE.md: Setting up a new machine)")
        return 1
    except subprocess.TimeoutExpired:
        _gcc_error(report, f"GCC took more than {GCC_TIMEOUT} seconds", c_file)
        return 1
    except Exception as e:
        _gcc_error(report, f"Can't run GCC: {e}", c_file)
        return 1


def _gcc_version() -> str:
    """The GCC on PATH, as `gcc -dumpfullversion` gives it ('13.3.0'); '?' when it can't say."""
    try:
        found = subprocess.run(['gcc', '-dumpfullversion'], capture_output=True, text=True, timeout=10)
        return found.stdout.strip() or '?'
    except Exception:
        return '?'


def _gcc_error(report, message: str, c_file: str, fix: str = None) -> None:
    from src.utils.diagnostics import Diagnostic, Reporter
    (report or Reporter(ERRORS_MODE['mode'])).show(Diagnostic('error', message, c_file, stage='gcc', fix=fix))


def project_main_file():
    """[project] main of the settings file in the current folder (70.3): the file's path, None when there is no
    settings file or it names no main, 'error:<message>' when the file it names isn't there."""
    from src.config.settings_files import find_in_folder, read_settings, SettingsFileError
    path = find_in_folder(os.getcwd())
    if not path:
        return None
    try:
        data = read_settings(path)
    except SettingsFileError:
        return None                       # the build that follows reports it
    project = {k.replace('_', '').lower(): v for k, v in (data.get('project') or {}).items()}
    main_file = project.get('main')
    if not isinstance(main_file, str) or not main_file.strip():
        return None
    full = os.path.join(os.path.dirname(path), main_file.strip())
    if not os.path.isfile(full):
        return f"error:{os.path.basename(path)}|project.main names '{main_file.strip()}' - no such file"
    return os.path.relpath(full)


def _no_main(text: str) -> int:
    from src.utils.diagnostics import Diagnostic, Reporter
    where, message = text.split('|', 1)
    Reporter(ERRORS_MODE['mode']).show(Diagnostic(
        'error', message, where, stage='settings',
        fix="the path of the file that holds main, from the settings file's folder"))
    return 1


def main():
    """Main entry point."""
    if len(sys.argv) < 2 or sys.argv[1].startswith('--'):
        # No file given: the settings file in this folder names it - [project] main (70.3)
        main_file = project_main_file()
        if main_file and main_file.startswith('error:'):
            return _no_main(main_file[6:])
        if main_file:
            sys.argv.insert(1, main_file)
    if len(sys.argv) < 2:
        print("Fusion Compiler v1.0", file=sys.stderr)
        print("Usage: fusion <source.fusion>", file=sys.stderr)
        print("       fusion <source.fusion> --errors json          "
              "(errors and warnings as JSON Lines on stdout - for editors and AI agents)", file=sys.stderr)
        print("       fusion <source.fusion> --interface [module]   "
              "(the public interface of the modules it imports)", file=sys.stderr)
        print("       fusion <source.fusion> --docs                 "
              "(its documentation, from its doc comments: <source>.docs.md)", file=sys.stderr)
        print("       fusion <source.fusion> --todo                 "
              "(every TODO comment, @todo and @deprecated, with file and line)", file=sys.stderr)
        print("       fusion <source.fusion> --expand               "
              "(each notation and builder block used, and the Fusion it became)", file=sys.stderr)
        print("       fusion <source.fusion> --expand --expect [file]   "
              "(the expansion compared with the file; each // expect error: checked)", file=sys.stderr)
        print("       fusion <source.fusion> --settings             "
              "(every setting in force and where it came from; --diff only those changed)", file=sys.stderr)
        return 1

    if sys.argv[1] == 'run':                               # `run tidy.fusion [arguments]` (58.3, D.221)
        if len(sys.argv) < 3:
            print("Usage: python main.py run <script.fusion> [arguments]", file=sys.stderr)
            return 1
        return run_script(sys.argv[2], sys.argv[3:])
    source_path = sys.argv[1]
    if '--errors' in sys.argv[2:]:                           # --errors json | text (Task 67.2)
        index = sys.argv.index('--errors')
        mode = sys.argv[index + 1] if index + 1 < len(sys.argv) else ''
        if mode not in ('json', 'text'):
            print("Usage: --errors json (one JSON object per error, on stdout) or --errors text", file=sys.stderr)
            return 1
        ERRORS_MODE['mode'] = mode
    if '--interface' in sys.argv[2:]:
        return print_interfaces(source_path, sys.argv[2:])
    if '--docs' in sys.argv[2:]:
        return write_docs(source_path)
    if '--todo' in sys.argv[2:]:
        return print_todo(source_path)
    if '--settings' in sys.argv[2:] or '--diff' in sys.argv[2:]:
        return print_settings(source_path, only_changed='--diff' in sys.argv[2:])
    if '--expect' in sys.argv[2:]:                           # tests for a DSL's author (72.16e, D.388)
        return expect_check(source_path, sys.argv[2:])
    # The compile on a thread with a large stack - Python's own limits never decide how deep code may go (HP.10)
    from src.utils.deep import run_deep
    if '--expand' in sys.argv[2:]:
        return run_deep(lambda: compile_file(source_path, expand_only=True))
    return run_deep(lambda: compile_file(source_path))


def expect_check(source_path: str, args: list) -> int:
    """`fusion app.fusion --expand --expect expected.txt` (72.16e, D.388): the program checked, nothing built; its
    expansion compared with the file, each `// expect error: text` line checked. Without a file - only the errors."""
    from src.config import load_project_config, ProjectConfigError
    from src.modules.expect import run_expect
    if not os.path.isfile(source_path):
        print(f"Error: Source file '{source_path}' not found", file=sys.stderr)
        return 1
    index = args.index('--expect')
    expect_path = args[index + 1] if index + 1 < len(args) and not args[index + 1].startswith('--') else None
    if expect_path and not os.path.isfile(expect_path):
        print(f"Error: the expected expansion '{expect_path}' not found - write it once with "
              f"python main.py {source_path} --expand > {expect_path}", file=sys.stderr)
        return 1
    try:
        config = load_project_config(source_path)
    except ProjectConfigError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
    return run_expect(source_path, expect_path, config)


def print_settings(source_path: str, only_changed: bool) -> int:
    """`fusion prog.fusion --settings` / `--diff` (Task 31.7, D.322): every setting in force and where it came from,
    or only those changed from their default - no build."""
    from src.config import load_project_config, ProjectConfigError
    from src.config.settings_report import settings_report
    if not os.path.isfile(source_path):
        print(f"Error: Source file '{source_path}' not found", file=sys.stderr)
        return 1
    try:
        config = load_project_config(source_path)
    except ProjectConfigError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
    print('\n'.join(settings_report(config, source_path, only_changed)))
    return 0


# ---------------------------------------------------------------- run: a script built once (Task 58.3, D.221, D.223)

def _file_hash(path: str) -> str:
    try:
        with open(path, 'rb') as f:
            return hashlib.sha256(f.read()).hexdigest()
    except OSError:
        return ''


def compiler_version() -> str:
    """The compiler's own source as one hash - each file's name, size and time (cheap; a changed time, from a sync
    say, at worst builds a script once more) - a kept script is built again when the compiler changes."""
    root = os.path.dirname(os.path.abspath(__file__))
    digest = hashlib.sha256()
    paths = [os.path.abspath(__file__)]
    for folder, _, files in sorted(os.walk(os.path.join(root, 'src'))):
        paths += [os.path.join(folder, n) for n in sorted(files) if n.endswith(('.py', '.fusion'))]
    for path in paths:
        info = os.stat(path)
        digest.update(f'{path}|{info.st_size}|{info.st_mtime_ns}'.encode())
    return digest.hexdigest()


def script_cache_folder(script: str) -> str:
    """Where a script's program is kept (D.223): the user's cache folder - %LOCALAPPDATA%\\Fusion\\cache on
    Windows, ~/.cache/fusion elsewhere (FUSION_CACHE overrides it) - one folder per script; next to the script
    (.fusion-cache) where that can't be written."""
    script = os.path.abspath(script)
    name = os.path.splitext(os.path.basename(script))[0] + '-' + hashlib.sha256(script.encode()).hexdigest()[:12]
    base = os.environ.get('FUSION_CACHE') or (
        os.path.join(os.environ.get('LOCALAPPDATA', os.path.expanduser('~')), 'Fusion', 'cache')
        if sys.platform == 'win32' else os.path.join(os.path.expanduser('~'), '.cache', 'fusion'))
    for folder in (os.path.join(base, name), os.path.join(os.path.dirname(script), '.fusion-cache', name)):
        try:
            os.makedirs(folder, exist_ok=True)
            probe = os.path.join(folder, '.write-test')
            with open(probe, 'w') as f:
                f.write('ok')
            os.remove(probe)
            return folder
        except OSError:
            continue
    raise OSError(f"can't write the cache folder for {script}, nor next to it")


# src/config/settings_files.py FORMAT_FILES, in its order - here so a cached run needn't load the settings code
# (tests/test_scripts.py keeps the two the same)
SETTINGS_FILE_NAMES = ('settings.toml', 'settings.yaml', 'settings.yml', 'settings.json', 'settings.ini')


def _settings_file_near(script: str):
    """The settings file the compiler would read for the script (find_config_file), or None."""
    for folder in (os.path.dirname(os.path.abspath(script)), os.getcwd()):
        for name in SETTINGS_FILE_NAMES:
            if os.path.isfile(os.path.join(folder, name)):
                return os.path.join(folder, name)
    return None


def _build_record(script: str) -> dict:
    """What a kept build depends on: the compiler, the script, every module file, the settings file."""
    files = [os.path.abspath(script)] + [os.path.abspath(p) for p in LAST_BUILD['files']]
    if LAST_BUILD['settings']:
        files.append(os.path.abspath(LAST_BUILD['settings']))
    return {'compiler': compiler_version(), 'files': {p: _file_hash(p) for p in files}}


def _still_current(record_path: str, script: str) -> bool:
    try:
        with open(record_path, encoding='utf-8') as f:
            record = json.load(f)
    except (OSError, ValueError):
        return False
    if record.get('compiler') != compiler_version():
        return False
    files = record.get('files', {})
    if os.path.abspath(script) not in files:
        return False
    # a settings file that has appeared since - next to the script or in this folder - is a change too
    settings = _settings_file_near(script)
    if settings and os.path.abspath(settings) not in files:
        return False
    return all(_file_hash(p) == h for p, h in files.items())


def run_script(script: str, arguments: list) -> int:
    """`python main.py run tidy.fusion [arguments]` (D.221): build the script when it (or anything it uses) has
    changed - quietly, the messages shown only when the build fails - then run it at once with the arguments and
    pass its exit code back. Nothing is written next to the script (D.223)."""
    if not os.path.isfile(script):
        print(f"Error: File not found: {script}", file=sys.stderr)
        return 1
    try:
        folder = script_cache_folder(script)
    except OSError as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
    base = os.path.join(folder, 'program')
    exe = base + ('.exe' if sys.platform == 'win32' else '')
    record_path = os.path.join(folder, 'build.json')
    if not (os.path.isfile(exe) and _still_current(record_path, script)):
        messages = io.StringIO()
        with redirect_stderr(messages):
            result = compile_file(script, out_base=base)
        if result != 0:
            sys.stderr.write(messages.getvalue())
            return result
        with open(record_path, 'w', encoding='utf-8') as f:
            json.dump(_build_record(script), f)
    return subprocess.run([exe, *arguments]).returncode


def print_todo(source_path: str) -> int:
    """`fusion prog.fusion --todo` (Task 69.3, D.284): comment levels 4 and 5 - TODO comments, @todo and
    @deprecated - with file and line."""
    from src.modules.todo import program_todo
    from src.parser.parser import ParserError
    from src.config import load_project_config, ProjectConfigError
    from src.utils.errors import LexerError
    try:
        lines = program_todo(source_path, load_project_config(source_path))
    except (OSError, ValueError, ParserError, ProjectConfigError, LexerError) as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
    print('\n'.join(lines))
    return 0


def write_docs(source_path: str) -> int:
    """`fusion prog.fusion --docs` (Task 69.2, D.281): its documentation, from its doc comments - prog.docs.md
    next to it."""
    from src.modules.docs import program_docs
    from src.parser.parser import ParserError
    from src.config import load_project_config, ProjectConfigError
    from src.utils.errors import LexerError
    try:
        text = program_docs(source_path, load_project_config(source_path))
    except (OSError, ValueError, ParserError, ProjectConfigError, LexerError) as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
    target = os.path.splitext(source_path)[0] + '.docs.md'
    with open(target, 'w', encoding='utf-8', newline='\n') as f:
        f.write(text)
    print(f"[OK] Documentation written: {target}")
    return 0


def print_interfaces(source_path: str, args: list) -> int:
    """`fusion main.fusion --interface [module]` (Task 18.4.4): print the public structs
    and functions of every module the program imports, or of one of them."""
    from src.modules import program_interfaces
    from src.parser.parser import ParserError
    from src.config import load_project_config, ProjectConfigError
    rest = [a for a in args if not a.startswith('--')]      # --interface ...
    try:
        project_config = load_project_config(source_path)
        lines, errors = program_interfaces(source_path, rest[0] if rest else None, project_config)
    except (OSError, ValueError, ParserError, ProjectConfigError) as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1
    for error in errors:
        print(f"Error: {error}", file=sys.stderr)
    if errors:
        return 1
    print('\n'.join(lines).rstrip() if lines else 'The program imports no modules')
    return 0


# ---------------------------------------------------------------- the debug log (Task 67.4)

class _Tee:
    """Writes to the console as usual and keeps each line with the time since the start - logs/last/compile.log."""

    def __init__(self, stream, lines, start, name):
        self.stream, self.lines, self.start, self.name = stream, lines, start, name
        self.partial = ''

    def write(self, text):
        import time
        self.partial += text
        while '\n' in self.partial:
            line, self.partial = self.partial.split('\n', 1)
            self.lines.append((time.time() - self.start, self.name, line))
        return self.stream.write(text)

    def flush(self):
        self.stream.flush()

    def __getattr__(self, name):
        return getattr(self.stream, name)


def logged_main() -> int:
    """main() with its output kept in logs/last/compile.log, and a failure also in logs/failures/ (Task 67.4) -
    for debugging, not production; FUSION_NO_LOG=1 (the tests, check.py) writes nothing."""
    if os.environ.get('FUSION_NO_LOG'):
        return main()
    import time
    import datetime
    start, lines = time.time(), []
    out, err = sys.stdout, sys.stderr
    sys.stdout, sys.stderr = _Tee(out, lines, start, 'out'), _Tee(err, lines, start, 'err')
    code = 1
    try:
        code = main()
    except BaseException as e:                  # a crash in the compiler itself is logged too, then raised
        import traceback
        lines.append((time.time() - start, 'err', traceback.format_exc()))
        code = e.code if isinstance(e, SystemExit) and isinstance(e.code, int) else 1
        raise
    finally:
        sys.stdout, sys.stderr = out, err
        took = time.time() - start
        try:
            from tools import debug_log
            head = (f'python main.py {" ".join(sys.argv[1:])} - {datetime.datetime.now():%Y-%m-%d %H:%M:%S}, '
                    f'{took:.2f}s - exit code {code}')
            shown = [f'{at:7.2f}s{"" if name == "out" else " [stderr]"} {line}' for at, name, line in lines]
            text = head + '\n\n' + '\n'.join(shown) + '\n'
            debug_log.write_last('compile', text)
            if code != 0:
                errors = [line.strip() for _, _, line in lines if 'error' in line.lower()]
                note = errors[0] if errors else f'exit code {code} - no error printed (find out why)'
                folder = os.path.dirname(os.path.abspath(sys.argv[-1]))
                note = note.replace(folder.replace(os.sep, '/') + '/', '').replace(folder + os.sep, '')[:200]
                program = next((a for a in sys.argv[1:] if a.endswith('.fusion')), None)
                debug_log.save_failure('compile', note, text, took, program=program)   # ignored ones: newest only
        except OSError:
            pass                                # a log that can't be written never stops the compiler
    return code


if __name__ == '__main__':
    sys.exit(logged_main())
