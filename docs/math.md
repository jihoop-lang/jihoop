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
| [Topology](../lib/math/topology/) | `@std/math/topology/winding.jhp` | [The circle and torus](hit.md), [the figure eight](eight.md) |
| [Category theory](../lib/math/category/) | `@std/math/category/yoneda.jhp` | [Presheaves](yoneda.md), [monads](monad.md) |

Use `@std/math/algebra.jhp` for the group, ring, field and quotient
libraries together. Use `@std/math/topology.jhp` for fundamental groups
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

## Existing programs

The original paths still work. A file such as `@std/group.jhp` includes
the implementation at `@std/math/algebra/group.jhp`. Both paths may
appear in the same program. The compiler reads the implementation once.

When switching to the new paths, check for definitions that your code
previously obtained through another module.

- The original `parity.jhp`, `halves.jhp`, `modtwo.jhp` and `algebra.jhp`
  included the circle computation. Add `@std/math/topology/loopparity.jhp`
  for `loopParity`. For group univalence alone, use
  `@std/math/algebra/grouppath.jhp`.
- The original `abelianization.jhp` included the full topology collection.
  For proofs using the wedge or sphere alongside abelianization, add
  `@std/math/topology/wedge.jhp` or `@std/math/topology/spheregroup.jhp`.
