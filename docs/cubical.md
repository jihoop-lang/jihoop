# Cubical programs and proofs

jihoop checks terms in a small, experimental
dependent type theory. A path between types can carry a computation.
Transport along the path built from boolean negation sends `true` to
`false`, even though both ends of the path are `Bool`. See
[Higher inductive types](hit.md) to use that computation on a circle
and [indexed families](families.md) to lift the loop to a double cover.

Save the following as `flip.jhp` and run `jihoop check flip.jhp`. A successful
check exits with status 0. No `main` is needed for a file containing
cubical declarations.

```jihoop check
import "@libmath/foundations/cubical.jhp" { concatTypes, equiv, ua }
import "@libmath/foundations/univalence.jhp" { typePathExt }

def neg(x: Bool) -> Bool { !x }

theorem twice(x: Bool) -> Path(Bool, neg(neg(x)), x) {
    if x { refl } else { refl }
}

def flip : Equiv(Bool, Bool) { equiv(neg, neg, twice, twice) }

def toggle(x: Bool) -> Bool { transport(ua(flip), x) }

theorem computes : Path(Bool, toggle(true), false) { refl }

def flippedTwice : Path(Type, Bool, Bool) { concatTypes(ua(flip), Bool, ua(flip)) }

theorem orderTwo : Path(Path(Type, Bool, Bool), flippedTwice, refl(Bool)) {
    typePathExt(flippedTwice, refl(Bool), twice)
}
```

Try changing `false` in `computes` to `true`. Both endpoints are computed
before checking `refl`, so the compiler reports `false != true`.
Replacing `neg` with a constant also fails, this time in the proof of
`twice`. The compiler checks every logical declaration, even an unused one.

The flip path differs from the constant path. Transporting `true` along
them gives different answers. The theorem `orderTwo` proves that doing
the flip twice gives the constant path, up to a path between paths.
It uses `typePathExt` to reduce that question to `twice`, the proof that
the two transports agree on every input.

## From an equivalence to an executable

For an equivalence $e : A \simeq B$, univalence supplies a path of types.
Transport computes the forward map, written $e_1$ here.

$$
\operatorname{ua}(e):A=_{\mathcal U} B,\qquad
\operatorname{transport}(\operatorname{ua}(e),x)=e_1(x).
$$

An equivalence between `A` and `B` gives a function `f` from `A` to `B`,
a left inverse with a proof of `g(f(x)) = x`, and a right inverse with
a proof of `f(h(y)) = y`. The two inverses can differ. The helper
`equiv(f, g, left, right)` uses the same function for both. The compiler
checks the proofs for variables of the specified types. It never infers
an equivalence just because two types have the same number of constructors.

The definition in [cubical.jhp](../lib/libmath/foundations/cubical.jhp)
is ordinary source.

```text
def ua.{u}[A: Type.{u}, B: Type.{u}](e: Equiv(A, B)) -> Path(Type.{u}, A, B) {
    path i => Glue(i, A, B, e)
}
```

The type at `i0` is `A`, the type at `i1` is `B`, and the intermediate
type remembers `e`. Transport across this line first maps the input
through `fst(e)` and then transports within the target. In a fixed finite
type that last transport reduces to the identity. For general types
the library proves the computation rule as a path in `uaBeta`.
`backwards(ua(e), y)` uses the right inverse in the reverse direction.
The checker has no rule keyed to the name `ua`.

