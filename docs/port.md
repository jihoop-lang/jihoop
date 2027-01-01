# Convert a pure `.jhp` package to `.jhl`

[한국어](port.ko.md) · [File modules](modules.md) · [Check a `.jhp` project directly](pure.md) · [Collections](../lib/data/README.md)

`out/jihoop port` turns one or more pure `.jhp` entry files and their
imports into editable `.jhl` files. You can move the resulting directory,
write new clients against it and build without the original sources.

## Convert an example

Start in the repository root with [`out/jihoop`](../README.md) available.
The [panel example](../examples/higher.jhp) uses only the files in this
checkout. Give `port` a new output directory.

```sh
out/jihoop port -o out/panel examples/higher.jhp
out/jihoop prove out/panel/higher.jhl
out/jihoop run out/panel/higher.jhl
```

The converted program prints `same label`. The proof checks all four
edges of the square in `Panel`. If you want to inspect a different
version of the generated code, use a fresh destination for the next run.

## Convert an imported field

For the remaining examples, put [libmath at 830b61f](https://github.com/jihoop-lang/libmath/tree/830b61fcb6c80f5858cd5980074711e5a130b9af)
in `../libmath`. All commands work offline. If you already have
[libmath's `.jhl` edition](https://github.com/jihoop-lang/libmath/tree/075edcfde4bb088f6ef391716b6607e5e7513fc8),
you can use its modules directly.

```sh
out/jihoop port --package libmath ../libmath -o out/switches ../libmath/examples/switches.jhp
out/jihoop run out/switches/libmath/examples/switches.jhl
```

The last command prints `false true false`. Open `out/switches/libmath/examples/switches.jhl`.
The field operations and proofs now come from `../algebra/f2.jhl`. The
last step of the cancellation proof uses the imported `xorZero` law.

The [parity example](../examples/parity.jhl) is a `.jhl` client of the
converted field. It counts the parity of the `1` bytes in stdin.

```sh
printf 1011 | out/jihoop run --package math out/switches/libmath examples/parity.jhl
printf 1001 | out/jihoop run --package math out/switches/libmath examples/parity.jhl
```

The results are `odd` and `even`. Change the expected result in the
`sample` theorem and run `out/jihoop check` with the same package mapping.
The checker rejects the modified proof before building a program.

## Convert several modules together

```sh
out/jihoop port -o out/math --package libmath ../libmath \
  ../libmath/mod.jhp ../libmath/examples/switches.jhp \
  examples/libmath-fold.jhp examples/libmath-circle.jhp
out/jihoop prove out/math/libmath/mod.jhl
out/jihoop run out/math/libmath-fold.jhl
out/jihoop run out/math/libmath-circle.jhl
```

Shared dependencies appear once. `prove` reports 403 theorems in 174
files, as in the [original sources](pure.md#scope). The programs print `six` and
`false true false`. The root `mod.jhp` imports the basic subjects of libmath.
Specialized entry files outside its dependency graph can be supplied
separately. Only the selected files and their imports are converted.

* Choose a new destination under an existing directory. Jihoop stages
  the complete tree and publishes it in one rename. It refuses to replace
  an existing file or directory.
* A mapped source under `--package NAME DIR` goes under `NAME/`. The most
  specific matching directory wins. Other inputs retain their paths
  relative to their longest common parent. Use package mappings to
  separate unrelated roots. Each import becomes a relative `.jhl` path.
* Jihoop prints the generated entry paths in input order, once per
  distinct entry. It does not copy manifests, licenses or unrelated files.
  Include the applicable notices and licenses if you redistribute a port.
* The compiler checks the sources, prints the resolved declarations, then
  parses and checks the generated project again with no package mappings.
  A missing import, invalid proof or unsupported construct stops the port.
  Rechecking catches ill-typed output. Run the library's own examples and
  tests as well to verify behavior.

## Convert all of libmath

The pinned libmath v0.2.2 tree has 1,646 pure library modules,
including specialized areas of topology and algebra outside the imports
of `mod.jhp`. This optional Bash example selects those modules and five
runnable programs. The file list matches this revision's directory
layout. Run the commands from Jihoop's repository root in the same Bash
session. Allow several GiB of memory. If your system limits command-line
length, convert the entry files you need in smaller groups.

```bash
modules=()
for src in ../libmath/*.jhp ../libmath/*/*.jhp; do
  case ${src#../libmath/} in
    build.jhp|ci.jhp|project.jhp|examples/*|scripts/*|site/*|testing/*|tests/*) continue ;;
  esac
  modules+=("$src")
done
programs=(../libmath/examples/switches.jhp examples/libmath-{grove,fold,circle,sheets}.jhp)
printf '%s library modules\n' "${#modules[@]}"
out/jihoop port -o out/math-all --package libmath ../libmath \
  "${modules[@]}" "${programs[@]}" > out/math-all.paths
out/jihoop check out/math-all/libmath/topology/deckorbit.jhl
out/jihoop check out/math-all/libmath/twist/actionlinear.jhl
printf 1011 | out/jihoop run --package math out/math-all/libmath examples/parity.jhl
```

The conversion writes 1,651 source files. The last command prints `odd`.
The list of entry paths goes to `out/math-all.paths`. Shell redirection
replaces an existing list, so choose a new name if you need to keep it.

### Use the converted modules to recover bits by majority vote

The [vote program](../examples/vote.jhl) takes three binary words of equal
length. It chooses the bit shared by at least two copies at each position.
This example prints `1010`.

```sh
out/jihoop run --package math out/math-all/libmath examples/vote.jhl -- 1011 1110 0010
```

Over F₂, the majority bit is `ab + ac + bc`. The implementation computes
`ab + (a + b)c`. The `firstTwo`, `outsideTwo` and `lastTwo` proofs use the
[ring tactic](ring.md) with `a² = a` and `x + x = 0` to verify all three
positions for one incorrect copy. If two copies are wrong at the same
position, this method cannot recover that bit.

## Convert the proofs that use the library

Keep the `modules` and `programs` arrays from the preceding example.
You can skip its first conversion if you plan to include proofs.
The following selection adds 321 proof files directly under `libmath/tests/`.
It excludes the build and test harnesses, 19 executable clients with
`fn main` and 13 deliberately invalid `*_bad.jhp` cases.

```bash
proofs=()
for src in ../libmath/tests/*.jhp; do
  case ${src##*/} in
    *_bad.jhp|main.jhp|optional.jhp|project.jhp) continue ;;
  esac
  if grep -q '^fn main(' "$src"; then continue; fi
  proofs+=("$src")
done
printf '%s proof files\n' "${#proofs[@]}"
out/jihoop port -o out/math-tests --package libmath ../libmath \
  "${modules[@]}" "${proofs[@]}" "${programs[@]}" > out/math-tests.paths
out/jihoop check out/math-tests/libmath/tests/ring_tactic.jhl
out/jihoop check out/math-tests/libmath/tests/intremainders.jhl
```

The port writes 1,972 source files, including the five programs.
`ring_tactic.jhl` uses the [ring tactic](ring.md) to exchange two blocks
in a sum and a product of 64 distinct terms. To check all 1,967 library
and proof files together, supply the complete lists after `--`. The second
check uses just the generated sources, without package mappings.

```bash
out/jihoop check --package libmath ../libmath -- "${modules[@]}" "${proofs[@]}"
converted=()
for src in "${modules[@]}" "${proofs[@]}"; do
  converted+=("out/math-tests/libmath/${src#../libmath/}")
done
out/jihoop check -- "${converted[@]/%.jhp/.jhl}"
```

Check the invalid files individually so one failing proof cannot mask
another. For instance, this command should exit with status 1 and report
`refl endpoints differ` in `algebra_bad.jhp`. A missing import or an
exhausted work limit would indicate a different problem.

```sh
out/jihoop check --package libmath ../libmath ../libmath/tests/algebra_bad.jhp
```

## Reading generated code

| Braced `.jhp` source | Generated `.jhl` | Reason |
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
use `out/jihoop check` or `out/jihoop run`. Imperative `fn` declarations, mutation, FFI
and general I/O need a manual redesign.
