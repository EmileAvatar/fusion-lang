# Fusion Compiler Verification Report

**Date:** Fri Dec 18 13:44:20 2026
**Total Examples:** 29

## Summary

- **Compilation Success:** 29/29
- **Execution Success:** 29/29
- **Output Matches:** 29/29

## Detailed Results

### calculator

**Status:** [OK] All Checks Passed

**Output:**
```
Sum: 15
Diff: 5
Prod: 50
```

**Expected:**
```
Sum: 15
Diff: 5
Prod: 50```

**Generated C Code (first 50 lines):**
```c
#include <math.h>
#include <stdarg.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

// ---- Fusion runtime: strings and run-time errors (Task 18.3.1) ----
// A string is UTF-8 text: `len` bytes holding `chars` characters (Task 18.3.2b). For plain
// ASCII text chars == len, and indexing needs no scanning. One struct for every string (Task 71, D.293, D.294):
// maxSize - the limit on the text its variable holds, in its unit (0: none); encoding - 0 the project's, else an
// Encoding's value + 1; unit - 0 the project's, else a SizeUnit value + 1 (71.1d); the text always last - 24 bytes on a
// 64-bit machine
typedef struct { int len; int chars; int maxSize; uint8_t owned; uint8_t encoding; uint8_t unit; char* data; } fusion_string;
// One character: any Unicode code point - or one byte when the project uses ascii encoding
#ifdef FUSION_ASCII
typedef unsigned char fusion_char;
#else
typedef uint32_t fusion_char;
#endif
// Text written in the source: never freed, costs nothing at run time. FUSION_STR is for
// ASCII text; FUSION_STRU gives the character count of non-ASCII text
#define FUSION_STR(lit) ((fusion_string){.data = (char*)(lit), .len = (int)(sizeof(lit) - 1), .chars = (int)(sizeof(lit) - 1)})
#define FUSION_STRU(lit, n) ((fusion_string){.data = (char*)(lit), .len = (int)(sizeof(lit) - 1), .chars = (n)})
// A branch taken rarely - a List of your own behind a List (33.3d2): Fusion's own stays the fast path
#define FUSION_UNLIKELY(x) __builtin_expect(!!(x), 0)
#define FUSION_LIKELY(x) __builtin_expect(!!(x), 1)

#ifdef FUSION_LEAK_CHECK
static void** fusion_live = NULL;
static int fusion_live_count = 0, fusion_live_cap = 0, fusion_leak_ready = 0, fusion_leak_skip = 0;
static int fusion_objects_live = 0;   // class objects made and not yet freed (Task 32.10b)
#define FUSION_OBJECT_MADE() (fusion_objects_live++)
#define FUSION_OBJECT_FREED() (fusion_objects_live--)
static inline void fusion_leak_report(void) {
    if (fusion_objects_live > 0 && !fusion_leak_skip) {
        fflush(stdout);
        fprintf(stderr, "FUSION LEAK CHECK: %d object(s) were never freed\n", fusion_objects_live);
        _Exit(5);
    }
    if (fusion_live_count > 0 && !fusion_leak_skip) {
        fflush(stdout);
        fprintf(stderr, "FUSION LEAK CHECK: %d string(s) were never freed\n", fusion_live_count);
        _Exit(3);
    }
}
#else
#define FUSION_OBJECT_MADE() ((void)0)
#define FUSION_OBJECT_FREED() ((void)0)
... (truncated)
```

### const_demo

**Status:** [OK] All Checks Passed

**Output:**
```
=== Fusion Const Demo ===

MAX_ITERATIONS = 1000

Counting to 10 using const MAX:
  1
  2
  3
  4
  5
  6
  7
  8
  9
  10

BASE (100) * MULTIPLIER (2) = 200

Screen size: 80x24 = 1920 pixels

All const tests passed!
```

**Expected:**
```
MAX_ITERATIONS = 1000
BASE (100) * MULTIPLIER (2) = 200
Screen size: 80x24 = 1920 pixels
All const tests passed!```

**Generated C Code (first 50 lines):**
```c
#include <math.h>
#include <stdarg.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

// ---- Fusion runtime: strings and run-time errors (Task 18.3.1) ----
// A string is UTF-8 text: `len` bytes holding `chars` characters (Task 18.3.2b). For plain
// ASCII text chars == len, and indexing needs no scanning. One struct for every string (Task 71, D.293, D.294):
// maxSize - the limit on the text its variable holds, in its unit (0: none); encoding - 0 the project's, else an
// Encoding's value + 1; unit - 0 the project's, else a SizeUnit value + 1 (71.1d); the text always last - 24 bytes on a
// 64-bit machine
typedef struct { int len; int chars; int maxSize; uint8_t owned; uint8_t encoding; uint8_t unit; char* data; } fusion_string;
// One character: any Unicode code point - or one byte when the project uses ascii encoding
#ifdef FUSION_ASCII
typedef unsigned char fusion_char;
#else
typedef uint32_t fusion_char;
#endif
// Text written in the source: never freed, costs nothing at run time. FUSION_STR is for
// ASCII text; FUSION_STRU gives the character count of non-ASCII text
#define FUSION_STR(lit) ((fusion_string){.data = (char*)(lit), .len = (int)(sizeof(lit) - 1), .chars = (int)(sizeof(lit) - 1)})
#define FUSION_STRU(lit, n) ((fusion_string){.data = (char*)(lit), .len = (int)(sizeof(lit) - 1), .chars = (n)})
// A branch taken rarely - a List of your own behind a List (33.3d2): Fusion's own stays the fast path
#define FUSION_UNLIKELY(x) __builtin_expect(!!(x), 0)
#define FUSION_LIKELY(x) __builtin_expect(!!(x), 1)

#ifdef FUSION_LEAK_CHECK
static void** fusion_live = NULL;
static int fusion_live_count = 0, fusion_live_cap = 0, fusion_leak_ready = 0, fusion_leak_skip = 0;
static int fusion_objects_live = 0;   // class objects made and not yet freed (Task 32.10b)
#define FUSION_OBJECT_MADE() (fusion_objects_live++)
#define FUSION_OBJECT_FREED() (fusion_objects_live--)
static inline void fusion_leak_report(void) {
    if (fusion_objects_live > 0 && !fusion_leak_skip) {
        fflush(stdout);
        fprintf(stderr, "FUSION LEAK CHECK: %d object(s) were never freed\n", fusion_objects_live);
        _Exit(5);
    }
    if (fusion_live_count > 0 && !fusion_leak_skip) {
        fflush(stdout);
        fprintf(stderr, "FUSION LEAK CHECK: %d string(s) were never freed\n", fusion_live_count);
        _Exit(3);
    }
}
#else
#define FUSION_OBJECT_MADE() ((void)0)
#define FUSION_OBJECT_FREED() ((void)0)
... (truncated)
```

### control_flow

**Status:** [OK] All Checks Passed

**Output:**
```
95 -> A
80 -> B
50 -> C
12 -> F
countdown: 3 2 1 go
first primes: 2, 3, 5, 7, 11, 13, 17, 19
row 1: 1 2
row 2: 2 4 6 8
row 3: 3 6 9 12 15 18
15 is at 2, 99 is at -1
pears: sold out
in stock: 10
```

**Expected:**
```
95 -> A
80 -> B
50 -> C
12 -> F
countdown: 3 2 1 go
first primes: 2, 3, 5, 7, 11, 13, 17, 19
row 1: 1 2
row 2: 2 4 6 8
row 3: 3 6 9 12 15 18
15 is at 2, 99 is at -1
pears: sold out
in stock: 10```

**Generated C Code (first 50 lines):**
```c
#include <math.h>
#include <stdarg.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

// ---- Fusion runtime: strings and run-time errors (Task 18.3.1) ----
// A string is UTF-8 text: `len` bytes holding `chars` characters (Task 18.3.2b). For plain
// ASCII text chars == len, and indexing needs no scanning. One struct for every string (Task 71, D.293, D.294):
// maxSize - the limit on the text its variable holds, in its unit (0: none); encoding - 0 the project's, else an
// Encoding's value + 1; unit - 0 the project's, else a SizeUnit value + 1 (71.1d); the text always last - 24 bytes on a
// 64-bit machine
typedef struct { int len; int chars; int maxSize; uint8_t owned; uint8_t encoding; uint8_t unit; char* data; } fusion_string;
// One character: any Unicode code point - or one byte when the project uses ascii encoding
#ifdef FUSION_ASCII
typedef unsigned char fusion_char;
#else
typedef uint32_t fusion_char;
#endif
// Text written in the source: never freed, costs nothing at run time. FUSION_STR is for
// ASCII text; FUSION_STRU gives the character count of non-ASCII text
#define FUSION_STR(lit) ((fusion_string){.data = (char*)(lit), .len = (int)(sizeof(lit) - 1), .chars = (int)(sizeof(lit) - 1)})
#define FUSION_STRU(lit, n) ((fusion_string){.data = (char*)(lit), .len = (int)(sizeof(lit) - 1), .chars = (n)})
// A branch taken rarely - a List of your own behind a List (33.3d2): Fusion's own stays the fast path
#define FUSION_UNLIKELY(x) __builtin_expect(!!(x), 0)
#define FUSION_LIKELY(x) __builtin_expect(!!(x), 1)

#ifdef FUSION_LEAK_CHECK
static void** fusion_live = NULL;
static int fusion_live_count = 0, fusion_live_cap = 0, fusion_leak_ready = 0, fusion_leak_skip = 0;
static int fusion_objects_live = 0;   // class objects made and not yet freed (Task 32.10b)
#define FUSION_OBJECT_MADE() (fusion_objects_live++)
#define FUSION_OBJECT_FREED() (fusion_objects_live--)
static inline void fusion_leak_report(void) {
    if (fusion_objects_live > 0 && !fusion_leak_skip) {
        fflush(stdout);
        fprintf(stderr, "FUSION LEAK CHECK: %d object(s) were never freed\n", fusion_objects_live);
        _Exit(5);
    }
    if (fusion_live_count > 0 && !fusion_leak_skip) {
        fflush(stdout);
        fprintf(stderr, "FUSION LEAK CHECK: %d string(s) were never freed\n", fusion_live_count);
        _Exit(3);
    }
}
#else
#define FUSION_OBJECT_MADE() ((void)0)
#define FUSION_OBJECT_FREED() ((void)0)
... (truncated)
```

### factorial

**Status:** [OK] All Checks Passed

**Output:**
```
Factorial of 5 is 120
```

**Expected:**
```
Factorial of 5 is 120```

**Generated C Code (first 50 lines):**
```c
#include <math.h>
#include <stdarg.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

// ---- Fusion runtime: strings and run-time errors (Task 18.3.1) ----
// A string is UTF-8 text: `len` bytes holding `chars` characters (Task 18.3.2b). For plain
// ASCII text chars == len, and indexing needs no scanning. One struct for every string (Task 71, D.293, D.294):
// maxSize - the limit on the text its variable holds, in its unit (0: none); encoding - 0 the project's, else an
// Encoding's value + 1; unit - 0 the project's, else a SizeUnit value + 1 (71.1d); the text always last - 24 bytes on a
// 64-bit machine
typedef struct { int len; int chars; int maxSize; uint8_t owned; uint8_t encoding; uint8_t unit; char* data; } fusion_string;
// One character: any Unicode code point - or one byte when the project uses ascii encoding
#ifdef FUSION_ASCII
typedef unsigned char fusion_char;
#else
typedef uint32_t fusion_char;
#endif
// Text written in the source: never freed, costs nothing at run time. FUSION_STR is for
// ASCII text; FUSION_STRU gives the character count of non-ASCII text
#define FUSION_STR(lit) ((fusion_string){.data = (char*)(lit), .len = (int)(sizeof(lit) - 1), .chars = (int)(sizeof(lit) - 1)})
#define FUSION_STRU(lit, n) ((fusion_string){.data = (char*)(lit), .len = (int)(sizeof(lit) - 1), .chars = (n)})
// A branch taken rarely - a List of your own behind a List (33.3d2): Fusion's own stays the fast path
#define FUSION_UNLIKELY(x) __builtin_expect(!!(x), 0)
#define FUSION_LIKELY(x) __builtin_expect(!!(x), 1)

#ifdef FUSION_LEAK_CHECK
static void** fusion_live = NULL;
static int fusion_live_count = 0, fusion_live_cap = 0, fusion_leak_ready = 0, fusion_leak_skip = 0;
static int fusion_objects_live = 0;   // class objects made and not yet freed (Task 32.10b)
#define FUSION_OBJECT_MADE() (fusion_objects_live++)
#define FUSION_OBJECT_FREED() (fusion_objects_live--)
static inline void fusion_leak_report(void) {
    if (fusion_objects_live > 0 && !fusion_leak_skip) {
        fflush(stdout);
        fprintf(stderr, "FUSION LEAK CHECK: %d object(s) were never freed\n", fusion_objects_live);
        _Exit(5);
    }
    if (fusion_live_count > 0 && !fusion_leak_skip) {
        fflush(stdout);
        fprintf(stderr, "FUSION LEAK CHECK: %d string(s) were never freed\n", fusion_live_count);
        _Exit(3);
    }
}
#else
#define FUSION_OBJECT_MADE() ((void)0)
#define FUSION_OBJECT_FREED() ((void)0)
... (truncated)
```