For paths `p` from `A` to `B` and `q` from `B` to `C`, use
`concatTypes(p, C, q)`. The two ends of the composition box determine
how to transport across it. For instance, transporting a boolean along
`concatTypes(ua(flip), Bool, ua(flip))` negates it twice.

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
| `(x: A) -> B`, `A -> B` | A dependent function and its nondependent shorthand. Arrows associate to the right. |
| `fn x => t`, `fn (x: A) => t` | A lambda checked against an expected function type, or one with an explicit domain. |
| `Sigma(x: A, B)` | A dependent pair. Check `(x, y)` against a pair type and use `fst(p)` and `snd(p)` to project. |
| `Path(A, x, y)` | A path in a single type. `refl` checks definitionally equal endpoints. `refl(x)` infers a constant path. |
| `PathP(p, x, y)` | A dependent path over a path of types `p`. The endpoints live in `p(i0)` and `p(i1)`. |
| `path i => t`, `p(i)` | Abstract a dimension or apply a path to a dimension. The checker evaluates both ends of an abstraction. |
| `Equiv(A, B)` | A dependent pair of a map and the two inverse witnesses described above. |
| `transport(p, x)` | Move `x` from the first end of a path of types to the second. |
| [`by { ... }`](tactics.md) | Build a term with proof tactics wherever the checker knows the expected type. |

`def`, `theorem` and `opaque` require a result type and a body. Definitions
can appear in any order. Cycles are rejected. A body can be a
[tactic block](tactics.md) or a single expression in braces optionally
preceded by immutable `let` bindings. Annotations
on local bindings are optional. Boolean `if` and exhaustive `match`
support finite elimination. To prove a result that depends on the value
being matched, match a variable before introducing further arguments
whose types depend on it. A [`hit` declaration](hit.md) supports
induction over [nested fields](nested.md) and simultaneous induction
over [inductive-inductive families](inductive.md).

Path eta identifies `path i => p(i)` with `p` when `i` is fresh for
`p`. The rule applies inside higher paths, so `path i => path j =>
s(i, j)` agrees with `s` by reflexivity. The order of the axes matters.

Bracketed parameters can be inferred from the type of the first ordinary
argument. This works for exposed types and the endpoints of paths. For
a parameter `[T: Type]`, the checker can infer `T = F(b)` from `x: F(b)`
when `F: Bool -> Type`. For `d: Sigma(A: Type, A)` it can infer `fst(d)`
from `snd(d)`. The inferred type must belong to the requested universe,
and the complete instantiated argument type must match. Use explicit
arguments, as in `ua[Bool, Bool](flip)`, when inference cannot recover
them. Once the levels and bracketed parameters are fixed, calls are
curried, so `f(a, b)` and `f(a)(b)` agree.

