# Higher inductive types

A `hit` declaration can introduce points, paths between points, squares
between paths, and cells of higher dimension. Use ordinary cubical
`match` to define functions on these constructors. The checker verifies
that their cases agree on every face.
For families with varying indices or several types that recurse into
each other, see [Mutual and indexed families](families.md).

Build from this checkout with `./dev`. The following commands check the
library and run two programs.

```sh
out/jihoop check lib/libmath/hit.jhp
out/jihoop run examples/circle.jhp
out/jihoop run examples/winding.jhp
```

The first program prints `true`, `false`, `true` as it travels around the
circle twice. The second computes signed winding numbers for four loops.

## Define a circle

Save each example separately as `demo.jhp` and run `jihoop check demo.jhp`.

```jihoop check
hit Circle {
    base: Circle
    loop: Path(Circle, base, base)
}

def reverse(x: Circle) -> Circle {
    match x { base => base, loop(i) => loop(~i) }
}

theorem reverseTwice(x: Circle) -> Path(Circle, reverse(reverse(x)), x) {
    match x { base => refl, loop(_) => refl }
}
```

Both `loop(i0)` and `loop(i1)` reduce to `base`. With a free dimension
`i`, the term `loop(i)` retains its direction. The loop case of
`reverseTwice` computes by cancelling two dimension reversals.

In a dependent match the expected result can refer to the scrutinee
variable. The checker specializes that result to each constructor and
checks the body. If later arguments depend on the variable, move them
into the result function before matching. See
[circleInd](../lib/libmath/topology/circle.jhp) for the dependent elimination principle.

## Winding numbers

A full turn in one direction contributes $1$, a turn in the other
direction contributes $-1$. Concatenation adds these contributions.

$$
\operatorname{wind}(p\cdot q)=\operatorname{wind}(p)+\operatorname{wind}(q).
$$

A type family on the circle can assign an equivalence to the loop.
The [double cover](../examples/circle.jhp) uses boolean negation.
The [integer cover](../lib/libmath/topology/winding.jhp) assigns the successor equivalence
on [signed integers](../lib/libmath/data/integer.jhp) using `ua`. Following the loop
forwards adds one, and following it backwards subtracts one.

```jihoop check
import "@libmath/data/integer.jhp" { Above, Below, Int }
import "@libmath/data/nat.jhp" { suc, zero }
import "@libmath/foundations/cubical.jhp" { concat, sym }
import "@libmath/topology/circle.jhp" { base, loop }
import "@libmath/topology/winding.jhp" { Loops, decodeEncode, loopSpace, turns, winding }

theorem one : Path(Int, transport(loopSpace, loop), Above(suc(zero))) { refl }
theorem minusOne : Path(Int, winding(sym(loop)), Below(zero)) { refl }
theorem home : Path(Int, winding(concat(loop, base, sym(loop))), Above(zero)) { refl }

theorem roundTrip(p: Loops) -> Path(Loops, turns(winding(p)), p) {
    decodeEncode(base, p)
}
```

`Above(n)` represents the nonnegative integer `n`, and `Below(n)`
represents `-(n+1)`. These are logical constructors. They have no
machine integer width. The [executable](../examples/winding.jhp) converts
the result to a finite tag before passing it to ordinary `fn` code.

