// Exercise the existing C peer as source code in the same translation unit.
#include "../abi.c"

static float half(float x) { return x / 2; }

int main(void) {
    struct Packet packet = {-3, {123, -312, 5}, {42.25}, {3.5f, 0}, half};
    if (!inspect(&packet, sizeof packet, _Alignof(struct Packet),
                 offsetof(struct Packet, transform))) return 1;
    if (packet.samples[1] != 1.75 || packet.value.real != -1.0) return 2;
    if (narrow(true) != -128 || narrow(false) != 127) return 3;
    if (invoke(mixed) != 42.5) return 4;
    return 42;
}
