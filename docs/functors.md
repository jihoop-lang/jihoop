# Functor laws

Suppose a list contains sensor readings, some of them missing. Flipping
each available bit twice should restore the entire list, including the
positions of missing readings. Check that statement for **every** list.

```jihoop check
import std.verified.functor { Mapping }
import std.verified.functor_models { List, Maybe, Sequence, optional }

module Batch = Mapping(fn A => List(Maybe(A)), Sequence.compose(Maybe, optional))

def flip(x: Bool) -> Bool { !x }
theorem twice(x: Bool) -> Path(Bool, flip(flip(x)), x) by decide

theorem unchanged(xs: List(Maybe(Bool)))
    -> Path(List(Maybe(Bool)), Batch.map(flip, Batch.map(flip, xs)), xs) {
    Batch.roundTrip(flip, flip, twice, xs)
}
```

`twice` checks two Boolean inputs. `unchanged` uses a proof about
`map` that applies to lists of any length. `Sequence.compose` combines
the proofs for lists and optional values, so you need no new induction
for the nested type.

## What a functor promises

For a type constructor `F`, a map takes a function `f: A -> B` and
turns an `F(A)` into an `F(B)`. A [functor](../lib/std/verified/functor.jhp)
packages that operation with two proofs.

| Law | What to prove for every `xs` |
| --- | --- |
| `Identity` | `map(fn x => x, xs)` equals `xs` |
| `Composition` | `map(g, map(f, xs))` equals `map(fn x => g(f(x)), xs)` |

`checked(F, map, unit, fusion)` checks both proofs against the supplied
operation. Giving the same type signature to another implementation
does not establish its laws. The [models](../lib/std/verified/functor_models.jhp)
prove the two laws by cases for `Maybe` and by induction for `List`.
These are pure [higher inductive types](hit.md). Runtime libraries such
as `std.option` and the heap list library have separate implementations.

The generic theorem `mapRoundTrip` first combines the two passes using
composition. A path from `g(f(x))` to `x` at every element lets it
replace the combined function with the identity. The identity law then
returns the original container. Only this one direction of the inverse
law is needed.

## Check your own map

A reader produces a value for each Boolean input. Mapping a reader
applies `f` to whatever the reader returns. Save this example separately.

```jihoop check
import std.verified.functor { Identity, Composition, Mapping, checked }

def Reader(A: Type) -> Type { Bool -> A }

def post(A: Type, B: Type, f: A -> B, r: Reader(A)) -> Reader(B) {
    fn b => f(r(b))
}

theorem unit: Identity(Reader, post) by {
    intro A r
    funext b
    refl
}

theorem fusion: Composition(Reader, post) by {
    intro A B C f g r
    refl
}

module Read = Mapping(Reader, checked(Reader, post, unit, fusion))

theorem observe(r: Reader(Bool), b: Bool)
    -> Path(Bool, Read.map(fn x => x, r, b), r(b)) {
    path i => Read.identity(r, i, b)
}
```

Try replacing `r(b)` inside `post` with `r(false)`. The identity proof
fails because the mapped reader can lose the answer at `true`.

Every [module instance](modules.md#parameterized-modules) exposes
`identity`, `composition`, `congruent` and `roundTrip`. Use `lift(e)`
to map both inverse witnesses of an `Equiv(A, B)`, yielding an
`Equiv(F(A), F(B))`. The theorem `transportMap` relates transport
along the resulting `Glue` path to mapping the forward function.
All these proofs work at any fixed [universe level](cubical.md#universe-parameters).

## Run a finite observation

A pure computation whose inputs and outputs are finite can also serve
as a specification for a runtime function.

```jihoop run
import std.verified.functor_models { Optional, none, some }

def flipped(bit: Bool) -> Bool {
    match Optional.map(fn b => !b, some(Bool, bit)) {
        none => false
        some(value) => value
    }
}

verified fn fast(bit: bool) -> bool implements flipped { !bit }
println(flipped(false), fast(false))
```

Here `some(Bool, bit)` gives `b` its type. The checker then
[infers the result type](cubical.md#writing-terms) of `fn b => !b`, so the call
needs no `[Bool, Bool]`. This prints `true true`. Change the body of
`fast` to `{ bit }` and the compiler reports the counterexample `fast(false)`.

## Replay the proofs

From a checkout, run [the full example](../examples/functor_laws.jhp)
and export its proofs and expected statements separately.

```sh
out/jihoop run examples/functor_laws.jhp
out/jihoop run examples/functor_laws.jhp -- on
out/jihoop build jproof --offline
out/jihoop check --cubical-proof out/maps.jcube examples/functor_laws.jhp
out/jihoop check --cubical-goals out/maps.jgoals examples/functor_laws.jhp
out/jproof out/maps.jcube out/maps.jgoals
```

The two runs print `Low Low` and `High High`. The [independent
checker](kernel.md#independent-cubical-replay) matches seven cubical
theorems. The compiler checks `verified fn direct` against `first`
separately. Substitute `lib/std/verified/functor.jhp` in both export
commands to replay the generic theorem, or
`lib/std/verified/functor_models.jhp` for the four instance laws.
