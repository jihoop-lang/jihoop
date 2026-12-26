# jihoop documentation

[Start with a traffic light](start.md). Write a program, change a transition
and ask the compiler to check that three ticks bring you back to the start.
The examples run in your browser. You can also [install jihoop](https://jihoop-lang.github.io/jihoop/#install)
and follow along in a terminal.

Use `jihoop doc` for the contents, `jihoop doc start` for the first lesson,
or `jihoop search TEXT` to [find a page](compiler.md#terminal-documentation).
Examples use the installed libraries `@std` and `@libjihoop`. Commands beginning
with `jbuild build` or `out/jihoop` assume a source checkout.

## First steps

- [Your first program and proof](start.md) checks a traffic light from every starting color.
- [Language guide](language.md) covers numeric types, fixed arrays, unions,
  function pointers, SIMD, patterns and compile-time execution.
- [Modules and visibility](modules.md) explains grouped imports, namespaces,
  local opens, signatures, parameterized modules and private fields.
- [Projects and packages](packages.md) explains `jihoop.jihoop`, local and
  Git dependencies, `@std`, the lock file and offline builds.

## jihoop kernel

- [jihoop kernel syntax](kernel.md) introduces declarations, dependent pairs, paths and proofs inside programs.
- [Symbolic integer verification](symbolic.md) covers unsigned bit vectors, signed arithmetic, contracts, loop invariants and termination.
- [Array and cell verification](memory.md) covers sorting, binary search, ownership and separation logic.
- [Inductive memory proofs](heap.md) covers runtime-sized buffers, allocation, release and recursive heap predicates.
- [Structural proofs](structural.md) covers recursive predicates, reversal, BST updates, insertion sort and kernel replay.
- [Separation logic and standalone replay](separation.md) covers proof scripts, certificate formats and verified standard collections.
- [Proof-carrying commands](pcc.md) covers Core replay, executable checking and finite collection models.
- [Cubical programs and proofs](cubical.md) covers dependent types,
  [universe parameters](cubical.md#universe-parameters), paths,
  equivalences, computational univalence and the boundary with native code.
- [Proof tactics](tactics.md) introduces `by` blocks, subgoals, finite
  case analysis, induction and rewriting along paths.
- [Higher inductive types](hit.md) covers points, path constructors, boundaries and induction.
- [Mutual and indexed families](families.md) covers simultaneous induction and length-indexed vectors.
- [W-types and branching trees](w-types.md) builds one induction hypothesis per branch and proves a fold unique.
- [Nested recursion](nested.md) covers folds over trees with children in user-defined containers.
- [Inductive-inductive types](inductive.md) defines contexts and terms that depend on them together.

The [Jihoop Script manual](https://jihoop-lang.github.io/jihoop-script/docs/) and [libmath guide](https://jihoop-lang.github.io/libmath/docs/) live with their projects.

## Compiler and tools

- [Library reference](api.md) lists module imports, declarations and their source locations.
- [Compiler and command line](compiler.md) describes the driver, the
  intermediate instructions and the tinyasm backend.
- [Compiling C](c.md) covers header imports, calls in both directions and static libraries.
- [Targets and cross-compilation](targets.md) covers Linux, macOS, Windows, WASI and cross-host tests.
- [Optimization](optimization.md) describes the shared passes, target-specific
  code generation and code size measurements.
- [Benchmarks against GCC](benchmarks.md) includes execution times and a separate study of verification cost.
- [Bootstrap and testing](bootstrap.md) explains how to rebuild and verify
  the native compiler using the bundled Linux seeds.
- [Release notes](releases.md) summarize changes since 0.4.0.

## Programs to read

| Source | What to look for |
| --- | --- |
| [hello.jhp](../examples/hello.jhp) | Command-line arguments and byte strings |
| [c_import.jhp](../examples/c_import.jhp) | Read a hexadecimal number and keep its suffix with C's `strtol` |
| [shop.c](../examples/c/shop.c) | Pass a C record and a callback to a Jihoop function |
| [modules](../examples/modules/main.jhp) | Two functions named `bytes` with different scales |
| [reader](../examples/modules/reader.jhp) | Apply one algorithm to two modules with different cursor types |
| [callbacks](../examples/callbacks.jhp) | Choose a function for each branch of a `Result` |
| [switch](../examples/modules/switch.jhp) | Apply one module to colors and booleans |
| [kernel.jhp](../examples/kernel.jhp) | Pair a result with a proof about that result |
| [packages](../examples/packages/jihoop.jihoop) | An application using a local library and `@std` |
| [tree.jhp](../examples/tree.jhp) | Recursive sum types with explicit stack storage |
| [choice.jhp](../examples/choice.jhp) | One function evaluated at two stages |
| [fibonacci.jhp](../examples/fibonacci.jhp) | Recursion in a constant initializer |
| [option.jhp](../examples/option.jhp) | Typed pipelines and compile-time callbacks |
| [result.jhp](../examples/result.jhp) | Chaining fallible functions with different result types |
| [univalence.jhp](../examples/univalence.jhp) | Transport between two different runtime representations |
| [tactics.jhp](../examples/tactics.jhp) | Proving that a traffic light returns to its starting color after three ticks |
| [compiler/main.jhp](../compiler/main.jhp) | A complete self-hosted program |
