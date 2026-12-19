# Mathematics library

The [installed libraries](packages.md#installed-libraries) include
`@libmath`, a separate collection of mathematical modules. It works offline
in standalone files and projects. The browser playground uses the same
paths for programs with a `main` function.

Save this proof as `odd.jhp` and run `jihoop check odd.jhp`. The first
import supplies parity. The next two bring the integer and natural
number constructors into scope.

```jihoop check
import "@libmath/algebra/parity.jhp" { oddInt }
import "@libmath/data/integer.jhp" { Below }
import "@libmath/data/nat.jhp" { zero }

theorem minusOneIsOdd : Path(Bool, oddInt(Below(zero)), true) { refl }
```

## Find a module

For a first proof, start with [Boolean negation](tactics.md). If you
already know groups, follow [winding numbers](hit.md#winding-numbers) into
[fundamental groups](algebra.md). For geometry, compare the
[point with a nilpotent](geometry.md#a-point-with-a-nonzero-nilpotent)
with its [derived self-intersection](derived.md#a-derived-self-intersection).

| Subject | Example import path | Further reading |
| --- | --- | --- |
| [Foundations](../lib/libmath/foundations/) | `@libmath/foundations/cubical.jhp` | [Paths and univalence](cubical.md), [quotients](quotients.md) |
| [Data](../lib/libmath/data/) | `@libmath/data/integer.jhp` | [Vectors](families.md), [lists](nested.md), [typed syntax](inductive.md) |
| [Cardinals](../lib/libmath/cardinal/) | `@libmath/cardinal.jhp` | [Countability, alephs, beths and limits](cardinal.md) |
| [Algebra](../lib/libmath/algebra/) | `@libmath/algebra/group.jhp` | [Groups, rings and fields](algebra.md), [quotient groups](quotients.md) |
| [Algebraic geometry](../lib/libmath/geometry/) | `@libmath/geometry.jhp` | [Ideals, spectra and schemes](geometry.md) |
| [Radicals and reduction](../lib/libmath/reduced.jhp) | `@libmath/reduced.jhp` | [Nilpotents and quotients](affine.md) |
| [Prime separation](../lib/libmath/descent/) | `@libmath/descent.jhp` | [Detecting a power](affine.md) |
| [Affine coordinates](../lib/libmath/affine/) | `@libmath/affine.jhp` | [Global and principal sections](affine.md) |
| [Closed immersions](../lib/libmath/closed/) | `@libmath/closed.jhp` | [Equations and factorization](affine.md) |
| [Gluing schemes](../lib/libmath/gluing/) | `@libmath/gluing.jhp` | [Two open immersions](gluing.md) |
| [Polynomial algebras](../lib/libmath/polynomial.jhp) | `@libmath/polynomial.jhp` | [Formal differentiation and substitution](differential.md) |
| [Kähler differentials](../lib/libmath/differential/) | `@libmath/differential.jhp` | [Derivations, tangent spaces and exact sequences](differential.md) |
| [Cochain complexes](../lib/libmath/cohomology/) | `@libmath/cohomology.jhp` | [Quotients and filtered complexes](derham.md) |
| [Differential forms](../lib/libmath/derham/) | `@libmath/derham.jhp` | [De Rham cohomology and the Hodge filtration](derham.md) |
| [Čech cohomology](../lib/libmath/cech/) | `@libmath/cech.jhp` | [Matching sections and total complexes](projective.md) |
| [The projective line](../lib/libmath/projective/) | `@libmath/projective.jhp` | [Laurent polynomials, forms and residues](projective.md) |
| [Sheaves of modules](../lib/libmath/sheaves/) | `@libmath/sheaves.jhp` | [Frames and reconstruction](bundles.md) |
| [Line bundles](../lib/libmath/line/) | `@libmath/line.jhp` | [Gluing with a transition function](bundles.md) |
| [Chart coordinates](../lib/libmath/charts/) | `@libmath/charts.jhp` | [Global sections and matching polynomials](bundles.md) |
| [Twists](../lib/libmath/twist/) | `@libmath/twist.jhp` | [Twist cohomology and duality](twists.md) |
| [Derived algebraic geometry](../lib/libmath/derived/) | `@libmath/derived/core.jhp` | [Derived affines, homotopy and examples](derived.md) |
| [Topology](../lib/libmath/topology/) | `@libmath/topology/winding.jhp` | [The circle and torus](hit.md), [the figure eight](eight.md) |
| [Category theory](../lib/libmath/category/) | `@libmath/category/yoneda.jhp` | [Presheaves](yoneda.md), [monads](monad.md) |

Use `@libmath/algebra.jhp` for the group, ring, field and quotient
libraries together. The collection `@libmath/commutative.jhp` supplies
ring homomorphisms, modules, split square-zero extensions, ideals,
quotient rings and localization. The geometry collection
`@libmath/geometry.jhp` re-exports these names. Use `@libmath/topology.jhp` for fundamental groups
and their computations. The collections `@libmath/hit.jhp`,
`@libmath/families.jhp` and `@libmath/inductive.jhp` group examples
by the type of inductive definition they use.

For the other subject interfaces use `@libmath/foundations.jhp`,
`@libmath/data.jhp` and `@libmath/category.jhp`. These explicitly
[re-export names](modules.md#publish-an-interface). Importing a single
module gives you its own public declarations and keeps the set of
proofs to check smaller. To compute the parity of a loop's winding
number, import both the loop and the construction that acts on it.

```jihoop check
import "@libmath/topology/circle.jhp" { loop }
import "@libmath/topology/loopparity.jhp" { loopParity }

theorem oneTurnIsOdd : Path(Bool, fst(loopParity)(loop), true) { refl }
```

The [total work limit](compiler.md#cubical-work-limits) includes imports.
Each of `@libmath/geometry.jhp`, `@libmath/derived/core.jhp`,
`@libmath/derived/spec.jhp` and `@libmath/derived.jhp` fits the
default limit on its own. The last file includes the complete derived
self-intersection. For individual constructions see the
[derived import guide](derived.md#choose-an-import). If `proof.jhp`
needs both `geometry.jhp` and `derived.jhp`, run
`jihoop check --cubical-total 32000000 proof.jhp` to give that invocation
more room.

## Reuse a construction

Choose the module that defines the concept. For example, a proof about
natural numbers can import [nat.jhp](../lib/libmath/data/nat.jhp).
[natset.jhp](../lib/libmath/data/natset.jhp) adds the proof that any two
paths between the same numbers agree. [integer.jhp](../lib/libmath/data/integer.jhp)
and [intset.jhp](../lib/libmath/data/intset.jhp) follow the same split.

| If you need | Start with | Also used by |
| --- | --- | --- |
| `One` and `star` | [foundations/unit](../lib/libmath/foundations/unit.jhp) | Empty environments and the whole open |
| `IsProp`, `IsSet` and subtypes | [foundations/sets](../lib/libmath/foundations/sets.jhp) | Structures, sections and hom-sets |
| Products of sets | [foundations/product](../lib/libmath/foundations/product.jhp) | Writer and direct products of groups |
| Binary operations and their preservation | [algebra/operation](../lib/libmath/algebra/operation.jhp) | Group and ring homomorphisms |
| Associativity, identity and their laws | [algebra/monoid](../lib/libmath/algebra/monoid.jhp) | Writer, groups and rings |
| Group homomorphisms | [algebra/grouphom](../lib/libmath/algebra/grouphom.jhp) | Ring maps and group isomorphisms |
| Modules and linear maps | [algebra/module](../lib/libmath/algebra/module.jhp) | Square-zero extensions and the π₀ action on πₙ |
| Linear isomorphisms | [algebra/moduleiso](../lib/libmath/algebra/moduleiso.jhp) | Coordinates on the homotopy modules of derived affines |
| A commutative ring from operations and laws | [algebra/commlaws](../lib/libmath/algebra/commlaws.jhp) | Localization and rings of sections |
| A category of structure-preserving maps | [category/structured](../lib/libmath/category/structured.jhp) | Groups and rings |
| A diagram of rings | [category/ringcategory](../lib/libmath/category/ringcategory.jhp) | Simplicial rings and restriction of sections |

The same definitions work at different [universe levels](cubical.md#universe-parameters).
For example, a ring of sections lives in `Type1`. At each point a germ
lives in `Type`. The general theorem `mapZero` about ring homomorphisms
applies directly to evaluation between them.

```jihoop check
import "@libmath/algebra/ring.jhp" { ringZero }
import "@libmath/algebra/ringhom.jhp" { mapZero }
import "@libmath/geometry/ringsheaf.jhp" { RingSections, RingSheaf, ringsAt, sectionZero }
import "@libmath/geometry/sectionring.jhp" { sectionEvaluation, sectionRing }
import "@libmath/geometry/sheaf.jhp" { fiber }
import "@libmath/geometry/space.jhp" { Open, Points, Space }

theorem evaluateZero(T: Space, O: RingSheaf(T), U: Open(T), x: Points(T), u: fst(U)(x))
    -> Path(fiber(T, fst(O), x), fst(sectionZero(T, O, U))(x, u), ringZero(fst(ringsAt(T, O, x)))) {
    mapZero[RingSections(T, O, U), fiber(T, fst(O), x)](
        sectionRing(T, O, U), ringsAt(T, O, x), sectionEvaluation(T, O, U, x, u))
}
```

## Updating existing proofs

- Use the compiler and library from the same installation. In a source
  checkout, run `./dev` to build a compiler that understands `.{u}`.
- Import modules you use directly. For instance, add `data/integer.jhp`
  for `Int` when using vectors, `algebra/product.jhp` for products of
  groups when using Writer, and `foundations/univalence.jhp` for the
  univalence theorem when using sets. All three paths start at `@libmath/`.
  Use `@libmath/algebra/hom.jhp` when a proof needs `GroupIso`.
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
