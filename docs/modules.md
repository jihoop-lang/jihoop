# Modules and visibility

A source file can be a module. Choose a name for it with `as`, then use
`.` to select a public declaration. In this program the local function
`map` and the library's `map` have different jobs.

```jihoop run
import "@std/io.jhp" as io
import "@std/option.jhp" as opt

fn map(n: i64) -> i64 { n * 2 }

fn main() {
    let answer: opt.Option(i64) = opt.Some(21) |> opt.map(map)
    io.print_int(opt.value_or(answer, 0))
    io.println("")
}
```

The output is `42`. No library names are in scope until you import them.
You can use the same syntax with a file next to yours or a
[package dependency](packages.md).

## Choose the names you need

| Import | Names you can use here |
| --- | --- |
| `import "@std/io.jhp" as io` | `io.println`, `io.print_int` and other public members |
| `import "@std/io.jhp" { println, print_int as number }` | `println` and `number` |
| `import "@std/io.jhp" *` | Every public name from this module |

A list can span lines and end with a trailing comma. Import a constructor
by name to use it in a pattern. A local variable takes precedence over a
module alias in an expression, so `p.x` still accesses a field when `p` is
a record. Importing two different declarations under the same name
reports both sites. Select one, rename it or use separate module aliases.

For example, [decimal](../examples/modules/decimal.jhp) and
[binary](../examples/modules/binary.jhp) both export `bytes`. Their
private `SCALE` constants have different values. The
[complete program](../examples/modules/main.jhp) uses both conversions.

```sh
out/jihoop run examples/modules/main.jhp
```

## Publish an interface

Declarations are private by default. In `decimal.jhp` only `bytes` is
visible to another module.

```text
const SCALE = 1000

pub fn bytes(kB: i64) -> i64 { kB * SCALE }
```

`pub` works on `fn`, `const`, `struct`, `type`, `def`, `opaque`,
`theorem`, `hit` and an entire `mutual` block. A public sum or higher
inductive type exports its constructors too. Visibility controls names.
A public record still exposes its fields. The body of a public `opaque`
declaration stays sealed during conversion.

An ordinary import is private to the importing module. A third module,
`units.jhp`, can explicitly give clients a single interface to both
conversions.

```text
pub import "decimal.jhp" { bytes as kilobytes }
pub import "binary.jhp" { bytes as kibibytes }
```

Now `import "units.jhp" as units` provides `units.kilobytes` and
`units.kibibytes`. Use `pub import "file.jhp" *` to forward a whole
interface, as the [standard prelude](../lib/std/prelude.jhp) does.
A module alias itself stays local.

## Share a declaration across proofs

A re-export refers to the original declaration. Importing it twice does
not create a second type or duplicate the work of checking the proof.
Here `n.Nat` and the `Nat` exported by `data.jhp` are the same type.

```jihoop check
import "@libmath/data/nat.jhp" as n
import "@libmath/data.jhp" { Nat, suc as next }

theorem one : Path(Nat, n.suc(n.zero), next(n.zero)) { refl }
```

Two independent declarations can have identical spelling and still
define different types. For example, an argument of type `a.Box` cannot
receive an unrelated `b.Box` with identical fields. Diagnostics and
`emit-core` show the source paths for ambiguous names.

## Split an implementation with include

Use `include "part.jhp"` to share one private scope across files. A
fragment can call helpers declared later in its owner and the owner can
call the fragment's helpers. The [compiler](../compiler/main.jhp) uses
this for mutually recursive passes. The [native example](../examples/native/start.jhp)
uses it to select architecture-specific assembly.

A fragment cannot declare `pub` names. A file can belong to only one
module in a build. Repeated includes in that module are harmless, but
mixing `import` and `include` for the same file or forming a cycle is an
error. Only the root module supplies `main` or a custom `_start`.

Both directives resolve relative paths from the file containing the
directive and use [target-specific siblings](targets.md#source-selection-and-validation).
The compiler checks every reachable module, including unused proofs.
For a module without an entry point, use `jihoop check --lib file.jhp`.
