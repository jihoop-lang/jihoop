#include <stddef.h>

typedef int Number;
typedef int Number;
typedef struct Point { Number x, y; } Point;
struct Path { char name[4]; Point route[3]; };
_Static_assert(offsetof(struct Path, route[1].y) == 16, "nested offset");
static Point *origin = &(Point){.y = 2};
static int *sequence = (int[]){1, [2] = 3};

static int sum(register int n, const int a[restrict static 2]) {
    auto int result = 0;
    for (register int i = 0; i < n; ++i) result += a[i];
    return result;
}

static Point point(int x, int y) {
    return (Point){.x = x, .y = y};
}

int main(void) {
    int i = 1;
    Point *p = &(Point){++i, 3};
    if (i != 2 || p->x != 2 || p->y != 3) return 1;
    if (sizeof (int[]){++i, ++i, ++i} != 3 * sizeof(int) || i != 2) return 2;
    if (sizeof (Point){0}.x != sizeof(int)) return 3;
    if ((char[]){"ok"}[1] != 'k' || ++(int){41} != 42) return 4;
    if (origin->x || origin->y != 2 || sequence[1] || sequence[2] != 3) return 5;
    p->x += 4;
    origin->x = 14;
    *p = point(p->x, (Point){7, 9}.y);
    return sum(3, (int[]){p->x, p->y, origin->x + 13});
}
