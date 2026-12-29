#!/usr/bin/env python3
"""One command to verify the Fusion compiler (Task 22.6).

Replaces the commands that used to be run by hand after every change, and prints a short
summary - full output only for what failed:

    python check.py                   everything below
    python check.py --quick           unit tests only
    python check.py --status          open items from files/FEATURES.md + the next action (no build)
    python check.py --build-examples  write files/SYNTAX_REFERENCE.md programs to examples/<topic>/, build
                                      every example (.c + .exe), regenerate #list.csv and
                                      #run.bat (Task 23 - see examples/CLAUDE.md)
    python check.py --fix-ascii       non-ASCII characters -> \\uXXXX escapes, only where the
                                      meaning stays the same; the rest is listed (Task 22.8)
    python check.py --docs            the document checks only (decisions, nav, settings,
                                      builtins, ascii) - a few seconds
    python check.py --ship "message" [--claude] [--full]
                                      every check; only if all pass: commit everything (with
                                      the Claude co-author line if --claude) and push (22.9).
                                      When every changed file is a Markdown document, only the
                                      document checks run (user, 2026-11-13); --full forces
                                      every check
    python check.py --example NAME [args]
                                      build and run one example (a file or a project folder),
                                      compare with its expected output (22.10)
    python check.py --builtins        write files/Builtins.md from the compiler (28.1.4)
    python check.py --runtime         write runtime/fusion_runtime.h from the compiler (28.1.3)
    python check.py --selfhost        build the Fusion-written compiler (selfhost/), build every
                                      tier 1 program with both compilers, compare what they
                                      print (and the leak check), with timings (28.7); then it
                                      builds itself twice - stage 2's and 3's C the same (35.2)

Checks:
    tests     pytest (every end-to-end test already runs under the string leak check); on every
              core when pytest-xdist is installed (59.3), each test to the next free worker
              (--dist loadgroup); first and alone - the checks below then run side by side
    examples  tests/verify_examples.py - compile, run, compare output
    leaks     every examples/<topic>/*.fusion and every files/SYNTAX_REFERENCE.md program, built with
              -DFUSION_LEAK_CHECK and run: exit 3 = a string never freed, 4 = freed twice - each
              program in a worker process, on every core

Every check passing is remembered (tools/local/last_check.json): --ship on exactly the same files
- the same commit, every changed file the same - doesn't run them again. Each line shows its time.
    reference every ```fusion block in files/SYNTAX_REFERENCE.md compiles and runs (exit 0), and
              its copy in examples/ is up to date
    builtins  files/Builtins.md matches the compiler's built-in functions and methods
    editors   the editors' grammar (tools/editors/) matches the lexer's keywords (36.1)
    ebnf      files/fusion.ebnf names every keyword and reserved word of the lexer, and is ASCII; its page
              files/tutorial/special/fusion.ebnf.html is up to date (tools/ebnf_html.py)
    runtime   runtime/fusion_runtime.h matches the run-time the compiler writes into C files
    decisions Decisions.md in shape: feature lines AREA.NNN [STATUS] in order, decision rows
              in order and naming a feature that exists (CLAUDE.md Rule 3b, Task 49.9)
    links     every relative link in the .md documents leads to a file and heading (51.6)
    ascii     no non-ASCII characters in .py / .fusion files (CLAUDE.md Rule 2)

Exit code 0 only if everything passed.

Debug logs (Task 67.4, tools/debug_log.py - git-ignored logs/): every run writes logs/last/check.log (each check's
full output and time), and each failing check also logs/failures/<when>_<check>.log, kept until resolved:
    python check.py --failures                 the failures by kind, open and resolved
    python check.py --resolve <file> "how"     mark one resolved (fixed, or the task that will)
"""

import csv
import datetime
import os
import re
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from tools import debug_log  # noqa: E402
from tools.example_files import (EXAMPLES, DEMO_FOLDERS, example_label, example_name,  # noqa: E402
                                 example_path, example_sources)
from tools.system_names import EXE, built_program  # noqa: E402

# files/SYNTAX_REFERENCE.md: `<!-- example: <file name> | task: <task> | folder: <topic folder> -->`
# right above a block - the program is written to examples/<topic folder>/<file name>.fusion
EXAMPLE_MARKER = re.compile(
    r'<!-- example: (\S+) \| task: (\S+) \| folder: (\S+) -->\n```fusion\n(.*?)```', re.S)

# Hand-written demos without "(Task N)" in their first line
DEMO_TASKS = {'arrays_demo': '09', 'const_demo': '08'}


# The full output of a check that runs another program - written to logs/last/check.log (Task 67.4)
FULL_OUTPUT = {}


def run(cmd, **kwargs):
    # Empty input: a program that reads input (readLine, Task 18.5.4) sees its end at once
    # instead of waiting for the console. FUSION_NO_LOG: the compiler runs check.py starts write no logs of their
    # own - check.py logs their output (Task 67.4)
    env = dict(os.environ, FUSION_NO_LOG='1')
    kwargs.setdefault('cwd', ROOT)
    return subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8',
                          errors='replace', stdin=subprocess.DEVNULL, env=env, **kwargs)


def run_trail(cmd, program: str, what: str = '', **kwargs):
    """run(), and when the Dev Admin asks for the memory trail (FUSION_MEMORY_TRAIL - 35.18b2) the program's peak
    memory written to it too; check.py itself never needs the Dev Admin or psutil."""
    if not os.environ.get('FUSION_MEMORY_TRAIL'):
        return run(cmd, **kwargs)
    from tools.debugger.footprint import measured
    kwargs.setdefault('cwd', ROOT)
    return measured(cmd, program, what, env=dict(os.environ, FUSION_NO_LOG='1'), stdin=subprocess.DEVNULL, **kwargs)


# ---------------------------------------------------------------- individual checks

def parallel_args() -> list:
    """Task 59.3: the tests on every core (pytest-xdist), each test given to the next free worker - a large file
    no longer holds one worker up; the tests marked one xdist_group (the self-hosted compiler's, built once in
    place) stay together. Without xdist: one after another."""
    try:
        import xdist  # noqa: F401
    except ImportError:
        return []
    return ['-n', 'auto', '--dist', 'loadgroup']


