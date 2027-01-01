#define _XOPEN_SOURCE 700
#include <errno.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

int main(int argc, char **argv) {
    if (argc != 3) return 1;
    FILE *f = fopen(argv[1], "rb");
    if (!f || fseek(f, 0, SEEK_END) || ftell(f) != 5) return 2;
    rewind(f);
    char buf[8] = {0};
    if (fread(buf, 2, 3, f) != 2 || strcmp(buf, "hello") || !feof(f) || ferror(f)) return 3;
    if (fseek(f, -1, SEEK_END) || feof(f) || fread(buf, 1, 1, f) != 1 || buf[0] != 'o') return 4;
    if (fputc('x', f) != EOF || !ferror(f)) return 5;
    clearerr(f);
    if (ferror(f) || fclose(f)) return 6;
#ifndef _WIN32
    char *path = realpath(argv[1], NULL);
    if (!path || *path != '/') return 7;
    free(path);
#endif
    errno = 0;
    if (fopen(argv[1], "wx") || errno != EEXIST) return 8;
    if (!freopen(argv[2], "wx", stdout)) return 9;
    if (fprintf(stderr, "%s\n", "ready") < 0) return 10;
    if (printf("value=%d", 42) != 8 || fputc('\n', stdout) != '\n') return 11;
    return fflush(stdout) || ferror(stdout);
}
