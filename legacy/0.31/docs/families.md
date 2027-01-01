# Mutual and indexed higher inductive types

An indexed family lets a constructor determine part of the result type. A `mutual` block lets several families refer to one another.

## Parameters and indices

```jihoop check
hit Nat { zero: Nat, suc(n: Nat): Nat }

hit Vec(A: Type) : Nat -> Type {
    nil: Vec(A, zero)
    cons(n: Nat, x: A, xs: Vec(A, n)): Vec(A, suc(n))
}

def size[A: Type, n: Nat](xs: Vec(A, n)) -> Nat {
    match xs { nil => zero, cons(_, _, _) with (k) => suc(k) }
}

theorem lengthLaw[A: Type, n: Nat](xs: Vec(A, n)) -> Path(Nat, size(xs), n) {
    match xs return { Vec(m, v) => Path(Nat, size(v), m) } {
        nil => refl
        cons(_, _, _) with (ih) => path i => suc(ih(i))
    }
}
```

The parameters in parentheses are uniform. Each constructor takes them
as leading arguments, as in `nil(Bool)`. The arguments after the colon
are indices. The constructor chooses its result indices. Here `cons`
takes the tail length as an ordinary field and returns a vector whose
length is one greater.

A `return` clause describes the result type of the match, also called its
*motive*. Bind the indices first, then a value at those indices.
The parameter `A` is already in scope. At `nil` the checker substitutes
`zero` and `nil(A)`. At `cons` the induction hypothesis `ih` proves the
law for the tail. Applying `suc` to that path gives the required law for
the entire vector.

For a single family, the checker can infer a dependent motive from the
expected type when the subject and its indices are distinct variables.
Generalizing the indices must preserve the parameters and the types of
other local hypotheses.

### Match a vector at a known length

When a local variable has a single fixed or computed index and the
expected type mentions both, the checker can also infer the return
clause. For `xs: Vec(A, suc(n))` and a goal
`Path(Nat, size(xs), suc(n))`, it proposes
`return { Vec(m, v) => Path(Nat, size(v), m) }`. The entire expression
`suc(n)` becomes `m`. The original `n` stays in scope. An index of
`zero` leaves the base case inside the definition of `size` unchanged.

The checker validates the proposed type at an arbitrary index, checks
every constructor and its boundaries, and compares the result at `xs`
with the expected type. A match with a local witness that depends on
`xs` keeps its constant result. Use `induction xs` to generalize the
witness or an explicit `return` to choose a different family, for example
when the same constant also occurs as a parameter.

The [vector proofs](../examples/indexed_induction.jhp) cover lengths
`zero`, `suc(n)` and `plus(n, m)`. They also prove map identity, fusion
and distribution over append. Appending an empty vector gives length
`plus(n, zero)`. The theorem `appendNil` constructs a dependent path
back to the original vector along the proof `plusZero(n)`. The theorem
`transfer` uses map identity to move evidence about a vector.

```sh
out/jihoop build jproof --offline
out/jihoop check --lib --cubical-proof out/vectors.jcube examples/indexed_induction.jhp
out/jihoop check --lib --cubical-goals out/vectors.jgoals examples/indexed_induction.jhp
out/jproof out/vectors.jcube out/vectors.jgoals
```

### Keep dependent arguments in scope

A wildcard `_` hides a name. The field or argument can still occur in the
goal or in the type of another field. For instance, `x` has type `F(i)`
below. Replacing `fn x` by `fn _` would leave the goal referring to an
unnamed value when splitting on `i`. Name the argument so `induction`
can generalize it and introduce it again in each branch.

```jihoop check
theorem same(F: Bool -> Type, i: Bool) -> (x: F(i)) -> Path(F(i), x, x) {
    fn x => by { induction i; refl }
}
```

### Change an accumulator in a match

Write `match n generalizing m` to let the recursive result take a new
value of `m`. Each branch receives `m` again. Supply an expected result
type and give the names of local variables separated by spaces.

