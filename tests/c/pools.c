#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <errno.h>

int main(void) {
    void *slots[192];
    for (int i = 0; i < 192; ++i) {
        slots[i] = malloc(1024);
        if (!slots[i] || (uintptr_t)slots[i] % 16) return 1;
        memset(slots[i], 0xff, 1024);
    }
    for (int i = 0; i < 192; i += 2) free(slots[i]);
    for (int i = 0; i < 192; i += 2) {
        unsigned char *p = calloc(256, 4);
        if (!p || p[0] || p[1023]) return 2;
        slots[i] = p;
    }
    for (int i = 191; i >= 0; --i) {
        unsigned char *p = realloc(slots[i], 1025);
        if (!p || p[1023] != (i % 2 ? 255 : 0)) return 3;
        free(p);
    }
    errno = 0;
    if (strtoull("18446744073709551615", NULL, 10) != UINT64_MAX || errno) return 4;
    if (strtoull("18446744073709551616", NULL, 10) != UINT64_MAX || errno != ERANGE) return 5;
    return 42;
}
