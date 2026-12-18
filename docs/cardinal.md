# Transfinite cardinals

The naturals can number all pairs of naturals. Can they number every
infinite sequence of bits? [The cardinal library](../lib/libmath/cardinal.jhp)
proves that the first enumeration works and constructs a sequence
missing from any proposed second enumeration.

From a source checkout, try the [diagonal program](../examples/cardinal.jhp).

```sh
./dev
out/jihoop check lib/libmath/cardinal.jhp
out/jihoop run examples/cardinal.jhp -- 010 100 110
```

```text
row 0     010
row 1     100
row 2     110
diagonal  000
missing   111
```

Change the rows to any square of binary digits. In position $i$ the
last line differs from row $i$, so it cannot be any of the rows.
The same argument works for an infinite table.

Each example below stands alone. Save a proof as `demo.jhp` and run
`jihoop check demo.jhp`, or use the check button beside it.

## Two copies and a grid

`aleph0` is the size of `Nat`. Interleaving evens and odds gives a
bijection from two copies of the naturals to one. To number a grid,
visit pairs in order of increasing sum, breaking ties by the first
coordinate. This gives $(0,0),(0,1),(1,0),(0,2),(1,1),(2,0),\ldots$.

$$
\operatorname{pair}(x,y) = x + \frac{(x+y)(x+y+1)}{2}
$$

[The pairing proof](../lib/libmath/cardinal/pairing.jhp) checks the
formula against a walk along diagonals. `pairUnpair` and `unpairPair`
prove both round trips for arbitrary inputs.

```jihoop check
import "@libmath/cardinal/arithmetic.jhp" { cardAdd, cardMul }
import "@libmath/cardinal/countable.jhp" { CountablyInfinite, aleph0, aleph0Add, aleph0Mul }
import "@libmath/cardinal/pairing.jhp" { pairNat, unpairNat, unpairPair }
import "@libmath/data/nat.jhp" { Nat, suc, zero }
import "@libmath/foundations/product.jhp" { Prod }

theorem secondDiagonal : Path(Prod(Nat, Nat),
    unpairNat(suc(suc(suc(zero)))), (zero, suc(suc(zero)))) { refl }

theorem grid(x: Nat, y: Nat)
    -> Path(Prod(Nat, Nat), unpairNat(pairNat(x, y)), (x, y)) {
    unpairPair(x, y)
}

theorem twoLists : CountablyInfinite(cardAdd(aleph0, aleph0)) { aleph0Add }
theorem allPairs : CountablyInfinite(cardMul(aleph0, aleph0)) { aleph0Mul }
```

`finiteCard(n)` counts [a type with exactly n slots](../lib/libmath/data/slots.jhp).
`finiteLTAleph0(n)` proves $n<\aleph_0$. Adding a finite set, multiplying
by a positive finite size, or raising to a positive finite power preserves
$\aleph_0$. The zero cases matter. Every size to the zeroth power
is one, including $0^0$, since there is exactly one function out of the
empty set.

## What equal sizes mean

A `SetObject` pairs a small type with evidence that it is a set.
Write `cardinality(X)` for its size, or `card(A, s)` if `s` proves
`IsSet(A)`. Two sizes are equal precisely when a bijection exists.
[Propositional truncation](quotients.md) records that existence and
forgets the particular bijection.

```jihoop check
import "@libmath/cardinal/basic.jhp" { Cardinal, cardPath, cardinalEquality, cardinality }
import "@libmath/category/category.jhp" { SetObject }
import "@libmath/foundations/truncation.jhp" { Trunc }

theorem fromBijection(X: SetObject, Y: SetObject, e: Equiv(fst(X), fst(Y)))
    -> Path(Cardinal, cardinality(X), cardinality(Y)) {
    cardPath(X, Y, e)
}

theorem fromSize(X: SetObject, Y: SetObject,
    p: Path(Cardinal, cardinality(X), cardinality(Y)))
    -> Trunc(Equiv(fst(X), fst(Y))) {
    fst(cardinalEquality(X, Y))(p)
}
```

