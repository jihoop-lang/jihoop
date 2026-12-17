# A derived self-intersection

Let k = 𝔽₂ and R = k[ε]/(ε²). The map R → k sends ε to zero. On
schemes this gives [a point in the dual numbers](geometry.md#a-point-with-a-nonzero-nilpotent).
Intersect the point with itself over Spec(R).

* The ordinary pullback is Spec(k).
* The derived pullback has a simplicial ring of functions B. Its ring
  of components is k, and its additive group πₙ(B) is isomorphic to
  (k, +) for **every** natural number n, including zero.

Start in the repository root after [building jihoop](bootstrap.md).

```sh
out/jihoop check --offline lib/math/derived.jhp
out/jihoop run --offline examples/derived.jhp
```

```text
F2 tensor^L_R F2,  R = F2[e]/(e^2)
n   d_(n+1)(1)    over F2     [0]  [1]
0   e             0           0    1
1   e             0           0    1
2   e             0           0    1
```

The [example](../examples/derived.jhp) reads the incoming differential
on the generator in degree n+1 before and after base change. The last
two columns send each coefficient through the quotient in degree n
and read it back. The table samples three degrees. The following
[theorem](../lib/math/derived/point.jhp) takes n as an argument.

```jihoop
include "@std/math/derived/point.jhp"

theorem allDegrees(n: Nat)
    -> GroupIso(PointPi(n), Bool, simplicialPiGroup[fst(derivedPoint)](snd(derivedPoint), n), fst(f2Add)) {
    pointHomotopy(n)
}

theorem oneSurvives(n: Nat) -> Path(PointPi(n), pointClass(n, true), pointClass(n, false)) -> Empty {
    pointDistinct(n)
}
```

## The simplicial ring

The construction works over any small commutative ring A. Write
R = A[ε]/(ε²). The [dual extension](../lib/math/algebra/dualextension.jhp)
represents a + bε by a pair. Iterating it gives two rings in each degree.

| Ring | Degree n | Last variable at the last face |
| --- | --- | --- |
| Resolution P | R[t₁,…,tₙ]/(t₁²,…,tₙ²) | ε |
| Base change B | A[t₁,…,tₙ]/(t₁²,…,tₙ²) | 0 |

An n-simplex has n internal cuts and two endpoints. A monotone map
of vertices acts on cuts by inverse image. The
[interval description of Δᵒᵖ](https://www.math.uchicago.edu/~may/IMA/Incoming/Joyal/1NoteJan2007.pdf#page=89)
gives [the indexing category](../lib/math/derived/simplex.jhp).
[Substitution](../lib/math/derived/operators.jhp) sends an internal cut
to a variable, the low endpoint to zero and the high endpoint to
the value in the table. The first face sets t₁ to zero, inner faces
identify adjacent variables and degeneracies insert a gap. Identity
and composition hold for all operators.

[SimplicialRing](../lib/math/derived/simplicial.jhp) fixes a family of
carriers `X`. It stores a commutative ring in every degree and a
`FunctorOn` from `simplexOpposite` to [ringCategory](../lib/math/category/ringcategory.jhp).
Use `simplicialFunctor` to get the full functor. Its arrow map is `act`.
`actId` and `actCompose` evaluate the two functor laws at an element.
A `SimplicialHom` is a natural transformation of these functors.

For example, write an element of B₂ as a + bt₂ + ct₁ + dt₁t₂.
Its three faces are a + bt, a + (b+c)t and a + ct. The first two
vanish precisely when a, b and c vanish. The last face then kills
the remaining term dt₁t₂.

## Moore normalization

In degree n, intersect the kernels of d₀ through dₙ₋₁. In degree zero
take the whole additive group. The [Moore differential](../lib/math/derived/moore.jhp)
is the last face. Its square vanishes by the simplicial identities.
The [usual sign convention](https://stacks.math.columbia.edu/tag/0194)
multiplies this face by (−1)ⁿ. This leaves kernels and images unchanged
and agrees with our formula in characteristic two.

[Normal form](../lib/math/derived/normal.jhp) follows by induction. In a
pair (x,y) the first face kills exactly those pairs with x = 0.
On (0,y) the remaining kernel conditions reduce to those on y.
The normalized group therefore has one basis element t₁⋯tₙ in
each degree, with the empty product in degree zero.
[The last face](../lib/math/derived/differential.jhp) acts on its
coefficient by multiplication by the high endpoint.

1. On P the differential sends (a,b) to (0,a). Every cycle (0,b)
   lifts to (b,0), also at the kernel of the augmentation R → A.
   This proves [exactness](../lib/math/derived/resolution.jhp).
2. Tensoring with A over R gives zero differentials.
   [The tensor calculation](../lib/math/derived/tensor.jhp) checks the
   universal property for balanced maps on the free rank-one modules
   and the action of the differential on pure tensors.
3. [Homology](../lib/math/derived/homology.jhp) is the group of cycles
   modulo the image of the incoming map. The image uses propositional
   truncation. [The isomorphism](../lib/math/derived/groups.jhp) reads the
   top coefficient and proves both inverse laws and additivity on
   this quotient.

## What the model certifies

```jihoop
include "@std/math/derived.jhp"

theorem resolved : ResolvedSquare[DualF2, Bool, fst(derivedPoint)](
    dualRing, f2CommRing, dualResidue, snd(derivedPoint)) {
    pointModel
}
```

[ResolvedSquare](../lib/math/derived/model.jhp) packages an augmented
simplicial R-algebra P → A with explicit [free module coordinates](../lib/math/derived/free.jhp)
indexed by n bits in degree n. The [augmentation](../lib/math/derived/augmentation.jhp)
induces the ring coequalizer of the two faces in degree one
and an isomorphism on the degree-zero homology quotient.
[All higher groups of P](../lib/math/derived/exact.jhp) are contractible.
The same residue map R → A is used to form the
[pushout](../lib/math/derived/pushout.jhp) P ⊗_R A. Its universal property
quantifies over arbitrary simplicial commutative rings.

The interpretation as a derived affine fiber product uses the standard
[derived tensor product description](https://arxiv.org/pdf/1401.1044#page=33).
For ordinary rings the homotopy groups are Tor, computed by
[tensoring a free resolution](https://stacks.math.columbia.edu/tag/00LY).

### Why the resolution works

The proof checks the particular resolution and its strict pushout.
Here is the external comparison argument. The free ranks concern
**modules**. The rings in the table have square-zero relations.

* The augmentation P → A is surjective in every degree by the scalar
  section. It induces the required isomorphisms on homotopy groups.
  Hence it is a trivial fibration. A cofibrant replacement Q → A
  lifts to a map Q → P over A. Each Qₙ is a retract of a polynomial
  R-algebra and is projective as an R-module. See Mathew on
  [simplicial commutative rings, pp. 3–7](https://math.uchicago.edu/~amathew/SCR.pdf#page=3).
* Normalization is a [natural direct summand](https://stacks.math.columbia.edu/tag/0194)
  in each degree. The normalized map compares two projective
  resolutions of A. By the [comparison theorem](https://stacks.math.columbia.edu/tag/0643)
  it is a chain homotopy equivalence.
* Tensoring over R with A preserves this homotopy equivalence.
  It also commutes with the split normalization. Thus Q ⊗_R A and
  P ⊗_R A are weakly equivalent as simplicial rings.

This general comparison, localization at weak equivalences and
gluing of derived affines are outside the formalization.

## The structure sheaf

[The main theorem](../lib/math/derived.jhp) `derivedSelfIntersection`
constructs a simplicial commutative ring sheaf on the space Spec(𝔽₂).
In each degree it uses the [locally constant sheaf](../lib/math/derived/sheaf.jhp)
with stalk Bₙ. Every simplex operator acts by unital ring maps on
sections and commutes with restriction.

[simplicialSections](../lib/math/derived/sections.jhp) assembles those
maps on each open into a `SimplicialRing.{1}`. Its elements are sections
in `Type1`. The same definition at level zero describes the stalks.
Restriction between opens gives a natural transformation, so it
commutes with every face and degeneracy.

```jihoop
include "@std/math/derived/sections.jhp"

def restrictDiagram(T: Space, W: SimplicialSheaf(T), U: Open(T), V: Open(T), v: SubOpen(T, V, U))
    -> SimplicialHom.{1}[sectionFamily(T, W, U), sectionFamily(T, W, V)](
        simplicialSections(T, W, U), simplicialSections(T, W, V)) {
    simplicialRestriction(T, W, U, V, v)
}
```

[Evaluation at the unique point](../lib/math/derived/structure.jhp)
identifies the global sections in each degree with Bₙ, compatibly
with all operators. The map in degree zero sends b to b/1. It takes
regular sections to regular sections and exhibits each stalk of
the ordinary structure sheaf as the ring of components. The same
theorem identifies the simplicial stalk as a resolved tensor square
and computes all its additive homotopy groups.

## Ordinary truncation

```jihoop
include "@std/math/derived/ordinary.jhp"

theorem onePoint : Sigma(p: Points(fst(fst(ordinaryPoint))),
    (q: Points(fst(fst(ordinaryPoint)))) -> Path(Points(fst(fst(ordinaryPoint))), p, q)) {
    singlePoint
}
```

[The ring of components](../lib/math/derived/truncation.jhp) of B is A
by the coequalizer property. At 𝔽₂ the map on vertices agrees
with the homology calculation by `pointPiZero`. The theorem
`pointTruncation` uses the actual structure sheaf of `ordinaryPoint`.
[The ordinary self-intersection](../lib/math/derived/ordinary.jhp) has
the universal property of the scheme pullback with both projections
the identity. Maps into Spec(𝔽₂) agree on every stalk because they
agree on 0 and 1. The theorem `pointNotDiscrete` rules out an
equivalence with the positive homotopy of any constant ring.

## Checking and computation

Use `@std/math/derived.jhp` for the whole proof. For smaller imports,
`@std/math/derived/model.jhp` gives the resolution and pushout,
`@std/math/derived/point.jhp` the homotopy groups, and
`@std/math/derived/ordinary.jhp` the scheme comparison.
The complete proof fits the [default checker limits](compiler.md).
The order of evaluation matters for concrete degrees. For example,
with n = 4, checking `readPoint(n, pointClass(n, true))` against
`true` by `refl` exceeded the default 4,000,000 work units for one
declaration in jihoop 0.6.0. Each new degree doubles the number
of coefficients in the expanded ring.

Use [`classCoordinate(n, b)`](../lib/math/derived/point.jhp) for this
calculation. It composes the same maps while n is still a variable,
so the checker can simplify the composition before expanding the
intermediate rings. Even at n = 100, `refl` then works for arbitrary b.
Run `out/jihoop check --offline --cubical-stats lib/math/derived.jhp`
to see the cost of each declaration in the proof.

[The regression tests](../tests/derived.py) check 96 substitutions,
a round trip in degree 100 and three invalid claims.
[Cubical Agda](../tests/CheckDerived.agda) independently
checks the normalized form, differential, cycle lifts and quotient
by working directly with pairs of coefficients. Run
[`./dev test --agda`](bootstrap.md#independent-mathematical-checks)
for that calculation.
