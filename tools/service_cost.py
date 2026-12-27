"""What a service costs (Task 42.52e): a plain int, a `service int` by lock and by atomic - one thread and four.

Each program adds 1 ten million times (the four-thread ones 2.5 million each) and prints the total; the time is the
whole run, the best of three, at GCC's default (what `python main.py` builds) and at -O2. The results go into
files/Research/Services/Prototype_cost.md by hand.

    python tools/service_cost.py
"""

import os
import subprocess
import sys
import tempfile
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.codegen.c_generator import CCodeGenerator      # noqa: E402
from src.lexer import Lexer                              # noqa: E402
from src.parser.parser import Parser                     # noqa: E402
from src.semantic import SemanticAnalyzer                # noqa: E402

TOTAL = 10_000_000

PLAIN = f'''
void function main()
    int hits = 0
    for i in range(0, {TOTAL})
        hits += 1
    print("{{hits}}")
'''

SERVICE = '''
void function bump(service int hits, int times)
    for i in range(0, times)
        hits += 1

void function main()
    service int hits = 0
    for t in range(0, {threads})
        go bump(hits, {each})
    int h = hits
    print("{{h}}")
'''


def build(source: str, atomics: bool, folder: str, name: str, optimise: bool) -> str:
    ast = Parser(Lexer(source, name + '.fusion').tokenize()).parse_program()
    analyzer = SemanticAnalyzer()
    assert analyzer.analyze(ast), analyzer.get_errors()
    generator = CCodeGenerator()
    generator.service_atomics = atomics
    c_file = os.path.join(folder, name + '.c')
    with open(c_file, 'w', encoding='utf-8') as f:
        f.write(generator.generate(ast))
    exe = os.path.join(folder, name + '.exe')
    flags = ['-O2'] if optimise else []
    command = ['gcc', c_file, '-o', exe, '-lm'] + flags + ([] if os.name == 'nt' else ['-pthread'])
    subprocess.run(command, check=True, capture_output=True)
    return exe


def best_of_three(exe: str) -> float:
    times = []
    for _ in range(3):
        start = time.perf_counter()
        out = subprocess.run([exe], capture_output=True, text=True, timeout=120).stdout.strip()
        times.append(time.perf_counter() - start)
        assert out == str(TOTAL), out
    return min(times)


def main() -> None:
    rows = [('plain int', PLAIN, True, 1)]
    for threads in (1, 4):
        source = SERVICE.format(threads=threads, each=TOTAL // threads)
        rows.append((f'service int, lock, {threads} thread{"s" if threads > 1 else ""}', source, False, threads))
        rows.append((f'service int, atomic, {threads} thread{"s" if threads > 1 else ""}', source, True, threads))
    print('| Program | default (ms) | ns per add | -O2 (ms) | ns per add |')
    print('|---|---|---|---|---|')
    with tempfile.TemporaryDirectory() as folder:
        for i, (label, source, atomics, _) in enumerate(rows):
            cells = []
            for optimise in (False, True):
                seconds = best_of_three(build(source, atomics, folder, f'p{i}{int(optimise)}', optimise))
                cells += [f'{seconds * 1000:.0f}', f'{seconds * 1e9 / TOTAL:.1f}']
            print(f'| {label} | ' + ' | '.join(cells) + ' |')


if __name__ == '__main__':
    main()
