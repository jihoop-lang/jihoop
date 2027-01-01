# Call a Jihoop function from C or C++

[한국어](abi.ko.md) · [Targets](targets.md) · [Stack bounds](stack.md) · [Link tests](../tests/formats/README.md)

The [lamp](../examples/kernel/lamp.jhl) can run as a program and boot as
a kernel. A C program can also call just its `light` and `sample` functions.
Each object contains its own helpers and constants. It needs no Jihoop
runtime, heap, startup code or global initialization.

## Link two functions

Run from a source checkout with the [compiler built](bootstrap.md).
The native host compiler links a small caller against both exports.

```sh
work=$(mktemp -d out/lamp.XXXXXXXX)
for name in light sample; do
    out/jihoop object --entry "$name" -o "$work/$name.o" examples/kernel/lamp.jhl
    out/jihoop header --entry "$name" -o "$work/$name.h" examples/kernel/lamp.jhl
done
cat >"$work/use.c" <<'C'
#include "light.h"
#include "sample.h"
#include <stdio.h>

int main(void) {
    const unsigned char buttons[] = {'1', '0', '1'};
    if (jihoop_light(1, 1, 1) != 1) return 1;
    uint64_t state = 0;
    for (;;) {
        struct JhlPair_jihoop_sample step =
            jihoop_sample(buttons, sizeof buttons, state);
        if (step.second == 256) return 0;
        if (step.second > 255 || putchar((int)step.second) == EOF) return 2;
        state = step.first;
    }
}
C
cc -std=c11 -O2 "$work/use.c" "$work/light.o" "$work/sample.o" -o "$work/use"
"$work/use"
```

The caller prints `##.` and a newline, exactly like `printf 101 | out/jihoop
run --entry replay examples/kernel/lamp.jhl`. The first member is the next
state and the second is the output action. `256` means the task has finished.

## Contract

- The default function is `main` and the default C symbol is `jihoop_main`.
  With `--entry NAME` the symbol is `jihoop_NAME`. Link each symbol once.
  Use a distinct unqualified name for each export. Mach-O adds its usual
  leading underscore at the object-file level.
- `header` checks that the same target can produce the object. Use the same
  source, options and `--target` for both. A declaration is emitted only
  after compiling and checking the selected code.
- Pass at most six `U64` or `Bool` arguments. Alternatively pass a leading
  `Bytes` followed by up to four words. At the C boundary all scalar words
  are `uint64_t`. A zero Boolean means false and every other value means true.
  The adapter converts true to 1 before the call.
- A `Bytes` argument is a `const unsigned char *` and a `uint64_t` byte
  count. The caller keeps that many bytes readable and unchanged for the
  duration of the call. Null is valid only with a count of zero.
- Return a single word or a record of two words. The header names its
  members `first` and `second` in declaration order. Boolean results are
  0 or 1. Compile the caller with the target's ordinary C ABI and default
  struct layout. The header includes C++ linkage guards.
- [Resource checks](stack.md) include reachable internal functions and
  exclude the external ABI adapter. A function with no heap allocation
  can still use an unbounded amount of stack. Add `verify` with a stack
  limit for a checked upper bound.
