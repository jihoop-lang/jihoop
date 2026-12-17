// Matched to throughput.jhp. All supplied inputs fit the signed loop
// counters. Use unsigned arithmetic for products and wrapping checksums.
#include <inttypes.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

static int64_t decimal(const char *s) {
    int64_t n = 0;
    for (int64_t i = 0; s[i]; ++i)
        n = n * 10 + s[i] - '0';
    return n;
}

static uint64_t dot(const uint64_t *x, const uint64_t *y, int64_t len) {
    uint64_t sum = 0;
    for (int64_t i = 0; i < len; ++i)
        sum += x[i] * y[i];
    return sum;
}

static uint64_t byte_sum(const uint8_t *x, int64_t len) {
    uint64_t sum = 0;
    for (int64_t i = 0; i < len; ++i)
        sum += x[i];
    return sum;
}

static int64_t above(const uint64_t *x, int64_t len, int64_t threshold) {
    int64_t count = 0;
    for (int64_t i = 0; i < len; ++i)
        count += (int64_t)x[i] > threshold;
    return count;
}

static void axpy(uint64_t *x, const uint64_t *y, int64_t len, uint64_t scale) {
    for (int64_t i = 0; i < len; ++i)
        x[i] += y[i] * scale;
}

static int64_t lower_bound(const uint64_t *data, int64_t len, int64_t key) {
    int64_t lo = 0, hi = len;
    while (lo < hi) {
        int64_t mid = (lo + hi) >> 1;
        if ((int64_t)data[mid] < key) lo = mid + 1;
        else hi = mid;
    }
    return lo;
}

int main(int argc, char **argv) {
    if (argc != 4) return 2;
    int64_t id = decimal(argv[1]), n = decimal(argv[2]), seed = decimal(argv[3]);
    // Match the alignment of the three consecutive arena allocations.
    uint64_t *x = aligned_alloc(64, 16384 * sizeof(*x));
    uint64_t *y = aligned_alloc(64, 16384 * sizeof(*y));
    uint8_t *data = aligned_alloc(64, 98304);
    if (!x || !y || !data) return 1;
    for (int64_t i = 0; i < 16384; ++i) {
        x[i] = (i * 57829 + seed) & 65535;
        y[i] = i * 31 + 7;
    }
    for (int64_t i = 0; i < 98304; ++i)
        data[i] = (uint8_t)((i * 13 + seed) ^ (i >> 7));

    uint64_t total = 0;
    if (id == 1) {
        for (int64_t i = 0; i < n; ++i)
            total += dot(x + ((i * 37 + seed) & 8191), y, 4096);
    } else if (id == 2) {
        for (int64_t i = 0; i < n; ++i)
            total += byte_sum(data + ((i * 1531 + seed) & 65535), 32768);
    } else if (id == 3) {
        for (int64_t i = 0; i < n; ++i)
            total += above(x, 8192, (i * 7919 + seed) & 65535);
    } else if (id == 4) {
        for (int64_t i = 0; i < n; ++i)
            axpy(x, y, 4096, x[i & 4095] & 63);
        total = dot(x, y, 4096);
    } else if (id == 5) {
        total = seed;
        for (int64_t i = 0; i < n; ++i)
            total = (total ^ data[i & 65535]) * UINT64_C(1099511628211);
    } else if (id == 6) {
        // |state| stays below 40 billion for the measured inputs.
        int64_t state = seed;
        for (int64_t i = 0; i < n; ++i)
            state = state / 37 - (state % 37) * 1000000007 + i;
        total = (uint64_t)state;
    } else if (id == 7) {
        int64_t key = seed;
        for (int64_t i = 0; i < n; ++i) {
            key = (key * 1664525 + 1013904223) & 524287;
            total += lower_bound(y, 16384, key);
        }
    } else if (id == 8) {
        // Shift the start on every lap. No full input cycle repeats.
        total = seed;
        for (int64_t i = 0; i < n; ++i)
            total = (total ^ data[(i + (i >> 16)) & 65535]) * UINT64_C(1099511628211);
    } else if (id == 9) {
        // Keep 64-byte alignment but vary the source vector each round.
        for (int64_t i = 0; i < n; ++i)
            axpy(x, y + ((i * 8) & 8191), 4096, x[i & 4095] & 63);
        total = dot(x, y, 4096);
    } else return 2;
    free(x);
    free(y);
    free(data);
    int64_t value = total <= INT64_MAX ? (int64_t)total : -1 - (int64_t)(UINT64_MAX - total);
    printf("%" PRId64 "\n", value);
    return 0;
}
