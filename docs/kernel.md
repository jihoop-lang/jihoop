# jihoop kernel syntax

Programs and proofs can share a `.jhp` file. A `fn` defines executable code.
A `def` or `theorem` defines a term whose type the kernel checks. Booleans
and payload-free sums from the [language guide](language.md) work in both.

## Check a proof

Save this as `proof.jhp` and run `jihoop check proof.jhp`. A proof file
needs no `main`. In the browser you can edit and check the example here.

```jihoop check
// A pair packages a result with a proof about that result.
def flip(b: Bool) -> Bool { !b }

theorem undo(b: Bool) -> Path(Bool, flip(flip(b)), b) by {
    cases b
    refl
}

def checked(b: Bool) -> Sigma(y: Bool, Path(Bool, flip(y), b)) {
    (flip(b), undo(b))
}

theorem example : Path(Bool, fst(checked(true)), false) { refl }
```

`checked(true)` returns a pair containing a result and a proof about it.
Use `fst` to read the result. Change `false` in the last line to `true`.
The endpoints now disagree, so `refl` fails. In `undo`, `cases b` creates
a goal for each input and `refl` compares the computed endpoints of each goal.

## Declarations and terms

| Form | Use |
| --- | --- |
| `def f(x: A) -> B { t }` | Check the body against `B`, which can mention `x`. |
| `theorem h : T by { ... }` | Construct a term of type `T` with [tactics](tactics.md). A term in braces works too. |
| `opaque h : T { t }` | Check the body and hide it during subsequent computation. |
| `[A: Type]`, `.{u}` | Declare implicit arguments and [universe parameters](cubical.md#universe-parameters). |
| `Sigma(x: A, B)` | Form a pair whose second field's type depends on its first value. |
| `Path(A, x, y)`, `PathP(p, x, y)` | Give a path in one type or a [dependent path](cubical.md#writing-terms) over a changing type. |
| `hit`, `mutual` | Declare [constructors and boundaries](hit.md) or define [several families](families.md) together. |

## Use a proof in a program

A runtime function can call a `def` with finite inputs and outputs. The
kernel computes the terms before the compiler generates machine code.
`theorem` and `opaque` have no callable runtime entry. Follow the
[traffic light](start.md) to see the two parts work together.

The [cubical guide](cubical.md) covers dimensions, transport, composition
and gluing. For induction, continue with [nested recursion](nested.md)
and [inductive-inductive types](inductive.md). The separate
[libmath library](https://jihoop-lang.github.io/libmath/docs/) uses these
forms to construct mathematical proofs.
