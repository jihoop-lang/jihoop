# jihoop libraries

Each directory directly under `lib/` is an installed library.
`import "@std/io.jhp" as io` loads [std/io.jhp](std/io.jhp) and makes
`io.println` available in the importing module. Use `jihoop doc modules`
for [visibility, aliases and re-exports](../docs/modules.md).

`import std`, `import libmath` and `import libjihoop` each select the
library's `mod.jhp`. The [portable root](std/mod.jhp) exposes `std.io`
and its siblings. The [math root](libmath/mod.jhp) groups foundations,
data, algebra, category theory and topology. The [runtime root](libjihoop/mod.jhp)
separates the target platform from startup code. A dotted import like
`import libmath.data.nat` loads that file and its own dependencies.

| Root | Contents |
| --- | --- |
| [`@std`](std/) | Portable [I/O](std/io.jhp), [bytes](std/bytes.jhp), [arenas](std/arena.jhp), [Option](std/option.jhp) and [Result](std/result.jhp) |
| [`@libmath`](libmath/) | [Foundations](libmath/foundations.jhp), [data](libmath/data.jhp), [cardinals](libmath/cardinal.jhp), [algebra](libmath/algebra.jhp), [geometry](libmath/geometry.jhp), [derived geometry](libmath/derived.jhp), [topology](libmath/topology.jhp) and [categories](libmath/category.jhp) |
| [`@libjihoop`](libjihoop/) | [Process startup](libjihoop/crt.jhp), [target selection](libjihoop/platform.jhp), [Linux](libjihoop/linux.jhp) and [WASI](libjihoop/platform.wasm32.jhp) operations |

Use `import "@std/prelude.jhp" *` to open the whole portable interface.
On Linux, import [thread](std/thread.jhp), [atomic](std/atomic.jhp) and
[terminal](std/terminal.jhp) separately. See [native threads and terminals](../docs/targets.md#threads-and-terminals-on-linux)
for the lifetime rules and an example.
For smaller proof dependencies, import a file like
`@libmath/algebra/group.jhp`. See [the mathematics guide](../docs/math.md)
or run `jihoop doc math`.

On Linux the compiler carries the startup code, termination and the raw
system call interface. Even a standalone compiler can build a program
with only `main`. Applications can [supply their own entry point](../examples/native/start.jhp).
The Linux wrappers use [x86-64](libjihoop/numbers.jhp) or
[AArch64](libjihoop/numbers.aarch64.jhp) constants. Raw failures are
negative Linux error numbers. The compiler links reachable definitions
from source. No separate archive, external assembler or C runtime is
required.

Use relative imports within a library so it also works in a dependency
checkout. `JIHOOP_LIB` selects the directory containing the three roots.
[Package aliases](../docs/packages.md) can pin a different copy of a library
except for the reserved `std` alias.
