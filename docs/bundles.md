# Line bundles and global sections

A section of $\mathcal O(1)$ on the [projective line](projective.md)
can look like $2+3t$ in one chart and $3+2u$ in the other. To check
that they describe the same section, substitute $u=t^{-1}$ and change
to the first basis.

$$
t(3+2t^{-1})=2+3t.
$$

The extra factor $t$ records the change of basis. Keep track of
this factor to describe a line bundle, read off its sections and
compare them with the [calculation for twists](twists.md).

## A basis on an open set

A sheaf assigns sections to each open set and restricts them to smaller
opens. If the sections on every member of a cover agree wherever the
members intersect, there is exactly one section on the covered open
with those restrictions. [`IsSheafOnOpens`](../lib/libmath/sheaves/condition.jhp)
states this for covers indexed by a small type. The
[empty cover test](../tests/sheavesdescent.jhp) illustrates why
sections on the empty open must be unique.

A [sheaf of modules](../lib/libmath/sheaves/module.jhp) also lets us
add sections and multiply them by functions. A **line bundle** is such a
sheaf with a cover on which we can choose one basis vector at a time.
A [frame](../lib/libmath/sheaves/line.jhp) on $V$ gives a linear
isomorphism $L(U)\simeq\mathcal O(U)$ for every $U\subseteq V$.
It sends a section to its coefficient in that basis. Restricting the
section or restricting its coefficient gives the same result.

Suppose frames $e$ and $f$ are defined on $V$ and $W$. On their
intersection write $f=ge$. A section $xe=yf$ then satisfies $x=gy$.
[`frameFactor`](../lib/libmath/sheaves/transition.jhp) reads the
coefficient of the **second** basis vector in the first frame.
Swapping the frames gives the inverse coefficient. For three frames,
[`frameCocycle`](../lib/libmath/sheaves/cocycle.jhp) proves
$g_{12}g_{23}=g_{13}$ on the triple intersection.

## Building a line bundle

Start with a cover by $V$ and $W$ and an invertible function $g$ on
their intersection. For a smaller open $U$, take a pair of functions
on $U\cap V$ and $U\cap W$ with $x=gy$ on $U\cap(V\cap W)$.
[`LineSections`](../lib/libmath/line/sections.jhp) stores both functions
and a proof of agreement. To [glue these pairs](../lib/libmath/line/gluing.jhp)
over a cover of $U$, glue the first coordinates and the second coordinates
separately, then check the equation locally.

[`transitionSheaf`](../lib/libmath/line/sheaf.jhp) works for every $g$.
To obtain a basis on the first patch, start with $x$ and solve for $y$.
This uses $g^{-1}$. The second patch uses $x=gy$ directly.

Save each example separately and run `jihoop check --offline demo.jhp`.

```jihoop check
import "@libmath/line.jhp" *

def makeBundle(T: Space, O: RingSheaf(T), V: Open(T), W: Open(T), c: CoversPair(T, V, W),
    g: RingSections(T, O, intersectOpen(T, V, W)), h: InverseTransition(T, O, (V, (W, g)))) ->
    LineBundle(T, O) {
    transitionBundle(T, O, (V, (W, g)), h, c)
}
```

## Checking both directions

There are two ways to check this construction.

- Starting with a function, [`installedFactor`](../lib/libmath/line/factor.jhp)
  recovers it from the two frames of the constructed bundle.
  [The test](../tests/linebundle.jhp) reads the frames at `false` and `true`.
- Starting with a sheaf and two frames, [`framedSheafIso`](../lib/libmath/framed/iso.jhp)
  recovers the sheaf from their transition. The forward map restricts to
  each patch and reads coordinates. The inverse writes the coordinates
  in the given frames and glues the two local sections. Both maps are
  linear and commute with restriction.

```jihoop check
import "@libmath/sheaves.jhp" *

def reconstruct(T: Space, O: RingSheaf(T), L: SheafOfModules(T, O), V: Open(T), W: Open(T),
    e: LineFrame(T, O, L, V), f: LineFrame(T, O, L, W), c: CoversPair(T, V, W)) ->
    SheafModuleIso(T, O, L, transitionSheaf(T, O, frameTransition(T, O, L, V, W, e, f))) {
    framedSheafIso(T, O, L, V, W, e, f, c)
}
```

On [two disjoint affine points](../tests/framedpoints.jhp) the two
coefficients are independent bits. To see a nonconstant change of basis,
[rescale the basis](../tests/sheavesframe.jhp) by $t$ on $D(t)$ over
$\mathbb F_2$. The only nonzero scalar in this field is $1$. At the
dual number $t=1+\varepsilon$, the transition differs from $1$ and
still has an inverse.

## From sections to polynomial pairs

In the standard charts of the projective line, [`ProjectiveChartRings`](../lib/libmath/charts/rings.jhp)
identifies the three rings of functions with $R[t]$, $R[u]$ and
$R[t,t^{-1}]$, including the two restriction maps. Use a Laurent
unit $a$ for the change of basis. A global section gives a pair of
polynomials satisfying

$$
x(t)=a\,y(t^{-1}).
$$

This is precisely a [matching pair](../lib/libmath/twist/classes.jhp).
[`twistGlobalWithValues`](../lib/libmath/line/projective.jhp) identifies
the two chart values and gives the inverse construction. Passing to its
degree-zero Čech class also has an inverse.

```jihoop check
import "@libmath/charts.jhp" *

def compare[R: Type](K: CommRing(R), T: Space, O: RingSheaf(T), V: Open(T), W: Open(T),
    h: ProjectiveChartRings(K, T, O, V, W), a: Laurent(K)) ->
    Equiv(TwistGlobals(K, T, O, V, W, h, a), Cohomology[TwistTerms(K)](twistComplex(K, a), zero)) {
    twistGlobalCech(K, T, O, V, W, h, a)
}
```

