# Algebraic geometry and schemes

Start with a ring with two independent coordinates. The spectrum of
𝔽₂ × 𝔽₂ has two points, one for each projection. A section can have a
different value on each point. The [example](../examples/scheme.jhp)
glues the two values and pulls the result back along both chart maps.

```sh
out/jihoop check lib/libmath/geometry.jhp
out/jihoop run examples/scheme.jhp
```

```text
Spec(F2 x F2)
a       D(a)    glue(L,R)
(0,0)   {}      (0,0)
(1,0)   {L}     (1,0)
(0,1)   {R}     (0,1)
(1,1)   {L, R}  (1,1)
```

Read the second row with `a = (1,0)`. The element is invertible at
the left point alone. Independently, put the constant function 1 on
the left chart and 0 on the right chart. They agree on their empty
overlap. The last column evaluates the glued section at both points.

Each `jihoop` block below is a separate file. Save one as `demo.jhp` and
run `jihoop check demo.jhp`. The imports work with an offline installation.

```jihoop check
import "@libmath/geometry/scheme.jhp" { GlobalSections }
import "@libmath/geometry/spectrum.jhp" { Spec }
import "@libmath/geometry/twopoints.jhp" { F2Pair, twoPoints, twoRing }
import "@libmath/geometry/twosections.jhp" { glueBits, readGlobal, twoGlobalSections, twoScheme }

theorem pointLabels : Equiv(Spec(twoRing), Bool) { twoPoints }

theorem readBoth(l: Bool, r: Bool)
    -> Path(F2Pair, readGlobal(glueBits(l, r)), (l, r)) { refl }

theorem recoverAll : Equiv(GlobalSections(twoScheme), F2Pair) {
    twoGlobalSections
}
```

The first and last proofs quantify over **all** points and all global
sections. Only `readBoth` reduces directly on two Boolean inputs.

## Ideals and localization

[commutative.jhp](../lib/libmath/commutative.jhp) extends the
[ring library](algebra.md) with unital maps, ideals, products, quotients
and localizations. `C : CommRing(A)` gives the ring structure on `A`.
Use `fst(C)` when an operation takes a ring without a commutativity proof.

```jihoop check
import "@libmath/commutative.jhp" {
    CommRing, Ideal, IsUnit, QuotRing, awayHom, awayRing, awayUnit, residue, residueKernel,
    ringZero
}

theorem killed[A: Type](C: CommRing(A), P: A -> Type, I: Ideal(C, P), x: A)
    -> Equiv(Path(QuotRing(C, P), residue(C, P, x),
        residue(C, P, ringZero(fst(C)))), P(x)) {
    residueKernel(C, P, I, x)
}

theorem invert[A: Type](C: CommRing(A), f: A)
    -> IsUnit(awayRing(C, f), fst(awayHom(C, f))(f)) {
    awayUnit(C, f)
}
```

* An [ideal](../lib/libmath/algebra/ideal.jhp) is an additive subgroup
  closed under multiplication by ring elements. `prePrime` pulls a
  prime ideal back along a ring homomorphism.
* [Quotient rings](../lib/libmath/algebra/quotring.jhp) use additive
  cosets. `liftResidue` descends a homomorphism killing the ideal.
  `residueExt` proves uniqueness by comparing maps on representatives.
* A [fraction](../lib/libmath/algebra/fraction.jhp) is a numerator paired
  with an allowed denominator. Two representatives agree when they
  admit a common expansion, multiplying each numerator and denominator
  by the same allowed factor on that side. The factors on the two sides
  can differ. `fractionEffective` recovers mere existence of such an
  expansion from an equality in the quotient.
* [Localization](../lib/libmath/algebra/localization.jhp) constructs the
  ring and inverts every denominator. [liftLocalization](../lib/libmath/algebra/loclift.jhp)
  extends a homomorphism that inverts them. `locLiftBeta` and
  `localizationExt` give the computation and uniqueness laws.
  [Away(C, f)](../lib/libmath/algebra/away.jhp) uses the powers of `f`.

