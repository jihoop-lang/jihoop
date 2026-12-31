// Single translation unit runtime for the Jihoop translator example.
// The translator borrows immutable input spans and never writes through them.
#ifndef ALEPH_BOOTSTRAP_RUNTIME_H
#define ALEPH_BOOTSTRAP_RUNTIME_H

#include <fcntl.h>
#include <inttypes.h>
#include <stdbool.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/stat.h>
#include <unistd.h>

typedef uint64_t Word;
typedef struct { const unsigned char *data; size_t len; bool ok; } Text;
typedef struct { unsigned char value; bool ok; } ByteOption;

#define LET const __auto_type
#define TEXT(s) ((Text){(const unsigned char *)("" s), sizeof("" s) - 1, true})

// Generated functions define a constant mask and use CALL for every
// direct call. A missing bit makes the C translation ill-formed.
enum {
    E_eqString = 0, E_valueOr = 0,
    E_readLine = 1, E_print = 1, E_println = 1, E_eprintln = 1, E_exit = 1,
    E_byteCount = 2, E_getByte = 2, E_sliceBytes = 2,
    E_bytes = 4, E_readFile = 32
};
#define NEED(mask) ((void)sizeof(struct { \
    _Static_assert((effects & (mask)) == (mask), "missing Jihoop effect"); \
    char checked; \
}))
#define CALL(f, ...) (NEED(E_##f), v_##f(__VA_ARGS__))

static inline Text text_or(Text text, Text fallback) {
    return text.ok ? text : fallback;
}

static inline Word byte_or(ByteOption byte, Word fallback) {
    return byte.ok ? byte.value : fallback;
}

#define v_valueOr(x, fallback) \
    _Generic((x), Text: text_or, ByteOption: byte_or)((x), (fallback))

static inline Word v_eqString(Text a, Text b) {
    return a.ok && b.ok && a.len == b.len && memcmp(a.data, b.data, a.len) == 0;
}

static inline Word v_byteCount(Text s) { return s.len; }

static inline ByteOption v_getByte(Text s, Word index) {
    if (!s.ok || index >= s.len) return (ByteOption){0};
    return (ByteOption){s.data[index], true};
}

static inline Text v_sliceBytes(Text s, Word start, Word end) {
    if (!s.ok || start > end || end > s.len) return (Text){0};
    return (Text){s.data + start, end - start, true};
}

enum { FILE_LIMIT = 16 * 1024 * 1024 };

static inline Text v_bytes(Text s) { return s.len <= FILE_LIMIT ? s : (Text){0}; }

// All slices keep their original input alive, including earlier lines.
typedef struct Input {
    struct Input *next;
    unsigned char data[];
} Input;
static Input *inputs;

static void release_inputs(void) {
    while (inputs) {
        Input *current = inputs;
        inputs = current->next;
        free(current);
    }
}

static inline Text read_input(FILE *stream, bool line) {
    size_t size = 0, capacity = 0;
    Input *buf = NULL;
    int ch;
    while ((ch = getc(stream)) != EOF) {
        if (line && ch == '\n') {
            if (size && buf->data[size - 1] == '\r') --size;
            break;
        }
        if (size == capacity) {
            if (capacity == FILE_LIMIT) goto failed;
            capacity = capacity ? capacity * 2 : 4096;
            Input *larger = realloc(buf, sizeof(*buf) + capacity);
            if (!larger) goto failed;
            buf = larger;
        }
        buf->data[size++] = (unsigned char)ch;
    }
    if (ferror(stream)) goto failed;
    if (!buf) return TEXT("");
    buf->next = inputs;
    inputs = buf;
    return (Text){buf->data, size, true};
failed:
    free(buf);
    return (Text){0};
}

static inline Text v_readLine(void) {
    Text result = read_input(stdin, true);
    if (!result.ok) exit(1);
    return result;
}

static inline Text v_readFile(Text path) {
    char name[4096];
    if (!path.ok || !path.len || path.len >= sizeof(name) || memchr(path.data, 0, path.len))
        return (Text){0};
    memcpy(name, path.data, path.len);
    name[path.len] = 0;
    int fd = open(name, O_RDONLY | O_NONBLOCK | O_CLOEXEC);
    if (fd < 0) return (Text){0};
    struct stat info;
    FILE *stream = NULL;
    if (!fstat(fd, &info) && S_ISREG(info.st_mode) && info.st_size >= 0 && info.st_size <= FILE_LIMIT)
        stream = fdopen(fd, "rb");
    if (!stream) {
        close(fd);
        return (Text){0};
    }
    Text result = read_input(stream, false);
    fclose(stream);
    return result;
}

static inline void write_text(FILE *stream, Text s) {
    if (!s.ok || fwrite(s.data, 1, s.len, stream) != s.len) exit(1);
}

static inline void write_word(FILE *stream, Word n) {
    if (fprintf(stream, "%" PRIu64, n) < 0) exit(1);
}

#define v_print(x) _Generic((x), Text: write_text, default: write_word)(stdout, (x))
#define v_println(x) (v_print(x), write_text(stdout, TEXT("\n")))

static inline void v_eprintln(Text message) {
    write_text(stderr, message);
    write_text(stderr, TEXT("\n"));
}

static inline _Noreturn void v_exit(Word status) {
    if (fflush(stdout) == EOF) exit(1);
    exit((int)(status & 255));
}

static void v_main(void);

int main(void) {
    if (atexit(release_inputs)) return 1;
    v_main();
    v_exit(0);
}

#endif
