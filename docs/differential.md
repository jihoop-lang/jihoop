# Differentials and tangent spaces

At the crossing of two lines, can you move in both directions at once?
The equation $xy=0$ gives a small example where first-order motion is
easy to compute and surprising at one point. Run the
[example](../examples/node.jhp) over the field with two elements.

```sh
out/jihoop run examples/node.jhp
```

```text
xy = 0 over F2,  d(xy) = y dx + x dy
point   gradient   tangent vectors          dim
(0,0)   (0,0)      (0,0) (1,0) (0,1) (1,1)   2
(1,0)   (0,1)      (0,0) (1,0)               1
(0,1)   (1,0)      (0,0) (0,1)               1
```

## Motion at a point

Write a small displacement as $(a+\varepsilon u,b+\varepsilon v)$ and
impose $\varepsilon^2=0$. The coordinates are **dual numbers**. Their
product is

$$
(a+\varepsilon u)(b+\varepsilon v)=ab+\varepsilon(bu+av).
$$

The point is on the curve when $ab=0$. A tangent vector must also
satisfy $bu+av=0$. At the origin all four vectors work. In particular
$(1,1)$ is a tangent vector even though the point $(1,1)$ is off the
curve. At $(1,0)$ only the horizontal component is free.

Check each code block as a separate file with `jihoop check --offline demo.jhp`.
Here `Bool` carries the field structure `f2CommRing`. The two equivalences
classify all tangent derivations of the quotient ring at the chosen points.

```jihoop check
import "@libmath/algebra/f2.jhp" { and2, f2CommRing }
import "@libmath/algebra/localring.jhp" { oneUnit }
import "@libmath/algebra/module.jhp" { regularModule }
import "@libmath/differential/node.jhp" { NodeTangent }
import "@libmath/differential/nodeaxes.jhp" { nodeOriginTangents, nodeXTangents }
import "@libmath/foundations/product.jhp" { Prod }

def Tangent(a: Bool, b: Bool, p: Path(Bool, and2(a, b), false)) -> Type {
    NodeTangent[Bool, Bool](f2CommRing, regularModule(f2CommRing), a, b, p)
}

theorem crossing : Equiv(Tangent(false, false, refl), Prod(Bool, Bool)) {
    nodeOriginTangents[Bool, Bool](f2CommRing, regularModule(f2CommRing), refl)
}

theorem horizontal : Equiv(Tangent(true, false, refl), Bool) {
    nodeXTangents[Bool, Bool](f2CommRing, regularModule(f2CommRing), true, oneUnit(f2CommRing), refl)
}
```

[`nodeaxes.jhp`](../lib/libmath/differential/nodeaxes.jhp) allows any
commutative base ring and any module of displacements. Away from the
origin the displayed axis calculation needs the nonzero coordinate
to be a **unit** over a general ring.

## Polynomial calculations

[`@libmath/polynomial.jhp`](../lib/libmath/polynomial.jhp) provides
`Polynomial(R, K, X)`, the free commutative algebra on variables indexed
by `X`. Here `K : CommRing(R)` records the operations and laws on `R`.
With one variable use `Univariate(K)` and `polyT(K)`. Assigning a value
to the variable determines the entire evaluation map.

```jihoop check
import "@libmath/polynomial.jhp" *

theorem evaluateGenerator[R: Type](K: CommRing(R), a: R)
    -> Path(R, polyValue(K, a, polyT(K)), a) { refl }

theorem slope[R: Type](K: CommRing(R), a: R, f: Univariate(K))
    -> Path(R, snd(polyJet(K, a, ringOne(fst(K)), f)),
        polyValue(K, a, differentiate(K, f))) {
    polyJetDerivative(K, a, f)
}
```

`polyJet` evaluates a polynomial on dual numbers. The second theorem
reads the coefficient of $\varepsilon$ in $f(a+\varepsilon)$.
`polyTaylor` also allows an arbitrary direction. `derivativePower`
and `derivativeCompose` prove the power and chain rules.

For two variables, assign `false` to $x$ and `true` to $y$.
The partial derivative of $x^2+xy$ with respect to $x$ at $(0,1)$ is 1.
This proof evaluates a derivation obtained by specifying its values on
the two generators.

```jihoop check
import "@libmath/algebra/f2.jhp" { f2CommRing }
import "@libmath/polynomial.jhp" *

def P : Type { Polynomial(Bool, f2CommRing, Bool) }
def C : CommRing(P) { polyRing(f2CommRing, Bool) }
def x : P { polyVar(Bool, f2CommRing, Bool, false) }
def y : P { polyVar(Bool, f2CommRing, Bool, true) }

def partial(f: P) -> P {
    let values = fn (i: Bool) => if i { ringZero(fst(C)) } else { ringOne(fst(C)) }
    fst(fst(polyDerive[Bool, P](f2CommRing, Bool, regularModule(C), values)))(f)
}

theorem atPoint : Path(Bool, polyEval[Bool, Bool](f2CommRing, Bool, f2CommRing,
    idRingHom(f2CommRing), fn i => i,
    partial(plus(fst(C), times(fst(C), x, x), times(fst(C), x, y)))), true) { refl }
```

