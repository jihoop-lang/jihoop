# Comparing generated code with optimized C

On one Ryzen 5 7600, jihoop's tuned byte sum ran **12.2 times as fast**
as the C loop compiled by GCC. GCC was faster on recursive Fibonacci.
The scalar mix and the state-by-state generator were within 1% of each
other. These are local measurements of seven integer workloads.

## Measured results

The sources are [kernels.jp](../bench/kernels.jp) and
[kernels.c](../bench/kernels.c) at
[2e42b75](https://github.com/jihoop-lang/jihoop/commit/2e42b75aa2a8c3cf7e999bc1c91db7d222d06b66).
See [individual samples, build commands and checksums](../bench/results/ryzen-5-7600-gcc16.json).

Times are median milliseconds for a complete process. Lower is faster.
GCC and the last jihoop column both use `-O3 -march=native`.

| Workload | Input | GCC 16.2.1 | jihoop default | jihoop `-O3` | jihoop native |
| --- | ---: | ---: | ---: | ---: | ---: |
| Generator, final state | 70,000,000 | 55.053 | 164.229 | 0.180 | 0.177 |
| Generator, XOR of all states | 70,000,000 | 55.043 | 218.859 | 54.959 | 54.962 |
| Shift and XOR mix | 40,000,000 | 55.044 | 203.231 | 54.964 | 54.958 |
| Euclidean GCD sum | 1,000,000 | 32.723 | 35.213 | 32.059 | 32.045 |
| Recursive Fibonacci | 38 | 33.871 | 260.343 | 46.524 | 46.582 |
| 4,096-element i64 dot product | 60,000 rounds | 25.106 | 962.107 | 58.172 | 25.791 |
| 32 KiB unsigned byte sum | 65,536 rounds | 144.196 | 5,030.689 | 18.375 | 11.804 |

The first two programs share the update `x = x * 1664525 + 1013904223`.
When only the final state is used, the [affine pass](optimization.md)
composes updates by exponentiation by squaring. The optimized run takes
at most 64 iterations and most of its measured time is process startup.
Its timing says little about the throughput of generating every value.
The second program consumes all 70 million states and prevents that
transformation.

Each array case changes one element before every reduction. Both use
repeated scans of small buffers that fit in cache. The byte sum uses
packed sums of absolute differences against zero, while the dot product
uses packed 64-bit multiplication on this CPU. A streaming workload over
a much larger working set can give different results.

## Reproduce

Use Linux x86-64. Install GCC and Python 3 for this optional comparison.

```sh
./dev bootstrap
python3 -B bench/run.py --cpu 4 --repeats 12 --json out/timings.json
```

Choose an allowed logical CPU on your system or omit `--cpu` for automatic
selection. Use `--cc` for a different C compiler, `--seed` for another
runtime seed or `--only dot bytes` to limit the cases. Use `--quick` for
a short correctness check. Small inputs accentuate startup overhead.

[The runner](../bench/run.py) builds four executables once. On each
workload it checks three short inputs and warms up each variant on the
full input. It supplies the workload, problem size and seed at runtime,
pins the processes to one logical CPU and rotates the order each round.
It checks the full signed 64-bit output on every trial. The C source
uses unsigned arithmetic for wrapping operations. Timing includes startup,
initialization, computation and printing the result. Compilation time is
excluded.

This run used Linux x86-64, AMD Ryzen 5 7600, logical CPU 4, seed 424242,
GCC 16.2.1 and jihoop 0.2.0-dev. The CPU exposes AVX2 and AVX-512F/BW/DQ.
The 12 measured rounds give each executable three turns in each position.
No AArch64 or Wasm performance claims are based on these measurements.
