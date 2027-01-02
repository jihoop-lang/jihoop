# jihoop documentation

Start with `jihoop learn` for six short exercises in your terminal.
In your browser, try [your first program and proof](start.md) with a traffic light.

Use `jihoop doc` for the contents, `jihoop doc start` for the first lesson,
or `jihoop search TEXT` to [find a page](compiler.md#terminal-documentation).
Examples use the installed libraries `@std` and `@libjihoop`. Commands beginning
with `./bootstrap/stage1` or `out/jihoop` assume a source checkout.

## First steps

- [Your first program and proof](start.md) checks a traffic light from every starting color.
- [Memory and proof requirements](safety.md) shows how to manage storage and require proofs for an entire module or file.
- [Language guide](language.md) covers numeric types, fixed arrays, unions,
  function pointers, SIMD, patterns and compile-time execution.
- [Modules and visibility](modules.md) explains grouped imports, namespaces,
  local opens, signatures, parameterized modules and private fields.
- [Project declarations](project.md) defines a package in `project.jhp` with `std.package`.
- [Projects and packages](packages.md) explains local and Git dependencies, `@std`, the lock file and offline builds.
- [Scripts](script.md) shows how to run a file, read input and pass arguments to a program.
- [Builds and CI](tasks.md) explains how to define recurring tasks in Jihoop.
- [Testing Jihoop programs](testing.md) shows how to write, inspect and select native tests.
- [Install and stage programs](tools.md) builds commands from source and installs their runtime files.

## Common commands

These commands use the compiler from this checkout. In `jihoop repl`, use `:save`
to write a new file. Use `:load` in a fresh session in the same directory.
In the test example, replace `math` with a group from your project.

| Task | Command |
| --- | --- |
| [Preview formatting changes](compiler.md#format-source) | `jihoop fmt --diff main.jhp` |
| [Save and reload declarations](compiler.md#interactive-prompt) | `:save squares.jhp`, `:load squares.jhp` |
| [Start the language server from an editor](compiler.md#language-server) | `jihoop lsp --stdio` |
| [Read diagnostics as JSON Lines](compiler.md#read-check-diagnostics-in-ci) | `jihoop check --diagnostics-json main.jhp` |
| [Save the math group's results in a new file](testing.md#save-test-results) | `jihoop test --offline --report-json results.json math` |
| [List the first of two test shards](testing.md#split-tests-across-ci-jobs) | `jihoop test --list --shard 1/2` |
| [Combine shard reports](testing.md#combine-shard-reports) | `jihoop test --merge-reports part-1.json part-2.json` |
| [Rerun failures from that report](testing.md#rerun-failed-tests) | `jihoop test --offline --failed-from results.json` |
| [Show direct and transitive dependencies](packages.md#inspect-the-dependency-graph-offline) | `jihoop deps --tree` |
| [Check the local dependency cache](packages.md#inspect-the-cache-offline) | `jihoop deps --cache` |
| [Fetch dependencies without changing the lock file](packages.md#check-a-lock-in-ci) | `jihoop fetch --locked` |
| [Build with debug information on Linux](compiler.md#debug-a-linux-executable) | `jihoop build -g main.jhp -o demo` |
| [Build a WASI module with debug information](compiler.md#debug-a-wasi-module) | `jihoop build -g --target wasm32-wasi main.jhp -o demo.wasm` |

## jihoop kernel

- [From a callback to a reusable proof](verified-workflows.md) follows a slice through a checked scan, binary search and independent replay.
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
- [Functor laws](functors.md) checks identity and composition, then reuses one proof for optional values, lists and nested data.
- [Mutual and indexed families](families.md) covers simultaneous induction and length-indexed vectors.
- [W-types and branching trees](w-types.md) builds one induction hypothesis per branch and proves a fold unique.
- [Nested recursion](nested.md) covers folds over trees with children in user-defined containers.
- [Inductive-inductive types](inductive.md) defines contexts and terms that depend on them together.

The [libmath guide](https://jihoop-lang.github.io/libmath/docs/) lives with its project.

## Compiler and tools

- [Library reference](api.md) lists module imports, declarations and their source locations.
- [Regular expressions](regex.md) covers Unicode search, capture templates, streaming and tokenization.
- [Lookaround](regex-lookaround.md) checks what comes before or after a result.
- [Static patterns](regex-static.md) checks literals and record fields at build time.
- [Typed captures](regex-extract.md) converts named matches to records.
- [Canonical matching](regex-nfc.md) preserves original byte positions when Unicode spellings differ.
- [Compare regex languages](regex-analysis.md) explains shortest counterexamples and replayable certificates.
- [Compiler and command line](compiler.md) describes the driver, the
  intermediate instructions and the tinyasm backend.
- [Compiling C](c.md) covers header imports, calls in both directions and static libraries.
- [Targets and cross-compilation](targets.md) covers Linux, Jihoox, macOS, Windows, x86-64 UEFI, WASI and cross-host tests.
- [Optimization](optimization.md) describes the shared passes, target-specific
  code generation and code size measurements.
- [Benchmarks](benchmarks.md) cover compiler checks, verification costs and execution times against GCC.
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
| [packages](../examples/packages/project.jhp) | An application using a local library and `@std` |
| [tree.jhp](../examples/tree.jhp) | Recursive sum types with explicit stack storage |
| [choice.jhp](../examples/choice.jhp) | One function evaluated at two stages |
| [fibonacci.jhp](../examples/fibonacci.jhp) | Recursion in a constant initializer |
| [option.jhp](../examples/option.jhp) | Typed pipelines and compile-time callbacks |
| [result.jhp](../examples/result.jhp) | Chaining fallible functions with different result types |
| [univalence.jhp](../examples/univalence.jhp) | Transport between two different runtime representations |
| [tactics.jhp](../examples/tactics.jhp) | Proving that a traffic light returns to its starting color after three ticks |
| [compiler/main.jhp](../compiler/main.jhp) | A complete self-hosted program |
