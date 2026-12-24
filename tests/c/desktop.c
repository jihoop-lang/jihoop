#include <limits.h>
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

#if defined(_WIN32) && defined(_WIN64) && defined(__x86_64__)
#define EXPECT_LONG 4
#define EXPECT_MAX 2147483647
#elif defined(__APPLE__) && defined(__MACH__) && defined(__aarch64__) && defined(__LP64__)
#define EXPECT_LONG 8
#define EXPECT_MAX 9223372036854775807LL
#else
#error unexpected operating system or architecture
#endif

int main(void) {
    if (sizeof(long) != EXPECT_LONG || __SIZEOF_LONG__ != EXPECT_LONG) return 1;
    if (sizeof(void *) != 8 || sizeof(size_t) != 8 || sizeof(ptrdiff_t) != 8) return 2;
    if (sizeof(intptr_t) != 8 || sizeof(uintptr_t) != 8 || sizeof(long long) != 8) return 3;
    if (LONG_MAX != EXPECT_MAX || strtol("9223372036854775807", NULL, 10) != EXPECT_MAX) return 4;
    printf("%ld %zu %lld\n", -42L, sizeof(void *), 4294967297LL);
    return 0;
}
