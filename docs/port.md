# Moving a pure Jihoop package to Lambda

[한국어](port.ko.md) · [File modules](modules.md) · [Check a .jhp project directly](pure.md) · [Collections](lib/data/README.md)

`jhl port` turns one or more pure Jihoop entry files and the modules they
import into editable `.jhl` files. You can move the resulting directory,
write new clients against it and build without the original sources.

To use libmath immediately, the [native edition](https://github.com/jihoop-lang/libmath/tree/lambda)
already includes the library, its proof clients and seven examples.
Its [guide](https://github.com/jihoop-lang/libmath/blob/lambda/LAMBDA.md)
shows how to import the modules directly.

## Convert an example

On x86-64 or AArch64 Linux, start in the Jihoop repository. These examples
use a local checkout of [libmath at 830b61f](https://github.com/jihoop-lang/libmath/tree/830b61fcb6c80f5858cd5980074711e5a130b9af)
in `../libmath`. All commands work offline.

```sh
./bootstrap/jihoop-"$(uname -m)"-linux build jhl --offline -O3
out/jhl port --package libmath ../libmath -o out/switches ../libmath/examples/switches.jhp
out/jhl run out/switches/libmath/examples/switches.jhl
```

The last command prints `false true false`. Open `out/switches/libmath/examples/switches.jhl`.
The field operations and proofs now come from `../algebra/f2.jhl`. The
last step of the cancellation proof uses the imported `xorZero` law.

The [parity example](examples/parity.jhl) is a new Lambda client of the
converted field. It counts the parity of the `1` bytes in stdin.

```sh
printf 1011 | out/jhl run --package math out/switches/libmath lambda/examples/parity.jhl
printf 1001 | out/jhl run --package math out/switches/libmath lambda/examples/parity.jhl
```

The results are `odd` and `even`. Change the expected result in the
`sample` theorem and run `out/jhl check` with the same package mapping.
The checker rejects the modified proof before building a program.

## Convert several modules together

```sh
out/jhl port -o out/math --package libmath ../libmath \
  ../libmath/mod.jhp ../libmath/examples/switches.jhp \
  lambda/examples/libmath-fold.jhp lambda/examples/libmath-circle.jhp
out/jhl check out/math/libmath/mod.jhl
out/jhl run out/math/libmath-fold.jhl
out/jhl run out/math/libmath-circle.jhl
```

Shared dependencies appear once. The last two programs print `six` and
`false true false`. The root `mod.jhp` imports the basic subjects of libmath.
Specialized entry files outside its dependency graph can be supplied
separately. Only the selected files and their imports are converted.

* Choose a new destination under an existing directory. The driver stages
  the complete tree and publishes it in one rename. It refuses to replace
  an existing file or directory.
* A mapped source under `--package NAME DIR` goes under `NAME/`. The most
  specific matching directory wins. Other inputs retain their paths
  relative to their longest common parent. Use package mappings to
  separate unrelated roots. Each import becomes a relative `.jhl` path.
* The driver prints the generated entry paths in input order, once per
  distinct entry. It does not copy manifests, licenses or unrelated files.
  Include the applicable notices and licenses if you redistribute a port.
* The compiler checks the sources, prints the resolved declarations, then
  parses and checks the generated project again with no package mappings.
  A missing import, invalid proof or unsupported construct stops the port.
  Rechecking catches ill-typed output. Run the library's own examples and
  tests as well to verify behavior.

## Convert all of libmath

Use a new output directory for the full set of 1,646 pure library modules
in the pinned libmath v0.2.2 checkout. This includes specialized areas of
topology and algebra outside the dependencies of `mod.jhp`.

```sh
jh=./bootstrap/jihoop-"$(uname -m)"-linux
"$jh" run --offline scripts/lambda-libmath.jhp -- ../libmath --port-all out/math-all
out/jhl check out/math-all/libmath/topology/deckorbit.jhl
out/jhl check out/math-all/libmath/twist/actionlinear.jhl
printf 1011 | out/jhl run --package math out/math-all/libmath lambda/examples/parity.jhl
```

`--port-all` checks 1,646 library modules and five example programs.
The full conversion takes several GiB of memory. To convert a smaller
dependency graph, use the earlier `jhl port` examples. The library count
excludes package and build files, tools, tests and examples.

To verify the libraries again, these commands link each complete graph
in a single process. The second check needs no access to the original
sources or package mappings.

```sh
"$jh" run --offline scripts/lambda-libmath.jhp -- ../libmath --check-all
"$jh" run --offline scripts/lambda-libmath.jhp -- out/math-all/libmath --check-all-native
```

### Use the converted modules to recover bits by majority vote

The [vote program](examples/vote.jhl) takes three binary words of equal
length. It chooses the bit shared by at least two copies at each position.
This example prints `1010`.

```sh
out/jhl run --package math out/math-all/libmath lambda/examples/vote.jhl -- 1011 1110 0010
```

Over F₂, the majority bit is `ab + ac + bc`. The implementation computes
`ab + (a + b)c`. The `firstTwo`, `outsideTwo` and `lastTwo` proofs use the
[ring tactic](ring.md) with `a² = a` and `x + x = 0` to verify all three
positions for one incorrect copy. If two copies are wrong at the same
position, this method cannot recover that bit.

## Convert the proofs that use the library

Append `--with-tests` to include the 321 proof files directly under
`libmath/tests/`. For example, `ring_tactic.jhl` uses the [ring tactic](ring.md)
to exchange two blocks in a sum and a product of 64 distinct terms.

```sh
"$jh" run --offline scripts/lambda-libmath.jhp -- ../libmath --port-all out/math-tests --with-tests
out/jhl check out/math-tests/libmath/tests/ring_tactic.jhl
out/jhl check out/math-tests/libmath/tests/intremainders.jhl
"$jh" run --offline scripts/lambda-libmath.jhp -- ../libmath --check-all --with-tests
"$jh" run --offline scripts/lambda-libmath.jhp -- out/math-tests/libmath --check-all-native --with-tests
```

Each bulk check reads 1,967 library and proof files. The port writes 1,972
files including the five runnable examples. It excludes 19 runtime programs
with a `fn main` entry point and the build and test harnesses. Use `--reject`
to check the expected diagnostics of the 13 invalid `*_bad.jhp` files separately.

## Reading generated code

| Pure source | Lambda output | Reason |
| --- | --- | --- |
| `theorem` | `lemma` | The checked proof remains transparent in conversion. A native `theorem` is opaque. |
| `Type3`, `Type17` | `Type(3)`, `Type(17)` | Explicit universe levels |
| `.{u}` | `.{u = 0}` | Use zero if the call leaves the level unconstrained. |
| `def flip(on)` | `def flip(on: _)` | Request inference for a parameter type. |
| `Equiv`, `Glue`, `glue`, `unglue` | `BiEquiv`, `BiGlue`, `biGlue`, `biUnglue` | Preserve separate left and right inverse witnesses. |
| Library names `List`, `nil`, `List_` | `List_`, `nil_`, `List__` | Avoid collisions with native primitives and previously escaped names. |
| Final `println` in a pure script | `renderLine` inside `main` | Return bytes with a trailing newline. |

The printer also reserves the `jhl_` prefix for generated locals, keeps
public and private scopes, and preserves source comments where possible.
Whitespace and comment placement may change. A port accepts only named
`.jhp` inputs in the [supported pure subset](pure.md). For a mixed project
use `jhl check` or `jhl run`. Imperative `fn` declarations, mutation, FFI
and general IO need a manual redesign.

## Reproduce the integration checks

```sh
jh=./bootstrap/jihoop-"$(uname -m)"-linux
"$jh" run --offline scripts/lambda-libmath.jhp -- ../libmath --port out/ported
"$jh" run --offline scripts/lambda-libmath.jhp -- ../libmath --survey
"$jh" run --offline scripts/lambda-libmath.jhp -- ../libmath --reject
"$jh" run --offline scripts/lambda-libmath.jhp -- out/ported/libmath --survey-native
```

`--port` converts the root module, the switches and world examples and
four clients in this repository. It checks the new root and exercises
the generated programs and the native parity client. Both surveys start
at `mod` and check each reachable file as its own entry point. The native
survey requires `.jhl` throughout. For the pinned revision each survey
covers 174 entry points.

`--reject` checks the 13 deliberately incorrect `tests/*_bad.jhp` clients
independently. The diagnostic must name the client and describe the
expected failure. A missing dependency or an exhausted work limit fails
the test.
