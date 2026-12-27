# Bootstrap and testing

To try the language on x86-64 or AArch64 Linux, the checkout already
has what you need. From its root, run these two commands.

```sh
./bootstrap/stage1
out/jihoop learn
```

The first command builds `out/jihoop` offline with the bundled seed.
It uses a POSIX shell, common Linux utilities, gzip and SHA-256. The second
opens six interactive exercises. Use `out/jihoop learn --ko` for Korean.

For the development commands below, put [jbuild](https://github.com/jihoop-lang/jbuild)
on `PATH`. With sibling checkouts, run `../jbuild/bootstrap` and then
`export PATH="$PWD/../jbuild/out:$PATH"`. The full test suite also uses
Jihoop Script (set `JIHOOP_SCRIPT` to override the executable). The first
test run fetches the pinned TUI test helpers with Git.

## Offline build

```sh
jbuild build
out/jihoop --version
out/jihoop check compiler/main.jhp
out/jihoop run examples/hello.jhp -- world
```

[build.jbuild](../build.jbuild) runs the [first build](../bootstrap/stage1) in a private
temporary directory. The script verifies [the checksums](../bootstrap/SHA256SUMS),
decompresses the bundled host compiler and uses it to compile
[main.jhp](../compiler/main.jhp). The driver publishes the result at
`out/jihoop`. Once jbuild is available, the build uses only files in this checkout.
The [compiler manifest](../compiler/jihoop.jihoop) has no dependencies.
It stops package discovery at the compiler even when the checkout is
inside another project. Each stage builds with `--offline`.

## Reproducing the compiler

For routine development, use the ordinary build and focused tests.
Pushing a tag of the form `vX.Y.Z` matching `bootstrap/VERSION` starts
[release CI](https://github.com/jihoop-lang/jihoop/actions/workflows/release.yml).
It runs the regular suite and cross-builds the optimized compiler and
checker for macOS and Windows on Linux. Linux checks the Apple Silicon
executables and their embedded page hashes. Windows rebuilds both tools
and compares them byte for byte with the Linux cross-build.
CI then reproduces both Linux seeds and packages the tagged commit.
Packaging compares stages 2 and 3. After independent archive checks, CI
publishes five compilers and `SHA256SUMS` in a GitHub Release.
Use the commands below to investigate a failure locally.

```sh
jbuild build bootstrap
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

Run `jbuild build verify-seed` on x86-64 or AArch64 Linux with Git, tar and the
local Git history. The [verifier](../bootstrap/verify) extracts the
compiler, library, proof sources and bootstrap files at
[2267e92](https://github.com/jihoop-lang/jihoop/commit/2267e923c6b81e5e0e7f13dbcae484c523c55e2e).
That commit contains the 0.18.1 compiler source and both 0.18.0 Linux
seeds. The verifier copies the current [build plan](../build.jbuild)
into the archive. The previous seeds compile the source directly. The verifier
compares stages 2 and 3, then uses stage 2 to build both Linux compilers
with `-O3` and explicit targets.

The rebuilt bytes must match the decompressed 0.18.1 seeds exactly. The
verifier leaves `out/jihoop` alone. It works offline in a checkout with
the pinned commit.

## Independent seed comparison

On x86-64 Linux, put a reviewed `jihoop-boot` checkout beside `jihoop`.
Use a system C compiler, a shell, gzip and standard Linux utilities.
From the Jihoop checkout matching the seeds, run

```sh
../jihoop-boot/verify .
CC=clang ../jihoop-boot/verify .
```

The second command repeats the comparison with Clang if installed.
The translator reads a temporary copy of `compiler/`, `lib/` and `proof/`.
The system compiler builds the resulting C. That executable compiles
the same Jihoop source with `-O3` for x86-64 and AArch64. The verifier
compares each result with the decompressed seed without running the seed.
Pass a compiler-only release directory as a second argument to check its
two compressed Linux files and `jihoop.wasm` instead.

This diverse double-compiling check can detect a change carried only
by the compiler binary. It assumes reviewed source, a faithful translation
of the subset used here and a trusted host toolchain. A source change,
different options or a translation bug can also cause a mismatch.
The check runs code built from the supplied sources. Use an isolated
environment when reviewing unfamiliar inputs.

`jbuild build verify-ddc` and the optional `jbuild test ddc/seeds` run the
same comparison for development. Use the direct shell command to keep
jbuild itself outside the trust chain. Ordinary builds and release CI
do not require the sibling checkout.

## Reproducing the release

The 0.18.1 compilers use `-O3` with the baseline instruction set for each
target. To reproduce the downloads from a checkout at the release tag, run the
[packaging script](../scripts/package) on Linux with Git, GNU tar and gzip.

```sh
./scripts/package
cd out/release-0.18.1
sha256sum -c SHA256SUMS
```

The script builds from the committed inputs at `HEAD` in a temporary
directory. Each Linux compiler must match its decompressed seed byte for
byte. The release contains these six files.

| File | Contents |
| --- | --- |
| `jihoop-x86_64-linux.gz` | One gzip-compressed x86-64 executable |
| `jihoop-aarch64-linux.gz` | One gzip-compressed AArch64 executable |
| `jihoop-aarch64-macos.gz` | One gzip-compressed Apple Silicon executable |
| `jihoop-x86_64-windows.exe` | One Windows x64 executable |
| `jihoop.wasm` | One WASI Preview 1 command module |
| `SHA256SUMS` | SHA-256 digests of the five downloads |

These are the compiler-only release artifacts. The [website build](../site/build)
separately packages the compiler, [two libraries](packages.md#installed-libraries),
manual and license from one checkout. For a working installation, use
the [installer or one of the complete archives](https://jihoop-lang.github.io/jihoop/#install).

The [release check](../testing/release.jhps) verifies the file list and checksums,
compares each compiler with a fresh build and checks for embedded sources.
Run it from the same release tag.

```sh
jbuild build release -- out/release-0.18.1
```

## Tests

The [plan](../build.jbuild) includes one `.jtest` file per topic.
`--groups` shows counts, `--list` shows IDs and source locations and
`--show` prints the shared setup, command, arguments and expected result.
All three commands work without running the compiler.

```sh
jbuild test --groups
jbuild test --list
jbuild test --show programs/hello-ko
jbuild test programs/hello-ko
jbuild test programs
jbuild test
```

With no selectors, jbuild runs the regular groups. `jbuild test --all`
includes the cross-target, ABI, bootstrap and website tests described here.

[tests/programs.jtest](../tests/programs.jtest) executes the compiler and generated
programs with an empty `PATH`. It checks exit status, stdout, source
diagnostics, ELF segment layout, direct execution and `run`. It also
checks that a failed build preserves an existing output file.

[Module tests](../tests/compiler.jtest) check private names, aliases, re-exports,
block scopes, parameterized modules, entry points, source identity and
independent library installations. [Session tests](../testing/terminal/live.jhps)
exercise cache invalidation, live edits and recovery from failed checks.
[Documentation tests](../tests/compiler.jtest) compare terminal output with each
Markdown file and check that missing pages never trigger downloads.
[Package tests](../tests/compiler.jtest) cover project discovery, source aliases,
manifest edits and offline resolution. When Git is on `PATH`, disposable
local repositories exercise first downloads, moving tags, pinned commits
and failed updates. These tests use no network.

[Cubical tests](../tests/cubical.jtest) check transport in both directions
for all permutations of three points and all 216 combinations of two
sides and a base. They also compare binaries with and without proofs
and exercise invalid terms. Each compiler host builds the
[univalence example](../examples/univalence.jhp).

[Kernel tests](../tests/proofs.jtest) check work limits at their exact
boundaries, implicit universe levels, conversion diagnostics and
one-sided universe boxes. A [conversion probe](../tests/kernel_terms.jhp)
compares 106,128 pairs of terms against de Bruijn indices, once with
normal cache sizes and once with a single slot per cache. A temporary
compiler deliberately alters proofs after elaboration to test replay.
Each host builds the
[kernel program](../tests/kernel.jhp) and must report identical work
and cache counts.

[Higher inductive tests](../tests/hit.jtest) generate cubes up to dimension
five and check their boundaries and induction rules. [Family tests](../tests/families.jtest)
check mutual recursion and indices. See the [libmath tests](https://jihoop-lang.github.io/libmath/docs/tests/)
for the larger mathematical proofs.

[tests/vectors/arithmetic.jhp](../tests/vectors/arithmetic.jhp) uses independently calculated reference
values for arithmetic, shifts, bitwise operations and comparisons. It
checks both native evaluation and explicit compile-time evaluation.
The self-hosting test compares regenerated compilers, example executables
and diagnostic output. [Optimizer tests](../tests/compiler.jtest) include
register pressure across calls, 153 simultaneously live scalars, packed
record fields, dead branches, partial vector lengths, large induction
ranges and recursion. [Reduction tests](../tests/vectors/scans.jhp) check
aliasing, changed elements, periodic inputs and loop-carried state.
Use [`jbuild test cross`](targets.md) to repeat execution and compiler
comparisons on Linux and WASI, including byte comparisons of explicit
x86-64-v4 builds generated by the optimized compilers.
`JIHOOP="$PWD/out/jihoop" jbuild test desktop-tools` checks the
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
for the package lesson. The build uses Jihoop Script, Git, Node.js, GNU tar and gzip.
[The asset builder](../site/assets.jhps) generates the installer and playground files.

```sh
jbuild test site
```

The checks validate both languages, follow links and search results, test
the [installer](../site/install.sh) in a temporary home with local downloads
and run the examples through the WebAssembly worker.
