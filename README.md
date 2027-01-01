# Jihoop 0.32.0

[한국어](README.ko.md) · [Download](https://github.com/jihoop-lang/jihoop/releases/tag/v0.32.0) · [Guides](docs/README.md) · [Proof tactics](docs/tactics.md) · [Kernel tutorial](examples/kernel/README.md)

Jihoop is a pure functional language. Write a function, prove how it
behaves, then run it on your computer or boot it in a kernel. Starting
with 0.32, **Jihoop Lambda is Jihoop**. Source files use `.jhl`. The
[compiler](compiler/), proof checker, native code generators and language
server are themselves written in Jihoop.

A button toggles a lamp. What if you hold the button for a second?
The [controller](examples/kernel/lamp.jhl) checks that holding it
leaves the lamp alone, whether it started on or off.

```jhl
def light(lit: Bool, held: Bool, pressed: Bool): Bool =
    if pressed && not(held) then not(lit) else lit

theorem hold(lit: Bool): Path(Bool, light(lit, true, true), lit) by decide
```

Try replacing `pressed && not(held)` with `pressed`. The checker shows
a counterexample before the program runs.

## Install

| Host | Compiler, library, examples and sources |
| --- | --- |
| Linux x86-64 | [jihoop-0.32.0-x86_64-linux.tar.gz](https://github.com/jihoop-lang/jihoop/releases/download/v0.32.0/jihoop-0.32.0-x86_64-linux.tar.gz) |
| Linux ARM64 | [jihoop-0.32.0-aarch64-linux.tar.gz](https://github.com/jihoop-lang/jihoop/releases/download/v0.32.0/jihoop-0.32.0-aarch64-linux.tar.gz) |
| [Windows x64](docs/windows.md) | [jihoop-0.32.0-x86_64-windows.zip](https://github.com/jihoop-lang/jihoop/releases/download/v0.32.0/jihoop-0.32.0-x86_64-windows.zip) |
| [macOS · Apple Silicon](docs/macos.md) | [jihoop-0.32.0-aarch64-macos.tar.gz](https://github.com/jihoop-lang/jihoop/releases/download/v0.32.0/jihoop-0.32.0-aarch64-macos.tar.gz) |

Compare the file with [SHA256SUMS](https://github.com/jihoop-lang/jihoop/releases/download/v0.32.0/SHA256SUMS).
Unpack it, keep `bin` beside `lib` and open the extracted directory.
Add `bin` to the current shell's search path.

| Shell | Run once in that terminal |
| --- | --- |
| Linux or macOS | `export PATH="$PWD/bin:$PATH"` |
| Windows PowerShell | `$env:Path = "$PWD\bin;$env:Path"` |

Run `jihoop --version` to see `jihoop 0.32.0`. Running `jihoop run`
in the package directory prints `42`. Windows binaries have no publisher
signature. The macOS build has an ad hoc signature and is not notarized.

To build locally, use the [source archive](https://github.com/jihoop-lang/jihoop/releases/download/v0.32.0/jihoop-0.32.0-source.tar.gz)
or check out [v0.32.0](https://github.com/jihoop-lang/jihoop/tree/v0.32.0).
Follow [the bootstrap guide](docs/bootstrap.md) and put `out` on the
search path. All four hosts build offline.

## Run the lamp

```sh
jihoop run examples/kernel/lamp.jhl
jihoop eval 'replay("101")' examples/kernel/lamp.jhl
jihoop prove examples/kernel/lamp.jhl
jihoop verify --entry sample examples/kernel/lamp.jhl
```

The first command prints `..#####...##`. The second evaluates two presses
with a release between them and shows `"##.\n"`. The third checks nine
theorems including the imports. The fourth checks a [resource limit](docs/stack.md)
on the very function that both kernels call.

```text
sample  x86_64  heap == 0  stack <= 88
sample  aarch64  heap == 0  stack <= 112
```

Build both images or export the function for a [C or C++ caller](docs/abi.md).
Give `-o` a fresh path. The [QEMU guide](examples/kernel/README.md)
boots both images and shows how to write a preemptive scheduler.

```sh
jihoop build --target x86_64-multiboot -o out/lamp.bin examples/kernel/lamp.jhl
jihoop build --target aarch64-virt -o out/lamp.elf examples/kernel/lamp.jhl
jihoop object --entry sample -o out/sample.o examples/kernel/lamp.jhl
jihoop header --entry sample -o out/sample.h examples/kernel/lamp.jhl
```

The boards are single-core teaching systems with timers and separate
task stacks. Tasks share an address space. There is no filesystem or
user process isolation.

## Write a program

[The greeting](examples/hello.jhl) reads a name and prints a line.
Run `jihoop run examples/hello.jhl` and type `Ada`. Change the greeting
without updating the theorem to see the actual and expected text.

```jhl
import "@std/console.jhl" as Console

def greeting(name: Bytes): Bytes =
    "Hello, " ++ (if len(name) == 0 then "Jihoop" else name) ++ "!"

theorem helloAda(): Path(Bytes, greeting("Ada"), "Hello, Ada!") = refl

def main() = do
    let name ← Console.readLine()
    Console.println(greeting(name))
```

The type of `main` tells Jihoop how to start the program. `do` passes
the rest of the block as a callback. `greeting` can be evaluated and
proved without a terminal. [Values](docs/memory.md) are immutable and
remain available for as long as you can refer to them, including inside
a callback. All four hosts reclaim storage automatically. Collection can
pause execution and retain whole blocks. A freestanding function must
work without a heap. The compiler checks this before emitting an object
or a boot image.

## Make a project

```sh
jihoop init hello
cd hello
jihoop run -- Ada
jihoop prove
jihoop test
jihoop lock
jihoop build --locked
```

This prints `Hello, Ada!`, checks the project, records its source
dependencies and builds `hello` (`hello.exe` on Windows). Edit
`src/greeting.jhl` and try `jihoop prove` again. Open `jihoop repl`
for interactive work, or use `jihoop lsp` with a language client.

## What the compiler proofs cover

The [compiler proofs](proof/README.md) check the generated object code for
`light` and 16 scalar programs on all four targets. For every input, the
instruction models give the same result as the source. A separate induction
proof covers translation of bounded expression trees to intermediate code.
The models, checker and runtime still require trust. General compiler
correctness remains open. See the [guide index](docs/README.md) for
examples and ways to reproduce the checks.

0.32 breaks compatibility with [0.31](https://github.com/jihoop-lang/jihoop/releases/tag/v0.31.0).
Use [`jihoop port`](docs/port.md) for the supported pure `.jhp` subset.
The old `jproof`, WASI backend and tooling stay with 0.31.

[Release notes](docs/releases/0.32.0.md) · [Apache-2.0](LICENSE)
