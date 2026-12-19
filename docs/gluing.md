# Gluing schemes along open immersions

Take two copies of a space with two points. Identify the first point
of one copy with the first point of the other. You expect three points.
For schemes you also need a ring of germs at the shared point and
a rule for recognizing regular sections. The [two-point example](../tests/gluescheme.jhp)
uses $\operatorname{Spec}(\mathbb F_2\times\mathbb F_2)$ and proves
that the unshared point stays separate.

## Give the common open twice

Start with open immersions $j:Z\to X$ and $k:Z\to Y$.
[`glueSchemes`](../lib/libmath/gluing/scheme.jhp) returns a scheme $S$,
two open immersions $l:X\to S$ and $r:Y\to S$, and a certificate
`GlueDiagram`. To glue two copies of $X$ along $U$, supply the
same open immersion twice. Save each code block in a separate file
and run `jihoop check --offline demo.jhp`.

```jihoop check
import "@libmath/gluing.jhp" *

def doubled(X: Scheme, U: Scheme, j: OpenImmersion(fst(U), fst(X))) ->
    SchemeGluing(U, X, X, j, j) {
    glueSchemes(U, X, X, j, j)
}

def underlying(X: Scheme, U: Scheme, j: OpenImmersion(fst(U), fst(X))) ->
    Scheme { fst(doubled(X, U, j)) }
```

[`GlueDiagram`](../lib/libmath/gluing/diagram.jhp) records three facts.

1. The images of $l$ and $r$ cover $S$.
2. The two maps $lj$ and $rk$ agree as morphisms, including their
   action on stalks.
3. Whenever two chart points have equal images in $S$, a point of $Z$
   maps to both of them.

The construction uses [two partial coordinates](../lib/libmath/gluing/points.jhp)
for each point. A point supplied by one chart has a coordinate in
the other exactly on the overlap. Images of chart opens generate the
[topology](../lib/libmath/gluing/space.jhp). Compatible germs form the
[stalk ring](../lib/libmath/gluing/stalkring.jhp). A chart through the
point identifies this ring with its own stalk, so the ring is local.
[Local generators](../lib/libmath/gluing/generators.jhp) define regularity.
The last step transports local affineness through the two chart immersions.

## Maps out of the union

To give a map $S\to T$, give maps $X\to T$ and $Y\to T$ whose
restrictions to $Z$ agree. This is the pushout property. The theorem
works already for locally ringed spaces. Use `fst(S)` for the locally
ringed space of a scheme `S`.

```jihoop check
import "@libmath/gluing.jhp" *

theorem maps(Z: LocallyRingedSpace, X: LocallyRingedSpace, Y: LocallyRingedSpace,
    j: OpenImmersion(Z, X), k: OpenImmersion(Z, Y), S: LocallyRingedSpace,
    l: OpenImmersion(X, S), r: OpenImmersion(Y, S), d: GlueDiagram(Z, X, Y, j, k, S, l, r),
    T: LocallyRingedSpace) -> Equiv(LRMorphism(S, T), MatchingMorphisms(Z, X, Y, j, k, T)) {
    glueUniversal(Z, X, Y, j, k, S, l, r, d, T)
}
```

The forward map restricts to the two charts. The inverse builds a
morphism and proves its two restriction equations. Applying this to
two presentations gives [`glueIso`](../lib/libmath/gluing/uniqueness.jhp).
The isomorphism respecting both chart maps is unique. See
[gluing along the identity](../tests/gluepushout.jhp) for a short test.

## Maps into the overlap

The same square is also a pullback. A map $W\to Z$ amounts to maps
$W\to X$ and $W\to Y$ with equal composites into $S$.
[`intersectionIso`](../lib/libmath/gluing/intersection.jhp) identifies
$Z$ with the open subscheme on $l(X)\cap r(Y)$.

```jihoop check
import "@libmath/geometry/immersion.jhp" { OpenImmersion }
import "@libmath/geometry/morphism.jhp" { LRMorphism }
import "@libmath/geometry/ringsheaf.jhp" { LocallyRingedSpace }
import "@libmath/gluing/diagram.jhp" { GlueDiagram }
import "@libmath/gluing/intersectionpullback.jhp" { IntersectionMaps, intersectionUniversal }

theorem overlap(W: LocallyRingedSpace, Z: LocallyRingedSpace,
    X: LocallyRingedSpace, Y: LocallyRingedSpace, j: OpenImmersion(Z, X), k: OpenImmersion(Z, Y),
    S: LocallyRingedSpace, l: OpenImmersion(X, S), r: OpenImmersion(Y, S),
    d: GlueDiagram(Z, X, Y, j, k, S, l, r)) ->
    Equiv(LRMorphism(W, Z), IntersectionMaps(W, X, Y, S, l, r)) {
    intersectionUniversal(W, Z, X, Y, j, k, S, l, r, d)
}
```

## Global functions

A function on $S$ is a pair of functions agreeing on $Z$.
The isomorphism respects addition, multiplication and the unit.

$$
\Gamma(S,\mathcal O)\ \cong\
\Gamma(X,\mathcal O)\times_{\Gamma(Z,\mathcal O)}\Gamma(Y,\mathcal O).
$$

```jihoop check
import "@libmath/gluing.jhp" *

def functions(Z: LocallyRingedSpace, X: LocallyRingedSpace, Y: LocallyRingedSpace,
    j: OpenImmersion(Z, X), k: OpenImmersion(Z, Y), S: LocallyRingedSpace,
    l: OpenImmersion(X, S), r: OpenImmersion(Y, S), d: GlueDiagram(Z, X, Y, j, k, S, l, r)) ->
    RingEquiv(Global(S), MatchingGlobal(Z, X, Y, j, k), globalRing(S), matchingGlobalRing(Z, X, Y, j, k)) {
    globalGlueRingEquiv(Z, X, Y, j, k, S, l, r, d)
}
```

To compute this ring in coordinates, combine the formula with
[affine recovery](affine.md). For a local ring $A$ and a map
$\operatorname{Spec} A\to S$, the image of the closed point lies in a chart. The
preimage of that chart is the whole spectrum.
[`byLocalCharts`](../lib/libmath/gluing/localcharts.jhp) therefore lets
you prove a proposition by treating the two factorizations separately.
On the overlap it does not choose a preferred chart.

The [projective line](projective.md) uses this construction with
two affine lines and the coordinate change $u=1/t$. The code here
covers two open immersions. For the classical construction with a
family of charts see the [Stacks Project on gluing schemes](https://stacks.math.columbia.edu/tag/01JA).
