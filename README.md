# jihoop 0.9.0

jihoop is a small self-hosted language for Linux and WebAssembly. Its core has
C-style values, records, raw pointers and direct calls. Sum types, pattern
matching and compile-time specialization give it an ML-style way to
organize those values.

Read the manual in [English](https://jihoop-lang.github.io/jihoop/docs/)
or [한국어](https://jihoop-lang.github.io/jihoop/docs/ko/),
[try jihoop in your browser](https://jihoop-lang.github.io/jihoop/#playground)
or [install jihoop](#get-the-compiler).

The [compiler](compiler/main.jhp) is written in jihoop. Its
[tinyasm port](compiler/tinyasm/) emits static x86-64 and AArch64 Linux executables.
The [Wasm backend](compiler/wasm/) writes WASI Preview 1 modules.
An ordinary build works offline with a shell, gzip and standard Linux
utilities. The Linux compiler and its native output run without a C
toolchain, libc or LLVM.

On Linux, [libjihoop](lib/README.md) supplies a small `_start` that calls
`main` and exits with its result. Its Linux interface uses native
[`asm` blocks](docs/language.md#inline-assembly). You can also
[write your own entry point](examples/native/start.jhp). After `./dev`,
run `out/jihoop run examples/native/start.jhp -- answer` to print `answer = 42`.

Version 0.9.0 adds [parameterized modules](docs/modules.md#parameterized-modules).
The [group example](examples/modules/groups.jhp) proves a law once and
uses it for both integers and bits. Run `jihoop check --watch examples/modules/groups.jhp`
on Linux to [check your edits](docs/compiler.md#check-sessions) as you save.

Use `import std.io` for `io.println`, or `import std` for `std.io.println`.
Inside a block, `open std.io` brings `println` into scope.
The [libraries](lib/README.md) also include Linux threads, atomic
operations and raw terminal I/O. See the [release notes](docs/releases.md)
for examples and upgrade instructions.

## Get the compiler

On **Linux x86-64 or AArch64**, install the compiler, libraries and
manual together. The [installer](https://jihoop-lang.github.io/jihoop/install.sh)
selects the host architecture and checks the archive's SHA-256 digest
before unpacking it.

```sh
curl -fsSL https://jihoop-lang.github.io/jihoop/install.sh | sh
```

The website builds all three components from the same revision of `main`.
The installer links `~/.local/bin/jihoop` to the installation under
`~/.local/share/jihoop/`. It leaves your shell configuration alone.
If needed, run `export PATH="$HOME/.local/bin:$PATH"` and add that line to
your shell profile. You can now start a project and read the manual offline.

```sh
jihoop init hello
cd hello
jihoop run
jihoop doc language
jihoop doc modules
jihoop search Kleisli
```

The program prints `Hello, jihoop!`. Rerun the installer to update the
compiler, libraries and manual together. To inspect the script first or pick
a different location, download it and run `sh install.sh --prefix "$HOME/tools"`.
That puts the command in `$HOME/tools/bin/`. If an unrelated `jihoop` already
exists there, the installer leaves it in place. To uninstall, remove the
`bin/jihoop` link and the builds under `share/jihoop/` in that prefix.

### Manual installation and WASI

Get an archive and `SHA256SUMS` from
[Manual downloads](https://jihoop-lang.github.io/jihoop/#install).
Save them in an empty directory and run
`sha256sum --ignore-missing -c SHA256SUMS` before extracting the archive.
Keep `bin/`, `lib/` and `docs/` together. Each compiler builds for all
three targets.

On Linux, add the extracted `bin/` directory to your `PATH`. For WASI
Preview 1, run [Wasmtime](https://docs.wasmtime.dev/cli-options.html#run)
from the extracted directory with access to the library and manual.

```sh
wasmtime --dir . bin/jihoop.wasm doc language
```

The [Node.js runner](docs/targets.md#webassembly) also works in a checkout.
The [compiler-only archives](docs/bootstrap.md#reproducing-the-release)
are for users who supply their own files.

## Try it

Run these commands from the repository root. If you're moving an existing
project to `.jhp`, rename its sources and update their source paths,
the manifest entry and any build commands. Keep the original filenames
when including files from older dependencies.

```sh
./dev
out/jihoop run examples/option.jhp
out/jihoop run examples/option.jhp -- one two
out/jihoop run examples/modules/main.jhp
out/jihoop run examples/modules/groups.jhp
out/jihoop build examples/tree.jhp -o out/tree
out/tree
```

The two Option runs print `answer = 42` and `answer = 44`. The tree evaluator
prints `42`. The compiler can also cross-compile from
x86-64 Linux to AArch64 Linux. Run
`out/jihoop build --target aarch64 examples/tree.jhp -o out/tree.arm64`
and execute the binary on AArch64 or with `qemu-aarch64 out/tree.arm64`.
To try WebAssembly, run

```sh
out/jihoop build --target wasm32 examples/tree.jhp -o out/tree.wasm
node scripts/wasi.cjs out/tree.wasm
```

See [targets and cross-compilation](docs/targets.md) to run the compiler
itself under WASI.

Run `out/jihoop check --watch examples/modules/groups.jhp` on Linux to
recheck edits and reuse verified dependencies. An editor can also start
[an incremental session](docs/compiler.md#check-sessions) and request a
check by sending a newline.

Here is [examples/option.jhp](examples/option.jhp). The pipes pass the
previous result as the first ordinary argument.

```jihoop
import "@std/io.jhp" { print, print_int, println }
import "@std/option.jhp" as opt

fn double(n: i64) -> i64 { n * 2 }

fn main(argc: i64) {
    let base = comptime { opt.Some(21) |> opt.map(double) |> opt.value_or(0) }
    let extra = if argc == 1 { opt.Option(i64).None } else { opt.Some(argc - 1) }
    let label = opt.Some("answer = ") |> opt.value_or("?")
    print(label)
    print_int(base + opt.value_or(extra, 0))
    println("")
}
```

[Option and its functions](lib/std/option.jhp) are library code. Run
`out/jihoop emit-core examples/option.jhp` to see `base` become the
constant `42`. The two runtime calls to `value_or` use separate
instances for `i64` and `*u8`. In [the choice example](examples/choice.jhp),
one `score` function runs at both stages.

Run `out/jihoop run examples/result.jhp` to try a [fallible pipeline](examples/result.jhp).
It parses a digit, divides 84 by the result and describes the quotient.
An invalid digit and a zero divisor each carry their own error through
the remaining calls.

## Jihoop Script

The current checkout also runs dynamically typed [Jihoop Script](docs/script.md)
files (`.jhps`). Start at the top of a file, pass arguments after `--` or
enter expressions in the Linux REPL. Try the [pipeline](examples/script/pipeline.jhps)
and [word counter](examples/script/count.jhps) after `./dev`.

```sh
out/jihoop run examples/script/pipeline.jhps
out/jihoop examples/script/count.jhps red blue red
out/jihoop examples/script/sales.jhps --top 1 --json
out/jihoop -c 'println(sum(range(10)))'
out/jihoop build examples/script/count.jhps -o out/count
out/count red blue red
out/jihoop repl
```

The first example prints `20`. The counter prints `red 2` and `blue 1`.
Use `-c` for inline code or `-` to read a script from standard input.
The [CSV sales report](examples/script/sales.jhps) groups orders by
product. `--top 1 --json` prints the leading product and the grand total.
[Run the sample in your browser](https://jihoop-lang.github.io/jihoop/?example=script/sales.jhps#playground)
or pass files with `product,quantity,price` columns. The
[request log example](https://jihoop-lang.github.io/jihoop/?example=script/logs.jhps#playground)
uses regular expressions and statistics to summarize response times by path.

The [native example](examples/script/native.jhps) passes public `.jhp`
functions to `filter` and `map`. The [Writer test](tests/monad.jhps) uses
files and subprocesses to check 324 equations. Run `./dev test --script`
to exercise the language and its compiler test generators without Python.
Both the
[compiler](compiler/script/compiler.jhp) and the
[runtime](lib/std/script.jhp) use Jihoop.

## Projects and packages

From the checkout root after `./dev`, run the [local package example](examples/packages/)
or start an application.

```sh
out/jihoop run --offline examples/packages/src/main.jhp
out/jihoop check --lib examples/packages/arithmetic/double.jhp
export PATH="$PWD/out:$PATH"
jihoop init hello
cd hello
jihoop run
jihoop build
```

The example prints `42`. The new application prints `Hello, jihoop!`
and builds to `out/hello`. Its [jihoop.jihoop manifest](docs/packages.md)
sets the entry point and can declare local directories and Git dependencies.
To call `io.println` use `import "@std/io.jhp" as io`. For the dependency
`math` use `import "@math/double.jhp" as arithmetic` and call
`arithmetic.double(21)`. The [module example](examples/modules/) uses
two libraries that each export a function named `bytes`.

The first build fetches missing Git dependencies and pins their commits in
`jihoop.lock`. Commit the lock with the manifest. Use `jihoop fetch` to
prepare the cache and `jihoop run --offline` to use it without Git.
Run `jihoop doc packages` for the full walkthrough.

## Read the docs in a terminal

The [interactive manual](https://jihoop-lang.github.io/jihoop/docs/start/)
and `jihoop doc` use the same Markdown files. On the web, run a program
or edit a proof and check it with the WebAssembly compiler. The
[website](site/README.md) is built with [Folio](https://github.com/jihoop-lang/folio),
a static site generator written in jihoop.

Run `jihoop` after installation or `out/jihoop` after building from source.

```sh
jihoop doc
jihoop doc language
jihoop search Kleisli
jihoop doc monad
```

`doc` lists the pages in reading order. Use the name in the left column
to print a page. If you only know a term, `search` shows the command to
open each matching page.

Both commands read the [local Markdown files](docs/README.md) from the
first run. See [terminal documentation](docs/compiler.md#terminal-documentation)
to use another copy of the manual.

## Cubical type theory

The [mathematics library](docs/math.md) ships with the compiler. Use
`import "@libmath/algebra/group.jhp" as group` for groups or
`import "@libmath/category/yoneda.jhp" { yoneda }` for the Yoneda lemma.
Run `jihoop doc math` for the module guide.

The compiler checks `def`, `theorem`, `opaque` and `hit` declarations in
an experimental dependent type theory. The
[cubical library](lib/libmath/foundations/cubical.jhp) defines `ua` using
`Glue`. The [univalence proof](lib/libmath/foundations/univalence.jhp)
checks both inverse laws between paths of types and equivalences.
[Universe parameters](docs/cubical.md#universe-parameters) let one
definition work at several levels. For example, the same `RingHom`
describes maps between small rings and maps into a ring of sections.

```sh
./dev
out/jihoop check lib/libmath/foundations/univalence.jhp
out/jihoop run examples/univalence.jhp -- on
```

The [example](examples/univalence.jhp) transports a boolean to a switch
with reversed tags, prints `On`, then transports it back and prints
`true`. See [Cubical programs and proofs](docs/cubical.md) for the rules,
the trust assumptions and the limits of computation.

[Proof tactics](docs/tactics.md) let you introduce arguments, split
cases and rewrite along paths inside `by { ... }`. The
[traffic light example](examples/tactics.jhp) proves that three ticks
bring every light back to its starting color. Run it with
`out/jihoop run examples/tactics.jhp`. Remove one tick in `threeTicks`
to see which input breaks the proof.

Define [higher inductive types](docs/hit.md) with points, paths and
higher cells. The [circle proof](lib/libmath/topology/winding.jhp) constructs an equivalence
between loops and signed integers and proves that concatenation adds
winding numbers. The [torus proof](lib/libmath/topology/torus.jhp) identifies the torus
with a pair of circles.

```sh
out/jihoop check lib/libmath/hit.jhp
out/jihoop run examples/circle.jhp
out/jihoop run examples/winding.jhp
```

[Mutual and indexed families](docs/families.md) let constructors choose
their result indices and recurse across types. The [tree and forest
example](lib/libmath/data/grove.jhp) tracks sizes through an exchange path. The
[double cover](lib/libmath/topology/sheets.jhp) proves an equivalence between a family
indexed by the circle and the family built from boolean negation.

```sh
out/jihoop check lib/libmath/families.jhp
out/jihoop run examples/grove.jhp
out/jihoop run examples/sheets.jhp
```

The [transfinite cardinal library](docs/cardinal.md) proves that the natural
numbers can enumerate pairs of naturals and that no list exhausts the
binary sequences. It constructs Hartogs successors, iterates alephs and
beths through countable limits, and makes classical hypotheses explicit.
The [diagonal example](examples/cardinal.jhp) accepts a square of bits
and prints a row missing from it.

```sh
out/jihoop check lib/libmath/cardinal.jhp
out/jihoop run examples/cardinal.jhp -- 010 100 110
```

The [algebra library](docs/algebra.md) builds groups, rings and fields
from dependent pairs. [Group univalence](lib/libmath/algebra/grouppath.jhp) identifies
paths of groups with group isomorphisms. Applying it to
[π₁(S¹) ≅ ℤ](lib/libmath/topology/pi1.jhp) gives a path that computes winding numbers.
The [torus proof](lib/libmath/topology/torusgroup.jhp) uses a direct product to compute
both winding numbers in π₁(T²) ≅ ℤ × ℤ.
The [general construction](lib/libmath/topology.jhp) uses set-truncated loops,
preserves products and gives π₁(S²) ≅ 1.
The library also implements [𝔽₂](lib/libmath/algebra/f2.jhp) on booleans.

```sh
out/jihoop check lib/libmath/algebra.jhp
out/jihoop check lib/libmath/topology.jhp
out/jihoop run examples/orientation.jhp
out/jihoop run examples/torus.jhp
out/jihoop run examples/f2.jhp
```

The [algebraic geometry library](docs/geometry.md) builds spectra from
commutative rings, localizes at their points and glues regular functions.
It constructs [schemes](lib/libmath/geometry/scheme.jhp), open subschemes
and morphisms. The [two-point example](examples/scheme.jhp) glues a
section on Spec(𝔽₂ × 𝔽₂) and reads it back on each chart.
[Affine recovery](docs/affine.md) identifies functions and equations
on quotient spectra. [Gluing along open immersions](docs/gluing.md)
builds schemes with specified charts and proves their universal property.

```sh
out/jihoop check lib/libmath/geometry.jhp
out/jihoop check lib/libmath/affine.jhp
out/jihoop check lib/libmath/gluing.jhp
out/jihoop check lib/libmath/line.jhp
out/jihoop run examples/scheme.jhp
```

[Differentials](docs/differential.md) compute the tangent space of
xy = 0 from the Jacobian. [De Rham cohomology](docs/derham.md) takes
the quotient of closed forms by exact forms and carries a Hodge
filtration. On the [projective line](docs/projective.md) the standard
two-chart complex has a class in total degree two represented by dt/t.
The residue recovers its coefficient. [Twists](docs/twists.md) on the same
cover give a perfect pairing by extraction of a Laurent coefficient.
[Line bundles](docs/bundles.md) connect this computation to the glued
scheme. For example, the two coefficients of a section of O(1)
determine that section on both charts.

```sh
out/jihoop run examples/node.jhp
out/jihoop run examples/differential.jhp
out/jihoop run examples/plane.jhp
out/jihoop run examples/projective.jhp
```

The [derived algebraic geometry library](docs/derived.md) builds
affine presentations from simplicial commutative rings. It constructs
the ring π₀, its modules πₙ and a simplicial sheaf on Spec(π₀).
The [two-point example](examples/shift.jhp) computes the action of
𝔽₂ × 𝔽₂ on π₁ of a square-zero extension. In the
[derived self-intersection](docs/derived.md#a-derived-self-intersection)
over 𝔽₂[ε]/(ε²), a copy of 𝔽₂ survives in every degree.

```sh
out/jihoop check lib/libmath/derived/core.jhp
out/jihoop check lib/libmath/derived/spec.jhp
out/jihoop check lib/libmath/derived.jhp
out/jihoop run examples/shift.jhp
out/jihoop run examples/derived.jhp
```

The [category theory library](docs/yoneda.md) proves the
[Yoneda lemma](lib/libmath/category/yoneda.jhp) for small categories and set-valued
presheaves. Evaluating a natural transformation from Hom(−, a) to P at
the identity of a gives an element of P(a). The example uses this one
value to recover the states of two lamps under every possible wiring.

```sh
out/jihoop check lib/libmath/category/yoneda.jhp
out/jihoop run examples/yoneda.jhp
```

The [monad library](docs/monad.md) derives the laws of `bind` and
constructs the Kleisli category from an endofunctor, its unit and
multiplication, and the three monad laws. The Writer example records
lamp commands in order and counts flips modulo two.

```sh
out/jihoop check lib/libmath/category/kleisli.jhp
out/jihoop run examples/monad.jhp
```

The fundamental group of the [figure eight](docs/eight.md) is the
free group on two generators. [Gluing two circles](lib/libmath/topology/wedge.jhp) gives
the same computation. The map to the torus sends the commutator
`abAB` to zero and realizes [abelianization](lib/libmath/topology/abelianization.jhp).
In the example, uppercase letters traverse loops backwards.

```sh
out/jihoop check lib/libmath/topology/eightgroup.jhp
out/jihoop run examples/eight.jhp -- ab ba abBA abAB
```

[Set truncation and quotients](docs/quotients.md) use recursive path
fields to identify parallel paths. The [quotient group](lib/libmath/algebra/quotgroup.jhp)
has a projection and a universal property for homomorphisms.
The [first isomorphism theorem](lib/libmath/algebra/image.jhp) identifies G / ker f
with the image of f. [Signed parity](lib/libmath/algebra/modtwo.jhp) applies it to
prove ℤ/2ℤ ≅ (𝔽₂, +).

```sh
out/jihoop check lib/libmath/foundations/settrunc.jhp
out/jihoop check lib/libmath/algebra/image.jhp
out/jihoop run examples/modtwo.jhp
```

[Nested recursion](docs/nested.md) lets a node store its children in
a user-defined list. The [rose tree library](lib/libmath/data/rose.jhp) proves that
mapping labels preserves identity and composition.

```sh
out/jihoop check lib/libmath/data/rose.jhp
out/jihoop run examples/rose.jhp -- odd
```

[Inductive-inductive types](docs/inductive.md) let a family depend on
another member of the same block. The [typed syntax](lib/libmath/data/context.jhp)
defines contexts, types and terms together and interprets dependent
function application.

```sh
out/jihoop check lib/libmath/inductive.jhp
out/jihoop run examples/context.jhp
```

## Optimized builds

Use `-O3` for all three targets. On x86-64 Linux,
`out/jihoop build -O3 -march=native examples/tree.jhp -o out/tree` also
allows the compiler to use local vector instructions. The default is
`-O0`. See [optimization](docs/optimization.md) for portability constraints.

The [0.7.0 benchmarks](docs/benchmarks.md) compare 17 integer workloads
with optimized GCC and measure the effect of libjihoop on
[Linux calls and startup](docs/benchmarks.md#linux-runtime) and
[compiler performance](docs/benchmarks.md#compiler-performance).
Run `python3 -B bench/run.py` and `python3 -B bench/run.py --suite throughput`
to compare a local build. Both suites check every timed result.

## Build and verify

| Command | What it does |
| --- | --- |
| `./dev` | Verify the bundled seed and build `out/jihoop` from source. |
| `./dev test` | Build and test the compiler and generated programs. Requires Python 3. |
| `./dev test --script` | Run the [Jihoop Script suite](tests/script_suite.jhps) with an empty PATH. No Python required. |
| `./dev test --cross` | Run each target and compare all nine compiler builds. Requires Node and QEMU. |
| `./dev test --agda` | Check the [independent translations](docs/bootstrap.md#independent-mathematical-checks) with Cubical Agda. |
| `./dev bootstrap` | Build three generations and compare stages 2 and 3 byte for byte. |
| `./dev verify-seed` | Rebuild both Linux seeds with the previous jihoop release and compare their bytes. |

Seed verification needs a Git checkout with the pinned source history.
See [Bootstrap and testing](docs/bootstrap.md) for the build steps.

## Scope

This is an experimental compiler. Memory management is explicit, pointers
are unchecked, and the language has no garbage collector or ownership
checker. Templates support multiple type parameters and one named compile-time
callback. There is no implicit closure allocation, general type inference
across functions, external linker or C FFI. The syntax and ABI may change.

Read the [language guide](docs/language.md), [compiler notes](docs/compiler.md)
or [documentation index](docs/README.md). The code is distributed under
[Apache-2.0](LICENSE). The [Unicode tables](lib/std/script/unicode_data.jhp)
include the Unicode License v3. Their [generator](scripts/unicode.jhps)
uses Jihoop Script and the Unicode 18.0.0 Character Database.
