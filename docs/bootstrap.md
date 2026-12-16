# Bootstrap and testing

Use x86-64 or AArch64 Linux for native development. Run all commands below
from the repository root. The driver uses a POSIX shell, common Linux
utilities, gzip and SHA-256. The optional Jihoo path also uses tar and
sed. Tests use Python 3 with its standard library.

## Offline build

```sh
./dev
out/jihoop --version
out/jihoop check compiler/main.jp
out/jihoop run examples/hello.jp -- world
```

[dev](../dev) verifies [the checksum](../bootstrap/SHA256SUMS),
decompresses the bundled jihoop compiler for the host architecture in a private temporary directory
and asks it to compile [main.jp](../compiler/main.jp), including its
dependencies. It publishes the compiler at `out/jihoop`. This path needs
only the contents of this repository.

## Reproducing the compiler

```sh
./dev bootstrap
cmp out/jihoop out/stage3
sha256sum out/stage1 out/jihoop out/stage3
```

All three builds use exactly the same `.jp` source tree.

| Stage | Built by | Output after a passing comparison |
| --- | --- | --- |
| 0 | Bundled seed, verified and unpacked locally | Temporary file |
| 1 | Stage 0 | `out/stage1` |
| 2 | Stage 1 | `out/jihoop` |
| 3 | Stage 2 | `out/stage3` |

The driver compares every byte of stages 2 and 3 before publishing.
That includes startup instructions, literal data, machine code and ELF
headers. The compiler itself has no build cache and invokes no external
assembler or linker. A passing comparison establishes reproducibility
for these inputs. It does not establish the correctness of every program
or the provenance of the starting executable.

## Building from the Jihoo source subset

The repository includes a second way to start the process. This route
does not execute the bundled jihoop binary. It uses the pinned Linux
x86-64 archive from Jihoo 0.6.0. With jihoo2 as a sibling checkout, run

```sh
./dev bootstrap --from-jihoo
./dev verify-seed
```

For another checkout, set `JIHOO2=/absolute/path/to/jihoo2`. Alternatively,
set `JIHOO=/absolute/path/to/jihoo` to use an existing Jihoo compiler
with its standard library. An explicit `JIHOO` bypasses the archive check.

[bootstrap/from-jihoo](../bootstrap/from-jihoo) is a source adapter for
the compiler's common subset. It concatenates the includes in
`compiler/main.jp`, translates the one-line command sum to a Jihoo enum,
marks pointer-using functions unsafe and adapts the process entry
signature. The pure `rex` helper remains safe so Jihoo can evaluate it
at compile time. Jihoo builds this temporary source as a freestanding
executable. That executable is a working stage 0 compiler. From stage 1
on, jihoop parses the original sources itself and uses its own native
backend. The adapter is specific to this source tree.

