# Optimization

`-O0` is the default. Parameters and named locals keep stable frame
locations so a debugger can inspect them. The backends can still put
anonymous temporaries in registers or Wasm locals and combine adjacent
instructions. Select `-O3` to optimize Core as well. The flags apply to
`build`, `run`, `check` and `emit-core`. Compare these dumps and build a
locally tuned binary on x86-64 Linux.

```sh
./bootstrap/stage1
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

## Explicit SIMD

[Vector expressions](language.md#function-pointers-and-simd) select
128-bit operations at both `-O0` and `-O3`. x86-64 uses baseline SSE2,
AArch64 uses Advanced SIMD (NEON), and wasm32 uses Wasm SIMD. Some
lane widths require several instructions. For example, the x86-64
backend assembles a 64-bit integer product from smaller products.
A vector has 8-byte alignment and the backends allow unaligned transfers.
Use `jihoop emit-core examples/samples.jhp` to see `simd f32x4 mul`.

The `-march` options below affect x86-64 loop optimization. Explicit
vectors keep their declared lane count. Checked array and lane indices
retain their traps even if the program discards the element.

## Shared passes

At either level a single-use expression can write directly to its
destination. The backends pack just the words that need storage into
the frame. Consecutive zero initializers can use paired stores, a bulk
fill or a loop. At `-O0` these decisions happen after Core verification
and preserve source binding boundaries. C functions with unstructured
control flow keep every word in the frame.

### Optimizing Core at `-O3`

The [Core optimizer](../compiler/opt/inline.jhp) inlines small straight-line
leaves, propagates constants and copies, folds arithmetic, merges results
with their destinations and removes unused calculations. [Slot analysis](../compiler/opt/facts.jhp)
tracks addresses, contiguous groups of words, reads and writes. The
[rewriter](../compiler/opt/rewrite.jhp) checks for intervening writes
before forwarding a snapshot of a mutable variable. Division and remainder
preserve runtime traps. After folding a conditional, the compiler follows
the surviving branches from the function entry. It drops unreachable
instructions and labels, retaining the closing label of each live loop
for Wasm's structured control flow. It then recomputes which functions
are reachable from the entry point. A print call inside `if false` can therefore
disappear together with its string and the WASI import it needed.

Small copies between disjoint slot ranges are split into individual words
before propagation. This lets the compiler put the tag and payload of a sum
directly in argument registers. The limit is four words on native targets
and two on Wasm, where larger copies can use `memory.copy`.
[The copy tests](../tests/copies.jhp) cover aliases, argument order and loops.

A short-circuit expression used only as a condition can branch straight
to the outcome determined by its left operand. The compiler follows
[chains of tests](../tests/short_circuit.jhp) from the last join to
the first. The right operand still runs on the same path as before.
A result used later keeps its value.
Negating a comparison can invert the comparison directly when no operand
can change in between.

### Dense matches

An integer or sum tag can select a constant in a [read-only table](../compiler/opt/match.jhp).
At `-O3`, the compiler looks for at least eight comparisons with a common
result slot. At least half the keys between the smallest and largest must
occur. Missing keys use the wildcard value. One unsigned range test guards
the load, even if subtracting the smallest key wraps. The table stores one,
two, four or eight bytes per entry, depending on the results.

The compiler keeps ordinary control flow for calls and other effects.
Functions with contracts and proof-carrying builds keep their comparisons
because Core replay has no literal pool. The [tests](../tests/cases/match_tables.jhp)
exercise both integer extremes, all 256 bytes and independent replay.
On Linux x86-64, compare the same generated programs with a previous build.
The benchmark checks each run against an arithmetic reference.

```sh
out/jihoop bench/match.jhp -- path/to/previous/jihoop --json out/match.json
```

### Replay word rewrites

At `-O3`, a pair of operations such as `(x + y) - y`,
`x - (x - y)`, `(x ^ y) ^ y` or `(x | y) & x` can become a single copy.
The intermediate slot must have one definition. Even when the final
value no longer uses `y`, obtaining it can still call a function or trap.
The operations must be adjacent except for loading a second copy of the
same literal. For example, after inlining [two conversions](../examples/verified_composition.jhp),
`(x + 42) - 42` becomes `x`. An intervening write to an operand or a
truncation blocks this rewrite.

The [word example](../examples/verified_rewrites.jhp) proves cancellation
and absorption for all pairs of 64-bit words. It also transports a value
whose type depends on the result of one implementation. Check the
theorems and then compare the actual Core of all six functions with the
[bit-vector checker](symbolic.md#check-an-optimized-word-program).

```sh
out/jihoop build jproof --offline
out/jihoop check --cubical-proof out/rules.jcube examples/verified_rewrites.jhp
out/jihoop check --cubical-goals out/rules.jgoals examples/verified_rewrites.jhp
out/jproof out/rules.jcube out/rules.jgoals
out/jihoop check --bv-proof out/before.jbv examples/verified_rewrites.jhp
out/jihoop check -O3 --bv-proof out/after.jbv examples/verified_rewrites.jhp
out/jproof out/after.jbv out/before.jbv
```

The first replay checks the identities. The second checks their application
to these programs. A general proof of the matcher and backend remains
outside this check. For signed arithmetic, use
[`-O3 --vc-proof`](separation.md#compare-optimized-integer-core) to compare
each returned word under the original function's precondition.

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

### Bounds checks

With `--runtime-checks -O3`, a verified private function can use a precondition such as
`0 <= i < xs.len` when each caller has proved it. The optimizer removes
the corresponding trap and keeps the load or store. It can also use
[local evidence](../compiler/opt/bounds.jhp) without a contract. For
example, `a[i & 3]` fits an array of four elements. In `xs[i] + xs[i]`
one successful check covers both reads if the index and length stay fixed.
Two comparisons in `if 0 <= i < xs.len` can cover a read inside the branch.
They say nothing about a later read reached from both branches.

The [integer parser](../lib/std/input.jhp) uses a single unsigned
comparison to decide whether another byte is available. Casting both
`i` and `text.len` to `u64` makes a negative index compare above every
valid length. The read in the success branch needs no second comparison.
When the two sign-bit flips in Core serve only that branch, the backends
can use an unsigned comparison directly.

Jihoop source uses [static bounds proofs](safety.md#require-bounds-at-compile-time)
at both optimization levels. The [analysis](../compiler/static/prove.jhp)
follows word ranges and branch conditions. It can follow each iteration of
a short loop and uses a stable bound for longer loops. The
[call analysis](../compiler/static/calls.jhp) combines all possible inputs
before specializing a bound. A value read from memory is forgotten on a
possible write through any alias. If an interval is insufficient, the
symbolic checker tries to prove the remaining obligation. A safe program
can still be rejected. The [final audit](../compiler/static_bounds.jhp)
checks the emitted functions again after optimization.

For a chain of helpers, the compiler first visits callees before callers.
It can use a proven return value immediately. Once every call site has
been considered, it can also pass tighter input bounds down the chain.
For example, a caller can pass `n & 1` through several private helpers
to index a two-element array. Another caller passing an unrestricted
index would prevent that proof. The analysis alternates directions for
up to 12 passes, using only established facts on recursive calls.

An inner loop can preserve a check from the current outer iteration.
For instance, after checking `0 <= i <= rest.len - sep.len`, you can
compare `rest[..i]` with a string and then take `rest[i + sep.len..]`.
The comparison itself uses a loop. The compiler checks the bound on
every path back to its header, including `continue`. A later iteration
of the outer loop must check the new `rest` again.

### Counted loops

[Loop analysis](../compiler/opt/loops.jhp) matches the operations and data
dependencies of a unit-stride loop. Each transformation checks which
values can escape, preserves zero trips and leaves the original final
index visible. The distance from a negative start to a positive limit can
require all 64 bits even though the loop condition uses signed comparison.

- A nonnegative, unit-step index can traverse a constant prefix of a
  larger array or slice without a check at every element. The length
  must cover the loop limit. Short x86-64 reductions and updates use
  just the scalar loop when no complete SIMD block fits.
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
handle register cycles, stack arguments, fixed `asm` inputs and large returns.
An `asm` block can overwrite all its permitted registers. The allocator
keeps live values across the block in preserved registers or frame slots.

The emitter can test a result in RAX or return it immediately. Stack
arguments can be pushed directly from their register, frame position
or literal. The [assembler](../compiler/tinyasm/assembler.jhp) shortens
local branches that fit a signed byte and adjusts calls, relocations and
debug addresses to the final offsets. At `-O3`, several return paths can
share a long sequence of register restores.

At both optimization levels, [memory copies](../compiler/native.jhp) of
16, 24 or 32 bytes can use unaligned SSE2 loads and stores. A 24-byte
record uses a 16-byte move and an 8-byte move. The emitter reads the
whole value before writing the destination.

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
- Copies and fills can use forward `REP MOVS` or `REP STOS` at the original
  element width. This keeps each element intact even if the two ranges
  overlap by an odd byte count. The threshold is 64 elements for 2- and
  4-byte values and 32 elements for 1- and 8-byte values.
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

## AArch64 code generation

The [allocator](../compiler/opt/locations.jhp) scans scalar lifetimes in
first-use order. It can reuse the argument registers X0 through X7
between calls as well as X13 through X16. A value
needed after a call can use X19 through X28 or a stack slot. Allocation
finishes before emission, so a spilled value has one frame position
throughout its lifetime. Values with an address and groups of words
used in a single copy keep their memory layout.

The [emitter](../compiler/arm.jhp) saves and restores just the preserved
registers in use, in pairs when possible. A scalar leaf can omit the
frame. Adjacent frame loads or stores on the same source line can share
one instruction. A nearby literal can use a single `ADR`. The encoder
also recognizes bit masks, shifted operands and constants that need
only a few 16-bit pieces. A comparison
used only by the following branch can feed it directly. Large functions
use a conditional skip over a long branch to reach distant labels.

At both optimization levels, [record copies](../compiler/tinyasm/aarch64.jhp)
use pairs of 128-bit registers for each 32-byte block. The remaining
bytes use one transfer per required width, from 16 bytes down to one.
For example, a 19-byte array uses 16, 2 and 1-byte pieces, so the copy
never reads or overwrites an adjacent byte.

At `-O3` the emitter also recognizes forward loops that copy elements
of 1, 2, 4 or 8 bytes or fill them with a fixed value. It processes full 32-byte
groups with NEON and uses the original loop for the tail. If the
destination starts less than 32 bytes ahead of the source, the original
loop runs from the start so later reads can see earlier stores.

## WebAssembly code generation

The same allocator reuses i64 parameters and locals. Most local indices
fit in one byte. The [emitter](../compiler/wasm/function.jhp) can leave
a single-use value on the operand stack. If another reader still needs
that value, it can combine `local.set` and `local.get` into `local.tee`. A comparison
can feed `br_if` as an i32. A load or store wraps its address to 32 bits,
so a mask used only for that address can disappear. When the masked
value is also used as an integer, the emitter zero-extends the low 32 bits.

At both levels a [direct call](../compiler/wasm/module.jhp) can pass up
to eight i64 words and return one word directly. A larger result uses
a final i32 destination parameter. The entry point, functions used by
address, unstructured functions and larger or mismatched argument lists
use two i32 pointers to contiguous argument and result words. A function
with no frame leaves the stack pointer untouched.

### Linear-memory stack

By default, a Jihoop module reserves 4 KiB for startup and allocator
state, then 8 MiB for a downward-growing stack. Static data, command
arguments and heap pages follow it. Each nonempty frame has a 16-byte
header that saves the caller's stack offset. Returning loads this link
to restore the caller, including after an indirect call.

The [frame layout](../compiler/wasm/stack.jhp) keeps stack exhaustion
from overwriting adjacent memory. Each frame fits in 8 MiB. If allocating
one would subtract more bytes than remain, the unsigned 32-bit offset
wraps into the highest 8 MiB of the address space. The module limits
memory to 65,408 pages, so even after `memory.grow` that region stays
out of bounds. Wasm adds the store's 4 KiB offset without wrapping.
Saving the link therefore traps before the callee publishes its stack
offset or accesses any slot. No per-call comparison or branch is needed.

Use `--static-safety` to require a proof that the active call chain fits
in 8 MiB. The compiler adds each aligned frame size to the largest peak
among its callees. Sequential calls reuse space. It can follow a known
function address and bound recursive calls using a verified, bounded
`decreases` parameter. If it cannot establish a bound, compilation fails.
This layout omits the frame links. The host engine sets its own limits
on activations and the operand stack in every mode.

### Copy and fill loops

Default and `--static-safety` builds keep counted loops when a bulk
transfer would require new range tests. With `--runtime-checks`, the
[Wasm backend](../compiler/wasm/transfer.jhp) can use `memory.copy` for
elements of 1, 2, 4 or 8 bytes and `memory.fill` for repeated bytes.
Short runs, forward copies that read earlier stores and ranges that may
run past linear memory keep the scalar loop. This preserves stores
before a trap. This mode also checks each frame against the stack limit.

## Code size

### Whole files in 0.25.0

Both compilers built the same sources and library from `v0.24.0` with
the baseline instruction set and no `-g`. Each cell shows **0.24.0 →
0.25.0** in bytes, including headers, data, padding and any embedded
signature, before compression. The inputs are the greeting
(`examples/hello.jhp`), the proof checker (`proof/main.jhp`) and the
compiler (`compiler/main.jhp`).

| Target | Level | Greeting | jproof | Compiler |
| --- | --- | ---: | ---: | ---: |
| `x86_64` | `-O0` | 5,595 → 818 | 1,339,212 → 347,335 | 8,686,529 → 2,136,060 |
| `aarch64` | `-O0` | 1,768 → 828 | 965,448 → 314,684 | 6,210,600 → 1,948,544 |
| `wasm32` | `-O0` | 2,157 → 1,224 | 1,095,030 → 415,028 | 6,513,652 → 2,463,171 |
| `windows` | `-O0` | 28,672 → 4,608 | 1,376,256 → 360,960 | 8,749,056 → 2,194,432 |
| `macos` | `-O0` | 33,344 → 33,344 | 1,007,728 → 347,248 | 6,276,992 → 2,016,896 |
| `x86_64` | `-O3` | 4,520 → 550 | 420,790 → 283,188 | 2,498,656 → 1,748,481 |
| `aarch64` | `-O3` | 776 → 604 | 415,324 → 270,740 | 2,457,300 → 1,652,100 |
| `wasm32` | `-O3` | 1,224 → 769 | 534,691 → 285,336 | 3,108,646 → 1,710,977 |
| `windows` | `-O3` | 20,480 → 4,096 | 450,560 → 296,448 | 2,568,192 → 1,806,848 |
| `macos` | `-O3` | 33,344 → 33,344 | 462,832 → 297,712 | 2,545,280 → 1,719,680 |

On macOS the greeting imports system functions. Its code and data
still occupy one 16 KiB page each. With no imports or writable globals,
`fn main() -> i64 { 42 }` drops from 33,264 to 16,688 bytes. For a
specific program, measure both levels. Inlining and vectorization at
`-O3` can trade extra bytes for speed.

### Earlier measurements

For 0.7.0, see the [empty Linux program](benchmarks.md#linux-runtime)
and [compiler sizes](benchmarks.md#compiler-performance). The following
table records the earlier backend changes in 0.6.0.

Both compilers built the same 0.6.0 source tree and library using `-O3`.
The ARM64 columns count executable segment bytes, excluding the ELF
headers, strings and 64 KiB page padding. The Wasm columns count complete
uncompressed module bytes. These measurements describe size only.

| Input | ARM64 0.5.0 | ARM64 0.6.0 | Wasm 0.5.0 | Wasm 0.6.0 |
| --- | ---: | ---: | ---: | ---: |
| `examples/result.jhp` | 1,976 | 1,184 | 2,887 | 1,915 |
| `bench/kernels.jhp` | 8,896 | 4,164 | 12,938 | 6,421 |
| `bench/throughput.jhp` | 9,936 | 4,412 | 14,018 | 6,500 |
| `compiler/main.jhp` | 773,548 | 292,660 | 897,183 | 454,989 |

### Compare compilers

Use the [code size comparison](../bench/code_size.jhp) to measure
the current sources against a previous compiler that can build them.
Give its executable as the first argument. The second compiler defaults
to `out/jihoop`. Pass `--current PATH` after the first argument to override it.
By default the tool measures `-O3` code on both Linux targets and the
whole Wasm module. Use `--files` for complete file sizes on all five
targets, including Windows and macOS. Select `-O0` to compare default
builds and `--source PATH` to measure just one program.

```sh
./bootstrap/stage1
out/jihoop bench/code_size.jhp -- path/to/previous/jihoop
out/jihoop bench/code_size.jhp -- path/to/previous/jihoop --files -O0 --source examples/hello.jhp
```

To repeat the first table, build a standalone comparison tool in a
0.25.0 checkout.

```sh
mkdir -p "$HOME/size-tools"
out/jihoop build --offline bench/code_size.jhp -o "$HOME/size-tools/code_size"
cp out/jihoop "$HOME/size-tools/jihoop-0.25.0"
```

Run it from a separate 0.24.0 checkout. The tool points both compilers
at that checkout's `lib`.

```sh
tools="$HOME/size-tools"
cd ../jihoop-0.24.0
./bootstrap/stage1
for opt in -O0 -O3; do
    "$tools/code_size" out/jihoop --current "$tools/jihoop-0.25.0" --files "$opt"
done
```

To measure the historical sources, run the following in a 0.6.0 checkout
with the 0.5.0 tag available locally.

```sh
mkdir -p out
./bootstrap/stage1 "$(uname -m)" out
mv out/stage1 out/jihoop
git show "v0.5.0:bootstrap/jihoop-$(uname -m)-linux.gz" | gzip -dc > out/jihoop-0.5.0
chmod +x out/jihoop-0.5.0
"$HOME/size-tools/code_size" out/jihoop-0.5.0
```

## Validation

`out/jihoop test` checks the interpreter and generated programs against
independently computed reference values and rebuilds the compiler with optimization.
`out/jihoop test cross` checks default and optimized builds on Linux and
WASI, verifies division and remainder traps and compares the AVX-512
code generated on each host. Linux cross-compiles [macOS and Windows](targets.md#macos-and-windows)
programs at both `-O0` and `-O3`. Windows also runs programs at both levels.

See [measurements and methodology](benchmarks.md) for the optional
comparison with optimized C and the self-hosted compiler benchmark.
The driver and its backends do not invoke a C compiler.
