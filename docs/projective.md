# The projective line and Čech cohomology

A one-form can give a class in degree **two**. On the projective line
the extra degree comes from comparing two charts. Run
[the example](../examples/projective.jhp) to see which classes survive.

```sh
out/jihoop run examples/projective.jhp
```

```text
P^1 over F2,  u = 1/t
overlap form      class in H^2
0                 0
dt/t              [dt/t]
dt                0
dt/t + dt         [dt/t]
du                0
dt/t + du         [dt/t]
dt + du           0
dt/t + dt + du    [dt/t]
```

## Two charts and an overlap

Use the coordinate $t$ on one affine line and $u$ on another.
Where the coordinates are invertible, identify them by $tu=1$.
The new point $u=0$ supplies the point at infinity over a field.
Over a commutative ring $R$, the coordinate rings form the diagram

$$
R[t]\longrightarrow R[t,t^{-1}]\longleftarrow R[u].
$$

[`projectiveLeftChart` and `projectiveRightChart`](../lib/libmath/projective/charts.jhp)
prove the open immersion property for the corresponding spaces. The
middle ring is a localization. There is also a unique expression

$$
c+t\,x(t)+u\,y(u)
$$

with a constant and two ordinary polynomials. This is an additive
decomposition. Multiplication can mix all three parts. The following
proof reassembles an arbitrary triple and reads it back. Check each
example separately with `jihoop check --offline demo.jhp`.

```jihoop check
import "@libmath/algebra/ring.jhp" { CommRing }
import "@libmath/laurent/split.jhp" { LaurentParts, laurentCombine, laurentParts, partsCombine }

theorem readBack[R: Type](K: CommRing(R), z: LaurentParts(K)) ->
    Path(LaurentParts(K), laurentParts(K, laurentCombine(K, z)), z) {
    partsCombine(K, z)
}
```

## The glued scheme

Apply [gluing along open immersions](gluing.md) to the two copies
of the affine line and their common punctured line. This produces
a [scheme](../lib/libmath/projective/scheme.jhp) with the two chart maps,
a proof of their exact intersection, and an affine cover indexed by
`Bool`. The construction works over every small commutative ring.

```jihoop check
import "@libmath/algebra/ring.jhp" { CommRing }
import "@libmath/geometry/scheme.jhp" { Scheme }
import "@libmath/gluing/affinecover.jhp" { AffineCover }
import "@libmath/projective/scheme.jhp" { projectiveCover, projectiveScheme }

def line[R: Type](K: CommRing(R)) -> Scheme { projectiveScheme(K) }

def charts[R: Type](K: CommRing(R)) -> AffineCover(fst(line(K)), Bool) {
    projectiveCover(K)
}
```

Both affine projections agree on the overlap. They give a
[projection](../lib/libmath/projective/projection.jhp)
$\mathbb P^1_R\to\operatorname{Spec}R$. Setting the coordinate to zero
in each chart gives two [disjoint sections](../lib/libmath/projective/marked.jhp),
zero and infinity. The [chart exchange](../lib/libmath/projective/swap.jhp)
interchanges them, acts by inversion on the overlap, and squares to the identity.

### Points with values in a ring

An $A$-valued point is a map $\operatorname{Spec}A\to\mathbb P^1_R$
over the base. The following counts refer to these maps. The underlying
topological space of a scheme also has points such as generic points.

| Test algebra $A$ | Chart coordinates for the maps |
| --- | --- |
| [Field with a zero test](../lib/libmath/projective/fieldpoints.jhp) | For $a\in A$, take $[a:1]$. Add $[1:0]$. |
| [Local ring with a unit test](../lib/libmath/projective/localpoints.jhp) | For $a\in A$, take $[a:1]$. For $b\in\mathfrak m_A$, add $[1:b]$. |

A unit $b$ would duplicate the first chart at $a=b^{-1}$.
Over $\mathbb F_2$ there are three values. Over its dual numbers there
are six. Sending $\varepsilon$ to zero leaves exactly two lifts of
each value, including the two lifts $[1:0]$ and $[1:\varepsilon]$
of infinity. [The test](../tests/projectivelocal.jhp) proves this by
identifying each fiber with `Bool`.

### Global functions

If $f(t)=g(t^{-1})$, the Laurent decomposition forces the positive
and negative parts to vanish. The matching polynomial pairs therefore
form a ring isomorphic to $R$.