On x86-64, [`./dev verify-seed`](../bootstrap/verify) needs the local
Git history. Both 0.2.0 seeds come from the compiler and library at
[15ec1fc](https://github.com/jihoop-lang/jihoop/commit/15ec1fc93c3f7b106c0a01eecaa3521be9dea9e1).
The verifier extracts those sources into a temporary directory, starts
from Jihoo and uses stage 2 to build both Linux compilers with `-O3`
and an explicit target. It compares each output with the decompressed
seed and leaves `out/jihoop` alone. Keep the shared source subset
buildable when changing the compiler and the library files it includes.

## Reproducing the release

The [0.2.0 distributions](https://github.com/jihoop-lang/jihoop/releases/tag/v0.2.0)
use `-O3` with the baseline instruction set for each target. The Linux
compilers in `bin/` match the uncompressed bootstrap seeds. To reproduce
the downloads from a Git checkout at the release tag, run the
[packaging script](../scripts/package) on Linux with Git, GNU tar and gzip.

```sh
./scripts/package
cd out/release-0.2.0
sha256sum -c SHA256SUMS
```

The script packages the committed files at `HEAD`. It verifies the
native binaries against the seeds, normalizes archive order, timestamps,
permissions and ownership, and writes the checksums alongside the three
distributions, two compressed seeds and standalone WASI module.

## Tests

```sh
./dev test
```

[tests/run.py](../tests/run.py) executes the compiler and generated
programs with an empty `PATH`. It checks exit status, stdout, source
diagnostics, ELF segment layout, direct execution and `run`. It also
checks that a failed build preserves an existing output file.

[Cubical tests](../tests/cubical.py) check transport in both directions
for all permutations of three points, compare binaries with and without
proofs, and exercise invalid terms. The cross-target suite checks the
univalence proof and compiles the [cubical program](../tests/cubical.jp)
on every compiler host.

[Tactic tests](../tests/tactics.py) compare associativity and commutativity
for all 16 binary operations on booleans against Python, including the
inputs printed for failed proofs. The [cross-target program](../tests/tactics.jp)
computes with paths built by `rw` and `trans`.

[Higher inductive tests](../tests/hit.py) generate cubes through
dimension five, check all their coordinate projections and reject
reversed axes on the top cells. They also compare computed winding
numbers with 126 independent signed counts. See the optional
[Cubical Agda check](hit.md#independent-check) for the mathematical
argument.

[Family tests](../tests/families.py) generate mutually recursive groups
of up to 16 types and compare 120 transports of labels and indices with
independent signed counts. The [family proofs](../tests/families.jp)
also exercise dependent indices and a square in a moving fiber. See
[the Agda translation](families.md#independent-check) for a separate
check of the main examples.

[Algebra tests](../tests/algebra.py) compare 525 calculations of sums,
negation, transport and loop parity with Python. [Torus tests](../tests/torusgroup.py)
compare both coordinates of 169 walks with independent signed counts,
using the torus proof directly and via the general product theorem.
[Yoneda tests](../tests/yoneda.py) enumerate all 256 endomaps of the
four functions on booleans. They compare the four natural ones and
their composites with the results of the Yoneda equivalence.
[Monad tests](../tests/monad.py) compare both ways of grouping all 27
sequences of three button presses with direct execution. They also
reject violations of naturality and each unit law. A [separate
example](../tests/monad_bad.jp) satisfies both unit laws but fails
associativity.
[Figure eight tests](../tests/eightgroup.py) compare 156 based loops
with reduced words and torus degrees. They also run the native stack
on 1,371 words with and without optimization.
[Quotient tests](../tests/quotient.py) check 588 equations for signed
division, residues, sums and witnesses of equality of classes.
[Nested recursion tests](../tests/rose.py)
fold 120 generated trees in two ways and check 36 Ackermann values.
The [group and field proofs](../tests/algebra.jp)
and [nested proofs](../tests/rose.jp) run on all compiler hosts.

[Inductive-inductive tests](../tests/inductive.py) check variable
lookup in every bit environment through five bindings and generate
up to thirteen families indexed by earlier members of a single block.
[The example proofs](../tests/inductive.jp) also test moving indices,
parameter transport and nested recursion.

[tests/arithmetic.py](../tests/arithmetic.py) computes independent expected
values for arithmetic, shifts, bitwise operations and comparisons. It
checks both native evaluation and explicit compile-time evaluation.
The self-hosting test compares regenerated compilers, example executables
and diagnostic output. [Optimizer tests](../tests/optimizer.py) include
register pressure across calls, partial vector lengths, large induction
ranges and recursion. [Reduction tests](../tests/reductions.py) check
aliasing, changed elements, periodic inputs and loop-carried state.
Use [`./dev test --cross`](targets.md) to repeat execution and compiler
comparisons across all three targets, including byte comparisons of
explicit x86-64-v4 builds generated by the optimized compilers.

To isolate a single program, use `out/jihoop check FILE.jp` or
`out/jihoop run FILE.jp`. To inspect the execution boundary, use
`out/jihoop emit-core FILE.jp`.

## Independent mathematical checks

Run the optional translations with Agda 2.8.0 on `PATH`, or set
`AGDA` to the path to its executable.

```sh
./dev test --agda
```

The driver copies the modules into a fresh temporary directory, checks
[CheckAll.agda](../tests/CheckAll.agda) and removes the generated
interfaces. The files use `--safe --cubical` and Agda's built-in
modules. They cover univalence, the circle, torus, mutual and indexed
families, group univalence, fundamental groups and products, the
2-sphere, the free group on two generators, the figure eight as a
pushout, its universal cover and abelianization, the two-element
field, the Yoneda lemma and full faithfulness, Kleisli composition,
the Writer monad, set truncation,
set quotients, the first isomorphism theorem for surjections, signed
parity, nested recursion and inductive-inductive interpretation.

These are hand translations of the arguments. The jihoop checker,
its computation rules and the generated binaries remain unverified.
For a difference in how the two systems compute transport, see the
[higher cell example](inductive.md#higher-cells).
