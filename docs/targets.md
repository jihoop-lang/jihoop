# Targets and cross-compilation

Each jihoop compiler accepts `--target x86_64`, `--target aarch64`
and `--target wasm32` with `build`, `check` or `emit-core`. The default
is the compiler's own architecture. `run` executes a native Linux program
in place. Use `build` for a different target or a WASI module.

| Target | File | Pointer size and alignment | Platform interface |
| --- | --- | --- | --- |
| `x86_64` | ELF64 | 8 | Linux x86-64 syscalls |
| `aarch64` | ELF64 | 8 | Linux AArch64 syscalls |
| `wasm32` | WebAssembly command module | 4 | WASI Preview 1 and bulk memory |

## Build once for each platform

```sh
./dev
out/jihoop build --target x86_64 examples/hello.jhp -o out/hello.x86
out/jihoop build --target aarch64 examples/hello.jhp -o out/hello.arm
out/jihoop build --target wasm32 examples/hello.jhp -o out/hello.wasm
```

On x86-64 Linux with QEMU user-mode emulation and Node.js installed, run

```sh
out/hello.x86 world
qemu-aarch64 out/hello.arm world
node scripts/wasi.cjs out/hello.wasm world
```

All three print `Hello, world`. Building these artifacts requires only
jihoop. The emulators and runtime are for executing non-native binaries.
On AArch64 Linux, execute `out/hello.arm` directly.

## Native code

