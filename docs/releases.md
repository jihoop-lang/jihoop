# Release notes

## 0.6.0

- `-O3` follows branches after constant folding and removes unreachable
  instructions. Calls, strings and WASI imports used only on dead paths
  disappear from the executable. Reachable division and remainder still
  trap on zero and signed overflow.
- [AArch64](optimization.md#aarch64-code-generation) allocates registers
  for scalars, saves only the preserved registers a function uses and
  combines comparisons with branches. [WebAssembly](optimization.md#webassembly-code-generation)
  reuses i64 locals and skips stack updates in functions without a frame.
  See the [size comparison](optimization.md#code-size) for measurements.
- [Constructor inference](language.md#returning-a-value-or-an-error) uses
  a callback and result annotation to fill missing type arguments.
  For example, `None |> map(even)` can infer the input of `even`.
  Direct calls and pipelines still infer payload types first.
- Diagnostic carets account for wide characters such as Hangul and
  common combining marks. The header retains its one-based byte column.
- The [independent Jihoo bootstrap](bootstrap.md#verifying-the-linux-seeds)
  works again after renaming package variables that used a Jihoo keyword.

## 0.5.0

- [Multiple type parameters](language.md#types-and-functions-as-compile-time-arguments)
  work in functions, records and sums. Existing single-parameter code
  continues to work. `emit-core` shows all inferred type arguments.
- [Option.map](../lib/option.jhp) accepts a callback that changes the
  element type. The new [Result library](language.md#returning-a-value-or-an-error)
  includes operations for chaining successes and transforming errors.
- [Compile-time execution](language.md#compile-time-execution) supports
  reading and updating record fields. Pointer dereferences, system calls
  and pointer-containing results remain unavailable.

## 0.4.1

- A pipeline and the corresponding direct call now use the same context
  for their input. Previously an annotated result such as `Option(u8)`
  could silently specialize the first argument `Some(42)` at `u8` even
  when a direct call inferred `i64`. Rebuild programs that use this
  combination. You can spell `Option(u8).Some(42)` to request a byte.
- [Library checks](compiler.md#driver) accept `jihoop check --lib` on a
  file of ordinary functions. Executable builds still require `main`.
- Diagnostics include a source excerpt and caret. Result type mismatches
  point to the expression and compile-time division failures to the operator.
- Constructor arguments and payload patterns accept newline separators
  and trailing commas, just like ordinary calls.
