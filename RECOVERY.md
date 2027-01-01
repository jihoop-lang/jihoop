# Jihoop recovery release line

[한국어](RECOVERY.ko.md)

Jihoop 0.33.0 restores the established language, starting from `v0.29.0`
(`1c7da88b01e88317ff0238e063b45fcc54102411`) plus four compatible maintenance
commits through `80f1d06c6e946b5f9a994e2e12bbf9b096c556ab`. This preserves the
pre-Aleph static-analysis fixes and narrow x86-64 memory access instructions
needed by Jihoox, alongside the subsequent recovery tests. Earlier releases
and Lambda research remain in history. The recovery line
keeps the established `.jhp` source language, self-hosted native compiler, C-like
memory control, and integrated cubical proof checker.

## Design constraints

- Do not require a second source syntax, effect annotations, or a hosted garbage
  collector for ordinary low-level programs. Keep the same language for systems
  code and mathematical proofs.
- Require the default static bounds and integer division checks already supported
  by this compiler. Strengthen proof inference and diagnostics incrementally;
  do not accept an unproved assertion as a theorem.
- Keep allocation and reclamation explicit where needed. Demonstrate resource
  contracts using the existing proof tools. Do not treat raw pointers, foreign
  calls, the backend, or an allocation failure as inherently verified.
- Preserve the native backends and portability. Do not promise unsupported OS
  behavior, fully verified binaries, or arbitrary historical source compatibility.
- Retain previous research for comparison. Any backport from Lambda should have a
  concrete compatibility benefit, a narrowly scoped implementation, and positive
  and negative tests before it becomes a required language feature.

## Reproduce the recovery candidate on Linux

```sh
git clone --branch dot/recovery-v0.33.0 --single-branch https://github.com/jihoop-lang/jihoop.git
cd jihoop
./bootstrap/stage1
out/jihoop --version
out/jihoop check compiler/main.jhp
out/jihoop test recovery --offline
out/jihoop test verified_argmax --offline
out/jihoop test system_asm --offline
```

The compiler reports `0.33.0`. The release tag `v0.33.0`, when published,
points to the official release. The bundled seed is sufficient for the
bootstrap; use the library in
this checkout with its compiler rather than mixing it with Lambda's `.jhl`
library. See [the original bootstrap guide](docs/bootstrap.md) for other
platforms, independent seed reproduction and optional larger suites.

## Acceptance example

[`examples/recovery.jhp`](examples/recovery.jhp) is one ordinary `.jhp` program:

- a cubical proof of Boolean involution and the same function at runtime;
- a dynamically chosen in-range index enforced by `requires`;
- an arena allocation and `defer release`, with an exact returned-value contract;
- normal native console output on both argument paths.

```sh
out/jihoop run examples/recovery.jhp
out/jihoop run examples/recovery.jhp -- on
# false 42, true 42 (one line per invocation)

out/jihoop build jproof --offline
out/jihoop check --proof out/recovery.jpc examples/recovery.jhp
out/jproof out/recovery.jpc
# checked linear proofs: 16
# checked heap paths: 1

out/jihoop emit-core --static-safety -O0 examples/recovery.jhp
```

The regression group checks both execution paths at `-O0` and `-O3`, requires
that the emitted Core contains no `bounds`, `index`, or `endpoint` check
instructions, replays the emitted proof through `jproof`, and requires the
compiler to reject four deliberately broken variants (false theorem, invalid
index at the call, read after arena release, false result contract).

This verifies specific properties of this program in the supported checker and
memory model, not the compiler or arbitrary programs end-to-end. The runtime,
allocation success, unsupported memory aliasing, FFI, machine code semantics,
and the proof kernel itself still need separate justification. See the
[safety limitations](docs/safety.md) for details. No global memory or latency
bound is inferred by this acceptance test.

## Verify an actual selection algorithm

[`examples/verified_argmax.jhp`](examples/verified_argmax.jhp) returns the
index and value of the **first** maximum among four signed measurements. It
uses comparisons, not arithmetic on the measured values, so the entire `i64`
range is admitted. Its contract proves the index is valid, the returned value
is the input at that index, all inputs are at most that value, and all earlier
inputs are strictly smaller. The cubical theorems reuse the integer certificate
to prove the index bound and that an all-equal array chooses index zero.

```sh
out/jihoop run examples/verified_argmax.jhp
out/jihoop test verified_argmax --offline
```

The test independently replays the symbolic proof and two exported cubical
goals, runs the example at `-O0` and `-O3`, checks all 625 combinations of five
representative signed values, and rejects an incorrect tie policy, a skipped
comparison, a wrong index, and an incorrect theorem. The 625 cases are native
regression tests; the source-level contract applies to arbitrary four-word
inputs within the verifier's model. Neither establishes whole-compiler
correctness.

## Next steps

Use these checks to keep the user-facing workflow stable before changing the
language or front end. Add real compiler and libmath regressions that expose
specific shortcomings; investigate those individually. Preserve release and
archive history until a compatible candidate is proven and chosen deliberately.
