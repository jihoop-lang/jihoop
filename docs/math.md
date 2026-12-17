# Mathematics library

The [standard library](packages.md#standard-library) includes the
mathematics modules under `@std/math/`. Installed copies work offline
in standalone files and projects. The browser playground uses the same
paths for programs with a `main` function.

Save this proof as `odd.jhp` and run `jihoop check odd.jhp`. The parity
module supplies signed integers and reduction modulo two.

```jihoop
include "@std/math/algebra/parity.jhp"

theorem minusOneIsOdd : Path(Bool, oddInt(Below(zero)), true) { refl }
```

## Find a module

| Subject | Example include path | Further reading |
| --- | --- | --- |
| [Foundations](../lib/math/foundations/) | `@std/math/foundations/cubical.jhp` | [Paths and univalence](cubical.md), [quotients](quotients.md) |
| [Data](../lib/math/data/) | `@std/math/data/integer.jhp` | [Vectors](families.md), [lists](nested.md), [typed syntax](inductive.md) |
| [Algebra](../lib/math/algebra/) | `@std/math/algebra/group.jhp` | [Groups, rings and fields](algebra.md), [quotient groups](quotients.md) |
| [Algebraic geometry](../lib/math/geometry/) | `@std/math/geometry.jhp` | [Ideals, spectra and schemes](geometry.md) |
| [Derived algebraic geometry](../lib/math/derived/) | `@std/math/derived.jhp` | [A derived self-intersection](derived.md) |
| [Topology](../lib/math/topology/) | `@std/math/topology/winding.jhp` | [The circle and torus](hit.md), [the figure eight](eight.md) |
| [Category theory](../lib/math/category/) | `@std/math/category/yoneda.jhp` | [Presheaves](yoneda.md), [monads](monad.md) |

Use `@std/math/algebra.jhp` for the group, ring, field and quotient
libraries together. The collection `@std/math/commutative.jhp` supplies
ring homomorphisms, ideals, quotient rings and localization. It is
included by `@std/math/geometry.jhp`. Use `@std/math/topology.jhp` for fundamental groups
and their computations. The collections `@std/math/hit.jhp`,
`@std/math/families.jhp` and `@std/math/inductive.jhp` group examples
by the type of inductive definition they use.

All included files share a namespace. Including an individual module
keeps the set of names and proofs to check smaller. For example, the
proof above needs no facts about circles. To compute the parity of a
loop's winding number, use the module that combines both subjects.

```jihoop
include "@std/math/topology/loopparity.jhp"

theorem oneTurnIsOdd : Path(Bool, fst(loopParity)(loop), true) { refl }
```

The [total work limit](compiler.md#cubical-work-limits) includes imports.
Each of `@std/math/geometry.jhp` and `@std/math/derived.jhp` fits the
default limit on its own. If `proof.jhp` needs both full collections,
run `jihoop check --cubical-total 32000000 proof.jhp` to give that
invocation more room.
