# Compiling C

`jihoop cc` compiles an experimental subset of C for Linux and WASI.
The [C front end](../compiler/c/driver.jhp) lowers source to Jihoop Core.
The same optimizer and backends build both languages. You can compile
with just jihoop and its libraries, even with an empty `PATH`.

## Build and run

From a checkout, run `jbuild build` once. With an installed compiler,
replace `out/jihoop` with `jihoop`. Save this as `hello.c` or use the
[example in the repository](../examples/c/hello.c).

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

Each program prints `Hello, Jihoop!`. Use `int main(void)` when you do not
need arguments. Falling off the end of `main` returns zero. `run` forwards
arguments after `--` and returns the program's exit status on native Linux.

| Option | Effect |
| --- | --- |
| `-o FILE` | Write the executable or Wasm module. The default for `cc` is `a.out`. |
| `--target ARCH` | Select `x86_64`, `aarch64` or `wasm32`. Defaults to the compiler's host. |
| `-O0`, `-O3` | Use the default unoptimized build or the [shared optimizer](optimization.md). |
| `-I DIR` | Add a header directory. Repeat to search more directories in order. |
| `-D NAME`, `-D NAME=VALUE` | Define a macro in each C file. A bare name expands to `1`. |
| `-U NAME` | Undefine a macro. Definitions and removals take effect in command-line order. |
| `-fsyntax-only` | Check declarations and bodies without requiring `main` or external definitions. |
| `-c` | Compile one C file to a position-independent Linux ELF64 object. |

`-Iinclude` and `-DCOUNT=4` also work. Pure C builds skip the project
manifest. `build`, `check`, `run` and `emit-core` accept C files too.
For `build` with explicit sources, supply `-o`. Use `check` for a C library
and `emit-core` to inspect a complete program.

## Share functions across source files

Pass all `.c` files in one command. Each has its own macros and file-local
`static` names. Put matching prototypes and `extern` declarations in a
shared header. A quoted include searches beside the including file first.
Both quote and angle forms search `-I` directories, then the
[bundled headers](../lib/libjihoop/include/). Host system directories are
never added automatically.

A single `.jhp` entry can call C functions with external linkage by name.
The compiler checks calls against their C signatures. In this example,
[arithmetic.c](../examples/c/arithmetic.c) defines `int gcd(int, int)`.
[main.jhp](../examples/c/main.jhp) widens its `i32` result for printing.

```text
import std.io

fn main() {
    io.print_int(gcd(84, 126) as i64)
    io.println("")
}
```

```sh
out/jihoop cc -fsyntax-only examples/c/arithmetic.c
out/jihoop run examples/c/main.jhp examples/c/arithmetic.c
out/jihoop emit-core examples/c/main.jhp examples/c/arithmetic.c
```

The program prints `42`. Only the entry module receives the C functions.
At this boundary `char *`, `const char *` and `void *` appear as `*u8`.
Jihoop pointers do not preserve the pointed-to `const` qualifier. Treat
returned pointers to const data as read-only. C code still checks `const`.
Compiled sources use Jihoop's internal calling convention. To call an
existing shared library on Linux, use [std.ffi](targets.md#calling-c-on-linux).

## Use an object in another C build

`jihoop cc -c` emits a relocatable object for `x86_64` or `aarch64`. Without
`-o`, `src/math.c` produces `math.o` in the current directory. The output
is position-independent by default and accepts `-fPIC`. To try the object
with your host C library, compile it with jihoop and link it with the
system C driver.

```sh
out/jihoop cc -c -O3 examples/c/hello.c -o out/hello-c.o
cc out/hello-c.o -o out/linked-c
out/linked-c Jihoop
```

This also prints `Hello, Jihoop!`. The object provides `main` and references
`printf`. The final link supplies startup and library functions. External
functions and function pointers use the platform C ABI. Use scalars and
pointers at that boundary and pass records by pointer. Calls through
external variadic prototypes apply the default argument promotions.

Use `jbuild test cc-objects/native cc-objects/shared` for native links and
callbacks. `jbuild test cc-objects/aarch64` needs the AArch64 GNU assembler
and linker (`AARCH64_AS` and `AARCH64_LD`) and QEMU on other hosts.

## Language and library

- The preprocessor supports `#include`, `#pragma once`, object and function
  macros, `#undef`, the `#if` family, `defined` and `#error`. `__FILE__` and
  `__LINE__` expand at the use site. The compiler defines
  `__JIHOOP__`, `__SIZEOF_POINTER__` and the target macros `__wasm32__`
  or `__linux__` with `__x86_64__` or `__aarch64__`.
- Plain `char` is unsigned. `short`, `int` and `long long` have 16, 32 and
  64 bits. `long` and pointers have 64 bits on Linux and 32 bits on WASI.
  `float` and `double` have 32 and 64 bits.
- Try fixed arrays, pointers, `struct`, `union`, `enum`, `typedef`,
  function pointers, recursion, globals, block statics and
  [designated initializers](../tests/c/initialize.c) such as `int a[] = {[2] = 42};`.
  Loops, `switch`, short-circuit operators, `sizeof`, `_Alignof` and
  `_Static_assert` are supported.
- `stdbool.h`, `stddef.h`, `stdint.h`, `limits.h` and `inttypes.h` provide
  common types and macros. `stdio.h`, `string.h` and `stdlib.h` expose
  [unbuffered I/O, byte operations and allocation](../lib/libjihoop/c.jhp).
  Allocations use individual mappings with a 1 GiB payload limit.
- The standalone `printf` checks a literal format at compile time. Use `%%`, `%s`, `%c`,
  `%d`, `%i`, `%u`, `%o`, `%x` or `%X`. Integers also accept `l`, `ll` or
  `z`. Supply the matching promoted type for each conversion.

## Limits

This is a source compiler for small programs. The headers cover part of
the C library. Variable-length arrays, bit-fields, user-defined variadic
functions, token pasting, stringification and assembly are outside this
subset. Jihoop can write `.o` files but cannot consume `.o` or `.a` inputs.
C pointer arithmetic and memory accesses are unchecked.
The verification and incremental checking
options for jihoop are unavailable with C inputs.
