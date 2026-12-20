# jihoop documentation

[Start with a traffic light](start.md). Write a program, change a transition
and ask the compiler to check that three ticks bring you back to the start.
The examples run in your browser. You can also [install jihoop](https://jihoop-lang.github.io/jihoop/#install)
and follow along in a terminal.

Use `jihoop doc` for the contents, `jihoop doc start` for the first lesson,
or `jihoop search TEXT` to [find a page](compiler.md#terminal-documentation).
Examples use the installed libraries `@std`, `@libmath` and `@libjihoop`. Commands beginning
with `./dev` or `out/jihoop` assume a source checkout.

## First steps

- [Your first program and proof](start.md) checks a traffic light from every starting color.
- [Language guide](language.md) covers syntax, values, pointers, patterns,
  compile-time execution and specialization.
- [Jihoop Script](script.md) runs dynamic `.jhps` programs, calls Jihoop
  functions and builds standalone executables.
- [Modules and visibility](modules.md) explains grouped imports, namespaces,
  local opens, parameterized modules and private implementation files.
- [Projects and packages](packages.md) explains `jihoop.jihoop`, local and
  Git dependencies, `@std`, the lock file and offline builds.

## Types and proofs

- [Cubical programs and proofs](cubical.md) covers dependent types,
  [universe parameters](cubical.md#universe-parameters), paths,
  equivalences, computational univalence and the boundary with native code.
- [Proof tactics](tactics.md) introduces `by` blocks, subgoals, finite
  case analysis, induction and rewriting along paths.
- [Higher inductive types](hit.md) covers cells, induction, winding numbers,
  and the equivalence between a torus and a pair of circles.
- [Mutual and indexed families](families.md) covers simultaneous induction,
  length-indexed vectors, the double cover and indexed identity types.
- [Nested recursion](nested.md) covers folds and induction over trees
  with children in user-defined containers.
- [Inductive-inductive types](inductive.md) covers contexts, typed terms
  and interpretation of one family over another.
- [Set truncation and quotients](quotients.md) explains how recursive
  path fields identify parallel paths, how to descend operations to
  classes and why ℤ/2ℤ is isomorphic to the additive group of 𝔽₂.

## Mathematics

- [Mathematics library](math.md) groups the modules under `@libmath/`
  by subject and shows how to check proofs that use them.
- [Transfinite cardinals](cardinal.md) numbers pairs of naturals, constructs a
  missing sequence, and compares aleph and beth numbers through iterated limits.
- [Groups, rings and fields](algebra.md) covers group univalence, the
  fundamental groups of the circle, torus and sphere, and the field
  of two elements.
- [The figure eight](eight.md) derives its free fundamental group,
  decides equality of loops and computes the map to the torus.
- [Categories and the Yoneda lemma](yoneda.md) reconstructs a natural
  transformation from its value at the identity and proves that the
  Yoneda embedding is fully faithful.
- [Monads and Kleisli composition](monad.md) derives the laws of `bind`
  and builds a Writer monad from any monoid.
- [Algebraic geometry and schemes](geometry.md) builds the Zariski
  spectrum, local rings, the structure sheaf, affine charts and morphisms.
- [Recovering affine coordinates](affine.md) recovers functions on
  distinguished opens and interprets equations as closed subschemes.
- [Gluing schemes along open immersions](gluing.md) constructs a scheme
  from two charts, its maps and its ring of global functions.
- [Differentials and tangent spaces](differential.md) computes directions
  at a crossing using polynomials, dual numbers and Kähler differentials.
- [De Rham cohomology and the Hodge filtration](derham.md) compares closed
  and exact forms, constructs products and computes the first two pages.
- [The projective line and Čech cohomology](projective.md) computes the
  Hodge table on two affine charts and reads the top class by its residue.
- [Line bundles and global sections](bundles.md) constructs a line bundle
  from two frames and computes the sections of each twist.
- [Twists and residue duality on the projective line](twists.md) computes
  all twists on the two charts and proves that the pairing is perfect.
- [Derived algebraic geometry](derived.md) constructs homotopy modules,
  simplicial structure sheaves and resolved tensor products. Examples
  include a square-zero extension and a derived self-intersection.

## Compiler and tools

- [Library reference](api.md) lists module imports, declarations and their source locations.
- [Compiler and command line](compiler.md) describes the driver, the
  intermediate instructions and the tinyasm backend.
- [Targets and cross-compilation](targets.md) covers Linux, WASI and cross-host tests.
- [Optimization](optimization.md) describes the shared passes, target-specific
  code generation and code size measurements.
- [Benchmarks against GCC](benchmarks.md) lists the measurements and how to reproduce them.
- [Bootstrap and testing](bootstrap.md) explains how to rebuild and verify
  the native compiler, including the independent Jihoo starting point.
- [Release notes](releases.md) summarize changes since 0.4.0.

## Programs to read

| Source | What to look for |
| --- | --- |
| [hello.jhp](../examples/hello.jhp) | Command-line arguments and byte strings |
| [modules](../examples/modules/main.jhp) | Two functions named `bytes` with different scales |
| [groups](../examples/modules/groups.jhp) | Apply one parameterized module to integers and bits |
| [packages](../examples/packages/jihoop.jihoop) | An application using a local library and `@std` |
| [tree.jhp](../examples/tree.jhp) | Recursive sum types with explicit stack storage |
| [choice.jhp](../examples/choice.jhp) | One function evaluated at two stages |
| [fibonacci.jhp](../examples/fibonacci.jhp) | Recursion in a constant initializer |
| [option.jhp](../examples/option.jhp) | Typed pipelines and compile-time callbacks |
| [result.jhp](../examples/result.jhp) | Chaining fallible functions with different result types |
| [univalence.jhp](../examples/univalence.jhp) | Transport between two different runtime representations |
| [tactics.jhp](../examples/tactics.jhp) | Proving that a traffic light returns to its starting color after three ticks |
| [circle.jhp](../examples/circle.jhp) | A double cover that exchanges two values on each turn |
| [winding.jhp](../examples/winding.jhp) | Signed counts for four loops in the circle |
| [torus.jhp](../examples/torus.jhp) | Two winding numbers from a path of groups |
| [eight.jhp](../examples/eight.jhp) | Reducing words with a cancellation table computed from paths |
| [grove.jhp](../examples/grove.jhp) | Trees and forests with a size index |
| [sheets.jhp](../examples/sheets.jhp) | Transport in an indexed double cover |
| [orientation.jhp](../examples/orientation.jhp) | Changing the sign of a winding number along a loop of groups |
| [f2.jhp](../examples/f2.jhp) | Addition and multiplication in a checked field |
| [scheme.jhp](../examples/scheme.jhp) | Gluing functions on the two charts of Spec(𝔽₂ × 𝔽₂) |
| [node.jhp](../examples/node.jhp) | Tangent vectors at the crossing of two lines and on each axis |
| [differential.jhp](../examples/differential.jhp) | An explicit nonzero first cohomology class over dual numbers |
| [plane.jhp](../examples/plane.jhp) | Classes of two-forms with two square-zero variables |
| [projective.jhp](../examples/projective.jhp) | Residues of overlap forms on the projective line |
| [shift.jhp](../examples/shift.jhp) | The action of two idempotents on π₁ of a square-zero extension |
| [cardinal.jhp](../examples/cardinal.jhp) | Flipping diagonal bits to construct a missing row |
| [derived.jhp](../examples/derived.jhp) | The differential and homotopy classes of a derived self-intersection |
| [yoneda.jhp](../examples/yoneda.jhp) | Reconstructing the states of two lamps for every wiring |
| [monad.jhp](../examples/monad.jhp) | Combining lamp commands in order with the Writer monad |
| [rose.jhp](../examples/rose.jhp) | Folding a list of child trees at each node |
| [context.jhp](../examples/context.jhp) | Interpreting a function whose result type depends on its input |
| [compiler/main.jhp](../compiler/main.jhp) | A complete self-hosted program |
