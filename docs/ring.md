# Checked ring proofs in Jihoop

[한국어](ring.ko.md) · [Native example](../examples/ring.jhl) · [Example solver](../examples/ring_solver.jhl)

The `ring C` tactic uses a module to turn a polynomial identity into a
proof. The module supplies the operations of the commutative ring `C`,
an expression language and a theorem about its evaluator. The final proof
is an ordinary application of that theorem.

## Try a small solver

From the repository root, run the [example](../examples/ring.jhl).

```sh
out/jihoop prove examples/ring.jhl
out/jihoop run examples/ring.jhl
```

It prints `1 = 1` for a calculation in the two-element field. The file also
proves statements for an arbitrary `CommRing(A)`. To try a new one, save
the following as `demo.jhl` in the repository root and run
`out/jihoop check demo.jhl`.

```jhl
import "examples/ring_solver.jhl" { exchange as ringSolver }
import "lib/math/ring.jhl" { CommRing, plus, times }

theorem exchange[A: Type](C: CommRing(A), x: A, y: A):
    Path(A, plus(fst(C), x, y), plus(fst(C), y, x)) by {
    ring C
}

theorem scaled[A: Type](C: CommRing(A), a: A, b: A, x: A, y: A, p: Path(A, x, y)):
    Path(A, times(fst(C), a, x), times(fst(C), a, y)) by {
    ring C using [(a, p)]
}
```

The example solver handles an exchange of the outer arguments of a sum
or product, and sums of explicitly weighted equations. In `scaled`, change
`[(a, p)]` to `[(b, p)]`. The checker reports `refl endpoints differ`
because the supplied weight no longer accounts for the two products.

## Select a solver and supply premises

- `ring C` uses the module named `ringSolver` in the current scope.
- `ring C via API.solver` selects an exported module. A local binding
  with the same name as the root of the qualifier shadows it.
- `ring C using [p]` gives `p` coefficient one. A pair `(k, p)` supplies
  an explicit coefficient. Each premise must be a path in the goal's
  carrier. The order and direction of the paths are preserved.

For example, if `p` proves `x = y` and `q` proves `y = z`, the last step of
`linear` in the example is `ring C using [(a, p), (b, q)]`. Its goal is
`a·x + b·y = a·y + b·z`.

The [`lambda` branch of libmath](https://github.com/jihoop-lang/libmath/tree/lambda)
provides a solver that normalizes commutative ring polynomials. With that
checkout in `../libmath`, check its native proofs directly.

```sh
out/jihoop prove ../libmath/tests/ring_tactic.jhl
```

For a legacy project, `out/jihoop port` converts the supported pure
subset of `.jhp` and its dependencies. Choose a destination that does
not yet exist. The converter escapes names that collide with primitives
and cannot translate arbitrary effectful programs. The following
commands use the legacy source distributed alongside the native proofs.

```sh
out/jihoop port --package libmath ../libmath -o out/ring-demo ../libmath/tests/ring_tactic.jhp
out/jihoop prove out/ring-demo/libmath/tests/ring_tactic.jhl
```

## What the checker verifies

The solver must be an ordinary module without parameters. Its public
members have the following roles. Jihoop also accepts `empty_` and
`join_` for the two primitive names escaped by `out/jihoop port`.

| Members | Purpose |
| --- | --- |
| `zero`, `one`, `neg`, `add`, `mul` | Operations applied to `C`. The checker verifies their types and probes them on fresh variables. |
| `zeroTerm`, `oneTerm`, `negTerm`, `addTerm`, `mulTerm` | Construct the corresponding expressions. |
| `first`, `next`, `atom` | Assign an index to each distinct remaining term, sharing indices between the goal and premises. |
| `empty`, `push` | Build the valuation from indices to values. |
| `prove` | Take `C`, the valuation, two expressions and a certificate. |
| `weight`, `join`, `proveUsing` | Combine weighted premises. Before the certificate, `proveUsing` takes this combination and the original proofs, paired in order. |

The certificate is `refl`, checked against the exact type required by
the chosen theorem. The checker also verifies the proof at an open
dimension and compares both endpoints with the goal. A module returning
only `Path(A, x, x)` cannot prove `Path(A, x, y)` for arbitrary `y`.

The search accepts up to 64 distinct atoms and 64 premises, with at
most 4,096 reflected nodes and 96 levels per expression. Reduction and
generated terms also have work and size limits. For consecutive iterates
`x, f(x), f(f(x)), …`, a unary index may use a compact fold after checking
the index constructors and both lookup rules. If the limits are exceeded,
split the claim into smaller lemmas.
