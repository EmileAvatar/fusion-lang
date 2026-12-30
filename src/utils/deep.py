"""Deep code without a fixed limit (HP.10, D.413).

The compiler walks its tree by recursion. Python 3.13 lets plain Python-to-Python recursion go as deep as the
recursion limit and the thread's stack allow - but recursion that passes through a C built-in, such as
`any(walk(x) for x in items)`, stops at a fixed C limit of about 1,000 levels on Windows, whatever the recursion
limit. So a walk that recurses uses `any_of` / `all_of` (a Python loop, the same short-circuit) and builds a list
before `join` - never a generator handed to a C built-in.

[OS] Python's C recursion limit differs - windows: about 4,000 C calls (about 1,000 tree levels); linux / macos:
about 10,000; other: CPython's own default. Python 3.14 measures the real stack instead; these helpers work on all.
"""
import sys
import threading


def any_of(values) -> bool:
    """`any(...)` as a Python loop - safe for a walk that recurses (stops at the first true)."""
    for value in values:
        if value:
            return True
    return False


def all_of(values) -> bool:
    """`all(...)` as a Python loop - safe for a walk that recurses (stops at the first false)."""
    for value in values:
        if not value:
            return False
    return True


# How much the Python compiler needs a level of nesting - measured (HP.10c, 2026-12-30): about 13 Python calls a
# bracket level and 2 a term of a flat chain; a generous allowance each
CALLS_PER_LEVEL = 40
BASE_RECURSION = 200_000          # every program: chains of thousands of terms, generated code
STACK_BYTES = 250 * 1024 * 1024
# [OS] The most a thread's stack may be - windows: below 256 MB (CPython's THREAD_MAX_STACKSIZE), so 250 MB;
# linux / macos / other: no such cap in CPython (the system's virtual memory), the same 250 MB used everywhere -
# Python 3.13 keeps its Python frames off the C stack, so 250 MB holds far more than 65,535 levels


def run_deep(work, max_nesting: int = 255):
    """Run `work()` on a thread with a large stack and a recursion limit sized from the nesting setting, so
    Python's own limits never decide how deep a program may go; returns what `work` returns. Running out (the
    machine's memory, at nestingBytes 4 or 8) is a clear error, never a crash."""
    result = {}

    def body():
        sys.setrecursionlimit(BASE_RECURSION + CALLS_PER_LEVEL * min(max_nesting, 10_000_000))
        try:
            result['value'] = work()
        except RecursionError:
            result['error'] = ("not enough memory to compile code nested this deep - the compiler ran out of "
                               "stack; split the deepest expression or block into parts")
        except MemoryError:
            result['error'] = "not enough memory to compile code nested this deep"
        except BaseException as error:          # SystemExit and the rest, handed back to the caller's thread
            result['raise'] = error

    old = threading.stack_size()
    try:
        threading.stack_size(STACK_BYTES)
    except (ValueError, RuntimeError):
        pass                                     # a system that can't: its default stack, the limit still checked
    try:
        thread = threading.Thread(target=body, name='fusion-compile')
        thread.start()
        thread.join()
    finally:
        threading.stack_size(old)
    if 'raise' in result:
        raise result['raise']
    if 'error' in result:
        print(f"error: {result['error']}", file=sys.stderr)
        return 1
    return result.get('value')
