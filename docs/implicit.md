# Implicit arguments and path carriers

[한국어](implicit.ko.md) · [Language guide](language.md) · [Runnable example](../examples/implicit.jhl)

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
Supply the arguments in parentheses in declaration order.

`Path(x, y)` abbreviates `Path(A, x, y)` when an endpoint determines
the carrier `A`. In `Path(refl, refl(true))` the right endpoint supplies
`Path(Bool, true, true)`. If both endpoints require an expected type,
write the carrier explicitly. A varying family still uses `PathP(p, x, y)`.

## Asking the checker to infer a parameter type

```jhl
def flip(on: _) = not(on)
lemma twice(on: _): Path(flip(flip(on)), on) by decide
def main(): Bytes = if flip(true) then "lamp true\n" else "lamp false\n"
```

Save this as `lamp.jhl` and run `out/jihoop run lamp.jhl` to print
`lamp false`. The annotation `on: _` asks the checker to infer a type
at the declaration. Callers still supply `on`. The argument of `not`
must be a `Bool`, so the checker assigns that type to `flip`'s parameter.
The checked signature of `flip` then fixes the type of `on` in `twice`.

A first-order `def` or `lemma` can infer `Bool`, `U64`, `Bytes` or lists
of these types from operators, known function signatures, conditions,
local definitions and annotations. The checker rejects
`def sameValue(x: _, y: _) = x == y` because either parameter could have
several types. Annotating one with `Bool` or `U64` fixes both. Write
explicit parameter types for records, data types, `theorem`, `opaque` and
polymorphic declarations. Recursive definitions also need an explicit
result type and a recognizable decreasing argument.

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

Jihoop first uses the types it can infer from the supplied arguments,
then matches the declared result against the expected type. It can match
nested paths, lists, dependent functions and pairs, and unfold transparent
aliases when their outer shapes differ. It rechecks every inferred argument
in declaration order and verifies the entire application. A local name
introduced under a binder cannot escape into an inferred argument.

A value with only universe parameters can also provide a missing type.

```jhl
def Objects.{u=0}(): Type(u+1) = Sigma(A: Type(u), A)
def Family.{o,h}(O: Type(o)): Type(max(o,h+1)) = O -> Type(h)
def canonical.{u=0}(): Family.{u+1,u}(Objects.{u}()) = λ x => fst(x)
def View.{o,h}[O: Type(o)](f: Family.{o,h}(O)): Type(max(o,h)) = Sigma(x: O, f(x))
def small(): Type(1) = View(canonical)
def large(): Type(2) = View.{2,1}(canonical)
```

In `small`, the type of `canonical` supplies `O = Objects.{0}()` and
the two levels `1, 0`. In `large`, the explicit levels require
`canonical.{1}()`. Jihoop uses the declared default only when the
other arguments and the expected type leave the level open.

When a parameter is absent from the available types or requires solving
an equation, supply the complete prefix. For example, `values[Bool]()`
works without an expected list type. A wrong type or a conflicting
endpoint still fails. Records and data declarations keep their explicit
parameters. A recursive call must show a smaller first value argument.
If that value is an implicit parameter, give it in brackets on the
recursive call.

## Applying a function in stages

```jhl
def add(x: U64, y: U64): U64 = x + y
def plus(x: U64): U64 -> U64 = λ y => x + y
def run(f: U64 -> U64 -> U64): U64 = f(40, 2)
theorem increment(): Path(42, 42) = let inc = add(1) in refl(inc(41))
theorem twice(): Path(plus(40, 2), run(add)) = refl
```

`add(1)` supplies the first argument and returns a function waiting for
the second. `plus(40, 2)` calls `plus(40)` and applies its result to `2`.
The same rule lets a local `f` accept `f(x, y)` or `f(x)(y)`. Each
argument is checked against the type determined by the earlier arguments.
You can also specialize a function with just an explicit prefix, as in
`id[U64]`. Use a bare name for a function without any supplied arguments.

If `p` is a path, `p(i)` means `papp(p, i)`. This works for both `Path`
and `PathP`. Inside `path i => p(~i)`, the expression `~i` reverses the
dimension. A dimension must be in scope and cannot serve as an ordinary
function argument.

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
out/jihoop prove examples/implicit.jhl
printf 'Hello' | out/jihoop run examples/implicit.jhl
```

The [example](../examples/implicit.jhl) infers the input from the type
of a path. The generated program prints `Hello!` followed by a newline.
The input remains an ordinary runtime value even though the path proof
can be erased.
