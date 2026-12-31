# Targets and cross-compilation

Use `--target` with `build`, `check` or `emit-core`. The hosted targets
also support `cc`. The default is the compiler's own operating system
and architecture. `run` executes a program
on the current native host. Use `build` for another target or a WASI module.
On a native host, [`jihoop stage`](tools.md) also accepts `--target` and
packages the binary together with its runtime files.

Choose the checks you need for the source and target.

- Use `.jhp` for systems code. Add `--verified` to require proofs for
  every function in the input file.
- For [checked effects and proofs](checked.md), use `.jihoop`, pass
  `--checked` or put `checked` on the first line of a `.jhp` file.
- Add `--certified` to verify systems code across imports.
  [Executable proofs](pcc.md) support Linux x86-64 and AArch64, WASI,
  a subset of JX64 commands and status-only UEFI programs.
  Inspect the resulting image with `jproof` without executing it.

| Target (short name) | File | Pointer size and alignment | Platform interface |
| --- | --- | --- | --- |
| `x86_64-linux` (`x86_64`) | ELF64 | 8 | Linux x86-64 syscalls |
| `aarch64-linux` (`aarch64`) | ELF64 | 8 | Linux AArch64 syscalls |
| `x86_64-jihoox` (`jihoox`) | JX64 | 8 | Jihoox services, System V C calls |
| `aarch64-macos` (`macos`) | Mach-O arm64 | 8 | Apple Silicon, libSystem |
| `x86_64-windows` (`windows`) | PE32+ x64 | 8 | Windows console, Win32 |
| `x86_64-uefi` (`uefi`) | PE32+ EFI application | 8 | x64 firmware, EFIAPI |
| `wasm32-wasi` (`wasm32`) | WebAssembly command module | 4 | WASI Preview 1 and bulk memory |

Both names generate the same code. `libjihoop.target.target_id(name)`
accepts either spelling and returns zero for an unknown target.
`target_info(id)` gives the qualified `name`, short source file `suffix`,
`cpu`, `os`, C calling convention `abi`, file `format` and executable `extension`.

## Build once for each platform

```sh
./bootstrap/stage1
out/jihoop build --offline --target x86_64 examples/hello.jhp -o out/hello.x86
out/jihoop build --offline --target aarch64 examples/hello.jhp -o out/hello.arm
out/jihoop build --offline --target jihoox examples/hello.jhp -o out/hello.jx
out/jihoop build --offline --target macos examples/hello.jhp -o out/hello-mac
out/jihoop build --offline --target windows examples/hello.jhp -o out/hello.exe
out/jihoop build --offline --target uefi examples/checked/firmware.jihoop -o out/firmware.efi
out/jihoop build --offline --target wasm32 examples/hello.jhp -o out/hello.wasm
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

## x86-64 Jihoox

Build JX64 guest programs with `--target jihoox` and the kernel's firmware
entry with `--target uefi`. In this repository,
`out/jihoop build --offline -O3 --target jihoox` writes the guest tools
`jihoop` and `jproof` to `out/native/jihoox/bin/`.

On x86-64 Linux, place [Jihoox](https://github.com/jihoop-lang/jihoox)
beside this checkout to build the whole system. The first command writes
the kernel `BOOTX64.EFI` and guest filesystem `JIHOOX.FS` under
`out/esp/EFI/BOOT/` in Jihoox. The second checks the example service
requests and inheritance proofs on the host.

```sh
out/jihoop -C ../jihoox build --offline -O3
out/jihoop -C ../jihoox test --offline -O3 jx/checked jx/policy
```

With QEMU and OVMF, run
`out/jihoop -C ../jihoox test --offline -O3 guest/compiler interactive/checked`
to rebuild and compare the kernel in the guest and try a `:checked`
session. The guest compiler defaults to `x86_64-jihoox`. At the Jihoox
prompt, enter one line at a time to inspect the target and CPU count.

```text
import libjihoop.platform { HOST_TARGET }
import libjihoop.target { target_info }
str(target_info(HOST_TARGET).name)
import std.thread
thread.cpu_count()
thread.current_cpu()
```

Build a JX64 program that prints one line per argument on the console.

```sh
out/jihoop build --offline --target jihoox --services console -e 'fn main(args: []str) { for arg in args { println(arg) } }' -o out/show-args
```

`args` excludes the program name and preserves empty arguments. The
kernel supplies a [`Launch` record](../lib/libjihoop/jihoox.jhp) at the
initial stack pointer. It contains the granted services, program name,
arguments and environment. The [startup code](../lib/libjihoop/crt.jhp)
also supports `main()`, `main(argc: i64)` and
`main(argc: i64, argv: **u8)`. The last two count the program name.
For custom startup use `fn _start()` or import `Launch` from
`libjihoop.jihoox` and define `fn _start(launch: *Launch)`. A custom
entry must exit the process itself.

### Request services

For Jihoox executables, `check`, `build`, `cc` and native `run` accept
`--services`. Choose `all`, `none` or a comma-separated list of names.
Ordinary systems and C programs default to `all`.

| Service | Bit value | Effect requesting it on `.jihoop` entry `main` |
| --- | --- | --- |
| `console` | 1 | `IO` |
| `files` | 2 | `Files` |
| `clock` | 4 | `Clock` |
| `threads` | 8 | None |
| `tasks` | 16 | `Tasks` |

The [launcher](checked-jobs.md) uses `captureTask`, which requires
`Files`, `Clock` and `Tasks`. Its `main` adds `IO`, giving a mask of 23.

```sh
out/jihoop build --offline --target jihoox examples/checked/timed.jihoop -o out/timed.jx
```

When you set the list explicitly, the compiler checks that it covers the
declared effects. Either `console` or `files` can satisfy `IO`. Use
`--services console,files` to allow both console and redirected file
output. The kernel checks the actual destination of each stream.
Starting a child or replacing a program requires both `files` and
`tasks`. The loader rejects requests outside the caller's grant.

Use `std.file` and `std.directory` for the RAM filesystem, `std.time` for clocks and sleep,
and `std.thread.spawn` and `join` for parallel work. `std.time.unix_ns()`
returns `-61` if the firmware clock was unavailable at boot. Use `monotonic_ns()`
for elapsed time.

On the console, [`std.terminal`](#native-threads-and-terminals) supports
raw input, waiting for a key and reading the window size. Check
`terminal.is_terminal(0)` before changing input mode. A child with
redirected stdin may be reading from a file.

[`std.task`](tasks.md) and [`std.process`](#native-processes-and-paths) start children with a
[Jihoox syscall](../lib/libjihoop/jihoox.jhp). Each child receives the
three specified standard streams. The program name and arguments together
allow 64 strings, plus up to 64 environment entries. Their descriptors,
strings and the launch record must fit in one 4 KiB page.
`libjihoop.jihoox.launch_room(argc, envc)` gives the bytes available
for strings, including the trailing zero of each word. Count the program
name in `argc`. A negative value signals invalid counts. `capture` uses memory-backed files.
Wait for children before returning from `main` because the kernel stops
remaining descendants when the parent exits. Use static libraries with
`cc`. Jihoox lacks a dynamic loader, `fork`, pipes, Unix sockets and `--watch`.
Unsupported syscalls return `-38` (`ENOSYS`).

### Inspect programs and run workspace jobs

The Jihoox prompt imports [`libjihoop.kernel`](../lib/libjihoop/kernel.jihoox.jhp)
for you. In a source file, add the import yourself. For example, build
the following program with `--target jihoox --services console,files`.

```text
import libjihoop.kernel

