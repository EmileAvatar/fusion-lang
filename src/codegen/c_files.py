"""Files (Task 18.5.5), as C appended to the runtime prelude after raw bytes.

Paths are Fusion strings (UTF-8); on Windows they go through the wide-character file
functions, so names with accents work (plain fopen would use the old code page). Files are
read and written byte for byte - no newline translation. readText needs valid UTF-8 text
(a UTF-8 byte-order mark at the start is dropped, as C# does); binary files use
readBytes. Failures - a missing file, no permission - are run-time errors naming the file
and the reason, until error handling (Task 21) makes them catchable; check first with
fileExists. readLines and listFiles (35.15) are made on demand with the List code (c_collections.py).
"""

FILES_LIBRARY = r'''
// ---- Files (Task 18.5.5) - see src/codegen/c_files.py
#include <errno.h>
#ifdef _WIN32
__declspec(dllimport) int __stdcall MultiByteToWideChar(unsigned int page, unsigned long flags, const char* text, int len, wchar_t* out, int size);
__declspec(dllimport) unsigned long __stdcall GetFileAttributesW(const wchar_t* path);
#else
#include <sys/stat.h>
#include <sys/wait.h>
#endif
// A NUL-terminated copy of a path (malloc - freed by the caller)
static inline char* fusion_path_text(fusion_string path) {
    char* p = (char*)malloc((size_t)path.len + 1);
    memcpy(p, path.data, (size_t)path.len);
    p[path.len] = '\0';
    return p;
}
#ifdef _WIN32
static inline wchar_t* fusion_wide(const char* text) {
    int n = MultiByteToWideChar(65001, 0, text, -1, NULL, 0);
    wchar_t* w = (wchar_t*)malloc(sizeof(wchar_t) * (size_t)(n > 0 ? n : 1));
    if (n <= 0) { w[0] = 0; return w; }
    MultiByteToWideChar(65001, 0, text, -1, w, n);
    return w;
}
#endif
static inline FILE* fusion_open_file(fusion_string path, const char* mode, const char* what, const char* where) {
    char* p = fusion_path_text(path);
    FILE* f;
#ifdef _WIN32
    wchar_t* w = fusion_wide(p);
    wchar_t wmode[4] = {0};
    for (int i = 0; mode[i] && i < 3; i++) wmode[i] = (wchar_t)mode[i];
    f = _wfopen(w, wmode);
    free(w);
#else
    f = fopen(p, mode);
#endif
    if (!f) {
        // Why it won't open decides the error type (Task 26.12)
        int kind = errno == ENOENT ? FUSION_KIND_FileNotFoundError
                 : errno == EACCES || errno == EPERM ? FUSION_KIND_PermissionError
                 : mode[0] == 'r' ? FUSION_KIND_FileReadError : FUSION_KIND_FileWriteError;
        fusion_file_fail(kind, where, path, "%s: can't open '%s' (%s)", what, p, strerror(errno));
    }
    free(p);
    return f;   // NULL when it can't be opened - the error is on its way
}
// The whole file in a fusion_alloc buffer with room for a final '\0'
static inline char* fusion_read_all(fusion_string path, int* len, const char* what, const char* where) {
    FILE* f = fusion_open_file(path, "rb", what, where);
    if (!f) return NULL;
    int cap = 4096, n = 0;
    char* data = (char*)fusion_alloc((size_t)cap + 1);
    size_t got;
    while ((got = fread(data + n, 1, (size_t)(cap - n), f)) > 0) {
        n += (int)got;
        if (n == cap) {
            if (cap > 1073741823) { fclose(f); fusion_dealloc(data); fusion_file_fail(FUSION_KIND_FileTooLargeError, where, path, "%s: the file is larger than 2 GB", what); return NULL; }
            char* bigger = (char*)fusion_alloc((size_t)cap * 2 + 1);
            memcpy(bigger, data, (size_t)n);
            fusion_dealloc(data);
            data = bigger; cap *= 2;
        }
    }
    int failed = ferror(f);
    fclose(f);
    if (failed) { fusion_dealloc(data); fusion_file_fail(FUSION_KIND_FileReadError, where, path, "%s: reading failed (%s)", what, strerror(errno)); return NULL; }
    *len = n;
    return data;
}
static inline fusion_bytes fusion_readBytes(fusion_string path, const char* where) {
    int len;
    char* data = fusion_read_all(path, &len, "readBytes", where);
    if (!data) return FUSION_STR("");
    return fusion_bytes_take(data, len);
}
static inline fusion_string fusion_readText(fusion_string path, const char* where) {
    int len, skip = 0;
    char* data = fusion_read_all(path, &len, "readText", where);
    if (!data) return FUSION_STR("");
    if (len >= 3 && (unsigned char)data[0] == 0xEF && (unsigned char)data[1] == 0xBB && (unsigned char)data[2] == 0xBF) skip = 3;
    if (!fusion_utf8_valid(data + skip, len - skip)) {
        char* p = fusion_path_text(path);
        fusion_dealloc(data);
        fusion_fail(FUSION_KIND_TextEncodingError, where, "readText: '%s' is not valid text - use readBytes for a binary file", p);
        free(p);
        return FUSION_STR("");
    }
    if (skip) memmove(data, data + 3, (size_t)(len - 3));
    return fusion_str_take(data, len - skip);
}
static inline void fusion_write_all(fusion_string path, const char* mode, const char* data, int len, const char* what, const char* where) {
    FILE* f = fusion_open_file(path, mode, what, where);
    if (!f) return;
    size_t wrote = len > 0 ? fwrite(data, 1, (size_t)len, f) : 0;
    int closed = fclose(f);
    if ((int)wrote != len || closed != 0) {
        char* p = fusion_path_text(path);
        fusion_file_fail(FUSION_KIND_FileWriteError, where, path, "%s: writing '%s' failed (%s)", what, p, strerror(errno));
        free(p);
    }
}
static inline void fusion_writeText(fusion_string path, fusion_string text, const char* where) { fusion_write_all(path, "wb", text.data, text.len, "writeText", where); }
static inline void fusion_appendText(fusion_string path, fusion_string text, const char* where) { fusion_write_all(path, "ab", text.data, text.len, "appendText", where); }
static inline void fusion_writeBytes(fusion_string path, fusion_bytes b, const char* where) { fusion_write_all(path, "wb", b.data, b.len, "writeBytes", where); }
// True for an existing file (not a folder)
static inline bool fusion_fileExists(fusion_string path) {
    char* p = fusion_path_text(path);
    bool found;
#ifdef _WIN32
    wchar_t* w = fusion_wide(p);
    unsigned long attributes = GetFileAttributesW(w);
    free(w);
    found = attributes != 0xFFFFFFFFul && !(attributes & 0x10ul);
#else
    struct stat info;
    found = stat(p, &info) == 0 && S_ISREG(info.st_mode);
#endif
    free(p);
    return found;
}
static inline void fusion_deleteFile(fusion_string path, const char* where) {
    char* p = fusion_path_text(path);
    int failed;
#ifdef _WIN32
    wchar_t* w = fusion_wide(p);
    failed = _wremove(w);
    free(w);
#else
    failed = remove(p);
#endif
    if (failed) fusion_file_fail(errno == ENOENT ? FUSION_KIND_FileNotFoundError : FUSION_KIND_DeleteError,
                                 where, path, "deleteFile: can't delete '%s' (%s)", p, strerror(errno));
    free(p);
}
// listFiles(folder) (35.15, D.404): the names of the files in a folder - its folders left out - sorted by their
// bytes, so every system gives the same order; a missing folder is a FileNotFoundError, a file in its place a
// FileReadError, a folder it may not read a PermissionError. A plain array (malloc - freed by the caller) of names
// each made with fusion_str_make, so each compiler wraps it in its own List type; NULL and 0 on an error.
// [OS] windows: FindFirstFileW / FindNextFileW, each name UTF-16 -> UTF-8 (as the program's arguments are);
// linux / macos / other Unix: opendir / readdir, and stat to tell a file from a folder (d_type isn't on every
// file system)
#ifdef _WIN32
#include <wchar.h>
typedef struct { unsigned long attributes; unsigned long times[6]; unsigned long sizeHigh, sizeLow, reserved0, reserved1;
                 wchar_t name[260]; wchar_t shortName[14]; } fusion_find_data;
__declspec(dllimport) void* __stdcall FindFirstFileW(const wchar_t* pattern, fusion_find_data* data);
__declspec(dllimport) int __stdcall FindNextFileW(void* handle, fusion_find_data* data);
__declspec(dllimport) int __stdcall FindClose(void* handle);
__declspec(dllimport) unsigned long __stdcall GetLastError(void);
#else
#include <dirent.h>
#endif
static int fusion_name_order(const void* a, const void* b) {
    const fusion_string* x = (const fusion_string*)a;
    const fusion_string* y = (const fusion_string*)b;
    int n = x->len < y->len ? x->len : y->len;
    int c = memcmp(x->data, y->data, (size_t)n);
    return c != 0 ? c : (x->len > y->len) - (x->len < y->len);
}
static inline void fusion_names_add(fusion_string** names, int* count, int* cap, const char* text, int len) {
    if (*count == *cap) {
        *cap = *cap ? *cap * 2 : 16;
        *names = (fusion_string*)realloc(*names, sizeof(fusion_string) * (size_t)*cap);
    }
    (*names)[(*count)++] = fusion_str_make(text, len);
}
static inline fusion_string* fusion_list_folder(fusion_string folder, int* count, const char* where) {
    char* p = fusion_path_text(folder);
    fusion_string* names = NULL;
    int cap = 0;
    *count = 0;
#ifdef _WIN32
    wchar_t* w = fusion_wide(p);
    unsigned long attributes = GetFileAttributesW(w);
    if (attributes == 0xFFFFFFFFul || !(attributes & 0x10ul)) {
        free(w);
        if (attributes == 0xFFFFFFFFul)
            fusion_file_fail(FUSION_KIND_FileNotFoundError, where, folder, "listFiles: no folder '%s'", p);
        else
            fusion_file_fail(FUSION_KIND_FileReadError, where, folder, "listFiles: '%s' is a file, not a folder", p);
        free(p);
        return NULL;
    }
    size_t n = wcslen(w);
    wchar_t* pattern = (wchar_t*)malloc(sizeof(wchar_t) * (n + 3));
    memcpy(pattern, w, sizeof(wchar_t) * n);
    if (n > 0 && w[n - 1] != L'\\' && w[n - 1] != L'/') pattern[n++] = L'\\';
    pattern[n++] = L'*';
    pattern[n] = 0;
    free(w);
    fusion_find_data found;
    void* handle = FindFirstFileW(pattern, &found);
    free(pattern);
    if (handle == (void*)(long long)-1) {
        unsigned long why = GetLastError();
        if (why != 2ul && why != 18ul) {           // 2: no file matched, 18: no more files - an empty folder
            fusion_file_fail(why == 5ul ? FUSION_KIND_PermissionError : FUSION_KIND_FileReadError, where, folder,
                             "listFiles: can't read the folder '%s' (error %lu)", p, why);
            free(p);
            return NULL;
        }
    } else {
        do {
            if (found.attributes & 0x10ul) continue;   // a folder
            int size = WideCharToMultiByte(65001, 0, found.name, -1, NULL, 0, NULL, NULL);
            char* text = (char*)malloc((size_t)(size > 0 ? size : 1));
            if (size > 0) WideCharToMultiByte(65001, 0, found.name, -1, text, size, NULL, NULL);
            fusion_names_add(&names, count, &cap, text, size > 0 ? size - 1 : 0);
            free(text);
        } while (FindNextFileW(handle, &found));
        FindClose(handle);
    }
#else
    struct stat info;
    if (stat(p, &info) != 0 || !S_ISDIR(info.st_mode)) {
        int missing = stat(p, &info) != 0;
        fusion_file_fail(missing ? (errno == EACCES ? FUSION_KIND_PermissionError : FUSION_KIND_FileNotFoundError)
                                 : FUSION_KIND_FileReadError, where, folder,
                         missing ? "listFiles: no folder '%s'" : "listFiles: '%s' is a file, not a folder", p);
        free(p);
        return NULL;
    }
    DIR* dir = opendir(p);
    if (!dir) {
        fusion_file_fail(errno == EACCES ? FUSION_KIND_PermissionError : FUSION_KIND_FileReadError, where, folder,
                         "listFiles: can't read the folder '%s' (%s)", p, strerror(errno));
        free(p);
        return NULL;
    }
    size_t base = strlen(p);
    struct dirent* entry;
    while ((entry = readdir(dir)) != NULL) {
        const char* name = entry->d_name;
        if (name[0] == '.' && (name[1] == 0 || (name[1] == '.' && name[2] == 0))) continue;
        size_t len = strlen(name);
        char* full = (char*)malloc(base + len + 2);
        memcpy(full, p, base);
        size_t at = base;
        if (at > 0 && full[at - 1] != '/') full[at++] = '/';
        memcpy(full + at, name, len + 1);
        int file = stat(full, &info) == 0 && S_ISREG(info.st_mode);
        free(full);
        if (file) fusion_names_add(&names, count, &cap, name, (int)len);
    }
    closedir(dir);
#endif
    free(p);
    if (*count > 1) qsort(names, (size_t)*count, sizeof(fusion_string), fusion_name_order);
    return names;
}
// run(command) (Task 28.1.1): the command goes to the system shell (cmd /c on Windows,
// /bin/sh -c elsewhere); waits until it ends and returns its exit code. A program that
// runs and fails is not an error - its code comes back. Only a shell that can't be started
// is a ProcessError. Output already printed is flushed first, so lines stay in order.
// On Windows the whole command gets one more pair of quotes: cmd /c strips exactly that
// pair, so a command like "C:/My Apps/x.exe" "a b" runs as written.
static inline int fusion_run(fusion_string command, const char* where) {
    char* c = fusion_path_text(command);
    int code;
    fflush(NULL);
#ifdef _WIN32
    char* quoted = (char*)malloc((size_t)command.len + 3);
    quoted[0] = '"';
    memcpy(quoted + 1, c, (size_t)command.len);
    quoted[command.len + 1] = '"';
    quoted[command.len + 2] = '\0';
    wchar_t* w = fusion_wide(quoted);
    free(quoted);
    code = _wsystem(w);
    free(w);
#else
    int status = system(c);
    code = status == -1 ? -1 : WIFEXITED(status) ? WEXITSTATUS(status) : 128 + WTERMSIG(status);
#endif
    if (code == -1) fusion_fail(FUSION_KIND_ProcessError, where, "run: can't start '%s' (%s)",
                                c, strerror(errno));
    free(c);
    return code;
}
'''