The idea of forgetting the particular bijection appears in
[the HoTT book, section 10.2](https://homotopytypetheory.org/wp-content/uploads/2013/03/hott-online-611-ga1a258c.pdf#page=358).
Here `SetObject` lives in `Type1`, too large for `SetTrunc`. The
[implementation](../lib/libmath/cardinal/basic.jhp) records the answers
a set gives to all small proposition-valued questions about sets.
One such question asks whether the set is merely equivalent to `X`.
This is the question used in `fromSize`. `Cardinal` lives in `Type2`,
and `cardinalSet` proves it is a set.

Use `cardInd` for propositions in `Type1`, `cardProp` for small
propositions and `cardLaw` for equations. Each reduces the goal to
the case of an actual set. `mapCard` and `combineCards` lift operations
on sets. `cardTrans` composes cardinal equalities by composing the
paths of answers.

| Expression | Meaning |
| --- | --- |
| `CardLE(x, y)` | An injection from a set of size $x$ into one of size $y$ exists |
| `CardLT(x, y)` | Such an injection exists and no reverse injection exists |
| `CardOnto(x, y)` | A surjection from the first set onto the second exists |
| `cardAdd(x, y)`, `cardMul(x, y)` | Sizes of the disjoint union and Cartesian product |
| `cardPow(x, y)` | $x^y$, the size of the functions from the second set to the first |
| `cardSum(I, X)`, `cardProduct(I, X)` | Sizes of the dependent sum and product of a family of sets |

`AtMostCountable(x)` means $x\le\aleph_0$, `CountablyInfinite(x)`
means $x=\aleph_0$ and `DedekindInfinite(x)` means $\aleph_0\le x$.

## The first infinite cardinal

`FiniteCardinal(x)` gives a natural number and an equality between
`x` and that finite size. The pigeonhole principle proves uniqueness.
`finiteAdd`, `finiteMul` and `finitePow` relate the three cardinal
operations on these sizes to arithmetic on natural numbers.

With excluded middle, `finiteIffBelowAleph0` identifies finiteness
with $x<\aleph_0$. A well-order that cannot accommodate the naturals
embeds into a bounded initial segment of them. Decreasing the bound
until both injections exist finds the exact finite size. In particular,
every infinite well-orderable set admits an injection from the naturals.

```jihoop check
import "@libmath/cardinal/basic.jhp" { Cardinal }
import "@libmath/cardinal/bernstein.jhp" { ExcludedMiddle }
import "@libmath/cardinal/countable.jhp" { aleph0 }
import "@libmath/cardinal/finiteorder.jhp" { FiniteCardinal }
import "@libmath/cardinal/infinity.jhp" { aleph0Least }
import "@libmath/cardinal/order.jhp" { CardLE }
import "@libmath/cardinal/successor.jhp" { WellOrderable }
import "@libmath/foundations/empty.jhp" { Empty }

theorem leastInfinite(em: ExcludedMiddle, x: Cardinal,
    w: WellOrderable(x), infinite: FiniteCardinal(x) -> Empty) -> CardLE(aleph0, x) {
    aleph0Least(em, x, w, infinite)
}
```

## A missing sequence

Let `rows` be a table indexed by `A` in both directions. The predicate
`cantorDiagonal(rows)` flips the bit at each diagonal entry.
`diagonalMisses` refutes equality with any given row by evaluating
the alleged equality at that row's index.

```jihoop check
import "@libmath/cardinal/cantor.jhp" { CardOnto, cantorDiagonal, diagonalMisses }
import "@libmath/cardinal/continuum.jhp" { continuum, continuumNotEnumerable }
import "@libmath/cardinal/countable.jhp" { aleph0 }
import "@libmath/data/nat.jhp" { Nat }
import "@libmath/foundations/empty.jhp" { Empty }

theorem missed(rows: Nat -> Nat -> Bool, n: Nat)
    -> Path(Nat -> Bool, rows(n), cantorDiagonal(rows)) -> Empty {
    diagonalMisses(rows, n)
}

theorem noList : CardOnto(aleph0, continuum) -> Empty {
    continuumNotEnumerable
}
```

Try this two-row version. `false` indexes the first row and `true`
the second. The table contains `01` and `11`. Change `bitAt` and
compare the printed result with the new rows.

```jihoop run
import "@std/io.jhp" { print, println }
import "@libmath/cardinal/cantor.jhp" { cantorDiagonal }

def bitAt(r: Bool, c: Bool) -> Bool { if r { true } else { c } }

def outside(i: Bool) -> Bool { cantorDiagonal[Bool](bitAt, i) }

fn main() {
    print(if outside(false) { "1" } else { "0" })
    println(if outside(true) { "1" } else { "0" })
}
```

`continuum` denotes $\mathfrak c=2^{\aleph_0}$, the size of the
binary sequences. Splitting the positions by parity and pairing
coordinates prove $\mathfrak c^2=\mathfrak c$ and
$\mathfrak c^{\aleph_0}=\mathfrak c$ without a classical hypothesis.
Constructively, functions `A -> Bool` describe decidable subsets.
With excluded middle every subset has a characteristic function.

## Aleph and beth

Both sequences start at $\aleph_0$.
For alephs, `cardSucc` uses the Hartogs construction to reach the next well-orderable size.

```diagram flow
ℵ₀ --cardSucc--> ℵ₁ --cardSucc--> ℵ₂
```

[Hartogs' theorem](https://people.maths.ox.ac.uk/bays/teaching/b1set/B1.2.pdf#page=30)
looks for the least ordinal that does not inject into a given set.
[Order codes](../lib/libmath/cardinal/ordercode.jhp) describe well-orders
on decidable subsets of the set. The quotient identifies codes with
increasing maps in both directions. If the quotient injected back into
the original set, its own proper initial segments would give a bounded
increasing map from its well-order to itself. [The proof](../lib/libmath/cardinal/hartogs.jhp)
rules this out and proves minimality.

`ExcludedMiddle` decides small propositions. Given it,
`cardSuccLT` proves strict growth on well-orderable inputs, and
`cardSuccLeast` gives the least well-orderable size that does not inject
into the input. `cardSuccGap` rules out any intermediate cardinal.

The beth sequence takes binary powers. In particular
$\beth_1=\mathfrak c$ by definition. `bethDistinct` needs no classical
hypothesis. `bethStep` proves the stronger injection comparison with
excluded middle.

```jihoop check
import "@libmath/cardinal/aleph.jhp" { aleph, aleph1, aleph1Least }
import "@libmath/cardinal/basic.jhp" { Cardinal, cardinality }
import "@libmath/cardinal/bernstein.jhp" { ExcludedMiddle }
import "@libmath/cardinal/beth.jhp" { beth, bethDistinct }
import "@libmath/cardinal/countable.jhp" { AtMostCountable, aleph0 }
import "@libmath/cardinal/growth.jhp" { alephLT }
import "@libmath/cardinal/order.jhp" { CardLE, CardLT }
import "@libmath/cardinal/wellorder.jhp" { WellOrdered }
import "@libmath/data/nat.jhp" { Nat, suc, zero }
import "@libmath/foundations/empty.jhp" { Empty }

theorem leastUncountable(em: ExcludedMiddle, W: WellOrdered,
    uncountable: AtMostCountable(cardinality(fst(W))) -> Empty)
    -> CardLE(aleph1, cardinality(fst(W))) {
    aleph1Least(em, W, uncountable)
}

theorem skipOne(em: ExcludedMiddle)
    -> CardLT(aleph0, aleph(suc(suc(zero)))) {
    alephLT(em, zero, suc(suc(zero)), refl)
}

theorem nextPower(n: Nat) -> Path(Cardinal, beth(n), beth(suc(n))) -> Empty {
    bethDistinct(n)
}
```

## Arithmetic at infinite sizes

`cardAddMonoid` and `cardMulMonoid` supply associativity and units.
`cardPowAdd` splits a function on a disjoint union. `cardPowPow`
turns a function of two arguments into one on pairs.
`cardPowMonoExponent` takes a positive base and excluded middle
to extend a function along an injection.

With excluded middle, [the Schröder–Bernstein proof](../lib/libmath/cardinal/bernstein.jhp)
turns injections in both directions into an equivalence. It uses
[Martín Escardó's argument](https://homotopytypetheory.org/2020/01/26/the-cantor-schroder-bernstein-theorem-for-%E2%88%9E-groupoids/)
to decide which points to send along the forward injection and which
to send back along the other one. `cardLEAntisym` gives the corresponding
equality of sizes.

For two infinite well-orderable sizes, `infiniteAddMax` and
`infiniteMulMax` identify the sum and product with their maximum.
The key step in [the square law](../lib/libmath/cardinal/square.jhp) orders
pairs by their larger coordinate, then breaks ties lexicographically.

```jihoop check
import "@libmath/cardinal.jhp" {
    Cardinal, ExcludedMiddle, Nat, aleph, aleph0, aleph1, alephInfinite, alephOrdered, cardAdd,
    cardPow, cardTwo, infiniteAdd, selfPower, suc, zero
}

theorem addCountable(em: ExcludedMiddle)
    -> Path(Cardinal, cardAdd(aleph1, aleph0), aleph1) {
    let h = alephInfinite(em, suc(zero))
    infiniteAdd(em, aleph1, aleph0, alephOrdered(em, suc(zero)), h, h)
}

theorem allEndomaps(em: ExcludedMiddle, n: Nat)
    -> Path(Cardinal, cardPow(aleph(n), aleph(n)), cardPow(cardTwo, aleph(n))) {
    selfPower(em, aleph(n), alephOrdered(em, n), alephInfinite(em, n))
}
```

## The continuum hypothesis

`ContinuumHypothesis` is the proposition $\mathfrak c=\aleph_1$.
The library supplies neither a proof nor a refutation. With excluded
middle, a proof would rule out every intermediate size. The converse
in `chFromGap` also asks for a well-ordering of the binary sequences.

```jihoop check
import "@libmath/cardinal/basic.jhp" { Cardinal }
import "@libmath/cardinal/bernstein.jhp" { ExcludedMiddle }
import "@libmath/cardinal/continuum.jhp" { continuum }
import "@libmath/cardinal/countable.jhp" { aleph0 }
import "@libmath/cardinal/hypothesis.jhp" { ContinuumHypothesis, chNoIntermediate }
import "@libmath/cardinal/order.jhp" { CardLT }
import "@libmath/foundations/empty.jhp" { Empty }

theorem noGapUnderCH(em: ExcludedMiddle, ch: ContinuumHypothesis,
    x: Cardinal, lo: CardLT(aleph0, x), hi: CardLT(x, continuum)) -> Empty {
    chNoIntermediate(em, ch, x, lo, hi)
}
```

`GCHAt(x)` states $2^x=x^+$. Assuming this at every infinite
well-orderable size, `gchBethAleph` proves $\beth_n=\aleph_n$ for
all finite indices. The assumption is an argument of the theorem.
With countable choice, `gchBethAlephOmega` extends this comparison to
the first limit.

## Limits and König's theorem

`alephOmega` and `bethOmega` use countable disjoint unions.
An element carries its stage number and a value at that stage.
Every finite stage embeds by adding its tag. The next stage witnesses
a strict increase under excluded middle.

$$
\aleph_\omega=\sum_{n<\omega}\aleph_n
\qquad
\beth_\omega=\sum_{n<\omega}\beth_n
$$

`alephOmegaLeast` proves that the sum is below every well-orderable
upper bound. Each stage is strictly smaller than the bound, so its
initial segments have least possible bounds in the target order.
These determine all the injections at once. For `bethOmegaLeast`,
the stages have no supplied well-orders. The proof asks for
`CountableChoice` to choose injections simultaneously. With actual
injections and a bound absorbing the tags, use `bethOmegaBound` directly.

[König's diagonal argument](../lib/libmath/cardinal/koenig.jhp) takes
a way of escaping each coordinate map. Applying it at coordinate $n$
to all rows tagged $n$ gives one sequence missing from the whole table.
For the beth limit, the missing entry is a binary predicate from the
next stage. This needs no excluded middle.

```jihoop check
import "@libmath/cardinal/aleph.jhp" { alephOmega }
import "@libmath/cardinal/arithmetic.jhp" { cardPow }
import "@libmath/cardinal/bernstein.jhp" { ExcludedMiddle }
import "@libmath/cardinal/beth.jhp" { bethOmega }
import "@libmath/cardinal/cantor.jhp" { CardOnto }
import "@libmath/cardinal/countable.jhp" { aleph0 }
import "@libmath/cardinal/koenig.jhp" { bethOmegaNoEnumeration }
import "@libmath/cardinal/order.jhp" { CardLT }
import "@libmath/cardinal/orderedkoenig.jhp" { alephOmegaPowLT }
import "@libmath/foundations/empty.jhp" { Empty }

theorem missingAtLimit : CardOnto(bethOmega, cardPow(bethOmega, aleph0)) -> Empty {
    bethOmegaNoEnumeration
}

theorem moreSequences(em: ExcludedMiddle)
    -> CardLT(alephOmega, cardPow(alephOmega, aleph0)) {
    alephOmegaPowLT(em)
}
```

For families with specified well-orders and excluded middle,
`koenigLT` proves the strict sum-product inequality
$\sum_i x_i < \prod_i y_i$ when each $x_i<y_i$. It uses the least
missing point in each target. `bethOmegaPowLT` gives the strict
inequality for the beth limit by the binary argument above.

## Limit and strong limit cardinals

A limit cardinal is infinite and stays above the successors of smaller
sizes. A strong limit stays above their binary powers. For a
well-orderable cardinal the second property implies the first under
excluded middle. In particular, `aleph0StrongLimit` uses the finite
power law, and `alephOmegaLimit` uses the fact that every smaller size
is strictly below some finite stage.

If the entire beth sum is well-orderable, one well-order restricts to
all its summands. In this case `bethOmegaLeastOrdered` needs no
countable choice. Given $x<\beth_\omega$, find a stage with
$x<\beth_n$. Then $2^x\le\beth_{n+1}<\beth_\omega$.

```jihoop check
import "@libmath/cardinal/arithmetic.jhp" { cardPow, cardTwo }
import "@libmath/cardinal/basic.jhp" { Cardinal }
import "@libmath/cardinal/bernstein.jhp" { ExcludedMiddle }
import "@libmath/cardinal/beth.jhp" { bethOmega }
import "@libmath/cardinal/order.jhp" { CardLT }
import "@libmath/cardinal/stronglimit.jhp" { bethOmegaStrongLimit }
import "@libmath/cardinal/successor.jhp" { WellOrderable }

theorem belowBethLimit(em: ExcludedMiddle, w: WellOrderable(bethOmega),
    x: Cardinal, h: CardLT(x, bethOmega)) -> CardLT(cardPow(cardTwo, x), bethOmega) {
    snd(bethOmegaStrongLimit(em, w))(x, h)
}
```

## Beyond the first limit

Starting at index $\alpha$, `alephAdvance(x, k)` and
`bethAdvance(x, k)` advance by $\omega^k$. Depth zero takes one step.
Depth one takes the limit of finite steps. Each further depth repeats
the preceding operation countably many times. `alephSeries(x, k, n)`
and `bethSeries(x, k, n)` give the terms before the next limit.

```jihoop check
import "@libmath/cardinal/aleph.jhp" { alephOmega }
import "@libmath/cardinal/basic.jhp" { Cardinal }
import "@libmath/cardinal/bernstein.jhp" { ExcludedMiddle }
import "@libmath/cardinal/countable.jhp" { aleph0 }
import "@libmath/cardinal/hierarchy.jhp" { alephAdvance, alephSeriesLT }
import "@libmath/cardinal/natorder.jhp" { omegaOrder }
import "@libmath/cardinal/order.jhp" { CardLT }
import "@libmath/cardinal/successor.jhp" { cardSucc, orderedSize }
import "@libmath/data/nat.jhp" { suc, zero }

theorem omegaPlusOne : Path(Cardinal,
    alephAdvance(alephOmega, zero), cardSucc(alephOmega)) { refl }

theorem omegaBeforeOmegaSquared(em: ExcludedMiddle)
    -> CardLT(alephOmega, alephAdvance(aleph0, suc(suc(zero)))) {
    alephSeriesLT(em, aleph0, suc(zero), suc(zero), orderedSize(omegaOrder))
}
```

Compose advances in order. For example, advancing by $\omega$ then
by $1$ reaches $\omega+1$. Finite compositions describe indices below
$\omega^\omega$. The library provides these operations and their
bounds. It has no general ordinal parser or decision procedure for
equality of arbitrary cardinals.

## Imports and checks

Use `@libmath/cardinal.jhp` for the collection. The following paths
are relative to `@libmath/cardinal/`.

| Module | What it provides |
| --- | --- |
| [basic.jhp](../lib/libmath/cardinal/basic.jhp), [order.jhp](../lib/libmath/cardinal/order.jhp) | Sizes, equality and comparisons |
| [laws.jhp](../lib/libmath/cardinal/laws.jhp), [power.jhp](../lib/libmath/cardinal/power.jhp), [exponent.jhp](../lib/libmath/cardinal/exponent.jhp) | Arithmetic and monotonicity |
| [finitearithmetic.jhp](../lib/libmath/cardinal/finitearithmetic.jhp), [infinity.jhp](../lib/libmath/cardinal/infinity.jhp) | Finite arithmetic, pigeonhole principle and the least infinite size |
| [countable.jhp](../lib/libmath/cardinal/countable.jhp), [sequences.jhp](../lib/libmath/cardinal/sequences.jhp) | Countability, Cantor and Baire spaces |
| [successor.jhp](../lib/libmath/cardinal/successor.jhp), [maximum.jhp](../lib/libmath/cardinal/maximum.jhp) | Successors, comparison and infinite arithmetic |
| [growth.jhp](../lib/libmath/cardinal/growth.jhp), [hypothesis.jhp](../lib/libmath/cardinal/hypothesis.jhp) | Aleph and beth sequences, CH and GCH |
| [stronglimit.jhp](../lib/libmath/cardinal/stronglimit.jhp) | Cofinal sequences, limit and strong limit cardinals |
| [hierarchy.jhp](../lib/libmath/cardinal/hierarchy.jhp), [orderedkoenig.jhp](../lib/libmath/cardinal/orderedkoenig.jhp) | Iterated limits, their bounds and König's inequality |

[Client proofs](../tests/cardinal.jhp) exercise the public operations.
[Finite checks](../tests/cardinal.py) compare the enumerations with an
independent walk and run the program on all binary squares up to side
three. [A Cubical Agda transcription](../tests/CheckCardinal.agda)
independently checks the meaning of cardinal equality, both countable
bijections and the constructive diagonal arguments through the beth
limit. [The Hartogs cross-check](../tests/CheckHartogs.agda) verifies
induction on the quotient of order codes and the contradiction obtained
by representing the quotient and all its initial segments in that same
family. See [bootstrap and testing](bootstrap.md) for the commands.
