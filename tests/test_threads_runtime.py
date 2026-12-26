"""Tests for Task 42.52a - the C run-time made safe for threads.

A small C program includes runtime/fusion_runtime.h and starts four threads with its thread layer
(fusion_thread_start / fusion_thread_join). It checks, under -DFUSION_LEAK_CHECK:
- a lock (fusion_lock) and an atomic add each count 4 x 100000 exactly
- the error state is each thread's own: odd threads fail, even ones never see a failure
- strings made and freed in every thread at once leave the leak list empty, and an object count
  kept atomically comes back to 0
- each thread's stack is its own (fusion_stack_start in the thread)
"""

import os
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RUNTIME = ROOT / 'runtime'

PROGRAM = r'''
#include "fusion_runtime.h"

#define THREADS 4
#define ROUNDS 100000

static fusion_lock lock = FUSION_LOCK_INIT;
static long locked_count = 0;
static long atomic_count = 0;
static int failed_seen[THREADS];
static int stack_set[THREADS];

FUSION_THREAD_MAIN(worker, arg) {
    int me = (int)(intptr_t)arg;
    char here;
    fusion_stack_start(&here);
    stack_set[me] = fusion_stack_base == &here;
    for (int i = 0; i < ROUNDS; i++) {
        fusion_lock_take(&lock);
        locked_count++;
        fusion_lock_give(&lock);
        fusion_atomic_add(&atomic_count, 1);
        if (i % 1000 == 0) {
            fusion_string s = fusion_str_copy(FUSION_STR("abcdef"));
            fusion_string t = fusion_str_concat(s, s);
            fusion_str_free(&t);
            fusion_str_free(&s);
            FUSION_OBJECT_MADE();
            FUSION_OBJECT_FREED();
        }
    }
    if (me % 2 == 1) fusion_fail(FUSION_KIND_ValueError, "worker", "thread %d failed", me);
    failed_seen[me] = fusion_failed;
    if (fusion_failed) { fusion_error e = fusion_take_error(); fusion_error_free(&e); }
    FUSION_THREAD_END;
}

int main(void) {
    fusion_thread threads[THREADS];
    for (int i = 0; i < THREADS; i++) threads[i] = fusion_thread_start(worker, (void*)(intptr_t)i);
    for (int i = 0; i < THREADS; i++) fusion_thread_join(threads[i]);
    printf("locked %ld\n", locked_count);
    printf("atomic %ld\n", fusion_atomic_get(&atomic_count));
    for (int i = 0; i < THREADS; i++) printf("thread %d failed %d stack %d\n", i, failed_seen[i], stack_set[i]);
    printf("main failed %d\n", fusion_failed);
    printf("objects %d\n", fusion_objects_live);
    return 0;
}
'''

EXPECTED = '''locked 400000
atomic 400000
thread 0 failed 0 stack 1
thread 1 failed 1 stack 1
thread 2 failed 0 stack 1
thread 3 failed 1 stack 1
main failed 0
objects 0
'''


def test_four_threads_share_the_runtime_safely():
    with tempfile.TemporaryDirectory() as tmp:
        source = Path(tmp) / 'threads.c'
        exe = Path(tmp) / 'threads.exe'
        source.write_text(PROGRAM, encoding='utf-8')
        command = ['gcc', '-DFUSION_LEAK_CHECK', f'-I{RUNTIME}', str(source), '-o', str(exe), '-lm']
        if os.name != 'nt':
            command.append('-pthread')
        gcc = subprocess.run(command, capture_output=True, text=True, timeout=60)
        assert gcc.returncode == 0, gcc.stderr
        run = subprocess.run([str(exe)], capture_output=True, text=True, timeout=60)
    assert run.stdout.replace('\r\n', '\n') == EXPECTED
    assert 'LEAK' not in run.stderr, run.stderr
    assert run.returncode == 0, run.stderr
