# Optimization

`-O0` is the default. It lowers Core instructions individually and keeps
values in stack slots. Select `-O3` for optimized code. The flags apply to
`build`, `run`, `check` and `emit-core`. For example, compare these dumps
and build a locally tuned binary on x86-64 Linux.

```sh
./dev
out/jihoop emit-core -O0 examples/option.jp
out/jihoop emit-core -O3 examples/option.jp
out/jihoop build -O3 -march=native bench/kernels.jp -o out/fast
out/fast 6 1000 424242
```

## Shared passes

The [Core optimizer](../compiler/opt/inline.jp) inlines small straight-line
leaves, propagates constants and copies, folds arithmetic, merges results
with their destinations and removes unused calculations. [Slot analysis](../compiler/opt/facts.jp)
tracks addresses, contiguous groups of words, reads and writes. The
[rewriter](../compiler/opt/rewrite.jp) checks for intervening writes
before forwarding a snapshot of a mutable variable. Division and remainder
preserve runtime traps. Reachability runs again after rewriting.

[Self-tail calls](../compiler/opt/tail.jp) can become parameter updates
and a loop. The pass can accumulate wrapping i64 sums, products and
associative bitwise operations. It skips functions taking addresses of
locals. For a small scalar body with a single recursive call remaining,
[bounded inlining](../compiler/opt/recursive.jp) expands three levels.

[Affine recurrence evaluation](../compiler/opt/affine.jp) recognizes
a unit-stride loop with one state variable updated by a constant map
`x = a * x + b`. If only the final state and counter are observable,
the pass composes the map by repeated squaring in at most 64 iterations.
This is exact for wrapping i64 arithmetic. The pass rejects loops with
other effects, including a checksum that consumes each state.

## x86-64 code generation

[Register allocation](../compiler/opt/registers.jp) extends live ranges
across loop back edges and reserves callee-saved registers for values
that span calls. A value crossing one call may instead be saved around
that instruction. Addressable values and grouped arguments stay in the frame.
[Instruction selection](../compiler/opt/x86.jp) uses immediate operands
and branches directly on comparison flags when possible. Short loop tests can be copied
to the back edge.

[Loop selection](../compiler/opt/loops.jp) checks for a unit-stride
counted loop with an independent limit, one accumulator and no other
visible updates. It can sum unsigned bytes or i64 elements and combine
two i64 arrays before summing. For byte sums, packed absolute differences
against zero produce partial sums. Four vector accumulators process
whole chunks with unaligned loads and the original scalar loop handles
any tail. For i64 products SSE2 and AVX2 use three widening 32-bit
products, while AVX-512DQ can multiply packed 64-bit values directly.
The initial accumulator and final loop index remain observable.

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

`./dev test` checks the arithmetic interpreter against the generated
program, checks optimized code against independent Python results and
rebuilds the compiler with optimization enabled. `./dev test --cross`
checks both default and optimized builds for all three targets.

Run `python3 -B bench/run.py` on x86-64 Linux to compare the two
[kernel implementations](../bench/). This optional comparison needs
Python 3 and a C compiler. The driver and its backends do not invoke GCC. See
[measurements and methodology](benchmarks.md) for the full data.