For example, multiplying both entries of (0,1)/1 by (1,0) gives
(0,0)/(1,0). This is a valid expansion in the left stalk. Cancelling
(1,0) in the original ring would give a false equality. See
[killedOnLeft](../tests/scheme.jhp) and the
[usual localization relation](https://stacks.math.columbia.edu/tag/00CM).

## Points and the role of excluded middle

A [point](../lib/libmath/geometry/spectrum.jhp) `p : Spec(C)` consists of
a predicate `S = fst(p)` and a proof of `PrimeFilter(C, S)`. Think of
`S(f)` as positive evidence that `f` is available as a denominator
at `p`. The laws say that membership is a proposition, 1 belongs,
0 is excluded, a product belongs exactly when both factors do, and
membership of a sum implies membership of at least one summand.
[Or](../lib/libmath/foundations/disjunction.jhp) is a propositionally
truncated sum.

```jihoop check
import "@libmath/algebra/ring.jhp" { CommRing, times }
import "@libmath/foundations/product.jhp" { Prod }
import "@libmath/geometry/prime.jhp" { DecidablePoints, DecidablePrimes, primeCorrespondence }
import "@libmath/geometry/spectrum.jhp" { Spec, basicOpen, basicOpenMul }

theorem productOpen[A: Type](C: CommRing(A), f: A, g: A)
    -> Path(Spec(C) -> Type, basicOpen(C, times(fst(C), f, g)),
        fn p => Prod(basicOpen(C, f, p), basicOpen(C, g, p))) {
    basicOpenMul(C, f, g)
}

theorem byComplement[A: Type](C: CommRing(A))
    -> Equiv(DecidablePrimes(C), DecidablePoints(C)) {
    primeCorrespondence(C)
}
```

The ordinary `PrimeIdeal(C, P)` requires a proper ideal and the
implication `P(fg) → P(f) ∨ P(g)`. Both that definition and the
construction of the multiplicative system `outsidePrime` work
constructively. The extra step occurs when setting `S(f) = ¬ P(f)`.
From `¬ P(f+g)` we can exclude simultaneous membership of `f` and `g`.
Producing `¬ P(f) ∨ ¬ P(g)` requires more information in general.
[Outside the ideal](../lib/libmath/geometry/prime.jhp), `outsideSum`
takes a decision about `P(f)` alone. If `f` belongs, `g` must be outside.
Otherwise the first alternative holds.

`primePoint` takes a decision procedure for membership in a given prime.
`vanishingIdeal` always constructs the ideal of elements outside a
point's filter. `vanishingPrime` proves primality given decidable
filter membership. `primeCorrespondence` checks both round trips,
including the decision data. No global excluded middle is assumed.
For a [field](../lib/libmath/geometry/fieldspec.jhp) any two points
coincide, since every nonzero element is a unit. A test for zero
suffices for the local sum law and thus for constructing a point.

## From basic opens to a sheaf

[Space](../lib/libmath/geometry/space.jhp) has a set of points in `Type1`,
a small basis with a top element and binary intersections, and small
membership propositions. An open contains a basic neighborhood of
each of its points. `unionOpen` takes a small family of opens.
[zariski(C)](../lib/libmath/geometry/zariski.jhp) uses ring elements as
indices and `D(f)` as basis opens. `closedLocus` expresses `V(I)` by
negating membership in the union of the `D(f)` for `f` in `I`.

$$
D(f)\cap D(g)=D(fg),\qquad
V(I)=\operatorname{Spec}(C)\setminus\bigcup_{f\in I}D(f).
$$

```jihoop check
import "@libmath/algebra/localring.jhp" { IsLocal }
import "@libmath/algebra/ring.jhp" { CommRing }
import "@libmath/geometry/gluing.jhp" { MatchingFamily, sheafEquiv }
import "@libmath/geometry/sheaf.jhp" { Section, Sheaf }
import "@libmath/geometry/space.jhp" { Open, OpenCover, Space }
import "@libmath/geometry/spectrum.jhp" { Spec }
import "@libmath/geometry/stalk.jhp" { stalkLocal, stalkRing }
import "@libmath/geometry/structure.jhp" { RegularFunctions, fractionSection }
import "@libmath/geometry/zariski.jhp" { distinguished }

def regularFraction[A: Type](C: CommRing(A), a: A, s: A)
    -> RegularFunctions(C, distinguished(C, s)) {
    fractionSection(C, a, s)
}

theorem localAtPoint[A: Type](C: CommRing(A), p: Spec(C))
    -> IsLocal(stalkRing(C, p)) {
    stalkLocal(C, p)
}

theorem fromPieces(T: Space, H: Sheaf(T), U: Open(T), I: Type,
    V: I -> Open(T), c: OpenCover(T, U, I, V))
    -> Equiv(Section(T, H, U), MatchingFamily(T, H, I, V)) {
    sheafEquiv(T, H, U, I, V, c)
}
```

The [stalk](../lib/libmath/geometry/stalk.jhp) at `p` localizes at
`pointDen(C, p)`. A fraction is a unit exactly when its numerator
belongs to the filter. This gives `stalkLocal` using the sum law.
[Local rings](../lib/libmath/algebra/localring.jhp) require 1 ≠ 0 and the
law that a unit sum has a unit summand.

A [sheaf](../lib/libmath/geometry/sheaf.jhp) is presented by sets of germ
values and a small collection of formulas on opens. Every germ has a
representative. Equality of representatives at a point persists on a
neighborhood. A section on `U` assigns a germ at each point of `U` and
locally agrees with one formula. [sameGerm](../lib/libmath/geometry/germs.jhp)
and `germValue` compare germ equality with local agreement of sections.
The [structure sheaf](../lib/libmath/geometry/structure.jhp) uses formulas
`a/s` on `D(s)`. A common expansion of fractions at a point supplies the
denominators needed for their equality on a neighborhood.

[OpenCover](../lib/libmath/geometry/space.jhp) requires mere existence of
a covering index at each point. For compatible local sections there
is a unique possible germ value there. This lets
[glueSections](../lib/libmath/geometry/gluing.jhp) construct a section
without choosing a preferred index. `sheafEquiv` pairs `restrictCover`
with gluing and proves both round trips using `glueRestricts` and
`glueUnique`.

[openCategory](../lib/libmath/geometry/presheaf.jhp) has opens as objects
and inclusions as arrows. `sectionPresheaf` uses the same restriction
maps as the sheaf, so the [Yoneda lemma](yoneda.md) applies directly.

```jihoop check
import "@libmath/category/presheaf.jhp" { NatTrans }
import "@libmath/category/yoneda.jhp" { representable, yoneda }
import "@libmath/geometry/presheaf.jhp" { openCategory, sectionPresheaf }
import "@libmath/geometry/sheaf.jhp" { Section, Sheaf }
import "@libmath/geometry/space.jhp" { Open, Space }

theorem sectionsAt(T: Space, H: Sheaf(T), U: Open(T))
    -> Equiv(NatTrans.{1, 1, 1}(openCategory(T), representable(openCategory(T), U),
        sectionPresheaf(T, H)), Section(T, H, U)) {
    yoneda(openCategory(T), U, sectionPresheaf(T, H))
}
```

For a sheaf of rings, [sectionRing](../lib/libmath/geometry/sectionring.jhp)
gives a `CommRing` on every type of sections. `restrictRingHom` preserves
the ring operations, and `sectionEvaluation` maps a section into a stalk.
[ringPresheaf](../lib/libmath/geometry/ringpresheaf.jhp) packages the same
restrictions into a functor from the opposite of `openCategory(T)` to
`ringCategory.{1}`.

## Schemes and open subschemes

A [locally ringed space](../lib/libmath/geometry/ringsheaf.jhp) carries a
sheaf of rings with local stalks. An [open immersion](../lib/libmath/geometry/immersion.jhp)
is a morphism that is injective and open on points and induces
equivalences on stalks. An affine chart is an open immersion from
`affineSpace(C)`. A [scheme](../lib/libmath/geometry/scheme.jhp) is a
locally ringed space with an affine neighborhood at every point.
`schemeFromAtlas` accepts an explicit choice of chart at each point.

```jihoop check
import "@libmath/algebra/away.jhp" { awayRing }
import "@libmath/algebra/ring.jhp" { CommRing }
import "@libmath/geometry/isomorphism.jhp" { SchemeIso }
import "@libmath/geometry/openscheme.jhp" {
    MapsInto, distinguishedAffine, openScheme, openUniversal, principalIso
}
import "@libmath/geometry/scheme.jhp" {
    IsAffine, Scheme, SchemeMorphism, affineScheme, schemeSpace
}
import "@libmath/geometry/space.jhp" { Open }
import "@libmath/geometry/zariski.jhp" { distinguished }

def basicScheme[A: Type](C: CommRing(A), f: A) -> Scheme {
    openScheme(affineScheme(C), distinguished(C, f))
}

theorem basicAffine[A: Type](C: CommRing(A), f: A)
    -> IsAffine(basicScheme(C, f)) {
    distinguishedAffine(C, f)
}

def identifyOpen[A: Type](C: CommRing(A), f: A)
    -> SchemeIso(affineScheme(awayRing(C, f)), basicScheme(C, f)) {
    principalIso(C, f)
}

theorem mapsToOpen(X: Scheme, Y: Scheme, U: Open(schemeSpace(Y)))
    -> Equiv(SchemeMorphism(X, openScheme(Y, U)), MapsInto(X, Y, U)) {
    openUniversal(X, Y, U)
}
```

[principalChart](../lib/libmath/geometry/principal.jhp) gives an open
immersion from Spec(A[1/f]) with image D(f). Its [map on points](../lib/libmath/geometry/awaypoint.jhp)
extends a point of D(f) by mapping the localization into that point's
local ring. The [maps on stalks](../lib/libmath/geometry/awaystalk.jhp)
have inverses. [affineBasis](../lib/libmath/geometry/openscheme.jhp)
refines a chart by such a principal open inside any specified open
neighborhood. This proves that `openScheme(X, U)` is a scheme.
`openSections` identifies its global sections with sections on `U`.

The inverse in [immersionIso](../lib/libmath/geometry/isomorphism.jhp)
uses surjectivity onto the specified open. It takes the unique preimage
of a point and inverts the [maps on stalks](../lib/libmath/geometry/inversestalk.jhp).
To check regularity, [reflectRegular](../lib/libmath/geometry/reflection.jhp)
compares a candidate section with a local representative of its germ
after pullback. An open map sends the resulting neighborhood to an open
neighborhood, and injectivity on stalks reflects equality there.
`chartIso` applies this to a chart and the open subscheme on its image.
`principalIso` specializes the result to D(f).

## Morphisms and global sections

A [morphism](../lib/libmath/geometry/morphism.jhp) is continuous on points
and pulls germs back by local ring homomorphisms preserving regular
sections. `pullRingMap` and `pullRestrict` give compatibility with the
ring operations and restriction. Identities and associativity hold as
paths of whole morphisms. [schemeCategory](../lib/libmath/geometry/schemecategory.jhp)
uses these laws. [specFunctor](../lib/libmath/geometry/specfunctor.jhp)
sends a small ring to its affine scheme and reverses arrows.
`globalSectionsFunctor` sends a scheme to its ring of global sections
in `Type1`, also reversing arrows.

```jihoop check
import "@libmath/geometry.jhp" {
    CommRing, GlobalSections, RingHom, Scheme, SchemeMorphism, affineMap, affineScheme,
    affineUniversal, globalRing
}

def inducedSchemeMap[A: Type, B: Type](C: CommRing(A), D: CommRing(B), h: RingHom(A, B, C, D))
    -> SchemeMorphism(affineScheme(D), affineScheme(C)) {
    affineMap[A, B](C, D, h)
}

theorem intoAffine[A: Type](C: CommRing(A), X: Scheme)
    -> Equiv(SchemeMorphism(X, affineScheme(C)),
        RingHom(A, GlobalSections(X), C, globalRing(fst(X)))) {
    affineUniversal(C, fst(X))
}
```

[Coordinates](../lib/libmath/geometry/coordinates.jhp) is the type of ring
homomorphisms on the right. `makeCoordinates` turns pointwise proofs
into equations of whole sections. `evaluateAt` composes a homomorphism
with evaluation at a point. [globalLaws and globalMap](../lib/libmath/geometry/global.jhp)
extract and supply the proofs of the ring laws on global sections.
The canonical ring map `globalElement(C)` sends `a` to `a/1`.
[affineUniversal](../lib/libmath/geometry/affineuniversal.jhp) works for
any locally ringed source. One direction pulls back the canonical
sections. In the other, the inverse image of the units of each stalk
gives a point of Spec(A). [Openness of the unit locus](../lib/libmath/geometry/unitopen.jhp)
gives continuity, and [localization](../lib/libmath/geometry/coordinatepull.jhp)
produces the map on stalks.

## Recovering a local ring

If the ring is local, its units form a point `closedPoint(C, l)`.
Every basic open through this point has a unit as its index, so
every neighborhood of the point is the entire space. Two global
sections with equal germs there must agree everywhere. Localizing
at units leaves the ring unchanged, so evaluating that germ gives
an inverse to `globalElement(C)`. This proves the equivalence for
[any local ring](../lib/libmath/geometry/localspec.jhp).

```jihoop check
import "@libmath/algebra/localring.jhp" { IsLocal }
import "@libmath/algebra/ring.jhp" { CommRing }
import "@libmath/geometry/affine.jhp" { affineSpace }
import "@libmath/geometry/global.jhp" { GlobalLaws, globalElementLaws }
import "@libmath/geometry/localspec.jhp" { localGlobalSections }
import "@libmath/geometry/scheme.jhp" { GlobalSections, affineScheme }

theorem localRecovery[A: Type](C: CommRing(A), l: IsLocal(C))
    -> Equiv(A, GlobalSections(affineScheme(C))) {
    localGlobalSections(C, l)
}

theorem localOperations[A: Type](C: CommRing(A), l: IsLocal(C))
    -> GlobalLaws(C, affineSpace(C), fst(localGlobalSections(C, l))) {
    globalElementLaws(C)
}
```

For a general ring, [affine recovery](affine.md) describes the
hypotheses for finding a common numerator. To build a scheme from
two such charts see [gluing along open immersions](gluing.md).

## A point with a nonzero nilpotent

Change the multiplication on the same four pairs. Interpret `(a,b)`
as $a+b\varepsilon$ with $\varepsilon^2=0$. In the [dual numbers](../lib/libmath/algebra/dual.jhp)
over 𝔽₂, squaring gives `(a,0)`. If a is 0 the element is nilpotent
and belongs to no denominator filter. If a is 1 it is a unit. Thus
the [spectrum](../lib/libmath/geometry/fatpoint.jhp) has exactly one point.

```jihoop check
import "@libmath/algebra/dual.jhp" { dualRing }
import "@libmath/foundations/empty.jhp" { Empty }
import "@libmath/geometry/affine.jhp" { structureRingSheaf }
import "@libmath/geometry/fatpoint.jhp" {
    fatPoint, fatZero, infinitesimal, infinitesimalNonzero, infinitesimalSquare, onlyDualPoint,
    originDual
}
import "@libmath/geometry/ringsheaf.jhp" { sectionMul }
import "@libmath/geometry/scheme.jhp" { GlobalSections }
import "@libmath/geometry/space.jhp" { whole }
import "@libmath/geometry/spectrum.jhp" { Spec }
import "@libmath/geometry/zariski.jhp" { zariski }

theorem onePoint(p: Spec(dualRing)) -> Path(Spec(dualRing), originDual, p) {
    onlyDualPoint(p)
}

theorem survives : Path(GlobalSections(fatPoint), infinitesimal, fatZero) -> Empty {
    infinitesimalNonzero
}

theorem squareVanishes : Path(GlobalSections(fatPoint),
    sectionMul(zariski(dualRing), structureRingSheaf(dualRing), whole(zariski(dualRing)),
        infinitesimal, infinitesimal), fatZero) {
    infinitesimalSquare
}
```

The germ of ε retains its second coordinate. Pulling the same section
back along the residue map Spec(𝔽₂) → Spec(𝔽₂[ε]/(ε²)) gives zero,
as checked by `infinitesimalResidue`. This explains why the structure
sheaf records germ values in local rings even on a space with one point.

The same ε also encodes a [tangent vector](differential.md). Substituting
a + bε for a coordinate keeps its value a and records the direction b.
The [de Rham calculation](derham.md) over 𝔽₂ finds a nonzero class
represented by ε dε. To see a contribution from the overlap of two
affine charts, see [the projective line](projective.md).

The [derived self-intersection](derived.md#a-derived-self-intersection) computes what happens
when we intersect this point with itself over the dual numbers.
Its ordinary truncation has one point, and its ring of functions
has a nonzero homotopy group in every positive degree.

## Scope and checks

The library uses points. It assumes neither a supply of prime ideals
nor a choice function on open covers. In `Near`, `Regular` and
`LocallyAffine` a witness can involve data in `Type1`. Mere existence
is encoded by elimination into any **small proposition**. These
interfaces do not extract a chosen witness or assume resizing.

For [the two points](../lib/libmath/geometry/twopoints.jhp), the
idempotents (1,0) and (0,1) add to 1 and multiply to 0. Their opens
cover and are disjoint. Each point therefore has a unique label,
and `twoDiscrete` proves every small subset is open.
[twoStalks and twoGlobalSections](../lib/libmath/geometry/twosections.jhp)
identify both stalks with 𝔽₂ and the global sections with 𝔽₂ × 𝔽₂.
[The two charts](../lib/libmath/geometry/twocharts.jhp) come from the
projections. Neither chart covers the space on its own.

For arbitrary `A` this development does not assert that
`A → Γ(Spec A)` is an equivalence. For comparison, see the Stacks
Project on [affine schemes](https://stacks.math.columbia.edu/tag/01HR),
[open immersions](https://stacks.math.columbia.edu/tag/01HD),
[principal opens](https://stacks.math.columbia.edu/tag/01I3) and
[maps to an affine target](https://stacks.math.columbia.edu/tag/01I1).
A different constructive approach uses the Zariski lattice in
[Zeuner and Mörtberg's formalization of affine schemes](https://drops.dagstuhl.de/entities/document/10.4230/LIPIcs.TYPES.2022.14).

## Independent check

[CheckGeometry.agda](../tests/CheckGeometry.agda) proves the basic open
product law, classifies the points of the Boolean function ring on two
elements, and calculates its stalks by the cross-product relation. It
also checks existence and uniqueness of compatible germ assignments
and the two-point gluing calculation. The general scheme construction
and the local regularity argument are checked in jihoop. Run
[`./dev test --agda`](bootstrap.md#independent-mathematical-checks) for
the independent calculations.