### fizzbuzz

**Status:** [OK] All Checks Passed

**Output:**
```
1
2
Fizz
4
Buzz
Fizz
7
8
Fizz
Buzz
11
Fizz
13
14
FizzBuzz
16
17
Fizz
19
Buzz
```

**Expected:**
```
1
2
Fizz
4
Buzz
Fizz
7
8
Fizz
Buzz
11
Fizz
13
14
FizzBuzz```

**Generated C Code (first 50 lines):**
```c
#include <math.h>
#include <stdarg.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

// ---- Fusion runtime: strings and run-time errors (Task 18.3.1) ----
// A string is UTF-8 text: `len` bytes holding `chars` characters (Task 18.3.2b). For plain
// ASCII text chars == len, and indexing needs no scanning. One struct for every string (Task 71, D.293, D.294):
// maxSize - the limit on the text its variable holds, in its unit (0: none); encoding - 0 the project's, else an
// Encoding's value + 1; unit - 0 the project's, else a SizeUnit value + 1 (71.1d); the text always last - 24 bytes on a
// 64-bit machine
typedef struct { int len; int chars; int maxSize; uint8_t owned; uint8_t encoding; uint8_t unit; char* data; } fusion_string;
// One character: any Unicode code point - or one byte when the project uses ascii encoding
#ifdef FUSION_ASCII
typedef unsigned char fusion_char;
#else
typedef uint32_t fusion_char;
#endif
// Text written in the source: never freed, costs nothing at run time. FUSION_STR is for
// ASCII text; FUSION_STRU gives the character count of non-ASCII text
#define FUSION_STR(lit) ((fusion_string){.data = (char*)(lit), .len = (int)(sizeof(lit) - 1), .chars = (int)(sizeof(lit) - 1)})
#define FUSION_STRU(lit, n) ((fusion_string){.data = (char*)(lit), .len = (int)(sizeof(lit) - 1), .chars = (n)})
// A branch taken rarely - a List of your own behind a List (33.3d2): Fusion's own stays the fast path
#define FUSION_UNLIKELY(x) __builtin_expect(!!(x), 0)
#define FUSION_LIKELY(x) __builtin_expect(!!(x), 1)

#ifdef FUSION_LEAK_CHECK
static void** fusion_live = NULL;
static int fusion_live_count = 0, fusion_live_cap = 0, fusion_leak_ready = 0, fusion_leak_skip = 0;
static int fusion_objects_live = 0;   // class objects made and not yet freed (Task 32.10b)
#define FUSION_OBJECT_MADE() (fusion_objects_live++)
#define FUSION_OBJECT_FREED() (fusion_objects_live--)
static inline void fusion_leak_report(void) {
    if (fusion_objects_live > 0 && !fusion_leak_skip) {
        fflush(stdout);
        fprintf(stderr, "FUSION LEAK CHECK: %d object(s) were never freed\n", fusion_objects_live);
        _Exit(5);
    }
    if (fusion_live_count > 0 && !fusion_leak_skip) {
        fflush(stdout);
        fprintf(stderr, "FUSION LEAK CHECK: %d string(s) were never freed\n", fusion_live_count);
        _Exit(3);
    }
}
#else
#define FUSION_OBJECT_MADE() ((void)0)
#define FUSION_OBJECT_FREED() ((void)0)
... (truncated)
```

### hello_world

**Status:** [OK] All Checks Passed

**Output:**
```
Hello, World!
```

**Expected:**
```
Hello, World!```

**Generated C Code (first 50 lines):**
```c
#include <math.h>
#include <stdarg.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

// ---- Fusion runtime: strings and run-time errors (Task 18.3.1) ----
// A string is UTF-8 text: `len` bytes holding `chars` characters (Task 18.3.2b). For plain
// ASCII text chars == len, and indexing needs no scanning. One struct for every string (Task 71, D.293, D.294):
// maxSize - the limit on the text its variable holds, in its unit (0: none); encoding - 0 the project's, else an
// Encoding's value + 1; unit - 0 the project's, else a SizeUnit value + 1 (71.1d); the text always last - 24 bytes on a
// 64-bit machine
typedef struct { int len; int chars; int maxSize; uint8_t owned; uint8_t encoding; uint8_t unit; char* data; } fusion_string;
// One character: any Unicode code point - or one byte when the project uses ascii encoding
#ifdef FUSION_ASCII
typedef unsigned char fusion_char;
#else
typedef uint32_t fusion_char;
#endif
// Text written in the source: never freed, costs nothing at run time. FUSION_STR is for
// ASCII text; FUSION_STRU gives the character count of non-ASCII text
#define FUSION_STR(lit) ((fusion_string){.data = (char*)(lit), .len = (int)(sizeof(lit) - 1), .chars = (int)(sizeof(lit) - 1)})
#define FUSION_STRU(lit, n) ((fusion_string){.data = (char*)(lit), .len = (int)(sizeof(lit) - 1), .chars = (n)})
// A branch taken rarely - a List of your own behind a List (33.3d2): Fusion's own stays the fast path
#define FUSION_UNLIKELY(x) __builtin_expect(!!(x), 0)
#define FUSION_LIKELY(x) __builtin_expect(!!(x), 1)

#ifdef FUSION_LEAK_CHECK
static void** fusion_live = NULL;
static int fusion_live_count = 0, fusion_live_cap = 0, fusion_leak_ready = 0, fusion_leak_skip = 0;
static int fusion_objects_live = 0;   // class objects made and not yet freed (Task 32.10b)
#define FUSION_OBJECT_MADE() (fusion_objects_live++)
#define FUSION_OBJECT_FREED() (fusion_objects_live--)
static inline void fusion_leak_report(void) {
    if (fusion_objects_live > 0 && !fusion_leak_skip) {
        fflush(stdout);
        fprintf(stderr, "FUSION LEAK CHECK: %d object(s) were never freed\n", fusion_objects_live);
        _Exit(5);
    }
    if (fusion_live_count > 0 && !fusion_leak_skip) {
        fflush(stdout);
        fprintf(stderr, "FUSION LEAK CHECK: %d string(s) were never freed\n", fusion_live_count);
        _Exit(3);
    }
}
#else
#define FUSION_OBJECT_MADE() ((void)0)
#define FUSION_OBJECT_FREED() ((void)0)
... (truncated)
```

### max_three

**Status:** [OK] All Checks Passed

**Output:**
```
Maximum of 10, 25, 15 is 25
```

**Expected:**
```
Maximum of 10, 25, 15 is 25```

**Generated C Code (first 50 lines):**
```c
#include <math.h>
#include <stdarg.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

// ---- Fusion runtime: strings and run-time errors (Task 18.3.1) ----
// A string is UTF-8 text: `len` bytes holding `chars` characters (Task 18.3.2b). For plain
// ASCII text chars == len, and indexing needs no scanning. One struct for every string (Task 71, D.293, D.294):
// maxSize - the limit on the text its variable holds, in its unit (0: none); encoding - 0 the project's, else an
// Encoding's value + 1; unit - 0 the project's, else a SizeUnit value + 1 (71.1d); the text always last - 24 bytes on a
// 64-bit machine
typedef struct { int len; int chars; int maxSize; uint8_t owned; uint8_t encoding; uint8_t unit; char* data; } fusion_string;
// One character: any Unicode code point - or one byte when the project uses ascii encoding
#ifdef FUSION_ASCII
typedef unsigned char fusion_char;
#else
typedef uint32_t fusion_char;
#endif
// Text written in the source: never freed, costs nothing at run time. FUSION_STR is for
// ASCII text; FUSION_STRU gives the character count of non-ASCII text
#define FUSION_STR(lit) ((fusion_string){.data = (char*)(lit), .len = (int)(sizeof(lit) - 1), .chars = (int)(sizeof(lit) - 1)})
#define FUSION_STRU(lit, n) ((fusion_string){.data = (char*)(lit), .len = (int)(sizeof(lit) - 1), .chars = (n)})
// A branch taken rarely - a List of your own behind a List (33.3d2): Fusion's own stays the fast path
#define FUSION_UNLIKELY(x) __builtin_expect(!!(x), 0)
#define FUSION_LIKELY(x) __builtin_expect(!!(x), 1)

#ifdef FUSION_LEAK_CHECK
static void** fusion_live = NULL;
static int fusion_live_count = 0, fusion_live_cap = 0, fusion_leak_ready = 0, fusion_leak_skip = 0;
static int fusion_objects_live = 0;   // class objects made and not yet freed (Task 32.10b)
#define FUSION_OBJECT_MADE() (fusion_objects_live++)
#define FUSION_OBJECT_FREED() (fusion_objects_live--)
static inline void fusion_leak_report(void) {
    if (fusion_objects_live > 0 && !fusion_leak_skip) {
        fflush(stdout);
        fprintf(stderr, "FUSION LEAK CHECK: %d object(s) were never freed\n", fusion_objects_live);
        _Exit(5);
    }
    if (fusion_live_count > 0 && !fusion_leak_skip) {
        fflush(stdout);
        fprintf(stderr, "FUSION LEAK CHECK: %d string(s) were never freed\n", fusion_live_count);
        _Exit(3);
    }
}
#else
#define FUSION_OBJECT_MADE() ((void)0)
#define FUSION_OBJECT_FREED() ((void)0)
... (truncated)
```

### style_braces

**Status:** [OK] All Checks Passed

**Output:**
```
box: big
coin: small
total 7, countdown 0
```

**Expected:**
```
box: big
coin: small
total 7, countdown 0```