## Using a Laurent unit

The matching equation makes sense for any Laurent polynomial. To
construct a line bundle, also supply a proof that the two opens cover
the space and an inverse for the transition.

```jihoop check
import "@libmath/line/atlas.jhp" { projectiveTwistBundle }
import "@libmath/algebra/localring.jhp" { IsUnit }
import "@libmath/algebra/ring.jhp" { CommRing }
import "@libmath/charts/rings.jhp" { ProjectiveChartRings }
import "@libmath/geometry/ringsheaf.jhp" { RingSheaf }
import "@libmath/geometry/space.jhp" { Open, Space }
import "@libmath/laurent/core.jhp" { Laurent, laurentRing }
import "@libmath/sheaves/line.jhp" { LineBundle }
import "@libmath/line/cover.jhp" { CoversPair }

def fromLaurentUnit[R: Type](K: CommRing(R), T: Space, O: RingSheaf(T), V: Open(T), W: Open(T),
    h: ProjectiveChartRings(K, T, O, V, W), c: CoversPair(T, V, W), a: Laurent(K), u: IsUnit(laurentRing(K), a)) ->
    LineBundle(T, O) {
    projectiveTwistBundle(K, T, O, V, W, h, c, a, u)
}
```

## The calculation on the glued scheme

The [standard atlas](../tests/chartsmodel.jhp) uses
[affine recovery](affine.md) for $R[t]$. The assumption
`RadicalDetection(polyRing(K, One))` concerns an ideal $I$ and a basic
open $D(f)$. If at each point of this open some member of $I$ is
nonvanishing, then a power of $f$ belongs to the ideal.
The [localization theorem](../lib/libmath/charts/recovery.jhp) supplies the
corresponding result for the Laurent ring. The construction from a given
cover and transition function above needs no such assumption.

On this atlas [`projectiveTwistBundle`](../lib/libmath/line/atlas.jhp) with
$a=t^n$ gives $\mathcal O(n)$. For $n\geq 0$, the matching equation
determines the second polynomial from the coefficients of the first
in degrees $0,\ldots,n$. If $n<0$, all powers on the right are negative
and all powers on the left are nonnegative. Both polynomials vanish.

| $n$ | $a$ | $\Gamma(\mathbb P^1_R,\mathcal O(n))$ | Jihoop |
| --- | --- | --- | --- |
| $n\geq 0$ | $t^n$ | $R^{n+1}$ | [`nonnegativeGlobals`](../lib/libmath/line/nonnegative.jhp) |
| $n=-m-1$ | $u^{m+1}$ | $0$ | [`negativeGlobals`](../lib/libmath/line/negative.jhp) |

The table describes equivalences of types. `CoefficientBlock(R, suc(n))`
stores the ordered coefficients and `One` represents the unique zero
section. Check the two cases in separate files. First read the coefficient block
for the twist specified by `upperWeight(K, suc(n))`.

```jihoop check
import "@libmath/line/nonnegative.jhp" { nonnegativeGlobals }
import "@libmath/algebra/ring.jhp" { CommRing }
import "@libmath/charts/rings.jhp" { ProjectiveChartRings }
import "@libmath/data/nat.jhp" { Nat, suc }
import "@libmath/geometry/ringsheaf.jhp" { RingSheaf }
import "@libmath/geometry/space.jhp" { Open, Space }
import "@libmath/twist/block.jhp" { CoefficientBlock }
import "@libmath/twist/weight.jhp" { upperWeight }
import "@libmath/line/projective.jhp" { TwistGlobals }

theorem coefficients[R: Type](K: CommRing(R), T: Space, O: RingSheaf(T), V: Open(T), W: Open(T),
    h: ProjectiveChartRings(K, T, O, V, W), n: Nat) ->
    Equiv(TwistGlobals(K, T, O, V, W, h, upperWeight(K, suc(n))), CoefficientBlock(R, suc(n))) {
    nonnegativeGlobals(K, T, O, V, W, h, n)
}
```

For `lowerWeight(K, m)` the space of sections is equivalent to a
type with just one element.

```jihoop check
import "@libmath/line/negative.jhp" { negativeGlobals }
import "@libmath/algebra/ring.jhp" { CommRing }
import "@libmath/charts/rings.jhp" { ProjectiveChartRings }
import "@libmath/data/nat.jhp" { Nat }
import "@libmath/foundations/unit.jhp" { One }
import "@libmath/geometry/ringsheaf.jhp" { RingSheaf }
import "@libmath/geometry/space.jhp" { Open, Space }
import "@libmath/twist/weight.jhp" { lowerWeight }
import "@libmath/line/projective.jhp" { TwistGlobals }

theorem zeroOnly[R: Type](K: CommRing(R), T: Space, O: RingSheaf(T), V: Open(T), W: Open(T),
    h: ProjectiveChartRings(K, T, O, V, W), m: Nat) ->
    Equiv(TwistGlobals(K, T, O, V, W, h, lowerWeight(K, m)), One) {
    negativeGlobals(K, T, O, V, W, h, m)
}
```

The [joint proof](../tests/projectivelinebundle.jhp) starts
from `projectiveScheme(K)` and checks both formulas on the module sheaf
of the constructed bundle. It also checks the degree-zero comparison.
The positive-degree groups in [the table of twists](twists.md) are for
the two-chart Čech complex. A comparison with general derived functor
sheaf cohomology in those degrees remains open in this library.

```sh
out/jihoop check --offline --cubical-total 64000000 tests/projectivelinebundle.jhp
```
