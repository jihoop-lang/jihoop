# jihoop kernel syntax

Programs and proofs can share a `.jhp` file. A `fn` defines executable code.
A `def` or `theorem` defines a term whose type the kernel checks. Booleans,
finite records and sums from the [language guide](language.md) work in both.

## Check a proof

Flipping a switch twice should put it back where it started. Press **Check**
in the browser or save these two lines as `proof.jhp` and run
`jihoop check proof.jhp`. A proof file needs no `main`.

```jihoop check
def flip(b: Bool) -> Bool { !b }
theorem undo(b: Bool) -> Path(flip(flip(b)), b) by decide
```

`!` swaps `true` and `false`. Read `Path(flip(flip(b)), b)` as “flipping
twice gives the original value of `b`.” The compiler infers that both ends
are booleans. The full statement is `Path(Bool, flip(flip(b)), b)`.

`by decide` checks the two possible inputs. Replace `flip(flip(b))`
with `flip(b)` and check again. The error shows `left = false, right = true`.
Read the next line, `b : Bool = true`, to find the input. Starting from
`true`, a single flip gives `false`. Restore the second flip and check again.

## Return a value with its proof

Here is the same proof in steps, followed by a function that pairs its
result with the proof. Each example on this page stands on its own.

```jihoop check
def flip(b: Bool) -> Bool { !b }

theorem undo(b: Bool) -> Path(Bool, flip(flip(b)), b) by {
    cases b
    refl
}

def checked(b: Bool) -> Sigma(y: Bool, Path(Bool, flip(y), b)) {
    (flip(b), undo(b))
}

theorem example : Path(Bool, fst(checked(true)), false) { refl }
```

`checked(true)` returns a pair containing a result and a proof about it.
Use `fst` to read the result. Change `false` in the last line to `true`.
The endpoints now disagree, so `refl` fails. In `undo`, `cases b` creates
a goal for each input and `refl` compares the computed endpoints of each goal.

## Declarations and terms

