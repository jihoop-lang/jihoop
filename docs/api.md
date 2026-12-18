# Standard library reference

Search for a declaration by name, or choose a module below. Each module
lists its direct imports and the declarations written in that file.
The source link beside each name opens the implementation at its first line.

## Reading a declaration

Consider the type of `map` in [option.jhp](../lib/option.jhp).

```text
fn map(comptime T: type, comptime U: type, x: Option(T), comptime f: fn(T) -> U) -> Option(U)
```

The input holds a `T` and the output holds a `U`. Supply a function from
`T` to `U`. The compiler can infer both types from the value and function.
Here an integer becomes a Boolean.

```jihoop run
include "@std/io.jhp"
include "@std/option.jhp"

fn positive(n: i64) -> bool { n > 0 }

fn main() {
    let answer = Some(42) |> map(positive) |> value_or(false)
    println(if answer { "yes" } else { "no" })
}
```

Try replacing `Some(42)` with `None`. The fallback now supplies the
answer. See [type and function arguments](language.md#types-and-functions-as-compile-time-arguments)
for more about specialization.

## Finding proofs

Start with [the mathematics guide](math.md) to find an import for a
subject. For a particular lemma, search for its exact name, such as
`yonedaBeta`. Parameters in brackets can be inferred. A suffix like
`.{o, h}` introduces [universe levels](cubical.md#universe-parameters).
A declaration marked `opaque` has a checked body whose implementation
stays hidden during conversion.

Offline, the same files are in `lib/` beside the installed `bin/` and
`docs/` directories. Use `jihoop check --lib FILE.jhp` to check a
library source without a `main` function.