The Linux backends emit a static ELF executable by default.
AArch64 targets base ARMv8-A, uses a 64 KiB segment alignment and passes
the first eight words in X0 through X7. Additional words go on the stack.
Results occupy X0 and X1 or use a caller-provided destination in X8 for
larger values. See [arm.jhp](../compiler/arm.jhp) and the
[AArch64 encoder](../compiler/tinyasm/aarch64.jhp). Both Linux backends
align the stack to 16 bytes at calls. These are internal conventions.
At `-O3`, [AArch64 register allocation](optimization.md#aarch64-code-generation)
keeps short-lived values in X13 through X16 and longer-lived values in
preserved registers or the frame.

## Calling C on Linux

On x86-64 and AArch64 with glibc 2.34 or newer, run
`jihoop run examples/native/ffi.jhp` in the checkout. The example looks up
`strlen` and prints `6 bytes`.

```jihoop
import std.ffi

fn main() -> i64 {
    let lib = ffi.open("libc.so.6")
    if lib == null { return 1 }
    let length = ffi.symbol(lib, "strlen")
    if length == null { ffi.close(lib); return 2 }
    let n = c_call(length, "Jihoop")
    if !ffi.close(lib) { return 3 }
    if n == 6 { return 0 }
    return 4
}
```

`ffi.open` loads immediately. Check for null before calling through a
symbol. `ffi.error()` consumes the loader's last diagnostic, which can be
null. Copy it before another loader operation. Keep the handle open until
all calls and uses of library data have finished.

`c_call(address, ...)` is unsafe. Supply a valid `*u8` function address and
match the C prototype yourself. Pass up to eight integer or pointer arguments.
The result is the raw integer return register as `i64`. Cast pointers,
use `ffi.signed32` for C int, mask narrower unsigned results and discard
the result of a void call. Floating-point arguments and results, aggregates
by value and callbacks into jihoop are unsupported. The loader uses the
system ELF interpreter. The normal jihoop entry point and raw Linux exit
remain in use. Flush buffered C streams explicitly and keep calls on the
main thread because raw jihoop threads lack libc thread initialization.
WASI and compile-time evaluation reject C calls.

Pass a record by pointer. Fields have natural alignment and the record
includes trailing padding. Use `u16` and `u32` for two- and four-byte fields.
Cast from `i64` to retain the low bits and back to zero-extend for arithmetic.
For `struct Header { tag: u8, count: u32, data: *u8 }` on Linux,
`offset_of(Header, count)` is 4, `offset_of(Header, data)` is 8,
`align_of(Header)` is 8 and `size_of(Header)` is 16. Check these against
the C header. Packed fields and bit fields require manual handling.

## Linux process entry

The ELF entry address points to `_start`. By default the compiler links
[libjihoop's startup code](../lib/libjihoop/crt.jhp) from source. It
passes the arguments requested by `main` and exits with its `i64` result
or zero for a function without a result. A compiler-only installation
includes this small runtime. Neither libc nor a separate linker is required.

Defining `fn _start()` or `fn _start(stack: *i64)` selects your own entry.
You can omit `main` or call it like any other function. The stack argument
points at the original Linux stack, before the compiler reserves local
storage. Read `argc` from `stack[0]` and obtain `argv` with
`(stack + 1) as **u8`. After the program name and arguments comes
`argv[argc] == null`, followed by the environment pointers.

```text
import "@std/io.jhp" { exit, println }

fn _start(stack: *i64) {
    let argv = (stack + 1) as **u8
    if stack[0] > 1 { println(argv[1]) }
    exit(0)
}
```

Only the kernel can enter `_start`. It has no return address or result.
Use `exit(status)` to terminate. Returning or reaching the end traps.
The [native example](../examples/native/start.jhp) also uses
[inline assembly](language.md#inline-assembly). Running
`out/jihoop run examples/native/start.jhp -- answer` prints `answer = 42`.
On wasm32, define `main` and let the WASI backend supply the exported `_start`.

## Threads and terminals on Linux

On x86-64 and AArch64, save this program as `worker.jhp` and run
`jihoop run worker.jhp`. It prints `42`. The native modules in this
section are separate from the portable prelude and unavailable on WASI.

```text
import "@std/thread.jhp" as thread
import "@std/io.jhp" { print_int, println }

fn double(n: *i64) { *n = *n * 2 }

fn main() -> i64 {
    var worker = zeroed(thread.Thread)
    var value = 21
    if thread.spawn(&worker, &value, double) < 0 { return 1 }
    if thread.join(&worker) < 0 { return 2 }
    print_int(value)
    println("")
    0
}
```

[thread.spawn](../lib/std/thread.jhp) starts a Linux thread with a
guarded stack and returns its positive thread ID or a negative errno.
A concrete function receives one typed pointer. Keep the argument alive
until `join` succeeds. Give each worker its own mutable data and arena.
For a shared flag use [load_acquire and store_release](../lib/std/atomic.jhp)
on the same aligned `i64` as in the [handoff test](../tests/threads.jhp).

One owner keeps the handle. Do not copy an active handle or join it
concurrently. `finished` polls without reclaiming the stack. `join` waits
for the kernel to clear the thread ID, releases the mapping and returns
zero or a negative errno. A worker returns to end its thread. Returning
from `main` or calling `exit` ends the whole process.

[terminal.raw](../lib/std/terminal.jhp) takes a file descriptor and a
pointer to a zeroed `RawMode`. After success, call `restore` with that
pointer on every exit path before closing the descriptor. Both return
zero or a negative errno. Raw mode disables echo, line buffering and
signal keys. `wait_input(fd, ms)` returns positive when ready, zero on
timeout or a negative errno. Use `size(fd, &dimensions)` to fill the
`rows` and `cols` of a `Size`.

## Files and directories

`libjihoop.platform.os_file_info(path, follow)` returns a
[FileInfo](../lib/libjihoop/file.jhp). Check `status` first. Zero means
success and a negative value indicates an error. Pass `false` to inspect a
final symbolic link. Compare `kind` with `OS_REGULAR`, `OS_DIRECTORY` or
`OS_SYMLINK`. A WASI host can report a zero inode. WASI only exposes file
type bits in `mode` and reports `uid` as -1.

Linux also provides `os_fd_info(fd)`, `os_millis()` for monotonic time and
`os_pipe(&pair)` for a close-on-exec pipe. Start with `var pair = zeroed(Pipe)`.
A return value of zero sets `pair.open` and supplies `pair.read_fd` and
`pair.write_fd`. A negative return value gives the error. Close each end
separately or use `os_close_pipe(&pair)` while you still own both.

`os_wait_fd(fd, POLLIN, ms)` waits for input or EOF. Use `POLLOUT` for
output. It returns 1 for readiness, 0 for a timeout and a negative error
for a bad descriptor or a failed call. Negative timeouts wait indefinitely.
For several descriptors build adjacent `PollFd` entries with
`poll_fd(fd, events)` and pass the first address and count to
`os_poll_fds(first, count, ms)`. A descriptor outside the nonnegative
signed 32-bit range disables that entry. The result counts ready entries
or reports a negative error. After success, `poll_events(entry)` includes
the returned mask, which may contain `POLLERR`, `POLLHUP` or `POLLNVAL`.

On Linux, [std.directory](../lib/std/directory.jhp) reads one name at a
time. Call `open_dir(a, path)`, then `next_file(dir)` until it returns
`null`. The name is borrowed until the next call. Copy it before storing
it. The iterator skips `.` and `..`, includes other hidden files and
preserves filesystem order. Call `close_dir(dir)` even on early exit.
Its result is zero or the first negative error from opening, reading or
closing. See [the directory test](../tests/directory.jhp).

## WebAssembly

[The module writer](../compiler/wasm/module.jhp) emits `memory` and
`_start` exports. Only required WASI functions are imported. The
[function emitter](../compiler/wasm/function.jhp) uses structured blocks
for forward branches and loops for back edges. Calls use two i32 pointers
to argument and result words in linear memory. Computation uses i64 words.
Pointer fields have four-byte storage, pointer casts truncate to 32 bits,
and conversion to i64 zero-extends the address.

The layout reserves startup space, literal data and an 8 MiB stack.
Functions check the bound before allocating a frame. At `-O3`,
[reusable locals](optimization.md#webassembly-code-generation) can hold
all intermediate values in a scalar leaf, avoiding that allocation.
Arguments and arena pages follow the stack.
Released pages can be reused within the process. Treat literal storage
as read-only. Wasm linear memory cannot enforce that rule per segment.

The [Node runner](../scripts/wasi.cjs) uses the standard `node:wasi`
module. Use a current Node.js with Preview 1 support. The runner takes an
optional `--dir DIRECTORY` before the module path. This gives trusted
programs a working directory on descriptor 3. Use relative input and
output paths in that directory. The runner is intended for trusted code.

```sh
out/jihoop build --target wasm32 compiler/main.jhp -o out/jihoop.wasm
node scripts/wasi.cjs --dir . out/jihoop.wasm build compiler/main.jhp -o out/again.wasm
cmp out/jihoop.wasm out/again.wasm
node scripts/wasi.cjs --dir . out/jihoop.wasm build --target aarch64 examples/hello.jhp -o out/from-wasm
chmod +x out/from-wasm
```

A WASI host may create files without executable permissions. The optional
`chmod` step is for Linux executables written from inside WASI.

## Source selection and validation

For `import "platform.jhp" as os` the loader first tries
`platform.ARCH.jhp` beside the named file, then uses `platform.jhp`
if that sibling is absent. The same rule applies to `include`. This
rule does not change the root path supplied on the command line. See
[the x86-64 default](../lib/libjihoop/platform.jhp),
[the AArch64 implementation](../lib/libjihoop/platform.aarch64.jhp) and
[the WASI implementation](../lib/libjihoop/platform.wasm32.jhp). Use the portable
[io](../lib/std/io.jhp) and [arena](../lib/std/arena.jhp) helpers in application code.

For a dependency that still uses `.jp`, the same rule selects
`platform.ARCH.jp` for `include "platform.jp"`. The loader preserves the
extension in the source path even when both versions exist.

Run `./dev test --cross` with Jihoop Script, Node and QEMU for the foreign Linux
architecture. Set `NODE`, `QEMU_AARCH64` or `QEMU_X86_64` to override the
executable paths. The test driver also looks in `out/` for QEMU when it
is absent from `PATH`. [The suite](../tests/targets.jhps) runs the same programs
on all targets, checks the layout of each architecture, and rebuilds each
compiler from every host. It compares the resulting bytes separately for
each target and checks compiler diagnostics.
