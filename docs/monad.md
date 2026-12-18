# Monads and Kleisli composition

The [Writer example](../examples/monad.jhp) returns two things from each
button press. The value tracks whether the number of flips is odd.
The log is a command to run on a lamp. Try it with the lamp initially
off, then on.

```sh
./dev
out/jihoop check lib/libmath/category/monad.jhp
out/jihoop check lib/libmath/category/kleisli.jhp
out/jihoop run examples/monad.jhp
out/jihoop run examples/monad.jhp -- on
```

The first run prints

```text
start off
buttons      lamp  flips
on   flip    off   odd
flip on      on    odd
flip flip    off   even
on   off     off   even
```

The first two rows have the same flip count. Their logs differ because
turning the lamp on and then flipping it leaves it off, while flipping
it and then turning it on leaves it on. Two flips restore the initial
state, so the third row changes when you pass an argument.

Each jihoop snippet below stands alone. Save one as `demo.jhp` and
run `jihoop check demo.jhp`.

## A unit and a multiplication

For a [small category](yoneda.md#arrows-and-restriction) `C`,
[Monad(C)](../lib/libmath/category/monad.jhp) packages an endofunctor `T : C → C`, two
natural transformations and three laws. The unit `η : Id ⇒ T` puts a
value into one layer of `T`. Multiplication `μ : T ∘ T ⇒ T` flattens two
layers into one. The components at `x` are `eta(C, M, x)` and
`mu(C, M, x)`.

For every arrow `f : x → y`, naturality gives

$$
\begin{aligned}
T(f)\circ\eta_x &= \eta_y\circ f,\\
T(f)\circ\mu_x &= \mu_y\circ T(T(f)).
\end{aligned}
$$

[Transformation](../lib/libmath/category/functor.jhp) pairs a family of components with
its naturality proof. The first equation gives the square for the unit.
`unitSquare` proves that both paths from `x` to `T(y)` give the same arrow.

```diagram square
x --η(x)--> T(x) --T(f)--> T(y)
x --f--> y --η(y)--> T(y)
```

Read each path in the order of the arguments to `compose`. In jihoop,
`compose(C, x, y, z, f, g)` means `g ∘ f`.

```jihoop check
import "@libmath/category/category.jhp" { Category, Hom, compose }
import "@libmath/category/monad.jhp" { Monad, eta, monadMap, monadObj, monadUnit }

theorem unitSquare[O: Type](C: Category(O), M: Monad(C), x: O, y: O, f: Hom(C, x, y))
    -> Path(Hom(C, x, monadObj(C, M, y)),
        compose(C, x, monadObj(C, M, x), monadObj(C, M, y), eta(C, M, x), monadMap(C, M, x, y, f)),
        compose(C, x, y, monadObj(C, M, y), f, eta(C, M, y))) {
    snd(monadUnit(C, M))(x, y, f)
}
```

The second square is `snd(monadMultiplication(C, M))(x, y, f)`.
The three laws are paths of arrows at every object.

| Proof | Equation | Meaning |
| --- | --- | --- |
| `monadLeftUnit` | μ(x) ∘ η(T x) = id(T x) | Adding an outer layer and flattening does nothing. |
| `monadRightUnit` | μ(x) ∘ T(η(x)) = id(T x) | Adding an inner layer and flattening does nothing. |
| `monadAssoc` | μ(x) ∘ μ(T x) = μ(x) ∘ T(μ(x)) | Either way of flattening three layers gives the same result. |

For the identity monad, both transformations have identity components.
The two unit proofs use the category's identity law. Both sides of the
associativity equation are the very same composite.

```jihoop check
import "@libmath/category/category.jhp" { Category, Hom, catId }
import "@libmath/category/monad.jhp" { eta, identityMonad }

theorem trivialUnit[O: Type](C: Category(O), x: O)
    -> Path(Hom(C, x, x), eta(C, identityMonad(C), x), catId(C, x)) { refl }
```

## From multiplication to bind

For a computation `f : x → T y`, its [Kleisli extension](../lib/libmath/category/kleisli.jhp)
`bind(C, M, x, y, f)` is the arrow `f* = μᵧ ∘ T(f) : T x → T y`.
Mapping `f` gives a second layer. Multiplication combines the layers.

| Proof | Equation |
| --- | --- |
| `unitBind` | f* ∘ ηₓ = f |
| `bindUnit` | (ηₓ)* = id(T x) |
| `bindBind` | g* ∘ f* = (g* ∘ f)* |

The first proof moves the unit past `f` by naturality and applies
`monadLeftUnit`. The second is `monadRightUnit`. For the third, `muBind`
uses naturality of multiplication and `monadAssoc` to show that
`g* ∘ μᵧ = (g*)*`. Functoriality then gives the result.

The category `kleisli(C, M)` keeps the objects of `C`. Its arrows
from `x` to `y` are computations `x → T y`, its identity is `ηₓ`, and
composing `f` followed by `g` gives `g* ∘ f`. The three extension laws
prove the category laws. For example, the following path inserts an
identity computation before `f`.

```jihoop check
import "@libmath/category/category.jhp" { Category, Hom, compose }
import "@libmath/category/kleisli.jhp" { kleisli, unitBind }
import "@libmath/category/monad.jhp" { Monad, eta, monadObj }

theorem start[O: Type](C: Category(O), M: Monad(C), x: O, y: O, f: Hom(C, x, monadObj(C, M, y)))
    -> Path(Hom(C, x, monadObj(C, M, y)),
        compose(kleisli(C, M), x, x, y, eta(C, M, x), f), f) {
    unitBind(C, M, x, y, f)
}
```

## Writer for any monoid

Take a [monoid](algebra.md) of logs `W` with product `·` and identity
`e`, and a set `A` of values. [Writer](../lib/libmath/category/writer.jhp) uses a small
category indexed by natural numbers. Its objects are the sets
`A`, `W × A`, `W × (W × A)`, and so on, with all functions between
them. Moving to the next index adds a log. This family stays closed
under `T` without needing a small type of all sets.

When $f(a)=(v,b)$ the operations are given by

$$
\begin{aligned}
T(g)(w,a) &= (w,g(a)),\\
\eta(a) &= (e,a),\\
\mu(u,(v,a)) &= (u\cdot v,a),\\
\operatorname{bind}(f)(u,a) &= (u\cdot v,b).
\end{aligned}
$$

The monad proofs apply the two unit laws and associativity of the
monoid to the log, keeping the value fixed. The outer log comes first.
The example uses the monoid of functions on booleans with product
`f · g = g ∘ f`. No commutativity assumption is needed.

Here is another choice. Use Boolean conjunction to record whether
every step succeeded. A failed step leaves the combined log false
even if the next step succeeds.

```jihoop check
import "@libmath/algebra/f2.jhp" { f2Mul }
import "@libmath/category/category.jhp" { Category }
import "@libmath/category/kleisli.jhp" { bind }
import "@libmath/category/monad.jhp" { Monad }
import "@libmath/category/writer.jhp" { writerCategory, writerMonad }
import "@libmath/data/nat.jhp" { Nat, zero }
import "@libmath/foundations/product.jhp" { Prod }
import "@libmath/foundations/sets.jhp" { boolSet }

def C : Category(Nat) { writerCategory[Bool, Bool](f2Mul, boolSet) }
def M : Monad(C) { writerMonad[Bool, Bool](f2Mul, boolSet) }
def step(b: Bool) -> Prod(Bool, Bool) { (true, !b) }

theorem remember(b: Bool) -> Path(Prod(Bool, Bool),
    bind(C, M, zero, zero, step, (false, b)), (false, !b)) { refl }
```

The [jihoop tests](../tests/monad.jhp) project the three monad laws
back to equations on logs. A [counterexample](../tests/monad_bad.jhp)
shows why two unit laws alone do not suffice. [CheckMonad.agda](../tests/CheckMonad.agda)
independently checks Kleisli composition and Writer in safe Cubical
Agda. See [independent checks](bootstrap.md#independent-mathematical-checks)
for the command and scope.