def check_tests():
    result = run([sys.executable, '-m', 'pytest', 'tests/', '-q', '-p', 'no:cacheprovider', *parallel_args()])
    FULL_OUTPUT['tests'] = result.stdout + result.stderr
    summary = next((line for line in reversed(result.stdout.splitlines()) if ' in ' in line), '')
    summary = summary.strip('= ').strip()
    detail = '\n'.join(line for line in result.stdout.splitlines()
                       if line.startswith(('FAILED', 'ERROR')))
    return result.returncode == 0, summary or 'no summary', detail or result.stdout[-2000:]


def check_examples():
    result = run([sys.executable, 'tests/verify_examples.py'])
    FULL_OUTPUT['examples'] = result.stdout + result.stderr
    match = re.search(r'Output Matches:\s+(\d+)/(\d+)', result.stdout)
    if not match:
        return False, 'did not run', result.stdout[-2000:] + result.stderr[-2000:]
    ok = match.group(1) == match.group(2) and result.returncode == 0
    detail = '\n'.join(line for line in result.stdout.splitlines()
                       if 'FAIL' in line or 'Mismatch' in line or 'WARN' in line)
    return ok, f'{match.group(1)}/{match.group(2)}', detail


def compile_and_run_leak_checked(source: str, source_path: str):
    """Compile Fusion source the way main.py does, but with the leak check on, and run it.
    A program with imports brings in its modules (Task 18.4.4).

    Returns (exit_code, output) - exit_code None means it didn't compile."""
    from src.semantic import SemanticAnalyzer
    from src.codegen import CCodeGenerator
    from src.config import load_project_config
    from src.modules import load_program, make_file_parser

    config = load_project_config(source_path, source=source)      # its Fusion.Settings too (58.2)
    try:
        parse = make_file_parser(config)
        ast, import_errors = load_program(source_path, parse(source, source_path), parse, config.libraries)
        if import_errors:
            return None, '\n'.join(str(e) for e in import_errors)
        analyzer = SemanticAnalyzer.for_project(config)      # every setting, as main.py
        if not analyzer.analyze(ast):
            return None, '\n'.join(str(e) for e in analyzer.get_errors())
        generator = CCodeGenerator(encoding=config.strings.encoding,
                                   max_length=config.strings.max_length,
                                   safety_mode=config.safety_mode,
                                   max_call_depth=config.max_call_depth,
                                   overflow_wrap=config.numbers.overflow_wrap)
        generator.rounding = config.numbers.rounding          # [numbers] rounding (47.8)
        generator.size_unit = config.strings.size_unit        # [strings] sizeUnit (71.1d)
        generator.max_iterations = config.max_iterations    # [safety] maxIterations (56.5)
        generator.stack_traces = config.errors.stack_traces  # [errors] stackTraces (67.1)
        generator.mark_failing = config.errors.mark_failing  # [errors] markFailing (67.3)
        generator.max_trace_lines = config.errors.max_trace_lines  # [errors] maxTraceLines (70.0)
        generator.strings_move = config.strings.assignment == 'move'  # [strings] assignment (70.2)
        c_code = generator.generate(ast)
    except Exception as e:  # report, don't crash the checker
        return None, f'{type(e).__name__}: {e}'

    with tempfile.TemporaryDirectory() as tmp:
        c_file = os.path.join(tmp, 'leak.c')
        exe = os.path.join(tmp, 'leak.exe')
        with open(c_file, 'w', encoding='utf-8') as f:
            f.write(c_code)
        build = run(['gcc', '-DFUSION_LEAK_CHECK', c_file, '-o', exe, '-lm'] + ([] if os.name == 'nt' else ['-pthread']))
        if build.returncode != 0:
            return None, build.stderr[-1500:]
        # Run in its own folder: programs side by side writing the same file name (syntax_files' fusion_example.bin,
        # checked as an example and as SYNTAX_REFERENCE #59) no longer race in one folder (found by 67.4's logs)
        program = run([exe], timeout=60, cwd=tmp)
        return program.returncode, program.stdout + program.stderr


def reference_programs():
    """Every ```fusion block - a single-file example program. A block fenced as
    ```fusion multi-file (part of a project of several files) is documentation only."""
    text = (ROOT / 'files' / 'SYNTAX_REFERENCE.md').read_text(encoding='utf-8')
    return re.findall(r'```fusion\n(.*?)```', text, re.S)


def reference_examples():
    """(file name, task, topic folder, code) for every marked files/SYNTAX_REFERENCE.md program."""
    text = (ROOT / 'files' / 'SYNTAX_REFERENCE.md').read_text(encoding='utf-8')
    return EXAMPLE_MARKER.findall(text)


def check_reference_sync():
    """Every reference program is marked, and its copy in examples/ matches."""
    examples = reference_examples()
    problems = []
    if len(examples) != len(reference_programs()):
        problems.append('a ```fusion block in files/SYNTAX_REFERENCE.md has no '
                        '<!-- example: name | task: N | folder: X --> marker above it')
    for name, _, folder, code in examples:
        path = EXAMPLES / folder / f'{name}.fusion'
        if not (EXAMPLES / folder).is_dir():
            problems.append(f'{name}: no topic folder examples/{folder}/')
        elif not path.exists() or path.read_text(encoding='utf-8') != code:
            problems.append(f'examples/{folder}/{name}.fusion is missing or out of date')
    named = {name for name, _, _, _ in examples} | set(DEMO_FOLDERS)
    for path in example_sources():
        if path.name != 'main.fusion' and path.stem not in named:
            problems.append(f'examples/{example_label(path)}.fusion: not in SYNTAX_REFERENCE '
                            'and not in DEMO_FOLDERS (tools/example_files.py)')
    if problems:
        problems.append('fix: python check.py --build-examples')
    return not problems, f'{len(examples)} in sync' if not problems else 'out of sync', \
        '\n'.join(problems)


