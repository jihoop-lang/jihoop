#include <limits.h>
#include <stddef.h>
#include <stdint.h>

#define TYPE_IS(x, type) _Generic((x), type: 1, default: 0)
#define CHAR_KIND(x) _Generic((x), char: 1, signed char: 2, unsigned char: 3)
#define RANK(x) _Generic((x), int: 1, unsigned: 2, long: 3, unsigned long: 4, \
                         long long: 5, unsigned long long: 6)

_Static_assert(CHAR_KIND((char)1) == 1, "plain char");
_Static_assert(CHAR_KIND((signed char)1) == 2, "signed char");
_Static_assert(CHAR_KIND((unsigned char)1) == 3, "unsigned char");
_Static_assert(TYPE_IS((_Bool)1, _Bool) && TYPE_IS((short)1, short), "no promotion");
_Static_assert(TYPE_IS(0x1p0f, float) && TYPE_IS(1.0, double), "precision");
_Static_assert(RANK(1) == 1 && RANK(1U) == 2 && RANK(1L) == 3, "integer suffix");
_Static_assert(RANK(1ul) == 4 && RANK(1LL) == 5 && RANK(1ull) == 6, "wide suffix");
_Static_assert(RANK(LONG_MIN) == 3 && RANK(LONG_MAX) == 3 && RANK(ULONG_MAX) == 4, "limits");
_Static_assert(TYPE_IS(sizeof(int), size_t) && TYPE_IS(SIZE_MAX, size_t), "size");
_Static_assert(TYPE_IS(INTPTR_MIN, intptr_t) && TYPE_IS(UINTPTR_MAX, uintptr_t), "pointer limits");
_Static_assert(TYPE_IS((int *)0 - (int *)0, ptrdiff_t), "pointer difference");
_Static_assert(RANK(1U + 1L) == (sizeof(long) > 4 ? 3 : 4), "unsigned int and long");
_Static_assert(RANK(1UL + 1LL) == (sizeof(long) > 4 ? 6 : 5), "unsigned long and long long");
_Static_assert(RANK(2147483648) == (sizeof(long) > 4 ? 3 : 5), "decimal rank");
_Static_assert(RANK(0xffffffff) == 2 && RANK(0xffffffffL) == (sizeof(long) > 4 ? 3 : 4), "hex rank");

int unused(void);
extern int missing;
static int twice(int x) { return 2 * x; }
static double twice_real(double x) { return 2.0 * x; }
#define SCALE(x) _Generic((x), default: twice, double: twice_real)(x)

_Static_assert(TYPE_IS(twice, int (*)(int)) && TYPE_IS("text", char *), "decay");
_Static_assert(_Generic(unused(), int: 1, default: missing), "no link dependency");
static int answer = _Generic(missing, default: unused(), int: 42);
static int *selected = _Generic(1, int: &answer, default: &missing);
typedef struct Pair { int a; int b; } Pair;

int main(void) {
    int i = 21, j = 40;
    if (SCALE(i++) != 42 || i != 22 || SCALE(1.25) != 2.5) return 1;
    _Generic(i++, default: i, int: j) += 2;
    if (j != 42 || i != 22) return 2;
    const char text[] = "yes";
    if (_Generic(text, char *: 1, const char *: 2) != 2) return 3;
    if (sizeof(_Generic(0, int: text, default: i)) != 4) return 4;
    if (_Generic((void)0, default: 4) != 4) return 5;
    int a[] = {_Generic(i++, int: _Generic((float)i, default: ++j, float: 13)), 29};
    if (a[0] + a[1] != 42 || j != 42 || i != 22) return 6;
    if (_Generic((Pair){1, 2}, Pair: (Pair){40, 2}, default: (Pair){0, 0}).a != 40) return 7;
    if (_Generic(i, default: 1 ? i++, 42 : 3, double: j++) != 42 || i != 23 || j != 42) return 8;
    if (_Generic(&i, int *: 1, void *: 2, default: 3) != 1) return 9;
    struct Record;
    struct Record *p = 0;
    int size = _Generic(p, default: sizeof(struct Record { int x; }), struct Record *: sizeof(struct Record));
    if (size != 4 || sizeof(*p) != 4) return 10;
    typedef int Row[2];
    const Row row = {40, 2};
    if (!TYPE_IS(row, const int *) || !TYPE_IS(&row, const int (*)[2])) return 11;
    const struct { Row value; } table = {{40, 2}};
    if (!TYPE_IS(&table.value, const int (*)[2])) return 12;
    return *selected;
}
