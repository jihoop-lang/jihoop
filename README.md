# jihoop 0.3.0

jihoop is a small self-hosted language for Linux and WebAssembly. Its core has
C-style values, records, raw pointers and direct calls. Sum types, pattern
matching and compile-time specialization give it an ML-style way to
organize those values.

[Try jihoop in your browser](https://jihoop-lang.github.io/jihoop/#playground)
or [download the compiler](#get-the-compiler).

The [compiler](compiler/main.jp) is written in jihoop. Its
[tinyasm port](compiler/tinyasm/) emits static x86-64 and AArch64 Linux executables.
The [Wasm backend](compiler/wasm/) writes WASI Preview 1 modules.
An ordinary build works offline with a shell, gzip and standard Linux
utilities. The Linux compiler and its native output run without a C
toolchain, libc or LLVM.

Version 0.3.0 adds [cubical programs and proofs](#cubical-type-theory),
[proof tactics](docs/tactics.md) and a [terminal documentation reader](#read-the-docs-in-a-terminal).

## Get the compiler

Download a [jihoop 0.3.0 release](https://github.com/jihoop-lang/jihoop/releases/tag/v0.3.0)
for the system that will run the compiler. Each compiler builds programs
for all three targets. The archives include the library, examples,
documentation and compiler source.

| Host | Download | Compiler |
| --- | --- | --- |
| Linux x86-64 | [x86_64-linux.tar.gz](https://github.com/jihoop-lang/jihoop/releases/download/v0.3.0/jihoop-v0.3.0-x86_64-linux.tar.gz) | `bin/jihoop` |
| Linux AArch64 | [aarch64-linux.tar.gz](https://github.com/jihoop-lang/jihoop/releases/download/v0.3.0/jihoop-v0.3.0-aarch64-linux.tar.gz) | `bin/jihoop` |
| WASI Preview 1 | [wasm32-wasi.tar.gz](https://github.com/jihoop-lang/jihoop/releases/download/v0.3.0/jihoop-v0.3.0-wasm32-wasi.tar.gz) | `bin/jihoop.wasm` |

Download [SHA256SUMS](https://github.com/jihoop-lang/jihoop/releases/download/v0.3.0/SHA256SUMS)
beside your archive. On Linux, verify it and run the example.

```sh
sha256sum --ignore-missing -c SHA256SUMS
tar -xzf "jihoop-v0.3.0-$(uname -m)-linux.tar.gz"
cd "jihoop-v0.3.0-$(uname -m)-linux"
bin/jihoop --version
bin/jihoop run -O3 examples/option.jp
```

For WASI, extract the WASI archive and run these commands from the
extracted directory with Node.js. Both examples print `answer = 42`.

```sh
node scripts/wasi.cjs --dir . bin/jihoop.wasm build -O3 examples/option.jp -o option.wasm
node scripts/wasi.cjs option.wasm
```

## Try it

Run these commands from the repository root.

```sh
./dev
out/jihoop run examples/option.jp
out/jihoop run examples/option.jp -- one two
out/jihoop build examples/tree.jp -o out/tree
out/tree
```

The two runs print `answer = 42` and `answer = 44`. The tree evaluator
prints `42`. The compiler can also cross-compile from
x86-64 Linux to AArch64 Linux. Run
`out/jihoop build --target aarch64 examples/tree.jp -o out/tree.arm64`
and execute the binary on AArch64 or with `qemu-aarch64 out/tree.arm64`.
To try WebAssembly, run

```sh
out/jihoop build --target wasm32 examples/tree.jp -o out/tree.wasm
node scripts/wasi.cjs out/tree.wasm
```

See [targets and cross-compilation](docs/targets.md) to run the compiler
itself under WASI.

Here is [examples/option.jp](examples/option.jp). The pipes pass the
previous result as the first ordinary argument.

```jihoop
include "../lib/io.jp"
include "../lib/option.jp"

fn double(n: i64) -> i64 { n * 2 }

fn main(argc: i64) {
    let base = comptime { Some(21) |> map(double) |> value_or(0) }
    let extra = if argc == 1 { Option(i64).None } else { Some(argc - 1) }
    let label = Some("answer = ") |> value_or("?")
    print(label)
    print_int(base + value_or(extra, 0))
    println("")
}
```

[Option and its functions](lib/option.jp) are library code. Run
`out/jihoop emit-core examples/option.jp` to see `base` become the
constant `42`. The two runtime calls to `value_or` use separate
instances for `i64` and `*u8`. In [the choice example](examples/choice.jp),
one `score` function runs at both stages.

## Read the docs in a terminal

Use `bin/jihoop` in an extracted Linux archive or `out/jihoop` after
building from source with `./dev`.

```sh
out/jihoop doc
out/jihoop doc language
out/jihoop search Kleisli
out/jihoop doc monad
```

`doc` lists the pages in reading order. Use the name in the left column
to print a page. If you only know a term, `search` shows the command to
open each matching page.

The release archives and source checkout include the
[Markdown files](docs/README.md) for offline reading.
On Linux, a standalone binary downloads the manual with `curl` on first
use and keeps it for offline reading and search. Run `jihoop doc --update`
to refresh the [downloaded copy](docs/compiler.md#terminal-documentation).

## Cubical type theory

The compiler checks `def`, `theorem`, `opaque` and `hit` declarations in
an experimental dependent type theory. The [cubical library](lib/cubical.jp)
defines `ua` using `Glue`. The [univalence proof](lib/univalence.jp) checks
both inverse laws between paths of types and equivalences.

```sh
./dev
out/jihoop check lib/univalence.jp
out/jihoop run examples/univalence.jp -- on
```

The [example](examples/univalence.jp) transports a boolean to a switch
with reversed tags, prints `On`, then transports it back and prints
`true`. See [Cubical programs and proofs](docs/cubical.md) for the rules,
the trust assumptions and the limits of computation.

[Proof tactics](docs/tactics.md) let you introduce arguments, split
cases and rewrite along paths inside `by { ... }`. The
[traffic light example](examples/tactics.jp) proves that three ticks
bring every light back to its starting color. Run it with
`out/jihoop run examples/tactics.jp`. Remove one tick in `threeTicks`
to see which input breaks the proof.

Define [higher inductive types](docs/hit.md) with points, paths and
higher cells. The [circle proof](lib/winding.jp) constructs an equivalence
between loops and signed integers and proves that concatenation adds
winding numbers. The [torus proof](lib/torus.jp) identifies the torus
with a pair of circles.

```sh
out/jihoop check lib/hit.jp
out/jihoop run examples/circle.jp
out/jihoop run examples/winding.jp
```

[Mutual and indexed families](docs/families.md) let constructors choose
their result indices and recurse across types. The [tree and forest
example](lib/grove.jp) tracks sizes through an exchange path. The
[double cover](lib/sheets.jp) proves an equivalence between a family
indexed by the circle and the family built from boolean negation.

```sh
out/jihoop check lib/families.jp
out/jihoop run examples/grove.jp
out/jihoop run examples/sheets.jp
```

The [algebra library](docs/algebra.md) builds groups, rings and fields
from dependent pairs. [Group univalence](lib/grouppath.jp) identifies
paths of groups with group isomorphisms. Applying it to
[π₁(S¹) ≅ ℤ](lib/pi1.jp) gives a path that computes winding numbers.
The [torus proof](lib/torusgroup.jp) uses a direct product to compute
both winding numbers in π₁(T²) ≅ ℤ × ℤ.
The [general construction](lib/topology.jp) uses set-truncated loops,
preserves products and gives π₁(S²) ≅ 1.
The library also implements [𝔽₂](lib/f2.jp) on booleans.

```sh
out/jihoop check lib/algebra.jp
out/jihoop check lib/topology.jp
out/jihoop run examples/orientation.jp
out/jihoop run examples/torus.jp
out/jihoop run examples/f2.jp
```

The [category theory library](docs/yoneda.md) proves the
[Yoneda lemma](lib/yoneda.jp) for small categories and set-valued
presheaves. Evaluating a natural transformation from Hom(−, a) to P at
the identity of a gives an element of P(a). The example uses this one
value to recover the states of two lamps under every possible wiring.

```sh
out/jihoop check lib/yoneda.jp
out/jihoop run examples/yoneda.jp
```

The [monad library](docs/monad.md) derives the laws of `bind` and
constructs the Kleisli category from an endofunctor, its unit and
multiplication, and the three monad laws. The Writer example records
lamp commands in order and counts flips modulo two.

```sh
out/jihoop check lib/kleisli.jp
out/jihoop run examples/monad.jp
```

The fundamental group of the [figure eight](docs/eight.md) is the
free group on two generators. [Gluing two circles](lib/wedge.jp) gives
the same computation. The map to the torus sends the commutator
`abAB` to zero and realizes [abelianization](lib/abelianization.jp).
In the example, uppercase letters traverse loops backwards.

```sh
out/jihoop check lib/eightgroup.jp
out/jihoop run examples/eight.jp -- ab ba abBA abAB
```

[Set truncation and quotients](docs/quotients.md) use recursive path
fields to identify parallel paths. The [quotient group](lib/quotgroup.jp)
has a projection and a universal property for homomorphisms.
The [first isomorphism theorem](lib/image.jp) identifies G / ker f
with the image of f. [Signed parity](lib/modtwo.jp) applies it to
prove ℤ/2ℤ ≅ (𝔽₂, +).

```sh
out/jihoop check lib/settrunc.jp
out/jihoop check lib/image.jp
out/jihoop run examples/modtwo.jp
```

[Nested recursion](docs/nested.md) lets a node store its children in
a user-defined list. The [rose tree library](lib/rose.jp) proves that
mapping labels preserves identity and composition.

```sh
out/jihoop check lib/rose.jp
out/jihoop run examples/rose.jp -- odd
```

[Inductive-inductive types](docs/inductive.md) let a family depend on
another member of the same block. The [typed syntax](lib/context.jp)
defines contexts, types and terms together and interprets dependent
function application.

```sh
out/jihoop check lib/inductive.jp
out/jihoop run examples/context.jp
```

## Optimized builds

Use `-O3` for all three targets. On x86-64 Linux,
`out/jihoop build -O3 -march=native examples/tree.jp -o out/tree` also
allows the compiler to use local vector instructions. The default is
`-O0`. See [optimization](docs/optimization.md) for portability constraints.

[Benchmarks against GCC](docs/benchmarks.md) cover the seven original
kernels and ten additional measurements, including inputs with and
without repeating windows. Run `python3 -B bench/run.py` and
`python3 -B bench/run.py --suite throughput` to compare a local build.
Both suites check the output of every timed process.

## Build and verify

| Command | What it does |
| --- | --- |
| `./dev` | Verify the bundled seed and build `out/jihoop` from source. |
| `./dev test` | Build and test the compiler and generated programs. Requires Python 3. |
| `./dev test --cross` | Run each target and compare all nine compiler builds. Requires Node and QEMU. |
| `./dev test --agda` | Check the [independent translations](docs/bootstrap.md#independent-mathematical-checks) with Cubical Agda. |
| `./dev bootstrap` | Build three generations and compare stages 2 and 3 byte for byte. |
| `./dev bootstrap --from-jihoo` | Start with Jihoo 0.6.0 instead of the bundled jihoop seed. |
| `./dev verify-seed` | Rebuild both pinned seeds from Git history via Jihoo and compare their bytes. |

The last two commands require x86-64 Linux and look for the pinned archive in a sibling `../jihoo2`
checkout. See [Bootstrap and testing](docs/bootstrap.md) for alternatives.

## Scope

This is an experimental compiler. Memory management is explicit, pointers
are unchecked, and the language has no garbage collector or ownership
checker. Templates support one type parameter and one named compile-time
callback. There is no implicit closure allocation, general type inference
across functions, external linker or C FFI. The syntax and ABI may change.

Read the [language guide](docs/language.md), [compiler notes](docs/compiler.md)
or [documentation index](docs/README.md). The code is distributed under
[Apache-2.0](LICENSE).
