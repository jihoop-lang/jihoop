#include <stdio.h>
#include <string.h>

int main(void) {
    char buf[64];
    if (snprintf(NULL, 0, "%#08x", 42u) != 8) return 1;
    if (snprintf(buf, 5, "%-5.3s!", "abcdef") != 6 || strcmp(buf, "abc ")) return 2;
    if (snprintf(buf, 1, "long") != 4 || buf[0] != 0) return 3;
    if (sprintf(buf, "%+06d %#x %.0d %#.0o", -7, 42u, 0, 0u) != 14 ||
            strcmp(buf, "-00007 0x2a  0")) return 4;
    signed char small = -1;
    unsigned short large = 65535;
    printf("%hhd %hu %*.*f %.*s %08.3u\n", small, large, -7, 2, 2.125f, 3, "word", 4u);
    printf("%.0f %.0f %.2e %.3g %#.4g %g %.1f\n", 2.5, 3.5, 9.999, 0.000042, 123.0, 4200000.0, -0.0);
    printf("%d %.0f %d %.0f %d %.0f %d %.0f %d %.0f %d %.0f %d %.0f %d %.0f %d %.0f\n",
           1, 2.0, 3, 4.0, 5, 6.0, 7, 8.0, 9, 10.0, 11, 12.0, 13, 14.0, 15, 16.0, 17, 18.0);
    return 42;
}