fn main() -> i64 {
    let current = kernel.services()
    if !current.files { return 1 }
    let info = kernel.inspect("/bin/jihoop")
    if info.error != 0 { return 2 }
    println(info.format, info.entry, info.code)
    0
}
```

`kernel.services() -> Services` reports the running process's grants as
five booleans. `kernel.inspect(path: str) -> Program` needs `files` and
reads metadata without starting the program. Check `error` first.
On success, `format`, `version` and `entry` describe the selected file.
`services` lists the services it requests. `code`, `literals`, `data`,
`zeroed_bytes` and `debug` are byte counts.

To rebuild the kernel in the background, enter one line at a time at
`jihoox>`. The prompt keeps the job under the name `work` across lines.

```text
let work = kernel.rebuild()
kernel.jobs()
work.status()
work.output()
work.wait()
```

Press **Tab** after `work.` to see the available operations.
`status()` returns a `JobState` and `output()` shows captured output.
`wait()` collects a completed job and returns a `JobExit` with `code`,
`signal` and the number of matching kernel bytes in `compared`. If the
job reaches `Input`, use `work.foreground()` to give it the keyboard.
`work.cancel()` stops and collects it. Collecting a job frees its name.

Use `kernel.run(path)` or `kernel.launch(path, args)` for a program.
`kernel.build(dir)` and `kernel.test(dir)` run a project's build or
tests offline. These workspace operations are available to foreground
prompt evaluations. Use `std.process` for a standalone program's children.

### Replay a JX64 executable proof

For a status-only program with `--certified`, use `main()` or
`main(argc: i64)` with no services. For fixed output, use `main()`
and explicitly request `console`. Replay checks the machine code,
rights, entry point and certificate.

```sh
out/jihoop build --offline --certified --target jihoox --services console -e 'fn main() -> i64 { println("Hello, world"); 0 }' -o out/greeting.jx
out/jproof out/greeting.jx
```

[The loader's layout calculation](../lib/libjihoop/jx_bounds.jhp) proves
that file offsets are contiguous, memory segments start on page boundaries
and the entry point lies inside the executable text. The arithmetic proof
below leaves the raw header reader and page mapping code to review.

```sh
out/jihoop check --certified --lib --target uefi --vc-core out/jx.core lib/libjihoop/jx_bounds.jhp
out/jihoop check --certified --lib --target uefi -O3 --vc-proof out/jx.jvc lib/libjihoop/jx_bounds.jhp
out/jproof out/jx.jvc out/jx.core
```

### JX64 executable layout

`target_info` reports `format` as `"jx"` and an empty file extension.
The [JX64 writer](../compiler/tinyasm/jx.jhp) emits the same format for
direct builds and static links. `cc -c` still produces relocatable ELF
objects that the static linker can read from a file or archive.

Version 1 starts with a 40-byte little-endian header. After the four
bytes `JX64` come one byte each for the format version, launch ABI version,
entry kind and flags. Eight 32-bit words give the entry offset within code,
initialized data size, data size in memory, literal size, code size, debug
size, service mask and a reserved zero. All sizes are byte counts.

The file packs initialized data, literals, code and optional debug data
in order. The loader maps writable data, read-only literals and executable
code on separate 4 KiB pages. The entire mapping, including zero-filled
data, must fit between 4 MiB and 16 MiB. Allocate larger buffers at runtime
with `std.arena`. The header and debug area stay outside the mappings.

With `-g`, each debug record holds a one-byte name length, the name bytes,
a 32-bit payload length and the payload. Each entry in `.names` gives
the function offset from the code base and its size as two 32-bit words,
then a NUL-terminated name. The remaining records carry DWARF tables
with addresses from the loaded image. Use
[`libjihoop.jx.inspect(bytes)`](../lib/libjihoop/jx.jhp) to read the
header and locate the debug area. An entry address of zero indicates an
invalid image. See the [image checks](testing.md) and
[Jihoox tests](../tests/cases/jihoox.jhp).

### Find source code from a JX64 address

Build a systems program with `-g`. Pass the image bytes to
[`libjihoop.jx_debug`](../lib/libjihoop/jx_debug.jhp) on the host or in
the guest. No debugger is needed.

```sh
out/jihoop build --offline --target jihoox -g -O0 examples/tree.jhp -o out/tree.jx
```

`function(bytes, "main")` finds a unique function by name. Here it
returns `examples/tree.jhp:14:4`. For an exception, pass the absolute
instruction pointer from the console to `lookup(bytes, rip)`. An inlined
expression may show its caller's function name with the callee's source
position. A zero `start` means no match. Adapters can lack a source
position and 0.29.0 images have a zero column. Lines and UTF-8 byte
columns start at one. Returned names and paths borrow the image bytes.
Treat them as untrusted diagnostic text.

## x86-64 UEFI

### Checked firmware

The [firmware example](../examples/checked/firmware.jihoop) uses
`def efi_main() : u64 ! Hardware`. The entry adapter keeps the raw
pointers and checks the system table signature. The program reads the
version with `firmwareRevision()` and prints with `firmwareWrite()`.
The entry returns a 64-bit EFI status and can use only the `Hardware`,
`State` and `Div` effects.

### Firmware bindings for systems code

Build the [firmware greeting](../examples/native/uefi.jhp) in a checkout.
The [removable media path](https://uefi.org/specs/UEFI/2.10/03_Boot_Manager.html)
lets the firmware find the application on a FAT volume.

```sh
mkdir -p out/uefi/esp/EFI/BOOT
out/jihoop build --offline --target x86_64-uefi -O3 examples/native/uefi.jhp -o out/uefi/esp/EFI/BOOT/BOOTX64.EFI
```

Jihoop emits an unsigned, relocatable EFI application with no DLL imports.
It needs no SDK or external linker.
[Secure Boot](https://uefi.org/specs/UEFI/2.10/32_Secure_Boot_and_Driver_Signing.html)
may require a trusted signature.

The [entry point](https://uefi.org/specs/UEFI/2.10/04_EFI_System_Table.html)
takes an opaque image handle and a pointer to the system table. The
second parameter can also be a raw `*u8` or a pointer to your own table
definition. Return the full `u64` EFI status to resume the caller.

```text
import libjihoop.uefi as efi

