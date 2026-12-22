#include <inttypes.h>
#include <stdlib.h>
#include <stdio.h>
#include <string.h>

int main(void) {
    char name[] = "Jihoop";
    if (strcmp(name, "Jihoop") || sizeof(name) != 7 || strlen(name) != 6) return 1;
    char *p = calloc(8, 1);
    if (!p || memcmp(p, "\0\0\0", 3)) return 2;
    memset(p, '?', 7);
    if (memcpy(p, name, 6) != p || strcmp(p, "Jihoop?")) return 3;
    if (puts(p) < 0) return 4;
    free(p);
    free(NULL);
    if (aligned_alloc(3, 9) || calloc(SIZE_MAX, 2)) return 5;
    void *data = aligned_alloc(64, 128);
    if (!data || ((uintptr_t)data & 63)) return 6;
    free(data);
    if (printf("%s %d %c %% %X\n", name, abs(atoi(" -42!")), 'A', 0xffu) != 17) return 7;
    printf("%" PRId64 " %" PRIu64 " %o %zu\n", INT64_MIN, UINT64_MAX, 8u, sizeof name);
    return 42;
}
