# jihoop documentation

Start with the [quick start](../README.md#try-it).
After `./dev`, use `out/jihoop doc` for the contents,
`out/jihoop doc language` to read the first page, or
`out/jihoop search TEXT` to [find a page](compiler.md#terminal-documentation).
In the Linux release archives, use `bin/jihoop` for the same commands.

- [Language guide](language.md) covers syntax, values, pointers, patterns,
  compile-time execution and specialization.
- [Cubical programs and proofs](cubical.md) covers dependent types, paths,
  equivalences, computational univalence and the boundary with native code.
- [Proof tactics](tactics.md) introduces `by` blocks, subgoals, finite
  case analysis, induction and rewriting along paths.
- [Higher inductive types](hit.md) covers cells, induction, winding numbers,
  and the equivalence between a torus and a pair of circles.
- [Mutual and indexed families](families.md) covers simultaneous induction,
  length-indexed vectors, the double cover and indexed identity types.
- [Groups, rings and fields](algebra.md) covers group univalence, the
  fundamental groups of the circle, torus and sphere, and the field
  of two elements.
- [Categories and the Yoneda lemma](yoneda.md) reconstructs a natural
  transformation from its value at the identity and proves that the
  Yoneda embedding is fully faithful.
- [Monads and Kleisli composition](monad.md) derives the laws of `bind`
  and builds a Writer monad from any monoid.
- [The figure eight](eight.md) derives its free fundamental group,
  decides equality of loops and computes the map to the torus.
- [Set truncation and quotients](quotients.md) explains how recursive
  path fields identify parallel paths, how to descend operations to
  classes and why ℤ/2ℤ is isomorphic to the additive group of 𝔽₂.
- [Nested recursion](nested.md) covers folds and induction over trees
  with children in user-defined containers.
- [Inductive-inductive types](inductive.md) covers contexts, typed terms
  and interpretation of one family over another.
- [Compiler and command line](compiler.md) describes the driver, the
  intermediate instructions and the tinyasm backend.
- [Targets and cross-compilation](targets.md) covers Linux, WASI and cross-host tests.
- [Optimization](optimization.md) describes the shared passes and x86-64 tuning.
- [Benchmarks against GCC](benchmarks.md) lists the measurements and how to reproduce them.
- [Bootstrap and testing](bootstrap.md) explains how to rebuild and verify
  the native compiler, including the independent Jihoo starting point.

## Programs to read

| Source | What to look for |
| --- | --- |
| [hello.jp](../examples/hello.jp) | Command-line arguments and byte strings |
| [tree.jp](../examples/tree.jp) | Recursive sum types with explicit stack storage |
| [choice.jp](../examples/choice.jp) | One function evaluated at two stages |
| [fibonacci.jp](../examples/fibonacci.jp) | Recursion in a constant initializer |
| [option.jp](../examples/option.jp) | Typed pipelines and compile-time callbacks |
| [univalence.jp](../examples/univalence.jp) | Transport between two different runtime representations |
| [tactics.jp](../examples/tactics.jp) | Proving that a traffic light returns to its starting color after three ticks |
| [circle.jp](../examples/circle.jp) | A double cover that exchanges two values on each turn |
| [winding.jp](../examples/winding.jp) | Signed counts for four loops in the circle |
| [torus.jp](../examples/torus.jp) | Two winding numbers from a path of groups |
| [eight.jp](../examples/eight.jp) | Reducing words with a cancellation table computed from paths |
| [grove.jp](../examples/grove.jp) | Trees and forests with a size index |
| [sheets.jp](../examples/sheets.jp) | Transport in an indexed double cover |
| [orientation.jp](../examples/orientation.jp) | Changing the sign of a winding number along a loop of groups |
| [f2.jp](../examples/f2.jp) | Addition and multiplication in a checked field |
| [yoneda.jp](../examples/yoneda.jp) | Reconstructing the states of two lamps for every wiring |
| [monad.jp](../examples/monad.jp) | Combining lamp commands in order with the Writer monad |
| [rose.jp](../examples/rose.jp) | Folding a list of child trees at each node |
| [context.jp](../examples/context.jp) | Interpreting a function whose result type depends on its input |
| [compiler/main.jp](../compiler/main.jp) | A complete self-hosted program |
