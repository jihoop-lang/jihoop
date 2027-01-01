# W-types and branching trees

A constructor can store a function that picks a child. A binary node
could use `Bool -> Tree`. A W-type lets the label of each node determine
its own set of choices. For example, a circuit can have two children at
an AND gate and none at a literal.

## One result per branch

`A` is the type of labels. For a label `a`, choose a branch with an
element of `B(a)`. Build a tree with `sup(A, B, a, f)`, where `f(b)` is
the subtree at branch `b`.

```jihoop check
// A node with label a has one subtree for each b : B(a).
hit W.{u, v}(A: Type.{u}, B: A -> Type.{v}): Type.{max(u, v)} {
    sup(a: A, branches: B(a) -> W(A, B)): W(A, B)
}

def fold.{u, v, w}[A: Type.{u}, B: A -> Type.{v}, C: Type.{w}](
    step: (a: A) -> (B(a) -> C) -> C, t: W(A, B)) -> C {
    match t { sup(a, _) with (ih) => step(a, ih) }
}

theorem compute.{u, v, w}(A: Type.{u}, B: A -> Type.{v}, C: Type.{w},
    step: (a: A) -> (B(a) -> C) -> C, a: A, f: B(a) -> W(A, B))
    -> Path(C, fold[A, B, C](step, sup(A, B, a, f)), step(a, fn b => fold[A, B, C](step, f(b)))) { refl }
```

In the `sup` method, `ih` has type `B(a) -> C`. The computation rule
makes `ih(b)` equal to `fold(step, f(b))`. No enumeration of `B(a)`
is needed. The branch type can be empty or infinite. The
[complete example](../examples/w_types.jhp) uses an empty type for the
two constants and `Bool` for binary gates.

[Try the fold](https://jihoop-lang.github.io/jihoop/?example=w_types#playground).
Pass the subtrees to the step and compare its expected input with the
type of the argument. Restoring `ih` supplies one result per branch.

## What makes a fold unique?

For a fixed `step`, a morphism consists of a function `h` and a proof
that `h(sup(a, f))` agrees with `step(a, fn b => h(f(b)))` at every
node. The fold with `refl` gives one such pair.

In [the proof of `initial`](../examples/w_types.jhp), `unique` first
compares the fold with `h` at each tree. Induction supplies a path at
each child. Applying `step` to these paths gives one side of a square.
The rule supplied with `h` gives another side. The missing edge obtained
by `hcomp` compares the two functions at the parent.

The interior of that same square, obtained by `hfill`, compares their
rules along the path between functions. Thus `initial` produces a path
from the chosen pair to **every** morphism. It also works when `C` has
higher paths. It never assumes two proofs of a rule are equal.

## Transport keys and values

The [decision tree](../examples/branch_transport.jhp) has leaves in `A`
and questions of type `K -> Choice(K, A)`. The example cycles red to
green, green to blue and blue to red. A leaf moves forward. To answer a
query at a new key, follow the inverse cycle to its old key.

| Input | Move the value | Move the key |
| --- | --- | --- |
| Red | Green | Blue |
| Green | Blue | Red |
| Blue | Red | Green |

[Run the example](https://jihoop-lang.github.io/jihoop/?example=branch_transport#playground).
`everyValue` and `everyKey` prove the two directions for an arbitrary
tree by induction. Try using `ih(shift(b))` in the second proof.

```sh
out/jihoop check --cubical-proof out/trees.jcube examples/branch_transport.jhp
out/jihoop check --cubical-goals out/trees.jgoals examples/branch_transport.jhp
out/jproof out/trees.jcube out/trees.jgoals
```

## Which functions are allowed?

- Every argument type must be independent of all members of the
  [mutual block](families.md) and of earlier recursive fields. This is
  strict positivity. Both `Tree -> Tree` and `(Tree -> Bool) -> Tree`
  violate it. Type aliases are checked after unfolding.
- The result can be a member of the group at its original parameters
  and universe arguments. Branches may have different indices. For
  `f: (b: Bool) -> Shape(b)` with motive `P`, the hypothesis has type
  `(b: Bool) -> P(b, f(b))`. Multiple arguments are allowed.
- A branch may return a recursive path. Its image is a dependent path
  over the motive. A [generating face](hit.md) may also apply an
  earlier branch function, as in `Path(T, f(false), f(true))`.
  See the [checked examples](../tests/branch_fields.jhp).
- [Nested containers](nested.md#choose-a-forest-by-a-branch) can occur
  in the result, as in `Bool -> List(Tree)`. A [list of branch
  functions](nested.md#store-the-branches-in-a-list) can also have
  type `List(Bool -> Tree)`. The parameters of each returned
  container must stay fixed across branch inputs. The [usual checking limits](cubical.md) apply.
