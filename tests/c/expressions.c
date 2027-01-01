#include <limits.h>
#include <stdbool.h>
#include <stddef.h>

#if 0xffffffffu + 1 != 0x100000000 || !(-1 < 0xffffffff)
#error preprocessing expressions must use 64-bit integer types
#endif

_Static_assert(sizeof(void *) == __SIZEOF_POINTER__, "unexpected pointer width");

static int tick(int *p) { return ++*p; }

int main(void) {
    int i = 0;
    if (0 && tick(&i)) return 1;
    if (!(1 || tick(&i)) || i) return 2;
    int n = i ? 10 / i : tick(&i);
    if (n != 1 || i != 1 || sizeof(i++) != 4 || i != 1) return 3;

    unsigned char hi = 255;
    signed char lo = -1;
    if (lo + hi != 254 || hi + 1 != 256 || ++hi != 0) return 4;
    if (-1 < 1u || -1LL >= 1u || (0 ? 0u : -1) != UINT_MAX) return 5;
    if (UINT64_MAX / 2 != INT64_MAX || UINT64_MAX % 16 != 15) return 6;
    if ((UINT64_MAX >> 63) != 1 || (0x80000000 >> 31) != 1) return 7;
    if ('\052' != 0x2a || '\x2a' != 052 || (3 & 1 == 1) != 1) return 8;
    if (sizeof(void *) != sizeof(long) || sizeof(long long) != 8) return 9;
    if (sizeof('a') != sizeof(int) || sizeof("A\0" "B") != 4) return 10;

    int x = 21, y = 0;
    y = x *= 2;
    if (y != 42 || x != 42 || (x /= 2, x %= 5, x) != 1) return 11;
    x <<= 4;
    x |= 3;
    x &= 18;
    x ^= 2;
    x >>= 4;
    if (x != 1 || !(_Bool)-7 || (bool)-0.0 || (int)(.5f * 84.) != 42) return 12;
    _Static_assert(sizeof(1 ? hi : hi) == sizeof(int), "promote both operands");
    char text[] = {"a" "bc",};
    if (sizeof text != 4 || text[3] != '\0' || text[1] != 'b') return 13;
    int (*callback)(int *) = NULL;
    if (callback != NULL) return 14;
    callback = (x ? &tick : NULL);
    if (callback(&x) != 2) return 15;
    return 42;
}
