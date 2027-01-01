# Indexed families in Jihoop Lambda

[한국어](indexed.ko.md) · [Pure sources](pure.md) · [Structural induction](induction.md)

The [vector example](examples/indexed.jhp) increments both elements of a
two-element vector, reads the first and proves that the answer is 42.

```sh
out/jihoop build jhl --offline -O3
out/jhl check lambda/examples/indexed.jhp
out/jhl run lambda/examples/indexed.jhp
```

## Passing an indexed family to another function

Run `out/jhl run lambda/examples/slots.jhl` to print `42`. In the [native
example](examples/slots.jhl), `Slot(A, true)` can only be constructed with
a value of type `A`. The type of `read` depends on this index. At `true`
it returns the stored value. At `false` it returns a Boolean. Both
`Ready(Slot, U64)` and `Available(Slot(U64))` reduce to `Slot(U64, true)`.
Replacing `filled(U64, 42)` with `idle(U64)` makes the call to `load` ill-typed.

## Choosing the result type of a match

```jhp
hit Nat { zero: Nat, suc(n: Nat): Nat }

hit Vec(A: Type): Nat -> Type {
    nil: Vec(A, zero)
    cons(k: Nat, head: A, tail: Vec(A, k)): Vec(A, suc(k))
}

def size[A: Type, n: Nat](xs: Vec(A, n)) -> Nat {
    match xs { nil => zero, cons(_, _, _) with (k) => suc(k) }
}

theorem lengthLaw[A: Type, n: Nat](xs: Vec(A, n)) -> Path(Nat, size(xs), n) {
    match xs return { Vec(k, v) => Path(Nat, size(v), k) } {
        nil => refl
        cons(_, _, _) with (ih) => path i => suc(ih(i))
    }
}
```

`A` is a uniform parameter. The constructors receive it first, as in
`nil(Bool)`. The length is an index. A constructor chooses its result
index, and the index may differ at each recursive field.

The `return` clause binds the length `k`, then a vector `v` of that length.
For `nil` the goal specializes to `Path(Nat, size(nil(A)), zero)`.
In the `cons` branch, `ih` is the law for the tail, whose length is one
less than the result's. Applying `suc` along that path proves the step.

When you omit `return`, the checker can abstract the index and the value
from an expected type. It checks the resulting family under fresh binders
and checks the result at the original arguments. An explicit `return` is
useful when different indices should have different result types.
For instance, `head` in the example accepts only a vector of length
`suc(n)`. Its return family assigns `Bool` to zero and `A` to a successor.
The compiler checks both branches even for a known length.

The body of `lengthLaw` can also be written as `by { induction xs; simp }`.
The tactic abstracts both `xs` and its length `n`. The index must be a
local variable independent of the uniform parameters. For a fixed length
such as `suc(n)`, use an explicit `match`. The checker rejects a proposed
return family that treats a second vector of the original length as a
vector of every length.

## Filling a path through a varying type

A path between two lengths gives a line of vector types. Use `fill` to
trace a value through the line. This native `.jhl` example works for any
path of types.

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

With [libmath](https://github.com/jihoop-lang/libmath) beside the
Jihoop checkout, check the original library files and run the
[double cover client](examples/libmath-sheets.jhp).

```sh
out/jhl check ../libmath/data/vector.jhp
out/jhl check ../libmath/foundations/identity.jhp
out/jhl check ../libmath/topology/sheets.jhp
out/jhl run --package libmath ../libmath lambda/examples/libmath-sheets.jhp </dev/null
printf 'blue\n' | out/jhl run --package libmath ../libmath lambda/examples/libmath-sheets.jhp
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

The following program tries to compare two values in different fibers.
Save it in `wrong.jhp` and run `out/jhl check wrong.jhp`.

```jhp
hit Tag: Bool -> Type { mk(i: Bool): Tag(i) }
def wrong(b: Bool, x: Tag(b), y: Tag(b)) -> Path(Tag(b), x, y) {
    match x return { Tag(b, z) => Path(Tag(b), z, y) } { mk(i) => refl }
}
```

At `y` the checker reports `expected Tag(b (inner)), found Tag(b (outer))`.
The return family must work at every index. The new `b` ranges over those
indices, while `y` still has the original index. Renaming the new `b` to
`k` makes the mismatch visible. To prove a law about a single argument,
use `Path(Tag(k), z, z)` in the return clause and `Path(Tag(b), x, x)`
in the signature.

The [regression tests](../tests/cases/lambda_indexed.jhp) also reject
recursive occurrences hidden in a function domain, paths between
incompatible fibers, and squares that agree at the corners but differ
along an edge. They check that moving a parameter around an arbitrary
loop cannot justify returning the original payload by `refl`.
