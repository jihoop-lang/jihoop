# Building Jihoop

[한국어](bootstrap.ko.md) · [Getting started](../README.md) · [Compiler proofs](../proof/README.md)

A checkout or source release contains four native seed compilers. The
build selects the host seed, checks its [SHA-256 digest](https://github.com/jihoop-lang/jihoop/blob/v0.32.0/bootstrap/SHA256SUMS),
compiles the `.jhl` files in [compiler](../compiler/) in bytewise name order
and uses that compiler to rebuild itself with the current runtime.
It checks the new executable before replacing the previous build.
It needs local file utilities and no package downloads, C compiler,
assembler or linker.

| Host | Run from the checkout | Result |
| --- | --- | --- |
| Linux x86-64 or ARM64 | `./bootstrap/stage1` | `out/jihoop` |
| Apple Silicon with native macOS shell | `./bootstrap/stage1` | `out/jihoop` |
| Windows x64 with PowerShell | `.\bootstrap\stage1.ps1` | `out\jihoop.exe` |

On Linux and macOS, repeat the build using the compiler you just built.

```sh
./bootstrap/stage1
work=$(mktemp -d out/rebuild.XXXXXXXX)
out/jihoop build selfhost -o "$work/next"
cmp out/jihoop "$work/next"
out/jihoop run examples/kernel/lamp.jhl
```

Use a new path with `-o`. The compiler refuses to overwrite an existing
output. The bootstrap script handles replacement after successful checks.
Keep the [library](../lib/) beside `out/` when using imports from `@std/`.

## Provenance

[The source pin](https://github.com/jihoop-lang/jihoop/blob/v0.32.0/bootstrap/SOURCE) identifies the revision that built
the bundled **seeds**. The checkout can contain newer compiler sources.
Each release package contains a compiler rebuilt from the tagged sources.

From an x86-64 or ARM64 Linux checkout with Git history, run
`./bootstrap/verify`. It extracts that local revision to a temporary
directory, builds with the previous Linux seed, regenerates all four
hosts and compares every byte. It never executes the four pins being
checked. The earlier Linux pair and its historical bridge are preserved
in the pinned revision under `bootstrap/native/`. For the optional earlier
step, check out that revision separately and run `./bootstrap/native/verify`.

Matching bytes test reproducibility. The seed compiler, host, runtime
and native code outside the [proved subset](../proof/README.md) still
matter for trust. Use a trusted copy of the repository or release for
the initial digests.
