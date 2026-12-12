"""Raw bytes (Task 18.3.8), as C appended to the runtime prelude after the string library.

`bytes` is a growable array of raw bytes. In C it is the same struct as a string (data,
length, owned), so the string rules for copying, moving and freeing apply unchanged - but
it holds any bytes at all (no UTF-8 rule, no [strings] max_length) and can be edited in
place (`b[i] = 0x69`). `chars` always equals `len`. `byte` is one raw byte, uint8_t, 0-255
(user decision 2026-10-10: unsigned, as in C#, Go, Rust and Python).

Byte order for ints: little-endian by default, `bigEndian = true` for network order (user
decision 2026-10-10). Nothing is ever cut silently: a value that doesn't fit a byte, or a
position outside the bytes, is a run-time error.
"""

BYTES_LIBRARY = r'''
// ---- Raw bytes (Task 18.3.8) - see src/codegen/c_bytes.py
typedef fusion_string fusion_bytes;
// A bytes value from a buffer of `len` bytes made with fusion_alloc(len + 1)
static inline fusion_bytes fusion_bytes_take(char* data, int len) {
    fusion_bytes r = {0};
    data[len] = '\0';
    r.data = data; r.len = len; r.chars = len; r.owned = 1;
    return r;
}
static inline fusion_bytes fusion_bytes_make(const void* data, int len) {
    char* out = (char*)fusion_alloc((size_t)len + 1);
    if (len > 0) memcpy(out, data, (size_t)len);
    return fusion_bytes_take(out, len);
}
static inline uint8_t fusion_toByte(int n, const char* where) {
    if (n < 0 || n > 255) { fusion_fail(FUSION_KIND_RangeError, where, "%d doesn't fit in a byte (0-255)", n); return 0; }
    return (uint8_t)n;
}
static inline uint8_t fusion_bytes_at(fusion_bytes b, int i, const char* where) {
    if (i < 0 || i >= b.len) { fusion_fail(FUSION_KIND_IndexError, where, "byte %d is outside the bytes (length %d)", i, b.len); return 0; }
    return (uint8_t)b.data[i];
}
// b[i] = v - edits in place; a bytes value always owns its memory when it isn't empty
static inline void fusion_bytes_put(fusion_bytes* b, int i, uint8_t v, const char* where) {
    if (i < 0 || i >= b->len) { fusion_fail(FUSION_KIND_IndexError, where, "byte %d is outside the bytes (length %d)", i, b->len); return; }
    b->data[i] = (char)v;
}
static inline fusion_bytes fusion_newBytes(int n, uint8_t fill, const char* where) {
    if (n < 0) { fusion_fail(FUSION_KIND_RangeError, where, "newBytes(%d): the count can't be negative", n); return FUSION_STR(""); }
    char* out = (char*)fusion_alloc((size_t)n + 1);
    memset(out, fill, (size_t)n);
    return fusion_bytes_take(out, n);
}

// toBytes - a string's UTF-8 bytes, a char's, an int's 4 bytes, or a single byte
static inline void fusion_put_uint(char* p, uint32_t v, int size, bool big) {
    for (int k = 0; k < size; k++) p[big ? size - 1 - k : k] = (char)((v >> (8 * k)) & 0xFF);
}
static inline uint32_t fusion_get_uint(const char* p, int size, bool big) {
    uint32_t v = 0;
    for (int k = 0; k < size; k++) v |= (uint32_t)(uint8_t)p[big ? size - 1 - k : k] << (8 * k);
    return v;
}
static inline fusion_bytes fusion_str_toBytes(fusion_string s, bool big) { (void)big; return fusion_bytes_make(s.data, s.len); }
static inline fusion_bytes fusion_char_toBytes(fusion_char c, bool big) { char buf[4]; (void)big; return fusion_bytes_make(buf, fusion_utf8_encode(c, buf)); }
static inline fusion_bytes fusion_byte_toBytes(uint8_t v, bool big) { (void)big; return fusion_bytes_make(&v, 1); }
static inline fusion_bytes fusion_int_toBytes(int n, bool big) { char buf[4]; fusion_put_uint(buf, (uint32_t)n, 4, big); return fusion_bytes_make(buf, 4); }

// Joining: bytes + bytes, bytes + byte, byte + bytes
static inline fusion_bytes fusion_bytes_concat(fusion_bytes a, fusion_bytes b) {
    char* out = (char*)fusion_alloc((size_t)a.len + (size_t)b.len + 1);
    memcpy(out, a.data, (size_t)a.len);
    memcpy(out + a.len, b.data, (size_t)b.len);
    return fusion_bytes_take(out, a.len + b.len);
}
static inline fusion_bytes fusion_bytes_append(fusion_bytes a, uint8_t v) { char c = (char)v; fusion_bytes one = {.data = &c, .len = 1, .chars = 1}; return fusion_bytes_concat(a, one); }
static inline fusion_bytes fusion_byte_prepend(uint8_t v, fusion_bytes b) { char c = (char)v; fusion_bytes one = {.data = &c, .len = 1, .chars = 1}; return fusion_bytes_concat(one, b); }

static inline fusion_bytes fusion_bytes_slice(fusion_bytes b, int start, int count, const char* where) {
    if (start < 0 || count < 0 || start > b.len || count > b.len - start) {
        fusion_fail(FUSION_KIND_IndexError, where, "slice(start %d, count %d) is outside the bytes (length %d)", start, count, b.len);
        return FUSION_STR("");
    }
    return fusion_bytes_make(b.data + start, count);
}
// Byte position of the first match at or after `from`, or -1
static inline int fusion_bytes_indexOf(fusion_bytes b, fusion_bytes pattern, int from) {
    if (from < 0) from = 0;
    if (from > b.len) return -1;
    return fusion_find(b, from, pattern.data, pattern.len);
}

// Numbers inside bytes: getInt / setInt (4 bytes), getInt16 / getUInt16 / setInt16 (2)
static inline bool fusion_bytes_room(fusion_bytes b, int at, int size, const char* name, const char* where) {
    if (at < 0 || at > b.len - size) {
        fusion_fail(FUSION_KIND_IndexError, where, "%s(at %d) needs %d bytes there, but the bytes have length %d", name, at, size, b.len);
        return false;
    }
    return true;
}
static inline int fusion_bytes_getInt(fusion_bytes b, int at, bool big, const char* where) {
    if (!fusion_bytes_room(b, at, 4, "getInt", where)) return 0;
    return (int)fusion_get_uint(b.data + at, 4, big);
}
static inline int fusion_bytes_getInt16(fusion_bytes b, int at, bool big, const char* where) {
    if (!fusion_bytes_room(b, at, 2, "getInt16", where)) return 0;
    return (int)(int16_t)fusion_get_uint(b.data + at, 2, big);
}
static inline int fusion_bytes_getUInt16(fusion_bytes b, int at, bool big, const char* where) {
    if (!fusion_bytes_room(b, at, 2, "getUInt16", where)) return 0;
    return (int)fusion_get_uint(b.data + at, 2, big);
}
static inline void fusion_bytes_setInt(fusion_bytes* b, int at, int v, bool big, const char* where) {
    if (!fusion_bytes_room(*b, at, 4, "setInt", where)) return;
    fusion_put_uint(b->data + at, (uint32_t)v, 4, big);
}
// Accepts -32768 to 65535: the value as either a signed or an unsigned 16-bit number
static inline void fusion_bytes_setInt16(fusion_bytes* b, int at, int v, bool big, const char* where) {
    if (!fusion_bytes_room(*b, at, 2, "setInt16", where)) return;
    if (v < -32768 || v > 65535) { fusion_fail(FUSION_KIND_RangeError, where, "setInt16: %d doesn't fit in 16 bits", v); return; }
    fusion_put_uint(b->data + at, (uint32_t)v, 2, big);
}

// Back to text: the bytes must be valid text (UTF-8, or ASCII in an ascii project)
static inline bool fusion_bytes_isText(fusion_bytes b) { return fusion_utf8_valid(b.data, b.len); }
static inline fusion_string fusion_bytes_toString(fusion_bytes b, const char* where) {
    if (!fusion_utf8_valid(b.data, b.len)) { fusion_fail(FUSION_KIND_TextEncodingError, where, "these %d bytes are not valid text (check with isText first)", b.len); return FUSION_STR(""); }
    return fusion_str_make(b.data, b.len);
}
// Encodings (71.2b, D.299): e is an Encoding value - ASCII 0, UTF8 1, UTF16 2 (little-endian, no byte-order mark).
// A character the encoding can't hold is an EncodingError - never changed or dropped
static inline int fusion_utf8_step(const char* p) {
    uint8_t b = (uint8_t)*p;
    return b < 0x80 ? 1 : b < 0xE0 ? 2 : b < 0xF0 ? 3 : 4;
}
static inline int fusion_char_byteSize(fusion_char c, int e, const char* where) {
    uint32_t u = (uint32_t)c;
    if (e == 0) {
        if (u > 0x7F) { fusion_fail(FUSION_KIND_EncodingError, where, "character %u has no ASCII form", (unsigned)u); return 0; }
        return 1;
    }
    if (e == 2) return u > 0xFFFF ? 4 : 2;
    return u < 0x80 ? 1 : u < 0x800 ? 2 : u < 0x10000 ? 3 : 4;
}
static inline int fusion_str_byteSize(fusion_string s, int e, const char* where) {
    if (e == 0 && s.chars != s.len) { fusion_fail(FUSION_KIND_EncodingError, where, "the text has a character ASCII can't hold"); return 0; }
    if (e != 2) return s.len;
    int n = 0;
    for (int i = 0; i < s.len; i += fusion_utf8_step(s.data + i)) {
        uint32_t u = fusion_utf8_decode(s.data + i);   // a wide variable: fusion_char is one byte in an ascii project
        n += u > 0xFFFF ? 4 : 2;
    }
    return n;
}
static inline fusion_bytes fusion_str_toBytesIn(fusion_string s, int e, const char* where) {
    if (e == 0 && s.chars != s.len) { fusion_fail(FUSION_KIND_EncodingError, where, "the text has a character ASCII can't hold"); return FUSION_STR(""); }
    if (e != 2) return fusion_bytes_make(s.data, s.len);
    int n = fusion_str_byteSize(s, 2, where), k = 0;
    char* out = (char*)fusion_alloc((size_t)n + 1);
    for (int i = 0; i < s.len; i += fusion_utf8_step(s.data + i)) {
        uint32_t c = fusion_utf8_decode(s.data + i);
        if (c > 0xFFFF) {                       // a surrogate pair
            c -= 0x10000;
            fusion_put_uint(out + k, 0xD800 + (c >> 10), 2, false);
            fusion_put_uint(out + k + 2, 0xDC00 + (c & 0x3FF), 2, false);
            k += 4;
        } else {
            fusion_put_uint(out + k, c, 2, false);
            k += 2;
        }
    }
    return fusion_bytes_take(out, n);
}
static inline fusion_bytes fusion_char_toBytesIn(fusion_char c, int e, const char* where) {
    char buf[4];
    fusion_string one = {0};
    one.data = buf; one.len = fusion_utf8_encode(c, buf); one.chars = 1;
    return fusion_str_toBytesIn(one, e, where);
}
// Checking (71.2e, D.302): does it fit in e, are these bytes text in e - a question, never an error
static inline bool fusion_char_fitsIn(fusion_char c, int e, const char* where) {
    (void)where;
    return e != 0 || (uint32_t)c <= 0x7F;
}
static inline bool fusion_str_fitsIn(fusion_string s, int e, const char* where) {
    (void)where;
    return e != 0 || s.chars == s.len;
}
static inline bool fusion_bytes_isTextIn(fusion_bytes b, int e, const char* where) {
    (void)where;
    if (e == 0) {
        for (int i = 0; i < b.len; i++) if ((uint8_t)b.data[i] >= 0x80) return false;
        return true;
    }
    if (e == 1) return fusion_utf8_valid(b.data, b.len);
    if (b.len % 2 != 0) return false;
    for (int i = 0; i < b.len; i += 2) {
        uint32_t u = fusion_get_uint(b.data + i, 2, false);
        if (u >= 0xDC00 && u <= 0xDFFF) return false;                 // a low half with no high one before it
        if (u >= 0xD800 && u <= 0xDBFF) {
            if (i + 3 >= b.len) return false;
            uint32_t low = fusion_get_uint(b.data + i + 2, 2, false);
            if (low < 0xDC00 || low > 0xDFFF) return false;
            i += 2;
        }
    }
    return true;
}
static inline fusion_string fusion_bytes_toText(fusion_bytes b, int e, const char* where) {
    if (e == 0) {
        for (int i = 0; i < b.len; i++)
            if ((uint8_t)b.data[i] >= 0x80) { fusion_fail(FUSION_KIND_EncodingError, where, "byte %d (0x%02x) is not ASCII", i, (unsigned)(uint8_t)b.data[i]); return FUSION_STR(""); }
        return fusion_str_make(b.data, b.len);
    }
    if (e == 1) {
        if (!fusion_utf8_valid(b.data, b.len)) { fusion_fail(FUSION_KIND_EncodingError, where, "these %d bytes are not valid UTF-8", b.len); return FUSION_STR(""); }
        return fusion_str_make(b.data, b.len);
    }
    if (b.len % 2 != 0) { fusion_fail(FUSION_KIND_EncodingError, where, "%d bytes - UTF-16 takes 2 bytes a unit", b.len); return FUSION_STR(""); }
    char* out = (char*)fusion_alloc((size_t)b.len / 2 * 3 + 1);
    int k = 0;
    for (int i = 0; i < b.len; i += 2) {
        uint32_t u = fusion_get_uint(b.data + i, 2, false);
        if (u >= 0xD800 && u <= 0xDBFF && i + 3 < b.len) {
            uint32_t low = fusion_get_uint(b.data + i + 2, 2, false);
            if (low >= 0xDC00 && low <= 0xDFFF) { u = 0x10000 + ((u - 0xD800) << 10) + (low - 0xDC00); i += 2; }
        }
        if (u >= 0xD800 && u <= 0xDFFF) {
            fusion_dealloc(out);
            fusion_fail(FUSION_KIND_EncodingError, where, "bytes %d-%d are half a UTF-16 pair", i, i + 1);
            return FUSION_STR("");
        }
        k += fusion_utf8_encode((fusion_char)u, out + k);
    }
    fusion_string r = fusion_str_make(out, k);
    fusion_dealloc(out);
    return r;
}
// Hex: rawToHex(b) -> "6b6b69" (lowercase, nothing added); hexToRaw("6b6b69") -> bytes
static inline fusion_string fusion_bytes_rawToHex(fusion_bytes b, const char* where) { return fusion_str_bytesToHex(b, where); }
static inline fusion_bytes fusion_str_hexToRaw(fusion_string s, const char* where) {
    if (s.len % 2 != 0) { fusion_fail(FUSION_KIND_HexFormatError, where, "hexToRaw: '%.*s' has an odd number of hex digits", s.len, s.data); return FUSION_STR(""); }
    char* out = (char*)fusion_alloc((size_t)s.len / 2 + 1);
    for (int i = 0; i < s.len; i += 2) {
        int high = fusion_digit_value(s.data[i]), low = fusion_digit_value(s.data[i + 1]);
        if (high > 15 || low > 15) { fusion_dealloc(out); fusion_fail(FUSION_KIND_HexFormatError, where, "hexToRaw: '%.*s' is not hex text", s.len, s.data); return FUSION_STR(""); }
        out[i / 2] = (char)(high * 16 + low);
    }
    return fusion_bytes_take(out, s.len / 2);
}
// ---- The program's arguments, console input, exit (Task 18.5.4)
// main(string... args): the arguments without the program's name and --headless. On
// Windows they are read as UTF-16 and turned into UTF-8 (argv uses the old code page and
// would garble accented text). They live as long as the program - never freed
#ifdef _WIN32
#include <wchar.h>
__declspec(dllimport) wchar_t* __stdcall GetCommandLineW(void);
__declspec(dllimport) wchar_t** __stdcall CommandLineToArgvW(const wchar_t* line, int* count);
__declspec(dllimport) int __stdcall WideCharToMultiByte(unsigned int page, unsigned long flags, const wchar_t* text, int len, char* out, int size, const char* fallback, int* used);
#endif
static inline fusion_string* fusion_program_args(int argc, char** argv, int* count) {
    fusion_string* args = (fusion_string*)malloc(sizeof(fusion_string) * (size_t)(argc > 0 ? argc : 1));
    int n = 0;
#ifdef _WIN32
    int wide_count = 0;
    wchar_t** wide = CommandLineToArgvW(GetCommandLineW(), &wide_count);
    (void)argv;
    for (int i = 1; wide && i < wide_count && i < argc; i++) {
        int size = WideCharToMultiByte(65001, 0, wide[i], -1, NULL, 0, NULL, NULL);
        char* text = (char*)malloc((size_t)size);
        WideCharToMultiByte(65001, 0, wide[i], -1, text, size, NULL, NULL);
        if (strcmp(text, "--headless") == 0) { free(text); continue; }
        args[n].data = text; args[n].len = size - 1;
        args[n].chars = fusion_utf8_count(text, size - 1); args[n].owned = 0; n++;
    }
#else
    for (int i = 1; i < argc; i++) {
        if (strcmp(argv[i], "--headless") == 0) continue;
        int size = 0;
        while (argv[i][size]) size++;
        args[n].data = argv[i]; args[n].len = size;
        args[n].chars = fusion_utf8_count(argv[i], args[n].len); args[n].owned = 0; n++;
    }
#endif
    *count = n;
    return args;
}
// readLine(): the next line typed (or piped) in, without "\n" / "\r\n"; "" at the end of input
static inline fusion_string fusion_readLine(void) {
    int cap = 64, len = 0, c;
    char* text = (char*)fusion_alloc((size_t)cap + 1);
    fflush(stdout);
    while ((c = getchar()) != EOF && c != '\n') {
        if (len == cap) {
            char* bigger = (char*)fusion_alloc((size_t)cap * 2 + 1);
            memcpy(bigger, text, (size_t)len);
            fusion_dealloc(text);
            text = bigger; cap *= 2;
        }
        text[len++] = (char)c;
    }
    if (len > 0 && text[len - 1] == '\r') len--;
    return fusion_str_take(text, len);
}
// isEndOfInput(): true when there is nothing left to read
static inline bool fusion_isEndOfInput(void) {
    int c = getchar();
    if (c == EOF) return true;
    ungetc(c, stdin);
    return false;
}
// exit(code): end the program now with an exit code (values still alive aren't leaks)
static inline void fusion_exit(int code) {
    fflush(stdout);
#ifdef FUSION_LEAK_CHECK
    fusion_leak_skip = 1;
#endif
    exit(code);
}
'''
