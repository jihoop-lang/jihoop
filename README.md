# Jihoop Lambda

[Korean](README.ko.md) · [Language and kernel](lambda/README.md) · [Words and memory](lambda/lib/README.md) · [Compiler source](lambda/compiler/) · [Bootstrap](lambda/seed/)

The `Lambda` branch builds a purely functional systems language. Functions,
types and proofs share a cubical kernel. The compiler is written in Lambda.
It emits static Linux executables for x86-64 and AArch64 directly.
The build works offline without an assembler, linker, C compiler or LLVM.

```sh
./bootstrap/jihoop-"$(uname -m)"-linux build lambda --offline -O3
out/jihoop-lambda check -- lambda/examples/cubical.jhl
out/jihoop-lambda -o out/cubical -- lambda/examples/cubical.jhl
out/cubical
```

The example prints `transport(false) = true`. To reproduce the compiler
with the new language alone, run the following commands.

```sh
env -i PATH='' ./out/jihoop-lambda -o out/next -- lambda/compiler/*.jhl
cmp out/jihoop-lambda out/next
```

A successful comparison prints nothing. The compiler takes files after
`--` or reads stdin. It writes to stdout or creates a new file with `-o`.
Choose fresh output paths for each run. Diagnostics go to stderr. See
[the native tests](tests/lambda.jhp) for negative proofs, termination,
closures, byte ownership and a modified compiler that rebuilds itself.

The [constructive algebra library](lambda/lib/math/README.md) adapts
parts of `libmath` from basic path laws through the field F₂. The
`jhl` driver follows imports starting at a single entry file.

```sh
./bootstrap/jihoop-"$(uname -m)"-linux build jhl --offline -O3
out/jhl check lambda/lib/math/mod.jhl
printf 1 | out/jhl run lambda/examples/field.jhl
```