**Generated C Code (first 50 lines):**
```c
#include <math.h>
#include <stdarg.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

// ---- Fusion runtime: strings and run-time errors (Task 18.3.1) ----
// A string is UTF-8 text: `len` bytes holding `chars` characters (Task 18.3.2b). For plain
// ASCII text chars == len, and indexing needs no scanning. One struct for every string (Task 71, D.293, D.294):
// maxSize - the limit on the text its variable holds, in its unit (0: none); encoding - 0 the project's, else an
// Encoding's value + 1; unit - 0 the project's, else a SizeUnit value + 1 (71.1d); the text always last - 24 bytes on a
// 64-bit machine
typedef struct { int len; int chars; int maxSize; uint8_t owned; uint8_t encoding; uint8_t unit; char* data; } fusion_string;
// One character: any Unicode code point - or one byte when the project uses ascii encoding
#ifdef FUSION_ASCII
typedef unsigned char fusion_char;
#else
typedef uint32_t fusion_char;
#endif
// Text written in the source: never freed, costs nothing at run time. FUSION_STR is for
// ASCII text; FUSION_STRU gives the character count of non-ASCII text
#define FUSION_STR(lit) ((fusion_string){.data = (char*)(lit), .len = (int)(sizeof(lit) - 1), .chars = (int)(sizeof(lit) - 1)})
#define FUSION_STRU(lit, n) ((fusion_string){.data = (char*)(lit), .len = (int)(sizeof(lit) - 1), .chars = (n)})
// A branch taken rarely - a List of your own behind a List (33.3d2): Fusion's own stays the fast path
#define FUSION_UNLIKELY(x) __builtin_expect(!!(x), 0)
#define FUSION_LIKELY(x) __builtin_expect(!!(x), 1)

#ifdef FUSION_LEAK_CHECK
static void** fusion_live = NULL;
static int fusion_live_count = 0, fusion_live_cap = 0, fusion_leak_ready = 0, fusion_leak_skip = 0;
static int fusion_objects_live = 0;   // class objects made and not yet freed (Task 32.10b)
#define FUSION_OBJECT_MADE() (fusion_objects_live++)
#define FUSION_OBJECT_FREED() (fusion_objects_live--)
static inline void fusion_leak_report(void) {
    if (fusion_objects_live > 0 && !fusion_leak_skip) {
        fflush(stdout);
        fprintf(stderr, "FUSION LEAK CHECK: %d object(s) were never freed\n", fusion_objects_live);
        _Exit(5);
    }
    if (fusion_live_count > 0 && !fusion_leak_skip) {
        fflush(stdout);
        fprintf(stderr, "FUSION LEAK CHECK: %d string(s) were never freed\n", fusion_live_count);
        _Exit(3);
    }
}
#else
#define FUSION_OBJECT_MADE() ((void)0)
#define FUSION_OBJECT_FREED() ((void)0)
... (truncated)
```

### style_end

**Status:** [OK] All Checks Passed

**Output:**
```
box: big
coin: small
total 7, countdown 0
```

**Expected:**
```
box: big
coin: small
total 7, countdown 0```

**Generated C Code (first 50 lines):**
```c
#include <math.h>
#include <stdarg.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

// ---- Fusion runtime: strings and run-time errors (Task 18.3.1) ----
// A string is UTF-8 text: `len` bytes holding `chars` characters (Task 18.3.2b). For plain
// ASCII text chars == len, and indexing needs no scanning. One struct for every string (Task 71, D.293, D.294):
// maxSize - the limit on the text its variable holds, in its unit (0: none); encoding - 0 the project's, else an
// Encoding's value + 1; unit - 0 the project's, else a SizeUnit value + 1 (71.1d); the text always last - 24 bytes on a
// 64-bit machine
typedef struct { int len; int chars; int maxSize; uint8_t owned; uint8_t encoding; uint8_t unit; char* data; } fusion_string;
// One character: any Unicode code point - or one byte when the project uses ascii encoding
#ifdef FUSION_ASCII
typedef unsigned char fusion_char;
#else
typedef uint32_t fusion_char;
#endif
// Text written in the source: never freed, costs nothing at run time. FUSION_STR is for
// ASCII text; FUSION_STRU gives the character count of non-ASCII text
#define FUSION_STR(lit) ((fusion_string){.data = (char*)(lit), .len = (int)(sizeof(lit) - 1), .chars = (int)(sizeof(lit) - 1)})
#define FUSION_STRU(lit, n) ((fusion_string){.data = (char*)(lit), .len = (int)(sizeof(lit) - 1), .chars = (n)})
// A branch taken rarely - a List of your own behind a List (33.3d2): Fusion's own stays the fast path
#define FUSION_UNLIKELY(x) __builtin_expect(!!(x), 0)
#define FUSION_LIKELY(x) __builtin_expect(!!(x), 1)

#ifdef FUSION_LEAK_CHECK
static void** fusion_live = NULL;
static int fusion_live_count = 0, fusion_live_cap = 0, fusion_leak_ready = 0, fusion_leak_skip = 0;
static int fusion_objects_live = 0;   // class objects made and not yet freed (Task 32.10b)
#define FUSION_OBJECT_MADE() (fusion_objects_live++)
#define FUSION_OBJECT_FREED() (fusion_objects_live--)
static inline void fusion_leak_report(void) {
    if (fusion_objects_live > 0 && !fusion_leak_skip) {
        fflush(stdout);
        fprintf(stderr, "FUSION LEAK CHECK: %d object(s) were never freed\n", fusion_objects_live);
        _Exit(5);
    }
    if (fusion_live_count > 0 && !fusion_leak_skip) {
        fflush(stdout);
        fprintf(stderr, "FUSION LEAK CHECK: %d string(s) were never freed\n", fusion_live_count);
        _Exit(3);
    }
}
#else
#define FUSION_OBJECT_MADE() ((void)0)
#define FUSION_OBJECT_FREED() ((void)0)
... (truncated)
```

### style_indent

**Status:** [OK] All Checks Passed

**Output:**
```
box: big
coin: small
total 7, countdown 0
```

**Expected:**
```
box: big
coin: small
total 7, countdown 0```

**Generated C Code (first 50 lines):**
```c
#include <math.h>
#include <stdarg.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

// ---- Fusion runtime: strings and run-time errors (Task 18.3.1) ----
// A string is UTF-8 text: `len` bytes holding `chars` characters (Task 18.3.2b). For plain
// ASCII text chars == len, and indexing needs no scanning. One struct for every string (Task 71, D.293, D.294):
// maxSize - the limit on the text its variable holds, in its unit (0: none); encoding - 0 the project's, else an
// Encoding's value + 1; unit - 0 the project's, else a SizeUnit value + 1 (71.1d); the text always last - 24 bytes on a
// 64-bit machine
typedef struct { int len; int chars; int maxSize; uint8_t owned; uint8_t encoding; uint8_t unit; char* data; } fusion_string;
// One character: any Unicode code point - or one byte when the project uses ascii encoding
#ifdef FUSION_ASCII
typedef unsigned char fusion_char;
#else
typedef uint32_t fusion_char;
#endif
// Text written in the source: never freed, costs nothing at run time. FUSION_STR is for
// ASCII text; FUSION_STRU gives the character count of non-ASCII text
#define FUSION_STR(lit) ((fusion_string){.data = (char*)(lit), .len = (int)(sizeof(lit) - 1), .chars = (int)(sizeof(lit) - 1)})
#define FUSION_STRU(lit, n) ((fusion_string){.data = (char*)(lit), .len = (int)(sizeof(lit) - 1), .chars = (n)})
// A branch taken rarely - a List of your own behind a List (33.3d2): Fusion's own stays the fast path
#define FUSION_UNLIKELY(x) __builtin_expect(!!(x), 0)
#define FUSION_LIKELY(x) __builtin_expect(!!(x), 1)

#ifdef FUSION_LEAK_CHECK
static void** fusion_live = NULL;
static int fusion_live_count = 0, fusion_live_cap = 0, fusion_leak_ready = 0, fusion_leak_skip = 0;
static int fusion_objects_live = 0;   // class objects made and not yet freed (Task 32.10b)
#define FUSION_OBJECT_MADE() (fusion_objects_live++)
#define FUSION_OBJECT_FREED() (fusion_objects_live--)
static inline void fusion_leak_report(void) {
    if (fusion_objects_live > 0 && !fusion_leak_skip) {
        fflush(stdout);
        fprintf(stderr, "FUSION LEAK CHECK: %d object(s) were never freed\n", fusion_objects_live);
        _Exit(5);
    }
    if (fusion_live_count > 0 && !fusion_leak_skip) {
        fflush(stdout);
        fprintf(stderr, "FUSION LEAK CHECK: %d string(s) were never freed\n", fusion_live_count);
        _Exit(3);
    }
}
#else
#define FUSION_OBJECT_MADE() ((void)0)
#define FUSION_OBJECT_FREED() ((void)0)
... (truncated)
```

### functions_demo

**Status:** [OK] All Checks Passed

**Output:**
```
=== Fusion Functions Demo ===
Hello, World!
Hello, Fusion!
Welcome, Fusion!
offset(10) = 5, offset(10, 2) = 12
sum: 6, 150, 15
After doubleAll, middle of small = 4
tripled = 15, added = 105, squared = 49, viaName = 21
All function tests passed!
```

**Expected:**
```
Hello, World!
Hello, Fusion!
Welcome, Fusion!
offset(10) = 5, offset(10, 2) = 12
sum: 6, 150, 15
After doubleAll, middle of small = 4
tripled = 15, added = 105, squared = 49, viaName = 21
All function tests passed!```

**Generated C Code (first 50 lines):**
```c
#include <math.h>
#include <stdarg.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

// ---- Fusion runtime: strings and run-time errors (Task 18.3.1) ----
// A string is UTF-8 text: `len` bytes holding `chars` characters (Task 18.3.2b). For plain
// ASCII text chars == len, and indexing needs no scanning. One struct for every string (Task 71, D.293, D.294):
// maxSize - the limit on the text its variable holds, in its unit (0: none); encoding - 0 the project's, else an
// Encoding's value + 1; unit - 0 the project's, else a SizeUnit value + 1 (71.1d); the text always last - 24 bytes on a
// 64-bit machine
typedef struct { int len; int chars; int maxSize; uint8_t owned; uint8_t encoding; uint8_t unit; char* data; } fusion_string;
// One character: any Unicode code point - or one byte when the project uses ascii encoding
#ifdef FUSION_ASCII
typedef unsigned char fusion_char;
#else
typedef uint32_t fusion_char;
#endif
// Text written in the source: never freed, costs nothing at run time. FUSION_STR is for
// ASCII text; FUSION_STRU gives the character count of non-ASCII text
#define FUSION_STR(lit) ((fusion_string){.data = (char*)(lit), .len = (int)(sizeof(lit) - 1), .chars = (int)(sizeof(lit) - 1)})
#define FUSION_STRU(lit, n) ((fusion_string){.data = (char*)(lit), .len = (int)(sizeof(lit) - 1), .chars = (n)})
// A branch taken rarely - a List of your own behind a List (33.3d2): Fusion's own stays the fast path
#define FUSION_UNLIKELY(x) __builtin_expect(!!(x), 0)
#define FUSION_LIKELY(x) __builtin_expect(!!(x), 1)

#ifdef FUSION_LEAK_CHECK
static void** fusion_live = NULL;
static int fusion_live_count = 0, fusion_live_cap = 0, fusion_leak_ready = 0, fusion_leak_skip = 0;
static int fusion_objects_live = 0;   // class objects made and not yet freed (Task 32.10b)
#define FUSION_OBJECT_MADE() (fusion_objects_live++)
#define FUSION_OBJECT_FREED() (fusion_objects_live--)
static inline void fusion_leak_report(void) {
    if (fusion_objects_live > 0 && !fusion_leak_skip) {
        fflush(stdout);
        fprintf(stderr, "FUSION LEAK CHECK: %d object(s) were never freed\n", fusion_objects_live);
        _Exit(5);
    }
    if (fusion_live_count > 0 && !fusion_leak_skip) {
        fflush(stdout);
        fprintf(stderr, "FUSION LEAK CHECK: %d string(s) were never freed\n", fusion_live_count);
        _Exit(3);
    }
}
#else
#define FUSION_OBJECT_MADE() ((void)0)
#define FUSION_OBJECT_FREED() ((void)0)
... (truncated)
```

### strings_demo

**Status:** [OK] All Checks Passed

**Output:**
```
a = apple, b = banana
original = quiet, loud = LOUD
a == apple: true, a < b: true
Ada 555-0100 / Grace 555-0123
Grace: found, Alan: missing
Ada Lovelace! has 13 characters, starts with A
[Lovelace] [ADA] [spaced]
contains Love: true, index of Love: 4
42 doubled is 84
All string tests passed!
```

**Expected:**
```
a = apple, b = banana
original = quiet, loud = LOUD
a == apple: true, a < b: true
Ada 555-0100 / Grace 555-0123
Grace: found, Alan: missing
Ada Lovelace! has 13 characters, starts with A
[Lovelace] [ADA] [spaced]
contains Love: true, index of Love: 4
42 doubled is 84
All string tests passed!```

