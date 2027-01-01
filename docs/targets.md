# Native targets

[한국어](targets.ko.md) · [Windows x64](windows.md) · [Apple Silicon](macos.md) · [Native tools](tool.md)

Run these commands from the checkout root with Jihoop 0.32 in `out/jihoop`.
Each output path must be new. Start by checking the [module example](../examples/modules/main.jhl).

```sh
out/jihoop targets
out/jihoop check examples/modules/main.jhl
out/jihoop prove examples/modules/main.jhl
out/jihoop run examples/modules/main.jhl
```

The compiler follows the entry file's imports. Here `prove` checks two
theorems across three files and `run` prints `south`. Use `-- FILE...`
when supplying the entire source list yourself.

## Call one function

Run the [lamp](../examples/kernel/lamp.jhl) with your own sequence
of button samples. The first command writes two lit samples, then a
dark one (`##.`). The second checks both native architectures for the
Boolean function that decides when the light flips.

```sh
printf 101 | out/jihoop run --entry replay examples/kernel/lamp.jhl
out/jihoop verify --entry light examples/kernel/lamp.jhl
out/jihoop object --entry sample -o out/sample.o examples/kernel/lamp.jhl
```

`--entry NAME` takes an unqualified function name with exactly one
definition across the input files. It works with `build`, `run`, `object`, `header`
and `verify`. It selects what to execute, export or measure. All source
assertions and proofs are still checked. The default for a regular
program is `main`. A board looks for `kernel` first, then `main`.

## Programs and objects

`build` and `object` accept `--target` and default to the
host. `run` always builds for the host. A cross-build writes a file that
you can transfer to the selected system.

| Target | Executable | Object | Machine ID | Runtime |
|---|---|---|---:|---|
| `x86_64-linux` | Static ELF64 | ELF64 | `62` | Linux system calls |
| `aarch64-linux` | Static ELF64 | ELF64 | `183` | Linux system calls |
| `x86_64-windows` | PE32+ console | COFF | `0x8664` | Win32 |
| `aarch64-macos` | Mach-O arm64 PIE | Mach-O | `0x100000c` | dyld and libSystem |

The aliases `x86_64` and `aarch64` always select Linux. `windows` selects
Windows x64 and `macos` selects Apple Silicon. The optional third argument
of `main` identifies the running program's target. A `main(args, machine)` returning
`Process` receives the same identifier.

```sh
out/jihoop build --target x86_64-windows -o out/compass.exe examples/modules/main.jhl
out/jihoop build --target aarch64-macos -o out/compass-mac examples/modules/main.jhl
out/jihoop build --target aarch64-linux -o out/lines-arm examples/stream.jhl
out/jihoop build --target x86_64-linux -o out/echo-x64 examples/tool.jhl
out/jihoop object --target aarch64-linux -o out/ring-arm.o examples/object_pair.jhl
out/jihoop build selfhost --target x86_64-windows -o out/compiler-win.exe
```

- `build` uses `main`. `build selfhost` sorts the files in [compiler](../compiler/)
  by name and builds Jihoop itself as a tool for the chosen target.
- Return `Transition` from [`main`](../examples/stream.jhl) to handle
  one byte at a time with a `U64` state. Return [`Process`](tool.md) to
  request input, file access and other services.
- [`object` and `header`](abi.md) export a C function and its declaration.
  The default symbol is `jihoop_main`. Use `--entry sample` to export `jihoop_sample`. The [ring reader](../examples/object_pair.jhl)
  borrows a byte range and returns a pair of words. Use the selected
  target's C ABI when linking. The compiler rejects heap dependencies.

## Bootable kernels

Choose a board with `build --target`. The same [scheduling policy](../examples/kernel/round_robin.jhl)
can run on either single-core QEMU board.

```sh
out/jihoop targets kernel
out/jihoop build --target x86_64-multiboot -o out/schedule.bin examples/kernel/round_robin.jhl
out/jihoop build --target aarch64-virt -o out/schedule.elf examples/kernel/round_robin.jhl
```

The compiler emits startup code, timer interrupt handling and task
switching. See [boot instructions and limits](../examples/kernel/README.md)
and the [kernel operations](../lib/kernel.jhl) for the entry contract.

## Running programs

- Linux `run` uses an executable anonymous file and `execveat`.
  The kernel must allow executable `memfd` files.
- [Windows](windows.md) converts UTF-8 paths and arguments to UTF-16
  and launches a temporary executable with `CreateProcessW`. Use
  forward slashes in source imports.
- [Apple Silicon](macos.md) requires macOS 11 or later. `run` uses a
  private temporary executable and `posix_spawn`. The compiler emits
  an ad hoc signature for local integrity. System policy still applies.

If local policy blocks launch, use `build -o NEW` on an executable volume.
The [machine-code proofs](../proof/README.md) cover specific operations.
The loaders, operating-system services and signing implementation remain
outside their scope.
