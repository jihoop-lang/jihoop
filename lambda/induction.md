# Structural induction in pure .jhp files

[한국어](induction.ko.md) · [Pure sources](pure.md) · [Example](examples/induction.jhp)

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