```jihoop check
import "@libmath/foundations/cubical.jhp" { sym }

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
When omitted, the checker can read them from an initial sequence of type
arguments, one per level as in `maps`. With omitted brackets it can use
the type of the first ordinary argument. For `keep(Bool)` this recovers
`A = Type` and `u = 1`. It can also read a sort directly from a field,
as in the hom-types of [a category](yoneda.md#arrows-and-restriction).
The checker then verifies the entire argument type. The `apply` tactic
can use the conclusion of a lemma and the goal in the same way.

The checker does not solve equations involving `max`. If it cannot
recover a full list, the levels default to zero. A bare name used as
a value and calls from runtime code also use level zero by default.
Specialize a name explicitly to pass a higher-level instance as a value
or to apply it in stages, as in `maps.{1, 0}(Type)(Bool)`.
Levels are separate from term arguments and are erased at runtime.
[Inductive families](families.md) still have small fibers and end in `Type`.

## Dimensions and composition

Dimension expressions use `i0`, `i1`, bound dimensions, reversal `~i`,
meet `i & j`, and join `i | j`. They form a free De Morgan algebra.
For example, `~(~i)` reduces to `i`, but `i | ~i` need not be `i1`.
Dimensions cannot be inspected by an ordinary `if`.

- `comp(i => T, base, { r = i0 => u, r = i1 => v })` composes from
  `T[i0/i]` to `T[i1/i]`. The dimension `i` scopes over the family
  and sides. Each face names an outer dimension at one endpoint.
  The checker restricts the context to the face, checks each side
  against the base at `i0`, and compares sides on every overlap.
- `hcomp(T, base, i => { ... })` uses a fixed type. On a specified face
  the result reduces to the corresponding side at `i1`. At a
  [higher inductive type](hit.md#computation-and-scope) with parameters,
  `hcomp` builds a homogeneous box directly. A general `comp` can retain
  transports of the base and sides, even at a constant family.
- `transp(p, r, x)` is transport with a constant side on `r = i1`.
  The type family must be constant there. The case `r = i0` is
  `transport(p, x)`.
- `Glue(i, A, B, e)` specializes gluing to the two ends of a dimension
  with equivalence `e` at zero and the identity at one.
  `glue(i, A, B, e, x, y)` requires `fst(e)(x)` and `y` to agree
  on the zero face. `unglue(i, A, B, e, t)` projects to `B`.
  See `uaLine` and `uaProject` in the library.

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

[CheckUniverse.agda](../tests/CheckUniverse.agda) independently checks
the square used for a spanning face. It verifies the endpoints and the
intersection with a prescribed side in Cubical Agda. This is a manual
translation of the construction, separate from the compiler code.

## What the proof establishes

Run `out/jihoop check lib/libmath/foundations/univalence.jhp`. The theorem
`univalence` applies to any two types in the same universe.

```text
theorem univalence.{u}(A: Type.{u}, B: Type.{u}) -> Equiv(Path(Type.{u}, A, B), Equiv(A, B))
```

[The proof](../lib/libmath/foundations/univalence.jhp) uses `pathToEquiv` as the forward map
and `ua` as both inverses. `uaRight` promotes pointwise computation to a
path between whole equivalences by showing that inverse witnesses form
a proposition. `uaEta` proves the other direction by filling squares.
The argument uses the primitive composition and gluing rules of this
compiler. There is no proof placeholder, axiom declaration, or automatic
identification of arbitrary paths.

### Independent check of the argument

[CheckUa.agda](../tests/CheckUa.agda) is a manual translation of the
two inverse laws and the boolean example. It proves that the two
inverse witnesses give the contractible fibers required by Agda's
`Glue`. The module enables `--safe` and `--cubical` and uses only
Agda's built-in modules. This checks the mathematics separately from
jihoop. The translation and the implementation of the checker remain
unverified.

This optional check was tested with Agda 2.8.0. Run it from the project
root to keep generated Agda files in `out/`.

```sh
mkdir -p out/agda
cp tests/CheckUa.agda out/agda/
(cd out/agda && agda --no-libraries --ignore-interfaces CheckUa.agda)
```

## Scope and trust

- This is an experimental checker. Its implementation, metatheory,
  normalization and code generation have no machine-checked correctness
  proof. Checking the library establishes what this checker accepts under
  its rules. A proof about a logical function does not certify machine code.
- Names for runtime functions, constants, pointers, raw memory, layout
  queries, system calls and `comptime` are unavailable inside logical
  terms. The logical fragment permits booleans and nongeneric, payload-free
  sums with up to 128 constructors, along with user-defined higher
  inductive types. General recursive calls remain unavailable.
- The runtime can call a `def` whose arguments and result are finite
  data. Wrap a polymorphic or higher-order operation in a concrete
  definition first. Only `def` has a callable runtime entry. If a
  returned bit depends on the hidden body of an `opaque` declaration,
  lowering fails because the bit cannot be computed.
- Composition computes on finite data, functions, pairs, paths and
  [boxes of types](#boxes-of-types). The gluing line supports transport
  between its ends. Open projections and compositions can remain symbolic.
  Checking may reject an equality it cannot reduce, or lowering may reject
  a result it cannot turn into finite data.
- The kernel caps normal forms at depth 256 and defaults to four million
  work units per declaration and sixteen million for the translation
  unit. See [work limits and statistics](compiler.md#cubical-work-limits).
  For a failed conversion the checker shows the first differing branch,
  face or other subterm when the outer terms hide the difference.

For the underlying constructions, see
[Cohen, Coquand, Huber and Mörtberg, sections 4–7](https://arxiv.org/abs/1611.02108),
[bi-invertible maps in the HoTT book, section 4.3](https://hott.github.io/book/hott-a4-15-ge428abf.pdf#page=142)
and [Cubical Agda's account of transport and Glue](https://agda.readthedocs.io/en/stable/language/cubical.html).
