# Bootstrap and testing

Start with a trusted checkout on x86-64 Linux. Run these commands at its
root. For AArch64 Linux, substitute `./bootstrap/jihoop-aarch64-linux` on
the first line.

```sh
./bootstrap/jihoop-x86_64-linux build selfhost --offline -O3
out/jihoop learn
```

The first command starts the bundled, statically linked Linux executable.
It reads the Jihoop sources and uses the kernel and procfs. The build
runs with an empty `PATH` and needs no shell commands, C toolchain,
assembler, linker, system libraries, package downloads or network.
The second command opens six interactive exercises.

The seed is a trusted input. To check for accidental damage before
running it, use `(cd bootstrap && sha256sum -c SHA256SUMS)`. The
independent checks below let you rebuild the seeds from source.
They use additional tools and are optional for a self-hosting build.

## Build three generations in Jihoop

```sh
out/jihoop build selfhost --offline -O3
out/jihoop test --offline -O3 bootstrap/selfhost
```

The [Jihoop job](../scripts/selfhost.jhp) builds a compiler, then uses each
new generation to build the next. It compares every byte of generations
two and three and checks the reported version against the project. It
then uses the second generation to build `jproof`, produce a proof about
double negation on Booleans and replay it. It publishes both tools in
`out/` only after all checks pass. Substitute `-O0` for `-O3` to compare
unoptimized builds.

The second command copies the source into a temporary directory, then
runs that build with a cleared environment and an empty `PATH`. It also
runs a program with the new compiler and checks the output.

## Run native jobs

The compiler can run this checkout's [build targets](../build.jhp),
[test groups](../tests/main.jhp) and [CI jobs](../ci.jhp) directly.

```sh
out/jihoop build --list
out/jihoop build jproof --offline
out/jihoop test --show images/linux
out/jihoop test images/linux --offline
out/jihoop -C testing/terminal fetch
out/jihoop ci --offline
```

The last command checks the compiler and proof checker, runs native
tests at both optimization levels and runs the local package example's
own CI. The Linux cross-build job runs `out/jihoop ci desktop --offline -O3`
with `file` and `objdump`. Then `out/jihoop ci artifacts --offline` prepares
the macOS download and the Windows inputs. The Windows worker stages
the compiler, builds its MSVC peer and runs `jihoop ci windows --offline`.
This rebuilds both executables, compares the bytes and checks a proof
before running the native tests.

The terminal session tests use a pinned TUI library. Run the `fetch`
command above once with Git and network access. The compiler and checker
themselves build without external packages.

## Single generation with checksum verification

```sh
./bootstrap/stage1
out/jihoop --version
out/jihoop check compiler/main.jhp
out/jihoop run examples/hello.jhp -- world
```

The optional [stage 1 script](../bootstrap/stage1) uses a POSIX shell,
standard Linux utilities and a private temporary directory. The script verifies [the checksums](../bootstrap/SHA256SUMS),
copies the bundled host compiler and uses it to compile
[main.jhp](../compiler/main.jhp). The driver publishes the result at
`out/jihoop`. All inputs come from this checkout.
The [compiler manifest](../project.jhp) has no dependencies.
It stops package discovery at the compiler even when the checkout is
inside another project. Each stage builds with `--offline`.

## Reproducing the compiler

