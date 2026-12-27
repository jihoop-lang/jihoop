#include <errno.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

int main(int argc, char **argv) {
    if (argc != 2) return 1;
    char *data = NULL;
    size_t n = 0;
    if (open_memstream(NULL, &n) || errno != EINVAL) return 2;
    FILE *f = open_memstream(&data, &n);
    if (!f || fprintf(f, "%100d", 0) != 100 || fflush(f)) return 3;
    if (fwrite(data, 1, n, f) != 100 || fflush(f) || n != 200 || memcmp(data, data + 100, 100)) return 4;
    if (fseek(f, -201, SEEK_CUR) != -1 || errno != EINVAL || ftell(f) != 200) return 5;
    if (fseek(f, 0x7fffffffffffffffL, SEEK_END) != -1 || errno != EOVERFLOW) return 6;
    if (fseek(f, 1, -3) != -1 || errno != EINVAL || ferror(f)) return 7;
    if (fwrite("x", (size_t)-1, 2, f) || errno != EOVERFLOW || !ferror(f)) return 8;
    clearerr(f);
    if (ferror(f) || fputc('!', f) != '!' || fflush(NULL) || n != 201 || data[200] != '!') return 9;
    if (!freopen(argv[1], "wb", f) || fwrite("ready\n", 2, 3, f) != 3 || fclose(f)) return 10;
    if (data[201] || data[200] != '!') return 11;
    free(data);
    f = fopen(argv[1], "rb");
    if (!f || fwrite("x", 1, 1, f) || !ferror(f)) return 12;
    return fclose(f);
}
