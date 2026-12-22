#include <stddef.h>

struct Pair { int a, b; };
struct Table { int kind; struct Pair pair; int data[3]; };
union Value { int integer; double real; };

enum { last = 4 };
static int entries[] = {[last] = 21, [1] = 11, 10};
static struct Table table = {.data[1] = 20, 22, .pair = {.b = 6, .a = 1}};
static int calls;

static int next(void) { return ++calls; }

int main(void) {
    _Static_assert(sizeof entries == 5 * sizeof(int), "inferred array bound");
    if (entries[0] != 0 || entries[2] != 10 || entries[4] != 21) return 1;
    if (table.kind || table.pair.a != 1 || table.pair.b != 6 || table.data[2] != 22) return 2;
    union Value value = {.real = 42.5};
    if (value.real != 42.5) return 3;
    int rows[][2] = {next(), next(), next(), 4, 5};
    if (sizeof rows != 6 * sizeof(int) || calls != 3 || rows[1][0] != 3 || rows[2][1] != 0) return 4;
    struct Pair pairs[] = {[1].a = 12, 30, [4] = {2, 3}};
    if (sizeof pairs != 5 * sizeof(struct Pair) || pairs[1].a + pairs[1].b != 42) return 5;
    char names[][4] = {"a", "bc", "def"};
    if (sizeof names != 12 || names[2][2] != 'f' || names[1][2] != 0) return 6;
    return table.data[1] + table.data[2];
}
