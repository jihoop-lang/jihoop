# Optimization

`-O0` is the default. It lowers Core instructions individually and keeps
values in stack slots. Select `-O3` for optimized code. The flags apply to
`build`, `run`, `check` and `emit-core`. Compare these dumps and build a
locally tuned binary on x86-64 Linux.

```sh
./dev
out/jihoop emit-core -O0 examples/option.jhp
out/jihoop emit-core -O3 examples/option.jhp
out/jihoop build -O3 -march=native bench/kernels.jhp -o out/fast
out/fast 6 1000 424242
```

To optimize the compiler itself on this host, run
`out/jihoop build -O3 -march=native compiler/main.jhp -o out/jihoop-opt`.
The resulting `out/jihoop-opt` still takes the usual flags for programs
it builds. The [compiler timings](benchmarks.md#compiler-performance)
use this configuration.

## Shared passes

The [Core optimizer](../compiler/opt/inline.jhp) inlines small straight-line
leaves, propagates constants and copies, folds arithmetic, merges results
with their destinations and removes unused calculations. [Slot analysis](../compiler/opt/facts.jhp)
tracks addresses, contiguous groups of words, reads and writes. The
[rewriter](../compiler/opt/rewrite.jhp) checks for intervening writes
before forwarding a snapshot of a mutable variable. Division and remainder
preserve runtime traps. Reachability runs again after rewriting.

A short-circuit expression used only as a condition can branch straight
to the outcome determined by its left operand. The right operand still
runs on the same path as before. A result used later keeps its value.
Negating a comparison can invert the comparison directly when no operand
can change in between.

### Recursion

A [pure recurrence](../compiler/opt/recurrence.jhp) can use a sliding window
of prior results. For example, `fib(n - 1) + fib(n - 2)` needs only the two
previous terms. The pass accepts an integer argument, a constant lower
threshold, a straight-line base case and multiple self-calls with positive
lags of at most eight. The compiler evaluates the starting terms and
emits a loop that computes each subsequent term once. Filling the window
can visit extra terms, so the pass rejects possible traps, memory accesses,
other calls and lags that could wrap at the threshold.

[Self-tail calls](../compiler/opt/tail.jhp) can become parameter updates
and a loop. The pass can accumulate wrapping i64 sums, products and
associative bitwise operations. It skips functions taking addresses of
locals. For a small scalar body with a single recursive call remaining,
[bounded inlining](../compiler/opt/recursive.jhp) expands three levels.

### Counted loops

[Loop analysis](../compiler/opt/loops.jhp) matches the operations and data
dependencies of a unit-stride loop. Each transformation checks which
values can escape, preserves zero trips and leaves the original final
index visible. The distance from a negative start to a positive limit can
require all 64 bits even though the loop condition uses signed comparison.

- [Affine updates](../compiler/opt/affine.jhp) compose `x = a * x + b`
  modulo 2⁶⁴ by repeated squaring. A second sum of the updated states can
  advance with the same map. The coefficients can be runtime inputs if
  they stay fixed across iterations. Literal coefficients and bounds
  allow the compiler to compose the map in advance. A progression uses
  the closed form with the even factor divided by two before multiplication.
- An XOR, AND, OR or product of successive affine states still needs each
  state. Four independent chains each advance by four steps, and the
  original loop handles the tail. [AVX-512 code](../compiler/opt/stream.jhp)
  uses 32 chains for XOR, AND and OR.
- [Bit transformations](../compiler/opt/bitloop.jhp) built from constant
  shifts, constant masks and XOR are linear over GF(2) if they map zero to
  zero. The compiler finds a polynomial identity among the first 65 powers
  of the 64-bit transformation, including the identity matrix. A dynamic
  count uses a 448-byte read-only table of powers and fewer than 256 scalar
  tail iterations. A fixed count uses one polynomial or leaves a short loop
  alone. Each candidate releases its temporary elimination matrix.
- [Incremental sums](../compiler/opt/incremental.jhp) cover callers that
  modify one element and then call a complete reduction over stable
  arguments. The first iteration runs the full scan. Later iterations can
  subtract the old contribution and add the new one. The old value must
  already have been loaded by the program. A store outside the scan, a
  partial element, or a possible overlap with the second input takes the
  original call. Additional writes and changing arguments prevent the
  transformation.
- [Repeated vector updates](../compiler/opt/updates.jhp) can combine
  calls that add or subtract a scaled vector from another vector. After
  the first call, disjoint input ranges allow the caller to sum the
  remaining scales and apply them in one pass. A scalar read of a
  destination word can see its pending change by applying the scale
  sum to the corresponding source word. Overlap, changing ranges and
  other memory effects keep the original calls.
- [Periodic inputs](../compiler/opt/periodic.jhp) arise when the only
  dependence on the index passes through a constant low-bit mask. A sum
  or XOR of read-only terms can reuse a complete period and its prefix.
  For updates such as `h = (h ^ byte) * a`, the compiler also checks the
  low bits of the state at runtime. When they repeat, a block of length
  `L` maps differences in the starting state to `a^L` times those
  differences. This permits exact affine composition. Otherwise the code
  tries a longer block or continues with the original scalar loop.

## x86-64 code generation

[Register allocation](../compiler/opt/registers.jhp) extends live ranges
over back edges. Values spanning calls can use callee-saved registers or
spill around the call. In a straight-line loop without calls, a register
free for the entire loop can hold a spilled value or a large literal.
The frame contains only necessary storage, keeping
addressable values and groups of words contiguous. [Argument moves](../compiler/opt/calls.jhp)
handle register cycles, stack arguments, Linux syscalls and large returns.

[Instruction selection](../compiler/opt/x86.jhp) folds scaled array indices
and field displacements into memory operands. It can copy a short test to
the back edge and convert simple branches to conditional moves. The latter
requires both arms to preserve flags and avoid speculative pointer reads
or trapping arithmetic. [Signed division](../compiler/opt/division.jhp)
uses shifts or a high multiply for suitable constants and shares work
between adjacent quotients and remainders with unchanged operands.
For a quotient `q` and remainder `r` of `x` by a constant `d`, a
linear combination can use `a*q + b*r = (a - b*d)*q + b*x`.
Zero and `-1` retain hardware division to preserve possible traps.

[Loop selection](../compiler/opt/vector.jhp) handles several exact forms.

- Four vector accumulators sum bytes, words, pairwise operations on two
  arrays or signed comparison results. Byte sums use packed absolute
  differences against zero. SSE2 and AVX2 synthesize i64 products from
  three widening 32-bit products. AVX-512DQ multiplies packed i64 directly.
- In-place updates such as `x[i] += y[i] * scale` check the distance
  between input and output. A potential forward dependency within the
  vector group uses the scalar path. All vector paths accept unaligned
  starts and preserve a scalar tail.
- Copies and fills of at least 32 bytes or 32 words can use forward
  `REP MOVS` or `REP STOS` at the original element width.
- The Euclidean update `(a, b) = (b, a % b)` can use binary GCD for
  positive inputs. Zero and negative inputs retain signed remainder
  semantics, including the overflow trap.

| Option | Vector instructions available on x86-64 |
| --- | --- |
| `-O3` | Portable SSE2 |
| `-O3 -march=native` | SSE2, AVX2 or AVX-512 according to the local host |
| `-O3 -march=x86-64-v3` | Allow AVX2 |
| `-O3 -march=x86-64-v4` | Allow AVX-512F, BW and DQ, including packed i64 multiplication |

`-march=native` requires an x86-64 Linux compiler targeting x86-64. It
reads the intersection of the flags reported by `/proc/cpuinfo` and falls
back to SSE2 if detection fails. Explicit CPU levels also work when
cross-compiling. Generated binaries have no runtime CPU dispatch. Choose
an instruction set supported by the machines that will run them.
AArch64 and wasm32 currently use the shared passes with `-O3`.

## Validation

`./dev test` checks the interpreter and generated programs against
independent Python results and rebuilds the compiler with optimization.
`./dev test --cross` checks default and optimized builds for all three
targets and compares the AVX-512 code generated on each host.

See [measurements and methodology](benchmarks.md) for the optional
comparison with optimized C and the self-hosted compiler benchmark.
The driver and its backends do not invoke a C compiler.
