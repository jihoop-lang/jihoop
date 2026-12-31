# Cubical programs and proofs

Try proving that flipping a switch twice brings it back to its starting
position. Save this as `switch.jhp` and run `jihoop check switch.jhp`.

```jihoop check
def flip(b) = !b

theorem twice(b) -> flip(flip(b)) == b by decide
theorem off: flip(true) == false by refl
```

`decide` checks both starting positions. For `off`, the checker can compute
both sides directly, so `refl` works. Change `flip(flip(b))` to `flip(b)`.
Which input breaks `twice`? Restore both flips and replace `decide` with `?` to see
the goal and a suggested next step. The proof stays unfinished until
you replace `?` with a [tactic](tactics.md) that works.

For endpoints of the same type, a theorem's `left == right` means
`Path(left, right)`.
The checker infers the common type of both sides. For `twice` the full
statement is `Path(Bool, flip(flip(b)), b)`. Use `Path(A, left, right)`
when both sides need a type, and `PathP` for a path whose type varies.

## Prove a condition directly

Adding one to an integer makes it larger. Read the conclusion of `grows`
as a formula, `x < x + 1`. Here `MathInt` means an integer with no size
limit. The tactic `omega` checks integer conditions like these.

```jihoop check
def isOn(b: Bool) = b == true
theorem reads(b: Bool) -> isOn(b) == b by decide
theorem either(b: Bool) -> b || !b by decide
theorem grows(x: MathInt) -> x < x + 1 by omega
theorem bounded(x: MathInt, h: 0 <= x < 10) -> 1 <= x + 1 <= 10 by omega
theorem step(x: MathInt, y: MathInt, h: x < y) -> x + 1 <= y by omega
theorem copy(A: Type, x: A, y: A, h: x == y) -> x == y by assumption
```

In `bounded`, the assumption `0 <= x < 10` means `0 <= x && x < 10`.
You can use bounds this way in the conclusion too.

The theorem `step` assumes `x < y`, calls the assumption `h` and proves
`x + 1 <= y`. Change `<=` to `<`. Can you see why the proof fails? Try
`x = 3` and `y = 4`. The two sides are equal.

- In the assumptions and conclusion of a `theorem`, an outer `x == y`
  means `Path(x, y)`. In `copy` the assumption `h` is the entire proof.
- Any other Boolean condition `p` means `Path(Bool, p, true)`. So `b: Bool`
  takes a Boolean value and `h: b` takes a proof that the value is true.
  The same rules apply on each side of `->`.
- Inside a value, `==` computes a Boolean. This includes arguments of an
  explicit `Path`. The rules for `def` and `opaque` are unchanged.
  Group a test as in `(x < x + 1) == true` to use it as an endpoint.
  The checker rejects the ambiguous chain `x < x + 1 == true`.

## A path that computes

jihoop checks terms in a small, experimental
dependent type theory. A path between types can carry a computation.
Transport along the path built from boolean negation sends `true` to
`false`, even though both ends of the path are `Bool`. See
[Higher inductive types](hit.md) to use that computation on a circle
and [indexed families](families.md) for motives that depend on an index.

Save the following as `flip.jhp` and run `jihoop check flip.jhp`. A successful
check exits with status 0. No `main` is needed for a file containing
cubical declarations.

```jihoop check
def neg(x: Bool) -> Bool { !x }

theorem twice(x: Bool) -> Path(Bool, neg(neg(x)), x) {
    if x { refl } else { refl }
}

def flip : Equiv(Bool, Bool) { (neg, ((neg, twice), (neg, twice))) }
def line : Path(Type, Bool, Bool) { path i => Glue(i, Bool, Bool, flip) }
def toggle(x: Bool) -> Bool { transport(line, x) }

theorem computes : Path(Bool, toggle(true), false) { refl }
theorem returns(x: Bool) -> Path(Bool, toggle(toggle(x)), x) by { cases x; refl }
```

Try changing `false` in `computes` to `true`. Both endpoints are computed
before checking `refl`, so the compiler reports `false != true`.
Replacing `neg` with a constant also fails, this time in the proof of
`twice`. The compiler checks every logical declaration, even an unused one.

