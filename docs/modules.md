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

For [checked declarations](checked.md), the importer can select a
public definition or proof by name. For example, [circle.jihoop](../examples/checked/circle.jihoop)
uses `import "toggle.jihoop" { line }` to bring the path `line` into scope.
The private `flip` helper stays in its defining file. The checker follows
the declared effects across imports. A caller must allow every effect
that an imported action can perform.

## Import a package or a file

`import std.io` finds `@std/io.jhp` and binds the last component, `io`.
`import std` finds [@std/mod.jhp](../lib/std/mod.jhp). This entry point
re-exports portable submodules. Call `std.io.println` or `std.option.map` through
the root. The quoted spelling `import "@std" as std` selects the same file.

To choose several files without loading a package's entry point, group
their paths under the package name. A group expands to individual imports.
Separate paths with a comma or a newline. Each path can have its own
alias, name list or `*`.

```text
import std {
    io { println, print_int }
    option as opt
    bytes { length }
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

Use `pub` on functions, constants, types, modules, signatures and proof
declarations. You can also publish an entire `mutual` block. A public sum
or higher inductive type exports its constructors too. The body of a
public `opaque` declaration stays sealed during conversion.

Fields of a `struct` or `union` are public by default. Mark a field
`private` to limit its use to the defining module, its included files
and its nested modules. Clients cannot read, write, take the address
of, initialize or ask for the offset of that field. Give clients a
constructor function for records with private fields. They can still
copy the whole value, use `zeroed(T)` and inspect its size. Field
visibility leaves the memory layout and raw pointer operations unchanged.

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

## Check every function in a module

Use `verified module` when every new helper must pass verification.
The rule covers private and unused functions and follows ordinary modules
nested inside the block. Use `pub verified module` to export the namespace.
Each member you want to expose still needs `pub`.

```jihoop run
pub verified module Tickets {
    fn price(n: i64) -> i64
        requires 1 <= n <= 6
        ensures result == n * 7
    = n * 7

    pub fn quote(n: i64) -> i64 {
        if 1 <= n <= 6 { price(n) } else { 0 }
    }
}

println(Tickets.quote(0), Tickets.quote(6))
```

The program prints `0 42`. The branch in `quote` establishes the
precondition of `price`. Change the upper bound in that branch to `7`
and the compiler rejects the call. Adding a private helper that computes
`n + 1` for every `i64` also fails because the largest input would overflow.

A plain function with no clauses gets the same body checks as one with
`ensures true`. Write a stronger `ensures` when callers need a fact about
the result. Explicit contracts and `verified fn` keep their usual rules.
Calls must have a contract the verifier can use, including calls in
`const` initializers and `comptime` expressions.

Give parameters explicit types and write the result type for functions
that return a value. You can use a declared `comptime T: type` in those
annotations. The checker verifies each concrete instance on first use.
See [verified specializations](symbolic.md#verify-a-generic-function).
A procedure such as `fn idle() {}` returns
`()`. The supported signatures include signed words and fixed arrays of
`i64`, unsigned words and finite types. Each proof engine checks its own
domain. Use `--vc-proof` for signed programs that call a unit procedure
without a writable buffer. Cubical export cannot model that procedure.

You can declare types, records, definitions and theorems alongside the
functions. Only plain module blocks can carry this rule. Module parameters,
templates and instances are unsupported inside such a block.

To apply the same rule to an entire source file and its `include` files,
run `jihoop check --verified --lib numbers.jhp`. For an executable, declare
`fn main()` and leave out `--lib`. Top-level statements would create an
implicit entry point, so the compiler rejects them in this mode. Imports
keep their own verification rules.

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

## Module signatures

A `signature` lists the public types and functions that a module must
provide. In [reader.jhp](../examples/modules/reader.jhp), `Pairs` reads
twice from any module with a `Cursor` type and a matching `read` function.
Each implementation chooses its own cursor representation.

```jihoop run
import std.io

signature Reader {
    type Cursor
    fn read(c: *Cursor) -> i64
}

module Pairs(comptime R: Reader) {
    pub fn sum(c: *R.Cursor) -> i64 {
        let first = R.read(c)
        first + R.read(c)
    }
}

