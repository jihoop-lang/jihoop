#include <stdlib.h>
#include <stdint.h>
#include <limits.h>
#include <string.h>
#include <assert.h>

int main(void) {
    char *end;
    const char *none = "   +xyz";
    assert(strtol(none, &end, 10) == 0 && end == none);
    assert(strtol(" -0x2ax", &end, 0) == -42 && *end == 'x');
    assert(strtoul("052.", &end, 0) == 42 && *end == '.');
    assert(strtol("0x", &end, 16) == 0 && *end == 'x');
    assert(strtoul("-1", NULL, 10) == ULONG_MAX && strtol("16", NULL, 36) == 42);
    assert(strtol("9999999999999999999999!", &end, 10) == LONG_MAX && *end == '!');
    assert(strtol("-9999999999999999999999", NULL, 10) == LONG_MIN);
    assert(strtoll("-9223372036854775808", NULL, 10) == LLONG_MIN);
    assert(strtoull("18446744073709551615", NULL, 10) == ULLONG_MAX);
    assert(strtoull("18446744073709551616", NULL, 10) == ULLONG_MAX);
    assert(labs(atol("-42")) == 42 && llabs(atoll("-5000000000")) == 5000000000LL);
    char *p = realloc(NULL, 4);
    assert(p);
    strcpy(p, "xyz");
    p = realloc(p, 10000);
    assert(p && !strcmp(p, "xyz"));
    char *other = realloc(p, SIZE_MAX);
    assert(!other && !strcmp(p, "xyz"));
    p = realloc(p, 2);
    assert(p && p[0] == 'x' && p[1] == 'y');
    free(p);
    return 42;
}
