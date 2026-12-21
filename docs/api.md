# Library reference

Search for a declaration by name, or choose a module below. Each module
lists its direct imports and public declarations. A `pub` next to an
import marks a [re-export](modules.md#publish-an-interface).
The source link beside each name opens the implementation at its first line.

A `*` for a module means all its public names. An alias such as `as io` in
[the standard library root](../lib/std/mod.jhp) exposes a namespace.

## Numbers, bytes and native code

- [`std.number`](../lib/std/number.jhp) formats `f32`, `f64` and `u64`.
  Reuse a `NumberBuffer` after consuming its previous string.
- [`std.file.read`](../lib/std/file.jhp) reads a regular file into an
  arena up to a byte limit. It returns null on error. Use the buffer's
  `len` for binary data. The extra zero byte is outside that length.
- [`std.utf8.decode`](../lib/std/utf8.jhp) reads one scalar from a
  pointer and a byte count. On malformed input it reports `valid = false`,
  U+FFFD and width 1. Empty input has width 0.
- [`std.env.get`](../lib/std/env.jhp) looks up a borrowed value in a
  null-terminated array of `NAME=value` pointers. On Linux pass
  `argv + argc + 1`. A missing name yields null. An empty value points
  to a zero byte.
- Linux programs can [load C functions](targets.md#calling-c-on-linux)
  with `std.ffi` and [send descriptors](targets.md#unix-sockets-and-shared-memory)
  with `libjihoop.socket`.

## Reading a declaration

Consider the type of `map` in [option.jhp](../lib/std/option.jhp).

```text
pub fn map(comptime T: type, comptime U: type, x: Option(T), comptime f: fn(T) -> U) -> Option(U)
```

The input holds a `T` and the output holds a `U`. Supply a function from
`T` to `U`. The compiler can infer both types from the value and function.
Here an integer becomes a Boolean.

```jihoop run
import "@std/io.jhp" { println }
import "@std/option.jhp" { None, Some, map, value_or }

fn positive(n: i64) -> bool { n > 0 }

fn main() {
    let answer = Some(42) |> map(positive) |> value_or(false)
    println(if answer { "yes" } else { "no" })
}
```

Try replacing `Some(42)` with `None`. The fallback now supplies the
answer. See [type and function arguments](language.md#types-and-functions-as-compile-time-arguments)
for more about specialization.

## Checking a module locally

Read the same sources in `lib/` beside the installed `bin/` and `docs/`.
Use `jihoop check --lib FILE.jhp` to check a library source without a
`main` function. For mathematical declarations and their sources, see
the [libmath reference](https://jihoop-lang.github.io/libmath/docs/api/).
