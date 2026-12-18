# Mathematics library

The [standard library](packages.md#standard-library) includes the
mathematics modules under `@std/math/`. Installed copies work offline
in standalone files and projects. The browser playground uses the same
paths for programs with a `main` function.

Save this proof as `odd.jhp` and run `jihoop check odd.jhp`. The parity
module supplies signed integers and reduction modulo two.

```jihoop check
include "@std/math/algebra/parity.jhp"

theorem minusOneIsOdd : Path(Bool, oddInt(Below(zero)), true) { refl }
```

## Find a module

For a first proof, start with [Boolean negation](tactics.md). If you
already know groups, follow [winding numbers](hit.md#winding-numbers) into
[fundamental groups](algebra.md). For geometry, compare the
[point with a nilpotent](geometry.md#a-point-with-a-nonzero-nilpotent)
with its [derived self-intersection](derived.md#a-derived-self-intersection).

| Subject | Example include path | Further reading |
| --- | --- | --- |
| [Foundations](../lib/math/foundations/) | `@std/math/foundations/cubical.jhp` | [Paths and univalence](cubical.md), [quotients](quotients.md) |
| [Data](../lib/math/data/) | `@std/math/data/integer.jhp` | [Vectors](families.md), [lists](nested.md), [typed syntax](inductive.md) |
| [Cardinals](../lib/math/cardinal/) | `@std/math/cardinal.jhp` | [Countability, alephs, beths and limits](cardinal.md) |
| [Algebra](../lib/math/algebra/) | `@std/math/algebra/group.jhp` | [Groups, rings and fields](algebra.md), [quotient groups](quotients.md) |
| [Algebraic geometry](../lib/math/geometry/) | `@std/math/geometry.jhp` | [Ideals, spectra and schemes](geometry.md) |
| [Derived algebraic geometry](../lib/math/derived/) | `@std/math/derived/core.jhp` | [Derived affines, homotopy and examples](derived.md) |
| [Topology](../lib/math/topology/) | `@std/math/topology/winding.jhp` | [The circle and torus](hit.md), [the figure eight](eight.md) |
| [Category theory](../lib/math/category/) | `@std/math/category/yoneda.jhp` | [Presheaves](yoneda.md), [monads](monad.md) |

Use `@std/math/algebra.jhp` for the group, ring, field and quotient
libraries together. The collection `@std/math/commutative.jhp` supplies
ring homomorphisms, modules, split square-zero extensions, ideals,
quotient rings and localization. It is
included by `@std/math/geometry.jhp`. Use `@std/math/topology.jhp` for fundamental groups
and their computations. The collections `@std/math/hit.jhp`,
`@std/math/families.jhp` and `@std/math/inductive.jhp` group examples
by the type of inductive definition they use.

All included files share a namespace. Including an individual module
keeps the set of names and proofs to check smaller. For example, the
proof above needs no facts about circles. To compute the parity of a
loop's winding number, use the module that combines both subjects.

```jihoop check
include "@std/math/topology/loopparity.jhp"

theorem oneTurnIsOdd : Path(Bool, fst(loopParity)(loop), true) { refl }
```

The [total work limit](compiler.md#cubical-work-limits) includes imports.
Each of `@std/math/geometry.jhp`, `@std/math/derived/core.jhp`,
`@std/math/derived/spec.jhp` and `@std/math/derived.jhp` fits the
default limit on its own. The last file includes the complete derived
self-intersection. For individual constructions see the
[derived import guide](derived.md#choose-an-import). If `proof.jhp`
needs both `geometry.jhp` and `derived.jhp`, run
`jihoop check --cubical-total 32000000 proof.jhp` to give that invocation
more room.

## Reuse a construction

Choose the module that defines the concept. For example, a proof about
natural numbers can include [nat.jhp](../lib/math/data/nat.jhp).
[natset.jhp](../lib/math/data/natset.jhp) adds the proof that any two
paths between the same numbers agree. [integer.jhp](../lib/math/data/integer.jhp)
and [intset.jhp](../lib/math/data/intset.jhp) follow the same split.

| If you need | Start with | Also used by |
| --- | --- | --- |
| `One` and `star` | [foundations/unit](../lib/math/foundations/unit.jhp) | Empty environments and the whole open |
| `IsProp`, `IsSet` and subtypes | [foundations/sets](../lib/math/foundations/sets.jhp) | Structures, sections and hom-sets |
| Products of sets | [foundations/product](../lib/math/foundations/product.jhp) | Writer and direct products of groups |
| Binary operations and their preservation | [algebra/operation](../lib/math/algebra/operation.jhp) | Group and ring homomorphisms |
| Associativity, identity and their laws | [algebra/monoid](../lib/math/algebra/monoid.jhp) | Writer, groups and rings |
| Group homomorphisms | [algebra/grouphom](../lib/math/algebra/grouphom.jhp) | Ring maps and group isomorphisms |
| Modules and linear maps | [algebra/module](../lib/math/algebra/module.jhp) | Square-zero extensions and the π₀ action on πₙ |
| Linear isomorphisms | [algebra/moduleiso](../lib/math/algebra/moduleiso.jhp) | Coordinates on the homotopy modules of derived affines |
| A commutative ring from operations and laws | [algebra/commlaws](../lib/math/algebra/commlaws.jhp) | Localization and rings of sections |
| A category of structure-preserving maps | [category/structured](../lib/math/category/structured.jhp) | Groups and rings |
| A diagram of rings | [category/ringcategory](../lib/math/category/ringcategory.jhp) | Simplicial rings and restriction of sections |

The same definitions work at different [universe levels](cubical.md#universe-parameters).
For example, a ring of sections lives in `Type1`. At each point a germ
lives in `Type`. The general theorem `mapZero` about ring homomorphisms
applies directly to evaluation between them.

```jihoop check
include "@std/math/geometry/sectionring.jhp"

theorem evaluateZero(T: Space, O: RingSheaf(T), U: Open(T), x: Points(T), u: fst(U)(x))
    -> Path(fiber(T, fst(O), x), fst(sectionZero(T, O, U))(x, u), ringZero(fst(ringsAt(T, O, x)))) {
    mapZero[RingSections(T, O, U), fiber(T, fst(O), x)](
        sectionRing(T, O, U), ringsAt(T, O, x), sectionEvaluation(T, O, U, x, u))
}
```

## Updating existing proofs

- Use the compiler and library from the same installation. In a source
  checkout, run `./dev` to build a compiler that understands `.{u}`.
- Include modules you use directly. For instance, add `data/integer.jhp`
  for `Int` when using vectors, `algebra/product.jhp` for products of
  groups when using Writer, and `foundations/univalence.jhp` for the
  univalence theorem when using sets. All three paths start at `@std/math/`.
  Use `@std/math/algebra/hom.jhp` when a proof needs `GroupIso`.
- Some proofs, including `propLine`, `homUnit` and `homInverse`, are now
  opaque. Their path endpoints still compute. A proof that unfolded a
  body at a variable dimension should use the stated path instead.
- `EnvUnit`, `startEnv`, `IsProp1`, `IsSet1` and `CommRingLaws1` still
  work. New code can use `One`, `star`, `IsProp`, `IsSet` and `CommRingLaws`.
- If you built `Coordinates` from pointwise proofs, call `makeCoordinates`.
  The stored proof now compares whole sections. Use `evaluateAt` for
  the map into a stalk.
- If you assembled `SimplicialRing` or `SimplicialHom` with nested pairs,
  use `makeSimplicialRing` and `makeSimplicialHom` with the same pointwise
  laws. Read the laws with `actId`, `actCompose` and `simplicialNatural`.
  The stored proofs now compare whole ring homomorphisms.
