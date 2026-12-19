# Library reference

Search for a declaration by name, or choose a module below. Each module
lists its direct imports and public declarations. A `pub` next to an
import marks a [re-export](modules.md#publish-an-interface).
The source link beside each name opens the implementation at its first line.

For example, [charts.jhp](../lib/libmath/charts.jhp) re-exports just
`{ Nat, suc, zero }` from [nat.jhp](../lib/libmath/data/nat.jhp). A `*`
for a module means all its public names. An alias such as `as io` in
[the standard library root](../lib/std/mod.jhp) exposes a namespace.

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
