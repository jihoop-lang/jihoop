# Groups, rings and fields

The signed winding number identifies the fundamental group π₁(S¹)
with the integers.

$$
\operatorname{wind} : \pi_1(S^1)\overset{\cong}{\longrightarrow}\mathbb Z
$$

Reducing it modulo two tells whether a loop goes around the circle an odd number
of times. Both operations preserve the group law. Check their proofs and
print the addition and multiplication tables of the two-element field
from the repository root.

```sh
./dev
out/jihoop check lib/math/algebra.jhp
out/jihoop check lib/math/topology/loopparity.jhp
out/jihoop run examples/orientation.jhp
out/jihoop run examples/f2.jhp
```

Import [algebra.jhp](../lib/math/algebra.jhp) for the group, ring, field and
quotient libraries. [topology.jhp](../lib/math/topology.jhp) includes the
general fundamental group and computations for the circle, torus,
sphere and figure eight. Import individual modules when only part
of a library is needed.

The definitions use dependent pairs, functions and paths in the
[cubical fragment](cubical.md). Each snippet below is a separate file.
Save one in `demo.jhp` and run `jihoop check demo.jhp`.

For the quotient by a normal subgroup, G / ker f ≅ im f and the
example ℤ/2ℤ ≅ (𝔽₂, +), see [Set truncation and quotients](quotients.md).
For ring homomorphisms, ideals, localization and the spectrum of a ring,
see [Algebraic geometry and schemes](geometry.md).

## Groups on a fixed carrier