For a complete native library, use the [`lambda` branch of libmath](https://github.com/jihoop-lang/libmath/tree/lambda).
It already contains the editable `.jhl` sources and [instructions for other projects](https://github.com/jihoop-lang/libmath/blob/lambda/LAMBDA.md).

```sh
git clone --branch lambda --single-branch https://github.com/jihoop-lang/libmath.git ../libmath-lambda
out/jhl check ../libmath-lambda/mod.jhl
out/jhl run ../libmath-lambda/examples/vote.jhl -- 1011 1110 0010
```

See [using original libmath sources](lambda/pure.md) to import pure
`.jhp` files directly. With a sibling checkout of libmath, run the
original switches example from this directory.

```sh
out/jhl run --package libmath ../libmath ../libmath/examples/switches.jhp
```

Use [`jhl port`](lambda/port.md) to generate editable Lambda modules in a
new directory. The converted example imports only relative `.jhl` paths.
The [parity program](lambda/examples/parity.jhl) uses its field operations.

```sh
out/jhl port --package libmath ../libmath -o out/switches ../libmath/examples/switches.jhp
out/jhl run out/switches/libmath/examples/switches.jhl
printf 1011 | out/jhl run --package math out/switches/libmath lambda/examples/parity.jhl
```

[Convert all 1,646 pure modules](lambda/port.md#convert-all-of-libmath)
from libmath v0.2.2. Add `--with-tests` to include 321 proof files that
use the library. The [majority vote example](lambda/examples/vote.jhl)
uses the converted F₂ operations and the [ring tactic](lambda/ring.md).
It takes the bit shared by at least two inputs in each position and prints `1010`.

```sh
jh=./bootstrap/jihoop-"$(uname -m)"-linux
"$jh" run --offline scripts/lambda-libmath.jhp -- ../libmath --port-all out/math --with-tests
out/jhl run --package math out/math/libmath lambda/examples/vote.jhl -- 1011 1110 0010
```

## A program and a proof

```jhl
def change(b: Bytes, i: U64): Bytes =
    store(b, i, 88)

theorem preservesLength(b: Bytes, i: U64):
    Path(U64, len(change(b, i)), len(b)) = refl

def main(b: Bytes): Bytes = cat(change(b, 0), b)
```

Input `abc` produces `Xbcabc`. The original memory image remains
available after the update. The compiler can use a machine store when
it proves the old buffer private. The theorem checks the length rule
for every byte string and index.

| Try | What it demonstrates |
| --- | --- |
| [Collections](lambda/lib/data/README.md) | Persistent sequences, queues and tables with checked laws |
| [UTF-8](lambda/lib/text/README.md) | Decode, validate, slice and reverse Unicode text |
| [Indexed families](lambda/indexed.md) | Reading only from a filled slot |
| [File modules](lambda/modules.md) | Private helpers, selective imports and public re-exports |
| [Dependent arguments](lambda/implicit.md) | Inferring types and both endpoints of paths |
| [Universe polymorphism](lambda/examples/levels.jhl) | One identity function for values and types |
| [Port exchange](lambda/examples/ports.jhl) | Length-indexed memory, checked addresses and [read-after-write laws](lambda/lib/bounded_laws.jhl) |
| [Word arithmetic](lambda/lib/bits_laws.jhl) | Exact carry and borrow equations for every finite width |
| [Univalence](lambda/lib/univalence.jhl) | A proof at every universe level using contractible fibers |
| [Stack compiler](lambda/examples/verified_stack.jhl) | Correct translation for any expression, continuation and stack |
| [Ring reader](lambda/examples/object_pair.jhl) | A freestanding function returning the next cursor and a byte in two registers |

See [the guide](lambda/README.md) for the language, the trust boundary
and the limits of this experimental kernel. The new compiler targets
Linux x86-64 and AArch64 and emits freestanding ELF objects.

## Bootstrap reference

The rest of this page documents the 0.31 toolchain retained to build the
first generation. Use `.jhl` and `out/jihoop-lambda` for Lambda.

<details>
<summary>Jihoop 0.31.0 bootstrap reference</summary>

[Korean](README.ko.md) · [First program and proof](docs/start.md) · [Manual](docs/README.md) · [Release notes](docs/releases.md) · [Contributing](https://github.com/jihoop-lang/.github/blob/main/CONTRIBUTING.md)

Write a short program, then prove a rule about it in the same file.
Jihoop compiles to native code on Linux, macOS, Windows and [Jihoox](docs/targets.md#x86-64-jihoox), to
[x86-64 UEFI applications](docs/targets.md#x86-64-uefi) and to WebAssembly for WASI.

By default the compiler proves array and slice bounds, non-null
constructors and safe integer division before your program runs.
[See a working example](docs/safety.md#require-bounds-at-compile-time)
and how to handle an input outside the valid range.

Choose where to [require proofs](docs/safety.md) with a function contract,
a `verified module`, a compiler flag or a [project declaration](docs/project.md).
After building the compiler, try
`out/jihoop check --verified --explain examples/manual_memory.jhp`.

[From a callback to a reusable proof](docs/verified-workflows.md) starts with
`xs |> count(fn x => x > limit)` and shows how to keep a caller's index
valid when replacing a scan with binary search.

Jihoop runs [scripts](docs/script.md), [builds and CI](docs/tasks.md),
[tests](docs/testing.md) and [package management](docs/tools.md) with one
compiler. [Install Jihoop](https://jihoop-lang.github.io/jihoop/#install)
or build it from this checkout. Try `jihoop init hello` followed by
`jihoop -C hello ci --offline`.

## Start a checked project

In a `.jihoop` file, the result type tells you which effects a call can
request. Remove `IO` and the compiler points to `println`.

```jihoop
def main() : Unit ! IO { println(6 * 7) }
```

From a checkout on x86-64 Linux, run the included compiler directly.
On AArch64 Linux, use `./bootstrap/jihoop-aarch64-linux` on the first line.

```sh
./bootstrap/jihoop-x86_64-linux build selfhost --offline -O3
out/jihoop init --checked hello
out/jihoop -C hello ci --offline
out/jihoop examples/checked/counter.jihoop Jihoop
```

The [self-hosting build](docs/bootstrap.md) needs no other tools, packages
or network. It builds three generations, compares the last two and replays
a proof with the new checker. You can skip this step with an installed Jihoop.

The new project includes a proof of its greeting. The counter prints
`42` and `Jihoop`. Use `.jhp` for systems programming, or put `checked`
on its own line at the start of a `.jhp` file to check effects there too.

[Effects and proofs](docs/checked.md) · [Buffers and finite loops](docs/buffers.md) ·
[Checked jobs on Jihoox](docs/checked-jobs.md) · [Project builds](docs/ecosystem.md)

## Start here

[Start in your browser](https://jihoop-lang.github.io/jihoop/#learn) · [Six challenges](https://jihoop-lang.github.io/jihoop/#challenges)

On x86-64 or AArch64 Linux, run these commands from the checkout.
The first builds the compiler offline. The second starts six interactive
lessons. Use `:hint` for a clue and `:quit` to leave.
Try `out/jihoop learn challenge` for six more, including fixing a
price from a counterexample and proving an array reversal.

```sh
./bootstrap/stage1
out/jihoop learn --en
```

For a single calculation, try `out/jihoop eval '6 * 7'`. You should see
`42`. To experiment with functions and proofs, [open the prompt](docs/compiler.md#interactive-prompt)
with `out/jihoop repl --en`.

### Make an array of squares

Run `out/jihoop run examples/learn/first.jhp`. The first line defines
`square`. The second calls it for each number in the range.

```jihoop
fn square(n) = n * n
println([for n in 1..4 => square(n)])
```

The range starts at 1 and stops before 4. You'll see `[1, 4, 9]`.
Change `4` to `6`. What are the last two values?

### Check a promise

A switch should return to its original position after two flips.
Run `out/jihoop run examples/learn/switch.jhp`.

```jihoop
def flip(on) = !on

theorem twice(on) -> flip(flip(on)) == on by decide

let light = true
println(light, flip(light), flip(flip(light)))
```

You get `true false true`. The program tries one starting position.
The theorem covers both. Jihoop learns from `!on` that `on` is a boolean.
Change `flip(flip(on))` in the theorem to `flip(on)` and try again.
The checker shows a starting position that breaks the rule. Restore the
second flip and replace `decide` with `?` to see the goal.

- [Try a traffic light](docs/start.md) with three possible colors.
- [Use arrays and pipelines](docs/language.md) or [check array reversal](examples/learn/reverse.jhp).
- [Check an index with `Fin` and `Vec`](docs/safety.md#check-an-index-at-the-call-site)
  or [return a value with a proof](examples/dependent_results.jhp) using `Sigma`.
- [Require bounds at compile time](docs/safety.md#require-bounds-at-compile-time)
  with `out/jihoop emit-core --static-safety examples/static_bounds.jhp`.
- [Explore the cubical kernel](#the-jihoop-kernel), including computational
  univalence and proofs you can replay with `jproof`.
- [Set up your editor](docs/compiler.md#language-server) to see types, jump
  to a declaration or inspect an unfinished goal as you write.

## How it runs

The [compiler](compiler/main.jhp) is written in Jihoop. Its
[tinyasm port](compiler/tinyasm/) emits ELF for Linux x86-64 and AArch64,
[JX64 for Jihoox](docs/targets.md#x86-64-jihoox), Mach-O for Apple Silicon
and PE32+ for Windows x64 and UEFI.
The [Wasm backend](compiler/wasm/) writes WASI Preview 1 modules.
The Linux and Jihoox compilers and ordinary programs run without a C toolchain,
libc or LLVM. macOS and Windows programs use the system loader.

On Linux and Jihoox, [libjihoop](lib/README.md) supplies a small `_start` that calls
`main` and exits with its result. The syscall interface uses native
[`asm` blocks](docs/language.md#inline-assembly). On Linux, try the
[custom entry point](examples/native/start.jhp) with
`out/jihoop run examples/native/start.jhp -- answer` to print `answer = 42`.
On Jihoox, `fn main(args: []str)` receives the arguments after the program
name. A [custom Jihoox entry](docs/targets.md#x86-64-jihoox) can read the
full `Launch` record.

## Get the compiler

These downloads track `main`. For a specific revision, use
[the local build](#start-here).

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
limits and cross-compilation. After `./bootstrap/stage1` on Linux,
`out/jihoop build --target macos -O3` and `out/jihoop build --target windows -O3`
produce the compiler and checker under
`out/native/<target>/bin/`. Copy the repository's `lib/` and `docs/`
next to that `bin/` directory when moving the tools.

### Manual installation and WASI

Get an archive and `SHA256SUMS` from
[Manual downloads](https://jihoop-lang.github.io/jihoop/#install).
Save them in an empty directory and run
`sha256sum --ignore-missing -c SHA256SUMS` before extracting the archive.
Keep `bin/`, `lib/` and `docs/` together. Each compiler in this tree
can cross-compile for every [target](docs/targets.md).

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

From the repository root on Linux, build the compiler with the bundled
seed. You can then run [scripts, build targets and CI jobs](docs/tasks.md)
with the same executable.

```sh
./bootstrap/stage1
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
Build a user program for Jihoox with
`out/jihoop build --target jihoox examples/hello.jhp -o out/hello.jihoox`.
Jihoop 0.31.0 produces JX64 executables. The `v0.28.0` source tag produces
ELF for Jihoox. Build the matching compiler with `./bootstrap/stage1`
and use the library from the same checkout.
At the Jihoox prompt, try `kernel.inspect("/bin/jihoop").format` to
check the executable format. See how to [inspect programs and run
workspace jobs](docs/targets.md#inspect-programs-and-run-workspace-jobs).
To try WebAssembly, run

```sh
out/jihoop build --target wasm32 examples/tree.jhp -o out/tree.wasm
node scripts/wasi.cjs out/tree.wasm
```

See [targets and cross-compilation](docs/targets.md) to run the compiler
itself under WASI. To boot the [UEFI example](examples/native/uefi.jhp)
in [QEMU with OVMF](docs/targets.md#x86-64-uefi), build its EFI application.

```sh
mkdir -p out/uefi/esp/EFI/BOOT
out/jihoop build --target x86_64-uefi -O3 examples/native/uefi.jhp -o out/uefi/esp/EFI/BOOT/BOOTX64.EFI
```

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
for cross-compilation, flags and limitations.

## Projects and packages

After `./bootstrap/stage1`, run the [local package example](examples/packages/)
or start an application. These commands use the compiler and its bundled
standard library.

```sh
out/jihoop -C examples/packages run --offline
out/jihoop -C examples/packages build info
export PATH="$PWD/out:$PATH"
jihoop init hello
cd hello
jihoop run
jihoop test --list
jihoop ci --offline
```

The example prints `42` and its `info` target reads the name and version
from [project.jhp](examples/packages/project.jhp). The new application
prints `Hello, jihoop!`. Its [CI job](docs/tasks.md) checks the entry,
runs the [test](docs/testing.md) at two optimization levels and calls
`build.jhp` to produce `out/hello`. Run `jihoop build --project` for
a direct build. Use `jihoop src/main.jhp` to run the file as a script.

Declare local directories with `path` and Git repositories with `git`
in [project.jhp](docs/project.md).
To call `io.println` use `import "@std/io.jhp" as io`. For the dependency
`math` use `import "@math/double.jhp" as arithmetic` and call
`arithmetic.double(21)`. The [module example](examples/modules/) uses
two libraries that each export a function named `bytes`.

The first build fetches missing Git dependencies and pins their commits in
`jihoop.lock`. Commit the lock with the manifest. Use `jihoop fetch` to
prepare the cache and `jihoop run --offline` to use it without Git.
Run `jihoop doc packages` for the full walkthrough. To install a command
from a local tree or Git URL, see [jihoop install](docs/tools.md).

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
out/jihoop build jproof --offline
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
out/jihoop build jproof --offline
out/jihoop prove examples/separation.jsl -o out/example.jpc
out/jproof out/example.jpc examples/separation.jsl
```

### Replay a proof independently

Read about [cubical replay with jproof](docs/kernel.md#independent-cubical-replay).
Try the [stable sort example](https://jihoop-lang.github.io/jihoop/?example=verified_agreement#playground)
to see why sorting and searching in one call finds the same occurrences
as two separate calls. From this checkout, run the example and check
its four theorems against a separate list of goals.

```sh
out/jihoop build jproof --offline
out/jihoop run examples/verified_agreement.jhp
out/jihoop check --cubical-proof out/sort.jcube examples/verified_agreement.jhp
out/jihoop check --cubical-goals out/sort.jgoals examples/verified_agreement.jhp
out/jproof out/sort.jcube out/sort.jgoals
```

## Related projects

Run [scripts](docs/script.md) with `jihoop file.jhp`, inspect a project
with `jihoop build --list` and `jihoop test --groups`, or use
[`jihoop tool search`](docs/tools.md) to find a command such as `jihoop install jsh`. To
try expressions interactively, run `jihoop repl`.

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

The default build of `examples/hello.jhp` is 818 bytes on Linux x86-64
and 828 bytes on Linux AArch64. [Compare whole files](docs/optimization.md#code-size)
for the greeting, proof checker and compiler on five hosted targets.

The [check time benchmark](docs/benchmarks.md#check-time-in-the-development-compiler)
compares compiler versions on Jihoop, Jem and generated programs of
increasing size. Use `--source FILE` to measure your own project.

The [0.12.0 binary search benchmark](docs/benchmarks.md#binary-search-in-0120)
measures checking, certificate replay and execution. The checked and
unannotated programs produced identical optimized binaries on all three targets.

The [0.7.0 benchmarks](docs/benchmarks.md#comparing-070-with-optimized-c) compare 17 integer workloads
with optimized GCC and measure the effect of libjihoop on
[Linux calls and startup](docs/benchmarks.md#linux-runtime) and
[compiler performance](docs/benchmarks.md#compiler-performance).
Run `out/jihoop bench/run.jhp` and `out/jihoop bench/run.jhp -- --suite throughput`
to compare a local build. Both suites check every timed result.

## Build and verify

| Command | What it does |
| --- | --- |
| `./bootstrap/jihoop-x86_64-linux build selfhost --offline -O3` | Build the compiler and checker from a checkout on x86-64 Linux, even with an empty `PATH`. |
| `./bootstrap/stage1` | Verify the bundled seed and build `out/jihoop` from source. |
| `out/jihoop -C testing/terminal fetch` | Fetch the locked terminal test helpers once with Git. |
| `out/jihoop ci --offline` | Check the compiler and checker, run native tests at both optimization levels and exercise the package example. |
| `out/jihoop test --show tasks/starter` | Inspect the native project test before running it. |
| `out/jihoop ci playground` | Build the manuals and preview, run the browser worker and test both WASI tools. Requires Git and Node.js. |
| `out/jihoop test --groups` | List the groups, counts and optional checks. |
| `out/jihoop test --list programs` | Browse individual program checks with source locations. |
| `out/jihoop test --show programs/hello` | Show the greeting test without running it. |
| `out/jihoop test programs/hello` | Run this one case. Use `out/jihoop test programs` for the group. |
| `out/jihoop test interfaces signature-errors private-fields callbacks callback-errors` | Check module contracts, field access and specialization over named functions. |
| `out/jihoop test native-os native-fields` | Check target names, child processes, nonblocking I/O and native handle access. |
| `out/jihoop test cc cc-driver cc-errors` | Exercise C programs, mixed builds and diagnostics. |
| `out/jihoop test cc-headers cc-link cc-archives` | Import headers, export functions and link Linux objects and archives. |
| `out/jihoop test cc-targets` | Run C on Linux and WASI and compare benchmark answers with a system C compiler. Requires Node, QEMU, `ar` and `cc`. |
| `out/jihoop test cc-objects` | Link native objects with system `cc` and glibc, then test AArch64 with GNU binutils and QEMU. |
| `out/jihoop test` | Test the compiler and generated programs. Fetch the session helpers once with `out/jihoop -C testing/terminal fetch`. |
| `out/jihoop test desktop` | Cross-compile macOS and Windows programs and check target diagnostics. |
| `out/jihoop test jihoox` | Cross-build the compiler, user programs and static C objects for Jihoox. |
| `out/jihoop test uefi images/uefi` | Check the firmware entry, clock, console, target selection and PE32+ image. |
| `out/jihoop test uefi_boot/handoff` | Boot with QEMU and OVMF, exit boot services and power off the VM. |
| `out/jihoop ci desktop --offline -O3` | Cross-build both toolchains on Linux and verify the Apple Silicon binaries' signed pages. CI also runs the Windows tools on Windows. |
| `out/jihoop test cross` | Run both Linux targets and WASI and compare all nine compiler builds. Requires Node and QEMU. |
| `out/jihoop test abi` | Check layouts, mixed arguments and callbacks with a C compiler and glibc 2.34 or later. |
| `./bootstrap/compare` | Build three generations and compare stages 2 and 3 byte for byte. |
| `./bootstrap/verify` | Rebuild both Linux seeds with the previous jihoop release and compare their bytes. |
| `../jihoop-boot/verify .` | Rebuild both Linux seeds independently on x86-64 Linux with a sibling C translator. |

`./bootstrap/verify` needs a Git checkout with the pinned source history.
See [Bootstrap and testing](docs/bootstrap.md) for the build steps.

## Scope

This is an experimental compiler. You manage memory explicitly. The compiler
checks call preconditions and tracks known allocation bounds and lifetimes
before optimization. Raw pointer arithmetic and foreign calls can hide
aliases. See [what the checks cover](docs/safety.md#know-what-was-proved).

Templates accept multiple type parameters and compile-time callbacks.
Functions can infer parameter and result types at each call. Direct
callbacks can [read captured locals](docs/language.md#pass-a-calculation-to-another-function).
Use [`fn[N]` closures](docs/language.md#return-a-closure) to store a copy
of local values alongside a function chosen at runtime. A
[`fn[&N]` parameter](docs/language.md#borrow-a-local-for-one-call) can
observe changes to a caller's variables during a call. Jihoop can link
[Linux objects and archives](docs/c.md) with its built-in linker.
The syntax and ABI may change.

Read the [language guide](docs/language.md), [compiler notes](docs/compiler.md)
or [documentation index](docs/README.md). The code is distributed under
[Apache-2.0](LICENSE).

</details>
