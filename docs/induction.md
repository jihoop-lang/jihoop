# Structural induction in Lambda

[한국어](induction.ko.md) · [Pure sources](pure.md) · [Example](examples/induction.jhp)

Native `.jhl` files support the same `match ... return { ... } { ... }`
and `with` clauses as pure `.jhp` sources. See the
[native example](examples/namespaces/store.jhl) for a `mutual` block
inside a namespace.

The native `match ... with ... end` form also accepts an induction
clause after a constructor pattern. The [tree example](examples/tree.jhl)
ignores the two subtrees and uses their sums in left-to-right order.

```jhl
data Tree(A: Type) = Leaf(value: A) | Fork(left: Tree(A), right: Tree(A))

def sum(t: Tree(U64)): U64 =
    match t with
        Fork(_, _) with (l, r) => l + r,
        Leaf(x) => x
    end
```

Each `_` occupies one field or hypothesis slot. Repeated wildcards
introduce no readable binding, so a surrounding name remains in scope.
Ordinary names in a pattern must be distinct. For compatibility, a
native arm without braces or an induction clause can still read a lone
`_` as a field, as in `Leaf(_) => _`. Prefer `Leaf(x) => x` in new code.
Run `out/jhl run lambda/examples/tree.jhl` to print `42`.

## Proving that two maps compose

The tree example also proves that mapping `f` and then `g` gives the
same tree as mapping `λ x => g(f(x))` once.

```jhl
theorem mapTwice[A: Type, B: Type, C: Type](t: Tree(A), f: A -> B, g: B -> C):
    Path(Tree(C), map(B, C, map(A, B, t, f), g), map(A, C, t, λ x => g(f(x)))) by {
    induction t
    simp
}
```

`induction t` builds a `match` on the local variable `t` and runs the
remaining proof in every branch. At a `Leaf`, both sides compute to the
same value. At a `Fork`, the proof gets a separate induction hypothesis
for each subtree. `simp` uses both paths to build a path between the two
forks. The checker verifies each branch, the resulting line and both
endpoints.

You can also write `by { induction t; simp }` or use `by { simp }` on its
own. For a `Path` in a fixed type, `simp` tries reflexivity, then local
paths in either direction and congruence under a common constructor or
operation. The search is bounded. Give an explicit proof if these steps
cannot connect the endpoints.

Use `induction` on `Bool`, ordinary data with direct recursive fields,
or a [single indexed family](indexed.md) with point constructors.
For a nested or mutual induction, an explicit return family or a path
constructor, write out the `match`.

The examples below use pure `.jhp` syntax.

An ordinary pattern binds the fields of a constructor. Its optional
`with` clause binds a result for each recursive field, in field order.
A function can use those results to compute a new value. A proof can use
them as induction hypotheses.

```jhp
hit Nat { zero: Nat next(n: Nat): Nat }

def plus(n: Nat, m: Nat) -> Nat {
    match n {
        zero => m
        next(_) with (sum) => next(sum)
    }
}

theorem plusZero(n: Nat) -> Path(Nat, plus(n, zero), n) {
    match n return { Nat(k) => Path(Nat, plus(k, zero), k) } {
        zero => refl
        next(_) with (proof) => path i => next(proof(i))
    }
}
```

The return clause gives the result type for each possible input `k`.
In the successor branch, `proof` connects `plus(k, zero)` to `k` at the
predecessor. Applying `next` at every point constructs the required path
at the successor. Here the checker can also infer the return clause from
the theorem's expected type.

Use `_` for a field whose value you do not need. For a constructor with
fields `left: Tree`, `label: Bytes`, `right: Tree`, the clause
`with (l, r)` supplies the two results for `left` and `right`. The label
does not contribute an induction hypothesis. A direct recursive field
must use the family's declared type parameters unchanged.

A recursive call written explicitly still needs a structurally smaller
argument. An induction hypothesis is a previously computed result and
cannot stand in for a smaller argument.

```sh
out/jhl check lambda/examples/induction.jhp
out/jhl run lambda/examples/induction.jhp
```

The example verifies `plusZero` and prints `four`.

## Induction through a container

In the [tree example](examples/nested.jhp), a node stores a label and a
chain of children. `Tree(A)` is the recursive type and `Chain` is an
ordinary data type with one type parameter.

```jhp
hit Chain(A: Type) {
    end: Chain(A)
    link(x: A, xs: Chain(A)): Chain(A)
}
hit Tree(A: Type) { node(x: A, xs: Chain(Tree(A))): Tree(A) }

def map[A: Type](t: Tree(A), B: Type, f: A -> B) -> Tree(B) {
    match t { node(x, _) with (ys) => node(B, f(x), ys) }
}
```

The result type `Tree(B)` is independent of the input tree. This lets
the checker build a traversal that returns `ys: Chain(Tree(B))` in the
original order. The traversal checks every constructor application and
requires a strictly positive container. Start on a chain by writing
`match ts return { Tree(_) => Tree(B) }` with the same node branch.

For a result that depends on the input, give both return families and
one branch per constructor of both types. The example proves that
mapping the identity leaves a chain unchanged. The `link` branch gets a
proof for the first tree and one for the rest of the chain. It also
demonstrates computing a single total over all the trees. Run
`out/jhl run lambda/examples/nested.jhp` to get exit status 42.

## Mutually indexed families

A `mutual` block lets the indices of a later family refer to earlier
families. Their constructors can refer to each other. In the
[schema example](examples/mutual.jhp), a schema grows by a column that
belongs to the current schema. A cell has two indices. Its column must
belong to the schema at the first index.

```jhp
pub mutual {
    hit Schema {
        start: Schema
        add(s: Schema, c: Column(s)): Schema
    }
    hit Column : Schema -> Type {
        flag(s: Schema): Column(s)
        count(s: Schema): Column(s)
        lift(s: Schema, c: Column(s), d: Column(s)): Column(add(s, c))
    }
    hit Cell : (s: Schema) -> Column(s) -> Type {
        bit(s: Schema, b: Bool): Cell(s, flag(s))
        number(s: Schema, n: U64): Cell(s, count(s))
        newest(s: Schema, c: Column(s)): Cell(add(s, c), lift(s, c, c))
    }
}
```

The example gives the same three return clauses when starting at a
schema, column or cell.

```jhp
Schema(_) => Type
Column(_, _) with (R) => R -> Type
Cell(_, _, _) with (R, C) => (r: R) -> C(r)
```

Each clause lists its indices followed by its subject. In this position
`with` binds the **results for the inductive indices**. Here `R` is the
row type computed for the schema. `C` gives the type of the chosen column
at each row, so reading the cell at row `r` produces a value of type
`C(r)`.

Give one branch for every constructor in the whole group. In the branch
`add(_, _) with (R, C) => Sigma(r: R, C(r))`, the hypotheses correspond
to the two constructor fields. This branch tells the checker that the
image of the index `add(s, c)` is a pair. The branch for `newest` can
therefore read the new value with `snd`. The example proves this
computation rule even for an arbitrary schema and column.

A common constant result type allows omitting the return clauses.
Families in a group share a uniform prefix of type parameters. Inductive
indices must be fields or applications of previously checked constructors.
The checker rejects recursive occurrences in function domains, changes
to uniform parameters and elimination on a family while checking its
signature.

```sh
out/jhl check lambda/examples/mutual.jhp
out/jhl run lambda/examples/mutual.jhp
```

The program reads a number from a row and prints `42`.
