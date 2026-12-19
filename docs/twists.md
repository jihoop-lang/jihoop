# Twists and residue duality on the projective line

On the [projective line](projective.md), ordinary functions on the
two charts must agree on their overlap. For a section of the twist
$\mathcal O(n)$, the two local functions are coordinates in different
bases. The transition between them multiplies by $t^n$.

For example, a section of $\mathcal O(1)$ can be given by $a+bt$ on
the first chart and $b+au$ on the second. Since $u=t^{-1}$, multiplying
$b+au$ by $t$ recovers $a+bt$. The coefficients $a,b$ can be chosen
independently.

## Which powers survive?

For any commutative ring $R$, the [two-chart Čech complex](../lib/libmath/twist/complex.jhp)
has a single differential that can be nonzero.

$$
R[t]\oplus R[u] \longrightarrow R[t,t^{-1}],
\qquad (x,y)\longmapsto -x(t)+t^n y(t^{-1}).
$$

The first summand covers exponents at least $0$. The second covers
exponents at most $n$. An exponent in both ranges gives a matching
pair, hence a degree-zero class. An exponent in neither range gives
a degree-one class. For $n=-1$ the ranges meet end to end with
no common or missing exponent.

| Twist | Basis of $H^0$ in the first chart | Basis of $H^1$ on the overlap |
| --- | --- | --- |
| $\mathcal O(2)$ | $1,t,t^2$ | empty |
| $\mathcal O(1)$ | $1,t$ | empty |
| $\mathcal O$ | $1$ | empty |
| $\mathcal O(-1)$ | empty | empty |
| $\mathcal O(-2)$ | empty | $t^{-1}$ |
| $\mathcal O(-3)$ | empty | $t^{-2},t^{-1}$ |

## Reading the theorems

`Slot(m) -> R` is a block of $m$ coefficients. `One` carries the
trivial group. `CohomologyIs` supplies an isomorphism of additive
groups, with maps in both directions. Check each block separately
with `jihoop check --offline demo.jhp`.

```jihoop check
import "@libmath/twist.jhp" *

theorem sections[R: Type](K: CommRing(R), n: Nat) ->
    CohomologyIs[TwistTerms(K), Slot(suc(n)) -> R](nonnegativeTwist(K, n),
        zero, functionGroup(additive(fst(K)), Slot(suc(n)))) {
    nonnegativeTwistTable(K, n, zero)
}

theorem positiveDegree[R: Type](K: CommRing(R), n: Nat, q: Nat) ->
    CohomologyIs[TwistTerms(K), One](nonnegativeTwist(K, n), suc(q), fst(oneAbelian)) {
    nonnegativeTwistTable(K, n, suc(q))
}
```

The parameter `m` of `negativeTwist(K, m)` stands for the twist
$\mathcal O(-m-1)$. At $m=0$ all groups vanish. For $m>0$, the only
surviving group has the $m$ coefficients of $t^{-m},\ldots,t^{-1}$.

```jihoop check
import "@libmath/twist.jhp" *

theorem missingPowers[R: Type](K: CommRing(R), m: Nat) ->
    CohomologyIs[TwistTerms(K), Slot(m) -> R](negativeTwist(K, m), suc(zero),
        functionGroup(additive(fst(K)), Slot(m))) {
    negativeTwistTable(K, m, suc(zero))
}

theorem boundary[R: Type](K: CommRing(R), q: Nat) ->
    CohomologyIs[TwistTerms(K), One](negativeTwist(K, zero), q, fst(oneAbelian)) {
    minusOneTwistTable(K, q)
}
```

[`twistSectionValue` and `twistOverlapValue`](../lib/libmath/twist/values.jhp)
compute these coordinates on representatives. The [round-trip tests](../tests/twistsvalues.jhp)
build a representative for each coefficient block and recover the
original block. [`upperTwistIso` and `lowerTwistIso`](../lib/libmath/twist/linear.jhp)
also prove linearity over $R$ using the scalar actions on cohomology.

## Multiplication by a section

Multiplying a section by a Čech class adds the twists and preserves
the Čech degree. For example, the section $(t,1)$ of $\mathcal O(1)$
sends $[u^2]\in H^1(\mathcal O(-3))$ to $[u]\in H^1(\mathcal O(-2))$,
since $tu^2=u$. The [monomial tests](../tests/twistsmonomials.jhp) check
this calculation and the product of two degree-zero classes.

[`twistAction`](../lib/libmath/twist/action.jhp) descends from a map of
complexes, so the answer is independent of the chosen representative.
The tests check [bilinearity](../tests/twistsbilinear.jhp) and the
[unit and associativity laws](../tests/twistsaction.jhp).
See [Line bundles and global sections](bundles.md) for the map that
sends a section on the glued scheme to the degree-zero input.

## Why the pairing is perfect

Pair a section of $\mathcal O(m-1)$ with a degree-one class of
$\mathcal O(-m-1)$. Multiply its first polynomial $x$ by a Laurent
representative $w$ and take the coefficient of $t^{-1}$.

$$
\langle x,[w]\rangle=[t^{-1}](xw).
$$

For $m=2$, write $x=a+bt$ and $w=ct^{-2}+dt^{-1}$. The result is
$ad+bc$. For any $m$, the basis $1,t,\ldots,t^{m-1}$ pairs with the
basis $t^{-m},\ldots,t^{-1}$ in reverse order. The pairing matrix has
ones on its antidiagonal and zeros elsewhere. It is its own inverse
over every base ring.

```jihoop check
import "@libmath/algebra/ring.jhp" { CommRing, ringOne }
import "@libmath/data/nat.jhp" { Nat }
import "@libmath/data/slots.jhp" { Slot }
import "@libmath/twist/representatives.jhp" { blockOverlap, blockSection }
import "@libmath/twist/reverse.jhp" { reverseSlot }
import "@libmath/twist/trace.jhp" { traceProduct }
import "@libmath/twist/tracebasis.jhp" { blockTraceNormalized }
import "@libmath/twist/vectors.jhp" { blockBasis }

theorem partners[R: Type](K: CommRing(R), m: Nat, i: Slot(m)) -> Path(R,
    traceProduct(K, fst(fst(blockSection(K, m, blockBasis(K, m, i)))),
        blockOverlap(K, m, blockBasis(K, m, reverseSlot(m, i)))), ringOne(fst(K))) {
    blockTraceNormalized(K, m, i)
}
```

[`twistSerrePairing`](../lib/libmath/twist/serre.jhp) constructs both
isomorphisms with the linear dual of the other module. The
[trace formula](../lib/libmath/twist/traceformula.jhp) identifies this
abstract pairing with the coefficient calculation on all representatives.
The [joint test](../tests/twistsserre.jhp) checks both adjoints and the
residue formula together.

```sh
out/jihoop check --offline --cubical-total 32000000 tests/twistsserre.jhp
```

Equivalently, multiply the two classes and apply the linear trace
$H^1(\mathcal O(-2))\to R$ given by [`twistTraceIso`](../lib/libmath/twist/traceiso.jhp).
[The product comparison](../tests/twistsproduct.jhp) proves equality
with the pairing on every pair of classes.

Here $H^q$ denotes cohomology of the displayed two-chart diagram.
In positive degrees a comparison with derived sheaf cohomology would
require a further theorem. For the classical calculations see
[the Stacks Project on projective space](https://stacks.math.columbia.edu/tag/01XS).
