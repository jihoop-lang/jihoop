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
