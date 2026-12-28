#include <stdio.h>
#include <string.h>

#define STRING_RAW(x) #x
#define STRING(x) STRING_RAW(x)
#define JOIN_RAW(a, b) a ## b
#define JOIN(a, b) JOIN_RAW(a, b)
#define LABEL(a, b, c) a ## b ## c
#define APPEND_U(x) x ## u
#define LEFT 4
#define RIGHT 2
#define NUMBER JOIN(LEFT, RIGHT)
#define FIELD value
#define SUM(a, b) ((a) + (b))
#define PRINT(...) printf(__VA_ARGS__)
#define LOG(prefix, ...) PRINT(prefix ": %s=%d\n", __VA_ARGS__)
#define TEXT(...) #__VA_ARGS__
#define IGNORE(x) 0
#define HEX(digits) 0x ## digits
#define SCALE(a, b) a ## e ## + ## b

#if HEX(2A) != 42
#error pasted number in conditional
#endif
#if 0
int ignored = 09;
#endif

int main(void) {
    if (strcmp(__func__, "main") || sizeof __func__ != 5) return 9;
    int JOIN(FIELD, NUMBER) = NUMBER;
    int LABEL(a, , b) = 1;
    if (JOIN(, ab) != JOIN(ab, ) || ab != 1) return 1;
    if (strcmp(STRING_RAW(LEFT), "LEFT") || strcmp(STRING(NUMBER), "42")) return 2;
    if (strcmp(STRING_RAW( a  /* comment */ + b(c, 2) ), "a + b(c, 2)")) return 3;
    if (strcmp(STRING_RAW("a\nb" '\x41' 0.50f), "\"a\\nb\" '\\x41' 0.50f")) return 4;
    if (strcmp(STRING_RAW(SUM(1)), "SUM(1)") || IGNORE(SUM(1))) return 5;
    if (strcmp(TEXT(x, y, z), "x, y, z") || strcmp(TEXT(), "")) return 6;
    if (strcmp(STRING(STRING_RAW(x)), "\"x\"") || APPEND_U(0xff) != 255u) return 7;
    if (SUM(SUM(1, 1), 40) != 42 || (3 JOIN_RAW(<, =) 2)) return 8;
    if (HEX(2A) != 42 || SCALE(4.2, 1) != 42.0) return 10;
    if (strcmp(STRING_RAW(1e+ 0x 08 1.2.3), "1e+ 0x 08 1.2.3") || IGNORE(2e)) return 11;
    LOG("demo", STRING(JOIN(FIELD, NUMBER)), SUM(40, 2));
    return value42;
}
