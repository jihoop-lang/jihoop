#define _XOPEN_SOURCE 700
#include <errno.h>
#include <stdarg.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

static int emit(FILE *f, const char *fmt, ...) {
    va_list ap;
    va_start(ap, fmt);
    int result = vfprintf(f, fmt, ap);
    va_end(ap);
    return result;
}

int main(void) {
    char *data = NULL;
    size_t n = 0;
    FILE *file = open_memstream(&data, &n);
    if (!file || fflush(file) || !data || n || data[0]) return 1;
    if (fprintf(file, "id=%d", 42) != 5 || fputc(0, file) != 0) return 2;
    if (fwrite("ab\ncd\n", 3, 2, file) != 2 || ftell(file) != 12) return 3;
    if (fflush(file) || n != 12 || memcmp(data, "id=42\0ab\ncd\n", 13)) return 4;
    if (fwrite("a", 1, 0, file) || fwrite("a", 0, 2, file) || ferror(file)) return 5;
    if (fseek(file, 3, SEEK_SET) || fputc('8', file) != '8' || ftell(file) != 4) return 6;
    if (fseek(file, 10, SEEK_CUR) || emit(file, "%s:%d", "count", 19) != 8) return 7;
    if (fflush(file) || n != 22 || memcmp(data, "id=82\0ab\ncd\n\0\0count:19", 23)) return 8;
    for (int i = 0; i < 4096; ++i)
        if (fprintf(file, "%04d ", i) != 5) return 9;
    if (fseek(file, -5, SEEK_END) || fprintf(file, "done!") != 5) return 10;
    if (ferror(file) || fclose(file)) return 11;
    if (n != 20502 || memcmp(data + n - 10, "4094 done!", 11)) return 12;
    if (fwrite(data + n - 5, 1, 5, stdout) != 5 || fputc('\n', stdout) != '\n') return 13;
    free(data);
    return 0;
}