**Generated C Code (first 50 lines):**
```c
#include <math.h>
#include <stdarg.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

// ---- Fusion runtime: strings and run-time errors (Task 18.3.1) ----
// A string is UTF-8 text: `len` bytes holding `chars` characters (Task 18.3.2b). For plain
// ASCII text chars == len, and indexing needs no scanning. One struct for every string (Task 71, D.293, D.294):
// maxSize - the limit on the text its variable holds, in its unit (0: none); encoding - 0 the project's, else an
// Encoding's value + 1; unit - 0 the project's, else a SizeUnit value + 1 (71.1d); the text always last - 24 bytes on a
// 64-bit machine
typedef struct { int len; int chars; int maxSize; uint8_t owned; uint8_t encoding; uint8_t unit; char* data; } fusion_string;
// One character: any Unicode code point - or one byte when the project uses ascii encoding
#ifdef FUSION_ASCII
typedef unsigned char fusion_char;
#else
typedef uint32_t fusion_char;
#endif
// Text written in the source: never freed, costs nothing at run time. FUSION_STR is for
// ASCII text; FUSION_STRU gives the character count of non-ASCII text
#define FUSION_STR(lit) ((fusion_string){.data = (char*)(lit), .len = (int)(sizeof(lit) - 1), .chars = (int)(sizeof(lit) - 1)})
#define FUSION_STRU(lit, n) ((fusion_string){.data = (char*)(lit), .len = (int)(sizeof(lit) - 1), .chars = (n)})
// A branch taken rarely - a List of your own behind a List (33.3d2): Fusion's own stays the fast path
#define FUSION_UNLIKELY(x) __builtin_expect(!!(x), 0)
#define FUSION_LIKELY(x) __builtin_expect(!!(x), 1)

#ifdef FUSION_LEAK_CHECK
static void** fusion_live = NULL;
static int fusion_live_count = 0, fusion_live_cap = 0, fusion_leak_ready = 0, fusion_leak_skip = 0;
static int fusion_objects_live = 0;   // class objects made and not yet freed (Task 32.10b)
#define FUSION_OBJECT_MADE() (fusion_objects_live++)
#define FUSION_OBJECT_FREED() (fusion_objects_live--)
static inline void fusion_leak_report(void) {
    if (fusion_objects_live > 0 && !fusion_leak_skip) {
        fflush(stdout);
        fprintf(stderr, "FUSION LEAK CHECK: %d object(s) were never freed\n", fusion_objects_live);
        _Exit(5);
    }
    if (fusion_live_count > 0 && !fusion_leak_skip) {
        fflush(stdout);
        fprintf(stderr, "FUSION LEAK CHECK: %d string(s) were never freed\n", fusion_live_count);
        _Exit(3);
    }
}
#else
#define FUSION_OBJECT_MADE() ((void)0)
#define FUSION_OBJECT_FREED() ((void)0)
... (truncated)
```

### arrays_demo

**Status:** [OK] All Checks Passed

**Output:**
```
=== Fusion Arrays Demo ===

First score: 10
Updated first score: 99
Number of scores: 5

Buffer: 1.500000, 2.500000, 0.000000

Sum of [10, 20, 30, 40, 50] = 150

All array tests passed!
```

**Expected:**
```
First score: 10
Updated first score: 99
Number of scores: 5
Sum of [10, 20, 30, 40, 50] = 150
All array tests passed!```

**Generated C Code (first 50 lines):**
```c
#include <math.h>
#include <stdarg.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

// ---- Fusion runtime: strings and run-time errors (Task 18.3.1) ----
// A string is UTF-8 text: `len` bytes holding `chars` characters (Task 18.3.2b). For plain
// ASCII text chars == len, and indexing needs no scanning. One struct for every string (Task 71, D.293, D.294):
// maxSize - the limit on the text its variable holds, in its unit (0: none); encoding - 0 the project's, else an
// Encoding's value + 1; unit - 0 the project's, else a SizeUnit value + 1 (71.1d); the text always last - 24 bytes on a
// 64-bit machine
typedef struct { int len; int chars; int maxSize; uint8_t owned; uint8_t encoding; uint8_t unit; char* data; } fusion_string;
// One character: any Unicode code point - or one byte when the project uses ascii encoding
#ifdef FUSION_ASCII
typedef unsigned char fusion_char;
#else
typedef uint32_t fusion_char;
#endif
// Text written in the source: never freed, costs nothing at run time. FUSION_STR is for
// ASCII text; FUSION_STRU gives the character count of non-ASCII text
#define FUSION_STR(lit) ((fusion_string){.data = (char*)(lit), .len = (int)(sizeof(lit) - 1), .chars = (int)(sizeof(lit) - 1)})
#define FUSION_STRU(lit, n) ((fusion_string){.data = (char*)(lit), .len = (int)(sizeof(lit) - 1), .chars = (n)})
// A branch taken rarely - a List of your own behind a List (33.3d2): Fusion's own stays the fast path
#define FUSION_UNLIKELY(x) __builtin_expect(!!(x), 0)
#define FUSION_LIKELY(x) __builtin_expect(!!(x), 1)

#ifdef FUSION_LEAK_CHECK
static void** fusion_live = NULL;
static int fusion_live_count = 0, fusion_live_cap = 0, fusion_leak_ready = 0, fusion_leak_skip = 0;
static int fusion_objects_live = 0;   // class objects made and not yet freed (Task 32.10b)
#define FUSION_OBJECT_MADE() (fusion_objects_live++)
#define FUSION_OBJECT_FREED() (fusion_objects_live--)
static inline void fusion_leak_report(void) {
    if (fusion_objects_live > 0 && !fusion_leak_skip) {
        fflush(stdout);
        fprintf(stderr, "FUSION LEAK CHECK: %d object(s) were never freed\n", fusion_objects_live);
        _Exit(5);
    }
    if (fusion_live_count > 0 && !fusion_leak_skip) {
        fflush(stdout);
        fprintf(stderr, "FUSION LEAK CHECK: %d string(s) were never freed\n", fusion_live_count);
        _Exit(3);
    }
}
#else
#define FUSION_OBJECT_MADE() ((void)0)
#define FUSION_OBJECT_FREED() ((void)0)
... (truncated)
```

### sum_array

**Status:** [OK] All Checks Passed

**Output:**
```
Sum of 1 to 10: 55
```

**Expected:**
```
Sum of 1 to 10: 55```

**Generated C Code (first 50 lines):**
```c
#include <math.h>
#include <stdarg.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

// ---- Fusion runtime: strings and run-time errors (Task 18.3.1) ----
// A string is UTF-8 text: `len` bytes holding `chars` characters (Task 18.3.2b). For plain
// ASCII text chars == len, and indexing needs no scanning. One struct for every string (Task 71, D.293, D.294):
// maxSize - the limit on the text its variable holds, in its unit (0: none); encoding - 0 the project's, else an
// Encoding's value + 1; unit - 0 the project's, else a SizeUnit value + 1 (71.1d); the text always last - 24 bytes on a
// 64-bit machine
typedef struct { int len; int chars; int maxSize; uint8_t owned; uint8_t encoding; uint8_t unit; char* data; } fusion_string;
// One character: any Unicode code point - or one byte when the project uses ascii encoding
#ifdef FUSION_ASCII
typedef unsigned char fusion_char;
#else
typedef uint32_t fusion_char;
#endif
// Text written in the source: never freed, costs nothing at run time. FUSION_STR is for
// ASCII text; FUSION_STRU gives the character count of non-ASCII text
#define FUSION_STR(lit) ((fusion_string){.data = (char*)(lit), .len = (int)(sizeof(lit) - 1), .chars = (int)(sizeof(lit) - 1)})
#define FUSION_STRU(lit, n) ((fusion_string){.data = (char*)(lit), .len = (int)(sizeof(lit) - 1), .chars = (n)})
// A branch taken rarely - a List of your own behind a List (33.3d2): Fusion's own stays the fast path
#define FUSION_UNLIKELY(x) __builtin_expect(!!(x), 0)
#define FUSION_LIKELY(x) __builtin_expect(!!(x), 1)

#ifdef FUSION_LEAK_CHECK
static void** fusion_live = NULL;
static int fusion_live_count = 0, fusion_live_cap = 0, fusion_leak_ready = 0, fusion_leak_skip = 0;
static int fusion_objects_live = 0;   // class objects made and not yet freed (Task 32.10b)
#define FUSION_OBJECT_MADE() (fusion_objects_live++)
#define FUSION_OBJECT_FREED() (fusion_objects_live--)
static inline void fusion_leak_report(void) {
    if (fusion_objects_live > 0 && !fusion_leak_skip) {
        fflush(stdout);
        fprintf(stderr, "FUSION LEAK CHECK: %d object(s) were never freed\n", fusion_objects_live);
        _Exit(5);
    }
    if (fusion_live_count > 0 && !fusion_leak_skip) {
        fflush(stdout);
        fprintf(stderr, "FUSION LEAK CHECK: %d string(s) were never freed\n", fusion_live_count);
        _Exit(3);
    }
}
#else
#define FUSION_OBJECT_MADE() ((void)0)
#define FUSION_OBJECT_FREED() ((void)0)
... (truncated)
```

### order_status

**Status:** [OK] All Checks Passed

**Output:**
```
Allowed: PAID PACKED SHIPPED DELIVERED
order 1001: PAID
order 1002: SHIPPED
order 1003: 'LOST' is not a status - skipped
order 1004: DELIVERED
order 1005: PACKED
order 1006: SHIPPED
fromString: "shipped" is not a value of enum Status
PAID: 1
PACKED: 1
SHIPPED: 2
DELIVERED: 1
```

**Expected:**
```
Allowed: PAID PACKED SHIPPED DELIVERED
order 1002: SHIPPED
order 1003: 'LOST' is not a status - skipped
order 1005: PACKED
fromString: "shipped" is not a value of enum Status
SHIPPED: 2
DELIVERED: 1```

**Generated C Code (first 50 lines):**
```c
#include <math.h>
#include <stdarg.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

// ---- Fusion runtime: strings and run-time errors (Task 18.3.1) ----
// A string is UTF-8 text: `len` bytes holding `chars` characters (Task 18.3.2b). For plain
// ASCII text chars == len, and indexing needs no scanning. One struct for every string (Task 71, D.293, D.294):
// maxSize - the limit on the text its variable holds, in its unit (0: none); encoding - 0 the project's, else an
// Encoding's value + 1; unit - 0 the project's, else a SizeUnit value + 1 (71.1d); the text always last - 24 bytes on a
// 64-bit machine
typedef struct { int len; int chars; int maxSize; uint8_t owned; uint8_t encoding; uint8_t unit; char* data; } fusion_string;
// One character: any Unicode code point - or one byte when the project uses ascii encoding
#ifdef FUSION_ASCII
typedef unsigned char fusion_char;
#else
typedef uint32_t fusion_char;
#endif
// Text written in the source: never freed, costs nothing at run time. FUSION_STR is for
// ASCII text; FUSION_STRU gives the character count of non-ASCII text
#define FUSION_STR(lit) ((fusion_string){.data = (char*)(lit), .len = (int)(sizeof(lit) - 1), .chars = (int)(sizeof(lit) - 1)})
#define FUSION_STRU(lit, n) ((fusion_string){.data = (char*)(lit), .len = (int)(sizeof(lit) - 1), .chars = (n)})
// A branch taken rarely - a List of your own behind a List (33.3d2): Fusion's own stays the fast path
#define FUSION_UNLIKELY(x) __builtin_expect(!!(x), 0)
#define FUSION_LIKELY(x) __builtin_expect(!!(x), 1)

#ifdef FUSION_LEAK_CHECK
static void** fusion_live = NULL;
static int fusion_live_count = 0, fusion_live_cap = 0, fusion_leak_ready = 0, fusion_leak_skip = 0;
static int fusion_objects_live = 0;   // class objects made and not yet freed (Task 32.10b)
#define FUSION_OBJECT_MADE() (fusion_objects_live++)
#define FUSION_OBJECT_FREED() (fusion_objects_live--)
static inline void fusion_leak_report(void) {
    if (fusion_objects_live > 0 && !fusion_leak_skip) {
        fflush(stdout);
        fprintf(stderr, "FUSION LEAK CHECK: %d object(s) were never freed\n", fusion_objects_live);
        _Exit(5);
    }
    if (fusion_live_count > 0 && !fusion_leak_skip) {
        fflush(stdout);
        fprintf(stderr, "FUSION LEAK CHECK: %d string(s) were never freed\n", fusion_live_count);
        _Exit(3);
    }
}
#else
#define FUSION_OBJECT_MADE() ((void)0)
#define FUSION_OBJECT_FREED() ((void)0)
... (truncated)
```

