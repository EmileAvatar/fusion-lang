#!/usr/bin/env python3
"""
Verification script to compile and run all Fusion example programs.

This script:
1. Compiles each .fusion file in examples/ to C code
2. Compiles the C code to an executable using GCC
3. Runs each executable and captures output
4. Compares output with expected results
5. Generates a verification report

Usage:
    python verify_examples.py
"""

import datetime
import io
import locale
import os
import subprocess
import sys
import time
from pathlib import Path

# Add project root to path (tests/ -> root)
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.lexer import Lexer
from src.parser.parser import Parser
from src.semantic import SemanticAnalyzer
from src.codegen import CCodeGenerator
from src.modules import load_program_file
from tools.system_names import built_program  # noqa: E402


class Colors:
    """ANSI color codes for terminal output."""
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    RESET = '\033[0m'
    BOLD = '\033[1m'


class VerificationResult:
    """Stores the result of verifying one example."""
    def __init__(self, name: str):
        self.name = name
        self.fusion_code = ""
        self.c_code = ""
        self.compilation_success = False
        self.compilation_errors = []
        self.executable_path = ""
        self.execution_success = False
        self.stdout = ""
        self.stderr = ""
        self.exit_code = None
        self.expected_output = ""
        self.output_matches = False


def print_header(text: str):
    """Print a formatted header."""
    print(f"\n{Colors.BOLD}{Colors.BLUE}{'='*80}{Colors.RESET}")
    print(f"{Colors.BOLD}{Colors.BLUE}{text:^80}{Colors.RESET}")
    print(f"{Colors.BOLD}{Colors.BLUE}{'='*80}{Colors.RESET}\n")


def print_success(text: str):
    """Print success message."""
    print(f"{Colors.GREEN}[OK]{Colors.RESET} {text}")


def print_error(text: str):
    """Print error message."""
    print(f"{Colors.RED}[FAIL]{Colors.RESET} {text}")


def print_warning(text: str):
    """Print warning message."""
    print(f"{Colors.YELLOW}[WARN]{Colors.RESET} {text}")


def compile_fusion_to_c(fusion_file: Path) -> tuple[bool, str, list[str]]:
    """
    Compile a Fusion source file to C code.

    Args:
        fusion_file: Path to .fusion file

    Returns:
        Tuple of (success, c_code, errors)
    """
    try:
        # Read Fusion source
        with open(fusion_file, 'r', encoding='utf-8') as f:
            fusion_code = f.read()

        # Lexing and parsing - plus, for a project, every module it imports (Task 18.4.4)
        try:
            from src.config import load_project_config      # its [libraries] (Task 57.3)
            config = load_project_config(str(fusion_file))
            ast, import_errors = load_program_file(str(fusion_file), config)
        except ValueError as e:   # lexer errors
            return False, "", [str(e)]
        if import_errors:
            return False, "", import_errors

        # Semantic analysis - with the project's settings, as main.py (its [project] version - 72.13)
        analyzer = SemanticAnalyzer.for_project(config)
        success = analyzer.analyze(ast)

        if not success:
            return False, "", [str(e) for e in analyzer.get_errors()]

        # Code generation
        generator = CCodeGenerator()
        c_code = generator.generate(ast)

        return True, c_code, []

    except Exception as e:
        return False, "", [f"Unexpected error: {str(e)}"]


def compile_c_to_executable(c_code: str, output_path: Path) -> tuple[bool, str, str]:
    """
    Compile C code to executable using GCC.

    Args:
        c_code: C source code
        output_path: Path for output executable

    Returns:
        Tuple of (success, stdout, stderr)
    """
    try:
        # Write C code to temporary file
        c_file = output_path.with_suffix('.c')
        with open(c_file, 'w', encoding='utf-8') as f:     # Fusion.Currency's symbols (a program using money)
            f.write(c_code)

        # Compile with GCC. The examples live in the Dropbox folder: Dropbox (or a virus scanner) may hold the
        # last build's .exe open for a moment - "cannot open output file ... Permission denied" - so that one
        # case is tried again, up to three times (found by 67.4's logs, 2026-12-08); any other error fails at once
        for attempt in range(4):
            result = subprocess.run(
                ['gcc', '-o', str(output_path), str(c_file), '-lm'],
                capture_output=True,
                text=True,
                timeout=30
            )
            locked = 'cannot open output file' in result.stderr and 'Permission denied' in result.stderr
            if result.returncode == 0 or not locked or attempt == 3:
                break
            time.sleep(1)

        return result.returncode == 0, result.stdout, result.stderr

    except subprocess.TimeoutExpired:
        return False, "", "Compilation timeout"
    except FileNotFoundError:
        return False, "", "GCC not found - please install GCC"
    except Exception as e:
        return False, "", f"Unexpected error: {str(e)}"


