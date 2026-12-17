# jihoop standard library

Use `@std/` to include a file from this directory. The runtime helpers
live in [io.jhp](io.jhp), [arena.jhp](arena.jhp) and the target-specific
`platform` files. [Option](option.jhp) and [Result](result.jhp) are
standalone modules.

The [mathematics library](math/) groups definitions and proofs by
[foundations](math/foundations/), [data](math/data/), [algebra](math/algebra/),
[topology](math/topology/) and [category theory](math/category/).
See [the module guide](../docs/math.md) or run `jihoop doc math`.

The remaining top-level `.jhp` files preserve earlier include paths.
Edit the implementations in `math/`. Use relative paths between modules
so the library also works when loaded from a dependency checkout.
