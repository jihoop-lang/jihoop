# Set truncation and quotients

Both constructions use the ordinary higher inductive syntax. Save each
example separately as `demo.jhp` and run `jihoop check demo.jhp`.

For a single import, [hit.jhp](../lib/libmath/hit.jhp) includes set truncation
and set quotients. [algebra.jhp](../lib/libmath/algebra.jhp) includes quotient
groups, the first isomorphism theorem and signed parity. The examples
below use smaller modules to keep their dependencies clear.

## Set truncation

[Propositional truncation](../lib/libmath/foundations/truncation.jhp) gives a path between
any two points. [Set truncation](../lib/libmath/foundations/settrunc.jhp) gives a path between
any two paths with the same endpoints. For instance, `true` and `false`
remain distinct in `SetTrunc(Bool)`. A function out of the truncation
can recover the original bit.

```jihoop check
import "@libmath/foundations/sets.jhp" { boolSet }
import "@libmath/foundations/settrunc.jhp" { SetTrunc, inc0, setTruncRec, squash0 }

def recover(t: SetTrunc(Bool)) -> Bool {
    setTruncRec[Bool, Bool](fn b => b, boolSet, t)
}

theorem keep(b: Bool) -> Path(Bool, recover(inc0(Bool, b)), b) { refl }

theorem collapseLoop(x: SetTrunc(Bool), p: Path(SetTrunc(Bool), x, x))
    -> Path(Path(SetTrunc(Bool), x, x), p, refl) {
    squash0(Bool, x, x, p, refl)
}
```

For any set `B`, `setTruncUniversal(A, B, s)` gives the equivalence
between functions `SetTrunc(A) -> B` and functions `A -> B`. Its
forward map restricts to representatives. The inverse extends by
`setTruncRec`. When `A` itself is a set, `setTruncEquiv` exhibits
`SetTrunc(A)` and `A` as equivalent.

## Recursive path fields

A constructor can take paths between its earlier direct recursive
fields. This example spells out the computation on the square.

```jihoop check
import "@libmath/foundations/sets.jhp" { IsSet }
import "@libmath/foundations/settrunc.jhp" { SetTrunc, inc0, squash0 }

def mapOut[A: Type, B: Type](f: A -> B, s: IsSet(B), t: SetTrunc(A)) -> B {
    match t {
        inc0(a) => f(a)
        squash0(x, y, p, q, i, j) with (u, v, h, k) => s(u, v, h, k, i, j)
    }
}
```

Here `u` and `v` are the images of `x` and `y`. The hypotheses `h`
and `k` are the images of `p` and `q`, each a path from `u` to `v`.
The checker verifies all four edges. At `i0` and `i1` along the first
axis it expects `h(j)` and `k(j)`. Along the second axis it expects
`u` and `v`.

For a dependent motive `P`, the hypothesis for `p` has type
`PathP(path j => P(p(j)), u, v)`. The library's `setTruncInd` works
whenever each `P(x)` is a set. Its square is filled using the fact that
dependent paths into sets are propositions. See [the tests](../tests/settrunc.jhp)
for a contraction of the truncated circle and an unrelated type that
stores a loop in a point constructor.

