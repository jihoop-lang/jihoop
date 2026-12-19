# Modules and visibility

Each file has its own scope. Use `.` to select a public declaration
and `as` to rename a module. In this program the local function
`map` and the library's `map` have different jobs.

```jihoop run
import std.io
import std.option as opt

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

## Import a package or a file

`import std.io` finds `@std/io.jhp` and binds the last component, `io`.
`import std` finds [@std/mod.jhp](../lib/std/mod.jhp). This entry point
exports five submodules. Call `std.io.println` or `std.option.map` through
the root. The quoted spelling `import "@std" as std` selects the same file.

To choose several files without loading a package's entry point, group
their paths under the package name. A group expands to individual imports.
Separate paths with a comma or a newline. Each path can have its own
alias, name list or `*`.

```text
import libmath {
    algebra.group { Group, mul }
    data.nat as n
    foundations.cubical { sym }
}
```

Use quotes for relative files and package aliases containing hyphens.
Both forms follow [package resolution](packages.md) and select the
implementation for the current target.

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

To keep both original names, [units.jhp](../examples/modules/units.jhp)
publishes the modules themselves.

```text
pub import "decimal.jhp" as decimal
pub import "binary.jhp" as binary
```

After `import "units.jhp" as units`, call `units.decimal.bytes(2)` and
`units.binary.bytes(2)`. Every step after the first alias must be public.
You can also select a namespace with `import "units.jhp" { binary as bin }`.
An ordinary `import` keeps its alias private.

## Open names inside a block

Use `open` at the start of a statement in a function, a pure expression
block or a tactic script. It brings public names into scope from that
point to the end of the block. A list can select and rename members.

```text
import std

fn show(n: i64) {
    open std.io { print_int as number, println }
    number(n)
    println("")
}
```

Local variables take precedence. An inner block can open a different
module under the same names. Two opens in one block must agree on each
name they share. Put a selection list on the same line as the module
name. Use a newline or semicolon before the next expression.

## Parameterized modules

A `module` block has its own private names and can read the enclosing
scope. Use `pub module` to export the namespace. An ordinary block can
contain nested modules and runtime declarations. A block with parameters
can share a dependent context across `def`, `theorem` and `opaque` members.
Place file imports at the top level. A member can use them directly or
open one inside its body.

In [groups.jhp](../examples/modules/groups.jhp), `GroupTheory` checks the
unit law once for an arbitrary group. Instantiating it with the integers
makes `Integers.square` a doubling operation. In the additive group of
two elements, doubling either element gives zero.

```jihoop run
import std.io
import libmath {
    algebra.group as group
    algebra.f2 { f2Add }
    algebra.intgroup { integerGroup }
    data.integer { Int, intZero, up }
}

// The same definitions and unit law work for every group.
module GroupTheory[A: Type](G: group.Group(A)) {
    pub def square(x: A) -> A { group.mul(G, x, x) }

    pub def cube(x: A) -> A {
        open group { mul }
        mul(G, square(x), x)
    }

    pub theorem squareUnit : Path(A, square(group.unit(G)), group.unit(G)) {
        open group
        unitMul(G, unit(G))
    }
}

module Integers = GroupTheory(integerGroup)
module Bits = GroupTheory(fst(f2Add))

def twice(x: Int) -> Int { Integers.square(x) }
theorem twiceZero : Path(Int, twice(intZero), intZero) { Integers.squareUnit }
theorem twiceOne : Path(Int, twice(up(intZero)), up(up(intZero))) { refl }
theorem bitZero : Path(Bool, Bits.square(false), false) { Bits.squareUnit }

fn main() {
    open Bits
    io.println(if square(true) { "1 + 1 = 1" } else { "1 + 1 = 0" })
    io.println(if cube(true) { "1 + 1 + 1 = 1" } else { "1 + 1 + 1 = 0" })
}
```

`twiceZero` and `bitZero` use the same `squareUnit` proof in the two groups.
`twiceOne` checks that adding one to itself gives two in the integers.
The program prints `1 + 1 = 0` and `1 + 1 + 1 = 1`. Only public members
are available through the instance. The checker validates every member,
including unused proofs, before the program runs. The module itself
does not produce a runtime object.

The first ordinary argument can determine bracketed parameters, as in
`GroupTheory(integerGroup)`. Supply them explicitly with
`GroupTheory[Int](integerGroup)` if inference fails. Module parameters
can depend on earlier ones. The same universe syntax works on the family
and on individual members.

```jihoop check
module Pointed.{u}[A: Type.{u}](x: A) {
    pub def point : A { x }
    pub opaque seal : A { x }
}

module Left = Pointed(true)
module Right = Pointed[Bool](true)
module Types = Pointed.{1}[Type](Bool)

theorem same : Path(Bool, Left.seal, Right.seal) { refl }
theorem large : Path(Type, Types.point, Bool) { refl }
```

Two applications of the same family to equal arguments share the same
opaque head. Changing `Right` to `Pointed(false)` makes `same` fail.
Use `pub module` on an instance to export it, or on a family to let
another file choose the arguments.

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

## Check edits incrementally

On Linux, run `jihoop check --watch demo.jhp` and edit the file or an
import. Each check reports how many modules were reused. For an editor
that can write to standard input, use `jihoop check --incremental demo.jhp`
and send a newline after saving. See [check sessions](compiler.md#check-sessions)
for cache lifetime, error recovery and WASI support.

## Split an implementation with include

Use `include "part.jhp"` to share one private scope across files. A
fragment can call helpers declared later in its owner and the owner can
call the fragment's helpers. The [compiler](../compiler/main.jhp) uses
this for mutually recursive passes. The [native example](../examples/native/start.jhp)
uses it to select architecture-specific assembly.

A fragment cannot declare `pub` names at file scope. A file can belong to only one
module in a build. Repeated includes in that module are harmless, but
mixing `import` and `include` for the same file or forming a cycle is an
error. Only the root module supplies `main` or a custom `_start`.

Both directives resolve relative paths from the file containing the
directive and use [target-specific siblings](targets.md#source-selection-and-validation).
The compiler checks every reachable module, including unused proofs.
For a module without an entry point, use `jihoop check --lib file.jhp`.