```jihoop check
import "@libmath/algebra/ring.jhp" { CommRing }
import "@libmath/algebra/ringequiv.jhp" { RingEquiv }
import "@libmath/projective/constants.jhp" { MatchingPolynomials, constantPairEquiv, matchingPolynomialRing }

def constants[R: Type](K: CommRing(R)) ->
    RingEquiv(R, MatchingPolynomials(K), K, matchingPolynomialRing(K)) {
    constantPairEquiv(K)
}
```

On the scheme, every scalar gives a
[global section](../lib/libmath/projective/globalscalar.jhp) by pullback.
To prove $\Gamma(\mathbb P^1_R,\mathcal O)\cong R$,
[`projectiveGlobal`](../lib/libmath/projective/global.jhp) needs
recovery of polynomial coordinates on the affine line and injectivity
of Laurent coordinates on the overlap. A single
[`RadicalDetection` hypothesis](affine.md) on $R[t]$ supplies both.
[The complete comparison](../tests/projectiverecovery.jhp) also gives
a version using excluded middle, an order witnessing that $R[t]$ is
well-ordered and propositional resizing.

### Why the scheme is not affine

Suppose the same coordinate hypotheses hold and $1\ne 0$ in $R$.
The two inclusions of the affine line pull back every global function
in the same way, since those functions are constant. Yet the inclusions
take the origin to the two disjoint marked sections. For an affine
target, equality on global functions would force equality of the maps.
[`projectiveNonAffine`](../lib/libmath/projective/nonaffine.jhp) uses
this contradiction without choosing a prime of the base ring.
[The test](../tests/projectivenonaffine.jhp) applies the argument to
the glued scheme.

Changing the rule for comparing chart values changes the space of
sections. The [line bundle construction](bundles.md) uses the equation
$x(t)=t^n y(t^{-1})$ and computes the resulting global sections.

## Comparing sections

For two ordered opens let $f$ and $g$ restrict their sections to the
overlap. In the normalized Čech complex the only map that can be
nonzero is

$$
A\oplus B\longrightarrow W,\qquad (a,b)\longmapsto -f(a)+g(b).
$$

Degree zero consists of pairs that agree, and degree one is the
overlap modulo differences of restrictions. The next proof describes
the kernel even when the two charts have different groups of sections.

```jihoop check
import "@libmath/cech.jhp" *

theorem matchSections[A: Type, B: Type, W: Type](G: AbelianGroup(A),
    H: AbelianGroup(B), L: AbelianGroup(W), f: GroupHom(A, W, fst(G), fst(L)),
    g: GroupHom(B, W, fst(H), fst(L)), z: Prod(A, B)) ->
    Equiv(Path(W, fst(cechDifference[A, B, W](G, H, L, f, g))(z), unit(fst(L))),
        Path(W, fst(f)(fst(z)), fst(g)(snd(z)))) {
    cechMatches[A, B, W](G, H, L, f, g, z)
}
```

[`sectionPairIso`](../lib/libmath/cech/sections.jhp) identifies sections
of a sheaf of rings with matching pairs on a two-open cover. For
complexes of small abelian groups [`cechTotal`](../lib/libmath/cech/total.jhp)
also accounts for the internal differential. In positive total degree
$n$, a cochain has two local entries of degree $n$ and an overlap entry
of degree $n-1$. Its differential is

$$
D(a,b,w)=(da,db,-f(a)+g(b)-dw).
$$

In degree zero omit the overlap entry. The minus sign on the last
differential makes $D^2=0$. This construction works for arbitrary
cochain maps to a common target.

## Where the residue comes from

On the overlap choose $d\log t=dt/t$ as a basis of one-forms.
Differentiating the change of coordinates gives
$d\log u=-d\log t$. The following proof holds over every base ring.
The [test over integers modulo four](../tests/laurent.jhp) distinguishes
the two signs, which coincide in the opening example.

```jihoop check
import "@libmath/algebra/group.jhp" { inverse }
import "@libmath/algebra/ring.jhp" { CommRing }
import "@libmath/laurent/forms.jhp" { LaurentForms, dlogT, laurentFormsModule }
import "@libmath/laurent/formslog.jhp" { dlogInverse, dlogU }

theorem changeOfVariable[R: Type](K: CommRing(R)) ->
    Path(LaurentForms(K), dlogU(K), inverse(fst(fst(laurentFormsModule(K))), dlogT(K))) {
    dlogInverse(K)
}
```

