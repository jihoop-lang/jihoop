# De Rham cohomology and the Hodge filtration

A derivative can be nonzero and still represent the zero class.
Try [dual numbers](../examples/differential.jhp) over the field with
two elements. The program writes `e` for $\varepsilon$.

```sh
out/jihoop run examples/differential.jhp
```

```text
B = F2[e]/(e^2),  d(a + be) = b de
x     dx    [dx]   [x de]
0     0     0      0
1     0     0      0
e     de    0      e de
1+e   de    0      e de
```

Look at the row for `e`. The form $d\varepsilon$ is **exact** because
we can name a primitive, $\varepsilon$. The form
$\varepsilon\,d\varepsilon$ is **closed** and has no primitive. The
second column lists all possible derivatives, and none equals that form.

## From differentials to a complex

Fix a ring map $R\to A$. Start with functions, then the
[Kähler differentials](differential.md), then alternating products
of differentials. This gives the relative
[de Rham complex](https://stacks.math.columbia.edu/tag/0FKF).

$$
A\xrightarrow{d}\Omega^1_{A/R}\xrightarrow{d}
\Omega^2_{A/R}\xrightarrow{d}\cdots
$$

Use [`@libmath/derham.jhp`](../lib/libmath/derham.jhp) for the basic
operations. Each example is a separate `jihoop check` file.
In degree zero the exterior differential computes to the original
universal derivation. Applying it twice gives zero in every degree.

```jihoop check
import "@libmath/derham.jhp" *

module FormsOf[R: Type, A: Type](K: CommRing(R), C: CommRing(A), h: RingHom(R, A, K, C)) {
    def X : Nat -> Type { Forms[R, A](K, C, h) }
    def d : (n: Nat) -> X(n) -> X(suc(n)) { exteriorD[R, A](K, C, h) }

    theorem start(a: A) -> Path(Kahler[R, A](K, C, h),
        d(zero, a), differential(R, A, C, fst(h), a)) { refl }

    theorem twice(n: Nat, x: X(n)) -> Path(X(suc(suc(n))), d(suc(n), d(n, x)),
        unit(fst(fst(formsModule[R, A](K, C, h, suc(suc(n))))))) {
        exteriorSquared[R, A](K, C, h, n, x)
    }
}
```

A `Cochain(X)` consists of abelian groups, additive differentials and
a proof of $d^2=0$. Thus every exact form is closed. Cohomology
identifies two closed forms when their difference is exact.

$$
H^n_{\mathrm{dR}}(A/R)=\ker(d^n)/\operatorname{im}(d^{n-1}).
$$

In degree zero the incoming image is zero. The
[quotient](../lib/libmath/cohomology/complex.jhp) uses a truncated
image, so equality of classes does not require picking a preferred
primitive. `ClosedForm` pairs a form with the proof that it is closed.
`deRhamClass` maps it into `DeRhamH`. The differential is linear over
the base, giving [`deRhamModule`](../lib/libmath/derham/scalars.jhp)
in every degree.

## Products and pullbacks

Wedging a one-form with itself gives zero. In characteristic
two this needs its own proof since changing the sign has no effect.
[`wedgeSquareZero`](../lib/libmath/derham/pairing.jhp) applies to every
one-form, including sums with coefficients.

```jihoop check
import "@libmath/algebra/group.jhp" { unit }
import "@libmath/algebra/ring.jhp" { CommRing }
import "@libmath/algebra/ringhom.jhp" { RingHom }
import "@libmath/data/nat.jhp" { suc, zero }
import "@libmath/derham/forms.jhp" { Forms, formsModule }
import "@libmath/derham/pairing.jhp" { wedgeSquareZero }
import "@libmath/derham/wedge.jhp" { wedge }
import "@libmath/differential/kahler.jhp" { Kahler }

theorem alternating[R: Type, A: Type](K: CommRing(R), C: CommRing(A),
    h: RingHom(R, A, K, C), x: Kahler[R, A](K, C, h)) -> {
    let n = suc(zero)
    Path(Forms[R, A](K, C, h, suc(n)), wedge[R, A](K, C, h, n, n, x, x),
        unit(fst(fst(formsModule[R, A](K, C, h, suc(n))))))
} {
    wedgeSquareZero[R, A](K, C, h, x)
}
```

The [exterior square](../lib/libmath/derham/square.jhp) represents
alternating bilinear maps. Higher forms have a
[recursive universal property](../lib/libmath/derham/universal.jhp).
For a form of degree $p$, the
[product rule](../lib/libmath/derham/productrule.jhp) reads

$$
d(\alpha\wedge\beta)=d\alpha\wedge\beta+(-1)^p\alpha\wedge d\beta.
$$

This lets the wedge product descend to classes. The following equality
computes on representatives.

```jihoop check
import "@libmath/algebra/ring.jhp" { CommRing }
import "@libmath/algebra/ringhom.jhp" { RingHom }
import "@libmath/data/nat.jhp" { Nat, plusNat }
import "@libmath/derham/cohomology.jhp" { ClosedForm, DeRhamH, deRhamClass }
import "@libmath/derham/cup.jhp" { closedWedge, deRhamCup }

theorem multiply[R: Type, A: Type](K: CommRing(R), C: CommRing(A), h: RingHom(R, A, K, C),
    p: Nat, q: Nat, x: ClosedForm[R, A](K, C, h, p), y: ClosedForm[R, A](K, C, h, q)) -> {
    let c = deRhamClass[R, A](K, C, h)
    let n = plusNat(p, q)
    Path(DeRhamH[R, A](K, C, h, n), deRhamCup[R, A](K, C, h, p, q, c(p, x), c(q, y)),
        c(n, closedWedge[R, A](K, C, h, p, q, x, y)))
} { refl }
```

| Operation | File |
| --- | --- |
| Associativity and graded commutativity | [`wedgeAssoc`](../lib/libmath/derham/associative.jhp) and [`wedgeComm`](../lib/libmath/derham/commutative.jhp) |
| Pullback along a ring map, compatible with the differential | [`pullDeRham`](../lib/libmath/derham/pullcomplex.jhp) |
| Compatibility with exterior products | [`pullwedge.jhp`](../lib/libmath/derham/pullwedge.jhp) |
| Induced map on classes | [`pullDeRhamCohomology`](../lib/libmath/derham/pullcohomology.jhp) |
| Products for other cochain complexes | [`cupProduct`](../lib/libmath/cohomology/cup.jhp) |

## Three calculations

For dual numbers $B=R[\varepsilon]/(\varepsilon^2)$, differentiating
the relation gives $2\varepsilon\,d\varepsilon=0$. Exact forms remove
the constant coefficient of a one-form. Its remaining coefficient is
defined modulo 2. [`dualDeRhamTable`](../lib/libmath/derham/dualresult.jhp)
computes the additive groups for every base ring.

$$
H^0=R,\qquad H^1=R/2R,\qquad H^n=0\quad(n\ge 2).
$$

```jihoop check
import "@libmath/algebra/hom.jhp" { GroupIso }
import "@libmath/algebra/ring.jhp" { CommRing, additive }
import "@libmath/data/nat.jhp" { suc, zero }
import "@libmath/derham/dualresult.jhp" { DualDeRhamH, dualDeRhamGroup, dualDeRhamTable }
import "@libmath/differential/dualcoordinates.jhp" { ModuloTwo, moduloTwoRing }

theorem first[R: Type](K: CommRing(R)) -> {
    let n = suc(zero)
    GroupIso(DualDeRhamH(K, n), ModuloTwo(K), dualDeRhamGroup(K, n), additive(fst(moduloTwoRing(K))))
} {
    dualDeRhamTable(K, suc(zero))
}
```

For the next two examples assume $2=0$ in the base.

* On the affine line $R[t]$, both degrees zero and one identify with
  the kernel of formal differentiation. In degree one
  [`polyHOne`](../lib/libmath/derham/polylineclasses.jhp) sends
  $[f\,dt]$ to $f'$ and the inverse sends $g$ to $[tg\,dt]$.
  The [comparison](../lib/libmath/derham/polylinecomplex.jhp)
  connects this two-term calculation to exterior forms.
* For $R[x,y]/(x^2,y^2)$ the additive groups in degrees zero, one and
  two are $R$, $R^2$ and $R$. Representatives in degree one are
  $x\,dx$ and $y\,dy$. In degree two the generator is $xy\,dx\wedge dy$.
  See [degree one](../lib/libmath/derham/planehone.jhp),
  [degree two](../lib/libmath/derham/planehtwo.jhp) and
  [the remaining degrees](../lib/libmath/derham/planeends.jhp).

Run [the plane example](../examples/plane.jhp) to see all sixteen
coefficients of a two-form over the two-element field.

```sh
out/jihoop run examples/plane.jhp
```

## What the Hodge filtration measures

Group forms by their minimum degree. Step $F^p$ keeps forms in degrees
$n\ge p$ and is zero below that cutoff. The differential raises the
cutoff by one. The [Hodge filtration](https://stacks.math.columbia.edu/tag/0FM7)
is the starting point for comparing the cohomology of forms with
de Rham cohomology.

```jihoop check
import "@libmath/algebra/ring.jhp" { CommRing }
import "@libmath/algebra/ringhom.jhp" { RingHom }
import "@libmath/data/nat.jhp" { Nat, suc }
import "@libmath/data/natorder.jhp" { beforeSuccessor }
import "@libmath/derham/filtration.jhp" { HodgeStep, hodgeBelow }
import "@libmath/foundations/contractible.jhp" { IsContr }

theorem beforeCutoff[R: Type, A: Type](K: CommRing(R), C: CommRing(A),
    h: RingHom(R, A, K, C), n: Nat) -> IsContr(HodgeStep[R, A](K, C, h, suc(n), n)) {
    hodgeBelow[R, A](K, C, h, suc(n), n, beforeSuccessor(n))
}
```

For this single complex of global forms the first page has one
possibly nonzero row. [`hodgeFirstPage`](../lib/libmath/derham/firstpage.jhp)
identifies that row, including its differential, with the original
complex. Its cohomology gives the [second page](../lib/libmath/derham/hodge.jhp).
The [induced filtration on classes](../lib/libmath/derham/filtered.jhp)
is the whole group at or below the class degree and trivial above it.

For two affine charts, the overlap contributes another degree.
The [projective line](projective.md) shows why that matters. These
algebraic calculations do not establish analytic Hodge decomposition,
the Hodge conjecture or a general degeneration theorem.