def run_executable(exe_path: Path, input_data: str = "") -> tuple[int, str, str]:
    """
    Run an executable and capture output.

    Args:
        exe_path: Path to executable
        input_data: Optional stdin input

    Returns:
        Tuple of (exit_code, stdout, stderr)
    """
    try:
        if os.environ.get('FUSION_MEMORY_TRAIL'):
            # the Dev Admin's memory trail asked for (35.18b2): the program's peak memory written too
            from tools.debugger.footprint import measured
            result = measured([str(exe_path)], f'example: {Path(exe_path).stem}', 'verify_examples',
                              input=input_data, timeout=10,
                              encoding=locale.getpreferredencoding(False), errors='strict')  # as text=True
        else:
            result = subprocess.run(
                [str(exe_path)],
                input=input_data,
                capture_output=True,
                text=True,
                timeout=10
            )
        return result.returncode, result.stdout, result.stderr

    except subprocess.TimeoutExpired:
        return -1, "", "Execution timeout"
    except Exception as e:
        return -1, "", f"Execution error: {str(e)}"


def verify_example(fusion_file: Path, expected_outputs: dict) -> VerificationResult:
    """
    Verify a single example program.

    Args:
        fusion_file: Path to .fusion file
        expected_outputs: Dictionary mapping example names to expected output

    Returns:
        VerificationResult object
    """
    # A project (examples/13_projects/<name>/main.fusion, Task 18.4.4) is named after its folder
    name = fusion_file.parent.name if fusion_file.name == 'main.fusion' else fusion_file.stem
    result = VerificationResult(name)

    print(f"\n{Colors.BOLD}Verifying: {fusion_file.name}{Colors.RESET}")
    print("-" * 80)

    # Read source
    with open(fusion_file, 'r') as f:
        result.fusion_code = f.read()

    # Step 1: Compile Fusion -> C
    print("  [1/4] Compiling Fusion -> C...", end=" ")
    success, c_code, errors = compile_fusion_to_c(fusion_file)

    if not success:
        print_error("FAILED")
        result.compilation_errors = errors
        for error in errors:
            print(f"        {error}")
        return result

    result.c_code = c_code
    print_success("OK")

    # Step 2: Compile C -> Executable
    exe_path = built_program(fusion_file)
    print("  [2/4] Compiling C -> Executable...", end=" ")

    success, stdout, stderr = compile_c_to_executable(c_code, exe_path)

    if not success:
        print_error("FAILED")
        result.compilation_errors.append(stderr)
        print(f"        {stderr}")
        return result

    result.compilation_success = True
    result.executable_path = str(exe_path)
    print_success("OK")

    # Step 3: Run executable
    print("  [3/4] Running executable...", end=" ")
    exit_code, stdout, stderr = run_executable(exe_path)

    result.exit_code = exit_code
    result.stdout = stdout
    result.stderr = stderr

    if exit_code != 0:
        print_error(f"FAILED (exit code: {exit_code})")
        if stderr:
            print(f"        stderr: {stderr}")
        result.execution_success = False
        return result

    result.execution_success = True
    print_success("OK")

    # Step 4: Verify output
    print("  [4/4] Verifying output...", end=" ")

    expected = expected_outputs.get(result.name, "")
    result.expected_output = expected

    if expected:
        # Check if output contains expected strings
        result.output_matches = all(exp in stdout for exp in expected.split('\n') if exp.strip())

        if result.output_matches:
            print_success("OK")
        else:
            print_error("MISMATCH")
            print(f"        Expected: {repr(expected)}")
            print(f"        Got:      {repr(stdout)}")
    else:
        print_warning("SKIPPED (no expected output defined)")
        result.output_matches = None

    return result


