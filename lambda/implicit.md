# Implicit arguments and path carriers

[한국어](implicit.ko.md) · [Language guide](README.md) · [Runnable example](examples/implicit.jhl)

An argument in square brackets can be inferred at a call site. The
same rule works for a type and for a value that occurs in a later type.

```jhl
def id[A: Type](x: A): A = x
def sym[A: Type, x: A, y: A](p: Path(x, y)): Path(y, x) =
    path i => papp(p, rev(i))

theorem explicit(A: Type, x: A, y: A, p: Path(A, x, y)):
    Path(sym(p), sym[A, x, y](p)) = refl

theorem involution[A: Type, x: A, y: A](p: Path(x, y)):
    Path(sym(sym(p)), p) = refl
```

Given `p: Path(A, x, y)`, the type of `p` supplies all three arguments
of `sym`. Write the full prefix in brackets to choose them explicitly.
The arguments in parentheses are always required for a call.

`Path(x, y)` abbreviates `Path(A, x, y)` when an endpoint determines
the carrier `A`. In `Path(refl, refl(true))` the right endpoint supplies
`Path(Bool, true, true)`. If both endpoints require an expected type,
write the carrier explicitly. A varying family still uses `PathP(p, x, y)`.

## Using an expected type

```jhl
def id[A: Type](x: A): A = x
def values[A: Type](): List[A] = nil[A]()
def numbers(): List[U64] = values()
def apply(f: U64 -> U64, x: U64): U64 = f(x)
theorem answer(): Path(apply(id, 42), 42) = refl
```

The result of `numbers` fixes `A` to `U64`. The first parameter of
`apply` specializes the bare name `id` to `U64 -> U64`. With no
expected type, a bare function name keeps its whole dependent function
type, including the parameters in brackets.

Lambda matches the declared result against the expected type, then
uses argument types to fill the remaining parameters. It can match
nested paths, lists, dependent functions and pairs, and unfold transparent
aliases when their outer shapes differ. It rechecks every inferred argument
in declaration order and verifies the entire application. A local name
introduced under a binder cannot escape into an inferred argument.

When a parameter is absent from the available types or requires solving
an equation, supply the complete prefix. For example, `values[Bool]()`
works without an expected list type. A wrong type or a conflicting
endpoint still fails. Records and data declarations keep their explicit
parameters. A recursive call must show a smaller first value argument.
If that value is an implicit parameter, give it in brackets on the
recursive call.

## Local definitions in types

```jhl
def witness(x: Bool): Sigma(y: Bool, Path(y, x)) = (x, refl)
theorem projected(x: Bool): Path(x, x) = let p = witness(x) in snd(p)
theorem answer(): Path(42, 42) = let n = 40 + 2 in refl(n)
```

The type of `snd(p)` is `Path(fst(p), x)`. The checker unfolds the
local definition of `p` and computes `fst(witness(x))` to `x`. This also
works for local types, functions and values used in path boundaries.
Each `let` remains scoped to its body. The generated program can still
share the computed value across uses.

## Running the example

```sh
out/jihoop-lambda check -- lambda/examples/implicit.jhl
out/jihoop-lambda -o out/implicit -- lambda/examples/implicit.jhl
printf 'Hello' | out/implicit
```

The [example](examples/implicit.jhl) infers the input from the type
of a path. The generated program prints `Hello!` followed by a newline.
The input remains an ordinary runtime value even though the path proof
can be erased.