fn efi_main(image: *u8, system: *efi.SystemTable) -> u64 {
    if image == null || system == null || system.header.signature != efi.SYSTEM_TABLE_SIGNATURE {
        return efi.INVALID_PARAMETER
    }
    efi.write(system.con_out, "Hello from Jihoop on x86-64 UEFI!\r\n")
}
```

In a new `jihoop init` project, put that code in `src/main.jhp`.
`jihoop build --project --target uefi` writes `out/NAME.efi`. To build
the boot volume layout, use this `build.jhp` and run
`jihoop build boot --target uefi`. Both [tasks](tasks.md) use the
entry declared in `project.jhp`.

```text
import std.build { Context, executable, project }
import "project.jhp" as config

pub fn build(ctx: *Context) {
    project(ctx)
}

pub fn boot(ctx: *Context) {
    executable(ctx, config.project().entry, "out/uefi/esp/EFI/BOOT/BOOTX64.EFI")
}
```

The [bindings](../lib/libjihoop/uefi.jhp) expose the console, memory
allocation, memory map, `Stall`, `ExitBootServices` and system reset. `efi.write`
uses stack storage to convert UTF-8 to NUL-terminated UCS-2. It rejects
invalid UTF-8, embedded NUL and scalars above U+FFFF. Use `\r\n` for a
new line. Call firmware through `cfn` fields and pass callbacks with
`c_callback`. Both use the [x64 firmware calling convention](https://uefi.org/specs/UEFI/2.10/02_Overview.html).

To read the [firmware clock](https://uefi.org/specs/UEFI/2.10/08_Services_Runtime_Services.html#time-services),
call `system.runtime_services.get_time(&value, null)` with a zeroed
`efi.Time`. Pass a pointer to `efi.TimeCapabilities` as the second
argument to request clock details. On `efi.SUCCESS`, add `value.timezone`
minutes to the reported local time to get UTC. With
`efi.UNSPECIFIED_TIMEZONE` the firmware supplies no offset.

Use `locate_protocol` to find the active [graphics output](https://uefi.org/specs/UEFI/2.10/12_Protocols_Console_Support.html).
The protocol points to a firmware-owned mode. For `efi.PIXEL_RGB` and
`efi.PIXEL_BGR`, save the framebuffer address, byte size, dimensions,
pixel format and `pixels_per_scan_line` before exiting boot services.
The stride can include padding. Other modes may have no linear framebuffer.

```text
import libjihoop.uefi as efi