```jihoop check
hit Nat { zero: Nat, suc(k: Nat): Nat }

def total(n: Nat, m: Nat) -> Nat {
    match n generalizing m {
        zero => m
        suc(_) with (go) => go(suc(m))
    }
}
```

In the [vector example](../examples/indexed_induction.jhp),
`reverseOnto(xs, ys)` moves each element of `xs` to the front of `ys`.
Generalizing the accumulator length `m` also generalizes `ys: Vec(A, m)`.
In the `cons` branch the recursive call is
`go(suc(m), cons(A, m, x, ys))`. Passing the old length with the new
vector fails the index check. The proof `reverseSize` uses
`cases xs generalizing m` with the same two arguments to its hypothesis.

The checker collects dependent locals transitively and passes them in
declaration order. Keep pattern names distinct from these arguments.
The subject must be a local variable and its type parameters stay fixed.
Use `return` separately when you want to supply the motive yourself.

## Simultaneous induction

```jihoop check
mutual {
    hit Left {
        start: Left
        toLeft(x: Right): Left
        leftEdge: Path(Left, start, toLeft(end))
    }
    hit Right {
        end: Right
        toRight(x: Left): Right
        rightEdge: Path(Right, end, toRight(start))
    }
}

def copy(x: Left) -> Left {
    match x return { Left(_) => Left, Right(_) => Right } {
        start => start
        toLeft(_) with (r) => toLeft(r)
        leftEdge(i) => leftEdge(i)
        end => end
        toRight(_) with (l) => toRight(l)
        rightEdge(i) => rightEdge(i)
    }
}

theorem copyEdge : Path(Path(Left, start, toLeft(end)), path i => copy(leftEdge(i)), leftEdge) {
    refl
}
```

The checker registers both type formers before checking the constructors.
Each edge needs a point declared in the other type. The checker visits
these dependencies first and rejects cycles between constructor
signatures. Recursion through the type formers is allowed.

A simultaneous match covers every constructor in the group. Give one
motive per type, or omit the return clause for a common constant result.
The order of clauses and methods is arbitrary. The hypotheses after
`with` correspond to recursive fields in field order. For example,
`toLeft` receives the result for a `Right`. Every method for a path or
higher cell must agree with the methods of its boundary on all faces.

## Computation and scope

- Every member of a mutual group has the same parameter types in the
  same order. Names can differ. Index types may differ between members.
  Write dependent indices as `(x: A) -> Path(A, x, x) -> Type`. Each
  index type and constructor field must fit the family's
  [result universe](hit.md#universe-levels). Members of a mutual block
  share their ordered universe parameters and result level.
- Direct recursive fields can use any member at the original parameters.
  Their indices can refer to earlier nonrecursive fields. Result indices
  can also vary with cell dimensions. An [inductive-inductive block](inductive.md)
  can also index a family by an earlier member of the block. See
  [nested recursion](nested.md) for recursive fields under user-defined
  containers. A group can contain up to 128 types and 128 total
  constructors, subject to the [checker limits](cubical.md#scope-and-trust).
- A match checks all methods, including at a fixed index. It does not
  discard cases by unifying indices. In particular, fixing both endpoints
  of `Id` cannot justify an induction that identifies every loop with
  `same`. The [motive checker](../compiler/cubical/motive.jhp) keeps
  repeated indices and parameters fixed during inference.
- An [index coercion](../compiler/cubical/index.jhp) retains the line of
  indices. Induction on it transports the result along the corresponding
  line of motives. If index types are independent of the parameters,
  the checker can move the parameters first and then replay the index
  line. For dependent index types it fills a square for each index over
  the earlier ones. The computation uses ideas from
  [Cavallo and Harper, sections 3.3 and 4](https://www.cs.cmu.edu/~rwh/papers/higher/paper.pdf#page=14).
  This implementation uses the project's De Morgan interval and
  composition rules. Some transports and formal boxes remain symbolic.

[The libmath examples](https://jihoop-lang.github.io/libmath/docs/families/) combine the two features and move indices along paths in a double cover.