def generate_report(results: list[VerificationResult], report_file: Path):
    """Generate a verification report.

    The file is only rewritten when something other than its date line changed - otherwise
    every run left a modified file in git just for a new timestamp (Task 22.6)."""
    with io.StringIO() as f:
        f.write("# Fusion Compiler Verification Report\n\n")
        # Python's own clock - the Unix `date` command isn't on every Windows PATH
        f.write(f"**Date:** {datetime.datetime.now().strftime('%a %b %d %H:%M:%S %Y')}\n")
        f.write(f"**Total Examples:** {len(results)}\n\n")

        # Summary
        compiled = sum(1 for r in results if r.compilation_success)
        executed = sum(1 for r in results if r.execution_success)
        matched = sum(1 for r in results if r.output_matches)

        f.write("## Summary\n\n")
        f.write(f"- **Compilation Success:** {compiled}/{len(results)}\n")
        f.write(f"- **Execution Success:** {executed}/{len(results)}\n")
        f.write(f"- **Output Matches:** {matched}/{len(results)}\n\n")

        # Detailed results
        f.write("## Detailed Results\n\n")

        for result in results:
            f.write(f"### {result.name}\n\n")

            if not result.compilation_success:
                f.write("**Status:** [FAIL] Compilation Failed\n\n")
                f.write("**Errors:**\n```\n")
                for error in result.compilation_errors:
                    f.write(f"{error}\n")
                f.write("```\n\n")
                continue

            if not result.execution_success:
                f.write("**Status:** [FAIL] Execution Failed\n\n")
                f.write(f"**Exit Code:** {result.exit_code}\n")
                f.write(f"**stderr:**\n```\n{result.stderr}\n```\n\n")
                continue

            if result.output_matches is False:
                f.write("**Status:** [WARN] Output Mismatch\n\n")
            elif result.output_matches is None:
                f.write("**Status:** [WARN] No Expected Output\n\n")
            else:
                f.write("**Status:** [OK] All Checks Passed\n\n")

            f.write(f"**Output:**\n```\n{result.stdout}```\n\n")

            if result.expected_output:
                f.write(f"**Expected:**\n```\n{result.expected_output}```\n\n")

            # Show generated C code (first 50 lines)
            c_lines = result.c_code.split('\n')[:50]
            f.write("**Generated C Code (first 50 lines):**\n```c\n")
            f.write('\n'.join(c_lines))
            if len(result.c_code.split('\n')) > 50:
                f.write("\n... (truncated)")
            f.write("\n```\n\n")
        content = f.getvalue()

    def without_date(text):
        return [line for line in text.splitlines() if not line.startswith('**Date:**')]

    if report_file.exists():
        with open(report_file, encoding='utf-8', errors='replace') as old:
            if without_date(old.read()) == without_date(content):
                return
    with open(report_file, 'w', encoding='utf-8', newline='') as out:
        out.write(content)