module Counter {
    pub struct Cursor { private n: i64 }
    pub fn read(c: *Cursor) -> i64 {
        c.n += 1
        c.n
    }
}

module Repeat {
    pub struct Cursor { value: i64 }
    pub fn read(c: *Cursor) -> i64 { c.value }
}

module Counting = Pairs(Counter)
module Fixed = Pairs(Repeat)

fn main() {
    var a = zeroed(Counter.Cursor)
    var b = Repeat.Cursor { value: 21 }
    io.print_int(Counting.sum(&a))
    io.println("")
    io.print_int(Fixed.sum(&b))
    io.println("")
}
```

The output is `3` and then `42`. The first cursor advances from zero on
each read. The second returns 21 twice. The compiler checks each argument
and generates direct calls to the chosen functions.

Use `implements Reader` inside an implementation or `implements Reader for
Counter` alongside it to check the interface even without an application.
For example, [std.terminal](../lib/std/terminal.jhp) checks the driver
selected for each native target. Re-exports count. An implementation may
provide extra names, but only the listed names are available through
`R`. Each type member stands for a concrete type with its own identity
and public fields. Function types must match exactly after substituting
these types. Generic declarations cannot satisfy a member directly.

Publish the signature and template with `pub signature` and `pub module`.
A template can take several arguments, as in
`module Copy(comptime In: Source, comptime Out: Sink)`. Its body contains
`fn` declarations, including private helpers. Each application checks
the functions in the scope where the template was defined. Use
`pub module Counting = Pairs(Counter)` to export an instance.

## Parameterized modules

A `module` block has its own private names and can read the enclosing
scope. Use `pub module` to export the namespace. An ordinary block can
contain nested modules and runtime declarations. A proof module with parameters
can share a dependent context across `def`, `theorem` and `opaque` members.
Place file imports at the top level. A member can use them directly or
open one inside its body.

In [switch.jhp](../examples/modules/switch.jhp), `Switch` selects one of
two values. Prove once that an input of `false` picks the second value.

```jihoop run
import std.io

// A single proof works for either choice of values, at any type.
module Switch[A: Type](on: A, off: A) {
    pub def read(b: Bool) -> A { if b { on } else { off } }
    pub theorem initial : Path(A, read(false), off) { refl }
}

type Color = Red | Green
module Signal = Switch(Green, Red)
module Invert = Switch(false, true)

theorem stopped : Path(Color, Signal.read(false), Red) { Signal.initial }
theorem lit : Path(Bool, Invert.read(false), true) { Invert.initial }

fn main() {
    open Signal
    match read(false) { Red => io.println("red"), Green => io.println("green") }
    io.println(if Invert.read(false) { "on" } else { "off" })
}
```

`Signal` and `Invert` share the proof `initial`. One returns colors and
the other returns booleans. The program prints `red` and `on` on separate
lines. Only public members are available through an instance. The checker
checks every member, including unused proofs. The module itself produces
no runtime object.

As in a [function call](cubical.md), an argument that exposes a bracketed
parameter can supply a type for an earlier lambda, pair or `refl`.
In `Switch(Green, Red)`, `Green` determines the type. A family
`Pair.{u, v}[A: Type.{u}, B: Type.{v}](x: A, y: B)` can infer both types
and levels from `Pair(true, Type)`.
Supply it explicitly with `Switch[Color](Green, Red)` if inference fails.
Module parameters can depend on earlier ones. Universe parameters can
appear on the family and on individual members.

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

Module arguments can include proofs. The [functor example](functors.md)
passes a map with its identity and composition laws to a module that
derives a round trip for every container.

## Share a declaration across proofs

A re-export refers to the original declaration. Importing it twice does
not create a second type or duplicate the work of checking the proof.
A module can refer to a type in another module by its qualified name.

```jihoop check
module Colors {
    pub type Light = Red | Green
}
module Panel {
    pub def initial : Colors.Light { Colors.Red }
}
theorem one : Path(Colors.Light, Panel.initial, Colors.Red) { refl }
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