### structs_demo

**Status:** [OK] All Checks Passed

**Output:**
```
a = (3, 4), b = (10, 4)
a + b = (13, 8)
Inside moveRight: x = 103
After moveRight: a.x = 3
Ada: health 75.000000, score 15
Newcomer score: 0, health 100.000000
Dune Messiah is available
Origin: (0, 0)
Named point: (7, 8)
Linus: health 100.000000, score 42
Shifted: (8, 9)
Linus (42) beat Ada (15)
box: max.x = 4, bigger max.x = 40
Blue total 22, first position x = 1
Diagonal ends at (9, 9); team now at x = 2; diagonal(4)[1].y = 4
All struct tests passed!
```

**Expected:**
```
a = (3, 4), b = (10, 4)
a + b = (13, 8)
Inside moveRight: x = 103
After moveRight: a.x = 3
Ada: health 75.000000, score 15
Newcomer score: 0, health 100.000000
Dune Messiah is available
Origin: (0, 0)
Named point: (7, 8)
Linus: health 100.000000, score 42
Shifted: (8, 9)
Linus (42) beat Ada (15)
box: max.x = 4, bigger max.x = 40
Blue total 22, first position x = 1
Diagonal ends at (9, 9); team now at x = 2; diagonal(4)[1].y = 4
All struct tests passed!```

**Generated C Code (first 50 lines):**
```c
#include <math.h>
#include <stdarg.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

// ---- Fusion runtime: strings and run-time errors (Task 18.3.1) ----
// A string is UTF-8 text: `len` bytes holding `chars` characters (Task 18.3.2b). For plain
// ASCII text chars == len, and indexing needs no scanning. One struct for every string (Task 71, D.293, D.294):
// maxSize - the limit on the text its variable holds, in its unit (0: none); encoding - 0 the project's, else an
// Encoding's value + 1; unit - 0 the project's, else a SizeUnit value + 1 (71.1d); the text always last - 24 bytes on a
// 64-bit machine
typedef struct { int len; int chars; int maxSize; uint8_t owned; uint8_t encoding; uint8_t unit; char* data; } fusion_string;
// One character: any Unicode code point - or one byte when the project uses ascii encoding
#ifdef FUSION_ASCII
typedef unsigned char fusion_char;
#else
typedef uint32_t fusion_char;
#endif
// Text written in the source: never freed, costs nothing at run time. FUSION_STR is for
// ASCII text; FUSION_STRU gives the character count of non-ASCII text
#define FUSION_STR(lit) ((fusion_string){.data = (char*)(lit), .len = (int)(sizeof(lit) - 1), .chars = (int)(sizeof(lit) - 1)})
#define FUSION_STRU(lit, n) ((fusion_string){.data = (char*)(lit), .len = (int)(sizeof(lit) - 1), .chars = (n)})
// A branch taken rarely - a List of your own behind a List (33.3d2): Fusion's own stays the fast path
#define FUSION_UNLIKELY(x) __builtin_expect(!!(x), 0)
#define FUSION_LIKELY(x) __builtin_expect(!!(x), 1)

#ifdef FUSION_LEAK_CHECK
static void** fusion_live = NULL;
static int fusion_live_count = 0, fusion_live_cap = 0, fusion_leak_ready = 0, fusion_leak_skip = 0;
static int fusion_objects_live = 0;   // class objects made and not yet freed (Task 32.10b)
#define FUSION_OBJECT_MADE() (fusion_objects_live++)
#define FUSION_OBJECT_FREED() (fusion_objects_live--)
static inline void fusion_leak_report(void) {
    if (fusion_objects_live > 0 && !fusion_leak_skip) {
        fflush(stdout);
        fprintf(stderr, "FUSION LEAK CHECK: %d object(s) were never freed\n", fusion_objects_live);
        _Exit(5);
    }
    if (fusion_live_count > 0 && !fusion_leak_skip) {
        fflush(stdout);
        fprintf(stderr, "FUSION LEAK CHECK: %d string(s) were never freed\n", fusion_live_count);
        _Exit(3);
    }
}
#else
#define FUSION_OBJECT_MADE() ((void)0)
#define FUSION_OBJECT_FREED() ((void)0)
... (truncated)
```

### classes_demo

**Status:** [OK] All Checks Passed

**Output:**
```
Dune (book): 2.00 for 14 days
Alien (film), 117 min: 3.50 for 7 days
Tetris (game): 5.00 for 14 days
total 10.50
lent for 7 days
Alien runs 117 minutes
a Film is not a Game
Media.Game
Hall row 2: Dune
classic: the List has it already (noDuplicates)
2 tags
```

**Expected:**
```
Dune (book): 2.00 for 14 days
Alien (film), 117 min: 3.50 for 7 days
Tetris (game): 5.00 for 14 days
total 10.50
lent for 7 days
Alien runs 117 minutes
a Film is not a Game
Media.Game
Hall row 2: Dune
classic: the List has it already (noDuplicates)
2 tags```

**Generated C Code (first 50 lines):**
```c
#pragma GCC diagnostic ignored "-Wincompatible-pointer-types"
#include <math.h>
#include <stdarg.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

// ---- Fusion runtime: strings and run-time errors (Task 18.3.1) ----
// A string is UTF-8 text: `len` bytes holding `chars` characters (Task 18.3.2b). For plain
// ASCII text chars == len, and indexing needs no scanning. One struct for every string (Task 71, D.293, D.294):
// maxSize - the limit on the text its variable holds, in its unit (0: none); encoding - 0 the project's, else an
// Encoding's value + 1; unit - 0 the project's, else a SizeUnit value + 1 (71.1d); the text always last - 24 bytes on a
// 64-bit machine
typedef struct { int len; int chars; int maxSize; uint8_t owned; uint8_t encoding; uint8_t unit; char* data; } fusion_string;
// One character: any Unicode code point - or one byte when the project uses ascii encoding
#ifdef FUSION_ASCII
typedef unsigned char fusion_char;
#else
typedef uint32_t fusion_char;
#endif
// Text written in the source: never freed, costs nothing at run time. FUSION_STR is for
// ASCII text; FUSION_STRU gives the character count of non-ASCII text
#define FUSION_STR(lit) ((fusion_string){.data = (char*)(lit), .len = (int)(sizeof(lit) - 1), .chars = (int)(sizeof(lit) - 1)})
#define FUSION_STRU(lit, n) ((fusion_string){.data = (char*)(lit), .len = (int)(sizeof(lit) - 1), .chars = (n)})
// A branch taken rarely - a List of your own behind a List (33.3d2): Fusion's own stays the fast path
#define FUSION_UNLIKELY(x) __builtin_expect(!!(x), 0)
#define FUSION_LIKELY(x) __builtin_expect(!!(x), 1)

#ifdef FUSION_LEAK_CHECK
static void** fusion_live = NULL;
static int fusion_live_count = 0, fusion_live_cap = 0, fusion_leak_ready = 0, fusion_leak_skip = 0;
static int fusion_objects_live = 0;   // class objects made and not yet freed (Task 32.10b)
#define FUSION_OBJECT_MADE() (fusion_objects_live++)
#define FUSION_OBJECT_FREED() (fusion_objects_live--)
static inline void fusion_leak_report(void) {
    if (fusion_objects_live > 0 && !fusion_leak_skip) {
        fflush(stdout);
        fprintf(stderr, "FUSION LEAK CHECK: %d object(s) were never freed\n", fusion_objects_live);
        _Exit(5);
    }
    if (fusion_live_count > 0 && !fusion_leak_skip) {
        fflush(stdout);
        fprintf(stderr, "FUSION LEAK CHECK: %d string(s) were never freed\n", fusion_live_count);
        _Exit(3);
    }
}
#else
#define FUSION_OBJECT_MADE() ((void)0)
... (truncated)
```

### generics_demo

**Status:** [OK] All Checks Passed

**Output:**
```
bolt (2); gear (15); 
1 1
gear costs 15
2 15 24
2.250000
  bolt
  2
  true
```

**Expected:**
```
bolt (2); gear (15); 
1 1
gear costs 15
2 15 24
2.250000
  bolt
  2
  true```

**Generated C Code (first 50 lines):**
```c
#pragma GCC diagnostic ignored "-Wincompatible-pointer-types"
#include <math.h>
#include <stdarg.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

// ---- Fusion runtime: strings and run-time errors (Task 18.3.1) ----
// A string is UTF-8 text: `len` bytes holding `chars` characters (Task 18.3.2b). For plain
// ASCII text chars == len, and indexing needs no scanning. One struct for every string (Task 71, D.293, D.294):
// maxSize - the limit on the text its variable holds, in its unit (0: none); encoding - 0 the project's, else an
// Encoding's value + 1; unit - 0 the project's, else a SizeUnit value + 1 (71.1d); the text always last - 24 bytes on a
// 64-bit machine
typedef struct { int len; int chars; int maxSize; uint8_t owned; uint8_t encoding; uint8_t unit; char* data; } fusion_string;
// One character: any Unicode code point - or one byte when the project uses ascii encoding
#ifdef FUSION_ASCII
typedef unsigned char fusion_char;
#else
typedef uint32_t fusion_char;
#endif
// Text written in the source: never freed, costs nothing at run time. FUSION_STR is for
// ASCII text; FUSION_STRU gives the character count of non-ASCII text
#define FUSION_STR(lit) ((fusion_string){.data = (char*)(lit), .len = (int)(sizeof(lit) - 1), .chars = (int)(sizeof(lit) - 1)})
#define FUSION_STRU(lit, n) ((fusion_string){.data = (char*)(lit), .len = (int)(sizeof(lit) - 1), .chars = (n)})
// A branch taken rarely - a List of your own behind a List (33.3d2): Fusion's own stays the fast path
#define FUSION_UNLIKELY(x) __builtin_expect(!!(x), 0)
#define FUSION_LIKELY(x) __builtin_expect(!!(x), 1)

#ifdef FUSION_LEAK_CHECK
static void** fusion_live = NULL;
static int fusion_live_count = 0, fusion_live_cap = 0, fusion_leak_ready = 0, fusion_leak_skip = 0;
static int fusion_objects_live = 0;   // class objects made and not yet freed (Task 32.10b)
#define FUSION_OBJECT_MADE() (fusion_objects_live++)
#define FUSION_OBJECT_FREED() (fusion_objects_live--)
static inline void fusion_leak_report(void) {
    if (fusion_objects_live > 0 && !fusion_leak_skip) {
        fflush(stdout);
        fprintf(stderr, "FUSION LEAK CHECK: %d object(s) were never freed\n", fusion_objects_live);
        _Exit(5);
    }
    if (fusion_live_count > 0 && !fusion_leak_skip) {
        fflush(stdout);
        fprintf(stderr, "FUSION LEAK CHECK: %d string(s) were never freed\n", fusion_live_count);
        _Exit(3);
    }
}
#else
#define FUSION_OBJECT_MADE() ((void)0)
... (truncated)
```

### errors_demo

**Status:** [OK] All Checks Passed

**Output:**
```
width = 80
height = 24
skip (1): Not 'name=value': depth
skip (2): A setting needs a name - '=5'
skip: NumberFormatError: '12x' is not a whole number (check with isInt first)
total: 3
total failed: NumberFormatError: 'oops' is not a whole number (check with isInt first)
totals done
FileNotFoundError: no_such_settings.txt
DivideByZeroError: 10 / 0: division by zero
all handled
```

**Expected:**
```
width = 80
height = 24
skip (1): Not 'name=value': depth
skip (2): A setting needs a name - '=5'
skip: NumberFormatError: '12x' is not a whole number (check with isInt first)
total: 3
total failed: NumberFormatError: 'oops' is not a whole number (check with isInt first)
totals done
FileNotFoundError: no_such_settings.txt
DivideByZeroError: 10 / 0: division by zero
all handled```

