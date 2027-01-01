# Indexed families in Jihoop

[한국어](indexed.ko.md) · [Language guide](language.md) · [Structural induction](induction.md)

The [vector example](../examples/indexed.jhl) increments both elements of a
two-element vector, reads the first and proves that the answer is 42.

```sh
out/jihoop prove examples/indexed.jhl
out/jihoop run examples/indexed.jhl
```

## Passing an indexed family to another function

Run `out/jihoop run examples/slots.jhl` to print `42`. In the [slot
example](../examples/slots.jhl), `Slot(A, true)` can only be constructed with
a value of type `A`. The type of `read` depends on this index. At `true`
it returns the stored value. At `false` it returns a Boolean. Both
`Ready(Slot, U64)` and `Available(Slot(U64))` reduce to `Slot(U64, true)`.
Replacing `filled(U64, 42)` with `idle(U64)` makes the call to `load` ill-typed.

## Choosing the result type of a match

```jhl
pub data Nat = zero | suc(n: Nat)

pub hit Vec(A: Type): Nat -> Type {
    VNil: Vec(A, zero)
    VCons(k: Nat, head: A, rest: Vec(A, k)): Vec(A, suc(k))
}

pub def size[A: Type, n: Nat](xs: Vec(A, n)): Nat =
    match xs {
        VNil => zero,
        VCons(_, _, _) with (k) => suc(k)
    }

pub theorem lengthLaw[A: Type, n: Nat](xs: Vec(A, n)): Path(Nat, size(xs), n) =
    match xs return { Vec(k, v) => Path(Nat, size(v), k) } {
        VNil => refl,
        VCons(_, _, _) with (ih) => path i => suc(ih(i))
    }
```

`A` is a uniform parameter. The constructors receive it first, as in
`VNil(Bool)`. The length is an index. A constructor chooses its result
index, and the index may differ at each recursive field.

The `return` clause binds the length `k`, then a vector `v` of that length.
For `VNil` the goal specializes to `Path(Nat, size(VNil(A)), zero)`.
In the `VCons` branch, `ih` is the law for the tail, whose length is one
less than the result's. Applying `suc` along that path proves the step.

When you omit `return`, the checker can abstract the index and the value
from an expected type. It checks the resulting family under fresh binders
and checks the result at the original arguments. An explicit `return` is
useful when different indices should have different result types.
For instance, `head` in the example accepts only a vector of length
`suc(n)`. Its return family assigns `Bool` to zero and `A` to a successor.
The compiler checks both branches even for a known length.

The body of `lengthLaw` can also be written as `by { induction xs; simp }`.
The example uses this script for `mappedLength` to show that `map` preserves
the index. The `induction` tactic abstracts both `xs` and its length `n`. The index must be a
local variable independent of the uniform parameters. For a fixed length
such as `suc(n)`, use an explicit `match`. The checker rejects a proposed
return family that treats a second vector of the original length as a
vector of every length.

## Filling a path through a varying type

A path between two lengths gives a line of vector types. Use `fill` to
trace a value through the line. This example works for any path of types.

```jhl
theorem line[A: Type, B: Type](p: Path(Type, A, B), x: A):
    PathP(path i => p(i), x, transport(path i => p(i), x)) = fill(i => p(i), x, {})
```

Here `{}` supplies no sides. The path starts at `x` and ends at its
transport. With sides, the dimension `i` is in scope in the family and
each side body, as in `fill(i => A, x, { i1 = i1 => p(i) })` for
`p: Path(A, x, y)`. The base and the face conditions use the surrounding
scope. The checker verifies that each side starts at the base, that
overlapping sides agree and that the resulting line has the declared
endpoints.

## Following an index around a loop

If you have the [`lambda` branch of libmath](https://github.com/jihoop-lang/libmath/tree/lambda)
in `../libmath`, check the library files and run the
[double cover client](../examples/libmath-sheets.jhl). The client imports
`@libmath/topology/sheets.jhl`. The package option maps the prefix to your
local checkout.

```sh
out/jihoop prove ../libmath/data/vector.jhl
out/jihoop prove ../libmath/foundations/identity.jhl
out/jihoop prove ../libmath/topology/sheets.jhl
out/jihoop run --package libmath ../libmath examples/libmath-sheets.jhl </dev/null
printf 'blue\n' | out/jihoop run --package libmath ../libmath examples/libmath-sheets.jhl
```

The two runs print `red blue red` and `blue red blue`. The starting color
comes from stdin. Each step uses the library's `turnSheet`, which
transports a point along a loop of the index. The library proves how
`dye` observes that transport. The client checks the results after one
and two turns.

For an indexed path constructor, type each method in the fiber at the
current dimension. For a square, the checker compares whole edges on
all four faces. Put points before cells, and list the ordinary fields
before the dimension binders in a branch. Recursive fields in the
single-index form must be direct and preserve all uniform parameters.

The native compiler can compute a transport immediately consumed by
a transparent match when the index moves and the parameters stay fixed.
This also works through a local `let`. A checked term can still lack an
executable representation. For example, if the observing definition is
`opaque`, the compiler cannot use its body to compute this action and can
reject the build. Type checking and executable extraction are separate.

## Checking a rejected example

The following program tries to compare values in different fibers.
Save it as `wrong.jhl` and run `out/jihoop check wrong.jhl`.

```jhl
hit Tag: Bool -> Type { mk(i: Bool): Tag(i) }
def wrong(b: Bool, x: Tag(b), y: Tag(b)): Path(Tag(b), x, y) =
    match x return { Tag(k, z) => Path(Tag(k), z, y) } { mk(i) => refl }
```

At `y` the checker reports `expected Tag(k), found Tag(b)`. The return
family must work for every index `k`, while `y` still has the original
index `b`. To prove reflexivity for a single argument, use
`Path(Tag(k), z, z)` in the return clause and `Path(Tag(b), x, x)`
in the signature.

Run `out/jihoop test tests/regression/indexed-*` to check the accepted
and rejected examples. They cover [a square over a moving index](../tests/regression/indexed-moving-square.jhl),
[a recursive occurrence in a function domain](../tests/regression/indexed-negative-alias.reject)
and [a path between incompatible fibers](../tests/regression/indexed-path-endpoint.reject).
The [transport test](../tests/regression/indexed-transport-projection.reject)
checks that moving a type parameter around an arbitrary loop cannot
justify returning the original payload by `refl`.