fn current_mode(boot: *efi.BootServices) -> *efi.GraphicsMode {
    var guid = efi.GRAPHICS_OUTPUT_GUID
    var raw: *u8 = null
    if boot.locate_protocol(&guid, null, &raw) != efi.SUCCESS || raw == null { return null }
    (raw as *efi.GraphicsOutput).mode
}
```

For a [file on the same volume](https://uefi.org/specs/UEFI/2.10/13_Protocols_Media_Access.html),
call `handle_protocol` with the image handle and `efi.LOADED_IMAGE_GUID`,
then with `LoadedImage.device_handle` and `efi.SIMPLE_FILE_SYSTEM_GUID`.
Use `SimpleFileSystem.open_volume` for the root, `efi.ucs2(buf[..], path)`
for a terminated path and `File.open` with `efi.FILE_MODE_READ`.
Check the status at each step. Close both file and root handles before
the final memory map. Use `efi.configuration(system, efi.ACPI_TABLE_GUID)`
to find the ACPI 2.0 or newer root pointer, or `null` when absent.

To estimate how far the time-stamp counter advances in 10 ms, read it
on both sides of `boot.stall(10000)`. The delay is in microseconds and
can exceed the requested interval. Take the sample before the final
memory map and keep the elapsed count for use after handoff.

```text
import libjihoop.uefi as efi

fn timestamp() -> u64 {
    asm {
        rdtsc
        shl rdx, 32
        or rax, rdx
        out rax
    } as u64
}

fn sample(boot: *efi.BootServices) -> u64 {
    if boot.stall == null { return 0 }
    let start = timestamp()
    if boot.stall(10000) != efi.SUCCESS { return 0 }
    timestamp() - start
}
```

This freestanding target accepts Jihoop source only. C source files and
C header imports are unsupported. It has no process startup, `std.io`,
`std.arena`, Linux system calls or dynamic loader. Use the firmware
console before leaving boot services. After a successful
[`ExitBootServices`](https://uefi.org/specs/UEFI/2.10/07_Services_Boot_Services.html),
the OS owns the machine. Do not return to the firmware or call boot
services or console protocols again.

To boot the greeting in QEMU, use a matching OVMF code and variables
pair. The following paths are for Debian. The VM reads the boot directory
and keeps changes to the variable store in a temporary snapshot.

```sh
qemu-system-x86_64 -machine q35,accel=tcg -m 128M -nic none \
  -display none -vga none -serial stdio -monitor none \
  -drive if=pflash,format=raw,readonly=on,file=/usr/share/OVMF/OVMF_CODE_4M.fd \
  -drive if=pflash,format=raw,snapshot=on,file=/usr/share/OVMF/OVMF_VARS_4M.fd \
  -drive if=virtio,format=raw,readonly=on,file=fat:out/uefi/esp