**Generated C Code (first 50 lines):**
```c
#include <math.h>
#include <stdarg.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

// ---- Fusion runtime: strings and run-time errors (Task 18.3.1) ----
// A string is UTF-8 text: `len` bytes holding `chars` characters (Task 18.3.2b). For plain
// ASCII text chars == len, and indexing needs no scanning. One struct for every string (Task 71, D.293, D.294):
// maxSize - the limit on the text its variable holds, in its unit (0: none); encoding - 0 the project's, else an
// Encoding's value + 1; unit - 0 the project's, else a SizeUnit value + 1 (71.1d); the text always last - 24 bytes on a
// 64-bit machine
typedef struct { int len; int chars; int maxSize; uint8_t owned; uint8_t encoding; uint8_t unit; char* data; } fusion_string;
// One character: any Unicode code point - or one byte when the project uses ascii encoding
#ifdef FUSION_ASCII
typedef unsigned char fusion_char;
#else
typedef uint32_t fusion_char;
#endif
// Text written in the source: never freed, costs nothing at run time. FUSION_STR is for
// ASCII text; FUSION_STRU gives the character count of non-ASCII text
#define FUSION_STR(lit) ((fusion_string){.data = (char*)(lit), .len = (int)(sizeof(lit) - 1), .chars = (int)(sizeof(lit) - 1)})
#define FUSION_STRU(lit, n) ((fusion_string){.data = (char*)(lit), .len = (int)(sizeof(lit) - 1), .chars = (n)})
// A branch taken rarely - a List of your own behind a List (33.3d2): Fusion's own stays the fast path
#define FUSION_UNLIKELY(x) __builtin_expect(!!(x), 0)
#define FUSION_LIKELY(x) __builtin_expect(!!(x), 1)

#ifdef FUSION_LEAK_CHECK
static void** fusion_live = NULL;
static int fusion_live_count = 0, fusion_live_cap = 0, fusion_leak_ready = 0, fusion_leak_skip = 0;
static int fusion_objects_live = 0;   // class objects made and not yet freed (Task 32.10b)
#define FUSION_OBJECT_MADE() (fusion_objects_live++)
#define FUSION_OBJECT_FREED() (fusion_objects_live--)
static inline void fusion_leak_report(void) {
    if (fusion_objects_live > 0 && !fusion_leak_skip) {
        fflush(stdout);
        fprintf(stderr, "FUSION LEAK CHECK: %d object(s) were never freed\n", fusion_objects_live);
        _Exit(5);
    }
    if (fusion_live_count > 0 && !fusion_leak_skip) {
        fflush(stdout);
        fprintf(stderr, "FUSION LEAK CHECK: %d string(s) were never freed\n", fusion_live_count);
        _Exit(3);
    }
}
#else
#define FUSION_OBJECT_MADE() ((void)0)
#define FUSION_OBJECT_FREED() ((void)0)
... (truncated)
```

### expressions

**Status:** [OK] All Checks Passed

**Output:**
```
2 + 3 * 4 = 14   (2 + (3 * 4))
(2 + 3) * 4 = 20   ((2 + 3) * 4)
100 / 5 / 2 - 1 = 9   (((100 / 5) / 2) - 1)
7 = 7   7
```

**Expected:**
```
2 + 3 * 4 = 14   (2 + (3 * 4))
(2 + 3) * 4 = 20   ((2 + 3) * 4)
100 / 5 / 2 - 1 = 9   (((100 / 5) / 2) - 1)
7 = 7   7```

**Generated C Code (first 50 lines):**
```c
#include <math.h>
#include <stdarg.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

// ---- Fusion runtime: strings and run-time errors (Task 18.3.1) ----
// A string is UTF-8 text: `len` bytes holding `chars` characters (Task 18.3.2b). For plain
// ASCII text chars == len, and indexing needs no scanning. One struct for every string (Task 71, D.293, D.294):
// maxSize - the limit on the text its variable holds, in its unit (0: none); encoding - 0 the project's, else an
// Encoding's value + 1; unit - 0 the project's, else a SizeUnit value + 1 (71.1d); the text always last - 24 bytes on a
// 64-bit machine
typedef struct { int len; int chars; int maxSize; uint8_t owned; uint8_t encoding; uint8_t unit; char* data; } fusion_string;
// One character: any Unicode code point - or one byte when the project uses ascii encoding
#ifdef FUSION_ASCII
typedef unsigned char fusion_char;
#else
typedef uint32_t fusion_char;
#endif
// Text written in the source: never freed, costs nothing at run time. FUSION_STR is for
// ASCII text; FUSION_STRU gives the character count of non-ASCII text
#define FUSION_STR(lit) ((fusion_string){.data = (char*)(lit), .len = (int)(sizeof(lit) - 1), .chars = (int)(sizeof(lit) - 1)})
#define FUSION_STRU(lit, n) ((fusion_string){.data = (char*)(lit), .len = (int)(sizeof(lit) - 1), .chars = (n)})
// A branch taken rarely - a List of your own behind a List (33.3d2): Fusion's own stays the fast path
#define FUSION_UNLIKELY(x) __builtin_expect(!!(x), 0)
#define FUSION_LIKELY(x) __builtin_expect(!!(x), 1)

#ifdef FUSION_LEAK_CHECK
static void** fusion_live = NULL;
static int fusion_live_count = 0, fusion_live_cap = 0, fusion_leak_ready = 0, fusion_leak_skip = 0;
static int fusion_objects_live = 0;   // class objects made and not yet freed (Task 32.10b)
#define FUSION_OBJECT_MADE() (fusion_objects_live++)
#define FUSION_OBJECT_FREED() (fusion_objects_live--)
static inline void fusion_leak_report(void) {
    if (fusion_objects_live > 0 && !fusion_leak_skip) {
        fflush(stdout);
        fprintf(stderr, "FUSION LEAK CHECK: %d object(s) were never freed\n", fusion_objects_live);
        _Exit(5);
    }
    if (fusion_live_count > 0 && !fusion_leak_skip) {
        fflush(stdout);
        fprintf(stderr, "FUSION LEAK CHECK: %d string(s) were never freed\n", fusion_live_count);
        _Exit(3);
    }
}
#else
#define FUSION_OBJECT_MADE() ((void)0)
#define FUSION_OBJECT_FREED() ((void)0)
... (truncated)
```

### notations

**Status:** [OK] All Checks Passed

**Output:**
```
Door Closed: open -> Open
Door Closed: lock -> Locked
Door Open: close -> Closed
stop Cape Town
stop Worcester
stop Beaufort West
charge sales 35
12 chairs on the back shelf
4 lamps on the front shelf
16 items
1 to 2
3 to 4
cafe
```

**Expected:**
```
Door Closed: open -> Open
Door Closed: lock -> Locked
Door Open: close -> Closed
stop Cape Town
stop Worcester
stop Beaufort West
charge sales 35
12 chairs on the back shelf
4 lamps on the front shelf
16 items
1 to 2
3 to 4
cafe```

**Generated C Code (first 50 lines):**
```c
#include <math.h>
#include <stdarg.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

// ---- Fusion runtime: strings and run-time errors (Task 18.3.1) ----
// A string is UTF-8 text: `len` bytes holding `chars` characters (Task 18.3.2b). For plain
// ASCII text chars == len, and indexing needs no scanning. One struct for every string (Task 71, D.293, D.294):
// maxSize - the limit on the text its variable holds, in its unit (0: none); encoding - 0 the project's, else an
// Encoding's value + 1; unit - 0 the project's, else a SizeUnit value + 1 (71.1d); the text always last - 24 bytes on a
// 64-bit machine
typedef struct { int len; int chars; int maxSize; uint8_t owned; uint8_t encoding; uint8_t unit; char* data; } fusion_string;
// One character: any Unicode code point - or one byte when the project uses ascii encoding
#ifdef FUSION_ASCII
typedef unsigned char fusion_char;
#else
typedef uint32_t fusion_char;
#endif
// Text written in the source: never freed, costs nothing at run time. FUSION_STR is for
// ASCII text; FUSION_STRU gives the character count of non-ASCII text
#define FUSION_STR(lit) ((fusion_string){.data = (char*)(lit), .len = (int)(sizeof(lit) - 1), .chars = (int)(sizeof(lit) - 1)})
#define FUSION_STRU(lit, n) ((fusion_string){.data = (char*)(lit), .len = (int)(sizeof(lit) - 1), .chars = (n)})
// A branch taken rarely - a List of your own behind a List (33.3d2): Fusion's own stays the fast path
#define FUSION_UNLIKELY(x) __builtin_expect(!!(x), 0)
#define FUSION_LIKELY(x) __builtin_expect(!!(x), 1)

#ifdef FUSION_LEAK_CHECK
static void** fusion_live = NULL;
static int fusion_live_count = 0, fusion_live_cap = 0, fusion_leak_ready = 0, fusion_leak_skip = 0;
static int fusion_objects_live = 0;   // class objects made and not yet freed (Task 32.10b)
#define FUSION_OBJECT_MADE() (fusion_objects_live++)
#define FUSION_OBJECT_FREED() (fusion_objects_live--)
static inline void fusion_leak_report(void) {
    if (fusion_objects_live > 0 && !fusion_leak_skip) {
        fflush(stdout);
        fprintf(stderr, "FUSION LEAK CHECK: %d object(s) were never freed\n", fusion_objects_live);
        _Exit(5);
    }
    if (fusion_live_count > 0 && !fusion_leak_skip) {
        fflush(stdout);
        fprintf(stderr, "FUSION LEAK CHECK: %d string(s) were never freed\n", fusion_live_count);
        _Exit(3);
    }
}
#else
#define FUSION_OBJECT_MADE() ((void)0)
#define FUSION_OBJECT_FREED() ((void)0)
... (truncated)
```

### pricing

**Status:** [OK] All Checks Passed

**Output:**
```
10% over 1000 saves 150
5% over 200 saves 75
15% over 5000 saves 0
sale:
  debit  cash 1350
  credit sales 1350
balances: true - debits 1350, read straight from the public field
rent:
  debit  rent 12000
  credit bank 12000
balances: true - debits 12000, credits 12000
stock:
  debit  stock 800
  credit supplier 800
balances: true - debits 800, credits 800
```

**Expected:**
```
10% over 1000 saves 150
5% over 200 saves 75
15% over 5000 saves 0
sale:
  debit  cash 1350
  credit sales 1350
balances: true - debits 1350, read straight from the public field
rent:
  debit  rent 12000
  credit bank 12000
balances: true - debits 12000, credits 12000
stock:
  debit  stock 800
  credit supplier 800
balances: true - debits 800, credits 800```

**Generated C Code (first 50 lines):**
```c
#include <math.h>
#include <stdarg.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

// ---- Fusion runtime: strings and run-time errors (Task 18.3.1) ----
// A string is UTF-8 text: `len` bytes holding `chars` characters (Task 18.3.2b). For plain
// ASCII text chars == len, and indexing needs no scanning. One struct for every string (Task 71, D.293, D.294):
// maxSize - the limit on the text its variable holds, in its unit (0: none); encoding - 0 the project's, else an
// Encoding's value + 1; unit - 0 the project's, else a SizeUnit value + 1 (71.1d); the text always last - 24 bytes on a
// 64-bit machine
typedef struct { int len; int chars; int maxSize; uint8_t owned; uint8_t encoding; uint8_t unit; char* data; } fusion_string;
// One character: any Unicode code point - or one byte when the project uses ascii encoding
#ifdef FUSION_ASCII
typedef unsigned char fusion_char;
#else
typedef uint32_t fusion_char;
#endif
// Text written in the source: never freed, costs nothing at run time. FUSION_STR is for
// ASCII text; FUSION_STRU gives the character count of non-ASCII text
#define FUSION_STR(lit) ((fusion_string){.data = (char*)(lit), .len = (int)(sizeof(lit) - 1), .chars = (int)(sizeof(lit) - 1)})
#define FUSION_STRU(lit, n) ((fusion_string){.data = (char*)(lit), .len = (int)(sizeof(lit) - 1), .chars = (n)})
// A branch taken rarely - a List of your own behind a List (33.3d2): Fusion's own stays the fast path
#define FUSION_UNLIKELY(x) __builtin_expect(!!(x), 0)
#define FUSION_LIKELY(x) __builtin_expect(!!(x), 1)

#ifdef FUSION_LEAK_CHECK
static void** fusion_live = NULL;
static int fusion_live_count = 0, fusion_live_cap = 0, fusion_leak_ready = 0, fusion_leak_skip = 0;
static int fusion_objects_live = 0;   // class objects made and not yet freed (Task 32.10b)
#define FUSION_OBJECT_MADE() (fusion_objects_live++)
#define FUSION_OBJECT_FREED() (fusion_objects_live--)
static inline void fusion_leak_report(void) {
    if (fusion_objects_live > 0 && !fusion_leak_skip) {
        fflush(stdout);
        fprintf(stderr, "FUSION LEAK CHECK: %d object(s) were never freed\n", fusion_objects_live);
        _Exit(5);
    }
    if (fusion_live_count > 0 && !fusion_leak_skip) {
        fflush(stdout);
        fprintf(stderr, "FUSION LEAK CHECK: %d string(s) were never freed\n", fusion_live_count);
        _Exit(3);
    }
}
#else
#define FUSION_OBJECT_MADE() ((void)0)
#define FUSION_OBJECT_FREED() ((void)0)
... (truncated)
```

