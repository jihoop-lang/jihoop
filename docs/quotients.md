# Set truncation and quotients

Both constructions use the ordinary higher inductive syntax. You can
check each example in a separate `docs/demo.jp` with the compiler
built from this checkout.

```sh
./dev
out/jihoop check docs/demo.jp
```

## Set truncation

[Propositional truncation](../lib/truncation.jp) gives a path between
any two points. [Set truncation](../lib/settrunc.jp) gives a path between
any two paths with the same endpoints. For instance, `true` and `false`
remain distinct in `SetTrunc(Bool)`. A function out of the truncation
can recover the original bit.

```jihoop
include "../lib/settrunc.jp"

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

```jihoop
include "../lib/settrunc.jp"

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
dependent paths into sets are propositions. See [the tests](../tests/settrunc.jp)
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

For a small relation `R : A -> A -> Type`, [Quotient](../lib/quotient.jp)
has three constructors. `classOf` forms a class, `relate` gives a path
for each witness of the relation, and `squashQ` identifies parallel
paths. This works even when the given relation is neither symmetric
nor transitive. Paths can be reversed and concatenated.

A map from the representatives to a set descends precisely when it
identifies related representatives. For example, forget the second bit
of a pair after identifying pairs whose first bits agree.

```jihoop
include "../lib/quotient.jp"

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
[negative test](../tests/quotient_bad.jp) for a boundary the checker
rejects.

`quotientUniversal` proves the equivalence between functions on the
quotient and pairs of functions on representatives with proofs of
compatibility. Both the values and the witnesses compute on their
constructors. `quotInd` handles dependent families of sets. For a
family of propositions, `quotProp` fills the relation and square
cases automatically.

[Quotienting by equality](../lib/quotient.jp) recovers set truncation.
Even when `A` has higher paths, both composites are the identity by
induction on representatives.

```jihoop
include "../lib/quotient.jp"

theorem samePoints(A: Type, a: A)
    -> Path(SetTrunc(A), fst(quotientByEquality(A))(classOf(A, eqRel(A), a)), inc0(A, a)) {
    refl
}
```

See the [Cubical Agda definition](https://agda.github.io/cubical/Cubical.HITs.SetQuotients.Base.html)
and [CheckQuotient.agda](../tests/CheckQuotient.agda) for an independent
check of the induction rules and the two equivalences.

## Quotient groups

In [quotgroup.jp](../lib/quotgroup.jp), `Stable(A, G, R)` packages
three operations on witnesses of `R`. Multiplying on either side and
taking inverses must preserve the relation. The projection `classHom`
then preserves multiplication by computation.

```jihoop
include "../lib/quotgroup.jp"

theorem classProduct(A: Type, G: Group(A), R: A -> A -> Type,
    C: Stable(A, G, R), x: A, y: A)
    -> Path(Quotient(A, R),
        mul(quotGroup(G, R, C), classOf(A, R, x), classOf(A, R, y)),
        classOf(A, R, mul(G, x, y))) { refl }
```

`quotRec2` descends the product one argument at a time.
[Surjectivity](../lib/surjection.jp) means that every fiber is
inhabited up to propositional truncation. `classOnto` proves this for
the projection. Because the group laws are propositions, we can
[check them on representatives](../lib/descent.jp) without choosing a
representative for each class.

`quotHom` descends a compatible homomorphism. `quotHomExt` gives
uniqueness by agreement on the classes. `quotGroupUniversal` combines
them into an equivalence of types including the homomorphism proofs.