| Form | Use |
| --- | --- |
| `def f(x: A) -> B { t }` | Check the body against `B`, which can mention `x`. |
| `theorem h : T by { ... }` | Construct a term of type `T` with [tactics](tactics.md). A term in braces works too. |
| `opaque h : T { t }` | Check the body and hide it during subsequent computation. |
| `[A: Type]`, `.{u}` | Declare implicit arguments and [universe parameters](cubical.md#universe-parameters). |
| `Sigma(x: A, B)` | Form a pair whose second field's type depends on its first value. |
| `(A, B, C)`, `(a, b, c)`, `p.1` | Form a product type, construct a tuple and project its second field. |
| `Path(x, y)`, `Path(A, x, y)` | Give a path in one type. Infer the type from an endpoint or write `A` explicitly. |
| `PathP(p, x, y)` | Give a [dependent path](cubical.md#writing-terms) over the changing type `p`. |
| `hit`, `mutual` | Declare [constructors and boundaries](hit.md) or define [several families](families.md) together. |

Either endpoint can supply the type. If `n` has type `UInt8`, both
`Path(0, n)` and `Path(n, 0)` check the literal as a byte. If neither
endpoint determines a type and its universe, give the type explicitly,
as in `Path(Bool -> Bool, fn x => x, fn y => y)`. Goals show the full
path so you can see which type the checker chose.

## Tuples in proofs

Write two or more components in parentheses. The zero-based field
numbers follow the parentheses. In `(a, b, c)`, field `.1` is `b`.
In `(a, (b, c))`, the same field holds the whole inner pair.

```jihoop check
def turn(p: (Int64, Bool, Int64)) -> (Int64, Bool, Int64) {
    (p.2, p.1, p.0)
}
theorem twice(p: (Int64, Bool, Int64)) -> turn(turn(p)) == p by refl
theorem inner(p: (Bool, (Int64, Bool))) -> p.1.0 == fst(snd(p)) by refl
theorem packed(p: Sigma(A: Type, A)) -> p.1 == snd(p) by refl
```

The checker interprets a tuple of types as a product type unless the
context asks for a pair of values. An annotation such as
`Sigma(A: Type, Type)` lets you store two types as data. Each product
expands into right-associated `Sigma` pairs. An explicit `Sigma` still
has two fields, `.0` and `.1`, even when its second field is another
pair. For `p: Sigma(A: Type, A)`, the type of `p.1` is `p.0`.

A concrete `def` can take and return ordinary tuples, including nested
tuples and fixed word arrays. All numbered fields must have a runtime
representation. Put a proof in the second field of an explicit `Sigma`
to erase it at runtime. The [sample rotation](../examples/proof_tuples.jhp)
uses the same definition in a theorem and a verified function.

## Use finite records and variants

Write the same record literals, field projections and constructor patterns
in a definition as in a program. Here the outer `Option` has five possible
values, one absent value and one for each of the four pairs of flags.

```jihoop check
import std.option { Option, Some, None }

struct Flags { left: bool, right: bool }

def swap(x: Flags) -> Flags { Flags { left: x.right, right: x.left } }
def update(x: Option(Flags)) -> Option(Flags) {
    match x { None => None, Some(p) => Some(swap(p)) }
}
theorem back(x: Option(Flags)) -> update(update(x)) == x by decide
```

The result type tells the checker which `None` you mean. An equality can
also supply the type from either endpoint, as in `Ok(b) == result`. Write
`Option(Flags).None` or `Result(Bool, Flags).Ok(true)` when the constructor
alone leaves a type argument open. Each pattern binds the payload fields in
order. Use `_` for a field you do not read.

Use concrete, nonrecursive types built from booleans, ordinary records
with public fields and tagged sums. The checker enumerates up to 128
complete values per type, with up to 64 fields per product and 64 runtime
words per value. A pointer, a hidden field or an overlapping layout prevents
enumeration. Each value becomes an ordinary finite constructor in the kernel
and in exported proofs. At a runtime call the compiler uses the original
record and variant layouts. Only the selected variant's payload contributes
to its logical value.

## Use a proof in a program

A `fn` can call a checked `def` and promise a property of its own result.
For example, clamp a requested index to the range of a nonempty array.

```jihoop run
def nonnegative(x: Int64) -> Int64 { if x < 0 { 0 } else { x } }

fn clamp(n: i64, x: i64) -> Sigma(i: i64, 0 <= i < n)
    requires n > 0
= if x < n { nonnegative(x) } else { n - 1 }

theorem bounded(n: Int64, x: Int64, h: n > 0) -> Fin(n) { clamp(n, x, h) }

println(clamp(2, -5), clamp(2, 100))
```

The program prints `0 1`. At a runtime call the compiler proves `n > 0`
and passes two integers. The result is one integer. Inside a proof,
`clamp(n, x, h)` takes evidence for the same precondition and returns
a pair. `fst` gives the index and `snd` proves its bounds. In the kernel
`Fin(n)` abbreviates `Sigma(i: Int64, 0 <= i < n)`. See the
[complete program](../examples/dependent_results.jhp) for a `def` that
accepts the index and [checked indexing](safety.md#check-an-index-at-the-call-site)
for a runtime slice.

When a parameter has type `Fin(n)`, pass the pair itself inside a proof.
For example, the [reverse index](../examples/dependent_indices.jhp) takes
`i: Fin(n)` and gives back another `Fin(n)`. You can pass its result
straight to a second call. Both `omega` and `by contract` can use `snd(i)`
as a premise. In ordinary code the same argument is one `i64`.

In the [finite lookup example](../examples/finite_lookup.jhp), a function
reads a fixed array with a `Fin` argument. The proof infers the
four-element instance from `xs`. Writing `get[4](xs, i)` explicitly
gives the same goal. For each possible index, `by contract` matches the selected
array word with the one in the function's certificate.

```jihoop check
fn get(comptime N: i64, xs: [N]i64, i: Fin(xs.len)) -> i64 ensures result == xs[i] = xs[i]
theorem read(xs: [4]i64, i: Fin(4)) -> get(xs, i) == xs[i] by contract
theorem third(xs: [4]i64) -> get(xs, 2) == xs[2] by contract
theorem prefix(xs: [4]i64, i: Fin(2)) -> get(xs, i) == xs[i] by contract
```

Here `2` is checked against `Fin(4)`. It gives the same pair and proof
as `(2, refl)`. This also works for a return value such as
`def second: Fin(3) { 1 }`. The numeral must fit the bound, which must
reduce to a constant. For a plain word or an unknown upper bound,
provide the pair `(i, h)` with `h: 0 <= i < n`.

In `prefix`, `get` expects `Fin(4)`. Jihoop keeps the value `fst(i)`
and uses `omega` with `snd(i)` to prove the wider bound. This works for
arguments and results when both bounds are positive constants. The new
proof is checked and appears in the trust summary. Narrowing a bound
still requires a proof.

In a `fn` result, the binder in `Sigma(y: T, P)` is local to `P`. The
body returns a `T` and the compiler must prove `P` for that value. Write
any input preconditions after the result. The property takes the place
of `ensures`. The verifier checks the function even if nobody calls it.

- For integers, fixed `i64` arrays and unsigned words, write a predicate
  from the corresponding contract language. A Boolean predicate stands
  for `Path(Bool, P, true)`. The explicit spelling works too.
- For a fixed array, `Sigma(ys: [3]i64, sorted(ys) && permutation(xs, ys))`
  also checks that each word occurs equally often in the input and output.
  Write `permutation` on its own or as a separate conjunct. In the
  [sorting example](../examples/dependent_sort.jhp), `snd(sort3(xs))(z)`
  proves the combined property for any word `z`.
- For finite functions, the property can also be a path between two
  finite values, such as `Path(Bool, y, !x)`.
- A function over words or fixed arrays can be used by name in proofs.
  `int_model(f)` and `bv_model(f)` still project the value alone, and
  `certificate(f)` gives the original certificate. For slices, use the
  [snapshot model](#array-and-slice-certificates).
- A `def` supplies both parts of a `Sigma` itself. A runtime call keeps the
  first component when the second is a path or a function returning a
  path. The [two-element sort](../examples/cubical_runtime.jhp)
  proves ordering and preservation of the inputs, then returns an ordinary
  array. See [runtime limits](cubical.md#scope-and-trust) for supported operations.

The [cubical guide](cubical.md) covers dimensions, transport, composition
and gluing. For induction, continue with [nested recursion](nested.md)
and [inductive-inductive types](inductive.md). The separate
[libmath library](https://jihoop-lang.github.io/libmath/docs/) uses these
forms to construct mathematical proofs.

## Check an implementation against a finite definition

For `i64` contracts and loop invariants see [symbolic verification](symbolic.md).

Use `verified fn` to compare a runtime function with a transparent `def`.
The parameter types in order and the result type must agree. Write
`bool` in the function and `Bool` in the specification.

```jihoop check
def invert(x: Bool) -> Bool { !x }

verified fn flip(x: bool) -> bool implements invert {
    if x { false } else { true }
}
```

Change the first branch to `true` to get
`counterexample: flip(true) expected false, got true`.
Run `jihoop check --cubical-stats examples/verified.jhp` to see both
checks in the [traffic light and Boolean example](../examples/verified.jhp).
Builds also check unused implementations before optimization.

The [verified option example](../examples/verified_option.jhp) uses
`Option(Flags)` and `Result(Flags, Fault)`. First it proves the identity and
composition laws for `map_option` with arbitrary functions on `Flags`.
Then `map_flags` calls `x |> map(swap_flags)` from `std.option`. The
compiler checks this specialization on all five inputs, including
`None`. It also checks `std.result.map_ok` with an inline callback
that swaps the packed fields and leaves errors alone.

A finite caller can use an ordinary higher-order template with a
declared result type. The checker builds a separate instance, checks
the callback and computes a complete table of results from its Core.
An existing ordinary call cannot supply this table. All preconditions
of called functions have to hold at each reachable call.

[The callback example](../examples/finite_callbacks.jhp) captures a
record and an optional record. It checks all `3 × 4 × 5 = 60` input
combinations and distinguishes `None` from `Some(None)`. Capture values
count toward the same 65,536 combinations as explicit parameters.
Addresses and effectful operations cannot enter a finite callback.

```sh
out/jihoop run examples/verified_option.jhp
out/jihoop check --trust-summary --cubical-proof out/option.jcube examples/verified_option.jhp
out/jihoop check --cubical-goals out/option.jgoals examples/verified_option.jhp
out/jihoop build jproof
out/jproof out/option.jcube out/option.jgoals
```

The first three theorems use only kernel rules. The last three depend on
`finite`. The standalone checker replays the six proofs against the
expected goals. It receives the finite models in the proofs. It never
executes the original functions.

## State and reuse a contract

Instead of naming a separate definition, write one optional `requires`
and one `ensures`. The postcondition can use `result` for the return value.
Predicates use cubical expressions. Boolean `!`, finite `==` and `!=`,
`&&`, then `||` bind in that order, strongest first.

```jihoop check
verified fn keep(b: bool, x: bool) -> bool
    requires b
    ensures result == x
{
    if b { x } else { false }
}

theorem kept(b: Bool, x: Bool) ->
    Path(Bool, if b { keep(b, x) } else { x }, x) {
    certificate(keep)(b, x)
}
```

In a proof, `keep` denotes a finite model of its body. For an equation
`ensures L == R` the certificate proves `Path(T, L, R)` pointwise.
With a guard `P`, the left endpoint becomes `if P { L } else { R }`.
For a Boolean predicate the right endpoint is `true`.
For `implements spec` the endpoints are the model and specification
applied to the same inputs. With no arguments use `certificate(f)` directly.

The [signal example](../examples/contracts.jhp) shows how a verified
caller uses a branch to establish a callee's precondition. The compiler
checks each direct Core call reached on an admitted caller input. For
ordinary callers it uses the argument values and enclosing branches to
prove the precondition. For example, a check of `p.left` before passing
the record `p` can establish a Boolean guard on that field. A write to the
record can invalidate the check. The model still evaluates every input,
including excluded ones. An empty precondition or a cycle fails verification.

## Signed integer contracts as theorems

In proofs, `i64` and `Int64` name the same signed 64-bit word type.
For a verified function on ordinary words or fixed arrays, the call
`next(n)` in a proof means `int_model(next)(n)`. For a nullary function,
`f()` denotes the value `int_model(f)`. Use the explicit model for a
function with slices or buffers, where the logical inputs differ. For
[`Fin` and `Sigma` signatures](#use-a-proof-in-a-program), the function
name preserves the pairs. The explicit model takes and returns raw values.
The [signed certificate example](../examples/signed_certificate.jhp)
includes a two-argument maximum and a guarded successor.

```jihoop check
verified fn next(n: i64) -> i64
    requires n < 9223372036854775807
    ensures result == n + 1
= n + 1

theorem successor(n: i64, safe: n < 9223372036854775807) -> next(n) == n + 1 by aesop
theorem negative: next(-2) == -1 by refl
```

For the first theorem, replace `aesop` with `?`. The checker suggests
applying the verified contract. The assumption `safe` supplies its
precondition. Removing `safe` leaves the proof incomplete.

The result of `next(n)` is an `Int64`. The expression `n + 1` has type
`MathInt`. When a theorem's `==` compares these two types, it asks for
the Boolean comparison to hold. Here this gives
`Path(Bool, int_model(next)(n) == n + 1, true)`. The explicit proof
`{ certificate(next)(n, safe) }` gives the same certificate as `by aesop`.
Explicit `Path` endpoints still need a common type.

For inputs `x` and candidate output `y`, `int_requires(f)(x)` and
`int_spec(f)(x, y)` expose the precondition and postcondition as Boolean
expressions. List multiple inputs in order. The last argument of
`certificate(f)` must prove the precondition when present. The conclusion is
`Path(Bool, int_spec(f)(x, int_model(f)(x)), true)`. Both predicates unfold,
so a theorem can spell out the comparison it needs. Without a precondition
the certificate takes just the inputs. A nullary model is a value.

A [signed predicate](../examples/verified_predicates.jhp) returns
`Bool` in the logic. For `positive(n)` with `ensures result == (n > 0)`,
`certificate(positive)(n)` proves
`Path(Bool, positive(n) == (n > 0), true)`. Use `by contract` to prove
`Path(Bool, positive(n), n >= 1)` directly. With a hypothesis
`h: positive(n)`, the tactic `omega [certificate(positive)(n)]`
can prove `n > 0`. Without the certificate, arithmetic treats the
unevaluated call as an unknown Boolean.

Literals have type `Int64` by default. `int_value(x)` embeds a word in
`MathInt`. Arithmetic with `+`, `-` and `*` performs this conversion and
returns a mathematical integer. Comparisons accept either type. The
normalizer checks up to 64 limbs of 30 bits without wraparound. Outside
its guard a model application stays unevaluated. The same holds for a
closed evaluation that exceeds 32,768 Core work units. Verification still
checks the loop invariant and termination independently of evaluation.

The signed certificate is a primitive proof tied to one verified declaration.
After symbolic verification, the compiler reconstructs and replays the
[Core verification conditions](separation.md) for the function and its
callees. It issues the proof only on successful replay and checks each use
against its exact type. This trusts the translation of Core and contracts,
the replay rules and closed Core evaluation. Calls that depend on a slice
or buffer remain neutral. Their contracts provide equations for proofs.

## Induction over signed intervals

Import [`std.verified.interval`](../lib/std/verified/interval.jhp) to
reason about every signed word in a closed interval. For a family
`P: Int64 -> Type.{u}`, give `intervalInduction` a proof of `lo <= hi`,
a value of `P(lo)` and one step from `P(i)` to `P(j)` whenever
`lo <= i && j == i + 1 && j <= hi`. The result has type `P(hi)`.
`intervalDescent` uses the same adjacent indices in the other direction.

If an increasing function starts at or above the diagonal, each step
preserves that bound.

```jihoop check
import std.verified.interval { intervalInduction }

theorem climb(f: Int64 -> Int64, lo: Int64, hi: Int64,
    valid: Path(Bool, lo <= hi, true), base: Path(Bool, lo <= f(lo), true),
    next: (i: Int64) -> (j: Int64) -> Path(Bool, lo <= i && j == i + 1 && j <= hi, true)
        -> Path(Bool, f(i) < f(j), true))
    -> Path(Bool, hi <= f(hi), true) by {
    apply intervalInduction(fn i => Path(Bool, i <= f(i), true), lo, hi, valid, base)
    intro i j edge ih
    omega only [edge, ih, next(i, j, edge)]
}
```

For the [full signed range](../examples/verified_interval.jhp), the
smallest word supplies the initial bound. Starting from the largest
word and going down gives the reverse inequality. Every strictly
increasing self-map of `Int64` therefore fixes every word. In the
[playground](https://jihoop-lang.github.io/jihoop/?example=verified_interval#playground),
allow equal neighbors. A constant function now meets the premise and
the step fails.

The library proves the induction principles using `midpoint(i, j)`,
which computes the floor of the mathematical average when `i <= j`.
For example, the midpoint of the two signed extremes is −1. A proof
covering distances up to `d` covers `2*d` by splitting at the midpoint.
Six squarings of that factor give `2^64`, enough for the greatest
distance between signed words. The checker verifies the composition
lemma before sealing it. Run `out/jihoop test interval-induction` to replay
the midpoint's Core and the cubical proofs.

## Array and slice certificates

The [rotation example](../examples/verified_rotation.jhp) uses the contract of
an executable permutation of three words. Its threefold iterate is the
identity. The inverse witnesses give an equivalence, so transporting a
vector once around a circle rotates it once.

Write `[3]i64` in both the proof and the program. The spelling
`[3]Int64` in a proof denotes the same type. You can use
`[1, 2, 3]` and `a[2]` directly. A proof accepts 1 to 32 signed words and
literal indices starting at zero. For a variable index into a fixed
array of length `n`, use `i: Fin(n)` and write `a[i]`. A smaller positive
bound works too. For example, `i: Fin(2)` selects one of the first two
words of a `[4]i64` array. In a proof, `fst(i)` alone loses the bound.
The [reversal](../examples/learn/reverse.jhp)
uses the same input in the theorem and the program.

For a grid, use a separate index for each dimension.

```jihoop check
def row(xs: [2][3]i64, i: Fin(2)) -> [3]i64 { xs[i] }
theorem corner() -> row([[1, 2, 3], [4, 5, 42]], 1)[2] == 42 by refl
theorem direct(xs: [2][3]i64, i: Fin(2), j: Fin(3)) ->
    row(xs, i)[j] == xs[i][j] by refl
```

Each row must have the same shape. The limit is 32 words across all
dimensions. In a proof, the grid uses the same row-major product as
`[6]Int64`. You can still give the flat product to a signed function
model. If both sides specify nested dimensions, their axes must agree.
The [grid example](../examples/proof_grid.jhp) also runs the definitions
and proves that swapping the two rows twice leaves the grid unchanged.

The type `[3]Int64` expands to `Sigma(x: Int64, Sigma(y: Int64, Int64))`.
The projection `a[2]` expands to `snd(snd(a))`. A singleton is just a
word, so `[x]` and `x` denote the same word. With `permutation(result, old(a))`, give `int_spec` and `certificate`
one extra word at the end. The postcondition compares the number of
occurrences of that word in the two arrays. It holds for **every** word,
including duplicates. Ordinary fixed-array guards are Booleans.
[Two ways to sort a triple](../examples/sort_equivalence.jhp) shows how
to prove two implementations agree. The minimum, maximum and mathematical
sum determine all three outputs, including repeated entries. The sum
can exceed the machine range without any runtime addition.

If all inputs are known signed words or tuples of such words, the
kernel can evaluate a verified function and its fixed-array callees.
For example, `closedTurn` in the rotation example checks transport
on three concrete words by reflexivity. The [packing example](../examples/verified_pack.jhp)
computes the exact result on the largest signed input. If even one
element is unknown, try [`by contract`](tactics.md#reuse-a-verified-function).

```jihoop check
verified fn flip(a: [2]i64) -> [2]i64
    ensures result == [a[1], a[0]]
    ensures permutation(result, old(a))
= [a[1], a[0]]

theorem computed: flip([4, -9]) == [-9, 4] by refl
theorem twice(a: [2]i64) -> flip(flip(a)) == a by contract
theorem first(a: [2]i64) -> flip(a)[0] == a[1] by {
    omega [certificate(flip)(a, 0)]
}
```

`computed` checks two given values. `twice` proves that reversing **any**
pair twice gives back the original. `first` shows how to use the same
certificate explicitly for a single component. Its `0` selects the word
to count for the permutation clause. The first clause already gives the
necessary element equations.

Each slice contributes a length `n: Int64` and a snapshot `a: Int64 -> Int64`
in place of its source argument. A raw buffer uses the snapshot in the
pointer position and keeps its explicit length argument. `int_model` returns
the function result, if present, followed by a snapshot for each writable
argument in declaration order. Multiple outputs use right-associated pairs.
The [slice examples](../examples/slice_certificates.jhp) cover copying,
addition and exchanging two writable slices.

```jihoop check
import std.verified.slices { copy }

theorem copied(n: Int64, dst: Int64 -> Int64, src: Int64 -> Int64,
    ok: int_requires(copy)(n, dst, n, src), i: Int64, safe: Path(Bool, 0 <= i && i < n, true))
    -> Path(Int64, int_model(copy)(n, dst, n, src, i), src(i)) by {
    let pos: Path(Bool, 0 <= i, true) = by { omega }
    omega [certificate(copy)(n, dst, n, src, ok, i, pos)]
}
```

For slices, `int_requires(f)(...)` is a **type**. Supply its inhabitant to
`certificate` after the inputs. The first part proves nonnegative lengths
within the target's word storage limit and any unquantified guard. For
each sorted slice, also prove `a(i) <= a(j)` whenever `0 <= i && i <= j && j < n`.
If the entry contract mentions a quantified index, its entire predicate
instead takes a proof at every nonnegative index. Pair these parts on
the right. [Binary and linear search](../examples/search_equivalence.jhp)
use the same sortedness hypothesis and prove equal insertion positions.
The [equal range example](../examples/verified_ranges.jhp) returns a
two-word array from a slice search. Its model has type
`Sigma(lo: Int64, Int64)`. The proof checks each proposed boundary
with both certificates before combining the two paths into one path
of pairs.

For a pointwise postcondition, append `i` to `int_spec` and append `i` and
a proof of `0 <= i` to `certificate`. The conclusion retains the range
test. In the example, the upper bound in `safe` lets `omega` deduce the
element equation. There is no guarantee about unobserved positions.

Snapshots describe independent logical contents. Equal contents can
occupy disjoint storage. The proof does not establish that actual
addresses are live or disjoint. The caller must provide the permissions
in the [memory contract](memory.md). The bridge requires Core VC replay.
Recursive heap predicates use a separate [structural proof](structural.md).

### Use a traversal certificate

A [checked traversal](symbolic.md#check-every-step-of-a-traversal)
proves how the accumulator changes on every step. The usual
`certificate(f)` still supplies the pointwise and arithmetic
postconditions. Use `certificate(f, traversal)` for a pair of that
proof and the full traversal history. Its type is given by
`int_spec(f, traversal)` applied to the same inputs and result.

For example, let `t = snd(certificate(count[positive], traversal)(n, a, ok))`.

* `fst(t)` is an `Int64 -> Int64` function. At cursor `i` it gives the
  number of matches in the first `i` words. Only `0 <= i <= n` matters.
* `fst(snd(t))` proves that the count starts at zero and ends at the
  returned value.
* `snd(snd(t))` describes the change for all adjacent positions
  `0 <= i`, `j == i + 1`, `j <= n`. It includes the callback domain.
  A match increments the count. A miss leaves it alone.

For a filter the last component is a pair. The extra proof locates
each match in the actual output at the prefix count and proves the
stored word equals the input. For a fold the two endpoints are the
seed and the answer, and the change is the checked reducer equation.
The independent checker reconstructs these types only after replaying
the initial state, memory accesses, branch updates and return against
the embedded Core.

The [count and filter example](../examples/count_filter.jhp) uses
[`std.verified.traversal`](../lib/std/verified/traversal.jhp) to compare
two histories at every cursor by interval induction. This identifies
the exact position of each repeated word, even on unsorted input.
The [maximum example](../examples/fold_maximum.jhp) shows that a left
fold dominates the seed and every input. The theorem `attained` returns
an index of a maximal input, or `-1` for the seed. The final theorem
compares `fold` with `fold_invariant` on nonnegative seeds. The reducers
choose opposite occurrences on ties. The library theorem `sameFold`
proves equality of the results from agreement on each possible step.

### Reuse a proof after replacing a function

Suppose a scan counts the words above a threshold in a sorted slice.
Binary search can find the first such word and subtract its position
from the length. The [count example](../examples/count_equivalence.jhp)
uses [two observations](tactics.md#compare-two-search-results) to prove
`same_count` for every sorted input, including ties and empty slices.

The scan calls `xs |> count(fn x => x > k)` from `std.slice`. The checker
infers the matching suffix and verifies it against the library loop. It
exports `k` as a signed input alongside the slice in the checked Core.
Changing `>` to `>=` violates the caller's contract for equal keys.

Name the old count `m` and the new count `n`. With a path between them,
[`std.verified.transport`](../lib/std/verified/transport.jhp) lets callers
reuse data or evidence whose type depends on the old count.

```jihoop check
import std.verified.transport { reindex, castFin, castFinValue }

theorem reuse(m: Int64, n: Int64, same: Path(Int64, m, n), P: Int64 -> Type, old: P(m))
    -> P(n) { reindex(same, P, old) }

theorem rank(m: Int64, n: Int64, same: Path(Int64, m, n), r: Fin(m))
    -> fst(castFin(same, r)) == fst(r) { castFinValue(same, r) }
```

`reindex(same, P, old)` is `transport(path i => P(same(i)), old)`.
For a rank, `castFin` moves the bound proof and keeps the numerical
index. If the count is zero, the caller cannot supply a rank in the
first place.

* `reindexApply(same, P, f)` compares reusing `f(m)` with applying the
  dependent function `f` to `n`.
* `reindexRoundTrip(same, P, old)` proves that returning along the
  reversed path recovers the original value.
* `reindexEquiv(same, P)` packages both directions and their inverse
  laws as `Equiv(P(m), P(n))`.

The example exports six theorems. Replay them against the expected goals.

```sh
out/jihoop build jproof --offline
out/jihoop check --cubical-proof out/count.jcube examples/count_equivalence.jhp
out/jihoop check --cubical-goals out/count.jgoals examples/count_equivalence.jhp
out/jproof out/count.jcube out/count.jgoals
```

### Sorted output and equal keys

[Insertion sort](structural.md#using-the-sorted-snapshot-in-a-theorem)
provides a sorted snapshot and a permutation of the original positions.
The [sort and search function](../lib/std/verified/matches.jhp) exposes
the same information via `certificate(sort_equal_range, stable)`.
For any two live indices in order, the following theorem compares the
values in the updated slice.

```jihoop check
import std.verified.matches { sort_equal_range }

theorem ordered(n: Int64, a: Int64 -> Int64, key: Int64,
    ok: int_requires(sort_equal_range)(n, a, key),
    i: Int64, j: Int64, live: Path(Bool, 0 <= i && i <= j && j < n, true))
    -> Path(Bool, snd(int_model(sort_equal_range)(n, a, key))(i)
        <= snd(int_model(sort_equal_range)(n, a, key))(j), true) {
    let c = certificate(sort_equal_range, stable)(n, a, key, ok)
    fst(snd(fst(c)))(i, j, live)
}
```

Here `fst(fst(c))` gives the ordinary pointwise postcondition.
`snd(fst(c))` pairs the order proof with the permutation and its inverse.
`snd(c)` proves that equal input keys retain their relative order under
that same permutation. The [original positions example](../examples/verified_locations.jhp)
uses these facts to relate a scan of the input to the returned interval.
The [comparison example](../examples/verified_agreement.jhp) uses
`stableView(c)` and [uniqueness of stable positions](structural.md#why-a-stable-sort-has-unique-positions)
to prove the same indices and values for two distinct models.

## Unsigned words in proofs

`u8`, `u16`, `u32` and `u64` are distinct discrete types.
You can also spell them `UInt8`, `UInt16`, `UInt32` and `UInt64`.
Arithmetic wraps after each operation. Use a literal suffix such as
`0xffffu16` to fix the width or let the expected unsigned type supply it.
Cast with `x as u32`. An unsuffixed literal by itself still defaults to
`Int64` within its signed range. A quotient with zero divisor stays
neutral. A verified program must rule out evaluation of such a division.

In `wrapped`, the expected `UInt8` reaches the inner addition, so
`255 + 1` wraps to zero before division. In `widened` the suffix keeps
the calculation at 16 bits until the final cast.

```jihoop check
theorem wrapped : Path(UInt8, (255 + 1) / 2, 0) by refl
theorem widened : Path(UInt8, ((255u16 + 1) / 2) as u8, 128) by refl
```

Shift counts have their own width. In `x << (1 + 2)` the count defaults
to `UInt64` even when `x` has type `UInt8`.

For a [verified unsigned function](symbolic.md) with a plain result,
`f(x)` in a proof means `bv_model(f)(x)`. A `Sigma` result also exposes
its proof through `snd`. `bv_requires(f)` is its Boolean guard, and
`bv_spec(f)` checks the postcondition with one extra argument for the
candidate result. `certificate(f)` takes the inputs and, when there is
a guard, a path from that guard to `true`.

```jihoop check
verified fn pred(x: u8) -> u8 requires x > 0 ensures result == x - 1 { x - 1 }

theorem law(x: u8, ok: Path(Bool, bv_requires(pred)(x), true))
    -> Path(Bool, bv_spec(pred)(x, bv_model(pred)(x)), true) {
    certificate(pred)(x, ok)
}

theorem restore(x: u8, ok: Path(Bool, x > 0, true))
    -> pred(x) + 1 == x by {
    bv_decide [certificate(pred)(x, ok)]
}
```

Closed calls reduce only after checking the guard. An open call needs
its certificate for the postcondition. In the [byte loop](../examples/bitvector_paths.jhp),
two such laws prove that a pair of implementations are inverses. Glue
then turns the equivalence into a loop in the universe. Transporting 255
around it computes 0. The standalone `--bv-proof` checks the program
contracts. The cubical kernel checks the path and the use of the contracts.

## Finite projections of integer functions

Run `jihoop check examples/verified_quantifiers.jhp` to check the
[bit flip theorem](../examples/verified_quantifiers.jhp). For a verified
`f` of type `i64 -> i64`, choose a finite `T` with 1 to 32 values.
The values represent consecutive integers starting at zero. Constructors
follow declaration order. In a product, the first field varies fastest.
For example, `Option(Bool)` represents 0, 1 and 2 by `None`, `Some(false)`
and `Some(true)`. The compiler checks the original symbolic contract first.
Every tag must satisfy the precondition and its Core result must be a tag
of the same type. Direct calls to other verified scalar integer functions
can use intermediate values outside that range. Each call shares the
evaluation budget and checks its own guard and postcondition.

- `int_model(f, T)` maps each input tag to the evaluated output tag.
- `int_spec(f, T)(x, y)` evaluates the postcondition at input x and candidate
  output y. It can distinguish multiple allowed outputs.
- `certificate(f, T)(x)` proves
  `Path(Bool, int_spec(f, T)(x, int_model(f, T)(x)), true)`.

For zero to eight scalar inputs, one type sets the domain of every input
and the result. Alternatively, list all the input types in order followed
by the result type. For example, the [adder](../examples/verified_composition.jhp)
uses `int_model(add_bits, Bool, Bool, Sum)` to return one of three tags.
Pass the same types to `int_spec` and `certificate`. A nullary model is
a value. The product of all tag counts, including the result, must not
exceed 32,768. The usual work limits can be reached earlier.

The kernel rechecks a `decide` proof over the finite tables. Core evaluation
and translation of the postcondition into a table remain trusted. Only the
chosen tags are covered by this theorem. The full symbolic verification
still runs even when the theorem mentions just one tag.

## Limits and trust

The following limits apply to verification by finite enumeration.
The [symbolic verifiers](symbolic.md) have separate limits.

- Use up to 64 concrete parameters over booleans,
  [finite records and sums](#use-finite-records-and-variants).
  The input product must contain 1 to 65,536
  tuples. A function with no parameters has one tuple.
- Core may use constants, slot copies, fixed local field access, equality, inequality, labels,
  branches, returns and direct calls to verified functions. Unverified
  calls and pointer operations fail even in dead branches. All inputs
  share one million Core evaluation units per function. Kernel work and
  term depth limits also apply. Exhaustion stops compilation.
- The compiler checks the table of Core results as a finite match,
  generates a proof with `decide` and checks the proof again without
  tactics. The proof concerns the model. It trusts Core lowering,
  evaluation, call checks and the translation to the model and goal.
  Optimization and machine code are outside this guarantee. No external
  solver or runtime contract checks are needed.

## Audit a theorem's dependencies

```sh
out/jihoop check --trust-summary examples/verified_rotation.jhp
out/jihoop check --trust examples/verified_rotation.jhp
out/jihoop check --deny-trust integer --deny-trust finite examples/gluing.jhp
```

The first command reports `omega,integer,vc` for `period`. The proof
that transport around the circle acts by the same rotation also uses
`hit,glue`. Use `--trust` for the source locations and a shortest route to
each dependency. Both reports go to standard error. Repeat `--deny-trust`
to fail on any of the listed rules, even through imports. A policy also
fails if the entry module has no top-level `theorem`.

| Rule | What the checker used |
| --- | --- |
| `opaque` | A definition whose body was checked before sealing |
| `hit` | An inductive declaration, including all members of a mutual group |
| `glue` | `Glue`, `glue` or `unglue`, including systems of faces |
| `ring`, `linarith`, `omega`, `nlinarith` | The corresponding arithmetic proof rule |
| `finite` | A verified finite Core function |
| `bits` | A verified unsigned word program and its model |
| `bv_decide` | A bit-vector decision proof |
| `integer` | A verified integer function, including direct callees |
| `tags` | A finite projection of an integer function |
| `vc` | The signed model, guard, specification or certificate backed by VC replay |

The audit starts from the type and checked body of each entry theorem.
It follows references before normalization erases them, including unused
local bindings, module arguments and replayed tactic results. Searches
that tried and discarded a candidate contribute no dependency. An
unreferenced declaration still has to type check. `none` means none of
the listed rules were needed. The ordinary type checker, reduction
rules and compiler still form the basis of the report. Use the independent
checker below to replay supported normal forms.

## Independent cubical replay

Export the entry module's theorems and check them with the standalone
`jproof` executable. For example, replay the six proofs in
[path induction](../examples/path_induction.jhp).

```sh
out/jihoop build jproof --offline
out/jihoop check --cubical-proof out/paths.jcube examples/path_induction.jhp
out/jihoop check --cubical-goals out/paths.jgoals examples/path_induction.jhp
out/jproof out/paths.jcube out/paths.jgoals
out/jproof out/paths.jcube --show
```

Cubical names keep their exact [Unicode spelling](language.md). Each
exported theorem, opaque declaration, type and constructor name must fit
in 256 UTF-8 bytes. The same spellings appear in the expected goals.
For embedded [VC](separation.md) and [bit-vector](symbolic.md) programs,
the function names in those formats must use ASCII.

`JCUBE 1` pairs each theorem's name and universe parameter count with
a normalized type and proof. Transparent dependencies are inlined.
The [checker](../proof/cubical.jhp) reconstructs scopes, substitutions,
universe maxima, dependent functions and pairs, finite cases, paths,
dimension expressions and compositions. It compares both endpoints of
each line, checks every side against its base and checks whole lines on
overlaps. Each finite record or sum has an `enum` table with up to 128
complete values. For instance, `Option(Bool)` has the three entries
`None_0`, `Some_false_1` and `Some_true_2`. Two declarations with the same
number of values still have distinct types. Name collisions between
tables prevent export. For a [Glue system](../examples/gluing.jhp)
the checker derives both inverse laws from the local and global types,
checks each forward image and compares the local equivalences and
values on overlaps. The checker loads no
Jihoop compiler modules and runs no tactics.

A finite case may return a function, a pair or a path. A projection such
as `fst(choose[Sigma(x: Bool, Bool)](b, (true, false), (false, true)))`
needs the result type of the choice. The exporter can write
`as sigma bool bool case ...`. The checker verifies the annotation is a
type and checks both branches against it, even for a closed scrutinee.

For an `opaque` dependency, `sealed` records the name, level count,
closed type and normalized body in both files. The reader verifies the
body before assigning a `ref` number. Later terms use that number and
their universe arguments. They cannot unfold the body. Even identical
definitions in different modules have distinct numbers. A module family
shares one number across instances and passes the module arguments
explicitly. Up to 1,024 declarations can be sealed in one file.
The depth limit of 192 applies to each type or body separately. For
example, 200 sealed functions can each call the previous one. A single
body with 200 nested calls still exceeds the limit. The exporter also
checks each higher inductive family and constructor type separately.

Opacity controls computation. **The exported files include the body.**
Use `--deny-trust opaque` to reject a dependency before export. To
inspect the function used by [proof search](../examples/proof_search.jhp),
run the following commands.

```sh
out/jihoop check --cubical-proof out/search.jcube examples/proof_search.jhp
out/jihoop check --cubical-goals out/search.jgoals examples/proof_search.jhp
out/jproof out/search.jcube --show
out/jproof out/search.jcube out/search.jgoals
```

When a substitution exposes a structured type, `jproof` computes its
composition. For a dependent function it fills the input backwards.
For a dependent pair the entire first-component filler determines the
type of the second component. For a path the endpoints supply two more
sides. `out/jihoop test cube-kan` compares these computations against
[compiler normal forms](../tests/kan_replay.jhp) by replacing the proof
with a single unexpanded box and retaining the original statement.

A box of types has a base `A` and sides `E(j)` starting at `A`.
The checker validates each side and checks that the value being projected
belongs to the box. Its `cap` is a value in `A`. On an active face this
projection transports backwards along the entire line `E`. With no sides
it returns the input. To cross a varying box the checker projects the
start and the prescribed sides, composes in the base, then fills back up
the target edge. A face that spans the entire movement requires a square.
See [the full square](../tests/universe_replay.jhp) and `out/jihoop test cube-universe cube-cap`.
Keep `hcomp` distinct from `comp` even at an open type. In `fixedBox`
and `movingBox`, fixing the last dimension reveals a parameterized
inductive type. Only `comp` performs a parameter transport there.
This also lets the [Stored constructor](../tests/parameter_transport.jhp)
move a field `y: F(x)` together with `F` and `x`.

For the [circle, sphere and suspension](../examples/inductive_replay.jhp),
both files include the `hit` declarations, including the exact boundaries
of the generating paths and squares. The reader checks the family and each
constructor before making it available. Only earlier declarations can occur
in a header. A recursive field must be a direct occurrence or a path with
faces given by earlier recursive fields. Its parameters and universe
arguments are fixed, while its indices can vary. The reader checks field
sizes against the declared universe and specializes level maxima
simultaneously. It accepts up to 128 families in total and 128 constructors
per block.

```sh
out/jihoop check --cubical-proof out/sphere.jcube examples/inductive_replay.jhp
out/jihoop check --cubical-goals out/sphere.jgoals examples/inductive_replay.jhp
out/jproof out/sphere.jcube out/sphere.jgoals
```

A `rec` term supplies a result independent of the subject. An `ind` term
can depend on the subject. The reader checks the motive under the
indices and the subject, then derives each method's binders from the
constructor signature. It inserts an induction hypothesis after each
recursive field. For a [recursive path or square](../examples/higher_fields.jhp)
the hypothesis maps the entire field into the motive. Each generating
face is checked with its other dimensions still free. This catches a
loop along an edge even when the four corners agree. Specializing a
subject to a constructor computes its method, as in [natural number
induction](../examples/equations.jhp).

In the [two-color example](../examples/mutual_induction.jhp), `warm` ends
at `red(sky)`. The point `sky` belongs to the second family. The `mutual`
section gives all the `member` headers first, then numbers the constructors
of both colors together in dependency order. Each `cell` names its owner.
A `multi` elimination supplies one `rec` or `ind` motive per member, then
one method per constructor in that same order. The checker verifies the
shared parameters and universe levels and checks the faces of both colors,
even if the subject only has one color. A loop in either family prevents
the discrete computation rule for the whole block.

```sh
out/jihoop check --cubical-proof out/colors.jcube examples/mutual_induction.jhp
out/jihoop check --cubical-goals out/colors.jgoals examples/mutual_induction.jhp
out/jproof out/colors.jcube out/colors.jgoals
```

For a [W-type](w-types.md), the reader derives a branch hypothesis from the
`pi` binders of the field. It checks each domain for occurrences of any
member of the block or a previous recursive field. Under each binder the
reader applies the field to a fresh variable and specializes the motive
at the resulting indices. Method boundaries apply the local hypothesis
to the same arguments. In the [transport example](../examples/branch_transport.jhp)
the reader uses cubical composition in a varying function type. This
transports branch arguments backwards through the domain.

For [nested induction](../examples/nested_induction.jhp), `nest 0 0`
starts at the tree in block 0. The same traversal can start at a forest
with `nest 0 1`. The checker derives the container applications from the
signatures in constructor order, numbering inner applications first.
It verifies the original parameter types, fields, indices and generating
faces. It then checks the motives for the block and its containers,
followed by the container methods and finally the block methods.
An ordinary case split needs no auxiliary methods. See
[nested recursion](nested.md) for the restrictions on containers.

An [inductive index](inductive.md) contributes its image immediately
after the index in the motive. The checker reconstructs these binders
from the headers. In a constructor, the image can use local hypotheses
and earlier methods. An ordinary index still cannot depend on recursion.

In [TwoTurns](../examples/inductive_boxes.jhp) the lower edge of the
square composes the generating loop with itself. To check a method on
that edge, `jproof` maps the base and sides of the box. A `rec` method
uses a homogeneous composition of their images. An `ind` method uses a
dependent composition whose type follows the original filler. A closed
family such as the natural numbers can have a discrete computation
rule. The checker derives it from all of the constructors. Adding a
generating loop prevents that reduction.

The [transport examples](../examples/inductive_transport.jhp) use
`htrans` to change parameters and `icoe` to change indices at fixed
parameters. Each carries a type under a fresh dimension, an input in the
starting fiber and an extent in the outer context. The family must stay
constant along the whole line on every active face of that extent.
Identical endpoints alone do not suffice. On such a face the transport
returns its input. In `Mark` the index type is independent of the
parameter, so the two changes happen separately. In `Graph` the index
itself lives over a path of types.

To compute a dependent composition in an inductive family, `jproof`
moves the base to the target fiber. A side at `r` moves along the remaining
line `i => A(r | i)`, keeping its value at `r = i1`. The results form a
homogeneous box. Eliminating an index coercion composes in the motive
over the prefix `j => A(i & j)`. In the [slide example](../examples/indexed_slide.jhp)
one endpoint of a generating path is itself a transported point. The
reader checks both the index movement and the outer box before accepting
the method. Run `out/jihoop test cube-moving-boxes cube-slide cube-slide-errors`
to compare compact expressions with the exported endpoints.

For a point constructor the checker moves fields in declaration order.
Later field types can use the earlier fillers. A recursive point moves
structurally and a recursive path moves with both of its endpoints.
If the resulting index differs from the one requested, the checker
fills a square in the index types and moves the constructor along the
remaining edge. The [parameter tests](../tests/parameter_transport.jhp)
include a third index that is a path between the first two. Run
`out/jihoop test cube-parameters` to check each reduction against the
compiler's endpoint and reject a swapped or missing field.

For a higher constructor the checker reapplies each path coordinate
after moving the fields. A face built from those fields directly can
already agree with the new constructor. A face that uses a parameter,
a recursive path application, a box or a coercion may need a correction.
The checker derives this from the signature and fills the gap using the
remaining transport on each face. For indexed cells it also corrects the
indices. In [the cell tests](../tests/cell_transport.jhp) the constructor
`cube` starts and ends at the same disk. `out/jihoop test cube-cell-moves`
computes all six faces and rejects a reversal of the cube even though
it preserves its endpoints.

The [integer paths example](../examples/integer_paths.jhp) uses a path of signed
words to compare two scores with a mathematical integer. The checker
keeps `int64` and `mathint` distinct. In the file `i64 -2` is a signed
word, `integer -2` a mathematical integer and `embed` converts a word to
a mathematical integer. `arith` takes two mathematical integers and adds,
subtracts, multiplies or compares them. The reader recomputes closed
operations, including any exposed by substitution at path endpoints.
A magnitude exceeding 64 limbs of 30 bits stops replay. The limit
applies to computed constants and leaves variables of type `MathInt`
unbounded.

```sh
out/jihoop check --cubical-proof out/integers.jcube examples/integer_paths.jhp
out/jihoop check --cubical-goals out/integers.jgoals examples/integer_paths.jhp
out/jproof out/integers.jcube out/integers.jgoals
```

For [polynomial paths](../examples/polynomial_paths.jhp), a `ring`
proof supplies just the path it claims. The checker type-checks it,
recomputes the difference of the two polynomials and checks that every
coefficient vanishes. Repeated applications such as `f(x)` share an
atom only when they are definitionally equal. The rule also accepts
Boolean assertions of equality and denials of disequality. It preserves
the original path endpoints. One proof can have 64 distinct atoms,
1,024 terms per polynomial, 16,384 monomial products and exponents up
to 65,535.

```sh
out/jihoop check --cubical-proof out/scores.jcube examples/polynomial_paths.jhp
out/jihoop check --cubical-goals out/scores.jgoals examples/polynomial_paths.jhp
out/jproof out/scores.jcube out/scores.jgoals
```

The [recursive and iterative byte counts](../examples/verified_recursion.jhp)
agree even on inputs that exceed the evaluation budget. Their proof
uses both program receipts as premises of `linarith`. The checker verifies
each premise and reconstructs the negated implication from the typed
paths. `omega` can also split Boolean cases. Each distinct nonconstant
monomial contributes one of at most 32 integer variables. Only a direct
`embed` of an `Int64` gets the machine bounds. In particular the product
of two signed words may exceed the range of a word.

A `linear` proof names its path and up to 64 premise types and proofs.
The separate `arithmetic` section contains the corresponding refutations
in checking order. A `split` selects an actual disjunction and both
branches must close. Each `close` combines rows with positive weights
and replays the same integer rounding and cuts as a JVC proof. A proof
can use up to 256 branches. Missing and surplus evidence both fail.
The reviewed goals omit these branch instructions.

A shared subproof may need evidence only on its first check in a given
context. The producer and reader therefore assign the same internal
term numbers, including when several theorems share a file. Temporary
row selections and failed product searches consume the producer's
budget without changing which subproofs replay can reuse.

For a Boolean combination of integer comparisons, `linear shared`
checks both arms and then simplifies equal branches and repeated tests.
For example, in `if b { b } else { false }` the first arm is true on
its branch. The resulting arithmetic rows mention `b` once. The reader
also supports the earlier `linear` encoding with both copies, preserving
its row indices and required splits.

The optional `choices` after `linear` or `linear shared` allows a
nondependent integer value to split on an integer comparison. The
checker reconstructs the two guarded operands from the typed terms.
If two pending splits use the same checked comparison, both must take
the same branch. Each side still requires a refutation. Earlier proofs
without `choices` keep the conditional value as a single atom.

```sh
out/jihoop check --cubical-proof out/count.jcube examples/verified_recursion.jhp
out/jihoop check --cubical-goals out/count.jgoals examples/verified_recursion.jhp
out/jproof out/count.jcube out/count.jgoals
```

In the [arithmetic example](../examples/arithmetic.jhp), `boundSquare`
uses both bounds on `x` to prove `x * x <= 7 * x`. For a `positive`
refutation the checker can multiply two inequalities from the current
branch, here `x >= 0` and `7 - x >= 0`. It also reconstructs squares
from identical factors, monomials with even exponents and the identities
for `(x + y)²` and `(x - y)²`. Only products with all monomials already
represented are used. For one round of pairwise products each branch
uses up to 12 affine factors with at most eight terms each and an
absolute coefficient sum at most 8,192, including the constant.
The same checked integer weights must then close the branch.

```sh
out/jihoop check --cubical-proof out/arithmetic.jcube examples/arithmetic.jhp
out/jihoop check --cubical-goals out/arithmetic.jgoals examples/arithmetic.jhp
out/jproof out/arithmetic.jcube out/arithmetic.jgoals
```

A signed [quotient and remainder](../examples/verified_division.jhp)
illustrates how a theorem uses a verified function. The certificate
contains one length-delimited `signed` section with the `JVC 1` graph of
the selected functions and their callees. The checker replays each
obligation and retains the exact Core through `end-core` in the goals.
It keeps the code even when a closed call reduced during compilation.
Changing a proof of the same obligations leaves the goals unchanged.

`icall 0` applies function 0 to signed word arguments. A multiword result
is a right-associated product. The checker derives the type of
`ireceipt 0` from the argument slots, their entry values, the result
projections and the checked postcondition. A declared guard adds a proof
argument. For closed [scalar](../examples/signed_certificate.jhp)
and [fixed-array calls](../examples/verified_rotation.jhp), the checker
evaluates the Core and checks every guard and result in mathematical
integers. This includes nested calls. An unmet guard, a buffer or
slice dependency, more than 32,768 units of execution
work or recursion beyond depth 128 leaves the call neutral. A receipt
still applies to admitted inputs even if evaluation would take longer.
Signed and unsigned specializations share a limit of 2,048 closed calls.

In a signed JVC function the optional `boolean` line declares a single
Boolean result with scalar word inputs. On every return `jproof` checks
both `0 <= result` and `result <= 1` on the Core word, even for
`ensures true`. Only the postcondition interprets the result slot as a
predicate. For a call, replay proves the guard and checks both possible
answers against the postcondition. A graph with explicit layouts records
one such result and one input as `layout bool word`.

```sh
out/jihoop check --theorem splitWord --cubical-proof out/split.jcube examples/verified_division.jhp
out/jihoop check --theorem splitWord --cubical-goals out/split.jgoals examples/verified_division.jhp
out/jproof out/split.jcube out/split.jgoals
```

A fixed array is a right-associated product of signed words. In
[three-word rotation](../examples/verified_rotation.jhp), the line
`layout array 3 array 3` lists the result first, then the input. The checker
verifies that the groups exhaust the exact JVC slots in order and retains
these lines in the goals. A one-element array has the type `Int64`.
A closed call flattens each tuple into the declared slots and returns
all result words in order. The checker compares multiplicities against
the original array before copying the result back to the caller. This
costs an extra `n*n` work units for a permutation of length `n`. A row
or array field can start inside an input group. The JVC offset and
result width must select a range wholly within that group.

The [sorting comparison](../examples/sort_equivalence.jhp) combines two
receipts. For `permutation`, each receipt quantifies over an arbitrary
word and counts all equal positions in the input and output. This
preserves duplicates. The checker also reconstructs `at_index` and
`search_result` one position at a time. A result of −1 for a search
requires a miss at every position.

```sh
out/jihoop check --cubical-proof out/sorting.jcube examples/sort_equivalence.jhp
out/jihoop check --cubical-goals out/sorting.jgoals examples/sort_equivalence.jhp
out/jproof out/sorting.jcube out/sorting.jgoals
```

For [copy, addition and exchange](../examples/slice_certificates.jhp),
`jproof` reads the checked JVC buffer declarations. A `slice` group
binds a length and a lookup function. A `buffer` group binds only the
lookup, with a separate length argument. The line `layout unit slice slice`
can describe both `copy` and `swap`. Neither returns a scalar. The checked
write permissions determine whether there is one output snapshot or two.
Changes to the output leave the entry snapshots for `old` intact.

The checker reconstructs each length bound from the JVC target word size.
It checks entry conditions against the input snapshots, including the
ordering proof needed by the [search comparison](../examples/search_equivalence.jhp).
A quantified condition ranges over one shared nonnegative `Int64` index.
Each range guard still uses its own length. A receipt for an empty slice
can thus be applied at index zero without revealing any element.
Snapshot calls stay neutral. The storage and disjointness obligations of
a running program remain with its caller.

```sh
out/jihoop check --cubical-proof out/slices.jcube examples/slice_certificates.jhp
out/jihoop check --cubical-goals out/slices.jgoals examples/slice_certificates.jhp
out/jproof out/slices.jcube out/slices.jgoals
```

For a [stable sort](structural.md#preserve-the-order-of-equal-keys),
`stable_permutation 0` requires the insertion proof to justify a strict
comparison at each swap of adjacent elements. For a wrapper,
`stable_call 0` requires a verified stable sort of the whole buffer on
each return path. The checker rejects other writes to the buffer.
It reconstructs the position maps and the tie-order claim together in
one `ireceipt`. The wrapper's snapshot stays opaque, so use this receipt
to reason about its own output.

For [unsigned word laws](../examples/word_laws.jhp), `jproof` reconstructs
each operand width, checks the type and proof of every premise, then
runs the bit-vector decision procedure on the resulting implication.
In a certificate, `uint 16` denotes `UInt16`, `word 16 42` is the literal 42
and `decide` carries a path and a list of premise types with their proofs.
The reader assigns neutral inputs by conversion. A dropped guard can expose
division by zero. A file can contain up to 2,048 word decisions, with a
combined limit of 48 million decision-diagram operations.

```sh
out/jihoop check --cubical-proof out/words.jcube examples/word_laws.jhp
out/jihoop check --cubical-goals out/words.jgoals examples/word_laws.jhp
out/jproof out/words.jcube out/words.jgoals
```

For [paths through verified programs](../examples/bitvector_paths.jhp),
both files retain a length-delimited `JBV 1` graph. It includes all
word programs needed by the selected theorems, even when a closed
transport has already reduced to a constant. The `guards` line records
whether each contract declares a precondition, including an explicit
`requires true`. After checking the Core and contracts, `jproof` derives
the type of `receipt 0` from function 0. Each `call 0` takes that
function's declared arguments. A closed call computes only when the
guard holds. Otherwise it stays neutral. Up to 2,048 closed calls can
share the replay work budget with word decisions.

```sh
out/jihoop check --theorem agree --cubical-proof out/agree.jcube examples/bitvector_paths.jhp
out/jihoop check --theorem agree --cubical-goals out/agree.jgoals examples/bitvector_paths.jhp
out/jproof out/agree.jcube out/agree.jgoals
```

In the [indexed slide playground](https://jihoop-lang.github.io/jihoop/?example=indexed_slide#playground),
select `read` and reverse the slide. At `i0` the result is now `t` where
the constructor requires `s`. Restore the slide and download both files.
Run `jproof indexed_slide.jcube indexed_slide.jgoals` in the download
directory. Editing the text hides both links, even if the edit type checks.
In [word laws](https://jihoop-lang.github.io/jihoop/?example=word_laws#playground),
ignore the high byte to see two different words with the same low byte.

A program can also run and offer proofs. In [mutual termination](https://jihoop-lang.github.io/jihoop/?example=verified_halves#playground),
expand **Exported theorems and their rules**. The `partition` theorem
uses `omega,integer,vc`. Give both calls the same rank to see why the first
call fails to decrease at `n = 0`. Restore the second rank, then run
`jproof verified_halves.jcube verified_halves.jgoals` on the downloads.
Only entry theorems appear in the files. The source outline also includes
theorems declared inside modules. In [nested induction](https://jihoop-lang.github.io/jihoop/?example=nested_induction#playground),
swapping the two hypotheses shows where a tree is required and a forest
was supplied.

**Keep a trusted copy of the goals.** Checking a proof alone establishes the
statements it carries. A separate `JGOALS 1` file fixes their names, order,
universe parameters and types byte for byte. Establish that these goals
express the intended claim when reviewing the specification. Generating
both files with the same compiler still trusts its translation of the
statements. `--show` prints the goals after a successful replay. In its
prefix notation `v 0` denotes the nearest ordinary binder if the nearest
binder is ordinary. `d 0` denotes the nearest binder when it is a dimension.
Both kinds of binder count toward the index. For example, `pi bool path
bool v 0 v 0` represents `(x: Bool) -> Path(Bool, x, x)`.

A long expression can name a repeated part with `save 7 term` and
refer to it later with `use 7`. For example, `path bool save 7 true use 7`
has the same endpoints as `path bool true true`. Each complete expression
gets its own labels from 0 to 16,383. Labels in one proof cannot occur
in the statement of another theorem. Forward, cyclic and duplicate
definitions are rejected. A plain `use` needs the same number and kinds
of binders for an open expression. A closed expression can move freely.

`rename` copies an open expression into a different scope. For example,
the proof below builds `(x, fn y => x)`. The saved `v 0` refers to `x`.
Under the second lambda, `y` is nearest, so the index of `x` is now 1.

```text
JCUBE 1
theorem keep 0
type pi bool sigma bool pi bool bool
proof lam pair save 0 v 0 lam rename 0 1
end 1
```

After the label, list one target index for each distinct free index in
the saved syntax, nearest first. The targets must be strictly increasing
and preserve binder kinds. A binder local to the expression stays local.
Even dimensions absorbed by a meet and variables in discarded branches
count. The reader checks nesting and binder limits at the expanded depth
and checks the new syntax against the domains and faces at its use.

When both the syntax and the expected type are closed, the reader can
check them in the empty context. More generally, it can drop a suffix
of binders unused by both, retaining the restrictions on older dimensions.
It shifts the checked result back into the original context. For example,
an expression mentioning only `x` in `fn x => fn y => ...` can be checked
under `x` alone if its expected type also omits `y`. Files with sequential
linear arithmetic witnesses retain their original checking order.

A cached inference requires identical domains, face assumptions,
universes and signature. The checker still
compares each requested type. An introduction checked against an expected
type can reuse the judgment only at that same type.

Suppose two inductions on natural numbers use the same motive and
the same zero and successor cases. When these parts and the family
are closed, the checker can check them once in the empty context.
Sharing requires the same family with its parameters, the same
elimination mode and traversal slot, and the same universe and
declaration environment. The checker still infers each subject,
instantiates the motive at its actual indices and applies the methods
to that subject. An open method, for example one returning an outer
variable, is checked in its local context.

Use a matching `jproof` for files with `rename`. Older files using only
`save` and `use` remain readable. The goals file preserves the exact
spelling of labels and indices in statements.
A compiler update can change the positions and numbers of these labels,
even if the theorem is unchanged. Keep approved goals with their proof
and review any differences before approving a new export.

By default export requires a supported normal form for every entry theorem.
Use `--theorem associative` with either export option on
[`cubical_automation.jhp`](../examples/cubical_automation.jhp) to select
just the associativity proof. The same selection applies to trust reports
and policies. The whole file is still checked. An imported name or a
misspelled entry name fails the selection.

If a normal form cannot be represented, export fails. This applies
to sealed bodies as well. The checker never treats an unchecked term
as an axiom.
The checker bounds input at 8 MiB, 1,024 theorems, 32 level parameters
per theorem, 60 simultaneous binders, 128 sides per box and 192 nested
input nodes. The independent reader has a budget of 500,000 allocations
for proof data and four million work steps. Even without `save`, the
reader can store repeated syntax once. For example, two eliminations
can share a list of constructor methods. The reader parses each branch
in its own scope and compares the entire list before sharing it. A
change in the final method still needs a fresh check, even if that
constructor does not occur in the input value. It keeps checked
normal forms in a separate table. It can reuse a substitution at the
same binder depth, with the same argument and face restriction. Two
shifts by the same distance can share a result when they affect
exactly the same free indices. When two successive shifts keep the
same local binders, their distances add. For example, introducing
three unused arguments and then removing one moves an outer reference
by two. A local path axis stays fixed. The checker still validates
each scope and checks that a removed index is absent. For a call `f(x, y, h)` with
`h : P(x, y)`, it checks `x` and `y` in order, specializes `P` for
the third argument, then substitutes the checked arguments into the
result together. This avoids building a copy of a large result after
each argument. If a result must reduce to expose the next function
type, it performs the pending substitutions first. If a result mentions
just one argument and that argument is a variable, the checker can
rename it directly. For instance, a result that depends only on
`y` can reuse this renaming for several choices of `x` and `h`.
Local binders stay in scope and an interval axis is never treated
as an ordinary variable.
When substitution only renumbers the faces of a box, the checker can
reuse unchanged sides. Each new argument is still restricted to the
appropriate face. Substitution that can split or merge faces rebuilds
the system and checks that coincident sides agree.

Resource exhaustion stops replay. This checks typed
statements and proofs. Executable Core has its own
[verification conditions](separation.md).