# Expected output of each hand-written example (check.py --example uses it too); each
# line must appear in the program's output
EXPECTED_OUTPUTS = {
    'hello_world': 'Hello, World!',
    'factorial': 'Factorial of 5 is 120',
    'fizzbuzz': '1\n2\nFizz\n4\nBuzz\nFizz\n7\n8\nFizz\nBuzz\n11\nFizz\n13\n14\nFizzBuzz',  # First 15 lines
    'calculator': 'Sum: 15\nDiff: 5\nProd: 50',
    'sum_array': 'Sum of 1 to 10: 55',
    'max_three': 'Maximum of 10, 25, 15 is 25',
    'const_demo': 'MAX_ITERATIONS = 1000\nBASE (100) * MULTIPLIER (2) = 200\nScreen size: 80x24 = 1920 pixels\nAll const tests passed!',
    'arrays_demo': 'First score: 10\nUpdated first score: 99\nNumber of scores: 5\nSum of [10, 20, 30, 40, 50] = 150\nAll array tests passed!',
    'functions_demo': 'Hello, World!\nHello, Fusion!\nWelcome, Fusion!\noffset(10) = 5, offset(10, 2) = 12\nsum: 6, 150, 15\nAfter doubleAll, middle of small = 4\ntripled = 15, added = 105, squared = 49, viaName = 21\nAll function tests passed!',
    'strings_demo': 'a = apple, b = banana\noriginal = quiet, loud = LOUD\na == apple: true, a < b: true\nAda 555-0100 / Grace 555-0123\nGrace: found, Alan: missing\nAda Lovelace! has 13 characters, starts with A\n[Lovelace] [ADA] [spaced]\ncontains Love: true, index of Love: 4\n42 doubled is 84\nAll string tests passed!',
    'bank_services': 'threads started\nrequests: 20000\nbalance: 10000\nafter 20 withdrawals: 0, refused 10\nshop: 200, refused 1\nshop: 250\ncaught: Small has 100, not 500',
    'shop': 'Receipt\n-------\nCoffee beans.. R 12.99\nMug........... R 8.50\nFilters....... R 3.99\n-------\nSubtotal...... R 25.48\nTotal + VAT... R 29.30',
    'control_flow': '95 -> A\n80 -> B\n50 -> C\n12 -> F\ncountdown: 3 2 1 go\nfirst primes: 2, 3, 5, 7, 11, 13, 17, 19\nrow 1: 1 2\nrow 2: 2 4 6 8\nrow 3: 3 6 9 12 15 18\n15 is at 2, 99 is at -1\npears: sold out\nin stock: 10',
    'expressions': '2 + 3 * 4 = 14   (2 + (3 * 4))\n(2 + 3) * 4 = 20   ((2 + 3) * 4)\n100 / 5 / 2 - 1 = 9   (((100 / 5) / 2) - 1)\n7 = 7   7',
    'errors_demo': "width = 80\nheight = 24\nskip (1): Not 'name=value': depth\nskip (2): A setting needs a name - '=5'\nskip: NumberFormatError: '12x' is not a whole number (check with isInt first)\ntotal: 3\ntotal failed: NumberFormatError: 'oops' is not a whole number (check with isInt first)\ntotals done\nFileNotFoundError: no_such_settings.txt\nDivideByZeroError: 10 / 0: division by zero\nall handled",
    'style_indent': 'box: big\ncoin: small\ntotal 7, countdown 0',
    'style_braces': 'box: big\ncoin: small\ntotal 7, countdown 0',
    'style_end': 'box: big\ncoin: small\ntotal 7, countdown 0',
    'shapes': 'floor 16, wall 6, roof 6\ntotal 28 m2',
    'pricing': ('10% over 1000 saves 150\n5% over 200 saves 75\n15% over 5000 saves 0\nsale:\n  debit  cash 1350\n'
                '  credit sales 1350\nbalances: true - debits 1350, read straight from the public field\nrent:\n'
                '  debit  rent 12000\n  credit bank 12000\nbalances: true - debits 12000, credits 12000\nstock:\n'
                '  debit  stock 800\n  credit supplier 800\nbalances: true - debits 800, credits 800'),
    'notations': ('Door Closed: open -> Open\nDoor Closed: lock -> Locked\nDoor Open: close -> Closed\nstop Cape Town\n'
                  'stop Worcester\nstop Beaufort West\ncharge sales 35\n12 chairs on the back shelf\n'
                  '4 lamps on the front shelf\n16 items\n1 to 2\n3 to 4\ncafe'),
    'rules': ("0 kg to ZA: 50\n0 kg to UK: 120\n4 kg to ZA: 90\n4 kg to UK: 300\npay -> Paid\n"
              "Order: no move on 'ship' from 'Paid'\nstock in\nship -> Shipped\ndeliver -> Delivered\n"
              "Order: no move on 'refund' from 'Delivered'\n"
              "Return: 'Asked' moves on 'accept' to 'Acepted' - no such state"),
    'units': ("walk: 850 m\ndrive: 12.4 km\nrun: 3 mi\ntotal: 18.078 km\ntrack: 12400 m\nthe drive is longer\n"
              "bolt: 40 mm"),
    'dsl_tests': "2 kg to Paris\n5 kg to Rome\n1 kg to Cape Town",
    'versions': "Shop 2.0.1\n  Acme Tax 1.4.2\n  Ledger 0.3.0-beta\nincome 2500, tax 375\nheld: 1.4.2",
    'suppliers':"Acme connection to db://stock\nthe shop's own database\npool of 6\nAcme connection to db://orders\nthe shop's own database\n2 Acme connections made",
    'wordcount': '17 words, 10 different\nthe.....   4\nbrown...   2\ndog.....   2\nfox.....   2\nquick...   2',
    'generics_demo': 'bolt (2); gear (15); \n1 1\ngear costs 15\n2 15 24\n2.250000\n  bolt\n  2\n  true',
    'classes_demo': 'Dune (book): 2.00 for 14 days\nAlien (film), 117 min: 3.50 for 7 days\nTetris (game): 5.00 for 14 days\ntotal 10.50\nlent for 7 days\nAlien runs 117 minutes\na Film is not a Game\nMedia.Game\nHall row 2: Dune\nclassic: the List has it already (noDuplicates)\n2 tags',
    'order_status': "Allowed: PAID PACKED SHIPPED DELIVERED\norder 1002: SHIPPED\norder 1003: 'LOST' is not a status - skipped\norder 1005: PACKED\nfromString: \"shipped\" is not a value of enum Status\nSHIPPED: 2\nDELIVERED: 1",
    'structs_demo':'a = (3, 4), b = (10, 4)\na + b = (13, 8)\nInside moveRight: x = 103\nAfter moveRight: a.x = 3\nAda: health 75.000000, score 15\nNewcomer score: 0, health 100.000000\nDune Messiah is available\nOrigin: (0, 0)\nNamed point: (7, 8)\nLinus: health 100.000000, score 42\nShifted: (8, 9)\nLinus (42) beat Ada (15)\nbox: max.x = 4, bigger max.x = 40\nBlue total 22, first position x = 1\nDiagonal ends at (9, 9); team now at x = 2; diagonal(4)[1].y = 4\nAll struct tests passed!',
}


