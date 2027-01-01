# Constructive algebra in Lambda

[한국어](README.ko.md) · [Language guide](../../README.md) · [Exports](mod.jhl)

Run the examples from the repository root on x86-64 or AArch64 Linux.

```sh
./bootstrap/jihoop-"$(uname -m)"-linux build jhl --offline -O3
out/jhl check lambda/lib/math/mod.jhl
printf 0 | out/jhl run lambda/examples/switches.jhl
printf 1 | out/jhl run lambda/examples/field.jhl
printf 01 | out/jhl run lambda/examples/foundations.jhl
```

The three programs print `false true false`, `1+1=0  1*1=1  zero=false`
and `different`. The [field example](../../examples/field.jhl) computes
addition by transporting a value along the path of types given by left
translation. It multiplies by a reciprocal constructed from a proof that
one is nonzero. The [switches example](../../examples/switches.jhl) proves
two cancellation laws, one by case analysis and one by rewriting.

## Use the library

Place this file next to `mod.jhl` to check a field law from a client.

```jhl
import "mod.jhl" { F2, fieldRing, times, timesZero }

theorem zeroAnnihilates(x: Bool): Path(times(fieldRing(F2()))(x)(false), false) =
    timesZero(fieldRing(F2()), x)
```

| Module | Contents |
| --- | --- |
| [Cubical](cubical.jhl) | Path induction, concatenation, cancellation and transport |
| [Propositions](proposition.jhl) and [sets](sets.jhl) | Contractions, subtypes and dependent sums |
| [Decisions](decidable.jhl) | Empty elimination, decidable equality and Hedberg's theorem |
| [Monoids](monoid.jhl), [groups](group.jhl) and [homomorphisms](grouphom.jhl) | Identities, inverses, actions and preservation laws |
| [Rings](ring.jhl) and [fields](field.jhl) | Distributivity, cancellation, reciprocals and the units group |
| [F₂](f2.jhl) | The field on Bool, its characteristic and decisions about zero |

These modules adapt a subset of [jihoop-lang/libmath at 830b61f](https://github.com/jihoop-lang/libmath/tree/830b61fcb6c80f5858cd5980074711e5a130b9af)
under [Apache-2.0](../../../LICENSE). Names, signatures and proofs have
been adapted to Lambda. The kernel checks the dependencies and every
proof body offline. A consumer can import selected names from `mod.jhl`
or depend directly on a smaller module.
