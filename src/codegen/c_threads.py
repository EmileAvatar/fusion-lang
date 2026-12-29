"""C for threads (Task 42.52a - the service prototype, D.396-D.398): a small layer the rest of the runtime and the
generated code use, so nothing else needs to know the platform.

    fusion_lock          a lock: fusion_lock_init / _take / _give / _end; FUSION_LOCK_INIT for a static one
    fusion_thread        a thread: fusion_thread_start(main, arg) / fusion_thread_join(t)
    fusion_thread_main   the type a thread's starter has - written FUSION_THREAD_MAIN(name, arg) { ...; FUSION_THREAD_END; }
    fusion_atomic_*      a whole number read and changed by several threads at once (GCC's __atomic built-ins)
    FUSION_TLS           a variable each thread has its own of (_Thread_local)

Windows uses its own API - CreateThread, WaitForSingleObject, an SRWLOCK - declared here, so no <windows.h> and no
new DLL; elsewhere POSIX threads (main.py adds -pthread). Only what a program uses is compiled in: every function is
static inline.
"""

THREADS_LIBRARY = r'''// ---- Threads (Task 42.52a): Windows' own API, POSIX threads elsewhere ----
#define FUSION_TLS _Thread_local
static inline void fusion_fatal(const char* format, ...);
#ifdef _WIN32
typedef struct { void* state; } fusion_lock;                    /* an SRWLOCK: zero is unlocked */
#define FUSION_LOCK_INIT {0}
__declspec(dllimport) void __stdcall AcquireSRWLockExclusive(fusion_lock* lock);
__declspec(dllimport) void __stdcall ReleaseSRWLockExclusive(fusion_lock* lock);
static inline void fusion_lock_init(fusion_lock* l) { l->state = 0; }
static inline void fusion_lock_take(fusion_lock* l) { AcquireSRWLockExclusive(l); }
static inline void fusion_lock_give(fusion_lock* l) { ReleaseSRWLockExclusive(l); }
static inline void fusion_lock_end(fusion_lock* l) { (void)l; }
typedef void* fusion_thread;
typedef unsigned long (__stdcall *fusion_thread_main)(void*);
#define FUSION_THREAD_MAIN(name, arg) static unsigned long __stdcall name(void* arg)
#define FUSION_THREAD_END return 0
__declspec(dllimport) void* __stdcall CreateThread(void* attrs, size_t stack, fusion_thread_main start, void* arg,
                                                   unsigned long flags, unsigned long* id);
__declspec(dllimport) unsigned long __stdcall WaitForSingleObject(void* handle, unsigned long ms);
__declspec(dllimport) int __stdcall CloseHandle(void* handle);
static inline fusion_thread fusion_thread_start(fusion_thread_main start, void* arg) {
    fusion_thread t = CreateThread(NULL, 0, start, arg, 0, NULL);
    if (!t) fusion_fatal("a thread could not be started");
    return t;
}
static inline void fusion_thread_join(fusion_thread t) { WaitForSingleObject(t, 0xFFFFFFFFUL); CloseHandle(t); }
__declspec(dllimport) void __stdcall Sleep(unsigned long ms);
static inline void fusion_thread_pause(void) { Sleep(1); }     /* a millisecond - a waiting thread looks again */
#else
#include <pthread.h>
typedef pthread_mutex_t fusion_lock;
#define FUSION_LOCK_INIT PTHREAD_MUTEX_INITIALIZER
static inline void fusion_lock_init(fusion_lock* l) { pthread_mutex_init(l, NULL); }
static inline void fusion_lock_take(fusion_lock* l) { pthread_mutex_lock(l); }
static inline void fusion_lock_give(fusion_lock* l) { pthread_mutex_unlock(l); }
static inline void fusion_lock_end(fusion_lock* l) { pthread_mutex_destroy(l); }
typedef pthread_t fusion_thread;
typedef void* (*fusion_thread_main)(void*);
#define FUSION_THREAD_MAIN(name, arg) static void* name(void* arg)
#define FUSION_THREAD_END return NULL
static inline fusion_thread fusion_thread_start(fusion_thread_main start, void* arg) {
    fusion_thread t;
    if (pthread_create(&t, NULL, start, arg) != 0) fusion_fatal("a thread could not be started");
    return t;
}
static inline void fusion_thread_join(fusion_thread t) { pthread_join(t, NULL); }
#include <time.h>
/* [OS] linux / macos / other Unix: nanosleep is POSIX, which <time.h> hides under a strict -std=c11 (35.17b2, found
   on Linux); declared here, the same as the system's own; windows: Sleep above */
int nanosleep(const struct timespec* wanted, struct timespec* left);
static inline void fusion_thread_pause(void) { struct timespec t = {0, 1000000}; nanosleep(&t, NULL); }
#endif
/* A whole number several threads read and change at once - each step indivisible */
#define fusion_atomic_get(p) __atomic_load_n((p), __ATOMIC_SEQ_CST)
#define fusion_atomic_set(p, v) __atomic_store_n((p), (v), __ATOMIC_SEQ_CST)
#define fusion_atomic_add(p, v) __atomic_add_fetch((p), (v), __ATOMIC_SEQ_CST)
#define fusion_atomic_sub(p, v) __atomic_sub_fetch((p), (v), __ATOMIC_SEQ_CST)

'''