The library proves `Equiv(Loops, Int)`, where `Loops` is
`Path(Circle, base, base)`. Its two maps and their laws implement
the [encode–decode argument of Licata and Shulman](https://arxiv.org/abs/1301.3443).

1. `winding` transports zero along a loop in the integer cover.
2. `turns` builds the corresponding power of the loop by induction.
   `turnsStep` shows that adding a positive loop cancels the preceding
   negative step. This lets `turns` extend to a decoder at every endpoint.
3. `decodeEncode` shrinks a path together with its endpoint.
   `encodeDecode` counts the constructed turns by induction on the integer.
4. `loopSpace` applies univalence to the resulting equivalence.
   `windingConcat` proves that concatenating arbitrary loops adds their
   winding numbers.

## Check an entire square

The torus has a point, two loops and a square.
The square `tile` has `lon` on both horizontal edges and `lat` on both vertical edges.
All four corners are the same point, `origin`.

```diagram square tile
origin --lon--> origin --lat--> origin
origin --lat--> origin --lon--> origin
```

Project onto the first circle. The horizontal edges trace `loop`, while
the vertical edges stay at `base`.

```jihoop check
import "@libmath/topology/circle.jhp" { Circle, base, loop }
import "@libmath/topology/torus.jhp" { Torus, lat, lon, origin, tile }

def first(t: Torus) -> Circle {
    match t {
        origin => base
        lon(i) => loop(i)
        lat(j) => base
        tile(i, j) => loop(i)
    }
}
```

In [the declaration](../lib/libmath/topology/torus.jhp), `tile` has type
`PathP(path i => Path(Torus, lon(i), lon(i)), lat, lat)`. Fixing
`i` at either end gives `lat(j)`. Fixing `j` gives `lon(i)`.
Try returning `loop(j)` in the last case. The four corners still map to
`base`, but the checker rejects the mapping on an open edge.
`torusEquiv` proves the equivalence with a pair of circles, and
`torusPath` turns that equivalence into a path of types.

The [2-sphere](../lib/libmath/topology/sphere.jhp) illustrates a square whose four edges
are constant. Comparing [the two fundamental groups](algebra.md#fundamental-groups-of-arbitrary-pointed-types)
gives ℤ × ℤ for the torus and the trivial group for the sphere.

## Parameters and induction hypotheses

Parameters are explicit leading arguments of the constructors. Patterns
bind only fields and dimensions. Each recursive field contributes one
induction hypothesis, in field order, available with `with (...)`.

```jihoop check
import "@libmath/foundations/proposition.jhp" { IsProp }

hit Mere(A: Type) {
    wrap(x: A): Mere(A)
    squash(x: Mere(A), y: Mere(A)): Path(Mere(A), x, y)
}

def lift[A: Type, B: Type](f: A -> B, proof: IsProp(B), t: Mere(A)) -> B {
    match t {
        wrap(x) => f(x)
        squash(x, y, i) with (u, v) => proof(u, v, i)
    }
}
```

Write `wrap(Bool, true)` to construct a point. In `squash`, the terms
`u` and `v` are the results on the two recursive arguments. At the left
endpoint the method must return `u`, and at the right endpoint it must
return `v`. The proof that `B` is a proposition supplies that path.
Returning `u` at both ends would lose the second condition.

See [propositional truncation](../lib/libmath/foundations/truncation.jhp) for the dependent
version, [suspension](../lib/libmath/foundations/suspension.jhp) for a family of meridians,
and [pushouts](../lib/libmath/foundations/pushout.jhp) for endpoints that depend on the maps
of a span. [Gluing two circles](eight.md#gluing-two-actual-circles)
uses the pushout to recover the figure eight and computes its
fundamental group.

## Computation and scope

- Declarations live in `Type`. Constructor fields are small. Each
  constructor returns the declared family at its original parameters,
  possibly under nested `Path` and `PathP` types. Fields may depend on
  earlier nonrecursive fields. A direct recursive field can use the
  family or a member of its [mutual block](families.md) at new indices.
  [Nested recursion](nested.md) also supports fields like
  `List(Tree(A))`. In a single unindexed type, a
  [recursive path field](quotients.md#recursive-path-fields) can connect
  two earlier direct inputs. The checker accepts up to 128 constructors per group.
- A boundary can use earlier constructors, recursive inputs, formal
  index coercions and homogeneous compositions of such terms. In a
  mutual block the checker orders constructors by dependency. All
  constructors require a method, including the paths. Method order is arbitrary. Bind each
  field, then one dimension per path layer. Use `_` for unused binders.
  An empty match or a recursive first method needs an expected result
  type or a `return` clause.
- [Elimination](../compiler/cubical/eliminate.jhp) computes on open cells
  and on homogeneous boxes. A recursor maps the base and sides and
  forms an `hcomp` in its fixed target. A dependent eliminator uses
  `comp` in its motive along the original filler. The checker records
  the choice when checking the match. Specializing the motive of an
  existing dependent eliminator to a constant preserves its `comp` rule.
  See the [path field tests](../tests/pathfields.jhp) for both orders
  of specialization and a cube whose faces use a composite path.
- [Composition](../compiler/cubical/hitbox.jhp) moves fields along changing
  parameters in dependency order. Faces that involve computed endpoints
  can require a correcting box. The rules follow
  [Coquand, Huber and Mörtberg, sections 3.2–3.4](https://arxiv.org/abs/1802.01170).
  Formal boxes can remain in normal forms, including empty ones.
  Closed types with only point constructors and discrete fields, such as
  `Nat`, use the constant composition rule for discrete data.
- The compiler accepts HITs only in the logical fragment. Ordinary code
  can call a checked definition over booleans or payload-free sums after
  its internal higher computations normalize. The [limits and trust
  assumptions of the cubical checker](cubical.md#scope-and-trust) apply.

## Independent check

[CheckHit.agda](../tests/CheckHit.agda) translates the circle, winding
and torus arguments into [Cubical Agda](https://agda.readthedocs.io/en/stable/language/cubical.html#higher-inductive-types).
It uses the equivalence construction in [CheckUa.agda](../tests/CheckUa.agda).
Both modules enable `--safe` and use only Agda's built-in modules.
This optional check was tested with Agda 2.8.0.

```sh
mkdir -p out/agda
cp tests/CheckUa.agda tests/CheckHit.agda out/agda/
(cd out/agda && agda --no-libraries --ignore-interfaces CheckHit.agda)
```

The translation is manual. Checking it gives independent evidence for
the mathematical argument. The jihoop checker and compiler still have
no formal correctness proof.
