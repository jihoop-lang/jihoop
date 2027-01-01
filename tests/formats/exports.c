// Compile as both C and C++. All prototypes come from jihoop header.
// Including a declaration twice must also work for a two-word result.
#include "sample.h"
#include "light.h"
#include "sample.h"
#include "mix.h"
#include "sampleWithFourAdditionalArguments.h"
#include "main.h"

int main(void) {
    static const unsigned char trace[] = {'1', '0', '1'};
    static const unsigned char expected[] = {'#', '#', '.', '\n'};
    static const uint64_t bits[] = {0, 1, 2, UINT64_MAX, UINT64_C(1) << 63};
    if (jihoop_main() != 1) return 1;
    uint64_t state = 0;
    for (unsigned i = 0; i < sizeof expected; ++i) {
        struct JhlPair_jihoop_sample s = jihoop_sample(trace, sizeof trace, state);
        if (s.second != expected[i]) return 2;
        state = s.first;
    }
    if (jihoop_sample(trace, sizeof trace, state).second != 256) return 3;
    if (jihoop_sample(0, 0, 0).second != '\n') return 4;
    for (unsigned i = 0; i < 625; ++i) {
        uint64_t a = bits[i % 5], b = bits[(i / 5) % 5];
        uint64_t c = bits[(i / 25) % 5], d = bits[i / 125];
        uint64_t lit = c && !b ? !a : !!a;
        if (jihoop_light(a, b, c) != lit) return 5;
        struct JhlPair_jihoop_mix r = jihoop_mix(a, 5, b, c, UINT64_MAX, d);
        if (r.first != (uint64_t)(a ? !c : !!d)) return 6;
        if (r.second != (uint64_t)(4 + (b ? 7 : 3) + !!d)) return 7;
        struct JhlPair_jihoop_sampleWithFourAdditionalArguments v =
            jihoop_sampleWithFourAdditionalArguments(trace, sizeof trace, a, i % 3, b, c);
        if (v.first != (uint64_t)(b ? !a : !c) || v.second != trace[i % 3]) return 8;
    }
    return 0;
}