### rules

**Status:** [OK] All Checks Passed

**Output:**
```
0 kg to ZA: 50
0 kg to UK: 120
4 kg to ZA: 90
4 kg to UK: 300
pay -> Paid
Order: no move on 'ship' from 'Paid'
stock in
ship -> Shipped
deliver -> Delivered
Order: no move on 'refund' from 'Delivered'
Return: 'Asked' moves on 'accept' to 'Acepted' - no such state
```

**Expected:**
```
0 kg to ZA: 50
0 kg to UK: 120
4 kg to ZA: 90
4 kg to UK: 300
pay -> Paid
Order: no move on 'ship' from 'Paid'
stock in
ship -> Shipped
deliver -> Delivered
Order: no move on 'refund' from 'Delivered'
Return: 'Asked' moves on 'accept' to 'Acepted' - no such state```

**Generated C Code (first 50 lines):**
```c
#include <math.h>
#include <stdarg.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

// ---- Fusion runtime: strings and run-time errors (Task 18.3.1) ----
// A string is UTF-8 text: `len` bytes holding `chars` characters (Task 18.3.2b). For plain
// ASCII text chars == len, and indexing needs no scanning. One struct for every string (Task 71, D.293, D.294):
// maxSize - the limit on the text its variable holds, in its unit (0: none); encoding - 0 the project's, else an
// Encoding's value + 1; unit - 0 the project's, else a SizeUnit value + 1 (71.1d); the text always last - 24 bytes on a
// 64-bit machine
typedef struct { int len; int chars; int maxSize; uint8_t owned; uint8_t encoding; uint8_t unit; char* data; } fusion_string;
// One character: any Unicode code point - or one byte when the project uses ascii encoding
#ifdef FUSION_ASCII
typedef unsigned char fusion_char;
#else
typedef uint32_t fusion_char;
#endif
// Text written in the source: never freed, costs nothing at run time. FUSION_STR is for
// ASCII text; FUSION_STRU gives the character count of non-ASCII text
#define FUSION_STR(lit) ((fusion_string){.data = (char*)(lit), .len = (int)(sizeof(lit) - 1), .chars = (int)(sizeof(lit) - 1)})
#define FUSION_STRU(lit, n) ((fusion_string){.data = (char*)(lit), .len = (int)(sizeof(lit) - 1), .chars = (n)})
// A branch taken rarely - a List of your own behind a List (33.3d2): Fusion's own stays the fast path
#define FUSION_UNLIKELY(x) __builtin_expect(!!(x), 0)
#define FUSION_LIKELY(x) __builtin_expect(!!(x), 1)

#ifdef FUSION_LEAK_CHECK
static void** fusion_live = NULL;
static int fusion_live_count = 0, fusion_live_cap = 0, fusion_leak_ready = 0, fusion_leak_skip = 0;
static int fusion_objects_live = 0;   // class objects made and not yet freed (Task 32.10b)
#define FUSION_OBJECT_MADE() (fusion_objects_live++)
#define FUSION_OBJECT_FREED() (fusion_objects_live--)
static inline void fusion_leak_report(void) {
    if (fusion_objects_live > 0 && !fusion_leak_skip) {
        fflush(stdout);
        fprintf(stderr, "FUSION LEAK CHECK: %d object(s) were never freed\n", fusion_objects_live);
        _Exit(5);
    }
    if (fusion_live_count > 0 && !fusion_leak_skip) {
        fflush(stdout);
        fprintf(stderr, "FUSION LEAK CHECK: %d string(s) were never freed\n", fusion_live_count);
        _Exit(3);
    }
}
#else
#define FUSION_OBJECT_MADE() ((void)0)
#define FUSION_OBJECT_FREED() ((void)0)
... (truncated)
```

### shapes

**Status:** [OK] All Checks Passed

**Output:**
```
floor 16, wall 6, roof 6
total 28 m2
```

**Expected:**
```
floor 16, wall 6, roof 6
total 28 m2```

**Generated C Code (first 50 lines):**
```c
#include <math.h>
#include <stdarg.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

// ---- Fusion runtime: strings and run-time errors (Task 18.3.1) ----
// A string is UTF-8 text: `len` bytes holding `chars` characters (Task 18.3.2b). For plain
// ASCII text chars == len, and indexing needs no scanning. One struct for every string (Task 71, D.293, D.294):
// maxSize - the limit on the text its variable holds, in its unit (0: none); encoding - 0 the project's, else an
// Encoding's value + 1; unit - 0 the project's, else a SizeUnit value + 1 (71.1d); the text always last - 24 bytes on a
// 64-bit machine
typedef struct { int len; int chars; int maxSize; uint8_t owned; uint8_t encoding; uint8_t unit; char* data; } fusion_string;
// One character: any Unicode code point - or one byte when the project uses ascii encoding
#ifdef FUSION_ASCII
typedef unsigned char fusion_char;
#else
typedef uint32_t fusion_char;
#endif
// Text written in the source: never freed, costs nothing at run time. FUSION_STR is for
// ASCII text; FUSION_STRU gives the character count of non-ASCII text
#define FUSION_STR(lit) ((fusion_string){.data = (char*)(lit), .len = (int)(sizeof(lit) - 1), .chars = (int)(sizeof(lit) - 1)})
#define FUSION_STRU(lit, n) ((fusion_string){.data = (char*)(lit), .len = (int)(sizeof(lit) - 1), .chars = (n)})
// A branch taken rarely - a List of your own behind a List (33.3d2): Fusion's own stays the fast path
#define FUSION_UNLIKELY(x) __builtin_expect(!!(x), 0)
#define FUSION_LIKELY(x) __builtin_expect(!!(x), 1)

#ifdef FUSION_LEAK_CHECK
static void** fusion_live = NULL;
static int fusion_live_count = 0, fusion_live_cap = 0, fusion_leak_ready = 0, fusion_leak_skip = 0;
static int fusion_objects_live = 0;   // class objects made and not yet freed (Task 32.10b)
#define FUSION_OBJECT_MADE() (fusion_objects_live++)
#define FUSION_OBJECT_FREED() (fusion_objects_live--)
static inline void fusion_leak_report(void) {
    if (fusion_objects_live > 0 && !fusion_leak_skip) {
        fflush(stdout);
        fprintf(stderr, "FUSION LEAK CHECK: %d object(s) were never freed\n", fusion_objects_live);
        _Exit(5);
    }
    if (fusion_live_count > 0 && !fusion_leak_skip) {
        fflush(stdout);
        fprintf(stderr, "FUSION LEAK CHECK: %d string(s) were never freed\n", fusion_live_count);
        _Exit(3);
    }
}
#else
#define FUSION_OBJECT_MADE() ((void)0)
#define FUSION_OBJECT_FREED() ((void)0)
... (truncated)
```

### shop

**Status:** [OK] All Checks Passed

**Output:**
```
Receipt
-------
Coffee beans.. R 12.99
Mug........... R 8.50
Filters....... R 3.99
-------
Subtotal...... R 25.48
Total + VAT... R 29.30
```

**Expected:**
```
Receipt
-------
Coffee beans.. R 12.99
Mug........... R 8.50
Filters....... R 3.99
-------
Subtotal...... R 25.48
Total + VAT... R 29.30```

**Generated C Code (first 50 lines):**
```c
#include <math.h>
#include <stdarg.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

// ---- Fusion runtime: strings and run-time errors (Task 18.3.1) ----
// A string is UTF-8 text: `len` bytes holding `chars` characters (Task 18.3.2b). For plain
// ASCII text chars == len, and indexing needs no scanning. One struct for every string (Task 71, D.293, D.294):
// maxSize - the limit on the text its variable holds, in its unit (0: none); encoding - 0 the project's, else an
// Encoding's value + 1; unit - 0 the project's, else a SizeUnit value + 1 (71.1d); the text always last - 24 bytes on a
// 64-bit machine
typedef struct { int len; int chars; int maxSize; uint8_t owned; uint8_t encoding; uint8_t unit; char* data; } fusion_string;
// One character: any Unicode code point - or one byte when the project uses ascii encoding
#ifdef FUSION_ASCII
typedef unsigned char fusion_char;
#else
typedef uint32_t fusion_char;
#endif
// Text written in the source: never freed, costs nothing at run time. FUSION_STR is for
// ASCII text; FUSION_STRU gives the character count of non-ASCII text
#define FUSION_STR(lit) ((fusion_string){.data = (char*)(lit), .len = (int)(sizeof(lit) - 1), .chars = (int)(sizeof(lit) - 1)})
#define FUSION_STRU(lit, n) ((fusion_string){.data = (char*)(lit), .len = (int)(sizeof(lit) - 1), .chars = (n)})
// A branch taken rarely - a List of your own behind a List (33.3d2): Fusion's own stays the fast path
#define FUSION_UNLIKELY(x) __builtin_expect(!!(x), 0)
#define FUSION_LIKELY(x) __builtin_expect(!!(x), 1)

#ifdef FUSION_LEAK_CHECK
static void** fusion_live = NULL;
static int fusion_live_count = 0, fusion_live_cap = 0, fusion_leak_ready = 0, fusion_leak_skip = 0;
static int fusion_objects_live = 0;   // class objects made and not yet freed (Task 32.10b)
#define FUSION_OBJECT_MADE() (fusion_objects_live++)
#define FUSION_OBJECT_FREED() (fusion_objects_live--)
static inline void fusion_leak_report(void) {
    if (fusion_objects_live > 0 && !fusion_leak_skip) {
        fflush(stdout);
        fprintf(stderr, "FUSION LEAK CHECK: %d object(s) were never freed\n", fusion_objects_live);
        _Exit(5);
    }
    if (fusion_live_count > 0 && !fusion_leak_skip) {
        fflush(stdout);
        fprintf(stderr, "FUSION LEAK CHECK: %d string(s) were never freed\n", fusion_live_count);
        _Exit(3);
    }
}
#else
#define FUSION_OBJECT_MADE() ((void)0)
#define FUSION_OBJECT_FREED() ((void)0)
... (truncated)
```

### suppliers

**Status:** [OK] All Checks Passed

**Output:**
```
Acme connection to db://stock
the shop's own database
pool of 6
Acme connection to db://orders
the shop's own database
2 Acme connections made
```

**Expected:**
```
Acme connection to db://stock
the shop's own database
pool of 6
Acme connection to db://orders
the shop's own database
2 Acme connections made```

