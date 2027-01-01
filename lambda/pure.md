# Using Jihoop math modules in Lambda

[한국어](pure.ko.md) · [Project driver](modules.md) · [Native math library](lib/math/README.md)

A named `.jhp` source can use the braced syntax for pure declarations.
Both surface languages feed the same Lambda dependency checker, cubical
kernel and native emitter. A project may mix `.jhl` and `.jhp` sources.

## Try the original field of two elements

Use a sibling checkout of [libmath at 830b61f](https://github.com/jihoop-lang/libmath/tree/830b61fcb6c80f5858cd5980074711e5a130b9af).
Run these commands from the Jihoop repository on x86-64 or AArch64 Linux.

```sh
./bootstrap/jihoop-"$(uname -m)"-linux build jhl --offline -O3
out/jhl check ../libmath/algebra/f2.jhp
out/jhl run --package libmath ../libmath ../libmath/examples/switches.jhp
printf 1 | out/jhl run --package libmath ../libmath lambda/examples/libmath.jhl
```

The check follows twelve source files through cubical foundations, sets,
decisions, groups, rings and fields. The original script prints
`false true false`. The [Lambda client](examples/libmath.jhl) uses
the original field projections to compute the sum and product with one.
Its two results for input `1` are `0 1`. With input `0` they are `1 0`.
Both clients prove cancellation by rewriting with imported theorems.

The optional [integration check](../scripts/lambda-libmath.jhp) runs
these cases offline. The survey checks each file reachable from
`mod.jhp` as an entry point with its own dependencies and returns
a nonzero status if any entry fails. One dependency can affect many
entries. Use the first diagnostic to find the blocking declaration.

```sh
out/jihoop run --offline scripts/lambda-libmath.jhp -- ../libmath
out/jihoop run --offline scripts/lambda-libmath.jhp -- ../libmath --survey
```

If you only built `jhl`, use the bundled `./bootstrap/jihoop-"$(uname -m)"-linux`
for these two script commands.

## Fold an imported list

The [induction guide](induction.md) shows how a branch receives a result
for each recursive field. The [fold example](examples/libmath-fold.jhp)
imports the library's naturals and lists. It doubles one and two with
partial application, adds the results, and prints `six`. The proof uses
the original right identity theorem.

```sh
out/jhl run --package libmath ../libmath lambda/examples/libmath-fold.jhp
```

## Indices and higher constructors

The [vector example](examples/indexed.jhp) checks a family indexed by a
natural number. The induction hypothesis for its tail carries the tail's
length. The [tree example](examples/nested.jhp) uses one motive for a
tree and another for its list of subtrees.

A higher inductive type can also have paths and squares. In the
[panel example](examples/higher.jhp), each point has a label and two
loops. A square has one loop along its bottom and top and the other
on its left and right. Try swapping the dimensions in the result of
the `tile` branch. The four corners still agree, but the checker reports
the first incorrect edge.

```sh
out/jhl run lambda/examples/higher.jhp
out/jhl check ../libmath/foundations/quotient.jhp
out/jhl check ../libmath/topology/torus.jhp
out/jhl run --package libmath ../libmath lambda/examples/libmath-circle.jhp
```

The [circle example](examples/libmath-circle.jhp) constructs a family
over the original library's circle. Both endpoint types are `Bool`.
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

```jhp
pub hit One { star: One }
pub theorem onePath(x: One) -> Path(One, star, x) { match x { star => refl } }
def flip(on) = !on
theorem twice(on) -> flip(flip(on)) == on by decide
let before = true
println(before, flip(before), flip(flip(before)))
```

Save this as `example.jhp` and run `out/jhl run example.jhp`. The result
is `true false true`. A top-level sequence of immutable bindings ending in
a single `println` of Boolean values or byte strings elaborates to a
`main` that returns bytes. The process adapter writes the result.
The checker still verifies every declaration following the script.

* Braced declarations use level zero for an unconstrained universe
  parameter. Native `.jhl` declarations require a level argument in that
  situation unless the binder declares a default such as `.{u = 0}`.
  An explicit `.{...}` works in both. Nested braced binders
  may shadow outer variables. Duplicate parameters are rejected.
* A `.jhp` file has its own scope. Use `pub` for exports and explicit
  imports for dependencies. Stdin uses ordinary Lambda syntax.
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
  common inverse for Glue by a checked box. Native `.jhl` equivalences
  retain their own introduction and projection syntax.

## Scope

The 174 files reachable from `libmath/mod.jhp` at `830b61f` each pass as an
entry point, both in the original syntax and [after conversion to
Lambda](port.md). The [full library check](port.md#convert-all-of-libmath)
covers all 1,646 pure library modules together, including specialized
modules outside this graph. The pure syntax covers a subset of Jihoop. An
unsupported declaration or failed proof stops the build with a diagnostic.
The project driver never invokes the old language frontend on these sources.
Imperative `fn` declarations, mutation, foreign interfaces and general IO
belong to the separate Jihoop toolchain.
