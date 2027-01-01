#include <stddef.h>

enum Kind { zero, odd = 3, even };
typedef struct Pair { short a, b; } Pair;

static int fib(int n) {
    return n < 2 ? n : fib(n - 1) + fib(n - 2);
}

static int sum(size_t count, const int values[]) {
    int result = 0;
    for (size_t i = 0; i < count; ++i) result += values[i];
    return result;
}

static Pair swap(Pair p) {
    Pair result = {p.b, p.a};
    return result;
}

int main(void) {
    int n = 0, skip = 0;
    for (int i = 0; i < 10; i++) {
        switch (i % 4) {
        case 0: continue;
        case 1: n++;
        case 2: n += 2; break;
        default: skip++;
        }
    }
    if (n != 13 || skip != 2 || zero != 0 || even != 4) return 1;
    do {
        --n;
        if (n == 11) continue;
        if (n == 10) break;
    } while (n > 0);
    if (n != 10 || fib(n) != 55) return 2;
    int matrix[][3] = {{1, 2}, {4, 5, 6}};
    int (*row)[3] = matrix;
    if (row[0][2] != 0 || sum(3, row[1]) != 15) return 3;
    int *p = &matrix[1][1];
    *p++ = 36;
    if (p - row[1] != 2 || 1[row[1]] + *p != 42) return 4;
    Pair pair = {0, 42};
    Pair *ref = &pair;
    *ref = swap(pair);
    if (ref->a != 42 || ref->b != 0) return 5;
    { int n = 1; if (n != 1) return 6; }
    {
        struct Pair { int value; };
        struct Pair local = {42};
        if (local.value != 42) return 7;
    }
    struct Pair again = {1, 2};
    if (again.b != 2) return 8;
    return n + 32;
}