```

Look for `Hello from Jihoop on x86-64 UEFI!` on the serial console.
The greeting returns to the firmware. Stop QEMU with Ctrl+C.
Run `out/jihoop test uefi images/uefi` without an emulator. The optional
`out/jihoop test uefi_boot/handoff` boots a [separate test image](../tests/uefi_boot.jhp),
reads the memory map, exits boot services and powers off the VM.
Set `QEMU_SYSTEM_X86_64`, `OVMF_CODE` and `OVMF_VARS` to override its paths.

### Replay a status-only EFI image

The [status example](../examples/native/verified_uefi.jhp) receives an image
handle in RCX and a system table pointer in RDX. With `--certified`
the status may depend on null or equal inputs. This fragment excludes
pointer dereferences, inline assembly, callbacks and firmware calls.
Compare the image with a separately reviewed [bit-vector graph](symbolic.md).

```sh
out/jihoop check --certified --target uefi --bv-proof out/status.jbv examples/native/verified_uefi.jhp
out/jihoop build --offline --certified --target uefi -O3 examples/native/verified_uefi.jhp -o out/status.efi
out/jproof out/status.efi out/status.jbv
out/jproof out/status.efi --show
```

`jproof` checks that the returned status matches Core for every input.
It checks the PE32+ headers, section permissions, relocation block,
branches and return instructions. At `-O3` it also checks the optimized
graph against the original. Use `--show` to print the embedded graph.
Source translation to Core and the firmware's x64 calling convention
remain assumptions. Replay the exact bytes before external signing.

## macOS and Windows

Choose your platform under [Manual downloads](https://jihoop-lang.github.io/jihoop/#install).
Check the archive against the site's `SHA256SUMS`, extract it and open the
directory containing `bin/`, `lib/`, `docs/` and `LICENSE`. Keep them together
when moving the installation. For development builds, the
[Test jihoop](https://github.com/jihoop-lang/jihoop/actions/workflows/test.yml)
workflow provides `jihoop-macos-arm64.tar.gz` and `jihoop-windows-x64.zip`.
Linux cross-compiles the Apple Silicon tools and checks their embedded
signatures before packaging. CI runs the Windows tools on Windows.
To reproduce both Mach-O tools on a Mac, start the optional
[Apple Silicon check](https://github.com/jihoop-lang/jihoop/actions/workflows/macos.yml)
for the same branch or tag. Its result is independent of release publication.

On Apple Silicon, the website download ends in `aarch64-macos.tar.gz`.

```sh
./bin/jihoop --version
./bin/jihoop init hello
cd hello
../bin/jihoop run
```

On Windows x64, the website download ends in `x86_64-windows.zip`. Use PowerShell.

```powershell
.\bin\jihoop.exe --version
.\bin\jihoop.exe init hello
Set-Location hello
..\bin\jihoop.exe run
```

Both commands print `Hello, jihoop!`. Add the extracted `bin/` to `PATH`
to invoke `jihoop` and `jproof` from other projects. In a Linux checkout,
run `./bootstrap/stage1`, then `out/jihoop build --offline --target macos -O3` or
`out/jihoop build --offline --target windows -O3`. The binaries
go in `out/native/<target>/bin/`. Copy `lib/` and `docs/` beside `bin/`
or set [the resource paths](packages.md) to the matching checkout.

`aarch64-macos` and `x86_64-windows` are aliases for `macos` and `windows`.
The [Mach-O writer](../compiler/tinyasm/macho.jhp) targets macOS 11 or
later and embeds an ad hoc code signature. The archive has no Developer ID
signature or notarization. The [PE writer](../compiler/tinyasm/pe.jhp)
emits a console program with a loader import table and base relocations.
Neither target needs an SDK or external linker to build a program.

Mach-O places code after the load commands. An executable with no
imports or writable globals can omit the 16 KiB data segment. Windows
uses 512-byte section alignment in the file and 4 KiB in memory. An
image without writable globals keeps its empty relocation block with
the read-only data. Both formats can leave trailing zero-filled storage
to the loader.

The compiler selects startup code for the signature of `main`. With
no parameters, startup skips argument handling. With just `argc`,
macOS supplies the count directly and Windows parses the command line
without converting the strings or copying the environment.

Use `main` for the entry point. The [runtime](../lib/libjihoop/desktop.jhp)
passes UTF-8 arguments and the environment after `argv[argc]`. Windows
converts paths to UTF-16 for Win32 calls. `run` writes an executable in a
new temporary directory, waits for the child and removes the image.
The child receives the source path as `argv[0]` and its exit status
becomes the status of `run`.

Both hosts support [C source builds](c.md), `std.ffi`, `std.atomic` and
`std.directory`. For dynamic calls, use `ffi.open("/usr/lib/libSystem.B.dylib")`
on macOS or `ffi.open("ucrtbase.dll")` on Windows. The [callback test](../tests/cfn.jhp)
uses `qsort` with both libraries. The C ABI on Windows assigns the first four
arguments by position and reserves 32 bytes of home space. Apple arm64 packs
small arguments on the stack at their natural alignment.

Linux and Jihoox support custom `_start`, raw system calls and ELF object linking.
The Unix socket module and `--watch` require Linux.
`build --pcc` supports Linux and WASI images. You can check a separate
proof certificate with `jproof` on every native host.

## Native code

The Linux backends emit a static ELF executable by default. The
[ELF writer](../compiler/tinyasm/elf.jhp) packs the segments together in
the file and maps code, constants and writable data on separate virtual
pages. Each load segment's file offset and virtual address agree modulo
4 KiB on x86-64 and 64 KiB on AArch64. This lets small programs fit in
less than a page on disk. AArch64 executables work with 4, 16 and 64 KiB
pages. For dynamic calls, the loader can protect a full page with RELRO
while ordinary globals stay writable. Both direct builds and linked
objects reserve trailing zero-filled data in memory. With `-g` the
section table describes that range as `.bss`.

AArch64 targets base ARMv8-A and passes the first eight words in X0 through X7.
Additional words go on the stack.
Results occupy X0 and X1 or use a caller-provided destination in X8 for
larger values. See [arm.jhp](../compiler/arm.jhp) and the
[AArch64 encoder](../compiler/tinyasm/aarch64.jhp). Both Linux backends
align the stack to 16 bytes at calls. These are internal conventions.
[AArch64 register allocation](optimization.md#aarch64-code-generation)
can reuse X0 through X7 and X13 through X16 between calls. Values that
survive a call can use preserved registers or the frame.

## Calling C on Linux

See [Compiling C](c.md) to import a C header, build sources together on
hosted targets, or link Linux and Jihoox objects and archives. This section covers
existing shared libraries.

Use `std.ffi` on x86-64 or AArch64 with glibc 2.34 or newer.
The [scale example](../examples/native/scale.jhp) calls C's
`double ldexp(double, int)`. Run `jihoop run examples/native/scale.jhp`
to multiply 5.25 by two cubed and print `42.0`.

```text
import std.ffi
import std.io
import std.number

fn main() -> i64 {
    let math = ffi.open("libm.so.6")
    if math == null { return 1 }
    let scale = ffi.symbol(math, "ldexp") as cfn(f64, i32) -> f64
    if scale == null { ffi.close(math); return 2 }
    let result = scale(5.25, 3)
    if !ffi.close(math) { return 3 }
    number.print_f64(result)
    io.println("")
    0
}
```

`ffi.open` resolves the library immediately. `ffi.symbol` returns a raw
address. You supply the exact C prototype in the cast. The type checker
then checks each call. A signature mismatch can corrupt data or terminate
the process. Check for null before use. `ffi.error()` consumes the loader's
last diagnostic, which can be null. Copy the string before the next loader
operation. Keep the handle open while any of its code or data is in use.

When you already have a typed slot, `ffi.bind` gets the signature from
that slot. A lookup failure clears the slot and returns `false`.
The [length example](../examples/native/ffi.jhp) prints `6 bytes`.

```text
import std.ffi
import std.io
import std.number

