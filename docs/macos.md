# Jihoop on Apple Silicon

[한국어](macos.ko.md) · [All targets](targets.md)

The target `aarch64-macos` produces native arm64 Mach-O files for macOS 11
and later. `macos`, `arm64-macos` and `aarch64-apple-darwin` select the same
target. The emitter runs on any [supported host](targets.md). It needs
neither an Apple SDK nor an external linker to build an executable.

## Build and check a compiler

Run these commands in a POSIX shell at the repository root with Jihoop
0.32 in `out/jihoop`. Choose fresh output names. The compiler refuses to
replace a file. `build selfhost` builds Jihoop from [compiler](../compiler/).
The second command builds a [closure example](../examples/closure.jhl).

```sh
out/jihoop build selfhost --target aarch64-macos -o out/jihoop-mac
out/jihoop build --target aarch64-macos -o out/hello-mac examples/closure.jhl
out/jihoop build -o out/check-macos -- compiler/common.jhl compiler/macsign.jhl tests/formats/macos_image.jhl
out/check-macos < out/jihoop-mac
out/check-macos < out/hello-mac
```

Build the [host-side checker](../tests/formats/macos_image.jhl) with an explicit
source list after `--`. It inspects load commands, segment permissions
and imports, tests SHA-256 against known answers and verifies each 4 KiB
page against the code directory. Segment boundaries follow the 16 KiB
mapping granularity of Apple Silicon. A successful check exits silently.

On an Apple Silicon Mac, use the same checkout and run the following
checks. The example prints `42`. With identical compiler sources, the second
compiler should compare byte for byte with the first.

```sh
codesign --verify --strict --verbose out/jihoop-mac
codesign --verify --strict --verbose out/hello-mac
otool -L out/jihoop-mac
out/hello-mac
out/jihoop-mac run examples/closure.jhl
out/jihoop-mac build selfhost -o out/jihoop-next
cmp out/jihoop-mac out/jihoop-next
```

Each executable is position independent. The system loader `dyld` binds
`libSystem` functions through writable data slots. Code pages are read-only
and executable. The compiler writes a deterministic ad hoc signature for
local integrity. This carries no developer identity or notarization.
System policy still controls whether downloaded programs may run.

## Link a freestanding object

The [ring reader](../examples/object_pair.jhl) takes an immutable byte range
and a cursor. Its two-word result contains the next cursor and the byte at
the old cursor. A value of 256 indicates an invalid position. Both
`prove` and `object` follow the entry's imports automatically. The checker
from the previous section also accepts objects.

```sh
out/jihoop prove examples/object_pair.jhl
out/jihoop object --target aarch64-macos -o out/ring.o examples/object_pair.jhl
out/check-macos object < out/ring.o
```

See [named exports and headers](abi.md). The example below uses the default `main` entry.

The object exports the C symbol `jihoop_main` (`_jihoop_main` in Mach-O).
It has no undefined symbols, loader, allocator or relocations. Its local
call table, instructions and literals stay together in one section. Link a
caller on macOS with the command line tools installed.

```sh
clang -arch arm64 -Wl,-dead_strip out/ring.o -x c - -o out/read-ring <<'C'
#include <stdint.h>
struct sample { uint64_t next, value; };
extern struct sample jihoop_main(const unsigned char *, uint64_t, uint64_t);

int main(void) {
    const unsigned char bytes[] = {65, 255};
    struct sample s = jihoop_main(bytes, sizeof bytes, 1);
    struct sample empty = jihoop_main(0, 0, 0);
    return s.next != 0 || s.value != 255 ||
           empty.next != 0 || empty.value != 256;
}
C
out/read-ring
```

The caller exits with status 0 on success. An entry takes up to six
`U64` or `Bool` arguments or a leading `Bytes` followed by up to four such words.
Pass `Bytes` as a pointer and a `uint64_t` length. Keep the range readable
and unchanged until the call returns. A null pointer is valid at length
zero. Return one word or a record of two `U64` or `Bool` fields. Each field
occupies one `uint64_t`, with 0 or 1 for a Boolean. The wrapper preserves
the frame record, stack alignment and callee-saved registers and leaves
the platform register X18 untouched.

## Process behavior

Batch programs, named-file programs, byte streams and [tools](tool.md) share
the same runtime services. The machine ID is `0x100000c`.
Paths and OS arguments may contain spaces and non-ASCII bytes. Embedded
NUL ends the process with status 2 before that path or argument reaches
the OS.

`run` writes the finished image to a fresh file under `/tmp`, marks it
executable for its owner and closes it. `posix_spawn` receives the argument
vector, environment and standard streams directly. The parent unlinks
the temporary path before waiting and returns the child's status, or
128 plus the signal number. If local policy prevents launch, use
`build -o NEW` on an executable volume.
