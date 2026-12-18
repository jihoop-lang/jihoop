# Inductive-inductive types

An inductive-inductive definition builds a type and a family indexed by
that same type together. A typing context, for example, can grow by a
type that is valid in the current context. A function type's codomain
must then be valid in the extended context.

```sh
./dev
out/jihoop check lib/libmath/inductive.jhp
out/jihoop run examples/context.jhp
out/jihoop run examples/context.jhp -- x
```

The [example](../examples/context.jhp) interprets a typed term that
selects a bit or a function according to its input. The first line
prints `true`. The second line applies the selected function to a bit
provided by the command line.

Each snippet below can be saved separately in `demo.jhp` and checked
with `jihoop check demo.jhp`.

## Forming contexts and types

```jihoop check
mutual {
    hit Ctx {
        empty: Ctx
        extend(g: Ctx, a: Ty(g)): Ctx
    }
    hit Ty : Ctx -> Type {
        bit(g: Ctx): Ty(g)
        pi(g: Ctx, a: Ty(g), b: Ty(extend(g, a))): Ty(g)
    }
}

def booleanFunction : Ty(empty) {
    pi(empty, bit(empty), bit(extend(empty, bit(empty))))
}
```

Declare type formers in dependency order. The header for `Ty` can use
`Ctx`. Constructors can refer to either family. The checker orders the
constructors so the method for `extend` is available when checking the
index of `b` in `pi`. Replacing the last argument of `booleanFunction`
by `bit(empty)` gives a type error. It is one binding short.

## Interpreting the indices

```jihoop check
import "@libmath/data/context.jhp" { Ctx, El, Env, Ty, emptyCtx, extend, piTy }
import "@libmath/foundations/unit.jhp" { One }

theorem emptyMeaning : Path(Type, Env(emptyCtx), One) { refl }

theorem contextMeaning(g: Ctx, a: Ty(g))
    -> Path(Type, Env(extend(g, a)), Sigma(env: Env(g), El(a, env))) { refl }

theorem functionMeaning(g: Ctx, a: Ty(g), b: Ty(extend(g, a)), env: Env(g))
    -> Path(Type, El(piTy(g, a, b), env), (x: El(a, env)) -> El(b, (env, x))) { refl }
```

[context.jhp](../lib/libmath/data/context.jhp) adds a third family `Tm(g, a)` for
terms of type `a` in context `g`. This is a small object language with
booleans, dependent functions, weakening and explicit substitution.
The three interpretations use the same simultaneous induction.

The empty environment is the [unit type](../lib/libmath/foundations/unit.jhp).
`EnvUnit` and `startEnv` are transparent aliases of `One` and `star`.
A parameter-free `def` whose body directly names an inductive type or
constructor can also name it in a return clause or pattern. Coverage
counts the original and its alias as the same branch.

| Return clause | Interpretation |
| --- | --- |
| `Ctx(_) => Type` | A context gives a type of environments. |
| `Ty(_, _) with (E) => E -> Type` | A type gives a family over the interpreted context `E`. |
| `Tm(_, _, _) with (E, A) => (env: E) -> A(env)` | A term gives a value of the interpreted type at each environment. |

In a `return` clause the ordinary binders are the indices followed by
the subject. The optional `with` binders give the induction results
for the indices belonging to the same mutual block, in index order.
In a constructor method, `with` continues to bind one result for each
recursive field. The result for a later field may use earlier results.

Here is a complete two-family interpretation. For `arrow`, the result
`B` takes an environment extended with a value of `A`. That domain is
computed by the `snoc` method at the index of the codomain.

```jihoop check
hit One { star: One }
mutual {
    hit Con {
        nil: Con
        snoc(g: Con, a: T(g)): Con
    }
    hit T : Con -> Type {
        boolean(g: Con): T(g)
        arrow(g: Con, a: T(g), b: T(snoc(g, a))): T(g)
    }
}

def environments(g: Con) -> Type {
    match g return { Con(_) => Type, T(_, _) with (E) => E -> Type } {
        nil => One
        snoc(_, _) with (E, A) => Sigma(env: E, A(env))
        boolean(_) => fn _ => Bool
        arrow(_, _, _) with (_, A, B) => fn env => (x: A(env)) -> B((env, x))
    }
}

theorem oneBit : Path(Type, environments(snoc(nil, boolean(nil))), Sigma(env: One, Bool)) {
    refl
}
```

## Higher cells

A path in the indexing type can change the interpretation of a fiber.
In [world.jhp](../lib/libmath/topology/world.jhp), `spin` is a loop at `hub` and its image
is `ua(colorSwap)`. The type `State(w)` is indexed by the world that
is being built. The constructor `shift(w, s)` in turn uses a state.

```jihoop check
import "@libmath/topology/world.jhp" { Fiber, State, World, hub, readState, ride, shift }

theorem change(s: State(hub)) -> Path(Bool, readState(ride(s)), !readState(s)) {
    refl
}

theorem higherIndex(w: World, s: State(w))
    -> Path(Type, Fiber(shift(w, s)), Path(Fiber(w), readState(s), readState(s))) {
    refl
}
```

The [index coercion rule](../compiler/cubical/index.jhp) transports
the base result through the motive. At each position the motive sees
the image of the index at that position. Here this computes a swap.

## Scope and trust

- A header can use earlier type formers directly as index types at the
  original parameters. Parameters remain outside the mutual scope.
  Headers cannot refer to constructors, later families or themselves.
  Function domains involving a mutual family and arbitrary occurrences
  under type operators are rejected.
- An inductive index in a constructor signature must be built from
  earlier recursive fields and available constructors. For example
  `Ty(extend(g, a))` uses the results for `g` and `a` and the method for
  `extend`. An arbitrary neutral function of `g` has no such method.
  Ordinary indices retain the [indexed family rules](families.md).
  [Nested fields](nested.md) are supported within their stated limits.
- Elimination checks every method, including those of other families
  and the boundaries of higher cells. The usual [normalization
  limits](cubical.md#scope-and-trust) apply. There is no facility for
  arbitrary mutually recursive definitions.
- [CheckInductive.agda](../tests/CheckInductive.agda) independently
  transcribes both examples. Run
  [`./dev test --agda`](bootstrap.md#independent-mathematical-checks). The application
  rule for the interpretation holds by reflexivity in both systems.
  In Cubical Agda 2.8.0, transport of an arbitrary state can stay
  neutral. The translation proves `rideAny` by following the prefix
  of the loop and projecting the resulting path over univalence.
  This checks a mathematical statement, leaving the implementation
  of jihoop and its stronger computation rule unverified.

For the context and type example and the distinction between ordinary
and inductive indices, see [Nordvall Forsberg and Setzer,
*Inductive-inductive Definitions*, sections 1 and 3](https://personal.cis.strath.ac.uk/fredrik.nordvall-forsberg/papers/indind_csl2010.pdf).