def check_editors():
    """The editors' grammar (tools/editors/) is what build_grammar.py writes from the lexer's keywords (36.1)."""
    import importlib.util
    spec = importlib.util.spec_from_file_location('build_grammar', ROOT / 'tools' / 'editors' / 'build_grammar.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    stale = [p for p, data in module.outputs().items() if not p.exists() or p.read_bytes() != data]
    problems = [f'{p.relative_to(ROOT)} is out of date - fix: python tools/editors/build_grammar.py' for p in stale]
    return not problems, 'up to date' if not problems else 'out of date', '\n'.join(problems)


def ebnf_problems(text: str) -> list:
    """What files/fusion.ebnf is missing: every keyword and reserved word of the lexer named in it, and the
    file ASCII - so the grammar can't quietly fall behind the language again (2026-11-25)."""
    from src.lexer.keywords import KEYWORDS, RESERVED_WORDS
    problems = [f"'{w}' (a {'keyword' if w in KEYWORDS else 'reserved word'}) is not in files/fusion.ebnf"
                for w in sorted(set(KEYWORDS) | set(RESERVED_WORDS)) if not re.search(rf'(?<![\w]){re.escape(w)}(?![\w])', text)]
    problems += [f'files/fusion.ebnf line {n}: a non-ASCII character'
                 for n, line in enumerate(text.splitlines(), 1) if any(ord(c) > 127 for c in line)]
    return problems


def check_ebnf():
    """files/fusion.ebnf names every keyword and reserved word of the lexer (src/lexer/keywords.py), and its page
    files/tutorial/special/fusion.ebnf.html is what tools/ebnf_html.py writes from it."""
    problems = ebnf_problems((ROOT / 'files' / 'fusion.ebnf').read_text(encoding='utf-8'))
    import importlib.util
    spec = importlib.util.spec_from_file_location('ebnf_html', ROOT / 'tools' / 'ebnf_html.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    page = module.build_page(module.EBNF.read_text(encoding='utf-8'))
    if not module.PAGE.exists() or module.PAGE.read_text(encoding='utf-8') != page:
        problems.append('files/tutorial/special/fusion.ebnf.html is out of date - fix: python tools/ebnf_html.py')
    return not problems, 'in step' if not problems else f'{len(problems)} missing', '\n'.join(problems)


def check_builtins():
    """files/Builtins.md is what tools/builtins_doc.py makes from the compiler (28.1.4)."""
    from tools.builtins_doc import render
    text, problems = render()
    path = ROOT / 'files' / 'Builtins.md'
    if not path.exists() or path.read_text(encoding='utf-8') != text:
        problems.append('files/Builtins.md is missing or out of date - fix: python check.py --builtins')
    from tools.core_types import PAGE, page_text, render as core_types     # the same section on the site (71.7b)
    if PAGE.read_text(encoding='utf-8') != page_text(core_types()[0]):
        problems.append('files/tutorial/special/FusionTypes.html\'s Core types are out of date - fix: python check.py --builtins')
    from tools.library_doc import problems as library_problems         # the library's modules and classes (71.7c)
    problems += library_problems()
    return not problems, 'up to date' if not problems else 'out of date', '\n'.join(problems)


def write_builtins():
    from tools.builtins_doc import render
    text, problems = render()
    (ROOT / 'files' / 'Builtins.md').write_text(text, encoding='utf-8', newline='\n')
    print('wrote files/Builtins.md')
    from tools.core_types import PAGE, page_text, render as core_types     # the same section on the site (71.7b)
    PAGE.write_text(page_text(core_types()[0]), encoding='utf-8', newline='\n')
    print('wrote files/tutorial/special/FusionTypes.html (Core types)')
    from tools.library_doc import write as write_library                  # the library's modules and classes (71.7c)
    write_library()
    print('wrote files/Library.md and files/tutorial/special/Library.html')
    for problem in problems:
        print(problem)
    return 1 if problems else 0


def check_runtime():
    """runtime/fusion_runtime.h is the compiler's current run-time (28.1.3)."""
    from src.codegen.c_generator import runtime_header_text
    path = ROOT / 'runtime' / 'fusion_runtime.h'
    if path.exists() and path.read_text(encoding='utf-8') == runtime_header_text():
        return True, 'up to date', ''
    return False, 'out of date', 'runtime/fusion_runtime.h is missing or out of date - fix: python check.py --runtime'


def selfhost_report():
    """Task 28.7: the Fusion-written compiler against the Python one, program by program; then 35.2, the bootstrap."""
    import shutil
    import time
    from tests.test_runtime_header import TIER_1
    started = time.perf_counter()
    built = run_trail([sys.executable, 'main.py', 'selfhost/main.fusion'], 'Python compiler', 'selfhost/main.fusion', timeout=300)
    if built.returncode != 0:
        print('[FAIL] building selfhost/main.fusion:\n' + built.stdout + built.stderr)
        return 1
    print(f'built selfhost/main.exe in {time.perf_counter() - started:.1f} s')
    exe = built_program(ROOT / 'selfhost' / 'main')
    same = 0
    totals = [0.0, 0.0]
    print(f'{"program":36} {"python":>8} {"selfhost":>9}  result')
    for name in TIER_1:
        with tempfile.TemporaryDirectory() as tmp:
            folders = [Path(tmp) / 'python', Path(tmp) / 'selfhost']
            for folder in folders:
                folder.mkdir()
                shutil.copy(example_path(name), folder)
            times = []
            t = time.perf_counter()
            a = run_trail([sys.executable, 'main.py', str(folders[0] / f'{name}.fusion')], 'Python compiler', name, timeout=120)
            times.append(time.perf_counter() - t)
            t = time.perf_counter()
            b = run_trail([str(exe), str(folders[1] / f'{name}.fusion'), '--leak-check',
                           '--runtime', str(ROOT / 'runtime')], 'Self-hosted compiler', name, timeout=120)
            times.append(time.perf_counter() - t)
            totals = [totals[0] + times[0], totals[1] + times[1]]
            if a.returncode != 0 or b.returncode != 0:
                result = 'BUILD FAILED: ' + (b.stdout or a.stderr).strip().splitlines()[-1][:80]
            else:
                outputs = [run_trail([str(built_program(f / name)), '--headless'], f'example: {name}',
                                     f'built by {f.name}', timeout=60) for f in folders]
                ok = (outputs[0].returncode, outputs[0].stdout) == (outputs[1].returncode, outputs[1].stdout)
                same += ok
                result = 'same' if ok else f'DIFFERENT (exit {outputs[0].returncode} / {outputs[1].returncode})'
        print(f'{name:36} {times[0]:7.2f}s {times[1]:8.2f}s  {result}')
    print(f'{"total":36} {totals[0]:7.2f}s {totals[1]:8.2f}s')
    print(f'\n{same}/{len(TIER_1)} the same (output, exit code, leak check) - both times include GCC')
    # 35.2: it compiles itself, twice - stage 2's C (written by the Python-built compiler) and stage 3's (written by
    # stage 2) the same, byte for byte
    with tempfile.TemporaryDirectory() as tmp:
        compiler, stages = exe, []
        for stage in ('stage2', 'stage3'):
            folder = Path(tmp) / stage
            shutil.copytree(ROOT / 'selfhost', folder, ignore=shutil.ignore_patterns('*.exe', '*.c', 'prototype', 'main', 'stage2'))
            t = time.perf_counter()
            b = run_trail([str(compiler), str(folder / 'main.fusion'), '--runtime', str(ROOT / 'runtime')],
                          'Self-hosted compiler', f'itself ({stage})', timeout=300)
            if b.returncode != 0:
                print(f'[FAIL] {stage}: {(b.stdout or b.stderr).strip()[-300:]}')
                return 1
            print(f'built {stage} in {time.perf_counter() - t:.1f} s (with GCC)')
            compiler = built_program(folder / 'main')
            stages.append((folder / 'main.c').read_bytes())
        twice = stages[0] == stages[1]
        print(('[OK] ' if twice else '[FAIL] ') + f'stage 2 and stage 3 wrote {"the same" if twice else "different"} '
              f'C ({len(stages[0]):,} bytes)')
    return 0 if same == len(TIER_1) and twice else 1


def write_runtime():
    from src.codegen.c_generator import runtime_header_text
    path = ROOT / 'runtime' / 'fusion_runtime.h'
    path.parent.mkdir(exist_ok=True)
    path.write_text(runtime_header_text(), encoding='utf-8', newline='\n')
    print('wrote runtime/fusion_runtime.h')
    return 0


def example_task(path: Path, reference_tasks: dict) -> str:
    if path.stem in reference_tasks:
        return reference_tasks[path.stem]
    first = path.read_text(encoding='utf-8').splitlines()[:1]
    match = re.search(r'\(Task ([\w.]+)\)', first[0]) if first else None
    return match.group(1) if match else DEMO_TASKS.get(path.stem, '01-04')


def first_added(path: Path) -> str:
    """The date a file first appeared in git, or today for a new one."""
    result = run(['git', 'log', '--diff-filter=A', '--follow', '--format=%as', '--',
                  str(path.relative_to(ROOT))])
    dates = result.stdout.split()
    return dates[-1] if dates else datetime.date.today().isoformat()


def build_examples():
    """Task 23: write the reference programs to examples/<topic>/, build every example, and
    regenerate #list.csv and #run.bat (both local-only, see examples/CLAUDE.md)."""
    examples = reference_examples()
    reference_tasks = {name: task for name, task, _, _ in examples}
    for name, _, folder, code in examples:
        path = EXAMPLES / folder / f'{name}.fusion'
        old = example_path(name)
        if old.exists() and old != path:      # its folder changed: move it (and its build output)
            for suffix in ('.fusion', '.c', EXE):   # [OS] EXE: '.exe' on windows, '' elsewhere
                if old.with_suffix(suffix).exists():
                    old.with_suffix(suffix).replace(path.with_suffix(suffix))
        if not path.exists() or path.read_text(encoding='utf-8') != code:
            path.parent.mkdir(exist_ok=True)
            path.write_text(code, encoding='utf-8', newline='')
            print(f'wrote     examples/{folder}/{path.name}')

    failures = []
    sources = example_sources()
    for path in sources:
        result = run([sys.executable, 'main.py', str(path.relative_to(ROOT))])
        if result.returncode != 0:
            failures.append(f'{path.name}:\n{result.stderr[-800:]}')

    list_file = EXAMPLES / '#list.csv'
    previous = {}
    if list_file.exists():
        with open(list_file, newline='', encoding='utf-8') as f:
            previous = {row['fusion']: row for row in csv.DictReader(f)}
    with open(list_file, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['fusion', 'c', 'exe', 'task', 'added'])
        for path in sources:
            name = example_label(path)
            # a row keeps its date, also from before the topic folders (keyed by name only)
            row = previous.get(f'{name}.fusion') or previous.get(f'{example_name(path)}.fusion') or {}
            added = row.get('added') or first_added(path)
            writer.writerow([f'{name}.fusion', f'{name}.c', f'{name}.exe',
                             example_task(path, reference_tasks), added])

    lines = ['@echo off', 'rem Generated by "python check.py --build-examples" - do not edit',
             'cd /d "%~dp0"']
    for path in sources:
        exe = example_label(path).replace('/', '\\') + '.exe'
        # --headless: each program closes by itself - the script pauses once at the end;
        # < nul: a program reading input (readLine) gets none instead of stopping the script
        lines += ['echo.', 'echo.', f'echo ---- {exe} ----', 'echo.', 'echo.',
                  f'".\\{exe}" --headless < nul']
    lines += ['echo.', 'pause']
    (EXAMPLES / '#run.bat').write_text('\r\n'.join(lines) + '\r\n', encoding='ascii')

    print(f'built     {len(sources) - len(failures)}/{len(sources)} examples; '
          f'#list.csv and #run.bat updated')
    for failure in failures:
        print('\n' + failure)
    return 0 if not failures else 1


def check_leaks():
    # Reference programs are checked from files/SYNTAX_REFERENCE.md itself; their copies in
    # examples/ (syntax_*) would only repeat them
    programs = [(example_name(p), p.read_text(encoding='utf-8'), str(p))
                for p in example_sources() if not p.name.startswith('syntax_')]
    # built as if in their topic folder - where they live - so its settings.toml applies
    marked = {code: folder for _, _, folder, code in reference_examples()}
    programs += [(f'SYNTAX_REFERENCE #{i}', code,
                  str(EXAMPLES / marked.get(code, '01_basics') / 'reference.fusion'))
                 for i, code in enumerate(reference_programs(), 1)]
    failures = []
    # each program on its own core: compiled in a worker process (the compiler keeps no state between programs that
    # way), GCC and the run in parallel - about 6x faster than one after another
    with ProcessPoolExecutor(max_workers=os.cpu_count()) as pool:
        results = list(pool.map(_leak_checked, [(code, path) for _, code, path in programs]))
    for (name, _, _), (exit_code, output) in zip(programs, results):
        if exit_code != 0:
            what = {None: 'did not compile', 3: 'string never freed', 4: 'string freed twice'}
            failures.append(f'{name}: {what.get(exit_code, f"exit {exit_code}")}\n'
                            f'{output.strip()[-800:]}')
    clean = len(programs) - len(failures)
    return not failures, f'{clean}/{len(programs)} clean', '\n\n'.join(failures)


def _leak_checked(job):
    """One leak-check job in a worker process: (source, path) -> (exit code, output)."""
    return compile_and_run_leak_checked(*job)


def ascii_checked_files():
    return list((ROOT / 'src').rglob('*.py')) + list((ROOT / 'tests').glob('*.py')) + \
        list((ROOT / 'tools').rglob('*.py')) + \
        list((ROOT / 'examples').rglob('*.fusion')) + list((ROOT / 'files' / 'showcase').glob('*')) + \
        list((ROOT / 'selfhost').rglob('*.fusion')) + \
        [ROOT / 'main.py', ROOT / 'check.py']


def check_ascii():
    bad = []
    for path in ascii_checked_files():
        for number, line in enumerate(path.read_text(encoding='utf-8').splitlines(), 1):
            if any(ord(ch) > 127 for ch in line):
                bad.append(f'{path.relative_to(ROOT)}:{number}')
    return not bad, 'ok' if not bad else f'{len(bad)} line(s)', '\n'.join(bad[:20])


FEATURE_LINE = re.compile(r'^([A-Z]{3})\.(\d{3}) \[(BUILT|PARTIAL|PLANNED|DESIGN|POSTPONED|REJECTED)\] \S')
AREA_HEADING = re.compile(r'^#### ([A-Z]{3}) - ')


def decision_problems(text: str) -> list:
    """Task 49.9: Decisions.md stays in shape (CLAUDE.md Rule 3b) - every feature line is
    `AREA.NNN [STATUS] text` under its own area heading, numbered 1, 2, 3 ... in order; every
    decision row D.NNN is numbered in order and names a feature (or an area) that exists; a
    C.NNN row is a clash."""
    problems = []
    area, numbers, features, areas = None, {}, set(), set()
    for number, line in enumerate(text.splitlines(), 1):
        heading = AREA_HEADING.match(line)
        if heading:
            area = heading.group(1)
            areas.add(area)
            continue
        if not re.match(r'^[A-Z]{3}\.\d', line):
            continue
        match = FEATURE_LINE.match(line)
        if not match:
            problems.append(f'line {number}: not "AREA.NNN [BUILT|PARTIAL|PLANNED|DESIGN|POSTPONED|REJECTED] text"')
            continue
        code, n = match.group(1), int(match.group(2))
        if code != area:
            problems.append(f'line {number}: {code}.{n:03d} is under the {area} heading')
        expected = numbers.get(code, 0) + 1
        if n != expected:
            problems.append(f'line {number}: {code}.{n:03d} - expected {code}.{expected:03d} (in order, no gaps)')
        numbers[code] = n
        features.add(f'{code}.{n:03d}')
    expected = 1
    for number, line in enumerate(text.splitlines(), 1):
        row = re.match(r'^\| ([DC])\.(\d{3}) \|(.*)$', line)
        if not row:
            continue
        cells = [c.strip() for c in row.group(3).split('|')]
        if row.group(1) == 'C':
            if not cells[0].startswith('**CLASH'):
                problems.append(f'line {number}: C.{row.group(2)} is not marked CLASH')
            continue
        if int(row.group(2)) != expected:
            problems.append(f'line {number}: D.{row.group(2)} - expected D.{expected:03d} (in order, no gaps)')
        expected = int(row.group(2)) + 1
        feature = cells[2] if len(cells) > 2 else ''   # ID | Decision | Why | Feature | ...
        status = next((c for c in reversed(cells) if c), '')
        if not status.startswith(('ACTIVE', 'PROPOSED')):
            problems.append(f'line {number}: D.{row.group(2)} status "{status}" - ACTIVE or PROPOSED')
        if feature not in features and feature not in areas:
            problems.append(f'line {number}: D.{row.group(2)} names feature "{feature}", which is not in section 1')
    return problems


def check_settings_doc():
    """Task 51.5: files/spec/001-TomlSettings.md lists every built setting of files/fusionSettings.xml."""
    sys.path.insert(0, str(ROOT / 'tools'))
    from settings_doc import settings_problems
    problems = settings_problems()
    return not problems, 'files/spec/001-TomlSettings.md up to date' if not problems else 'out of date', '\n'.join(problems)


def check_subset():
    """Task 35.12a: the self-hosted compiler's own source uses nothing off list A (tools/selfhost_subset.py, D.401).
    In its own process: the parser's notations are module state, and the other checks parse side by side."""
    result = run([sys.executable, 'tools/selfhost_subset.py', '--check'])
    off = [line for line in result.stdout.splitlines() if line.startswith('[FAIL]')]
    if result.returncode == 0:
        return True, 'selfhost/ keeps to list A', ''
    return False, f'{len(off)} feature(s) off list A' if off else 'crashed', result.stdout + result.stderr


def check_nav():
    """Task 51.5: the navigation lines of the root documents and files/spec/ are current."""
    sys.path.insert(0, str(ROOT / 'tools'))
    from doc_nav import nav_problems, wanted
    problems = nav_problems()
    summary = f'{len(wanted())} files navigable' if not problems else f'{len(problems)} problem(s)'
    return not problems, summary, '\n'.join(problems)


def check_links():
    """Task 51.6: every relative link in the Markdown documents leads to a file and a heading."""
    sys.path.insert(0, str(ROOT / 'tools'))
    from doc_links import link_problems
    problems = link_problems()
    return not problems, 'every link leads somewhere' if not problems else f'{len(problems)} broken', '\n'.join(problems)


def check_site():
    """Task 65.5a: the site (files/tutorial/) holds together - links, anchors, tutorial.json's pages and examples."""
    sys.path.insert(0, str(ROOT / 'tools'))
    from site_links import site_problems
    from site_lessons import written
    problems, waiting = site_problems()
    stale = [p.name for p, text in written().items()                    # the Learn pages (65.2)
             if not p.exists() or p.read_text(encoding='utf-8') != text]
    if stale:
        problems.append(f'{len(stale)} Learn page(s) out of date ({", ".join(stale[:5])}) - fix: '
                        f'python tools/site_lessons.py')
    from site_reference import written as reference_pages            # the bar, the Reference index, the sheets (65)
    stale = [p.name for p, text in reference_pages().items() if p.read_text(encoding='utf-8') != text]
    if stale:
        problems.append(f'{len(stale)} page(s) out of step ({", ".join(stale)}) - fix: python tools/site_reference.py')
    note = f' ({len(waiting)} lesson links wait for 65.2)' if waiting else ''
    summary = ('every link leads somewhere' + note) if not problems else f'{len(problems)} broken'
    return not problems, summary, '\n'.join(problems)


def check_decisions():
    path = ROOT / 'Decisions.md'
    text = path.read_text(encoding='utf-8')
    problems = decision_problems(text)
    features = len(re.findall(r'^[A-Z]{3}\.\d{3} ', text, re.M))
    decisions = len(re.findall(r'^\| D\.\d{3} ', text, re.M))
    clashes = len(re.findall(r'^\| C\.\d{3} ', text, re.M))
    proposed = len(re.findall(r'^\| D\.\d{3} \|.*\| PROPOSED[^|]*\|$', text, re.M))
    partial = len(re.findall(r'^[A-Z]{3}\.\d{3} \[PARTIAL\]', text, re.M))
    summary = f'{features} features ({partial} partial), {decisions} decisions ({proposed} proposed), {clashes} clash(es) open'
    return not problems, summary if not problems else f'{len(problems)} problem(s)', '\n'.join(problems[:20])


def escape_non_ascii(text: str) -> str:
    return ''.join(ch if ord(ch) < 128 else
                   ('\\u%04x' % ord(ch) if ord(ch) <= 0xFFFF else '\\U%08x' % ord(ch))
                   for ch in text)


def python_meaning(text: str, path: Path):
    import ast
    return ast.dump(ast.parse(text, str(path)))


def fusion_meaning(text: str, path: Path):
    """The token list without positions - string and char literals decoded, so `\\u00e9`
    and the character itself compare equal. Comments are not tokens."""
    from src.lexer.lexer import Lexer
    from src.lexer.token import TokenType
    from src.lexer.literals import decode_char_literal
    tokens = Lexer(text, str(path)).tokenize()
    return [(t.type, decode_char_literal(t.value) if t.type == TokenType.CHAR_LIT else t.value)
            for t in tokens]


def fix_ascii():
    """Task 22.8: turn non-ASCII characters into \\uXXXX escapes in the files the ascii check
    covers - but only where that changes nothing: a .py file must parse to the same AST, a
    .fusion file must lex to the same tokens. Anything else is listed for a manual fix."""
    fixed, manual = fix_ascii_files(ascii_checked_files())
    for line in fixed + manual:
        print(line)
    if not fixed and not manual:
        print('ascii     nothing to fix')
    return 0 if not manual else 1


def fix_ascii_files(paths):
    """Returns (fixed, manual) report lines."""
    fixed, manual = [], []
    for path in paths:
        text = path.read_text(encoding='utf-8')
        if text.isascii():
            continue
        new_text = escape_non_ascii(text)
        meaning = python_meaning if path.suffix == '.py' else fusion_meaning
        try:
            same = meaning(text, path) == meaning(new_text, path)
        except Exception:  # the escaped text no longer parses / lexes
            same = False
        name = path.relative_to(ROOT) if path.is_relative_to(ROOT) else path
        if same:
            path.write_text(new_text, encoding='utf-8', newline='')
            fixed.append(f'fixed     {name}')
        else:
            lines = [n for n, line in enumerate(text.splitlines(), 1) if not line.isascii()]
            manual.append(f'by hand   {name}: line(s) {", ".join(map(str, lines[:10]))} - '
                          'escaping would change the meaning (raw string, identifier, ...)')
    return fixed, manual


# ---------------------------------------------------------------- status

def show_status():
    features = (ROOT / 'files' / 'FEATURES.md').read_text(encoding='utf-8').splitlines()
    open_items = [line.strip() for line in features if line.strip().startswith('[ ]')]
    postponed = [line for line in features if '[POSTPONED' in line]
    # Finished items live in task/featuresArchive.md (archived 2026-10-27)
    archive = ROOT / 'task' / 'featuresArchive.md'
    archived = archive.read_text(encoding='utf-8').splitlines() if archive.exists() else []
    done = [line for line in archived + features if line.strip().startswith('[DONE]')
            or (line.startswith('#### ') and line.rstrip().endswith('[DONE]'))]
    print(f'files/FEATURES.md: {len(done)} done (task/featuresArchive.md), {len(open_items)} open, '
          f'{len(postponed)} postponed')
    # The next open sub-tasks, in the order files/FEATURES.md lists them
    for line in [item for item in open_items if re.match(r'\[ \] \d+\.', item)][:8]:
        print('  ' + line)
    summary = (ROOT / 'files' / 'taskSummary2.md').read_text(encoding='utf-8').splitlines()
    for line in reversed(summary):
        if 'Next Action' in line:
            print('Next:', line.split('Next Action:**', 1)[-1].strip())
            break


# ---------------------------------------------------------------- one example

def find_example(name: str):
    """examples/<topic>/NAME.fusion, or the project examples/13_projects/NAME/main.fusion."""
    path = example_path(name)
    return path if path.exists() else None


def run_example(name: str, program_args):
    """Task 22.10: build one example, run it (headless, no input, with any arguments given
    after its name) and compare with its expected output in tests/verify_examples.py."""
    path = find_example(name)
    if path is None:
        names = ', '.join(example_name(p).replace('/main', '') for p in example_sources())
        print(f'No example called {name!r}. Examples: {names}')
        return 1
    build = run([sys.executable, 'main.py', str(path.relative_to(ROOT))])
    if build.returncode != 0:
        print(f'build     [FAIL]\n{(build.stdout + build.stderr).strip()[-2000:]}')
        debug_log.write_last('example', f'{name}: build failed\n\n{build.stdout}{build.stderr}')
        saved = debug_log.save_failure('build', f'{name} did not build', build.stdout + build.stderr, program=path)
        print(f'          {saved.relative_to(ROOT).as_posix()}')
        return 1
    start = time.time()
    program = run([str(built_program(path)), '--headless', *program_args], timeout=60)
    print(program.stdout + program.stderr, end='')
    debug_log.write_last('example', f'{name}: exit code {program.returncode}, {time.time() - start:.2f}s\n\n'
                                    f'{program.stdout}{program.stderr}')
    sys.path.insert(0, str(ROOT / 'tests'))
    from verify_examples import EXPECTED_OUTPUTS
    expected = EXPECTED_OUTPUTS.get(path.parent.name if path.name == 'main.fusion' else path.stem)
    if program.returncode != 0:
        print(f'example   [FAIL] exit code {program.returncode}')
        saved = debug_log.save_failure('example', f'{name} stopped with exit code {program.returncode}',
                                       program.stdout + program.stderr, program=path)
        print(f'          logs/last/example.log, {saved.relative_to(ROOT).as_posix()}')
        return 1
    if expected is None or program_args:
        print('example   [OK]   ran (no expected output to compare)')
        return 0
    missing = [line for line in expected.split('\n')
               if line.strip() and line not in program.stdout]
    print('example   ' + ('[OK]   output matches' if not missing else
                          '[FAIL] expected but missing:\n  ' + '\n  '.join(missing)))
    return 0 if not missing else 1


# ---------------------------------------------------------------- ship

CO_AUTHOR = 'Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>'


# Markdown files that are not only documents: their programs are built and run by the checks
CODE_MARKDOWN = {'files/SYNTAX_REFERENCE.md'}


def changed_files() -> list:
    """Every changed, added or deleted file, as git sees it (untracked files too)."""
    out = run(['git', 'status', '--porcelain', '-uall']).stdout
    paths = []
    for line in out.splitlines():
        path = line[3:].strip()
        if ' -> ' in path:                       # a rename: both names count
            paths.extend(p.strip().strip('"') for p in path.split(' -> '))
        else:
            paths.append(path.strip('"'))
    return paths


PASSED = ROOT / 'tools' / 'local' / 'last_check.json'


def tree_fingerprint() -> str:
    """The commit and every changed file's content, as one hash - the same only while nothing has changed."""
    import hashlib
    digest = hashlib.sha256(run(['git', 'rev-parse', 'HEAD']).stdout.encode())
    for path in sorted(changed_files()):
        digest.update(path.encode())
        file = ROOT / path
        if file.is_file():
            digest.update(file.read_bytes())
    return digest.hexdigest()


def remember_pass() -> None:
    """Every check passed: remember these files (tools/local/ - git ignored), so --ship needn't run them again."""
    if PASSED.parent.is_dir():
        import json
        PASSED.write_text(json.dumps({'tree': tree_fingerprint(), 'time': time.strftime('%H:%M')}), encoding='utf-8')


def passed_already() -> str:
    """The time every check last passed on exactly these files, or ''."""
    import json
    try:
        data = json.loads(PASSED.read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return ''
    return data.get('time', '?') if data.get('tree') == tree_fingerprint() else ''


def docs_only(paths: list) -> bool:
    """True when every changed file is a Markdown document - no code, test, example or
    settings file, and not files/SYNTAX_REFERENCE.md (its programs are built)."""
    return bool(paths) and all(
        p.endswith('.md') and p not in CODE_MARKDOWN and not p.startswith('examples/')
        for p in paths)


def ship(message: str, claude: bool, full: bool = False):
    """Task 22.9: every check, then - only if all pass - commit everything and push.
    Only Markdown documents changed: the document checks only (user, 2026-11-13)."""
    if not message or message.startswith('--'):
        print('usage: python check.py --ship "commit message" [--claude] [--full]')
        return 2
    docs = not full and docs_only(changed_files())
    if docs:
        print('documents only changed - the document checks (--full for every check)')
    when = passed_already()
    if when:            # every check passed at `when` on these same files - nothing changed since
        print(f'every check passed at {when} on these same files - not run again')
    elif not run_checks(quick=False, docs=docs):
        print('\nnot shipped - a check failed')
        return 1

    def git(*args):
        return run(['git', *args])

    git('add', '-A')
    if git('diff', '--cached', '--quiet').returncode == 0:
        print('\nnothing to commit')
        return 0
    full_message = message + (f'\n\n{CO_AUTHOR}' if claude else '')
    commit = git('commit', '-q', '-m', full_message)
    if commit.returncode != 0:
        print(f'\ncommit failed:\n{commit.stdout}{commit.stderr}')
        return 1
    print('\ncommitted ' + git('log', '--oneline', '-1').stdout.strip(), flush=True)
    task_progress('check.py --ship: pushing')
    push = git('push', '-q')
    if push.returncode != 0:
        print(f'push failed:\n{push.stderr.strip()}')
        task_progress('check.py --ship: push failed', state='failed')
        return 1
    print('pushed')
    task_progress('check.py --ship: committed and pushed', state='done')
    return 0


# ---------------------------------------------------------------- main

def option_value(argv, option):
    index = argv.index(option)
    return argv[index + 1] if index + 1 < len(argv) else ''


def main(argv):
    if '--status' in argv:
        show_status()
        return 0
    if '--failures' in argv:
        print(debug_log.failures_report())
        return 0
    if '--resolve' in argv:
        index = argv.index('--resolve')
        if len(argv) < index + 3:
            print('Usage: python check.py --resolve <failure log> "how it was resolved"')
            return 1
        message = debug_log.resolve(argv[index + 1], argv[index + 2])
        print(message)
        return 0 if message.startswith('[OK]') else 1
    if '--build-examples' in argv:
        return build_examples()
    if '--fix-ascii' in argv:
        return fix_ascii()
    if '--builtins' in argv:
        return write_builtins()
    if '--runtime' in argv:
        return write_runtime()
    if '--selfhost' in argv:
        return selfhost_report()
    if '--example' in argv:
        index = argv.index('--example')
        return run_example(option_value(argv, '--example'), argv[index + 2:])
    if '--ship' in argv:
        return ship(option_value(argv, '--ship'), '--claude' in argv, '--full' in argv)
    return 0 if run_checks(quick='--quick' in argv, docs='--docs' in argv) else 1


DOC_CHECKS = [('builtins', check_builtins), ('editors', check_editors), ('ebnf', check_ebnf), ('decisions', check_decisions), ('nav', check_nav), ('links', check_links), ('site', check_site),
              ('settings', check_settings_doc), ('ascii', check_ascii)]


TASK_STATUS = ROOT / 'tools' / 'local' / 'task_status.json'


def task_progress(text: str, done: int = None, total: int = None, state: str = 'running') -> None:
    """What is running, for the local status-bar extension (tools/local/, git ignored): written only when that
    folder exists. A stage starting also prints a line at once, so a watched run never looks stuck."""
    if not TASK_STATUS.parent.is_dir():
        return
    import json
    import time
    percent = round(done * 100 / total) if done is not None and total else None
    data = {'text': text, 'percent': percent, 'done': done, 'total': total, 'state': state, 'time': time.time()}
    try:
        TASK_STATUS.write_text(json.dumps(data), encoding='utf-8')
    except OSError:
        pass


def run_checks(quick: bool, docs: bool = False) -> bool:
    checks = [('tests', check_tests)]
    if docs:
        checks = list(DOC_CHECKS)
    elif not quick:
        checks += [('examples', check_examples), ('leaks', check_leaks),
                   ('reference', check_reference_sync), ('builtins', check_builtins), ('editors', check_editors),
                   ('ebnf', check_ebnf), ('runtime', check_runtime), ('subset', check_subset), ('decisions', check_decisions), ('nav', check_nav), ('links', check_links), ('site', check_site), ('settings', check_settings_doc),
                   ('ascii', check_ascii)]
    all_ok = True
    details = []
    started = datetime.datetime.now()
    log = []                                     # logs/last/check.log (Task 67.4)

    def report(name, ok, summary, detail, seconds):
        nonlocal all_ok
        all_ok &= ok
        output = FULL_OUTPUT.get(name) or detail or ''
        where = ''
        if not ok:
            first = next((line.strip() for line in (detail or '').splitlines() if line.strip()), '')
            note = f'{name} failed: {summary}' + (f' - {first[:150]}' if first else '')
            if not output.strip():
                # No silent errors: a check that fails without saying why is itself an error to look into
                output = f'[FAIL] {name} failed, but no log written - check.py\'s check_{name} gave no output'
            saved = debug_log.save_failure(name, note, output, seconds) if debug_log.enabled() else None
            where = f' - logs/last/check.log' + (f', logs/failures/{saved.name}' if saved else '')
        print(f'{name:9} {"[OK]  " if ok else "[FAIL]"} {summary} ({seconds:.0f}s){where}', flush=True)
        log.append(f'=== {name} {"[OK]" if ok else "[FAIL]"} {summary} ({seconds:.1f}s)')
        if not ok or name in FULL_OUTPUT:
            log.append(output.rstrip() if not ok else output.rstrip()[-3000:])
        log.append('')
        if not ok and detail:
            details.append(f'--- {name} ---\n{detail}')

    def timed(check):
        start = time.time()
        try:
            return (*check(), time.time() - start)
        except Exception:               # a check that crashes is a logged failure, never a silent stop (67.4)
            import traceback
            return False, 'crashed', traceback.format_exc(), time.time() - start

    # The tests first, alone - they use every core already. Then the rest side by side: the leak check spreads
    # over the cores itself, the examples build in another process, the document checks take a moment
    first, rest = checks[:1], checks[1:]
    for name, check in first:
        task_progress(f'check.py: {name} (1/{len(checks)})', 0, len(checks))
        report(name, *timed(check))
    if rest:
        # The compiler imported once here, before the checks run side by side: two threads importing it at the same
        # moment can hit Python's import deadlock (found by 67.4 - check.py crashed without a log)
        import src.semantic  # noqa: F401
        import src.codegen  # noqa: F401
        import src.modules  # noqa: F401
        task_progress(f'check.py: {", ".join(n for n, _ in rest[:3])}... ({len(rest)} at once)', 1, len(checks))
        with ThreadPoolExecutor(max_workers=len(rest)) as pool:
            futures = [(name, pool.submit(timed, check)) for name, check in rest]
            for name, future in futures:            # reported in the usual order
                report(name, *future.result())
    for block in details:
        print('\n' + block)
    if debug_log.enabled():
        took = (datetime.datetime.now() - started).total_seconds()
        head = [f'check.py {"--quick" if quick else "--docs" if docs else ""}'.strip() +
                f' - {started:%Y-%m-%d %H:%M:%S}, {took:.0f}s - {"all passed" if all_ok else "a check failed"}', '']
        debug_log.write_last('check', '\n'.join(head + log))
    task_progress(f'check.py: {"all passed" if all_ok else "a check failed"}', len(checks), len(checks),
                  'done' if all_ok else 'failed')
    if all_ok and not quick and not docs:
        remember_pass()                  # --ship on the same files needn't run them again
    return all_ok


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
