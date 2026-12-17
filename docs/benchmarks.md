# Comparing generated code with optimized C

On an AMD Ryzen 5 7600, the ratio of GCC time to jihoop time exceeded
1.03 on all seven original kernels and seven of ten additional measurements.
The other three were within 3% of parity. Both compilers used
`-O3 -march=native`. These measurements cover specific integer workloads
on one x86-64 Linux host. Several large gains come from doing less work
when the compiler can prove that the result is unchanged.

## Reading the tables

Times are median milliseconds for the complete process. Lower is faster.
The last column divides the two native times before rounding. A value
above 1 favors jihoop. We treat ratios within 3% of 1 as close. This
reporting convention makes no claim of statistical significance.

- GCC native uses GCC 16.2.1. Previous native uses jihoop at
  [83aa9bd](https://github.com/jihoop-lang/jihoop/commit/83aa9bd2a5483ed9c1fdd9a6180c5d0ea9bdd284).
- The two jihoop columns use portable x86-64 `-O3` and
  `-O3 -march=native`. The measurements used the 0.2.0 development
  build at [3ef13a0](https://github.com/jihoop-lang/jihoop/commit/3ef13a066ac5a913316d8ae99251b4b04da70476).
  All jihoop variants compiled the same benchmark and library sources.
  The 0.2.0 x86-64 compiler reproduced all four measured jihoop
  `-O3` and native benchmark binaries byte for byte on this host.
- The [optimization notes](optimization.md) describe the transformations,
  their preconditions and the scalar fallbacks.

## Original kernels

The [jihoop](../bench/kernels.jhp) and [C](../bench/kernels.c) sources
use the same algorithms as the measured revision. The reports retain the
original `.jp` paths and source hashes. See the [24-round measurements](../bench/results/ryzen-5-7600-gcc16-kernels.json)
and the [historical 12-round run](../bench/results/ryzen-5-7600-gcc16.json).

| Workload | Input | GCC native | Previous native | jihoop `-O3` | jihoop native | GCC / jihoop native |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `lcg` | 70,000,000 | 55.049 | 0.172 | 0.170 | 0.166 | 331.433× |
| `mix` | 40,000,000 | 55.046 | 54.843 | 0.170 | 0.166 | 330.715× |
| `gcd` | 1,000,000 | 32.726 | 32.404 | 17.263 | 17.255 | 1.897× |
| `fib` | 38 | 33.849 | 47.219 | 0.169 | 0.164 | 205.879× |
| `dot` | 60,000 | 25.089 | 24.240 | 0.319 | 0.317 | 79.173× |
| `bytes` | 65,536 | 143.965 | 10.220 | 0.271 | 0.267 | 538.992× |
| `stream` | 70,000,000 | 55.748 | 55.175 | 20.691 | 3.666 | 15.207× |

- `lcg` returns only a generator's final state. `mix` returns the result
  of repeated shifts, masks and XORs. The optimizer composes the updates
  algebraically. For recursive Fibonacci, `fib`, it computes each term once.
  The optimized times for these three are dominated by process startup.
- `stream` consumes all 70 million states from the same generator as
  `lcg` and XORs them together. On this CPU, the generated code advances
  32 interleaved sequences using AVX-512. This case measures throughput
  even when every state is needed.
- `gcd` sums a million greatest common divisors. Positive arguments
  permit a binary GCD algorithm.
- `dot` and `bytes` change one element per round before reducing a
  4,096-element i64 dot product or a 32 KiB byte sum. After the initial
  scan, jihoop can update the sum from the changed contribution.

## Additional measurements

The [jihoop](../bench/throughput.jhp) and [C](../bench/throughput.c)
sources include controls for repeating inputs. Both programs start
their three buffers on 64-byte boundaries. See the [individual samples
and checksums](../bench/results/ryzen-5-7600-gcc16-throughput.json).

| Workload | Input | GCC native | Previous native | jihoop `-O3` | jihoop native | GCC / jihoop native |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `dotwin` | 60,000 | 24.730 | 25.131 | 8.288 | 3.717 | 6.654× |
| `dotonce` | 8,192 | 3.816 | 3.748 | 8.295 | 3.721 | 1.026× |
| `bytewin` | 32,768 | 72.317 | 6.418 | 9.710 | 6.258 | 11.556× |
| `above` | 32,768 | 15.250 | 121.995 | 48.447 | 14.068 | 1.084× |
| `axpy` | 50,000 | 20.321 | 122.746 | 0.401 | 0.395 | 51.434× |
| `axpyshift` | 50,000 | 20.747 | 122.696 | 49.480 | 20.704 | 1.002× |
| `fnv` | 40,000,000 | 31.754 | 31.602 | 0.407 | 0.404 | 78.550× |
| `fnvshift` | 40,000,000 | 31.750 | 31.602 | 31.597 | 31.596 | 1.005× |
| `divmod` | 15,000,000 | 54.960 | 76.210 | 32.991 | 32.573 | 1.687× |
| `search` | 1,000,000 | 52.005 | 58.330 | 19.907 | 19.898 | 2.614× |

- `dotwin` and `dotonce` run exactly the same code. The offset of each
  4,096-word dot product is `(37 * i + seed) & 8191`. The longer run can
  reuse a period. The shorter run visits each offset once. The native
  times are close between compilers on this second input.
- `bytewin` sums moving 32 KiB windows. `above` counts signed values
  above a changing threshold in an array of 8,192 words. Neither input
  completes a full period.
- `axpy` updates 4,096 words per round with `x[i] += y[i] * scale`.
  The scale depends on the current array contents. After the first
  update, disjoint vectors let jihoop combine the remaining scales
  and account for pending changes when reading the next scale.
  `axpyshift` keeps the alignment but changes the source vector on
  every round. The two compilers are close on this control.
- `fnv` hashes a repeating 64 KiB byte buffer by XOR and multiplication.
  A runtime check permits skipping equivalent periods. `fnvshift` changes
  the starting offset on each lap, preventing this reuse. Like `dotonce`,
  this control showed a small jihoop lead within the 3% margin.
- `divmod` uses both the signed quotient and remainder by 37 in a
  recurrence. `search` performs a million lower-bound searches on 16,384
  sorted words.

## Procedure

[The runner](../bench/run.py) builds the four binaries once, pins itself
and its children to one logical CPU, and passes the case number, input
size and seed at runtime. It checks inputs of size 0, 3 and 17, warms up
each binary on the measured input, then checks the exact signed 64-bit
output on every timed run. The C programs use unsigned arithmetic for
wrapping operations. Timing includes startup, allocation, initialization,
computation and printing. Compilation is timed separately below.

The tables use CPU 4, seed 424242 and GCC 16.2.1 (Red Hat
16.2.1-3). This host supports AVX2 and AVX-512F/BW/DQ. The order rotates
over 24 rounds, giving each variant six turns in each position. JSON
reports include build flags, SHA-256 hashes and all samples in nanoseconds.

Repeating the [original kernels](../bench/results/ryzen-5-7600-gcc16-kernels-cpu2.json)
and [additional measurements](../bench/results/ryzen-5-7600-gcc16-throughput-cpu2.json)
on CPU 2 with seed 20261216 for 12 rounds put the same 14 cases above
1.03 and the same three controls within 3% of parity.
Other CPUs, working sets and inputs can change the results. These tables
make no performance claims for AArch64 or Wasm.

## Compiler performance

[The self-hosting benchmark](../bench/selfhost.py) builds each compiler
from its own sources with `-O3 -march=native` and verifies a byte-identical
self-build. Both optimized compilers then process the same source tree
from `83aa9bd`, including its original library. After one warmup the
runner alternates their order for 24 trials on CPU 4. The times below
exclude building the compilers and checking output hashes.

| Command | Previous | Current | Previous / current | Output bytes, previous → current |
| --- | ---: | ---: | ---: | ---: |
| `check` | 10.217 | 6.843 | 1.493× | — |
| `build` | 15.368 | 10.806 | 1.422× | 440,278 → 440,278 |
| `build -O3` | 31.629 | 13.617 | 2.323× | 185,501 → 100,463 |

The default build produced identical binaries across versions. Building
the fixed source with portable `-O3` took 57% less time and produced
a 46% smaller executable. See the [compiler measurements](../bench/results/ryzen-5-7600-selfhost.json)
for per-run times and output hashes.

## Reproduce

Use Linux x86-64 with Python 3 and GCC. The quick runs below use the
current default build (`-O0`) in place of the previous compiler.

```sh
./dev bootstrap
python3 -B bench/run.py --quick
python3 -B bench/run.py --suite throughput --quick
```

For the comparison above, extract the earlier compiler in an empty
directory. Choose an allowed logical CPU or omit `--cpu` for automatic
selection.

```sh
mkdir -p out/perf/pristine
git archive 83aa9bd dev compiler lib bootstrap | tar -x -C out/perf/pristine
(cd out/perf/pristine && ./dev bootstrap)
for suite in kernels throughput; do
    python3 -B bench/run.py --suite "$suite" --cpu 4 --repeats 24 --seed 424242 \
        --baseline out/perf/pristine/out/jihoop --json "out/$suite.json"
done
python3 -B bench/selfhost.py out/perf/pristine --cpu 4 --repeats 24 --json out/selfhost.json
```

For the second run use `--cpu 2 --repeats 12 --seed 20261216` with
`bench/run.py`. Use `--cc` for another C compiler or
`--suite throughput --only dotwin dotonce` to compare just the two
dot product inputs.