fn main() -> i64 {
    let lib = ffi.open("libc.so.6")
    if lib == null { return 1 }
    var length: cfn(*u8) -> u64 = null
    if !ffi.bind(lib, "strlen", &length) { ffi.close(lib); return 2 }
    let n = length("Jihoop")
    if !ffi.close(lib) { return 3 }
    number.print_u64(n)
    io.println(" bytes")
    return 0
}
```

| C prototype component | Jihoop on Linux |
| --- | --- |
| `int8_t`, `int16_t`, `int32_t`, `int64_t` | `i8`, `i16`, `i32`, `i64` |
| `uint8_t`, `uint16_t`, `uint32_t`, `uint64_t` | `u8`, `u16`, `u32`, `u64` |
| `int`, `size_t`, `_Bool` | `i32`, `u64`, `bool` |
| `float`, `double`, `void *` | `f32`, `f64`, `*u8` |
| `void (*)(int)` | `cfn(i32)` |
| `double (*)(float, int)` | `cfn(f32, i32) -> f64` |

The Linux backends use independent integer and floating-point register
banks, spilling excess arguments to the stack. To pass a concrete Jihoop
function to C, use `c_callback(compare)`. This generates an adapter for
the function's exact signature. See [sorting with qsort](../tests/cfn.jhp).
An ordinary `fn` value uses Jihoop's internal calling convention.
Use a pointer to pass arrays, structs, unions and SIMD vectors to C.
By-value aggregates, variadic signatures and automatic C promotions
are outside the typed interface.

`c_call(address, ...)` with a raw `*u8` address retains the eight-argument
limit and reads the integer return register as `i64`. Use `ffi.signed32`
for a C int returned this way. Use a typed `cfn` for floating-point results.
The system ELF interpreter loads the library. Jihoop still uses its own
entry point and raw Linux exit. Flush buffered C streams explicitly.
Run libc calls and callbacks on the main thread because raw Jihoop threads
lack libc thread initialization. WASI and compile-time evaluation reject C calls.

### Checking memory layouts

Fields have natural alignment and a record includes trailing padding.
For `struct Header { tag: u8, count: u32, data: *u8 }` on Linux,
`offset_of(Header, count)` is 4, `offset_of(Header, data)` is 8,
`align_of(Header)` is 8 and `size_of(Header)` is 16. A fixed array is
stored inline. Each union member has offset zero. Check the matching C
header, especially before using packed data, bit fields or vector types
with stronger alignment. In a checkout with a C compiler, run `out/jihoop test abi` to check the [C peer](../tests/abi.c) against its
[Jihoop client](../tests/abi.jhp) in both directions. The `abi/peer` case uses
`CC` and `TARGET` when set. To run it under an emulator, pass the emulator
and its arguments after `--`, for example
`CC=aarch64-linux-gnu-gcc TARGET=aarch64 out/jihoop test abi/peer -- qemu-aarch64`.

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

## Native processes and paths

Use [`std.process`](../lib/std/process.jhp) on Linux, Jihoox, macOS and Windows.
Pass the arguments and environment as separate NUL-terminated pointer
arrays. `command` inherits the three standard streams. `run` waits for the
child. `capture` takes input bytes and limits each output stream separately.
Pass `null, 0` to inherit stdin or `"", 0` for EOF.

```text
import std.arena
import std.process
import std.io

