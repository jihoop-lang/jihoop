#define SCALE(value, power) value ## p ## power

_Static_assert(sizeof(0x1p0f) == sizeof(float), "single precision");
_Static_assert(sizeof(0X.8P+1) == sizeof(double), "double precision");
_Static_assert((int)0x1.5p5 == 42, "hexadecimal constant expression");

static unsigned bits32(float x) {
    union { float value; unsigned bits; } u = {.value = x};
    return u.bits;
}

static unsigned long long bits64(double x) {
    union { double value; unsigned long long bits; } u = {.value = x};
    return u.bits;
}

int main(void) {
    if (0x1.p0 != 1.0 || 0X.8P+1 != 1.0 || SCALE(0x1.5, 5) != 42.0) return 1;
    if (bits32(0x1.000001p0f) != 0x3f800000U) return 2;
    if (bits32(0x1.000001000000000000001p0F) != 0x3f800001U) return 3;
    if (bits32(0x1.000003p0f) != 0x3f800002U) return 4;
    if (bits64(0x1.00000000000008p0) != 0x3ff0000000000000ULL) return 5;
    if (bits64(0x1.0000000000000800000001p0) != 0x3ff0000000000001ULL) return 6;
    if (bits64(0x1.00000000000018p0) != 0x3ff0000000000002ULL) return 7;
    if (bits32(0x1p-149f) != 1 || bits64(0x1p-1074) != 1) return 8;
    if (bits64(0x1.8p-1074) != 2 || bits64(0x0.fffffffffffff8p-1022) != 0x10000000000000ULL) return 9;
    if (bits32(0x1.fffffep127f) != 0x7f7fffffU) return 10;
    if (bits64(0x1.fffffffffffffp1023) != 0x7fefffffffffffffULL) return 11;
    if (bits64(-0x0p0) != 0x8000000000000000ULL) return 12;
    if (bits64(0x1.00000000000000000001p-1075) != 1 || 0x0p999999999999999999999999 != 0.0) return 13;
    return (int)0x2a000000000000000000p-72;
}
