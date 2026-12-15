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
Git history. It extracts each pinned revision to a temporary directory,
builds the compiler from Jihoo and compares the uncompressed bytes with
the corresponding seed. This check remains useful as the compiler changes.
It leaves `out/jihoop` alone.

| Seed | Source | Last build step |
| --- | --- | --- |
| x86-64 | `c1acd1a` (v0.1.0) | Native stage 2 |
| AArch64 | `d97dc2e` (development snapshot) | Cross-build with that revision's x86-64 stage 2 |

The AArch64 snapshot is only a bootstrap input for development. The
[release](https://github.com/jihoop-lang/jihoop/releases/tag/v0.1.0)
contains the original x86-64 seed. Keep the shared source subset buildable
when changing the compiler and the library files it includes.

## Tests

```sh
./dev test
```

[tests/run.py](../tests/run.py) executes the compiler and generated
programs with an empty `PATH`. It checks exit status, stdout, source
diagnostics, ELF segment layout, direct execution and `run`. It also
checks that a failed build preserves an existing output file.

[tests/arithmetic.py](../tests/arithmetic.py) computes independent expected
values for arithmetic, shifts, bitwise operations and comparisons. It
checks both native evaluation and explicit compile-time evaluation.
The self-hosting test compares regenerated compilers, example executables
and diagnostic output. [Optimizer tests](../tests/optimizer.py) include
register pressure across calls, partial vector lengths, large induction
ranges and recursion. Use [`./dev test --cross`](targets.md) to repeat
execution and compiler comparisons across all three targets.

To isolate a single program, use `out/jihoop check FILE.jp` or
`out/jihoop run FILE.jp`. To inspect the execution boundary, use
`out/jihoop emit-core FILE.jp`.