Recursive path fields currently require one unindexed family at its
declared parameters. Both endpoints must be earlier direct recursive
fields of the same constructor. Arbitrary functions, higher paths as
recursive arguments, and containers with recursive path fields are
outside this rule. Ordinary higher cells can still have arbitrary
dimension within the [checker limits](cubical.md#scope-and-trust).

See the [Cubical Agda definition of set truncation](https://agda.github.io/cubical/Cubical.HITs.SetTruncation.Base.html)
and [the independent checks](../tests/CheckSetTrunc.agda) for the
construction and its induction principle.

## Set quotients

For a small relation `R : A -> A -> Type`, [Quotient](../lib/libmath/foundations/quotient.jhp)
has three constructors. `classOf` forms a class, `relate` gives a path
for each witness of the relation, and `squashQ` identifies parallel
paths. This works even when the given relation is neither symmetric
nor transitive. Paths can be reversed and concatenated.

A map from the representatives to a set descends precisely when it
identifies related representatives. For example, forget the second bit
of a pair after identifying pairs whose first bits agree.

```jihoop check
import "@libmath/foundations/quotient.jhp" { Quotient, classOf, quotRec }
import "@libmath/foundations/sets.jhp" { boolSet }

def Bits : Type { Sigma(x: Bool, Bool) }
def sameFirst(a: Bits, b: Bits) -> Type { Path(Bool, fst(a), fst(b)) }
def readFirst : Quotient(Bits, sameFirst) -> Bool {
    quotRec[Bits, Bool](sameFirst, boolSet, fn a => fst(a), fn a => fn b => fn p => p)
}

theorem readPair(x: Bool, y: Bool) ->
    Path(Bool, readFirst(classOf(Bits, sameFirst, (x, y))), x) { refl }
```

Using `snd` here would require a path between the second bits. The
first bits may agree even when the second bits differ. See the
[negative test](../tests/quotient_bad.jhp) for a boundary the checker
rejects.

`quotientUniversal` proves the equivalence between functions on the
quotient and pairs of functions on representatives with proofs of
compatibility. Both the values and the witnesses compute on their
constructors. `quotInd` handles dependent families of sets. For a
family of propositions, `quotProp` fills the relation and square
cases automatically.

[Quotienting by equality](../lib/libmath/foundations/quotient.jhp) recovers set truncation.
Even when `A` has higher paths, both composites are the identity by
induction on representatives.

```jihoop check
import "@libmath/foundations/quotient.jhp" { classOf, eqRel, quotientByEquality }
import "@libmath/foundations/settrunc.jhp" { SetTrunc, inc0 }

theorem samePoints(A: Type, a: A)
    -> Path(SetTrunc(A), fst(quotientByEquality(A))(classOf(A, eqRel(A), a)), inc0(A, a)) {
    refl
}
```

See the [Cubical Agda definition](https://agda.github.io/cubical/Cubical.HITs.SetQuotients.Base.html)
and [CheckQuotient.agda](../tests/CheckQuotient.agda) for an independent
check of the induction rules and the two equivalences.

## Quotient groups

In [quotgroup.jhp](../lib/libmath/algebra/quotgroup.jhp), `Stable(A, G, R)` packages
three operations on witnesses of `R`. Multiplying on either side and
taking inverses must preserve the relation. The projection `classHom`
then preserves multiplication by computation.

```jihoop check
import "@libmath/algebra/group.jhp" { Group, mul }
import "@libmath/algebra/quotgroup.jhp" { Stable, quotGroup }
import "@libmath/foundations/quotient.jhp" { Quotient, classOf }

theorem classProduct(A: Type, G: Group(A), R: A -> A -> Type,
    C: Stable(A, G, R), x: A, y: A)
    -> Path(Quotient(A, R),
        mul(quotGroup(G, R, C), classOf(A, R, x), classOf(A, R, y)),
        classOf(A, R, mul(G, x, y))) { refl }
```

`quotRec2` descends the product one argument at a time.
[Surjectivity](../lib/libmath/foundations/surjection.jhp) means that every fiber is
inhabited up to propositional truncation. `classOnto` proves this for
the projection. Because the group laws are propositions, we can
[check them on representatives](../lib/libmath/algebra/descent.jhp) without choosing a
representative for each class.

`quotHom` descends a compatible homomorphism. `quotHomExt` gives
uniqueness by agreement on the classes. `quotGroupUniversal` combines
them into an equivalence of types including the homomorphism proofs.

## When do two classes agree?

[Effectiveness](../lib/libmath/foundations/effective.jhp) gives the converse of `relate`
when `R` is a proposition-valued equivalence relation. Fix `a` and
consider the predicate `R(a, -)`. Symmetry and transitivity give maps in
both directions between the propositions for any two related inputs.
Univalence turns these maps into a path. The type `Props` of small
propositions is a set in `Type1`. The usual quotient recursor works
with a target at any [universe level](cubical.md#universe-parameters),
so `quotPredicate` applies `quotRec.{1}[A, Props]` to descend the
predicate to the quotient.
Transporting reflexivity along a path of classes now gives `R(a, b)`.

```jihoop check
import "@libmath/foundations/effective.jhp" { EquivalenceRel, Props, propsSet, quotientPath }
import "@libmath/foundations/quotient.jhp" { Quotient, Respects, classOf, quotRec }

theorem descendAtClass[A: Type](R: A -> A -> Type, P: A -> Props,
    h: Respects.{1}(A, Props, R, P), a: A)
    -> Path(Props, quotRec.{1}[A, Props](R, propsSet, P, h, classOf(A, R, a)), P(a)) { refl }

theorem recoverRelation(A: Type, R: A -> A -> Type, E: EquivalenceRel(A, R),
    a: A, b: A, p: Path(Quotient(A, R), classOf(A, R, a), classOf(A, R, b))) -> R(a, b) {
    fst(quotientPath[A](R, E, a, b))(p)
}
```

For a general relation, a path of classes can also arise from a chain
of witnesses. The extra hypotheses on `quotientPath` matter.

## Normal subgroups and the first isomorphism theorem

A [subgroup](../lib/libmath/algebra/subgroup.jhp) is a proposition-valued predicate
containing the unit and closed under multiplication and inversion.
`Normal` adds closure under conjugation. For any subgroup,
[cosetPath](../lib/libmath/algebra/cosets.jhp) characterizes equality of left cosets
by membership of x⁻¹y. Left multiplication leaves this difference
unchanged. Right multiplication by z conjugates it by z⁻¹. Normality
therefore allows multiplication to descend to the cosets.

For a homomorphism f from G to H, [kernelNormal](../lib/libmath/algebra/groupkernel.jhp)
proves that the elements mapping to the identity form a normal
subgroup. Conversely, `projectionKernel` recovers the defining
predicate of a normal subgroup from the kernel of its projection.

[First isomorphism](../lib/libmath/algebra/firstiso.jhp) sends the class of x to f(x).
Equality of the two images implies x⁻¹y is in the kernel, proving
injectivity on classes. The fibers of this induced map are propositions.
For a surjection, a merely inhabited fiber of f now suffices to produce
the unique inverse class.

```jihoop check
import "@libmath/algebra/cosets.jhp" { coset }
import "@libmath/algebra/firstiso.jhp" { firstIso }
import "@libmath/algebra/group.jhp" { Group }
import "@libmath/algebra/grouphom.jhp" { GroupHom }
import "@libmath/algebra/groupkernel.jhp" { Kernel }
import "@libmath/foundations/surjection.jhp" { Surjective }

theorem onRepresentative(A: Type, B: Type, G: Group(A), H: Group(B),
    h: GroupHom(A, B, G, H), onto: Surjective(A, B, fst(h)), a: A)
    -> Path(B, fst(fst(firstIso[A, B](G, H, h, onto)))(
        coset(G, Kernel[A, B](G, H, h), a)), fst(h)(a)) { refl }
```

For an arbitrary homomorphism, [firstIsoImage](../lib/libmath/algebra/image.jhp)
proves $G/\ker f \cong \operatorname{im} f$. Membership in the image is the propositional
truncation of the fiber. The [diagonal test](../tests/firstiso.jhp)
takes b to (b, b) in the product of two copies of the additive group of
𝔽₂. It proves that (true, false) is outside the image and checks the
isomorphism with the image.

## Integers modulo two

[Signed division](../lib/libmath/algebra/halves.jhp) reconstructs every integer x as
2k or 2k + 1. For example, −3 = 2(−2) + 1. The proof that halving
undoes doubling gives uniqueness of the witness k.
[modtwo.jhp](../lib/libmath/algebra/modtwo.jhp) identifies the even subgroup with the
image of doubling and with the kernel of parity. It proves the group
isomorphism

$$
\mathbb Z/2\mathbb Z \cong (\mathbb F_2,+).
$$

```jihoop check
import "@libmath/algebra/modtwo.jhp" { ModTwo, fromDouble, modTwo, modTwoPath }
import "@libmath/algebra/parity.jhp" { oddInt }
import "@libmath/data/integer.jhp" { Above, Below, Int, down }
import "@libmath/data/nat.jhp" { suc, zero }

def m3 : Int { Below(suc(suc(zero))) }
def p5 : Int { Above(suc(suc(suc(suc(suc(zero)))))) }

theorem agree : Path(ModTwo, modTwo(m3), modTwo(p5)) {
    fromDouble(m3, p5, (down(p5), refl))
}

theorem readClass(x: Int)
    -> Path(Bool, transport(path i => fst(modTwoPath(i)), modTwo(x)), oddInt(x)) { refl }
```

The proof of `agree` supplies 4 as the half of 5 − (−3). For arbitrary
integers, `modTwoEquality(x, y)` gives an equivalence between a path
of classes and a pair consisting of k and a proof that 2k = y − x.
Identifying distinct representatives can require an explicit proof.
For example, `refl` alone cannot identify the classes of 0 and 2.

```sh
out/jihoop check lib/libmath/algebra/image.jhp
out/jihoop run examples/modtwo.jhp
```

[CheckFirstIso.agda](../tests/CheckFirstIso.agda) independently checks
the surjective theorem using the kernel relation directly.
[CheckModTwo.agda](../tests/CheckModTwo.agda) checks signed parity,
the division witness and transport along the resulting group path.
Run [the optional Agda checks](bootstrap.md#independent-mathematical-checks)
to verify these hand translations.