fn main(argc: i64, argv: **u8) -> i64 {
    let a = arena.arena()
    defer arena.release(a)
    var args = ["jihoop", "--version", null]
    var cmd = process.command(&args[0], argv + argc + 1)
    cmd.timeout_ms = 5000
    let r = process.capture(a, &cmd, "", 0, 4096)
    if r.error < 0 || r.timed_out { return 1 }
    io.write_all(1, r.stdout.data, r.stdout.len)
    r.code
}
```

The executable comes from the child's `PATH` unless `program` or an
explicit path is supplied. Arguments never pass through a shell. Set `cwd`
for the child only. `env.with_value(a, env, name, value)` replaces one
variable or removes it for a null value. `started` distinguishes a launch
error from an exit code such as 127. A positive `timeout_ms` sets a deadline
for `run` and `capture` and groups descendants for termination. Set
`clear_signal_mask` to unblock signals in the child on Unix. On Linux and macOS,
lower-level shells can use `os_fork()`, `os_execve(path, args, env)` and `os_wait(pid, &status)`
for POSIX job control. After forking a multithreaded process, use only
async-signal-safe operations in the child until exec.

For asynchronous work, pass a zeroed `Child` to `start`. Call `wait`
with a delay in milliseconds, zero to poll or a negative value to block.
It returns 1 and consumes the handle on exit, 0 while running or a negative
error. Always wait after `terminate`. See the [process test](../tests/process.jhp).

`std.path` supplies `base`, `dir`, `join` and `root_length`, including drive
and UNC roots on Windows. Native hosts also provide `canonical`, `cwd`, `executable`
and `temp_dir`. Use `std.time.unix_ns()` for timestamps, differences of
`monotonic_ns()` or `millis()` for durations, and `sleep_ms(delay)` to wait.

## Native threads and terminals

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

[thread.spawn](../lib/std/thread.jhp) starts a native thread and returns its positive thread ID or a negative errno.
A concrete function receives one typed pointer. Keep the argument alive
until `join` succeeds. Give each worker its own mutable data and arena.
For a shared flag use [load_acquire and store_release](../lib/std/atomic.jhp)
on the same aligned `i64` as in the [handoff test](../tests/threads.jhp).

One owner keeps the handle. Do not copy an active handle or join it
concurrently. Use `thread.joinable(&worker)` to check whether the owner
still needs to join it. This stays true after the worker exits and becomes
false after a successful join. `finished` polls for completion. `join` waits
for completion, releases the thread resources and returns
zero or a negative errno. A worker returns to end its thread. Returning
from `main` or calling `exit` ends the whole process.

On Linux, `thread.cpu_count()` counts CPUs available to the calling thread
in an affinity mask of up to 8192 bits. On Jihoox, it asks the kernel
for the online CPU count. `thread.current_cpu()`
samples the CPU number. The scheduler may move the thread immediately
afterwards, and CPU numbers may have gaps. Both calls return a negative
errno on failure.

[terminal.raw](../lib/std/terminal.jhp) takes a file descriptor and a
pointer to a zeroed `RawMode`. Use `terminal.save(fd, &mode)` to take a
snapshot without changing the terminal, for example before resuming a
suspended job. After either call succeeds, call `restore` with that
pointer on every exit path before closing the descriptor. Both return
zero or a negative errno. Raw mode disables echo, line buffering and
signal keys. `wait_input(fd, ms)` returns positive when ready, zero on
timeout or a negative errno. Use `size(fd, &dimensions)` to fill the
`rows` and `cols` of a `Size`. Use `read_input(fd, buf, size)` with
at least four bytes of space for a UTF-8 character on a Windows console.
Redirected input stays byte-oriented. `mode.active` indicates a pending
restore and `mode.fd` identifies its descriptor. Leave both fields
unchanged. The saved native settings are private.

After `wait_input` or `read_input`, use `libjihoop.platform.os_retryable_io(status)`
to recognize an interrupted wait or a read that would block. Check the
remaining time and wait for readiness again. The predicate returns false
for EOF, timeouts, byte counts and permanent errors. This matters on
macOS, where a read that would block returns `-35` and `-11` means deadlock.

## Unix sockets and shared memory

`import libjihoop.socket` on Linux. `connect_local(name, size)` opens
a Unix stream connection and `pair(&fds)` fills a `[2]i32` with two
connected descriptors. `send`, `send_all` and `receive` use byte counts
or negative Linux error numbers. To pass one descriptor with the bytes,
give `send_all` its number as the fourth argument. Use `-1` for none.
The sender keeps its descriptor. On a positive short `send`, continue
with `-1`. `receive(fd, bytes, size, &received)` sets `received` to `-1`
or to a new descriptor that the recipient must close. Excess descriptors
cause a truncation error and are closed. For protocols carrying several
descriptors per message, call `receive_fds(fd, bytes, size, fds, capacity, &count)`
with space for 1–32 `i64` entries. It returns the byte count and fills
`count` entries in order. Close each received descriptor. Truncation
returns a negative error and a count of zero.

For a local server, call `listen_local(name, size, backlog)` with a positive
backlog. Use a private directory and remove the socket path after closing the
listener. An existing name is never replaced. The size excludes a trailing
NUL for paths and includes the leading zero for Linux abstract addresses.
`accept_local(listener, nonblocking)` returns a close-on-exec connection.
The flag applies to the accepted connection. Set the listener itself to
nonblocking mode to get `-11` when no connection is waiting. On a connected
socket `peer_pid(fd)` returns the peer PID at connection time or a negative error.

`libjihoop.linux.os_duplicate(fd)` creates a close-on-exec copy numbered
3 or higher. Both handles share a file position. Use
`os_read_at(fd, data, size, offset)` for a read that leaves it unchanged.
Check the byte count, including short reads on truncated files.

Use `libjihoop.linux.os_nonblocking(fd, true)` for event-driven reads and
writes. `os_write_pipe(fd, bytes, size)` returns a short count or a negative
error such as `-32` when the reader is gone. It suppresses the new SIGPIPE
on the calling thread and restores that thread's signal mask.
Both endpoints can use
`os_resize_file`, `os_map_shared` and `os_unmap` from `libjihoop.linux`
with a suitable file such as one created by `os_memfd`.
See the [socket tests](../tests/socket.jhp) for ownership and cleanup.

For packet protocols, `import std.socket_stream as stream` and attach a
connected descriptor with `stream.attach(arena, &s, fd, capacity)` to a
zeroed `stream.Stream`. A successful call transfers ownership. Set
`s.rights = true` before reading ancillary descriptors. Use a capacity
from 32 bytes to 16 MiB. `stream.need(&s, n, stream.deadline(ms))` returns
1 when at least n bytes are available, 0 on timeout or −1 on failure.
Read the borrowed prefix at `stream.data(&s)` before the next operation.
Call `stream.consume(&s, n)` to advance and `stream.take_fd(&s)` to take
ownership of the next descriptor (−1 if absent). `stream.close(&s)` closes
the connection and any unclaimed descriptors before you release the arena.

## Files and directories

`libjihoop.platform.os_file_info(path, follow)` returns a
[FileInfo](../lib/libjihoop/file.jhp). Check `status` first. Zero means
success and a negative value indicates an error. Pass `false` to inspect a
final symbolic link. Compare `kind` with `OS_REGULAR`, `OS_DIRECTORY` or
`OS_SYMLINK`. A WASI host can report a zero inode. WASI only exposes file
type bits in `mode` and reports `uid` as -1.

Windows represents the read-only attribute with `0o444` or `0o666`
in the low bits of `mode`, reports `uid` as -1 and treats a final
reparse point as a link when `follow` is false.

Use `os_set_permissions(fd, mode)` on Linux, Jihoox and macOS to set the access bits of an
open file. A mode between `0` and `0o777` is independent of the process
umask. Success returns zero. Other modes return -22. Windows and WASI return -38.

On native hosts, `os_fd_info(fd)` inspects an open file and `mtime_ns`
records its modification time in nanoseconds since the Unix epoch.
`os_rename_new(src, dst)` fails if the destination already exists.
On Linux and macOS, `os_symlink(target, link)` creates a symbolic link at
a free name and `os_rename_exchange(left, right)` atomically exchanges two
existing paths on the same filesystem. Both return zero or a negative error.
On native hosts, `std.directory.create_all(a, path, follow_links)`
creates missing parent directories and returns true if the directory exists
afterward. Pass false to reject symbolic links along the path.
Use `os_remove` for files and `os_rmdir` for empty directories.
`os_chdir` changes the working directory for the whole process.
`os_open_output(path, append)` creates or opens a file, truncating it when
`append` is false. Save a stream with `os_duplicate(fd)`. Use
`os_dup(saved, 1)` to restore stdout and close `saved` separately.
`os_pipe(&pair)` creates a pipe with private handles. Start with `var pair = zeroed(Pipe)`.
A return value of zero sets `pair.open` and supplies `pair.read_fd` and
`pair.write_fd`. A negative return value gives the error. Close each end
separately or use `os_close_pipe(&pair)` while you still own both.

To [read an empty pipe without blocking](../tests/nonblocking.jhp),
call `os_nonblocking(pair.read_fd, true)` through `libjihoop.platform`.
Pass `false` to restore blocking mode. Both calls return zero on success
or a negative error. Linux and macOS accept descriptors that support
nonblocking I/O. Windows requires a pipe handle with permission to
read and change its mode. An empty nonblocking pipe with a live writer
returns a retryable error from `os_read` (`-11` on Linux and Windows,
`-35` on macOS). Once the last writer closes and the buffer is empty,
a read returns zero.

On Linux and Jihoox, `os_wait_fd(fd, POLLIN, ms)` waits for input or EOF. Use `POLLOUT` for
output. It returns 1 for readiness, 0 for a timeout and a negative error
for a bad descriptor or a failed call. Negative timeouts wait indefinitely.
For several descriptors build adjacent `PollFd` entries with
`poll_fd(fd, events)` and pass the first address and count to
`os_poll_fds(first, count, ms)`. A descriptor outside the nonnegative
signed 32-bit range disables that entry. The result counts ready entries
or reports a negative error. After success, `poll_events(entry)` includes
the returned mask, which may contain `POLLERR`, `POLLHUP` or `POLLNVAL`.

On native hosts, [std.directory](../lib/std/directory.jhp) reads one name at a
time. Call `open_dir(a, path)`, then `next_file(dir)` until it returns
`null`. The name is borrowed until the next call. Copy it before storing
it. The iterator skips `.` and `..`, includes other hidden files and
preserves filesystem order. Call `close_dir(dir)` even on early exit.
Its result is zero or the first negative error from opening, reading or
closing. See [the directory test](../tests/directory.jhp).

Use `std.directory.open_child(parent_fd, name)` to open a single component
relative to an open directory without following symbolic links. Obtain the
directory descriptor with `os_open_private`. Check the kind with `os_fd_info`
and call `os_close` on every descriptor you own. Empty names, `.`, `..` and
names containing a path separator are invalid.

## WebAssembly

[The module writer](../compiler/wasm/module.jhp) emits `memory` and
`_start` exports. Only required WASI functions are imported. The
[function emitter](../compiler/wasm/function.jhp) uses structured blocks
for forward branches and loops for back edges. Slots hold i64 words.
Small direct calls can take up to eight words as parameters and return
one word directly. Larger results use a final i32 destination pointer.
The entry point, callbacks and calls that need the general convention
use two i32 pointers to argument and result storage in linear memory.
Floating-point arithmetic uses native Wasm `f32` and `f64` instructions.
Converting a float to an integer needs non-trapping conversion support.
Explicit vector arithmetic needs Wasm SIMD. Function addresses are
indices into a function table with zero reserved for null.
Pointer fields have four-byte storage, pointer casts truncate to 32 bits,
and conversion to i64 zero-extends the address.

The layout reserves startup space, literal data and an 8 MiB stack.
Long zero-filled ranges in static storage can be gaps between active
data segments. Functions check the bound before allocating a frame.
[Reusable locals](optimization.md#webassembly-code-generation) can hold
temporary values at both levels. At `-O3` a scalar leaf can often omit
the frame altogether.
Arguments and arena pages follow the stack.
Released pages can be reused within the process. Treat literal storage
as read-only. Wasm linear memory cannot enforce that rule per segment.

The [Node runner](../scripts/wasi.cjs) uses the standard `node:wasi`
module. Use a current Node.js with Preview 1 support. The runner takes an
optional `--dir DIRECTORY` before the module path. This gives trusted
programs a working directory on descriptor 3. Use relative input and
output paths in that directory. The runner is intended for trusted code.

```sh
out/jihoop build --offline --target wasm32 compiler/main.jhp -o out/jihoop.wasm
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
[AArch64 Linux](../lib/libjihoop/platform.aarch64.jhp),
[Jihoox](../lib/libjihoop/platform.jihoox.jhp),
[macOS](../lib/libjihoop/platform.macos.jhp),
[Windows](../lib/libjihoop/platform.windows.jhp),
[UEFI](../lib/libjihoop/platform.uefi.jhp) and
[the WASI implementation](../lib/libjihoop/platform.wasm32.jhp). On hosted targets use the portable
[io](../lib/std/io.jhp) and [arena](../lib/std/arena.jhp) helpers in application code.

A checked import such as `import "stats.jihoop" as stats` follows the
same rule. With `--target jihoox` the loader tries `stats.jihoox.jihoop`
first, falling back to `stats.jihoop`.

Use `.jihoox.jhp`, `.macos.jhp`, `.windows.jhp` and `.uefi.jhp` even with
an architecture-qualified alias. For example, if `platform.jihoox.jhp`
is absent, Jihoox falls back directly to `platform.jhp`. The
[Jihoox](../tests/cases/jihoox.jhp), [desktop](../tests/cases/desktop.jhp)
and [UEFI tests](../tests/cases/uefi.jhp) check file selection and
diagnostics for platform-specific features.

Run `out/jihoop test cross` with Node and QEMU for the foreign Linux
architecture. Set `NODE`, `QEMU_AARCH64` or `QEMU_X86_64` to override the
executable paths. The test driver also looks in `out/` for QEMU when it
is absent from `PATH`. [The suite](../tests/cases/cross.jhp) runs the same programs
on the two Linux targets and WASI, checks the layout of each architecture, and rebuilds each
compiler from every host. It compares the resulting bytes separately for
each target and checks compiler diagnostics.