For routine development, use the ordinary build and focused tests.
Before tagging, run [Test jihoop](https://github.com/jihoop-lang/jihoop/actions/workflows/test.yml)
on the release branch with `verify_release` selected to reproduce the Linux
seeds and check the five downloads without publishing them.

Pushing a tag of the form `vX.Y.Z` matching `bootstrap/VERSION` starts
[release CI](https://github.com/jihoop-lang/jihoop/actions/workflows/release.yml).
It runs the regular suite and cross-builds the optimized compiler and
checker for macOS and Windows on Linux. Linux checks the Apple Silicon
executables and their embedded page hashes. Windows rebuilds both tools
and compares them byte for byte with the Linux cross-build.
CI then reproduces both Linux seeds and packages the tagged commit.
Packaging compares stages 2 and 3. After independent archive checks, CI
publishes five compilers and `SHA256SUMS` in a GitHub Release.
The independent [Apple Silicon check](https://github.com/jihoop-lang/jihoop/actions/workflows/macos.yml)
runs only when started manually. It uses an empty `PATH` to rebuild both
tools on macOS and compares them with the Linux cross-build. Regular
tests and release publication have no dependency on macOS runner availability.

Use the commands below to investigate a failure locally.

```sh
./bootstrap/compare
cmp out/jihoop out/stage3
sha256sum out/stage1 out/jihoop out/stage3
```

All three builds compile the same `.jhp` sources for the host.

| Stage | Built by | Output after a passing comparison |
| --- | --- | --- |
| 0 | Bundled seed, verified and copied locally | Temporary file |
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

Run `./bootstrap/verify` on x86-64 or AArch64 Linux with Git, tar, gzip and the
local Git history. The [verifier](../bootstrap/verify) extracts the
project declaration, compiler, library, proof sources and bootstrap files at
[8c3c397](https://github.com/jihoop-lang/jihoop/commit/8c3c397ddecf89185dde607f9a512b4a15d210e9).
That commit contains the 0.31.0 compiler source and both executable 0.30.0 Linux
seeds. The [comparison script](../bootstrap/compare) runs inside the
historical tree. Its own previous seeds compile the source directly. The verifier
compares stages 2 and 3, then uses stage 2 to build both Linux compilers
with `-O3` and explicit targets.

The rebuilt bytes must match the committed 0.31.0 seeds exactly. The
verifier leaves `out/jihoop` alone. It works offline in a checkout with
the pinned commit.

## Independent seed comparison

On x86-64 Linux, put a reviewed `jihoop-boot` checkout beside `jihoop`.
Use a system C compiler, a shell and standard Linux utilities.
From the Jihoop checkout matching the seeds, run

```sh
../jihoop-boot/verify .
CC=clang ../jihoop-boot/verify .
```

The second command repeats the comparison with Clang if installed.
The translator reads a temporary copy of `compiler/`, `lib/` and `proof/`.
The system compiler builds the resulting C. That executable compiles
the same Jihoop source with `-O3` for x86-64 and AArch64. The verifier
compares each result with the bundled seed without running the seed.
Pass a compiler-only release directory as a second argument to check its
two compressed Linux files and `jihoop.wasm` using gzip.
For all five targets, unpack the three gzip files alongside the Windows
and WebAssembly executables, then run `../jihoop-boot/verify --all . DIR`
with that directory in place of `DIR`.

This diverse double-compiling check can detect a change carried only
by the compiler binary. It assumes reviewed source, a faithful translation
of the subset used here and a trusted host toolchain. A source change,
different options or a translation bug can also cause a mismatch.
The check runs code built from the supplied sources. Use an isolated
environment when reviewing unfamiliar inputs.

`out/jihoop build verify_ddc` and the optional `out/jihoop test ddc/seeds` run the
same comparison for development. Use the direct shell command to keep
the compiler being verified outside the trust chain. Ordinary builds and release CI
do not require the sibling checkout.

## Reproducing the release

The 0.31.0 compilers use `-O3` with the baseline instruction set for each
target. Release CI runs the [Jihoop packager](../scripts/package.jhp)
on Linux with Git, GNU tar, gzip and coreutils. To reproduce the downloads
from `v0.31.0` after verifying the seeds, run the following commands.

```sh
./bootstrap/stage1
out/jihoop ci release --offline
cd "out/release-$(cat bootstrap/VERSION)"
sha256sum -c SHA256SUMS
```

The script builds from the committed inputs at `HEAD` in a temporary
directory. Each Linux compiler must match its committed seed byte for
byte. The release contains these six files.

| File | Contents |
| --- | --- |
| `jihoop-x86_64-linux.gz` | One gzip-compressed x86-64 executable |
| `jihoop-aarch64-linux.gz` | One gzip-compressed AArch64 executable |
| `jihoop-aarch64-macos.gz` | One gzip-compressed Apple Silicon executable |
| `jihoop-x86_64-windows.exe` | One Windows x64 executable |
| `jihoop.wasm` | One WASI Preview 1 command module |
| `SHA256SUMS` | SHA-256 digests of the five downloads |

These are the compiler-only release artifacts. The [website build](../site/publish.jhp)
separately packages the compiler, [two libraries](packages.md#installed-libraries),
manual and license from one checkout. For a working installation, use
the [installer or one of the complete archives](https://jihoop-lang.github.io/jihoop/#install).

After seed verification, `out/jihoop ci release --offline` runs the packager
and the [release check](../testing/release.jhp). The check verifies the file
list and checksums, compares each compiler with a fresh build and checks
for embedded sources. To check an existing directory with the corresponding
checkout, use the following command on Linux with gzip and coreutils.

```sh
out/jihoop build release --offline -- out/release-0.31.0
```

## Tests

The [default tests](../tests/main.jhp) and [optional tests](../tests/optional.jhp)
import one Jihoop module per group. `--groups` shows counts, `--list` shows
IDs and source locations and `--show` prints the test function. These
commands read the sources without running project code.

```sh
out/jihoop test --groups
out/jihoop test --list
out/jihoop test --show programs/hello
out/jihoop test programs/hello
out/jihoop test programs
out/jihoop test
```

With no selectors, Jihoop runs the regular groups. `out/jihoop test --all`
includes the cross-target, ABI, bootstrap and website tests described here.

[tests/cases/programs.jhp](../tests/cases/programs.jhp) executes the compiler and generated
programs with an empty `PATH`. It checks exit status, stdout, source
diagnostics, ELF segment layout, direct execution and `run`. It also
checks that a failed build preserves an existing output file.

[Module tests](../tests/cases/modules.jhp) check private names, aliases, re-exports,
block scopes, parameterized modules, entry points, source identity and
independent library installations. [Session tests](../testing/terminal/live.jhp)
exercise cache invalidation, live edits and recovery from failed checks.
[Documentation tests](../tests/cases/docs.jhp) compare terminal output with each
Markdown file and check that missing pages never trigger downloads.
[Package tests](../tests/cases/packages.jhp) cover project discovery, source aliases,
manifest edits and offline resolution. When Git is on `PATH`, disposable
local repositories exercise first downloads, moving tags, pinned commits
and failed updates. These tests use no network.

[Cubical tests](../tests/cases/cube_transport.jhp) check transport in both directions
for all permutations of three points and all 216 combinations of two
sides and a base. They also compare binaries with and without proofs
and exercise invalid terms. Each compiler host builds the
[univalence example](../examples/univalence.jhp).

[Kernel tests](../tests/cases/kernel.jhp) check work limits at their exact
boundaries, implicit universe levels, conversion diagnostics and
one-sided universe boxes. A [conversion probe](../tests/kernel_terms.jhp)
compares 106,128 pairs of terms against de Bruijn indices, once with
normal cache sizes and once with a single slot per cache. A temporary
compiler deliberately alters proofs after elaboration to test replay.
Each host builds the
[kernel program](../tests/kernel.jhp) and must report identical work
and cache counts.

[Higher inductive tests](../tests/cases/cell_fields.jhp) generate cubes up to dimension
five and check their boundaries and induction rules. [Family tests](../tests/cases/mutual_errors.jhp)
check mutual recursion and indices. See the [libmath tests](https://jihoop-lang.github.io/libmath/docs/tests/)
for the larger mathematical proofs.

[tests/vectors/arithmetic.jhp](../tests/vectors/arithmetic.jhp) uses independently calculated reference
values for arithmetic, shifts, bitwise operations and comparisons. It
checks both native evaluation and explicit compile-time evaluation.
The self-hosting test compares regenerated compilers, example executables
and diagnostic output. [Optimizer tests](../tests/cases/compiler.jhp) include
register pressure across calls, 153 simultaneously live scalars, packed
record fields, dead branches, partial vector lengths, large induction
ranges and recursion. [Reduction tests](../tests/vectors/scans.jhp) check
aliasing, changed elements, periodic inputs and loop-carried state.
Use [`out/jihoop test cross`](targets.md) to repeat execution and compiler
comparisons on Linux and WASI, including byte comparisons of explicit
x86-64-v4 builds generated by the optimized compilers.
`out/jihoop ci desktop --offline -O3` checks the
[macOS and Windows builds](targets.md#macos-and-windows) on Linux.
The [signature test](../testing/macho.jhp) reads the Mach-O load commands
and recomputes the SHA-256 hash of each signed page, including the final
partial page.

To isolate a single program, use `out/jihoop check FILE.jhp` or
`out/jihoop run FILE.jhp`. To inspect the execution boundary, use
`out/jihoop emit-core FILE.jhp`.

## Website tests

The [website](../site/README.md) uses [Folio](https://github.com/jihoop-lang/folio)
to build the online manual from the same Markdown as the terminal reader.
The first build fetches the pinned generator and a historical dependency
for the package lesson. The [site job](../site/publish.jhp) uses Git and
Node.js. The [asset builder](../site/assets.jhp) prepares the playground
and replays the downloadable proofs. For an archive-free preview, run
`out/jihoop ci playground`. After the first build, add `--offline` to use
the pinned checkouts in the cache.

The complete site also uses GNU tar, gzip and Info-ZIP. The Pages workflow
runs `out/jihoop ci site` to build the downloads, check links and verify
installation. You can also select the same group directly.

```sh
out/jihoop test site
```

These checks validate both languages, follow links and search results, test
the [installer](../site/install.sh) in a temporary home with local downloads
and run the examples through the WebAssembly worker.