`polyUniversal` and `polyDerivations` work for any variable type.
For a quotient by a family of equations, supply generators and a proof
that they generate the ideal. [`quotientJacobian`](../lib/libmath/differential/jacobiankernel.jhp)
then identifies derivations into a module over the quotient ring with assignments
annihilated by the Jacobian. The [two-equation test](../tests/jacobian.jhp)
checks the constraints from both generators.

## Kähler differentials

For a ring map $R\to A$, a relative derivation into an $A$-module $M$
is additive, kills the image of the base and satisfies the product rule.
One module records these rules for every choice of target. Its generators
are the symbols $da$. For the product rule the relation is
$d(ab)=a\,db+b\,da$. See the [Stacks Project on differentials](https://stacks.math.columbia.edu/tag/00RM).

```jihoop check
import "@libmath/differential.jhp" *

theorem constant[R: Type, A: Type](K: CommRing(R), C: CommRing(A),
    h: RingHom(R, A, K, C), r: R) ->
    Path(Kahler[R, A](K, C, h), differential(R, A, C, fst(h), fst(h)(r)),
        formZero(R, A, C, fst(h))) {
    dBase(R, A, C, fst(h), r)
}

theorem factor[R: Type, A: Type, M: Type](K: CommRing(R), C: CommRing(A),
    h: RingHom(R, A, K, C), V: Module(A, M, C), e: Derivation[R, A, M](K, C, h, V), a: A)
    -> Path(M, fst(fst(kahlerLift[R, A, M](K, C, h, V, e)))(
        differential(R, A, C, fst(h), a)), fst(fst(e))(a)) { refl }
```

The second proof computes the linear extension on a generator.
[`kahlerEquiv`](../lib/libmath/differential/represent.jhp) also gives
uniqueness. It identifies linear maps out of the module of differentials
with derivations.

```jihoop check
import "@libmath/differential.jhp" *

theorem classify[R: Type, A: Type, M: Type](K: CommRing(R), C: CommRing(A),
    h: RingHom(R, A, K, C), V: Module(A, M, C)) ->
    Equiv(LinearMap[A, Kahler[R, A](K, C, h), M](C, kahlerModule[R, A](K, C, h), V),
        Derivation[R, A, M](K, C, h, V)) {
    kahlerEquiv[R, A, M](K, C, h, V)
}
```

## Equations and change of rings

Two right exact sequences explain how equations change the module.
For $R\to A\to B$, [`transitivityExact`](../lib/libmath/differential/transitivity.jhp)
makes the differentials coming from the middle ring vanish in the last term.

$$
B\otimes_A\Omega^1_{A/R}\longrightarrow\Omega^1_{B/R}
\longrightarrow\Omega^1_{B/A}\longrightarrow 0.
$$

For $B=A/I$, [`conormalExact`](../lib/libmath/differential/conormal.jhp)
records the differentials of the equations. The first arrow sends the
class of a relation $f$ to $1\otimes df$.

$$
I/I^2\longrightarrow B\otimes_A\Omega^1_{A/R}
\longrightarrow\Omega^1_{B/R}\longrightarrow 0.
$$

Neither statement assumes the first arrow is injective.
[`BaseChange`](../lib/libmath/algebra/extension.jhp) implements extension
of scalars. `transitivityIso` and [`conormalIso`](../lib/libmath/differential/conormaliso.jhp)
give the corresponding cokernel isomorphisms.

| Question | Entry point |
| --- | --- |
| How does a derivation give a lift to a square-zero extension? | [`derivationLifts`](../lib/libmath/differential/sections.jhp) |
| How do I compute the cotangent module at a point? | [`pointCotangentIso`](../lib/libmath/differential/pointfiber.jhp) identifies the fiber with the augmentation ideal modulo its square |
| How do tangent vectors pair with it? | [`pointTangentEquiv` and `pointLiftEquiv`](../lib/libmath/differential/pointtangent.jhp) |
| What happens when denominators are inverted? | [`localizationForms`, `awayForms` and `stalkForms`](../lib/libmath/differential/locforms.jhp) compare with extension of scalars |
| Does differentiation commute with restriction? | [`deriveRestriction`](../lib/libmath/differential/regular.jhp) for regular functions on opens of a spectrum |

The next step is to combine differentials into higher
[forms and de Rham cohomology](derham.md). For a related calculation
with resolutions see [derived algebraic geometry](derived.md).
