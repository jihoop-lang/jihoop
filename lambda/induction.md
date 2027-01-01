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
