# A Jihoop translator that translates itself

[Korean](README.ko.md) · [Checked effects](../../../docs/checked.md)

[translate.jihoop](translate.jihoop) emits C for the small part of Jihoop it
uses. First build it with `out/jihoop`. Give that executable its own source,
then use `cc` to build a standalone translator from the generated C. The
standalone translator handles [sum.jihoop](sum.jihoop), a loop that adds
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
    src=examples/checked/translator
    work=$(mktemp -d out/translator.XXXXXXXX)

    out/jihoop check --offline "$src/translate.jihoop"
    out/jihoop build --offline -O3 "$src/translate.jihoop" -o "$work/native"
    printf '%s\n' "$src/translate.jihoop" | "$work/native" > "$work/translator.c"
    cc -std=gnu11 -O2 -Iexamples/checked/translator "$work/translator.c" -o "$work/translator"

    out/jihoop check --offline "$src/sum.jihoop"
    printf '%s\n' "$src/sum.jihoop" | "$work/translator" > "$work/sum.c"
    cc -std=gnu11 -O2 -Iexamples/checked/translator "$work/sum.c" -o "$work/sum"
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
or guarantee that arbitrary Jihoop programs translate correctly. The full
Jihoop compiler still needs the bundled seed.
