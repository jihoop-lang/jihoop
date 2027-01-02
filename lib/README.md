# jihoop libraries

Each directory directly under `lib/` is an installed library.
`import "@std/io.jhp" as io` loads [std/io.jhp](std/io.jhp) and makes
`io.println` available in the importing module. Use `jihoop doc modules`
for [visibility, aliases and re-exports](../docs/modules.md).

`import std` and `import libjihoop` each select the library's `mod.jhp`.
The [portable root](std/mod.jhp) exposes `std.io` and its siblings.
The [runtime root](libjihoop/mod.jhp) separates the target platform from
startup code. A dotted import like `import std.io` loads that file and
its own dependencies.

[`jihoop cc`](../docs/c.md) uses the bundled [C headers](libjihoop/include/)
and a [small runtime](libjihoop/c.jhp) built on the same platform interfaces as Jihoop programs.
Use `import "stdlib.h" as c` to call `c.strtol` directly from Jihoop.
The [example](../examples/c_import.jhp) prints a number and its unit.
For the available declarations, run `jihoop translate-c stdlib.h`.

| Root | Contents |
| --- | --- |
| [`@std`](std/) | Portable [I/O](std/io.jhp), [bytes](std/bytes.jhp), [arenas](std/arena.jhp), [heap objects](std/heap.jhp), [Option](std/option.jhp) and [Result](std/result.jhp) |
| [`@libjihoop`](libjihoop/) | [Process startup](libjihoop/crt.jhp), [target selection](libjihoop/platform.jhp), [Linux](libjihoop/linux.jhp), [Jihoox](libjihoop/platform.jihoox.jhp), [macOS](libjihoop/macos.jhp), [Windows](libjihoop/windows.jhp), [UEFI](libjihoop/uefi.jhp) and [WASI](libjihoop/platform.wasm32.jhp) operations |

[Slice helpers](std/slice.jhp), [arena vectors](std/vec.jhp),
[byte strings](std/string.jhp) and [hash maps](std/hashmap.jhp) are available
through `import std`. Import [std.sort](std/sort.jhp) separately for generic
heapsort and verified integer algorithms. See the [collection example](../docs/api.md#slices-and-collections).

Use [std.regex](std/regex.jhp) to match UTF-8 text and return byte ranges,
[std.date](std/date.jhp) to work with Gregorian dates and fixed UTC offsets,
and [std.bigint](std/bigint.jhp) for signed and unsigned integers beyond
64 bits. All three work on Linux, macOS, Windows, Jihoox and WASI. Try the
[ticket](../examples/script/regex.jhp), [appointment](../examples/script/date.jhp)
and [subset count](../examples/script/bigint.jhp) examples.

Use [std.package](std/package.jhp) in [project.jhp](../docs/project.md) and
[std.testing](std/testing.jhp) for [test cases](../docs/testing.md).
On a native host, import [std.task](std/task.jhp), [std.build](std/build.jhp)
or [std.ci](std/ci.jhp) directly. The [task guide](../docs/tasks.md) shows
how to run commands with literal arguments and test their output.

Use `import std.verified as verified` for opt-in [checked collections](std/verified.jhp).
The [guide](../docs/separation.md) explains ownership, the strict BST
precondition and how to check exported resource and arithmetic witnesses.

For [functor laws](../docs/functors.md), import
[`std.verified.functor`](std/verified/functor.jhp) directly. The pure
[`Maybe` and `List` models](std/verified/functor_models.jhp) supply
checked instances for composing maps and lifting equivalences.

[Balanced sets](std/verified/balanced.jhp) and the [four-slot map](std/verified/hashmap.jhp)
have separate [finite model checks](../docs/pcc.md) with `out/jproof --collections`.

Use `import "@std/prelude.jhp" *` for the common I/O, numeric, arena,
byte string, Option and Result helpers. [Numbers](std/number.jhp)
include decimal formatting for floats and full-range unsigned integers.
Import [file](std/file.jhp), [utf8](std/utf8.jhp) and [env](std/env.jhp)
directly or use their namespaces under `std`.
On Linux, macOS and Windows, import [ffi](std/ffi.jhp), [directory](std/directory.jhp)
and [atomic](std/atomic.jhp) separately. Use [process](std/process.jhp),
[path](std/path.jhp) and [time](std/time.jhp) to [run a command](../docs/targets.md#native-processes-and-paths).
See [native threads and terminals](../docs/targets.md#native-threads-and-terminals)
for the lifetime rules of [thread](std/thread.jhp) and [terminal](std/terminal.jhp).
Linux also provides [Unix sockets](libjihoop/socket.jhp) through `import libjihoop.socket`.

Use [byte string comparisons](std/bytes.jhp) for NUL-terminated strings.
[Buffer operations](std/arena.jhp) append strings and integers or borrow a
NUL-terminated view of the bytes. See [strings and buffers](../docs/language.md#building-strings).
Read [file metadata](libjihoop/file.jhp) with `platform.os_file_info`.
On Linux, Jihoox and macOS, `platform.os_set_permissions(fd, 0o640)` changes access bits on
an open file.
See [files and directories](../docs/targets.md#files-and-directories) for
error handling, link resolution and directory entry lifetimes.

The [libmath package](https://jihoop-lang.github.io/libmath/docs/math/)
provides mathematical structures and proofs as a Git dependency.

On Linux and [Jihoox](../docs/targets.md#x86-64-jihoox) the compiler carries the startup code, termination and the raw
system call interface. Even a standalone compiler can build a program
with only `main`. A [custom Linux entry](../examples/native/start.jhp) can
read the initial stack. A [custom Jihoox entry](../docs/targets.md#x86-64-jihoox)
can take a pointer to [`Launch`](libjihoop/jihoox.jhp).
The Linux wrappers use [x86-64](libjihoop/numbers.jhp) or
[AArch64](libjihoop/numbers.aarch64.jhp) constants. Raw failures are
negative Linux error numbers. The compiler links reachable definitions
from source. No separate archive, external assembler or C runtime is
required.

JX64 programs use [Jihoox service numbers](libjihoop/jihoox.jhp).
Use [`libjihoop.kernel`](libjihoop/kernel.jihoox.jhp) to query the
current process with `kernel.services()` or inspect a program with
`kernel.inspect(path)`. The [JX64 reader](libjihoop/jx.jhp) also works
on other targets when the file bytes are already in memory.
Use `std.thread.cpu_count()` for the calling thread's available CPUs and
`std.thread.current_cpu()` for its current CPU. `std.process` uses the
[Jihoox spawn call](libjihoop/jihoox.jhp) to launch a child with its own
arguments, environment, working directory and standard streams.

[Native startup on macOS and Windows](libjihoop/desktop.jhp) converts the
host's arguments and environment into the same pointer vectors. Use
`import libjihoop.platform as os` for the file, I/O and memory interfaces.
`os.HOST_TARGET` is the target of the program. Compare it with the named
constants in [libjihoop.target](libjihoop/target.jhp). For separate source
implementations use siblings such as `.jihoox.jhp`, `.macos.jhp` or `.windows.jhp`.

Use relative imports within a library so it also works in a dependency
checkout. `JIHOOP_LIB` selects the directory containing both roots.
[Package aliases](../docs/packages.md) can pin a different copy of a library
except for the reserved `std` alias.
