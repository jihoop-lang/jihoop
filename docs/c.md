# Compiling C

Jihoop can import a C header, compile C and Jihoop sources together, or
build a program entirely in C. The [C front end](../compiler/c/driver.jhp)
lowers a subset of C to Jihoop Core. Both languages use the same
[optimizer](optimization.md) and backends. Source builds work on Linux x86-64
and AArch64, [Jihoox x86-64](targets.md#x86-64-jihoox), macOS arm64, Windows x64
and WASI. Linux and Jihoox also support ELF objects and static libraries.
These builds need only jihoop and its libraries.

From a checkout, run `./bootstrap/stage1` once. With an installed compiler, use
`jihoop` in place of `out/jihoop`. Run commands from the repository root.

## Import a C header

Try [this program](../examples/c_import.jhp) in the
[playground](https://jihoop-lang.github.io/jihoop/?example=c_import#playground).
The base `0` tells `strtol` to recognize the hexadecimal prefix. It writes
a pointer to the remaining text into `rest`. The result is `42 ms`.

```jihoop run
import "stdlib.h" as c
import "stdio.h" { printf }

fn main() -> i64 {
    let text = "0x2a ms"
    var rest: *u8 = null
    let value = c.strtol(text, &rest, 0)
    if rest == text { return 1 }
    printf("%ld%s\n", value, rest)
    0
}
```

The compiler reads the [bundled declaration](../lib/libjihoop/include/stdlib.h)
of `strtol`. Its C `long` result is `i64` on Linux, Jihoox and macOS and `i32`
on Windows and WASI.
The `%ld` conversion in `printf` expects that target's `long`.
Change `0x2a` to `0x10` and the same program prints `16 ms`.

A local header works the same way. In [main.jhp](../examples/c/main.jhp),
`c.gcd` gets its signature from [arithmetic.h](../examples/c/arithmetic.h).
Supply [arithmetic.c](../examples/c/arithmetic.c) when linking.

```text
import std.io
import "arithmetic.h" as c

fn main() {
    io.print_int(c.gcd(84, 126) as i64)
    io.println("")
}
```

```sh
out/jihoop check examples/c/main.jhp
out/jihoop run examples/c/main.jhp examples/c/arithmetic.c
out/jihoop emit-core examples/c/main.jhp examples/c/arithmetic.c
```

`check` accepts a declaration by itself. `run` prints `42`. Omitting the
definition from `run` gives an undefined function error. A header with
its own implementation can run directly. The [JSON example](../examples/c/json/main.jhp)
imports the unmodified [jsmn 1.1.0 header](https://github.com/zserge/jsmn/blob/v1.1.0/jsmn.h)
([MIT license](../examples/c/json/jsmn.h)). It uses a fixed array of 32
tokens and prints the first value in a nonempty object. Try enabling the
parser's optional parent links. The imported token layout changes with it.

```sh
out/jihoop run examples/c/json/main.jhp -- '{"answer":42}'
out/jihoop run -O3 -DJSMN_PARENT_LINKS examples/c/json/main.jhp -- '{"text":"Hello"}'
```

The two results are `42` and `Hello`. A header import has its own macro
state. Import the same file under different names or
[re-export](modules.md) selected declarations with
`pub import "arithmetic.h" { gcd as divisor }`. For a
[package dependency](packages.md) named `math`, use a path such as
`import "@math/include/double.h" { twice }`. Pass the same `-I`, `-D`,
`-U` and target settings when compiling the implementation separately.

## Inspect or edit the interface

`translate-c` lists the available names in a Jihoop module. Comments show
the target's types and constant values. Edit the list to hide or rename
entries. The generated `pub import` reads the original header at compile
time, so keep it available. With `-o`, local imports are relative to the
output file. Standard headers retain their short names. Standard output
uses just the header name, suitable for saving beside the header.

```sh
out/jihoop translate-c --target wasm32 stddef.h
out/jihoop translate-c examples/c/arithmetic.h -o out/arithmetic.jhp
out/jihoop check --lib out/arithmetic.jhp
```

| C declaration | Jihoop view |
| --- | --- |
| `int`, `unsigned int`, `float`, `double` | `i32`, `u32`, `f32`, `f64` |
| `size_t` | `u64` on native targets and `u32` on WASI |
| `char *`, `const char *`, `void *` | `*u8`. Treat data reached through a C pointer to const as read-only. |
| `typedef`, tagged structs and unions | Named types with the C field layout. Pass opaque records by pointer. |
| Enum members and simple integer or string macros | Constants such as `json.JSMN_OBJECT`. Function-like macros expand in C. |
| `extern` objects | Shared storage. A const object rejects assignments. |
| Function prototypes and `static inline` functions | Typed functions. Use a direct call with a literal format for `printf`, `fprintf`, `snprintf` and `sprintf`. |

C declarations must agree on the integer type as well as its width. For
example, `long` and `long long` both map to `i64` on Linux, but a prototype
using one and a definition using the other conflict. Likewise, `char` and
`unsigned char` are separate C types that both map to `u8`.

See [bridge.h](../tests/c/bridge.h) and [bridge.jhp](../tests/c/bridge.jhp)
for a recursive record, union, callback and integer macro used as an array
bound. When a program imports no C headers, its Jihoop entry module can
also call external definitions from the supplied C sources by bare name.
Once you import a header, use its namespace or select names explicitly.

## Call Jihoop from C

A C prototype can resolve to a matching `pub fn` in the Jihoop entry
module. Define `main` in one language. In [shop.c](../examples/c/shop.c),
C passes an `Item` and a discount callback to [quote.jhp](../examples/c/quote.jhp).
The Jihoop function calls back into C to validate the name and applies the
discount. Both sides read [quote.h](../examples/c/quote.h).

```text
import "quote.h" as c
import "string.h" as text

fn valid(name: *u8) -> bool {
    name != null && text.strlen(name) > 0 && c.valid_name(name) != 0
}

pub fn quote(item: *c.Item, apply: c.Discount) -> f64 {
    if !valid(item.name) { return -1.0 }
    apply((item.count as f64) * (item.price as f64))
}
```

```sh
out/jihoop run examples/c/shop.c examples/c/quote.jhp
out/jihoop build --target wasm32 examples/c/shop.c examples/c/quote.jhp -o out/shop.wasm
node scripts/wasi.cjs out/shop.wasm
```

Both commands that run the program print `Tea: 42.00`. When compiling
sources together, a C function pointer uses Jihoop's `fn` calling
convention. For Linux and Jihoox object builds and links that include `.o` or `.a`
inputs, the imported type becomes [`cfn`](targets.md#calling-c-on-linux).
Use `c_callback(read)` to pass a concrete Jihoop function in that case.
Using the typedef `c.Discount` lets the example receive either kind.

## Build and link a static library

On Linux and Jihoox, `build -c` exports concrete public functions defined in the
Jihoop entry module. `cc -c` compiles one C file. Both produce
position-independent ELF64 objects without startup code. At the native
C ABI boundary use scalars and pointers, passing records by pointer.

```sh
out/jihoop build -c -O3 examples/c/quote.jhp -o out/quote.o
out/jihoop ar rcs out/libquote.a out/quote.o
out/jihoop ar t out/libquote.a
out/jihoop run examples/c/shop.c -Lout -lquote
out/jihoop cc -c examples/c/arithmetic.c -o out/gcd.o
out/jihoop run examples/c/main.jhp out/gcd.o
```

This lists `quote.o` and prints `Tea: 42.00` and `42`. `ar rcs` builds a
deterministic indexed archive. A member with the same file name replaces
the previous one. Use one target per archive. The linker loads members as
symbols are needed. Supply the archive path directly or use `-L DIR -l NAME`
to search for `libNAME.a` in the specified directories, in order.

To use the host C library, the system C driver can also link these objects
or archives. This optional example uses `cc` on the host.

```sh
cc examples/c/shop.c out/libquote.a -o out/host-shop
out/host-shop
```

Jihoop also accepts compatible objects made by another compiler. The
[built-in linker](../compiler/tinyasm/link.jhp) supports a subset of
little-endian ELF64 relocations on x86-64 and AArch64. It supplies startup
and the bundled C functions. It does not search for system libraries.
Use [std.ffi](targets.md#calling-c-on-linux) to open an existing shared
library on Linux. On [macOS and Windows](targets.md#macos-and-windows),
use the same API with a system library or DLL.

## Compile a standalone C program

Save this as `hello.c` or use the [included example](../examples/c/hello.c).

```c
#include <stdio.h>

int main(int argc, char **argv) {
    const char *name = argc > 1 ? argv[1] : "world";
    printf("Hello, %s!\n", name);
    return 0;
}
```

```sh
out/jihoop cc examples/c/hello.c -o out/hello-c
out/hello-c Jihoop
out/jihoop run examples/c/hello.c -- Jihoop
out/jihoop cc -O3 --target wasm32 examples/c/hello.c -o out/hello-c.wasm
node scripts/wasi.cjs out/hello-c.wasm Jihoop
```

All three runs print `Hello, Jihoop!`. Use `int main(void)` when you do
not need arguments. Falling off the end of `main` returns zero. Native
`run` forwards arguments after `--` and returns the program's exit status.
Pass multiple `.c` files together. Each keeps its own macros and file-local
`static` names. Pure C builds skip the project manifest.

## Select an expression by type

Use C11 `_Generic` to choose a function before calling it. Save this as
`scale.c` and run `out/jihoop run scale.c`. It prints `42 2.5` and exits
with status zero.

```c
#include <stdio.h>

static int twice(int x) { return 2 * x; }
static double twice_real(double x) { return 2.0 * x; }
#define SCALE(x) _Generic((x), double: twice_real, default: twice)(x)

int main(void) {
    int n = 21;
    printf("%d %.1f\n", SCALE(n++), SCALE(1.25));
    return n == 22 ? 0 : 1;
}
```

The controlling expression supplies a type without running. Only the
argument to `twice` increments `n`. Arrays and functions decay to pointers.
The match drops top-level `const` and keeps qualifiers on the pointee.
For example, `const char text[]` matches `const char *`. A `short` variable
matches `short` without promotion to `int`.

Each association needs a distinct complete object type. A single
`default` may appear anywhere. The compiler checks every expression and
emits only the selected one. You can [assign through a selected variable
or inspect a selected array's size](../tests/c/generic.c).

## Options and projects

| Option | Effect |
| --- | --- |
| `-o FILE` | Choose the output path. `cc` defaults to `a.exe` for Windows and `a.out` elsewhere. `cc -c src/math.c` writes `math.o`. |
| `--target ARCH` | Select `x86_64`, `aarch64`, `jihoox`, `macos`, `windows` or `wasm32`. The compiler defaults to its host. |
| `-O0`, `-O3` | Keep stable frame locations for named variables by default, or optimize Core with `-O3`. |
| `-g` | Add function names and source lines to a [Linux or Jihoox executable](compiler.md#debug-a-linux-executable) or [WASI module](compiler.md#debug-a-wasi-module). At `-O0` a compatible debugger can also display named parameters and automatic variables. |
| `-I DIR` | Search after the local directory for quoted includes and before the bundled headers. |
| `-D NAME`, `-D NAME=VALUE`, `-U NAME` | Define or remove macros in command-line order. A bare definition expands to `1`. |
| `-std=c99`, `-std=c11`, `-std=c17` | Set C feature macros, including `__STDC_VERSION__`. The default is C11. All three use the same language subset. |
| `cc -E` | Print expanded tokens for one `.c` or `.h` file, or save them with `-o`. |
| `cc -fsyntax-only` | Check declarations and bodies without requiring `main` or external definitions. |
| `-c`, `-fPIC` | Emit a Linux or Jihoox object. Position-independent code is the default for objects. |
| `--project` | Use the manifest's Jihoop entry alongside explicit C inputs. |

For `--target jihoox`, the preprocessor defines `__jihoox__`,
`__x86_64__` and `__LP64__`. It leaves `__linux__` undefined.

`-Iinclude` and `-DCOUNT=4` also work. Quoted includes and header
imports look beside their source file first. Angle includes start with
the `-I` directories. Both finish at the [bundled headers](../lib/libjihoop/include/).
To see the expanded input or run the [mixed project](../examples/c/build.jhp),
try these commands from the repository root.

```sh
out/jihoop cc -E examples/c/arithmetic.c
out/jihoop cc -fsyntax-only examples/c/arithmetic.c
(cd examples/c && ../../out/jihoop build --project -O3 arithmetic.c)
examples/c/out/gcd
out/jihoop -C examples/c build shop
```

## Build the bootstrap translator

With [jihoop-boot](https://github.com/jihoop-lang/jihoop-boot) beside this
checkout on Linux, build its original C sources together and translate
the compiler to C.

```sh
out/jihoop cc -std=c11 -O3 ../jihoop-boot/src/*.c -o out/jihoop-boot
out/jihoop-boot compiler/main.jhp > out/compiler.c
out/jihoop test cc-boot/translator
```

The optional test also builds the translator with a system C compiler
and compares the generated C byte for byte. This checks C compatibility.
For [independent seed verification](bootstrap.md#independent-seed-comparison),
keep Jihoop out of the initial build and run the standalone verifier with
a trusted system compiler and the sources matching the candidates.

## Variadic functions and streams

In a source build, include `<stdarg.h>` to define a C function with at
least one fixed parameter followed by `...`. Pass the last named parameter
to `va_start`. Read promoted scalar arguments with `va_arg`, requesting
`int` for narrow integers and `double` for `float`. Match types yourself.
Use `va_copy` for a second pass and `va_end` for each list.
[This example](../tests/c/variadic.c) sizes a buffer with `vsnprintf` and
forwards a copy to a stream. Run `out/jihoop run tests/c/variadic.c` to
print `42 2.5 text` and exit with status 42.

The bundled runtime supports `vprintf`, `vfprintf` and `vsnprintf` with
runtime format strings. Direct `printf`-family calls require a literal
format. The source calling convention stores promoted arguments in Core
words. User-defined variadic functions and this `va_list` representation
are limited to source builds, without native object inputs. The `-c`
driver still accepts external variadic prototypes using the platform ABI.

On native targets, [file streams](../tests/c/streams.c) support `fopen`, `freopen`,
`fclose`, `fread`, `fwrite`, `fseek`, `ftell` and `rewind`. Use `wx` to avoid overwriting
a file. Output is unbuffered. Inspect status with `ferror` and `feof` and
reset it with `clearerr`. Linux and macOS provide `realpath(path, NULL)` and return a buffer
owned by the caller. Linux uses `/proc/self/fd`. Release the result with `free`.

On Linux and macOS, [`open_memstream(&data, &n)`](../tests/c/memstream.c)
creates a write-only stream. You can mix `fprintf`, `vfprintf`, `fputc`
and `fwrite`, seek to an earlier position to edit bytes or seek forward
to leave a zero-filled gap. After `fflush` or `fclose`, read the first `n`
bytes from `data`. A later write can move the buffer. The trailing zero
at the end of the stream is outside its contents. After closing the stream,
call `free(data)` when you finish reading it. The bundled allocator limits
a stream to 1 GiB including that zero. The independent Jihoop translator
uses this API to emit declarations before the functions that use them.

## Language and library limits

- The preprocessor supports includes, `#pragma once`, conditional directives,
  `#error`, object and function macros, `__VA_ARGS__`, `#` and `##`.
  A [macro](../tests/c/macros.c) can paste `0x` and `2A` to make `0x2A`.
  Numeric fragments keep their spelling through `cc -E` and stringification.
  Write `0xE + 28` with a space before `+`. Otherwise the preprocessor reads
  `0xE+28` as one token.
  Use `__FILE__`, `__LINE__`, `__JIHOOP__`, `__SIZEOF_POINTER__` and
  target macros such as `__aarch64__` and `__wasm32__`.
- Plain `char` is unsigned. `short`, `int` and `long long` have 16, 32 and
  64 bits. Linux, Jihoox and macOS use LP64. Windows x64 uses LLP64 with a 32-bit
  `long` and 64-bit pointers and `size_t`. WASI uses 32 bits for all three.
  Inspect `__SIZEOF_LONG__` and `__SIZEOF_POINTER__`. macOS defines
  `__APPLE__` and `__MACH__`, Windows defines `_WIN32` and `_WIN64`.
  Fixed arrays, [designated initializers](../tests/c/initialize.c),
  [compound literals](../tests/c/compound.c), `goto`, `switch`, `sizeof`,
  `_Alignof` and `_Static_assert` are supported.
- [Hexadecimal floating constants](../tests/c/hex_float.c) use a binary
  exponent. For example, `0x1.5p5` means 1.3125 times 2⁵, or 42. Append
  `f` or `F` to round directly to `float`. The default is `double`.
  Both use round to nearest, ties to even, including for subnormals.
- The [runtime](../lib/libjihoop/c.jhp) covers unbuffered I/O, memory and
  string operations, ASCII character classes, integer conversion and
  assertions. Integer conversions saturate and set `errno` to `ERANGE` on
  overflow. The runtime shares `errno` and stream status across translation
  units in a process. Standalone C source builds pool allocations of up to
  1024 bytes in 64 KiB mappings. Individual requests are limited to 1 GiB.
- Jihoop checks [formatted calls](../tests/c/print.jhp) against a literal
  format, as it does for C sources using the bundled runtime. Use
  `%%`, `%c`, `%s`, `%p`, `%d`, `%i`, `%u`, `%o`, `%x`,
  `%X`, `%f`, `%e`, `%g` and their uppercase floating variants. Floating
  precision is limited to 64. See [format.c](../tests/c/format.c) for
  flags, width and precision. Use `%d` for `i32`, `%lld` for `i64` and
  `%zu` for `size_t`. Object compilation applies default argument
  promotions to external variadic calls.
- C support is experimental. Variable-length arrays, bit-fields, inline
  assembly and variadic function pointers are outside the subset.
  Native links exclude TLS, constructors, thin archives and shared objects.
  C pointer arithmetic and memory accesses are unchecked. Verification
  and incremental checking options are unavailable with C inputs.
