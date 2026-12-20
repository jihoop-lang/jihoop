# Bootstrap and testing

Use x86-64 or AArch64 Linux for native development. Run all commands below
from the repository root. The driver uses a POSIX shell, common Linux
utilities, gzip and SHA-256. The full test suite also uses Python 3 with its standard library.

## Offline build

```sh
./dev
out/jihoop --version
out/jihoop check compiler/main.jhp
out/jihoop run examples/hello.jhp -- world
```

[dev](../dev) runs the [first build](../bootstrap/stage1) in a private
temporary directory. The script verifies [the checksums](../bootstrap/SHA256SUMS),
decompresses the bundled host compiler and uses it to compile
[main.jhp](../compiler/main.jhp). The driver publishes the result at
`out/jihoop`. This path needs only the contents of this repository.

## Reproducing the compiler

```sh
./dev bootstrap
cmp out/jihoop out/stage3
sha256sum out/stage1 out/jihoop out/stage3
```

All three builds compile the same `.jhp` sources for the host.

| Stage | Built by | Output after a passing comparison |
| --- | --- | --- |
| 0 | Bundled seed, verified and unpacked locally | Temporary file |
| 1 | Stage 0 | `out/stage1` |
| 2 | Stage 1 | `out/jihoop` |
| 3 | Stage 2 | `out/stage3` |

The driver compares every byte of stages 2 and 3 before publishing.
That includes startup instructions, literal data, machine code and ELF
headers. Bootstrap uses fresh compiler processes and invokes no external
assembler or linker. A passing comparison establishes reproducibility
for these inputs. It does not establish the correctness of every program
or the provenance of the starting executable.

## Verifying the Linux seeds

