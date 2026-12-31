# An Aleph translator that translates itself

[Korean](README.ko.md) · [Aleph guide](../../../docs/aleph.md)

[translate.aleph](translate.aleph) emits C for the small part of Aleph it
uses. First build it with `out/jihoop`. Give that executable its own source,
then use `cc` to build a standalone translator from the generated C. The
standalone translator handles [sum.aleph](sum.aleph), a loop that adds
1 through 9. The final program prints `45`.

## Run the experiment

From the repository root on Linux, run `./bootstrap/stage1` if you need
`out/jihoop`. Use a C compiler with GNU C11 support. The translator reads a
**source file path** as one line on standard input and writes C to standard
output. Use trusted inputs, check each file with `out/jihoop` first and stop
on any error. Failed translation can leave partial C output.

```sh
(
    set -eu
    src=examples/aleph/bootstrap
    work=$(mktemp -d out/aleph-boot.XXXXXXXX)

    out/jihoop check --offline "$src/translate.aleph"
    out/jihoop build --offline -O3 "$src/translate.aleph" -o "$work/native"
    printf '%s\n' "$src/translate.aleph" | "$work/native" > "$work/translator.c"
    cc -std=gnu11 -O2 -Iexamples/aleph/bootstrap "$work/translator.c" -o "$work/translator"

    out/jihoop check --offline "$src/sum.aleph"
    printf '%s\n' "$src/sum.aleph" | "$work/translator" > "$work/sum.c"
    cc -std=gnu11 -O2 -Iexamples/aleph/bootstrap "$work/sum.c" -o "$work/sum"
    "$work/sum"
)
```

## Scope

Keep definitions in a single file, with each signature on one line and
helpers before callers. The examples use `u64`, `Bool`, strings, direct
calls, `let`, `var`, `if` and `while`. The [C runtime](runtime.h) gives
`&mut Bytes` parameters read-only views of input bytes. Generated C uses
static assertions to check that the caller allows each direct call's
effects.

The standalone translator has no cubical kernel. It cannot check proofs
or guarantee that arbitrary Aleph programs translate correctly. The full
Jihoop compiler still needs the bundled seed.
