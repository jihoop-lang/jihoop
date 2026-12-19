# Recovering affine coordinates

A ring element $a$ gives a regular function on $\operatorname{Spec} A$.
At each point its value in the stalk is the fraction $a/1$. Can you
recover $a$ from this family of fractions? Can every regular function
be written this way?

For a [local ring](geometry.md#recovering-a-local-ring), read the germ
at its closed point. This works even when $A$ contains nonzero
nilpotents. For a general ring we use an explicit hypothesis about
the supply of prime filters. Each code block can be checked separately
with `jihoop check --offline demo.jhp`.

## Detecting a power

Recall that a point $p$ records possible denominators. Thus $p\in D(f)$
means that $f$ belongs to the filter. If $f^n$ is in an ideal $I$,
every point of $D(f)$ has a denominator in $I$. In particular, on
the zero locus $V(I)$ the element $f$ vanishes.

The forward implications, including $V(I)=V(\sqrt I)$, are constructive.
For the converse with a small ideal predicate, supply excluded middle
on small propositions and a well-order on the **elements of $A$**.
[Separation](../lib/libmath/descent/separation.jhp) extends an ideal
avoiding the powers of $f$ to a prime ideal with the same property.
Its complementary filter would be a point of $D(f)$ in $V(I)$.

```jihoop check
import "@libmath/descent.jhp" *

theorem zeros[A: Type](C: CommRing(A), em: ExcludedMiddle, w: WellOrder(A),
    P: A -> Type, I: Ideal(C, P), f: A) ->
    Equiv(Radical(C, P, f), VanishesOn(C, P, f)) {
    radicalOfLocus(C, em, w, P, I, f)
}
```

## Global functions and distinguished opens

For a section $s$, consider the ideal of $r$ for which $rs$ comes
from a ring element. The [denominator argument](../lib/libmath/affine/recovery.jhp)
shows that this ideal meets every point. Applying detection at $f=1$
puts $1$ in the ideal, so $s$ comes from a ring element. An argument
with annihilators proves uniqueness of this element.

The predicate here involves equality of sections in `Type1`.
[`RadicalDetection(C)`](../lib/libmath/affine/radical.jhp) quantifies
over these larger predicates. It asks for the existence of a power,
used only to prove propositions. `orderedRadicalDetection` derives it
from the two hypotheses above and `PropositionalResizing`, which
represents a proposition in `Type1` by an equivalent small one.
The checker assumes none of these principles globally.

```jihoop check
import "@libmath/affine.jhp" *

def functions[A: Type](C: CommRing(A), em: ExcludedMiddle, w: WellOrder(A),
    resize: PropositionalResizing) ->
    RingEquiv(A, Global(affineSpace(C)), C, globalRing(affineSpace(C))) {
    orderedAffineSections(C, em, w, resize)
}

def onBasic[A: Type](C: CommRing(A), h: RadicalDetection(C), f: A) ->
    RingEquiv(Away(C, f), PrincipalSections(C, f), awayRing(C, f), principalSectionRing(C, f)) {
    principalSectionEquiv(C, h, f)
}
```

The second equivalence identifies $A[1/f]$ with $\Gamma(D(f),\mathcal O)$.
[Restriction](../lib/libmath/affine/principalrestriction.jhp) respects
identities and composition. On $D(fg)\subseteq D(f)$ the formula
$a/f^n\mapsto ag^n/(fg)^n$ holds
[directly on sections](../lib/libmath/affine/principalproduct.jhp)
without any detection principle.

## Maps run backwards

To read a map from $\operatorname{Spec} A$ to $\operatorname{Spec} B$,
pull each coordinate $b/1$ back to a global function and recover its
value in $A$. Only the source needs recovery. `RecoversGlobals` says
that the canonical map to global functions has a two-sided inverse.

```jihoop check
import "@libmath/affine/maps.jhp" { RecoversGlobals, affineMapsEquiv }
import "@libmath/algebra/ring.jhp" { CommRing }
import "@libmath/algebra/ringhom.jhp" { RingHom }
import "@libmath/geometry/scheme.jhp" { SchemeMorphism, affineScheme }

def readMaps[A: Type, B: Type](C: CommRing(A), D: CommRing(B), c: RecoversGlobals(C)) ->
    Equiv(RingHom(B, A, D, C), SchemeMorphism(affineScheme(C), affineScheme(D))) {
    affineMapsEquiv[B, A](D, C, c)
}
```

With recovery at both ends, [`affineMapIsoCriterion`](../lib/libmath/affine/mapsiso.jhp)
detects whether a given map is an isomorphism. On the category of
rings equipped with recovery, [`recoveredSpecFullyFaithful`](../lib/libmath/affine/mapsfunctor.jhp)
packages the result for the contravariant functor. The
[relative version](../lib/libmath/affine/mapspoints.jhp) identifies
$A$-valued points of affine space over a base ring with tuples in $A$.
For example, the affine line has [four values](../tests/affinemapspoints.jhp)
over $\mathbb F_2\times\mathbb F_2$. Each projection reads one bit.

## Equations define a closed subscheme

Given a ring $A$ and an ideal $I$, the quotient map induces a closed immersion
$\operatorname{Spec}(A/I)\to\operatorname{Spec} A$. Its image is $V(I)$,
with the subspace topology. On stalks it induces surjections.
A map into $\operatorname{Spec} A$ factors through this closed subscheme
precisely when all elements of $I$ pull back to the zero **section**.
This universal property works for every locally ringed source.

```jihoop check
import "@libmath/closed.jhp" *

def solutions[A: Type](C: CommRing(A), P: A -> Type, I: Ideal(C, P), X: LocallyRingedSpace) ->
    Equiv(LRMorphism(X, affineSpace(quotientRing(C, P, I))), SolutionMaps(C, P, X)) {
    closedUniversal(C, P, I, X)
}
```

## What points forget

Killing all nilpotents gives a homeomorphism of spectra, even
without excluded middle. In particular, adjoining a square-zero
variable $\varepsilon$ does not change the underlying space.

```jihoop check
import "@libmath/descent.jhp" *
import "@libmath/affine/infinitesimal.jhp" { dualSchemeObstruction }
import "@libmath/algebra/dualextension.jhp" { dualExtension }
import "@libmath/algebra/localring.jhp" { IsLocal }
import "@libmath/algebra/radical.jhp" { IsReduced }
import "@libmath/geometry/isomorphism.jhp" { SchemeIso }
import "@libmath/geometry/scheme.jhp" { affineScheme }

def reduction[A: Type](C: CommRing(A)) ->
    Homeomorphism(zariski(reducedRing(C)), zariski(C)) { reducedHomeomorphism(C) }

theorem different[A: Type](C: CommRing(A), c: IsLocal(C), h: IsReduced(C)) ->
    SchemeIso(affineScheme(C), affineScheme(dualExtension(C))) -> Empty {
    dualSchemeObstruction(C, c, h)
}
```

If $A$ is reduced and local, recovering global functions distinguishes
the two schemes. Over $\mathbb F_2$, the [fat point](../tests/reducedspec.jhp)
has a nonzero section $\varepsilon$. Every point lies in $V(\varepsilon)$,
yet the identity [cannot factor through](../tests/closeduniversal.jhp)
the subscheme cut out by $\varepsilon$. This example explains why
the equation above is imposed on sections.

Next, [glue affine charts](gluing.md) to build a scheme. For the
classical background see the Stacks Project on
[affine schemes](https://stacks.math.columbia.edu/tag/01HR) and
[morphisms to affines](https://stacks.math.columbia.edu/tag/01I1).
