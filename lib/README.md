# jihoop standard library

Use `include "@std/libjihoop.jhp"` for the portable runtime. Its
[entry module](libjihoop.jhp) brings in [I/O](io.jhp) and the
[arena allocator](arena.jhp). Programs that only need I/O can still use
`include "@std/io.jhp"`.
[Option](option.jhp) and [Result](result.jhp) are standalone modules.

On Linux, [crt.jhp](libjihoop/crt.jhp) supplies the default `_start`,
termination and the raw system call interface for each architecture.
The compiler carries this small amount of source so even a standalone
compiler can build a program with only `main`. Applications can
[supply their own `_start`](../examples/native/start.jhp).

The [Linux wrappers](libjihoop/linux.jhp) use named numbers and layout
constants from [x86-64](libjihoop/numbers.jhp) or
[AArch64](libjihoop/numbers.aarch64.jhp).
Raw failures are negative Linux error numbers. [Wasm](platform.wasm32.jhp)
uses WASI. The compiler links reachable definitions from source. No
separate archive, external assembler or C runtime is required.

The [mathematics library](math/) groups definitions and proofs by
[foundations](math/foundations/), [data](math/data/), [cardinals](math/cardinal/),
[algebra](math/algebra/),
[algebraic geometry](math/geometry/), [derived algebraic geometry](math/derived/),
[topology](math/topology/) and [category theory](math/category/).
See [the module guide](../docs/math.md) or run `jihoop doc math`.

Use relative paths between modules so the library also works when
loaded from a dependency checkout.
