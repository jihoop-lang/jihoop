// Matched to kernels.jhp. Use unsigned arithmetic for wrapping operations.
#include <inttypes.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

static int64_t decimal(const char *s) {
    int64_t value = 0;
    for (int64_t i = 0; s[i]; ++i)
        value = value * 10 + s[i] - '0';
    return value;
}

static uint64_t lcg(int64_t n, uint64_t x) {
    for (int64_t i = 0; i < n; ++i)
        x = x * 1664525 + 1013904223;
    return x;
}

// Consume every state to prevent jump-ahead evaluation of the recurrence.
static uint64_t stream(int64_t n, uint64_t x) {
    uint64_t checksum = 0;
    for (int64_t i = 0; i < n; ++i) {
        x = x * 1664525 + 1013904223;
        checksum ^= x;
    }
    return checksum;
}

static uint64_t mix(int64_t n, uint64_t x) {
    for (int64_t i = 0; i < n; ++i) {
        x ^= x << 13;
        x ^= (x & INT64_MAX) >> 7;
        x ^= x << 17;
    }
    return x;
}

static int64_t gcd(int64_t a, int64_t b) {
    while (b != 0) {
        int64_t t = a % b;
        a = b;
        b = t;
    }
    return a;
}

static uint64_t gcd_sum(int64_t n, int64_t seed) {
    uint64_t sum = 0;
    for (int64_t i = 0; i < n; ++i)
        sum += gcd(seed + i * 17, i + 123457);
    return sum;
}

static int64_t fib(int64_t n) {
    if (n < 2) return n;
    return fib(n - 1) + fib(n - 2);
}

static uint64_t dot(const uint64_t *x, const uint64_t *y, int64_t len) {
    uint64_t sum = 0;
    for (int64_t i = 0; i < len; ++i)
        sum += x[i] * y[i];
    return sum;
}

static uint64_t dots(int64_t n, int64_t seed) {
    uint64_t *x = malloc(4096 * sizeof(*x));
    uint64_t *y = malloc(4096 * sizeof(*y));
    if (!x || !y) exit(1);
    for (int64_t i = 0; i < 4096; ++i) {
        x[i] = (i * 13 + seed) & 1023;
        y[i] = (i * 29 + seed) & 1023;
    }
    uint64_t sum = 0;
    for (int64_t round = 0; round < n; ++round) {
        x[round & 4095] += 1;
        sum += dot(x, y, 4096);
    }
    free(x);
    free(y);
    return sum;
}

static uint64_t byte_sum(const uint8_t *data, int64_t len) {
    uint64_t sum = 0;
    for (int64_t i = 0; i < len; ++i)
        sum += data[i];
    return sum;
}

static uint64_t bytes(int64_t n, int64_t seed) {
    uint8_t *data = malloc(32768);
    if (!data) exit(1);
    for (int64_t i = 0; i < 32768; ++i)
        data[i] = (uint8_t)(i * 13 + seed);
    uint64_t sum = 0;
    for (int64_t round = 0; round < n; ++round) {
        data[round & 32767] += 1;
        sum += byte_sum(data, 32768);
    }
    free(data);
    return sum;
}

int main(int argc, char **argv) {
    if (argc != 4) return 2;
    int64_t id = decimal(argv[1]), n = decimal(argv[2]), seed = decimal(argv[3]);
    uint64_t result;
    switch (id) {
        case 1: result = lcg(n, seed); break;
        case 2: result = mix(n, seed); break;
        case 3: result = gcd_sum(n, seed); break;
        case 4: result = fib(n); break;
        case 5: result = dots(n, seed); break;
        case 6: result = bytes(n, seed); break;
        case 7: result = stream(n, seed); break;
        default: return 2;
    }
    int64_t value = result <= INT64_MAX ? (int64_t)result : -1 - (int64_t)(UINT64_MAX - result);
    printf("%" PRId64 "\n", value);
    return 0;
}
