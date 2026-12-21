# Proof tactics

A `by` block starts with a goal, the type of the term you need to
construct. Each step either supplies that term or breaks the goal into
smaller ones. For example, to prove that negating a boolean twice gives
the original value, name the input and check both possible values.

$$
\forall x : \mathrm{Bool},\qquad \neg(\neg x) = x
$$

```jihoop check
theorem twice : (x: Bool) -> Path(Bool, !(!x), x) by {
    intro x
    cases x
    refl
}

theorem twiceAsTerm : (x: Bool) -> Path(Bool, !(!x), x) {
    fn x => if x { refl } else { refl }
}

theorem twiceAutomatically : (x: Bool) -> Path(Bool, !(!x), x) by { decide }
```

Save any example on this page as `demo.jhp` and run `jihoop check demo.jhp`.
From a source checkout, try `out/jihoop run examples/tactics.jhp` after `jbuild build`.

Remove `refl` from `twice` and check again. At the closing brace the
compiler prints the first unfinished goal and the locals in scope.

```text
  x : Bool = true
  goal: Path(Bool, true, true)
```

## Blocks and subgoals

Use `by { ... }` as the body of a `def`, `theorem` or `opaque`, or inside
an expression with an expected type. Give a `let` binding a type if its
value is a tactic block. Separate steps with newlines or semicolons.
Each step works on the first pending goal. Braces around a subproof
require it to finish exactly one goal.

```jihoop check
theorem choose(A: Type, x: A) -> Sigma(y: A, Path(A, x, y)) by {
    split
    { exact x }
    { refl }
}

theorem applyTwice(A: Type, f: A -> A) -> A -> A by {
    intro x
    let first: A = by { apply f; exact x }
    apply f
    assumption
}
```

In `choose`, the first goal is `A`. Choosing `x` makes the second goal
`Path(A, x, x)`. The whole proof can also be written `by { exists x; refl }`.
In `applyTwice`, `assumption` selects `first`, the newest visible local
of type `A`.

| Step | Effect |
| --- | --- |
| `intro x y` | Introduce one argument per name. At a path goal the name denotes a dimension and both endpoints are checked. |
| `exact t` | Check an ordinary cubical expression against the goal. |
| `assumption` | Use the most recent visible local with a definitionally equal type. |
| `refl` or `rfl` | Check that the path family is constant and the endpoints agree by computation. |
| `let x: T = t` | Name an intermediate result for the rest of the current proof. The annotation is optional when `t` has an inferable type. |
| `apply f` | Supply missing function arguments as subgoals in order, stopping once the result has the goal type. |
| `split` or `constructor` | Prove the two fields of a `Sigma` in order. |
| `exists t` | Use `t` as the first field and continue with the second. |

For a bare lemma, `apply` tries to infer bracketed parameters from its
conclusion. You can supply a partial application like `apply equiv(f, g)`
or give the parameters explicitly with `apply equiv[A, B](f, g)`.
Ordinary arguments are checked in order, so a witness can determine
the type of the next argument.

## Case analysis and induction

On `Bool` and payload-free sums, `cases x` runs the rest of the current
block separately for each constructor. Use `{ cases x; refl }` to keep
the split inside one subgoal. For different proofs in each branch,
write the patterns explicitly. This also supports the `return` clauses
and induction hypotheses of [higher inductive matches](hit.md).

```jihoop check
hit Nat { zero: Nat, suc(n: Nat): Nat }

def plusNat(a: Nat, b: Nat) -> Nat {
    match a { zero => b, suc(_) with (k) => suc(k) }
}

theorem zeroOnRight(n: Nat) -> Path(Nat, plusNat(n, zero), n) by {
    cases n {
        zero => { refl }
        suc(k) with (ih) => { rw ih; refl }
    }
}
```

In the successor branch, `ih` proves `Path(Nat, plusNat(k, zero), k)`.
Rewriting under `suc` makes both endpoints `suc(k)`. The ordinary
match checker checks coverage, dependent arguments and any higher
constructor boundaries. Split a variable before introducing arguments
whose types depend on it.

`decide` introduces finite inputs, tries `refl` and splits finite
variables that still occur in the equation. It stops at the first
branch it cannot close. The [traffic light example](../examples/tactics.jhp)
uses it to verify a three-step cycle. Change the theorem to two steps
to see the input `Amber` and the unequal endpoints `Green` and `Amber`.
The number of cases can grow exponentially. The usual
[checker limits](cubical.md#scope-and-trust) apply.

## Paths

```jihoop check
theorem meet(A: Type, x: A, y: A, z: A, p: Path(A, x, y), q: Path(A, z, y))
    -> Path(A, x, z) by {
    trans y
    { exact p }
    { symm; exact q }
}

theorem pointwise(A: Type, B: A -> Type, f: (x: A) -> B(x), g: (x: A) -> B(x),
    h: (x: A) -> Path(B(x), f(x), g(x))) -> Path((x: A) -> B(x), f, g) by {
    funext x
    exact h(x)
}
```

- `trans y` splits a path in a fixed type at `y`. It composes the two
  paths with the same box as [`concat`](https://github.com/jihoop-lang/libmath/blob/main/foundations/cubical.jhp).
- `symm` reverses the goal. For `PathP` it also reverses the family.
- `funext x` turns a path of functions into a pointwise path at a fresh
  argument `x`. The domain must be fixed. The codomain may depend on
  the argument and the path dimension.

## Rewriting

Given `p: Path(A, x, y)`, `rw p` changes a goal `T(x)` to `T(y)`.
Use `rw <- p` for the opposite direction. A rewrite leaves the new
goal for the next tactic, even when `refl` suffices.

```jihoop check
theorem cancel(A: Type, f: A -> A, g: A -> A,
    undo: (a: A) -> Path(A, g(f(a)), a),
    y: A, z: A, p: Path(A, f(y), f(z))) -> Path(A, y, z) by {
    rw <- undo(y)
    rw p
    exact undo(z)
}

def move(A: Type, F: A -> Type, x: A, y: A, p: Path(A, x, y), v: F(x))
    -> F(y) by {
    rw <- p via z => F(z)
    exact v
}
```

The first rewrite in `cancel` expands `y` to `g(f(y))`. The second changes
`f(y)` to `f(z)`. The last step closes the goal with `undo(z)`.

Automatic rewriting looks for all matching endpoints in the normalized
goal. It can reconstruct common forms such as function applications,
projections, constructors, finite matches and ordinary path types.
For selected occurrences or a more complex family, give the type
directly with `via z => T(z)`. The checker verifies the family at an
open dimension and compares its endpoint with the original goal.
For `move` the resulting term is `transport(path i => F(p(i)), v)`.

## Proof checking

The compiler uses the goals to build a proof expression. Each branch of
`cases` or `decide` gets its own expression. Once an outer `by` block
finishes, the [cubical checker](cubical.md) checks the entire expression
again in the original context, including nested proofs. It reconstructs
implicit arguments and checks dependent operands in order. Replay rejects
unresolved goals and scripts. The compiler rejects extra steps even in
unused declarations.

Only the result of this second check is used by later declarations and
runtime lowering. A finite `def` can compute with it, as in the
[traffic light program](../examples/tactics.jhp). The
[work report](compiler.md#cubical-work-limits) counts completed replays.
