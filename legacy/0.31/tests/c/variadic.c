#include <stdarg.h>
#include <stdio.h>
#include <string.h>

static int forward(const char *fmt, ...) {
    va_list args, copy;
    va_start(args, fmt);
    va_copy(copy, args);
    int n = vsnprintf(NULL, 0, fmt, copy);
    va_end(copy);
    char buf[8];
    va_copy(copy, args);
    int written = vsnprintf(buf, sizeof buf, fmt, copy);
    va_end(copy);
    if (written != n || strcmp(buf, "42 2.5 ")) return 1;
    int i = va_arg(args, int);
    double d = va_arg(args, double);
    char *s = va_arg(args, char *);
    va_end(args);
    if (i != 42 || d != 2.5 || strcmp(s, "text")) return 2;
    va_start(args, fmt);
    int printed = vfprintf(stdout, fmt, args);
    va_end(args);
    return n == 12 && printed == n ? i : 3;
}

static int sum(int n, ...) {
    va_list args;
    va_start(args, n);
    int result = 0;
    while (n-- > 0) result += va_arg(args, int);
    va_end(args);
    return result;
}

int main(void) {
    if (sum(0) || sum(9, 1, 2, 3, 4, 5, 6, 7, 8, 9) != 45) return 4;
    return forward("%d %.1f %s\n", (unsigned short)42, 2.5f, "text");
}