A form $x(t)\,dt$ contributes $t\,x(t)$ in this basis. A form
$y(u)\,du$ contributes $-u\,y(u)$. The two chart images remove every
strictly positive and strictly negative power. A derivative on the
overlap also has zero constant coefficient in this basis. The remaining
coefficient of $d\log t$ is the **residue**, the coefficient of
$t^{-1}dt$ in the original form.

```jihoop check
import "@libmath/projective.jhp" *

theorem residueOfClass[R: Type](K: CommRing(R), c: R, x: Univariate(K), y: Univariate(K))
    -> Path(R, lineResidue(K, overlapClass(K, (c, (x, y)))), c) { refl }
```

The expression passes through the cohomology quotient.
[`overlapEquality`](../lib/libmath/projective/residue.jhp) proves both
directions of the criterion that two overlap forms represent the same
class exactly when their residues agree.

## Reading the Hodge table

First fix the form degree $p$, and compute Čech cohomology in degree
$q$. In the function column, matching pairs are constants and every
overlap function is a difference. In the one-form column the only
matching pair is zero and the cokernel is measured by the residue.

| Čech degree | `p = 0` functions | `p = 1` one-forms | `p ≥ 2` |
| --- | --- | --- | --- |
| `q = 0` | `R` | 0 | 0 |
| `q = 1` | 0 | `R` | 0 |
| `q ≥ 2` | 0 | 0 | 0 |

The first differential $d_1$ moves right. Each arrow has zero source
or zero target, so [`lineFirstDifferentialZero`](../lib/libmath/projective/page.jhp)
proves it vanishes. `lineSecondPage(K,p,q)` gives the groups after
taking its cohomology. The entry for one-forms in Čech
degree one has total degree $1+1=2$.

```jihoop check
import "@libmath/algebra/ring.jhp" { CommRing, additive }
import "@libmath/cech/diagonal.jhp" { CohomologyIs }
import "@libmath/data/nat.jhp" { suc, zero }
import "@libmath/projective/page.jhp" { LineFirst, lineFirstPage, lineSecondPage }

theorem diagonal[R: Type](K: CommRing(R)) ->
    CohomologyIs[LineFirst(K, suc(zero)), R](lineFirstPage(K, suc(zero)), suc(zero), additive(fst(K))) {
    lineSecondPage(K, suc(zero), suc(zero))
}
```

The [total calculation](../lib/libmath/projective/line.jhp) proves the
answer directly, including exactness in the middle degree. The
isomorphisms describe additive groups over an arbitrary base.

$$
H^0=R,\qquad H^1=0,\qquad H^2=R,\qquad H^n=0\quad(n\ge 3).
$$

```jihoop check
import "@libmath/projective.jhp" *

theorem middle[R: Type](K: CommRing(R)) ->
    CohomologyIs[LineTerms(K), One](lineComplex(K), suc(zero), fst(oneAbelian)) {
    lineDeRhamTable(K, suc(zero))
}
```

## Comparing the three complexes

| Presentation | Construction | Comparison |
| --- | --- | --- |
| Exterior forms with pullbacks | [`fullProjectiveDeRham`](../lib/libmath/projective/exterior.jhp) | [`projectiveComparison`](../tests/laurentcomparison.jhp) |
| Two-term complexes over polynomial rings and their localization | [`projectiveDeRham`](../lib/libmath/projective/model.jhp) | [`projectiveDeRhamTable`](../lib/libmath/projective/result.jhp) |
| Explicit Laurent coefficients | [`lineComplex`](../lib/libmath/projective/linemodel.jhp) | [`lineComparison`](../lib/libmath/projective/comparison.jhp) |

Both outer presentations are isomorphic as cochain complexes to the
middle one. To check the full exterior comparison and its all-degree
consequence `fullProjectiveTable` in one file, use the larger total
work allowance below. Individual library files use the defaults.

```sh
out/jihoop check --offline --cubical-total 48000000 tests/laurentcomparison.jhp
```

The calculation uses the coordinate rings of these two charts and
their overlap. Identifying the complex with general sheaf
hypercohomology is a separate comparison. For the classical scheme
statement see [the Stacks Project on projective space](https://stacks.math.columbia.edu/tag/0FMG).
For the single-algebra calculation return to [de Rham cohomology](derham.md).
For the effect of changing the transition function see [twists and duality](twists.md).