**Generated C Code (first 50 lines):**
```c
#include <math.h>
#include <stdarg.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

// ---- Fusion runtime: strings and run-time errors (Task 18.3.1) ----
// A string is UTF-8 text: `len` bytes holding `chars` characters (Task 18.3.2b). For plain
// ASCII text chars == len, and indexing needs no scanning. One struct for every string (Task 71, D.293, D.294):
// maxSize - the limit on the text its variable holds, in its unit (0: none); encoding - 0 the project's, else an
// Encoding's value + 1; unit - 0 the project's, else a SizeUnit value + 1 (71.1d); the text always last - 24 bytes on a
// 64-bit machine
typedef struct { int len; int chars; int maxSize; uint8_t owned; uint8_t encoding; uint8_t unit; char* data; } fusion_string;
// One character: any Unicode code point - or one byte when the project uses ascii encoding
#ifdef FUSION_ASCII
typedef unsigned char fusion_char;
#else
typedef uint32_t fusion_char;
#endif
// Text written in the source: never freed, costs nothing at run time. FUSION_STR is for
// ASCII text; FUSION_STRU gives the character count of non-ASCII text
#define FUSION_STR(lit) ((fusion_string){.data = (char*)(lit), .len = (int)(sizeof(lit) - 1), .chars = (int)(sizeof(lit) - 1)})
#define FUSION_STRU(lit, n) ((fusion_string){.data = (char*)(lit), .len = (int)(sizeof(lit) - 1), .chars = (n)})
// A branch taken rarely - a List of your own behind a List (33.3d2): Fusion's own stays the fast path
#define FUSION_UNLIKELY(x) __builtin_expect(!!(x), 0)
#define FUSION_LIKELY(x) __builtin_expect(!!(x), 1)

#ifdef FUSION_LEAK_CHECK
static void** fusion_live = NULL;
static int fusion_live_count = 0, fusion_live_cap = 0, fusion_leak_ready = 0, fusion_leak_skip = 0;
static int fusion_objects_live = 0;   // class objects made and not yet freed (Task 32.10b)
#define FUSION_OBJECT_MADE() (fusion_objects_live++)
#define FUSION_OBJECT_FREED() (fusion_objects_live--)
static inline void fusion_leak_report(void) {
    if (fusion_objects_live > 0 && !fusion_leak_skip) {
        fflush(stdout);
        fprintf(stderr, "FUSION LEAK CHECK: %d object(s) were never freed\n", fusion_objects_live);
        _Exit(5);
    }
    if (fusion_live_count > 0 && !fusion_leak_skip) {
        fflush(stdout);
        fprintf(stderr, "FUSION LEAK CHECK: %d string(s) were never freed\n", fusion_live_count);
        _Exit(3);
    }
}
#else
#define FUSION_OBJECT_MADE() ((void)0)
#define FUSION_OBJECT_FREED() ((void)0)
... (truncated)
```

### units

**Status:** [OK] All Checks Passed

**Output:**
```
walk: 850 m
drive: 12.4 km
run: 3 mi
total: 18.078 km
track: 12400 m
the drive is longer
bolt: 40 mm
```

**Expected:**
```
walk: 850 m
drive: 12.4 km
run: 3 mi
total: 18.078 km
track: 12400 m
the drive is longer
bolt: 40 mm```

**Generated C Code (first 50 lines):**
```c
#include <math.h>
#include <stdarg.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

// ---- Fusion runtime: strings and run-time errors (Task 18.3.1) ----
// A string is UTF-8 text: `len` bytes holding `chars` characters (Task 18.3.2b). For plain
// ASCII text chars == len, and indexing needs no scanning. One struct for every string (Task 71, D.293, D.294):
// maxSize - the limit on the text its variable holds, in its unit (0: none); encoding - 0 the project's, else an
// Encoding's value + 1; unit - 0 the project's, else a SizeUnit value + 1 (71.1d); the text always last - 24 bytes on a
// 64-bit machine
typedef struct { int len; int chars; int maxSize; uint8_t owned; uint8_t encoding; uint8_t unit; char* data; } fusion_string;
// One character: any Unicode code point - or one byte when the project uses ascii encoding
#ifdef FUSION_ASCII
typedef unsigned char fusion_char;
#else
typedef uint32_t fusion_char;
#endif
// Text written in the source: never freed, costs nothing at run time. FUSION_STR is for
// ASCII text; FUSION_STRU gives the character count of non-ASCII text
#define FUSION_STR(lit) ((fusion_string){.data = (char*)(lit), .len = (int)(sizeof(lit) - 1), .chars = (int)(sizeof(lit) - 1)})
#define FUSION_STRU(lit, n) ((fusion_string){.data = (char*)(lit), .len = (int)(sizeof(lit) - 1), .chars = (n)})
// A branch taken rarely - a List of your own behind a List (33.3d2): Fusion's own stays the fast path
#define FUSION_UNLIKELY(x) __builtin_expect(!!(x), 0)
#define FUSION_LIKELY(x) __builtin_expect(!!(x), 1)

#ifdef FUSION_LEAK_CHECK
static void** fusion_live = NULL;
static int fusion_live_count = 0, fusion_live_cap = 0, fusion_leak_ready = 0, fusion_leak_skip = 0;
static int fusion_objects_live = 0;   // class objects made and not yet freed (Task 32.10b)
#define FUSION_OBJECT_MADE() (fusion_objects_live++)
#define FUSION_OBJECT_FREED() (fusion_objects_live--)
static inline void fusion_leak_report(void) {
    if (fusion_objects_live > 0 && !fusion_leak_skip) {
        fflush(stdout);
        fprintf(stderr, "FUSION LEAK CHECK: %d object(s) were never freed\n", fusion_objects_live);
        _Exit(5);
    }
    if (fusion_live_count > 0 && !fusion_leak_skip) {
        fflush(stdout);
        fprintf(stderr, "FUSION LEAK CHECK: %d string(s) were never freed\n", fusion_live_count);
        _Exit(3);
    }
}
#else
#define FUSION_OBJECT_MADE() ((void)0)
#define FUSION_OBJECT_FREED() ((void)0)
... (truncated)
```

### versions

**Status:** [OK] All Checks Passed

**Output:**
```
Shop 2.0.1
  Acme Tax 1.4.2
  Ledger 0.3.0-beta
income 2500, tax 375
held: 1.4.2
```

**Expected:**
```
Shop 2.0.1
  Acme Tax 1.4.2
  Ledger 0.3.0-beta
income 2500, tax 375
held: 1.4.2```

**Generated C Code (first 50 lines):**
```c
#include <math.h>
#include <stdarg.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

// ---- Fusion runtime: strings and run-time errors (Task 18.3.1) ----
// A string is UTF-8 text: `len` bytes holding `chars` characters (Task 18.3.2b). For plain
// ASCII text chars == len, and indexing needs no scanning. One struct for every string (Task 71, D.293, D.294):
// maxSize - the limit on the text its variable holds, in its unit (0: none); encoding - 0 the project's, else an
// Encoding's value + 1; unit - 0 the project's, else a SizeUnit value + 1 (71.1d); the text always last - 24 bytes on a
// 64-bit machine
typedef struct { int len; int chars; int maxSize; uint8_t owned; uint8_t encoding; uint8_t unit; char* data; } fusion_string;
// One character: any Unicode code point - or one byte when the project uses ascii encoding
#ifdef FUSION_ASCII
typedef unsigned char fusion_char;
#else
typedef uint32_t fusion_char;
#endif
// Text written in the source: never freed, costs nothing at run time. FUSION_STR is for
// ASCII text; FUSION_STRU gives the character count of non-ASCII text
#define FUSION_STR(lit) ((fusion_string){.data = (char*)(lit), .len = (int)(sizeof(lit) - 1), .chars = (int)(sizeof(lit) - 1)})
#define FUSION_STRU(lit, n) ((fusion_string){.data = (char*)(lit), .len = (int)(sizeof(lit) - 1), .chars = (n)})
// A branch taken rarely - a List of your own behind a List (33.3d2): Fusion's own stays the fast path
#define FUSION_UNLIKELY(x) __builtin_expect(!!(x), 0)
#define FUSION_LIKELY(x) __builtin_expect(!!(x), 1)

#ifdef FUSION_LEAK_CHECK
static void** fusion_live = NULL;
static int fusion_live_count = 0, fusion_live_cap = 0, fusion_leak_ready = 0, fusion_leak_skip = 0;
static int fusion_objects_live = 0;   // class objects made and not yet freed (Task 32.10b)
#define FUSION_OBJECT_MADE() (fusion_objects_live++)
#define FUSION_OBJECT_FREED() (fusion_objects_live--)
static inline void fusion_leak_report(void) {
    if (fusion_objects_live > 0 && !fusion_leak_skip) {
        fflush(stdout);
        fprintf(stderr, "FUSION LEAK CHECK: %d object(s) were never freed\n", fusion_objects_live);
        _Exit(5);
    }
    if (fusion_live_count > 0 && !fusion_leak_skip) {
        fflush(stdout);
        fprintf(stderr, "FUSION LEAK CHECK: %d string(s) were never freed\n", fusion_live_count);
        _Exit(3);
    }
}
#else
#define FUSION_OBJECT_MADE() ((void)0)
#define FUSION_OBJECT_FREED() ((void)0)
... (truncated)
```

### wordcount

**Status:** [OK] All Checks Passed

**Output:**
```
17 words, 10 different
the.....   4
brown...   2
dog.....   2
fox.....   2
quick...   2
```

**Expected:**
```
17 words, 10 different
the.....   4
brown...   2
dog.....   2
fox.....   2
quick...   2```

**Generated C Code (first 50 lines):**
```c
#include <math.h>
#include <stdarg.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

// ---- Fusion runtime: strings and run-time errors (Task 18.3.1) ----
// A string is UTF-8 text: `len` bytes holding `chars` characters (Task 18.3.2b). For plain
// ASCII text chars == len, and indexing needs no scanning. One struct for every string (Task 71, D.293, D.294):
// maxSize - the limit on the text its variable holds, in its unit (0: none); encoding - 0 the project's, else an
// Encoding's value + 1; unit - 0 the project's, else a SizeUnit value + 1 (71.1d); the text always last - 24 bytes on a
// 64-bit machine
typedef struct { int len; int chars; int maxSize; uint8_t owned; uint8_t encoding; uint8_t unit; char* data; } fusion_string;
// One character: any Unicode code point - or one byte when the project uses ascii encoding
#ifdef FUSION_ASCII
typedef unsigned char fusion_char;
#else
typedef uint32_t fusion_char;
#endif
// Text written in the source: never freed, costs nothing at run time. FUSION_STR is for
// ASCII text; FUSION_STRU gives the character count of non-ASCII text
#define FUSION_STR(lit) ((fusion_string){.data = (char*)(lit), .len = (int)(sizeof(lit) - 1), .chars = (int)(sizeof(lit) - 1)})
#define FUSION_STRU(lit, n) ((fusion_string){.data = (char*)(lit), .len = (int)(sizeof(lit) - 1), .chars = (n)})
// A branch taken rarely - a List of your own behind a List (33.3d2): Fusion's own stays the fast path
#define FUSION_UNLIKELY(x) __builtin_expect(!!(x), 0)
#define FUSION_LIKELY(x) __builtin_expect(!!(x), 1)

#ifdef FUSION_LEAK_CHECK
static void** fusion_live = NULL;
static int fusion_live_count = 0, fusion_live_cap = 0, fusion_leak_ready = 0, fusion_leak_skip = 0;
static int fusion_objects_live = 0;   // class objects made and not yet freed (Task 32.10b)
#define FUSION_OBJECT_MADE() (fusion_objects_live++)
#define FUSION_OBJECT_FREED() (fusion_objects_live--)
static inline void fusion_leak_report(void) {
    if (fusion_objects_live > 0 && !fusion_leak_skip) {
        fflush(stdout);
        fprintf(stderr, "FUSION LEAK CHECK: %d object(s) were never freed\n", fusion_objects_live);
        _Exit(5);
    }
    if (fusion_live_count > 0 && !fusion_leak_skip) {
        fflush(stdout);
        fprintf(stderr, "FUSION LEAK CHECK: %d string(s) were never freed\n", fusion_live_count);
        _Exit(3);
    }
}
#else
#define FUSION_OBJECT_MADE() ((void)0)
#define FUSION_OBJECT_FREED() ((void)0)
... (truncated)
```