`Group(A)` packages operations and proofs on the type `A` at any
[universe level](cubical.md#universe-parameters). The group
argument selects the operation, so multiple structures can share a
carrier. For the integers, `mul` is addition and `inverse` is negation.

```jihoop check
include "@std/math/algebra/intgroup.jhp"

theorem undoShift(x: Int, y: Int) -> Path(Int, addInt(negInt(x), addInt(x, y)), y) {
    undoLeft(integerGroup, x, y)
}

theorem minusOne : Path(Int, inverse(integerGroup, Above(suc(zero))), Below(zero)) {
    refl
}
```

The first projection forgets one layer of structure. For example,
`fst(integerAbelian)` is `integerGroup`, and `fst(integerGroup)` is its
additive monoid. [group.jhp](../lib/math/algebra/group.jhp) supplies constructors
`makeMonoid` and `makeGroup` and both cancellation laws.

| Structure | Data and laws added at this layer |
| --- | --- |
| `Semigroup(A)` | A binary operation, a proof that `A` is a set and associativity |
| `Monoid(A)` | An identity and its left and right laws |
| `Group(A)` | An inverse function and its left and right laws |
| `AbelianGroup(A)` | Commutativity |

[monoid.jhp](../lib/math/algebra/monoid.jhp) supplies the first two
layers and the projections `monoidSet`, `productAssoc`, `identityLeft`
and `identityRight`. [sets.jhp](../lib/math/foundations/sets.jhp)
defines `IsSet(A)` to mean any two paths with the same endpoints are
equal. [intset.jhp](../lib/math/data/intset.jhp) proves this for signed
integers by normalizing paths. [intInd](../lib/math/data/integer.jhp)
starts at zero and steps in both directions. Commutation with the two
steps lets [intgroup.jhp](../lib/math/algebra/intgroup.jhp) prove
associativity by showing each addition map is a translation.

## Homomorphisms and isomorphisms

[GroupHom](../lib/math/algebra/grouphom.jhp) pairs a function with a path witnessing
preservation of multiplication for every pair of inputs. This is an
instance of [PreservesOp](../lib/math/algebra/operation.jhp). The
proofs for composites and inverses also apply to both ring operations.
`homUnit` and `homInverse` derive the other two laws by cancellation.
`GroupIso(A, B, G, H)` contains homomorphisms in both directions and
both round-trip laws. [makeGroupIso](../lib/math/algebra/hom.jhp) derives the inverse
homomorphism law from the forward law and the two round trips.

[groupCategory](../lib/math/category/groupcategory.jhp) and
[ringCategory](../lib/math/category/ringcategory.jhp) both use
[structuredCategory](../lib/math/category/structured.jhp). The input
specifies what a function must preserve, why preservation is a
proposition and how it behaves under identity and composition.
The [Yoneda example](yoneda.md#the-yoneda-embedding) applies this to
the parity homomorphism from ℤ to the additive group of 𝔽₂.

```jihoop check
include "@std/math/topology/pi1.jhp"

def windingIso : GroupIso(Loops, Int, circlePi1, integerGroup) { circlePi1Iso }

theorem reverseWinding(p: Loops) -> Path(Int, winding(sym(p)), negInt(winding(p))) {
    homInverse[Loops, Int](circlePi1, integerGroup, fst(windingIso), p)
}

theorem twoTurns(x: Int, y: Int)
    -> Path(Loops, turns(addInt(x, y)), concat(turns(x), base, turns(y))) {
    turnsAdd(x, y)
}
```

[loopgroup.jhp](../lib/math/topology/loopgroup.jhp) proves the unit, inverse and
associativity laws of path concatenation. To form a group directly on
loops at a point, `loopGroup` requires a proof that this loop space is
a set. [pi1.jhp](../lib/math/topology/pi1.jhp) obtains that proof for the circle by
transporting `intSet` backwards along [loopSpace](../lib/math/topology/winding.jhp).
This avoids needing a general set truncation. The group operation
remains path concatenation, and [windingConcat](../lib/math/topology/winding.jhp)
proves the forward homomorphism law.

## Paths of groups

`Groups` pairs a small type with a group structure on it. The library
proves [group univalence](../lib/math/algebra/grouppath.jhp) for any two such pairs.
The forward map `pathIso` transports elements along the path of carriers.
The inverse `groupPath` uses `ua` on the underlying equivalence and
the homomorphism law to identify the transported multiplication. The
unit and inverse are determined by multiplication, and the group laws
are propositions. This gives the path of structures over `ua`.

```jihoop check
include "@std/math/topology/pi1.jhp"

theorem groupPaths(A: Type, B: Type, G: Group(A), H: Group(B))
    -> Equiv(Path(Groups, (A, G), (B, H)), GroupIso(A, B, G, H)) {
    groupUnivalence[A, B](G, H)
}

theorem carryLoop(p: Loops)
    -> Path(Int, transport(path i => fst(circleGroupPath(i)), p), winding(p)) {
    refl
}

theorem flipOne : Path(Int, transport(path i => fst(changeSign(i)), Above(suc(zero))), Below(zero)) {
    refl
}
```

The two round trips use different facts. For `groupIsoEta`, the two maps
agree by the forward and backward computation laws for `ua`. For
`groupEta`, `uaEta` recovers the given path of carriers. On a fixed
carrier, group structures form a set because they inject into binary
operations. Thus the path of structures over a given carrier path is
unique whenever it exists.

The type of **all** groups has nontrivial loops. In the
[orientation example](../examples/orientation.jhp), the automorphism
`z` ↦ `-z` of the additive group of integers gives the loop `changeSign`.
Transporting 1 along it gives −1. The proof `signNontrivial` shows
that a contraction of this loop would imply −1 = 1. Try
`out/jihoop run examples/orientation.jhp -- reverse` to start with
the reverse trip around the circle.

## Direct products and the fundamental group of the torus

The [direct product](../lib/math/algebra/product.jhp) uses `Prod(A, B)`, the
nondependent pair type. Operations, inverses and their laws act on each
coordinate. `firstHom` and `secondHom` project out the factors. The
equivalence `productUniversal` takes a homomorphism into the product to
its two projections, with `pairHom` as the inverse.

[torusgroup.jhp](../lib/math/topology/torusgroup.jhp) proves

$$
\pi_1(T^2)\cong \pi_1(S^1)\times\pi_1(S^1)\cong\mathbb Z\times\mathbb Z.
$$

Project
a loop along [the splitting of the torus](../lib/math/topology/torus.jhp), then count
the signed turns in each circle. To invert the map, run the two loops
of signed turns simultaneously. The round trips show that the two
integers determine a loop up to a path. This also makes the loop space
a set, so `loopGroup` applies directly.

```jihoop check
include "@std/math/topology/torusgroup.jhp"

def route : TorusLoops { concat(concat(lon, origin, lon), origin, sym(lat)) }

theorem location : Path(Lattice, transport(path i => fst(torusGroupPath(i)), route),
    (Above(suc(suc(zero))), Below(zero))) { refl }

theorem commute : Path(TorusLoops, concat(lon, origin, lat), concat(lat, origin, lon)) {
    sameWinding(concat(lon, origin, lat), concat(lat, origin, lon), refl)
}
```

Run `out/jihoop run examples/torus.jhp` to see `(2, -1)` for this route
and `(0, 0)` for a trip around the boundary of a square.
[CheckTorusGroup.agda](../tests/CheckTorusGroup.agda) checks the
isomorphism and transport computation independently.

## Fundamental groups of arbitrary pointed types

For any small type A and point x, [fundamentalGroup](../lib/math/topology/fundamental.jhp)
uses `Pi1(A, x) = SetTrunc(Path(A, x, x))`. The elements are homotopy
classes of loops. Multiplication concatenates representatives and
inversion reverses them. [Set truncation](quotients.md) makes each
group law a proposition, so induction on representatives suffices
even when the loops have higher paths.

```jihoop check
include "@std/math/topology/fundamental.jhp"

theorem multiply(A: Type, x: A, p: Path(A, x, x), q: Path(A, x, x))
    -> Path(Pi1(A, x),
        mul(fundamentalGroup(A, x), loopClass(A, x, p), loopClass(A, x, q)),
        loopClass(A, x, concat(p, x, q))) { refl }
```

A map f from A to B induces `pi1Hom(f, x)` at x and f(x). The proofs
`pi1Id` and `pi1Compose` show that this construction preserves identity
and composition. When the loop space is a set, `forgetTruncation` is
an isomorphism to the earlier `loopGroup`.

[pi1Product](../lib/math/topology/pi1product.jhp) proves π₁(A × B) ≅ π₁(A) × π₁(B).
It uses the two induced projections in one direction and pairs loops
pointwise in the other. In [torusproduct.jhp](../lib/math/topology/torusproduct.jhp),
`torusProductAgreement` proves that applying this theorem after
splitting the torus gives the same two signed winding numbers on every
class. For example, a trip along the diagonal wraps around both
directions once.

```jihoop check
include "@std/math/topology/torusproduct.jhp"

def diagonal(x: Circle) -> Torus { pairTorus(x, x) }

theorem degrees : Path(Lattice,
    pairedWinding(pi1Map(diagonal, base, loopClass(Circle, base, loop))),
    (Above(suc(zero)), Above(suc(zero)))) { refl }
```

The [2-sphere](../lib/math/topology/sphere.jhp) has one point and one square with
constant boundary. The family of set-truncated paths from its pole
has a section given by the constant path at the pole. Set-valued
induction fills the square. Path induction followed by induction on
classes shows that every class agrees with the section. At the pole
this gives [π₁(S²) ≅ 1](../lib/math/topology/spheregroup.jhp).

```jihoop check
include "@std/math/topology/spheregroup.jhp"

theorem allClasses(t: Pi1(Sphere, pole))
    -> Path(Pi1(Sphere, pole), loopClass(Sphere, pole, refl), t) {
    snd(sphereConnected(pole))(t)
}
```

This statement concerns **classes** of loops. It gives no contraction
of S². [CheckFundamental.agda](../tests/CheckFundamental.agda) checks
the group construction, induced maps, products and the sphere argument
independently.

## A nonabelian fundamental group

The [figure eight](eight.md) has two loops meeting at a point.
Its fundamental group is the [free group](../lib/math/algebra/freegroup.jhp) on
two generators. `eightUniversal` identifies homomorphisms out of
this group with arbitrary pairs of elements of the target group.
The [map to the torus](../lib/math/topology/abelianization.jhp) records both winding
numbers and is universal for homomorphisms to abelian groups.

## Rings and fields

A [ring](../lib/math/algebra/ring.jhp) has an additive abelian group and a
multiplicative monoid on the same type. Both distributive laws are
included. `makeCommRing` uses commutativity of multiplication to derive
right distributivity from the left law. Multiplying on either side
gives an additive homomorphism, so the earlier results also prove that
multiplication preserves zero and negation.

[ringFromLaws](../lib/math/algebra/commlaws.jhp) builds a commutative
ring from operations, a set proof, associativity, commutativity, left
identities, left additive inverses and left distributivity. For
[sections](../lib/math/geometry/sectionring.jhp) it derives the remaining
laws and passes them to `ringFromEvidence`. [Localization](../lib/math/algebra/localization.jhp)
already has the complete laws and uses `ringFromEvidence` directly.
[RingHom](../lib/math/algebra/ringhom.jhp) allows different universes
for its two carriers. Its additive part is a `GroupHom`, so `mapZero`
and `mapNeg` follow from `homUnit` and `homInverse`.

A [field](../lib/math/algebra/field.jhp) adds a proof that one differs from zero and
a witness for the reciprocal of each nonzero element.
`Nonzero(R, x)` takes a path from `x` to zero to a member of the empty
type. `fieldUnits(F)` proves that the subtype of nonzero elements is
an abelian group under multiplication.

```jihoop check
include "@std/math/algebra/f2.jhp"

theorem oneOverOne : Path(Bool, reciprocal(F2, true, trueNonzero), true) { refl }

theorem double(x: Bool) -> Path(Bool, plus(fieldRing(F2), x, x), false) {
    characteristicTwo(x)
}
```

In [𝔽₂](../lib/math/algebra/f2.jhp) zero is `false`, one is `true`, addition is XOR
and multiplication is AND. Passing `false` in place of `true` in
`oneOverOne` fails because `trueNonzero` proves the wrong proposition.

## From loops to a bit

[parity.jhp](../lib/math/algebra/parity.jhp) defines the homomorphism
`parityHom` from the integers to the additive group of 𝔽₂.
[loopparity.jhp](../lib/math/topology/loopparity.jhp) composes it with
the winding number. The proof in the second projection holds for open
loops as well as the closed loops that compute by reflexivity.

```jihoop check
include "@std/math/topology/loopparity.jhp"

def oddTurns(p: Loops) -> Bool { fst(loopParity)(p) }

theorem oddAppend(p: Loops, q: Loops)
    -> Path(Bool, oddTurns(concat(p, base, q)), xor2(oddTurns(p), oddTurns(q))) {
    snd(loopParity)(p, q)
}

theorem onceBack : Path(Bool, oddTurns(sym(loop)), true) { refl }
theorem twiceAround : Path(Bool, oddTurns(concat(loop, base, loop)), false) { refl }
```

[tests/algebra.jhp](../tests/algebra.jhp) wraps this computation in a
Boolean function callable at runtime. Inspect the result with
`out/jihoop emit-core tests/algebra.jhp`.

## Independent check

[CheckAlgebra.agda](../tests/CheckAlgebra.agda) transcribes the circle
group isomorphism and the two-element field. [CheckGroupPath.agda](../tests/CheckGroupPath.agda)
imports it and checks both round trips of group univalence and the
nonconstant sign loop. Run [`./dev test --agda`](bootstrap.md#independent-mathematical-checks)
with Cubical Agda 2.8.0.

The manual translation checks the mathematical argument. The jihoop
checker and its normalization rules remain part of the trusted
implementation.
