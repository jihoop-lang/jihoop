# Groups, rings and fields

The signed winding number gives a group isomorphism π₁(S¹) ≅ ℤ. Reducing
it modulo two tells whether a loop goes around the circle an odd number
of times. Both operations preserve the group law. Check their proofs and
print the addition and multiplication tables of the two-element field
from the repository root.

```sh
./dev
out/jihoop check lib/algebra.jp
out/jihoop run examples/f2.jp
```

The definitions use dependent pairs, functions and paths in the
[cubical fragment](cubical.md). Each snippet below is a separate file.
Save one in `docs/demo.jp` and run `out/jihoop check docs/demo.jp`.

## Groups on a fixed carrier

`Group(A)` packages operations and proofs on the type `A`. The group
argument selects the operation, so multiple structures can share a
carrier. For the integers, `mul` is addition and `inverse` is negation.

```jihoop
include "../lib/intgroup.jp"

theorem undoShift(x: Int, y: Int) -> Path(Int, addInt(negInt(x), addInt(x, y)), y) {
    undoLeft(integerGroup, x, y)
}

theorem minusOne : Path(Int, inverse(integerGroup, Above(suc(zero))), Below(zero)) {
    refl
}
```

The first projection forgets one layer of structure. For example,
`fst(integerAbelian)` is `integerGroup`, and `fst(integerGroup)` is its
additive monoid. [group.jp](../lib/group.jp) supplies constructors
`makeMonoid` and `makeGroup` and both cancellation laws.

| Structure | Data and laws added at this layer |
| --- | --- |
| `Semigroup(A)` | A binary operation, a proof that `A` is a set and associativity |
| `Monoid(A)` | An identity and its left and right laws |
| `Group(A)` | An inverse function and its left and right laws |
| `AbelianGroup(A)` | Commutativity |

[sets.jp](../lib/sets.jp) defines `IsSet(A)` to mean any two paths with
the same endpoints are equal. [intgroup.jp](../lib/intgroup.jp) proves
this for signed integers by normalizing paths. Its `intInd` starts at
zero and steps in both directions. Commutation with the two steps lets
us prove associativity by showing each addition map is a translation.

## Homomorphisms and isomorphisms

`GroupHom(A, B, G, H)` pairs a function with a path witnessing
preservation of multiplication for every pair of inputs. The proofs
`homUnit` and `homInverse` derive the other two laws by cancellation.
`GroupIso(A, B, G, H)` contains homomorphisms in both directions and
both round-trip laws. [makeGroupIso](../lib/hom.jp) derives the inverse
homomorphism law from the forward law and the two round trips.

```jihoop
include "../lib/pi1.jp"

def windingIso : GroupIso(Loops, Int, circlePi1, integerGroup) { circlePi1Iso }

theorem reverseWinding(p: Loops) -> Path(Int, winding(sym(p)), negInt(winding(p))) {
    homInverse[Loops, Int](circlePi1, integerGroup, fst(windingIso), p)
}

theorem twoTurns(x: Int, y: Int)
    -> Path(Loops, turns(addInt(x, y)), concat(turns(x), base, turns(y))) {
    turnsAdd(x, y)
}
```

[loopgroup.jp](../lib/loopgroup.jp) proves the unit, inverse and
associativity laws of path concatenation. To form a group directly on
loops at a point, `loopGroup` requires a proof that this loop space is
a set. [pi1.jp](../lib/pi1.jp) obtains that proof for the circle by
transporting `intSet` backwards along [loopSpace](../lib/winding.jp).
This avoids needing a general set truncation. The group operation
remains path concatenation, and [windingConcat](../lib/winding.jp)
proves the forward homomorphism law.

## Rings and fields

A [ring](../lib/ring.jp) has an additive abelian group and a
multiplicative monoid on the same type. Both distributive laws are
included. `makeCommRing` uses commutativity of multiplication to derive
right distributivity from the left law. Multiplying on either side
gives an additive homomorphism, so the earlier results also prove that
multiplication preserves zero and negation.

A [field](../lib/field.jp) adds a proof that one differs from zero and
a witness for the reciprocal of each nonzero element.
`Nonzero(R, x)` takes a path from `x` to zero to a member of the empty
type. `fieldUnits(F)` proves that the subtype of nonzero elements is
an abelian group under multiplication.

```jihoop
include "../lib/f2.jp"

theorem oneOverOne : Path(Bool, reciprocal(F2, true, trueNonzero), true) { refl }

theorem double(x: Bool) -> Path(Bool, plus(fieldRing(F2), x, x), false) {
    characteristicTwo(x)
}
```

In [𝔽₂](../lib/f2.jp) zero is `false`, one is `true`, addition is XOR
and multiplication is AND. Passing `false` in place of `true` in
`oneOverOne` fails because `trueNonzero` proves the wrong proposition.

## From loops to a bit

[parity.jp](../lib/parity.jp) composes winding with reduction modulo
two. The proof in the second projection holds for open loops as well
as the closed loops that compute by reflexivity.

```jihoop
include "../lib/algebra.jp"

def oddTurns(p: Loops) -> Bool { fst(loopParity)(p) }

theorem oddAppend(p: Loops, q: Loops)
    -> Path(Bool, oddTurns(concat(p, base, q)), xor2(oddTurns(p), oddTurns(q))) {
    snd(loopParity)(p, q)
}

theorem onceBack : Path(Bool, oddTurns(sym(loop)), true) { refl }
theorem twiceAround : Path(Bool, oddTurns(concat(loop, base, loop)), false) { refl }
```

[tests/algebra.jp](../tests/algebra.jp) wraps this computation in a
Boolean function callable at runtime. Inspect the result with
`out/jihoop emit-core tests/algebra.jp`.

[CheckAlgebra.agda](../tests/CheckAlgebra.agda) independently transcribes
the group isomorphism and the two-element field. Run
`agda --no-libraries CheckAlgebra.agda` in a directory containing the
four `Check*.agda` files for univalence, HITs, families and algebra.
The manual translation tests the mathematics in Cubical Agda. The
jihoop checker and its normalization rules remain part of the trusted
implementation.
