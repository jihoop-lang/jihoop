// Link this caller with the Microsoft x64 COFF object from windows_abi.jhl.
#include <stdint.h>

typedef struct {
    uint64_t weight;
    uint64_t tag;
} WindowsSample;

extern WindowsSample jihoop_main(const unsigned char *input, uint64_t length,
                                 uint64_t a, uint64_t b, uint64_t c, uint64_t d);

int main(void) {
    static const unsigned char input[] = {'A', 0, 'B'};
    WindowsSample empty = jihoop_main(0, 0, 1, 2, 3, 4);
    if (empty.weight != 100 || empty.tag != UINT64_C(0x300000007)) return 1;
    for (uint64_t i = 1; i <= 256; ++i) {
        uint64_t a = i * UINT64_C(0xff00112233445566);
        uint64_t b = a ^ UINT64_C(0x1020304050607080);
        uint64_t c = i + 3;
        uint64_t d = 2 * i;
        uint64_t n = 2 + i % 2;
        uint64_t seed = n == 3 ? UINT64_C(0x100000000) : 67;
        WindowsSample s = jihoop_main(input, n, a, b, c, d);
        if (s.weight != seed + a + 7 * b + 11 * c + 13 * d) return 2;
        if (s.tag != (((a ^ b) << 32) | (c ^ d))) return 3;
    }
    return 0;
}
