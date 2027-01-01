# Using pure `.jhp` modules in Jihoop 0.32

[한국어](pure.ko.md) · [File modules](modules.md) · [Math library](../lib/math/README.md)

New Jihoop programs use [`.jhl`](language.md). A named `.jhp` file selects
the braced syntax for pure declarations. You can mix the two kinds of
files in one project. Both use the same dependency checker, cubical
kernel and native code generator.

## Try a small script

Run the examples from the repository root with
[`out/jihoop`](../README.md) available. This first example is self-contained.

```jhp
pub hit One { star: One }
pub theorem onePath(x: One) -> Path(One, star, x) { match x { star => refl } }
def flip(on) = !on
theorem twice(on) -> flip(flip(on)) == on by decide
let before = true
println(before, flip(before), flip(flip(before)))
```

Save this as `example.jhp` and run `out/jihoop run example.jhp`. The result
is `true false true`. A top-level sequence of immutable bindings ending in
a single `println` of Boolean values or byte strings elaborates to a
`main` that returns bytes. The process adapter writes the result.
The checker still verifies every declaration following the script.

Use `out/jihoop prove example.jhp` to count the checked theorems.
To turn this script into an editable `.jhl` program, give `port` a new
output directory.

```sh
out/jihoop port -o out/flip example.jhp
out/jihoop run out/flip/example.jhl
```

## Try the original field of two elements

Put [libmath at 830b61f](https://github.com/jihoop-lang/libmath/tree/830b61fcb6c80f5858cd5980074711e5a130b9af)
in `../libmath`. Jihoop reads this local checkout directly.

```sh
out/jihoop prove ../libmath/algebra/f2.jhp
out/jihoop run --package libmath ../libmath ../libmath/examples/switches.jhp
printf 1 | out/jihoop run --package libmath ../libmath examples/libmath.jhl
```

`prove` reports `proved 72 theorems in 12 files`. The imports cover
cubical foundations, sets, decisions, groups, rings and fields. The
original script prints `false true false`. The [`.jhl` client](../examples/libmath.jhl)
uses the original field projections to compute the sum and product with
one. Its two results for input `1` are `0 1`. With input `0` they are `1 0`.
Both clients prove cancellation by rewriting with imported theorems.

## Fold an imported list

The [induction guide](induction.md) shows how a branch receives a result
for each recursive field. The [fold example](../examples/libmath-fold.jhp)
imports the library's naturals and lists. It doubles one and two with
partial application, adds the results, and prints `six`. The proof uses
the original right identity theorem.

```sh
out/jihoop run --package libmath ../libmath examples/libmath-fold.jhp
```

## Indices and higher constructors

The [vector example](../examples/indexed.jhp) checks a family indexed by a
natural number. The induction hypothesis for its tail carries the tail's
length. The [tree example](../examples/nested.jhp) uses one motive for a
tree and another for its list of subtrees.

A higher inductive type can also have paths and squares. In the
[panel example](../examples/higher.jhp), each point has a label and two
loops. A square has one loop along its bottom and top and the other
on its left and right. Try swapping the dimensions in the result of
the `tile` branch. The four corners still agree, but the checker reports
the first incorrect edge.

```sh
out/jihoop prove examples/indexed.jhp
out/jihoop prove examples/nested.jhp
out/jihoop run examples/higher.jhp
out/jihoop check ../libmath/foundations/quotient.jhp
out/jihoop check ../libmath/topology/torus.jhp
out/jihoop run --package libmath ../libmath examples/libmath-circle.jhp
```

The panel prints `same label`. The [circle example](../examples/libmath-circle.jhp)
constructs a family over the original library's circle. Both endpoint types are `Bool`.
Transport around the loop flips a bit. The example checks this action
against `coverBeta` and proves that two turns restore the input. Running
it prints `false true false`.

For an unindexed `hit`, declare points before cells. Write the field
patterns first, followed by a dimension for each path layer. A cell
method must agree on every face with the earlier methods and recursive
hypotheses. In `with (x, y, p, q)`, a recursive path field between two
recursive points contributes a dependent path between their images.
The checker accepts direct uniform recursion and such path fields.
Fields that hide a recursive occurrence behind a function are rejected.
A neutral computation may still fail native extraction with a diagnostic.

## How braced sources work

* Braced declarations use level zero for an unconstrained universe
  parameter. `.jhl` declarations require a level argument in that
  situation unless the binder declares a default such as `.{u = 0}`.
  An explicit `.{...}` works in both. Nested braced binders
  may shadow outer variables. Duplicate parameters are rejected.
* A `.jhp` file has its own scope. Use `pub` for exports and explicit
  imports for dependencies. Source read from stdin uses `.jhl` syntax.
* `def` may infer a nonrecursive result. See [parameter inference](implicit.md)
  for simple unannotated arguments. Local definitions can occur in types.
  A typed binding can give an anonymous function its expected domain.
* In a braced theorem statement `x == y` means `Path(x, y)`. A Boolean
  proposition asks for a path to `true`. A braced `theorem` is transparent
  during checking. In `.jhl`, a `theorem` remains opaque and
  `lemma` allows the same unfolding as in braced syntax. Use `opaque`
  to seal a checked body in either syntax.
* Both forms accept partial calls, multiple arguments to a local function
  and `p(i)` for a path. In a dimension position `~i`, `i & j` and `i | j`
  denote reversal, meet and join. A written composition system is checked
  at its base and on pairwise intersections.
* `transp(p, r, x)` requires a constant family on the entire face `r = i1`.
  It acts as transport at `i0` and returns `x` at `i1`.
* In `.jhp`, `Equiv(A, B)` is a dependent pair containing a map and
  independent left and right inverse witnesses. The checker derives a
  common inverse for Glue by a checked box. In `.jhl`, `BiEquiv` represents that
  pair. The built-in `Equiv` uses `equiv` with a single inverse and both
  laws. See the [conversion table](port.md#reading-generated-code).

## Scope

```sh
out/jihoop prove --package libmath ../libmath ../libmath/mod.jhp
```

At the pinned revision, the root and its imports contain 403 theorems in
174 files. [Converting the root](port.md#convert-several-modules-together)
preserves that result. The [full library check](port.md#convert-all-of-libmath)
also includes specialized areas outside this graph, for a total of
1,646 library modules.

Jihoop accepts the pure subset of `.jhp`. An unsupported declaration or a
failed proof stops the build with a diagnostic. Imperative `fn` declarations,
mutation, foreign calls and general I/O require redesign. For programs
that need file or process operations, see [native tools](tool.md).