def main():
    """Main verification function."""
    print_header("FUSION COMPILER VERIFICATION")

    expected_outputs = EXPECTED_OUTPUTS

    # Every .fusion file in the topic folders examples/<topic>/ (tools/example_files.py)
    from tools.example_files import single_file_examples, project_examples

    # syntax_*.fusion are generated from files/SYNTAX_REFERENCE.md (Task 23) - check.py builds and
    # runs those under the leak check; this script covers the hand-written demos
    fusion_files = [f for f in single_file_examples() if not f.name.startswith('syntax_')]
    # Example projects of several files: examples/13_projects/<name>/main.fusion (Task 18.4.4)
    fusion_files += project_examples()

    if not fusion_files:
        print_warning("No .fusion files found in examples/")
        return 1

    print(f"Found {len(fusion_files)} example(s) to verify\n")

    # Verify each example
    results = []
    for fusion_file in sorted(fusion_files):
        result = verify_example(fusion_file, expected_outputs)
        results.append(result)

    # Generate report
    report_file = Path('files/reports/verification_report.md')
    generate_report(results, report_file)

    # Print summary
    print_header("VERIFICATION SUMMARY")

    compiled = sum(1 for r in results if r.compilation_success)
    executed = sum(1 for r in results if r.execution_success)
    matched = sum(1 for r in results if r.output_matches)

    print(f"Total Examples:       {len(results)}")
    print(f"Compilation Success:  {compiled}/{len(results)} ", end="")
    if compiled == len(results):
        print("[OK]")
    else:
        print("[FAIL]")

    print(f"Execution Success:    {executed}/{len(results)} ", end="")
    if executed == len(results):
        print("[OK]")
    else:
        print("[FAIL]")

    print(f"Output Matches:       {matched}/{len(results)} ", end="")
    if matched == len(results):
        print("[OK]")
    else:
        print("[WARN]")

    print(f"\nDetailed report saved to: {report_file}")

    # Return exit code
    if compiled == len(results) and executed == len(results):
        return 0
    else:
        return 1


if __name__ == '__main__':
    sys.exit(main())
