# Jihoop 0.32.0

[한국어](README.ko.md) · [Language](docs/language.md) · [Tactics](docs/tactics.md) · [Examples](examples/) · [Compiler proofs](proof/) · [Boot a kernel](examples/kernel/)

Jihoop is a pure functional language for writing programs and proving
properties of the same code. In 0.32 the Lambda language is Jihoop.
The compiler, type checker, native code generators and editor server are
written in [Jihoop](compiler/). Source files use `.jhl`.

[Try the scheduler](examples/kernel/round_robin.jhl). It chooses a task,
then proves that it never selects a sleeping one. The definition used
in the proof also runs on a timer interrupt.

```jhl
def choose(preferB: Bool, a: Bool, b: Bool): U64 =
    if a && (not(preferB) || not(b)) then 1 else if b then 2 else 0

def legal(job: U64, a: Bool, b: Bool): Bool =
    if job == 1 then a else if job == 2 then b else job == 0 && not(a || b)

theorem selectsReady(t: Bool, a: Bool, b: Bool):
    Path(Bool, legal(choose(t, a, b), a, b), true) by decide
```

## Start here

On x86-64 or Arm64 Linux, build from the bundled native seed. No package
downloads, external assembler or C compiler are needed.

```sh
git clone --branch Lambda --single-branch https://github.com/jihoop-lang/jihoop.git
cd jihoop
./bootstrap/stage1
export PATH="$PWD/out:$PATH"
jihoop --version
jihoop run
jihoop prove examples/kernel/round_robin.jhl
```

The checkout's [default program](examples/closure.jhl) prints `42`.
Start a project in a fresh directory and change the greeting in
`src/greeting.jhl` to see a proof fail at the line that depends on it.

```sh
jihoop init hello
(
    cd hello
    jihoop run -- Ada
    jihoop prove
    jihoop test
    jihoop lock
    jihoop build --locked
)
```

## Build and explore

| Try this | What happens |
| --- | --- |
| `jihoop repl` | Evaluate expressions and check definitions. Use `:help` for commands. |
| `jihoop eval 'twice(plus(20), 2)' examples/closure.jhl` | Reduce a checked expression to `42`. |
| `jihoop prove examples/tactics.jhl` | Check induction, case splits, simplification and proof search. |
| `jihoop run examples/modules/main.jhl` | Load a module graph from a single entry file. |
| `jihoop lsp` | Serve diagnostics, hover, definitions, completion and symbols over stdio. |
| `jihoop test` | Run the [project's](jihoop.project) positive and negative suites. |
| `jihoop build selfhost -o out/second` | Rebuild the compiler with itself. |

## From an expression to a machine

The native backends emit [Linux x64 and Arm64](docs/targets.md),
[Windows x64](docs/windows.md) and [macOS on Apple silicon](docs/macos.md)
executables. `jihoop targets` lists their exact names. Use `-o` with a new
path. Cross-compilation does not execute the target.

```sh
jihoop build --target x86_64-windows -o out/answer.exe examples/closure.jhl
jihoop build --target aarch64-macos -o out/answer-mac examples/closure.jhl
jihoop object -o out/step.o examples/object_pair.jhl
jihoop kernel --target x86_64-multiboot -o out/round.bin examples/kernel/round_robin.jhl
jihoop kernel --target aarch64-virt -o out/round.elf examples/kernel/round_robin.jhl
```

The [QEMU guide](examples/kernel/) boots both images. The guest prints
`Jihoop 0.32` using two tasks. The boards provide timers, preemption,
guarded stacks and shared memory. They are single-core teaching kernels
without user processes or a filesystem. Freestanding code has no host
heap. See [words and memory](lib/), [algebra](lib/math/) and the
[host interface](docs/tool.md).

## What has been proved

[Machine-code proofs](proof/) connect 16 concrete source programs to
x86-64 and AArch64 function bodies for every pair of `U64` inputs.
A separate induction proof covers expression schedules built from those
functions. General compiler correctness, boot code, OS interfaces and the
proof checker itself remain outside that result.

```sh
jihoop prove -- compiler/*.jhl lib/word.jhl proof/*.jhl
```

[Reading .jhp sources](docs/pure.md) · [Port a pure project](docs/port.md) · [0.31 archive](legacy/) · [Apache-2.0](LICENSE)