Run `./dev verify-seed` on x86-64 or AArch64 Linux with Git, tar and the
local Git history. The [verifier](../bootstrap/verify) extracts the
compiler, library, driver and bootstrap files at
[1e11af6](https://github.com/jihoop-lang/jihoop/commit/1e11af6e8e666a6773b3ce936ae0c95c6d105504).
That commit contains the 0.9.0 compiler source and both 0.8.0 Linux
seeds. The previous seeds compile the source directly. The verifier
compares stages 2 and 3, then uses stage 2 to build both Linux compilers
with `-O3` and explicit targets.

The rebuilt bytes must match the decompressed 0.9.0 seeds exactly. The
verifier leaves `out/jihoop` alone. It works offline in a checkout with
the pinned commit.

The optional [historical adapter](../bootstrap/from-jihoo) is available
separately as `./dev bootstrap --from-jihoo` on x86-64 Linux. It uses
Jihoo 0.6.0 from a sibling `../jihoo2` checkout or the path in `JIHOO2`.
Set `JIHOO` to supply an existing compiler with its standard library.

## Reproducing the release

The 0.9.0 compilers use `-O3` with the baseline instruction set for each
target. To reproduce
the downloads from a checkout at the release tag, run the
[packaging script](../scripts/package) on Linux with Git, GNU tar and gzip.

```sh
./scripts/package
cd out/release-0.9.0
sha256sum -c SHA256SUMS
```

The script builds from the committed inputs at `HEAD` in a temporary
directory. Each Linux compiler must match its decompressed seed byte for
byte. Publish only these four files.

| File | Contents |
| --- | --- |
| `jihoop-x86_64-linux.gz` | One gzip-compressed x86-64 executable |
| `jihoop-aarch64-linux.gz` | One gzip-compressed AArch64 executable |
| `jihoop.wasm` | One WASI Preview 1 command module |
| `SHA256SUMS` | SHA-256 digests of the three downloads |

These are the compiler-only release artifacts. The [website build](../site/build)
separately packages the compiler, [three libraries](packages.md#installed-libraries),
manual and license from one checkout. For a working installation, use
the [installer or one of the complete archives](https://jihoop-lang.github.io/jihoop/#install).

The [release check](../tests/release.jhps) verifies the file list and
checksums, compares each compiler with a fresh build and checks for
embedded library sources. Run it from the checkout used to build the
artifacts. It uses `gzip` and `sha256sum` on Linux. Replace `out/release`
with the directory containing the four files.

```sh
./dev
out/jihoop run tests/release.jhps -- out/release
```

For the historical 0.9.0 downloads, use the original check from a
`v0.9.0` checkout.

```sh
./dev
python3 -B tests/release.py out/release-0.9.0
```

## Tests

`./dev test --script` builds the compiler and runs the
[Jihoop Script suite](../tests/script_suite.jhps) with an empty `PATH`.
This includes the language, CLI, REPL and generated proofs. It works
without Python. The full test command below includes the same suite.

```sh
./dev test
```

[tests/run.py](../tests/run.py) executes the compiler and generated
programs with an empty `PATH`. It checks exit status, stdout, source
diagnostics, ELF segment layout, direct execution and `run`. It also
checks that a failed build preserves an existing output file.
Each module under `lib/libmath/` is checked on its own with the default
limits. Two additional checks load all modules together in opposite
orders to catch name collisions and order dependencies. Those checks
use a combined `--cubical-total` of 500,000 times the number of modules
and a 60-second timeout. The per-declaration limit stays fixed.
Joint checks such as [the reduction of six projective points](../tests/projectivelocal.jhp)
and [the global functions calculation](../tests/projectiverecovery.jhp) use
`--cubical-total 32000000` and a 30-second timeout.
The [projective line comparison](../tests/laurentcomparison.jhp) combines
the exterior complexes, the chart maps and the Laurent computation in
one proof. It uses `--cubical-total 48000000` and a 30-second timeout.
The [line bundle calculation](../tests/projectivelinebundle.jhp) loads
the glued scheme, local frames, coordinate recovery and the formulas
for all twists. Its combined limit is `--cubical-total 64000000` with
the same 30-second timeout.
[Module tests](../tests/modules.py) check private names, aliases, re-exports,
block scopes, parameterized modules, entry points, source identity and
independent library installations. [Session tests](../tests/incremental.py)
exercise cache invalidation, live edits and recovery from failed checks.
[Documentation tests](../tests/docs.py) compare terminal output with each
Markdown file and check that missing pages never trigger downloads.
[Package tests](../tests/packages.py) cover project discovery, source aliases,
manifest edits and offline resolution. When Git is on `PATH`, disposable
local repositories exercise first downloads, moving tags, pinned commits
and failed updates. These tests use no network.

[Cubical tests](../tests/cubical.py) check transport in both directions
for all permutations of three points and all 216 combinations of two
sides and a base. They also compare binaries with and without proofs
and exercise invalid terms. The cross-target suite checks the
univalence proof and compiles the [cubical program](../tests/cubical.jhp)
on every compiler host.

[Kernel tests](../tests/kernel.py) check work limits at their exact
boundaries, implicit universe levels, conversion diagnostics and
one-sided universe boxes. A [conversion probe](../tests/kernel_terms.jhp)
compares 106,128 pairs of terms against de Bruijn indices, once with
normal cache sizes and once with a single slot per cache. A temporary
compiler deliberately alters proofs after elaboration to test replay.
Each host builds the
[kernel program](../tests/kernel.jhp) and must report identical work
and cache counts.

[Tactic tests](../tests/tactics.jhps) check associativity and commutativity
against all 16 truth tables for binary operations on booleans. They also
check the inputs printed for failed proofs. The [cross-target program](../tests/tactics.jhp)
computes with paths built by `rw` and `trans`.

[Higher inductive tests](../tests/hit.py) generate cubes through
dimension five, check all their coordinate projections and reject
reversed axes on the top cells. They also compare computed winding
numbers with 126 independent signed counts. See the optional
[Cubical Agda check](hit.md#independent-check) for the mathematical
argument.

[Family tests](../tests/families.py) generate mutually recursive groups
of up to 16 types and compare 120 transports of labels and indices with
independent signed counts. The [family proofs](../tests/families.jhp)
also exercise dependent indices and a square in a moving fiber. See
[the Agda translation](families.md#independent-check) for a separate
check of the main examples.

[Algebra tests](../tests/algebra.jhps) compare 525 calculations of sums,
negation, transport and loop parity with Jihoop Script. [Torus tests](../tests/torusgroup.jhps)
compare both coordinates of 169 walks with independent signed counts,
using the torus proof directly and via the general product theorem.
[Cardinal tests](../tests/cardinal.jhps) check pairing, interleaving and
natural number comparisons, exercise inequalities between finite stages
and run the diagonal program on all 530 binary squares of sides one to
three. The [client](../tests/cardinal.jhp) also checks iterated limits
and the hypotheses of classical results.

[Geometry tests](../tests/geometry.jhps) enumerate all 16 subsets of
𝔽₂ × 𝔽₂ to find its primes and compare 98 computations of basic opens,
fractions, chart pullbacks and arithmetic on glued sections.
They repeat the enumeration for the dual numbers, which have just
one prime, and check 36 computations of section arithmetic and residues.
[Differential tests](../tests/differential.py) enumerate derivations of
two finite algebras, compare closed forms and boundaries by enumerating
cosets, and generate 484 coordinate checks and four rejected claims.
They compute the expected tangent vectors by multiplying dual numbers
and the expected projective line residues from the exponents on the two charts.
The [derived affine tests](../tests/derived.py) check 96 bar substitutions,
16 scalar actions and a class in degree 100. They compare 92 calculations
in a square-zero extension with vertex coordinates, and 16 induced maps
on π₁ with the two coordinate projections.
The [scheme client](../tests/scheme.jhp) also checks a quotient map,
localization at zero divisors and an open subscheme on all three hosts.
[Yoneda tests](../tests/yoneda.jhps) enumerate all 256 endomaps of the
four functions on booleans. They compare the four natural ones and
their composites with the results of the Yoneda equivalence.
[Monad tests in Jihoop Script](../tests/monad.jhps) compare both ways of grouping all 27
sequences of three button presses with direct execution. They also
reject violations of naturality and each unit law. A [separate
example](../tests/monad_bad.jhp) satisfies both unit laws but fails
associativity.
[Figure eight tests](../tests/eightgroup.jhps) compare 156 based loops
with reduced words and torus degrees. They also run the native stack
on 1,371 words with and without optimization.
[Quotient tests](../tests/quotient.jhps) check 588 equations for signed
division, residues, sums and witnesses of equality of classes.
[Nested recursion tests](../tests/rose.jhps)
fold 120 generated trees in two ways and check 36 Ackermann values.
The [group and field proofs](../tests/algebra.jhp)
and [nested proofs](../tests/rose.jhp) run on all compiler hosts.

[Inductive-inductive tests](../tests/inductive.jhps) check variable
lookup in every bit environment through five bindings and generate
up to thirteen families indexed by earlier members of a single block.
[The example proofs](../tests/inductive.jhp) also test moving indices,
parameter transport and nested recursion.

[tests/arithmetic.py](../tests/arithmetic.py) computes independent expected
values for arithmetic, shifts, bitwise operations and comparisons. It
checks both native evaluation and explicit compile-time evaluation.
The self-hosting test compares regenerated compilers, example executables
and diagnostic output. [Optimizer tests](../tests/optimizer.py) include
register pressure across calls, 153 simultaneously live scalars, packed
record fields, dead branches, partial vector lengths, large induction
ranges and recursion. [Reduction tests](../tests/reductions.py) check
aliasing, changed elements, periodic inputs and loop-carried state.
Use [`./dev test --cross`](targets.md) to repeat execution and compiler
comparisons across all three targets, including byte comparisons of
explicit x86-64-v4 builds generated by the optimized compilers.

To isolate a single program, use `out/jihoop check FILE.jhp` or
`out/jihoop run FILE.jhp`. To inspect the execution boundary, use
`out/jihoop emit-core FILE.jhp`.

## Website tests

The [website](../site/README.md) uses [Folio](https://github.com/jihoop-lang/folio)
to build the online manual from the same Markdown as the terminal reader.
The first build fetches the pinned generator and a historical dependency
for the package lesson. The build uses Git, Node.js, GNU tar and gzip.
[Jihoop Script](../site/assets.jhps) generates the installer and playground
files. The website and installation tests also use Python 3.

```sh
./site/build
python3 -B tests/site.py
python3 -B tests/install.py
node tests/playground.mjs
```

The checks validate both languages, follow links and search results, test
the [installer](../site/install.sh) in a temporary home with local downloads
and run the examples through the WebAssembly worker.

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
field, [the two-point spectrum and its stalks](geometry.md#independent-check),
[the universal property of Kähler differentials](../tests/CheckDifferential.agda),
[the normalized bar and shifted module](derived.md#checking-and-computation),
the Yoneda lemma and full faithfulness, Kleisli composition,
the Writer monad, [cardinal equality, countable bijections and
diagonals](../tests/CheckCardinal.agda), [induction and the diagonal
on order types](../tests/CheckHartogs.agda), set truncation,
set quotients, the first isomorphism theorem for surjections, signed
parity, nested recursion and inductive-inductive interpretation.

These are hand translations of the arguments. The jihoop checker,
its computation rules and the generated binaries remain unverified.
For a difference in how the two systems compute transport, see the
[higher cell example](inductive.md#higher-cells).
