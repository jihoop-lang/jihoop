# jihoop 0.18.0

[The Jihoop Project](https://jihoop-lang.github.io/) · [Contributing](https://github.com/jihoop-lang/.github/blob/main/CONTRIBUTING.md)

jihoop is a small self-hosted language for Linux, macOS, Windows and WebAssembly.
Its core has C-style values, records, fixed arrays, unions and typed function
pointers. Sum types, pattern matching and compile-time specialization give it an ML-style way to
organize those values.

Read the manual in [English](https://jihoop-lang.github.io/jihoop/docs/)
or [한국어](https://jihoop-lang.github.io/jihoop/docs/ko/),
[try jihoop in your browser](https://jihoop-lang.github.io/jihoop/#playground)
or [install jihoop](#get-the-compiler).

The [compiler](compiler/main.jhp) is written in jihoop. Its
[tinyasm port](compiler/tinyasm/) emits ELF for Linux x86-64 and AArch64,
Mach-O for Apple Silicon and PE32+ for Windows x64.
The [Wasm backend](compiler/wasm/) writes WASI Preview 1 modules.
The [jbuild](https://github.com/jihoop-lang/jbuild) plan builds offline with
a shell, gzip and standard Linux utilities. The Linux compiler and ordinary Linux programs run without a C
toolchain, libc or LLVM. macOS and Windows programs use the system loader.

On Linux, [libjihoop](lib/README.md) supplies a small `_start` that calls
`main` and exits with its result. Its Linux interface uses native
[`asm` blocks](docs/language.md#inline-assembly). You can also
[write your own entry point](examples/native/start.jhp). After `jbuild build`,
run `out/jihoop run examples/native/start.jhp -- answer` to print `answer = 42`.

[Version 0.18.0](docs/releases.md) lets you [recheck cubical proofs](docs/kernel.md#independent-cubical-replay)
with `jproof`. Try the [stable sort example](https://jihoop-lang.github.io/jihoop/?example=verified_agreement#playground)
to see why sorting and searching in one call finds the same occurrences
as two separate calls. From this checkout, run the example and check
its four theorems against a separate list of goals.

```sh
jbuild build jproof
out/jihoop run examples/verified_agreement.jhp
out/jihoop check --cubical-proof out/sort.jcube examples/verified_agreement.jhp
out/jihoop check --cubical-goals out/sort.jgoals examples/verified_agreement.jhp
out/jproof out/sort.jcube out/sort.jgoals
```

Version 0.17.0 added a native
[language server](docs/compiler.md#language-server). Start `jihoop lsp`
from an editor to check unsaved code, navigate imports and inspect proof
goals. For projects using both `.jhp` and `.jhps`, use `jihoop-script lsp`
from Jihoop Script 0.3.0.

Version 0.16.1 cleans up temporary files and checkouts
when Git cannot start. Fix `PATH` and retry the [package command](docs/packages.md).

Version 0.16.0 checks [module signatures](docs/modules.md#module-signatures),
specializes functions over whole modules and supports private fields and
[multiple compile-time callbacks](examples/callbacks.jhp). The
[reader example](examples/modules/reader.jhp) runs one algorithm over two
different cursor types. Linux, macOS and Windows share APIs for
[processes, paths, time](docs/targets.md#native-processes-and-paths),
[threads and terminals](docs/targets.md#native-threads-and-terminals).

Version 0.15.0 brought `jihoop` and `jproof` to
[Apple Silicon Macs and Windows x64](#macos-and-windows). Use
`--target macos` or `--target windows` to cross-compile a program.
On either system, `jihoop run` builds and runs it directly.

Version 0.14.2 added support for building the
[jihoop-boot translator](docs/c.md#build-the-bootstrap-translator)
from its original C sources with `jihoop cc`. To [check the Linux seeds independently](docs/bootstrap.md#independent-seed-comparison),
build the translator with a trusted system C compiler.

Version 0.14.1 fixed Git wrapper execution and
[local package updates](docs/packages.md#testing-changes-across-repositories)
with shared dependencies. It also added UTF-8 encoding and a buffered
[Unix socket stream](docs/targets.md#unix-sockets-and-shared-memory).

Version 0.14.0 added support for [importing C headers](docs/c.md)
and calling their functions from Jihoop. Try [`strtol` in the playground](https://jihoop-lang.github.io/jihoop/?example=c_import#playground)
or read a JSON value with the unmodified [jsmn header](examples/c/json/jsmn.h).

```sh
jbuild build
out/jihoop run examples/c/json/main.jhp -- '{"answer":42}'
```

The parser runs on Linux and WASI. On Linux the compiler can also
[build and link static libraries](#compile-c) from both languages.

Version 0.13.0 added [signed integer contracts](docs/kernel.md#signed-integer-contracts-as-theorems)
in theorems and [proof goal inspection](docs/tactics.md#inspect-goals-and-search-for-lemmas).
Run the example below to see `apply?` choose the certificate
for `next` and `exact?` prove its precondition.

```sh
jbuild build
out/jihoop check --goals examples/signed_certificate.jhp
```

Try [lower bound in the playground](https://jihoop-lang.github.io/jihoop/?example=lower_bound#playground)
to see why changing `<` to `<=` skips equal keys. Download the proof and
expected Core to [recheck the verification conditions](docs/separation.md#reconstruct-verification-conditions-from-core)
with `jproof`.

Version 0.12.0 introduces checked
[slices](docs/language.md#slices), verified functions, an independent
proof checker and [source formatting](docs/compiler.md#format-source).
Try [binary search in the playground](https://jihoop-lang.github.io/jihoop/?example=binary_search#playground)
or run the same proof locally. Change `lo = mid + 1` to `lo = mid` in
[the implementation](lib/std/verified/search.jhp) to see the failed termination check.

```sh
jbuild build jproof
out/jihoop check --explain --proof out/search.jpc examples/verified_search.jhp
out/jproof out/search.jpc
out/jihoop run -O3 examples/verified_search.jhp
```

Version 0.11.0 adds [floating point and fixed-width integers](docs/language.md#scalars-and-operators),
[fixed arrays and unions](docs/language.md#fixed-arrays-and-unions),
[function pointers and SIMD](docs/language.md#function-pointers-and-simd)
and [typed C calls and callbacks](docs/targets.md#calling-c-on-linux).
Try `out/jihoop run examples/samples.jhp` on Linux or build it for Wasm.
`out/jihoop run examples/native/scale.jhp` calls `ldexp` from libm.

Version 0.10.0 adds [Linux C calls](docs/targets.md#calling-c-on-linux),
dynamic symbol lookup and C record layout tools. Try
`out/jihoop run examples/native/ffi.jhp` on glibc 2.34 or later.

Version 0.9.0 adds [parameterized modules](docs/modules.md#parameterized-modules).
The [switch example](examples/modules/switch.jhp) proves one law for
both colors and booleans. Run `jihoop check --watch examples/modules/switch.jhp`
on Linux to [check your edits](docs/compiler.md#check-sessions) as you save.

Use `import std.io` for `io.println`, or `import std` for `std.io.println`.
Inside a block, `open std.io` brings `println` into scope.
The [libraries](lib/README.md) include [child processes and paths](docs/targets.md#native-processes-and-paths),
threads, atomic operations and raw terminal I/O on Linux, macOS and Windows. See the [release notes](docs/releases.md)
for examples and upgrade instructions.

## Get the compiler

On **Linux x86-64 or AArch64**, install the compiler, proof checker,
libraries and manual together. The [installer](https://jihoop-lang.github.io/jihoop/install.sh)
selects the host architecture and checks the archive's SHA-256 digest
before unpacking it.

```sh
curl -fsSL https://jihoop-lang.github.io/jihoop/install.sh | sh
```

The website builds all components from the same revision of `main`.
The installer links `~/.local/bin/jihoop` and `~/.local/bin/jproof` to the installation under
`~/.local/share/jihoop/`. It leaves your shell configuration alone.
If needed, run `export PATH="$HOME/.local/bin:$PATH"` and add that line to
your shell profile. You can now start a project and read the manual offline.

```sh
jihoop init hello
cd hello
jihoop run
jihoop doc language
jihoop doc modules
jihoop doc kernel
jihoop search "proof tactics"
```

The program prints `Hello, jihoop!`. Rerun the installer to update the
compiler, checker, libraries and manual together. To inspect the script first or pick
a different location, download it and run `sh install.sh --prefix "$HOME/tools"`.
That puts both commands in `$HOME/tools/bin/`. An unrelated `jihoop`
stops installation. An unrelated `jproof` stays in place and the installer
reports the path of the bundled checker. To uninstall, remove the managed
`bin/jihoop` and `bin/jproof` links and the builds under `share/jihoop/`
in that prefix.

### macOS and Windows

Choose **macOS Apple Silicon** or **Windows x64** under
[Manual downloads](https://jihoop-lang.github.io/jihoop/#install).
Check the archive against `SHA256SUMS` and extract it. Keep `bin/`,
`lib/` and `docs/` together and add the extracted `bin/` to your `PATH`. Run
`jihoop --version`, then try the project commands above.

The [target guide](docs/targets.md) covers the native tools, platform
limits and cross-compilation. From a Linux checkout, `jbuild build macos`
and `jbuild build windows` produce the compiler and checker under
`out/native/<target>/bin/`. Copy the repository's `lib/` and `docs/`
next to that `bin/` directory when moving the tools.

### Manual installation and WASI

Get an archive and `SHA256SUMS` from
[Manual downloads](https://jihoop-lang.github.io/jihoop/#install).
Save them in an empty directory and run
`sha256sum --ignore-missing -c SHA256SUMS` before extracting the archive.
Keep `bin/`, `lib/` and `docs/` together. Each compiler in this tree
can build for all five targets.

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

From the repository root on Linux, put [jbuild](https://github.com/jihoop-lang/jbuild)
on `PATH`. With a sibling `jbuild` checkout, run `../jbuild/bootstrap`, then
`export PATH="$PWD/../jbuild/out:$PATH"`. The bundled native seed can
bootstrap both tools without an installed compiler or Script runtime.

Run these commands from the repository root. If you're moving an existing
project to `.jhp`, rename its sources and update their source paths,
the manifest entry and any build commands. Keep the original filenames
when including files from older dependencies.

```sh
jbuild build
out/jihoop run examples/option.jhp
out/jihoop run examples/option.jhp -- one two
out/jihoop run examples/modules/main.jhp
out/jihoop run examples/modules/reader.jhp
out/jihoop run examples/callbacks.jhp
out/jihoop run examples/modules/switch.jhp
out/jihoop build examples/tree.jhp -o out/tree
out/tree
```

The two Option runs print `answer = 42` and `answer = 44`. The tree evaluator
prints `42`. To edit `.jhp` files, set your editor's
[language server](docs/compiler.md#language-server) command to
`out/jihoop lsp --stdio` from this build.

The compiler can also cross-compile from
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

Run `out/jihoop check --watch examples/modules/switch.jhp` on Linux to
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

## Compile C

The experimental [C front end](compiler/c/) compiles a subset of C directly
to Jihoop Core. Build [hello.c](examples/c/hello.c) on its own, then use
`import "arithmetic.h" as c` in [main.jhp](examples/c/main.jhp) to call
`c.gcd` with a checked signature.

```sh
out/jihoop cc examples/c/hello.c -o out/hello-c
out/hello-c Jihoop
out/jihoop translate-c examples/c/arithmetic.h
out/jihoop run examples/c/main.jhp examples/c/arithmetic.c
```

The two programs print `Hello, Jihoop!` and `42`. To call Jihoop from C
on Linux, put the public function in [quote.jhp](examples/c/quote.jhp)
into a static library. [shop.c](examples/c/shop.c) passes it a record
and a discount callback through [quote.h](examples/c/quote.h).

```sh
out/jihoop build -c -O3 examples/c/quote.jhp -o out/quote.o
out/jihoop ar rcs out/libquote.a out/quote.o
out/jihoop run examples/c/shop.c -Lout -lquote
```

This prints `Tea: 42.00`. The bundled headers, runtime, archiver and
linker work without a system C toolchain. See [Compiling C](docs/c.md)
or [C 컴파일](docs/ko/c.md) for cross-compilation, flags and limitations.

## Projects and packages

From the checkout root after `jbuild build`, run the [local package example](examples/packages/)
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
jihoop doc kernel
jihoop search "universe parameters"
```

`doc` lists the pages in reading order. Use the name in the left column
to print a page. If you only know a term, `search` shows the command to
open each matching page.

Both commands read the [local Markdown files](docs/README.md) from the
first run. See [terminal documentation](docs/compiler.md#terminal-documentation)
to use another copy of the manual.

## The jihoop kernel

The [kernel guide](docs/kernel.md) starts with a pair containing a
value and a proof. Use [tactics](docs/tactics.md) or write a term
directly. The same file can also contain executable functions. The
[cubical guide](docs/cubical.md) covers dependent types, paths,
universe levels and transport between runtime representations.

```sh
out/jihoop check examples/kernel.jhp
out/jihoop check --cubical-stats examples/contracts.jhp
out/jihoop run examples/tactics.jhp
out/jihoop run examples/univalence.jhp -- on
```

A [verified function](examples/verified.jhp) can implement a finite
`def` or state an [inline contract](examples/contracts.jhp) with
`requires` and `ensures`. Reuse the checked equation in a theorem with
`certificate(f)`. See the [kernel guide](docs/kernel.md) for limits
and the parts of the compiler this check trusts.

For `i64` functions, [symbolic verification](docs/symbolic.md) checks
postconditions, signed overflow, loop invariants and termination without
an external solver. Run `out/jihoop check --cubical-stats examples/verified_loops.jhp`
to inspect the arithmetic certificates.

Use [signed integer certificates](examples/signed_certificate.jhp) in a
theorem over all guarded inputs. Inspect a tactic with
`out/jihoop check --goal-at 13:5 examples/proof_search.jhp`.
To replay [verification conditions](docs/separation.md) independently,
save the expected Core and check a certificate against it.

```sh
jbuild build jproof
out/jihoop check --vc-core out/bounds.jvir examples/verified_lower_bound.jhp
out/jihoop check --vc-proof out/bounds.jvc examples/verified_lower_bound.jhp
out/jproof out/bounds.jvc out/bounds.jvir
```

[Array and cell verification](docs/memory.md) covers bounds, snapshots,
and disjoint pointer permissions. Try the [sorting network](examples/verified_sort.jhp),
[binary search](examples/verified_search.jhp) and [framed swap](examples/verified_cells.jhp).

[Inductive memory proofs](docs/heap.md) cover [runtime-sized buffers](examples/verified_buffer.jhp),
[dynamic cells](examples/verified_heap.jhp) and [recursive lists and trees](examples/verified_shapes.jhp).

[Structural proofs](docs/structural.md) cover [recursive predicates](examples/verified_predicate.jhp),
[in-place list reversal](examples/verified_reverse.jhp), [binary search tree updates](examples/verified_bst.jhp)
and [insertion sort](examples/verified_insertion.jhp) on runtime-sized buffers.

The [separation logic guide](docs/separation.md) shows how to write
[inductive proofs](examples/separation.jsl), replay certificates in the
standalone `jproof` checker and use [verified collections](examples/verified_library.jhp).

Use [proof-carrying commands](docs/pcc.md) to check ownership in straight-line
code or replay [scalar branches, loops and recursion](examples/pcc_flow.jhp)
and [array and slice operations](examples/pcc_slice.jhp)
before and after optimization. Validate the resulting ELF or WASI file
offline. Use [full-word induction](examples/pcc_induction.jhp) to compare
source functions with checked Core and executable code.
The kernel also checks [balanced insertion](proof/theorems/balance.jhp)
and a [dispatch compiler model](proof/theorems/dispatch.jhp) by induction.

```sh
jbuild build jproof
out/jihoop prove examples/separation.jsl -o out/example.jpc
out/jproof out/example.jpc examples/separation.jsl
```

## Related projects

[Jihoop Script](https://github.com/jihoop-lang/jihoop-script) has its
own `jihoop-script` command, [manual and playground](https://jihoop-lang.github.io/jihoop-script/).
Use it for `.jhps` files and interactive sessions.

[libmath](https://github.com/jihoop-lang/libmath) contains the mathematical
library, its [proofs and reference](https://jihoop-lang.github.io/libmath/docs/).
In a jihoop project, add it once to keep using `@libmath/` imports.

```sh
jihoop add libmath git https://github.com/jihoop-lang/libmath.git branch main
jihoop fetch
```

Find all the tools at [jihoop-lang](https://jihoop-lang.github.io/).

## Optimized builds

Use `-O3` for any target. On x86-64 Linux,
`out/jihoop build -O3 -march=native examples/tree.jhp -o out/tree` also
allows the compiler to use local vector instructions. The default is
`-O0`. See [optimization](docs/optimization.md) for portability constraints.

The [0.12.0 binary search benchmark](docs/benchmarks.md#binary-search-in-0120)
measures checking, certificate replay and execution. The checked and
unannotated programs produced identical optimized binaries on all three targets.

The [0.7.0 benchmarks](docs/benchmarks.md#comparing-070-with-optimized-c) compare 17 integer workloads
with optimized GCC and measure the effect of libjihoop on
[Linux calls and startup](docs/benchmarks.md#linux-runtime) and
[compiler performance](docs/benchmarks.md#compiler-performance).
Run `jihoop-script bench/run.jhps` and `jihoop-script bench/run.jhps --suite throughput`
to compare a local build. Both suites check every timed result.

## Build and verify

| Command | What it does |
| --- | --- |
| `jbuild build` | Verify the bundled seed and build `out/jihoop` from source. |
| `jbuild test --groups` | List the groups, counts and optional checks. |
| `jbuild test --list programs` | Browse individual program checks with source locations. |
| `jbuild test --show programs/hello-ko` | Read the command, arguments and expected greeting without running it. |
| `jbuild test programs/hello-ko` | Run this one case. Use `jbuild test programs` for the group. |
| `jbuild test interfaces signature-errors private-fields callbacks callback-errors` | Check module contracts, field access and specialization over named functions. |
| `jbuild test native-os native-fields` | Check target names, child processes, nonblocking I/O and native handle access. |
| `jbuild test cc cc-driver cc-errors` | Exercise C programs, mixed builds and diagnostics. |
| `jbuild test cc-headers cc-link cc-archives` | Import headers, export functions and link Linux objects and archives. |
| `jbuild test cc-targets` | Run C on Linux and WASI and compare benchmark answers with a system C compiler. Requires Node, QEMU, `ar` and `cc`. |
| `jbuild test cc-objects` | Link native objects with system `cc` and glibc, then test AArch64 with GNU binutils and QEMU. |
| `jbuild test` | Build and test the compiler and generated programs. Requires Jihoop Script and Git for the pinned TUI test helpers. |
| `jbuild test desktop` | Cross-compile macOS and Windows programs and check target diagnostics. |
| `JIHOOP="$PWD/out/jihoop" jbuild test desktop-tools` | Cross-build both toolchains on Linux and verify the Apple Silicon binaries' signed pages. CI also runs the Windows tools on Windows. |
| `jbuild test cross` | Run both Linux targets and WASI and compare all nine compiler builds. Requires Node and QEMU. |
| `jbuild test abi` | Check layouts, mixed arguments and callbacks with a C compiler and glibc 2.34 or later. |
| `jbuild build bootstrap` | Build three generations and compare stages 2 and 3 byte for byte. |
| `jbuild build verify-seed` | Rebuild both Linux seeds with the previous jihoop release and compare their bytes. |
| `../jihoop-boot/verify .` | Rebuild both Linux seeds independently on x86-64 Linux with a sibling C translator. |

`verify-seed` needs a Git checkout with the pinned source history.
See [Bootstrap and testing](docs/bootstrap.md) for the build steps.

## Scope

This is an experimental compiler. Memory management is explicit, pointers
are unchecked, and the language has no garbage collector or ownership
checker. Templates accept multiple type parameters and named compile-time
callbacks. There is no implicit closure allocation, general type inference
across functions or external object linker. The syntax and ABI may change.

Read the [language guide](docs/language.md), [compiler notes](docs/compiler.md)
or [documentation index](docs/README.md). The code is distributed under
[Apache-2.0](LICENSE).