`returns` checks the result of toggling twice. For a proof about the paths
themselves, see [univalence in libmath](https://jihoop-lang.github.io/libmath/docs/univalence/).

## From an equivalence to an executable

For an equivalence $e : A \simeq B$, univalence supplies a path of types.
Transport computes the forward map, written $e_1$ here.

$$
\operatorname{ua}(e):A=_{\mathcal U} B,\qquad
\operatorname{transport}(\operatorname{ua}(e),x)=e_1(x).
$$

An equivalence between `A` and `B` gives a function `f` from `A` to `B`,
a left inverse with a proof of `g(f(x)) = x`, and a right inverse with
a proof of `f(h(y)) = y`. The two inverses can differ. The example
above uses the same function for both. The compiler
checks the proofs for variables of the specified types. It never infers
an equivalence just because two types have the same number of constructors.

Use `Glue` to define a function that turns an equivalence into a path.

```text
def ua.{u}[A: Type.{u}, B: Type.{u}](e: Equiv(A, B)) -> Path(Type.{u}, A, B) {
    path i => Glue(i, A, B, e)
}
```

The type at `i0` is `A`, the type at `i1` is `B`, and the intermediate
type remembers `e`. Transport across this line first maps the input
through `fst(e)` and then transports within the target. In a fixed finite
type that last transport reduces to the identity. To go in the opposite direction, use `path i => ua(e)(~i)`.

The [switch example](../examples/univalence.jhp) uses `Bool` and
`type Switch = On | Off`. A boolean occupies one byte in storage and
a switch occupies eight. The tags also run in opposite directions.
Transport converts the value using the checked map. This is why a
path of types does not license a pointer cast or a conclusion about
their sizes.

```sh
out/jihoop run examples/univalence.jhp
out/jihoop run -O3 examples/univalence.jhp -- on
out/jihoop emit-core examples/univalence.jhp
```

The first invocation prints `Off` and `false`, the second `On` and
`true`. The last shows the branches for `toSwitch` and `toBool`.
The generated program needs no interpreter for paths.

## Writing terms

| Form | Meaning |
| --- | --- |
| `Type`, `Type1`, `Type2` | Predicative universes. `Type` is `Type0` and belongs to `Type1`. Levels must match exactly. |
| `Bool`, `bool` | The boolean type, shared with ordinary functions. |
| `i64`, `Int64` | Signed 64-bit words. A sum of two such words in a proof has type `MathInt`. |
| `u8`, `u16`, `u32`, `u64` | Unsigned words, also spelled `UInt8` through `UInt64`. Each operation wraps at the given width. |
| `(x: A) -> B`, `A -> B` | A dependent function and its nondependent shorthand. Arrows associate to the right. |
| `fn x => t`, `fn (x: A) => t` | A lambda checked against an expected function type, or one with an explicit domain. |
| `Sigma(x: A, B)` | A dependent pair. Check `(x, y)` against a pair type and use `fst(p)` and `snd(p)` to project. |
| `[3]i64`, `[1, 2, 3]`, `a[2]`, `a[i]` | A [fixed array of signed words](kernel.md#array-and-slice-certificates) indexed by a literal or `i: Fin(3)`. |
| `x == y`, `Path(x, y)` | Use the equation in theorem assumptions and conclusions. Use `Path(x, y)` in other declarations too. |
| `Path(A, x, y)` | A path in a single type. `refl` checks definitionally equal endpoints. `refl(x)` infers a constant path. |
| `PathP(p, x, y)` | A dependent path over a path of types `p`. The endpoints live in `p(i0)` and `p(i1)`. |
| `path i => t`, `p(i)` | Abstract a dimension or apply a path to a dimension. The checker evaluates both ends of an abstraction. |
| `Equiv(A, B)` | A dependent pair of a map and the two inverse witnesses described above. |
| `transport(p, x)` | Move `x` from the first end of a path of types to the second. |
| [`by { ... }`](tactics.md) | Build a term with proof tactics wherever the checker knows the expected type. |

In `def flip(on) = !on`, the `!` tells Jihoop that the input and result
are both booleans. The call to `flip` in `theorem twice(on)` gives `on`
the same type. The [switch example](../examples/learn/switch.jhp) uses
`flip` in both a proof and a program. So can a closed finite value like
`def start = true`. A finite function also works as a typed callback.

For an ordinary `def` or `theorem` you can omit an input type when its
use makes it clear. Boolean operators, an `if` condition, a finite
`match`, a comparison with a constructor or a direct call can supply the
type. In the [array reversal](../examples/learn/reverse.jhp), `flip(a)`
determines that `a` has type `[3]i64`. Only the statement of a theorem
contributes information about its inputs. Choosing a tactic cannot
change what you are proving.

Give an explicit type for an identity like `def keep(x: bool) = x`,
for arithmetic that could use different widths and for dependent,
polymorphic or opaque declarations. When an expression needs a result type,
supply one, as in `def id: Bool -> Bool = fn b => b`. A `theorem` or `opaque`
always needs an explicit statement. Definitions can appear in any order.
Cycles are rejected. With a result type, a body can also be a
[tactic block](tactics.md) or a single expression in braces optionally
preceded by immutable `let` bindings. Annotations
on local bindings are optional. Boolean `if` and exhaustive `match`
support finite elimination. For a variable, the checker can infer the
result family before you introduce other arguments that depend on it.

For a computed value, give `match` a `return` clause. The fresh `b`
ranges over `Bool`. The branches below must inhabit `F(true)` and
`F(false)`, and the whole expression has type `F(!x)`.

```jihoop check
theorem select(F: Bool -> Type, f: F(false), t: F(true), x: Bool)
    -> F(!x) {
    match !x return { Bool(b) => F(b) } { true => t, false => f }
}
```

Use the same syntax with `cases` in a tactic block. For a finite sum
such as `type Switch = Off | On`, write `return { Switch(s) => F(s) }`.
Only the binder `s` in the family is specialized. Outer variables
and their types stay fixed in both branches.

A [`hit` declaration](hit.md) supports
induction over [branching functions](w-types.md) and [nested fields](nested.md), and simultaneous induction
over [inductive-inductive families](inductive.md).

Path eta identifies `path i => p(i)` with `p` when `i` is fresh for
`p`. The rule applies inside higher paths, so `path i => path j =>
s(i, j)` agrees with `s` by reflexivity. The order of the axes matters.

For each bracketed parameter, the checker looks for an argument whose
type exposes it. It tries values with an independently known type in
order. This lets a later value supply the type needed to check an
earlier lambda, pair or `refl`. For example, in `run(fn x => x, Type)`,
`Type` determines both `A = Type1` and `u = 2`.

```jihoop check
def run.{u}[A: Type.{u}](f: A -> A, x: A) -> A { f(x) }

theorem later : Path(Type1, run(fn x => x, Type), Type) { refl }
```

For a function `A -> B`, the checker can also infer `B` from a lambda
body once it knows `A`. Here `true` fixes `A = Bool`, so the checker
can bind `b` and infer `B = UInt8` from the two branches. The second
call infers a different result universe.

```jihoop check
def runWith.{u,v}[A: Type.{u}, B: Type.{v}](f: A -> B, x: A) -> B { f(x) }

theorem byte : Path(UInt8, runWith(fn b => if b { 1u8 } else { 0u8 }, true), 1u8) { refl }
theorem larger : Path(Type1, runWith(fn _ => Type, false), Type) { refl }
```

This works in module arguments too. The checker can use earlier
inferred parameters and explicit type arguments. The lambda's input type must
already be available, and an inferred `B` must be independent of its
local variable. If the body needs a goal, supply one with brackets,
as in `runWith[Bool, Path(Bool, true, true)](fn _ => refl, false)`.

A plain numeral can use a type determined by another argument. If it
has to supply the type itself, the usual literal defaults apply. In
`def second[A: Type, B: Type](x: A, y: B) -> B { y }`, the call
`second(true, false)` determines `A` from the first argument and `B` from
the second. Supply both in the same argument list. The checker also
matches indexed families and the endpoints of paths. For
a parameter `[T: Type]`, the checker can infer `T = F(b)` from `x: F(b)`
when `F: Bool -> Type`. For `d: Sigma(A: Type, A)` it can infer `fst(d)`
from `snd(d)`. The inferred type must belong to the requested universe,
and the complete instantiated argument type must match. Use explicit
arguments, as in `ua[Bool, Bool](flip)`, when inference cannot recover
them. Once the levels and bracketed parameters are fixed, calls are
curried, so `f(a, b)` and `f(a)(b)` agree.

A value can also appear inside a comparison, a projection, a function
application or a path. Here the checker finds `n` in the bound on `i`
and `a` in the conclusion. The local index `i` stays inside the proof.

```jihoop check
def Nonnegative(n: Int64, a: Int64 -> Int64) -> Type {
    (i: Int64) -> Path(Bool, 0 <= i && i < n, true) -> Path(Bool, a(i) >= 0, true)
}

def lookup[n: Int64, a: Int64 -> Int64](h: Nonnegative(n, a)) -> Int64 -> Int64 { a }

theorem inferred(n: Int64, a: Int64 -> Int64, h: Nonnegative(n, a), j: Int64)
    -> Path(Int64, lookup(h)(j), a(j)) { refl }
```

The same matching works from the goal of `apply`. A signed literal
must fit in `Int64`, including when it comes from a normalized `MathInt`.
For example, `i < 9` can supply `n` for `i < n`. The checker does not
solve `n * n = 9` or choose a value depending on the local `i`. The
entire argument must still check with the inferred values.

```jihoop check
def sym[A: Type, x: A, y: A](p: Path(A, x, y)) -> Path(A, y, x) { path i => p(~i) }

theorem reverseTwice[A: Type, x: A, y: A](p: Path(A, x, y))
    -> Path(Path(A, x, y), sym(sym(p)), p) {
    refl
}

opaque pointwise(A: Type, B: Type, f: A -> B, g: A -> B,
    h: (x: A) -> Path(B, f(x), g(x))) -> Path(A -> B, f, g) {
    path i => fn x => h(x)(i)
}

theorem rightEnd(A: Type, B: Type, f: A -> B, g: A -> B,
    h: (x: A) -> Path(B, f(x), g(x))) -> Path(A -> B, pointwise(A, B, f, g, h, i1), g) {
    refl
}
```

Use `opaque` for lemmas whose statements suffice in later proofs. The
checker verifies the body, then keeps the name and its type for future
uses. This saves the cost of expanding a large proof at every call.
Here the endpoint `i1` computes to `g` because `g` appears in the type
of `pointwise`. At a variable dimension the body stays hidden. To let
later computations use the body, declare the lemma with `theorem`.

## Universe parameters

Write `.{u}` after the name of a `def`, `theorem` or `opaque` declaration
to check it once at an arbitrary universe level. Levels are natural
numbers. `Type.{0}` is `Type`, and `Type.{u}` belongs to `Type.{u+1}`.
There is no implicit lifting between universes.

```jihoop check
def keep.{u}[A: Type.{u}](x: A) -> A { x }

def maps.{u, v}(A: Type.{u}, B: Type.{v}) -> Type.{max(u, v)} { A -> B }

theorem keepType : Path(Type, keep(Bool), keep.{1}[Type](Bool)) { refl }
theorem mixedMaps : Path(Type1, maps(Bool, Type), Bool -> Type) { refl }
```

Use a number, a parameter or `max` of two or more levels, optionally
followed by a numeric offset. For instance, `Type.{max(u, v)+1}` and
`Type.{max(v+1, u+1)}` agree by computation. The types on both sides of
`Glue` must be in the same universe. The domain and codomain of a
function can have different levels.

An explicit list such as `maps.{0, 1}` supplies all levels in order.
When omitted, the checker collects constraints from type arguments
throughout the call, including any in brackets. For example, if
`PointedMap.{u, v}` takes `X: Type.{u}, x: X, Y: Type.{v}, y: Y`, then
`PointedMap(Bool, true, Type, Bool)` infers `u = 0` and `v = 1`.
Modules and higher inductive constructors use the same rule.

Value arguments also contribute levels exposed in their types. For example,
given `P: Bool -> Type.{v}`, the call `at(P)` gets `u = v` from its codomain.
This works with and without explicit bracket arguments. The checker looks
on both sides of function and pair types, in the family of a path and in the
level arguments of an inductive type. For another example, see the hom-types
of [a category](https://jihoop-lang.github.io/libmath/docs/yoneda/#arrows-and-restriction).
Expressions such as `fn x => x` and `refl` need an expected type. They can
wait until other arguments determine the level.

```jihoop check
def at.{u}(P: Bool -> Type.{u}) -> Type.{u} { P(true) }

theorem use.{v}(P: Bool -> Type.{v}) -> Path(Type.{v}, at(P), P(true)) { refl }
```

When brackets are omitted, the checker can also recover hidden arguments
from the types of values. For `keep(Bool)` this recovers `A = Type` and
`u = 1`. The `apply` tactic compares the conclusion of a lemma with the goal.

Here `A = Bool` fixes `u = 0`. The codomain `Type1` then requires
`max(0, v) = 1`, so the second level is `1`.

```jihoop check
def family.{u, v}[A: Type.{u}](f: A -> Type.{max(u, v)}) -> A -> Type.{max(u, v)} { f }

theorem inferred(f: Bool -> Type1) -> Path(Bool -> Type1, family(f), family.{0, 1}(f)) { refl }
```

The checker finds upper bounds from maxima and constant offsets. It
chooses the greatest level consistent with all bounds for each parameter.
For example, `max(u, v) = 1` alone gives both parameters the value 1.
An unconstrained level defaults to zero. The complete instantiated types
must still agree, so an equation like `u+1 = 0` fails. Supply levels
explicitly to select another solution.

A bare name used as
a value and calls from runtime code also use level zero by default.
Specialize a name explicitly to pass a higher-level instance as a value
or to apply it in stages, as in `maps.{1, 0}(Type)(Bool)`.
Levels are separate from term arguments and are erased at runtime.
[Higher inductive types](hit.md#universe-levels) can also bind levels and declare their result universe.

## Dimensions and composition

Dimension expressions use `i0`, `i1`, bound dimensions, reversal `~i`,
meet `i & j`, and join `i | j`. They form a free De Morgan algebra.
For example, `~(~i)` reduces to `i`, but `i | ~i` need not be `i1`.
Dimensions cannot be inspected by an ordinary `if`.

- `comp(i => T, base, { r = i0 => u, r = i1 => v })` composes from
  `T[i0/i]` to `T[i1/i]`. The dimension `i` scopes over the family
  and sides. The checker restricts the context to each face, checks
  each side against the base at `i0`, and compares sides on every overlap.
- `hcomp(T, base, i => { ... })` uses a fixed type. On a specified face
  the result reduces to the corresponding side at `i1`. At a
  [higher inductive type](hit.md#computation-and-scope) with parameters,
  `hcomp` builds a homogeneous box directly. A general `comp` can retain
  transports of the base and sides, even at a constant family.
- `fill(i => T, base, { ... })` gives the entire dependent path from
  the base to the composition. For a fixed type use
  `hfill(T, base, i => { ... })`. Applying the filler to a dimension
  `r` composes up to `r` using `i & r` and the extra side `r = i0 => base`.
- `transp(p, r, x)` is transport with a constant side on `r = i1`.
  The type family must be constant there. The case `r = i0` is
  `transport(p, x)`.
- `Glue(i, A, B, e)` specializes gluing to the two ends of a dimension
  with equivalence `e` at zero and the identity at one.
  `glue(i, A, B, e, x, y)` requires `fst(e)(x)` and `y` to agree
  on the zero face. `unglue(i, A, B, e, t)` projects to `B`.
  See the [libmath examples](https://jihoop-lang.github.io/libmath/docs/univalence/) for the inverse laws.

### Face formulas and filling

A face equation names an outer dimension at one endpoint. Combine equations
with `&` for intersection and `|` for union. Intersection binds more tightly.
Use parentheses to group formulas. The checker specializes the type of every
local on each component of a union, including when replaying a tactic proof.
An empty intersection contributes no component. A contradictory side is an
error. If an enclosing face already fixes a dimension to the opposite end,
the nested side disappears. The two ends `i = i0 | i = i1` leave the interior open.

A side on `i = i1` covers `i = i1 & j = i0`. The checker still checks both
sides on their overlap, including the interior of the lines. It keeps only
the covering side in the normal form. This also applies to `Glue` systems
and to faces that become redundant after substitution.

In this square of paths, the two opposite corners follow `p` at every
position along `k`. The other two corners use the filler of the empty box.

```jihoop check
def corner[A: Type, x: A, y: A](p: Path(A, x, y)) -> Path(A, x, y) {
    let square = path i => path j => hfill(A, x, k => {
        (i = i0 & j = i1) | (i = i1 & j = i0) => p(k)
    })
    square(i0, i1)
}

theorem prescribed[A: Type, x: A, y: A](p: Path(A, x, y))
    -> Path(Path(A, x, y), corner(p), p) { refl }
```

Add the side `i = i0 => x` on its own line. The compiler reports the
overlap at `i = i0 & j = i1` because the path `p` can vary with `k`.
See [the filling example](../examples/filling.jhp) for a path from
`x` to `transport(p, x)` in a varying type.

### Inspect a face system

Run `out/jihoop check --faces examples/filling.jhp` or hover over
`hfill` in an editor connected to `jihoop lsp`. In `corner`, the checker
splits the union into two restrictions at the same source location.

```text
  k from i0 to i1, base x
  [1] i = i1 & j = i0 => p(k) at 11:9
  [2] i = i0 & j = i1 => p(k) at 11:9
  columns i, rows j
        i0   *  i1
  i1 |   2   .   .
   * |   .   .   .
  i0 |   .   .   1
  * free, . open, + overlap
```

Read across a row to vary `i`. An axis marked `*` remains free. A dot
leaves the value to the filler. A number selects a prescribed side,
and `+` marks an overlap. Try the extra side above. A `!` marks the
conflicting cells before the usual error message.

`--faces` writes to standard error for the entry module. It covers
`comp`, `hcomp`, `fill`, `hfill` and explicit systems in `Glue`, `glue`
and `unglue`. Try `examples/gluing.jhp` to see each local value and
its common image. Three active dimensions give three slices. For more
dimensions the checker lists the formulas. It displays up to 24 sides
per system and checks all of them. Inspection reuses the checked terms
without spending additional normalization work.

### Gluing along several faces

Use `Glue(B, { ... })` to give each face its own type `T` and equivalence
`e: Equiv(T, B)`. The face types must belong to the same universe as `B`.
On a selected face the glued type reduces to `T`. With no remaining
faces it reduces to `B`. Overlaps must agree on both the type and the
equivalence, including its witnesses.

```jihoop check
def bridge(A: Type, B: Type, C: Type, e: Equiv(A, B), f: Equiv(C, B))
    -> Path(Type, A, C) {
    path i => Glue(B, { i = i0 => (A, e), i = i1 => (C, f) })
}

theorem through(A: Type, B: Type, C: Type, e: Equiv(A, B), p: Path(Type, B, C), x: A)
    -> Path(C, transport(path i => Glue(p(i), { i = i0 => (A, e) }), x),
        transport(p, fst(e)(x))) { refl }
```

Write `glue(B, { i = i0 => (T, e, x) }, y)` to give a local value
`x: T` with common image `y: B`. The checker compares `fst(e)(x)` with
`y` on that face and compares local values on overlaps. Project with
`unglue(B, { i = i0 => (T, e) }, t)`, or just `unglue(t)` while the type
of `t` is visibly an open Glue. Projecting a glued value recovers `y`.
Reassembling a value from its restrictions and projection recovers the
original value.

Composition projects into the base, then lifts along the equivalence at
the target. It respects the prescribed sides and the faces that span the
whole composition. A partially specified target waits for substitution.
Transport at an abstract base can leave symbolic constant transports.
In [the palette example](../examples/gluing.jhp), all three types are
finite. Run `jihoop run -O3 examples/gluing.jhp` to translate `Red` into
`Rouge` by following the first map and the second right inverse.

In [Choose a Glue inverse](https://jihoop-lang.github.io/jihoop/?example=glue_transport#playground),
replace the right inverse by the left one. Both inverse laws hold, but
the two functions need not be definitionally equal. The proof of
`backward` fails. The [source](../examples/glue_transport.jhp) also
shows why `via` retains two transports along `refl(B)` for an abstract
base. One comes from composing the projected value in `B` and the other
from lifting it along the reversed Glue line.

Run `out/jihoop test cube-glue-transport` to replay the unexpanded
compositions with `jproof`. The checker compares the inside of a square
where a prescribed side meets a spanning face. Reassembling the wrong
local preimage fails even when its forward image agrees.

### Boxes of types

A composition in `Type` or a higher universe records the paths of types
on its faces. An empty box reduces to its base. A selected face reduces
to its endpoint. A loop can still act nontrivially even when both ends
are the same type.

For `p: Path(Type, A, B)` the following line starts at `A` and ends at
`B`. At the starting end the only face disappears.

```jihoop check
def rising[A: Type, B: Type](p: Path(Type, A, B)) -> Path(Type, A, B) {
    path i => hcomp(Type, A, j => { i = i1 => p(j) })
}

theorem rise[A: Type, B: Type](p: Path(Type, A, B), x: A)
    -> Path(B, transport(rising(p), x), transport(p, transport(refl(A), x))) { refl }
```

In general the computation goes down the starting face in reverse, across
the base, then up the target face. A missing face needs no traversal.
For an arbitrary `A`, transport along `refl(A)` can still be symbolic.
The [kernel examples](../tests/kernel.jhp) cover additional prescribed
sides and faces that span the entire composition. A partially specified
target stays open until dimension substitution selects or removes its
remaining faces.

## Scope and trust

- This is an experimental checker. Its implementation, metatheory,
  normalization and code generation have no machine-checked correctness
  proof. Checking the library establishes what this checker accepts under
  its rules. A proof about a logical function does not certify machine code.
- Logical terms can use [models of checked functions](kernel.md#use-a-proof-in-a-program).
  Unchecked runtime functions, runtime constants, pointers, raw memory,
  layout queries, system calls, general recursion and `comptime` remain unavailable.
- Runtime code can call a concrete `def` on booleans,
  [finite records and sums](kernel.md#use-finite-records-and-variants), `Int64`, unsigned
  words, fixed arrays of 1 to 32 signed words and
  [tuples](kernel.md#tuples-in-proofs) of these types.
  A `Sigma` result with a path as its second component returns just the
  value. The same applies to a function returning a path in the second
  component. A `Fin` argument uses a literal bound or an earlier signed word
  and requires a signature of signed words or fixed signed arrays.
  Its caller must prove the bound. These entries use the
  [integer verifier](symbolic.md#limits). Each fixed array element and
  the index count toward its limit of 32 independent integers per path.
  `theorem` and `opaque` have no runtime
  entry. Wrap higher-order operations in a concrete definition first.
- The compiler can lower branches, projections, comparisons of signed
  words, unsigned operations and calls to executable pure word models.
  Each lowered call must satisfy its preconditions, including calls made
  through `int_model` or `bv_model`. Unsigned division and remainder need a known
  nonzero divisor. Mathematical integer arithmetic has no implicit
  conversion to a machine word. Write a checked `fn` for those operations.
  A verified caller must also be able to verify the lowered operations.
- Composition computes on finite data, functions, pairs, paths and
  [boxes of types](#boxes-of-types). The gluing line supports transport
  between its ends. Open projections and compositions can remain symbolic.
  Checking may reject an equality it cannot reduce, or lowering may reject
  a result it cannot compute, such as a word hidden by `opaque`.
- The kernel caps normal forms at depth 256 and defaults to four million
  work units per declaration and sixteen million for the translation
  unit. See [work limits and statistics](compiler.md#cubical-work-limits).
  For a failed conversion the checker shows the first differing branch,
  face or other subterm when the outer terms hide the difference.

For the underlying constructions, see
[Cohen, Coquand, Huber and Mörtberg, sections 4–7](https://arxiv.org/abs/1611.02108),
[bi-invertible maps in the HoTT book, section 4.3](https://hott.github.io/book/hott-a4-15-ge428abf.pdf#page=142)
and [Cubical Agda's account of transport and Glue](https://agda.readthedocs.io/en/stable/language/cubical.html).
