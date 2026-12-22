// Compile with both the system driver and jihoop cc to check the C ABI.
#include <stddef.h>
#include <stdint.h>
#include <stdbool.h>

union Value { double real; uint64_t bits; };
struct Packet {
    int8_t tag;
    int16_t offsets[3];
    union Value value;
    float samples[2];
    float (*transform)(float);
};

// Exhaust both register classes on both Linux targets. Verify positions,
// including narrow stack arguments whose high bytes are unspecified.
#define PARAMS int8_t a, float b, int16_t c, double d, int32_t e, float f, \
    int64_t g, double h, uint8_t i, float j, uint16_t k, double l, uint32_t m, \
    float n, uint64_t o, double p, int8_t q, float r, int16_t s, double t

double mixed(PARAMS) {
    return a == -1 && b == 2.25f && c == -300 && d == -4.5 && e == -5 &&
           f == 6.5f && g == -7 && h == 8.5 && i == 255 && j == -10.25f &&
           k == 65535 && l == 12.5 && m == UINT32_MAX && n == 14.25f &&
           o == UINT64_MAX && p == 16.5 && q == -127 && r == -18.5f &&
           s == -19000 && t == 20.25 ? 42.5 : -1;
}

double invoke(double (*call)(PARAMS)) {
    return call(-1, 2.25f, -300, -4.5, -5, 6.5f, -7, 8.5, 255, -10.25f,
                65535, 12.5, UINT32_MAX, 14.25f, UINT64_MAX, 16.5,
                -127, -18.5f, -19000, 20.25);
}

bool inspect(struct Packet *packet, size_t size, size_t alignment, size_t offset) {
    if (size != sizeof(*packet) || alignment != _Alignof(struct Packet) ||
        offset != offsetof(struct Packet, transform) || packet->tag != -3 ||
        packet->offsets[1] != -312 || packet->value.real != 42.25 ||
        !packet->transform) return false;
    packet->samples[1] = packet->transform(packet->samples[0]);
    packet->value.bits = UINT64_C(0xbff0000000000000);
    return true;
}

int8_t narrow(bool value) { return value ? -128 : 127; }
