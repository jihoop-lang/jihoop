# Inductive-inductive types

An inductive-inductive definition builds a type and a family indexed by
that same type together. A typing context, for example, can grow by a
type that is valid in the current context. A function type's codomain
must then be valid in the extended context.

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

A `return` clause binds the indices followed by the subject. Use `with`
to name the induction results for indices defined in the same `mutual`
block. A constructor method receives one result per recursive field.
Here `snoc` extends the environment, so `B` in the `arrow` method takes
an environment with one more value.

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

## Replay an open function type

[Typed syntax](../examples/typed_syntax.jhp) interprets the context, the
domain and the codomain even when they are variables. Replay it with a
matching build of `jproof`.

```sh
out/jihoop check --cubical-proof out/syntax.jcube examples/typed_syntax.jhp
out/jihoop check --cubical-goals out/syntax.jgoals examples/typed_syntax.jhp
out/jproof out/syntax.jcube out/syntax.jgoals
```

The reader derives the extra hypothesis `E` from the domain `Ctx` in
the header of `Ty`. When checking `arrow` it reconstructs the image of
`extend(g, a)` using the earlier `extend` method, so `B` expects an
environment paired with a value. Replacing `B((env, x))` by `B(env)`
fails even before applying the interpreter to a particular type.

## Scope and trust

- A header can use earlier type formers directly as index types at the
  original parameters. Parameters remain outside the mutual scope.
  Headers cannot refer to constructors, later families or themselves.
  Function domains involving a mutual family and arbitrary occurrences
  under type operators are rejected.
- An inductive index in a constructor signature must be built from
  earlier recursive fields and available constructors. For example
  `Ty(extend(g, a))` uses the results for `g` and `a` and the method for
  `extend`. A [branch function](../tests/branch_indices.jhp) `f` also
  supplies an image of `f(b)` by applying its hypothesis to `b`. An
  arbitrary neutral function of `g` has no such method.
  Ordinary indices retain the [indexed family rules](families.md).
  [Nested fields](nested.md) are supported within their stated limits.
- Elimination checks every method, including those of other families
  and the boundaries of higher cells. The usual [normalization
  limits](cubical.md#scope-and-trust) apply. There is no facility for
  arbitrary mutually recursive definitions.
For a full interpretation of dependent application and an example with higher cells, see [typed syntax in libmath](https://jihoop-lang.github.io/libmath/docs/inductive/).
