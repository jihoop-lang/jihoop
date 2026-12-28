# Higher inductive types

A `hit` declaration can specify points, paths and higher cells. Each path has a boundary that its elimination rule must respect.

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
into the result function before matching.

## Check an entire square

The torus has a point, two loops and a square.
The square `tile` has `lon` on both horizontal edges and `lat` on both vertical edges.
All four corners are the same point, `origin`.

Project onto the first circle. The horizontal edges trace `loop`, while
the vertical edges stay at `base`.

```jihoop check
hit Circle { base: Circle, loop: Path(Circle, base, base) }
hit Torus {
    origin: Torus
    lon: Path(Torus, origin, origin)
    lat: Path(Torus, origin, origin)
    tile: PathP(path i => Path(Torus, lon(i), lon(i)), lat, lat)
}

def first(t: Torus) -> Circle {
    match t {
        origin => base
        lon(i) => loop(i)
        lat(j) => base
        tile(i, j) => loop(i)
    }
}
```

In this declaration, `tile` has type
`PathP(path i => Path(Torus, lon(i), lon(i)), lat, lat)`. Fixing
`i` at either end gives `lat(j)`. Fixing `j` gives `lon(i)`.
Try returning `loop(j)` in the last case. The four corners still map to
`base`, but the checker rejects the mapping on an open edge.

## Parameters and induction hypotheses

Parameters are explicit leading arguments of the constructors. Patterns
bind only fields and dimensions. Each recursive field contributes one
induction hypothesis, in field order, available with `with (...)`.

```jihoop check
def IsProp(A: Type) -> Type { (x: A) -> (y: A) -> Path(A, x, y) }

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

## Universe levels

The box below can store a value of any type, including a type itself.
In `pack(Type, Bool)` the parameter `Type` lives in `Type1`, so the box
has type `Box.{1}(Type)`. The eliminator infers the same level from its input.

```jihoop check
hit Box.{u}(A: Type.{u}) : Type.{u} {
    pack(x: A): Box(A)
}

def unpack.{u}[A: Type.{u}](b: Box.{u}(A)) -> A {
    match b { pack(x) => x }
}

theorem large : Path(Type, unpack(pack(Type, Bool)), Bool) { refl }
```

A family ends in the declared universe, defaulting to `Type`. Each field
and index domain must live at or below that level for **all** values of
the level parameters. For instance `hit T : Type1 { tag(A: Type): T }`
can store small types. Changing the result to `Type` would put the
universe itself into a field at its own level and fails the check.
Use `Type.{max(u, v)}` to accommodate fields from two universes.

References in the same declaration or mutual block keep the declared
levels. Outside the block, supply levels with `Box.{1}` or let the
[universe matcher](cubical.md#universe-parameters) infer them from the
leading type arguments. Unconstrained levels default to zero. Constructors
inherit the family's levels. Pattern matching gets them from the scrutinee.
See [large families](../examples/large_families.jhp) for a truncation
with a path constructor, a map between universes and a computation on paths.

## Recursive paths and squares

A constructor can take an entire cell as an argument. For
`p: Path(X, x, y)`, induction supplies images of `x` and `y` and a
path between those images. For `s: Path(Path(X, x, y), p, q)` it
supplies a square between the images of `p` and `q`. The image at
`(i, j)` is the result of induction on `s(i, j)`.

Run `jihoop check examples/higher_fields.jhp` in a checkout. The
[canvas](../examples/higher_fields.jhp) reads an arbitrary square back
pointwise. Swap the arguments of `square(i, j)` in the method to see a
boundary error. The second example has a path between two **different**
fibers of the same family. Its induction hypothesis is a `PathP` over
the motive at each intermediate index.

Each open face of a recursive argument must reduce to an earlier direct
recursive field, possibly applied to branch arguments or dimensions. The family must keep
its original parameters and levels, and the indices obey the ordinary
[structural restrictions](families.md). A path may belong to another
member of the same mutual block. The checker still rejects negative
occurrences, such as a function from a recursive path to a Boolean.

## Computation and scope

- Each constructor returns the declared family at its original parameters,
  possibly under nested `Path` and `PathP` types. Fields may depend on
  earlier nonrecursive fields. A direct recursive field can use the
  family or a member of its [mutual block](families.md) at new indices.
  A [branching function](w-types.md) such as `Bool -> Tree` gives
  a pointwise hypothesis. [Nested recursion](nested.md) also supports fields like
  `List(Tree(A))`. See [set truncation](https://jihoop-lang.github.io/libmath/docs/quotients/#recursive-path-fields)
  for a use of path fields. The checker accepts up to 128 constructors per group.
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
  See the [path field tests](https://github.com/jihoop-lang/libmath/blob/main/tests/pathfields.jhp) for both orders
  of specialization and a cube whose faces use a composite path.
- [Composition](../compiler/cubical/hitbox.jhp) moves fields along changing
  parameters in dependency order. Faces that involve computed endpoints
  can require a correcting box. The rules follow
  [Coquand, Huber and Mörtberg, sections 3.2–3.4](https://arxiv.org/abs/1802.01170).
  Formal boxes can remain in normal forms, including empty ones.
  Closed types with only point constructors and discrete fields, such as
  `Nat`, use the constant composition rule for discrete data.
- The compiler accepts HITs only in the logical fragment. Ordinary code
  can call a checked definition over booleans, finite records or sums after
  its internal higher computations normalize. The [limits and trust
  assumptions of the cubical checker](cubical.md#scope-and-trust) apply.

For computations with these constructors, see [circles and tori in libmath](https://jihoop-lang.github.io/libmath/docs/hit/).
