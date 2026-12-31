# Proof tactics

A `by` block starts with a goal, the type of the term you need to
construct. Each step either supplies that term or breaks the goal into
smaller ones. For example, to prove that negating a boolean twice gives
the original value, name the input and check both possible values.

$$
\forall x : \mathrm{Bool},\qquad \neg(\neg x) = x
$$

```jihoop check
theorem twice : (x: Bool) -> Path(Bool, !(!x), x) by {
    intro x
    cases x
    refl
}

theorem twiceAsTerm : (x: Bool) -> Path(Bool, !(!x), x) {
    fn x => if x { refl } else { refl }
}

theorem twiceAutomatically(x: Bool) -> Path(!(!x), x) by decide
```

All three declarations prove the same statement. In the last one, the
parameter already names `x`, [`Path` infers its type](kernel.md#declarations-and-terms)
and `decide` checks both inputs. Try changing `!(!x)` to `!x` in that line.

Save any example on this page as `demo.jhp` and run `jihoop check demo.jhp`.
From a source checkout, try `out/jihoop run examples/tactics.jhp` after `./bootstrap/stage1`.

Remove `refl` from `twice` and check again. At the closing brace the
compiler prints the first unfinished goal and the locals in scope.

```text
  x : Bool = true
  goal: Path(Bool, true, true)
```

## Ask for the next proof step

Start a new `demo.jhp` with just these two lines. Put `?` where you would
write the proof step.

```text
def flip(b: Bool) -> Bool { !b }
theorem twice(b: Bool) -> Path(flip(flip(b)), b) by ?
```

Run `jihoop check demo.jhp`. The checker stops at `?`, shows the goal and
the local `b : Bool`, and suggests `by decide`. Replace `?` with `decide`
and check again. Both `false` and `true` pass. Try removing one `flip`
to see a failing input.

Look for `Path(Bool, !(!b), b)` in the goal. The checker has unfolded
the two calls to `flip`. Goals also show `&&` and `||` directly.

With the [language server](compiler.md#language-server), hover over `?`
to see the goal and open **Quick Fix** to try the suggestion.
The editor checks a copy with your unsaved changes and offers the edit
only if the entire file passes. With just one `flip`, `decide` finds a
counterexample, so you can still read the hint but there is no edit to apply.

Inside a block, `by { intro x; ? }` asks about the goal after introducing
`x`. The checker can suggest `refl` for matching endpoints, `assumption`
for a local proof or `exact?` for a matching lemma. If a verified contract
leaves a precondition to prove, try the suggested `aesop` to use your
assumptions. Suggestions are
bounded and a suggested tactic can still fail. A standalone `?` always
leaves an error, even when a proof is available. The checker requires a
completed proof before exporting a certificate.

Replace each tactic below with `?`. The checker can suggest `ring` for
integer polynomials, `omega` for integer conditions and `bv_decide` for
unsigned words. It skips any of these rules you disabled with `--deny-trust`.

```jihoop check
theorem twice(x: MathInt) -> 2 * x == x + x by ring
theorem bound(x: MathInt, h: x < 4) -> x <= 3 by omega
theorem byte(x: UInt8) -> 0 <= x by bv_decide
```

## Reuse a verified function

A ticket number goes up by one at the door and again at the seat. What
can we say after both steps? Give `next` a contract and use `by contract`
to prove the result for every allowed starting number.

```jihoop check
verified fn next(n: i64) -> i64
    requires n < 100
    ensures result == n + 1
= n + 1

theorem twice(n: Int64, room: n < 99) -> next(next(n)) == n + 2 by contract
```

Try changing `n < 99` to `n < 100`. The first call still fits, but if
`n` is 99 the second call would receive 100. The checker shows the
precondition it could not prove. You can replace `contract` with `?`
to ask for a tactic.

`contract` collects up to eight distinct visible signed calls, including
fixed arrays, slices and buffers. It proves guards from the inside out and reuses the
checked `certificate` of each call. For [an array](kernel.md) it splits
the goal with `ext` and checks each component with `omega`. If a permutation
clause needs a word to count, it uses zero. Each proof uses the usual
arithmetic limits and trust rules. For a different count or an
extra premise, write `omega [certificate(...)(...)]` inside a tactic block.

A goal like `Path(Int64, flip(a)[0], a[2])` asks you to show that the
first output word equals the last input word. Fixed arrays use the same
brackets here as in the theorem. A large repeated expression may end in
`...`. This shortens the display only.

For a large array lookup, `contract` can split the `Fin` coordinates
automatically. A function contract may describe one flat offset while
the theorem reads a row and then a column. Checking each cell separately
avoids comparing every possible offset with every pair of coordinates.

```jihoop check
fn cell(xs: [5][6]i64, i: Fin(xs.len), j: Fin(xs[i].len)) -> i64
    ensures result == xs[i][j] = xs[i][j]

theorem access(xs: [5][6]i64, i: Fin(5), j: Fin(6)) ->
    cell(xs, i, j) == xs[i][j] by contract
```

This shortcut applies to one direct word lookup with only the index
bounds as preconditions. It considers at most 32 combinations of visible
indices. Each branch still checks the call and its certificate.

### Use a slice contract at a read

The [copy function](../lib/std/verified/slices.jhp) promises equality
at every live position. Supply the length and the entry snapshots to
`int_model`. The final `i` reads the updated destination.

```jihoop check
import std.verified.slices { copy }

theorem copied(n: Int64, dst: Int64 -> Int64, src: Int64 -> Int64,
    ok: int_requires(copy)(n, dst, n, src), i: Int64, live: 0 <= i < n)
    -> int_model(copy)(n, dst, n, src, i) == src(i) by contract
```

The tactic uses a local proof of `int_requires` for the same inputs. It
can also prove arithmetic guards, including valid lengths, with `omega`.
For sortedness or quantified input conditions, provide the full guard
as a hypothesis or a local `let`. See [addition and exchange](../examples/slice_certificates.jhp).

For a pointwise contract, the tactic collects up to four distinct
indices per call from reads of its input or output snapshots in the goal.
It first obtains the contract at zero, even when the slice is empty.
That gives access to unconditional facts such as the result bounds.
At each read it proves that the index is nonnegative. The resulting
equation still has a range test. Try removing `i < n` above to see why
a read past the end is unconstrained.

### Compare two search results

Two [searches for the first word at least `k`](../examples/search_equivalence.jhp)
return the same position. If the positions differed, the word at the
smaller one would have to be both below `k` and at least `k`. For an
equality between two pointwise models on the same arguments, `by contract`
tries both results as indices when each contract gives a nonnegative
lower bound.

Choose the indices yourself with `contract at [i, j]`. This list replaces
the inferred reads for every pointwise model. Here the upper bound alone
suffices. If it came before the lower bound, its word would be both
greater than `k` and less than `k`.

```jihoop check
import std.verified.ranges { lower_bound, upper_bound }

theorem ordered(n: Int64, a: Int64 -> Int64, k: Int64, ok: int_requires(lower_bound)(n, a, k))
    -> int_model(lower_bound)(n, a, k) <= int_model(upper_bound)(n, a, k) by {
    contract at [int_model(upper_bound)(n, a, k)]
}
```

Each index must be an `Int64`. A verified call in the list contributes
its own guard and counts toward the eight-call limit. The
[count comparison](../examples/count_equivalence.jhp) uses
`contract at [cut(n, x), cut(n, y)]` to compare a scan with binary
search. The tactic proves both subtractions fit before using the
resulting positions. See also the [two endpoints of a range](../examples/verified_ranges.jhp).

## Inspect goals and search for lemmas

In the [search example](../examples/proof_search.jhp), line 13 needs a
path between two applications. The checker suggests `apply mapped(x, y)`
and shows one remaining goal. On the next line, `exact h` closes it.

```sh
out/jihoop check --goals examples/proof_search.jhp
out/jihoop check --goal-at 13:5 examples/proof_search.jhp
out/jihoop check --goal-at 14:6 examples/dependent_congruence.jhp
printf '14:5\nall\n' | out/jihoop check --incremental --goal-at 13:5 examples/proof_search.jhp
```

`--goals` shows the context, target and up to six suggestions before each
tactic in the entry module. A shared step after `cases` has a separate
context for every branch. Positions use one-based lines and byte columns.
In an incremental session, send a position or `all` on a line to select
the next view. A blank line keeps the selection. Unchanged files reuse
saved proof states. Insert `trace_state` in a block to inspect a single
goal even without command-line options.

The [record example](../examples/dependent_congruence.jhp) shows how
one argument depends on two earlier proofs. At line 14 the terminal
and editor hover both show
`goal: PathP(path i => Data(key(i), schema(i)), u, v)`.
The bound dimension connects the key and schema at each point of the
path. A named family appears as `PathP(P, x, y)` and a fixed one as
`Path(A, x, y)`.

`exact?` tries a complete term. `apply?` can also leave a trailing list
of premises for subsequent tactics. Search checks at most 256 local
assumptions and already checked visible declarations, including qualified
imports. It uses first-order matching on up to 16 parameters and tries
the default universe levels. A printed term may be abbreviated.
The selected application goes through the same replay as an explicit proof.
Use `exact` or `apply` to select a specific lemma.

Search also considers `certificate(f)` for a verified finite function or
a signed model whose certificate has already been checked. In this example
`apply?` finds `certificate(next)(n)`. Its precondition becomes a goal and
`exact?` selects `safe`. Run `jihoop check --goals examples/signed_certificate.jhp`
to inspect the selected terms.

```jihoop check
verified fn next(n: i64) -> i64
    requires n < 9223372036854775807
    ensures result == n + 1
{
    n + 1
}

theorem successor(n: Int64, safe: Path(Bool, int_requires(next)(n), true))
    -> Path(Bool, int_model(next)(n) == n + 1, true) by {
    apply?
    exact?
}
```

## Multi-step proof search

`aesop` looks for a complete proof. It can introduce arguments, apply
several lemmas in succession, build dependent pairs and use projections.
For a dependent pair it checks each proposed witness against the second
goal before committing to it. The same search works for a path of
dependent pairs. Both component types can vary. If the second path
requires a different first path, `aesop` can try another candidate.

```jihoop check
theorem compose(A: Type, B: Type, C: Type) -> (A -> B) -> (B -> C) -> A -> C by {
    aesop
}

theorem witnessed(A: Type, P: A -> Type, x: A, h: P(x), other: A)
    -> Sigma(y: A, P(y)) by {
    aesop
}
```

In `witnessed`, choosing `other` would require a proof of `P(other)`.
Search goes back and selects `x`, so `h` finishes the proof. The
[worked example](../examples/automated_search.jhp) also combines two
lemmas and a chain of local paths.

Use `aesop [lemma, f(x), fst(pair)]` to supply checked expressions.
Among candidates with the same number of open premises, search tries
these hints in order before local and global declarations. Use
`aesop only [...]` to disable automatic lookup of global declarations,
including constructors and certificates. Local hypotheses, introductions,
projections, finite case splits and built-in path reasoning remain available.

```jihoop check
theorem bridge(A: Type, x: A, y: A, z: A, h: Sigma(p: Path(A, y, x), Path(A, y, z)))
    -> Path(A, x, z) by {
    aesop only [fst(h), snd(h)]
}
```

The first projected path runs backwards. Search reverses it and follows
the second path to `z`. The [retraction example](../examples/hinted_search.jhp)
combines a mapped path with two instances of an inverse law. Each hint
must have an inferable type, even if unused. Only the selected expressions
appear in the replayed proof and its trust report.

Search can use checked constructors and certificates, including their
premises. It can split a relevant finite variable with up to 16 values
when no local variable depends on it. It accepts up to 24 explicit hints
and checks up to 24 candidates per goal, with a depth of 12 and a budget
of 256 goal and witness attempts.
Each proposal goes through ordinary proof replay. A failed search leaves
the theorem unproved. Use `apply?` for a single step followed by manual
proofs of the remaining premises.

## Blocks and subgoals

When one tactic name closes the whole declaration, you can write
`by refl`, `by decide` or `by assumption`. This also works with solvers
such as `by ring` and `by omega`. Keep the braces for arguments
(`by { exact h }`), several steps, and proofs inside expressions.

Use `by { ... }` as the body of a `def`, `theorem` or `opaque`, or inside
an expression with an expected type. Give a `let` binding a type if its
value is a tactic block. Separate steps with newlines or semicolons.
Each step works on the first pending goal. Braces around a subproof
require it to finish exactly one goal.

```jihoop check
theorem choose(A: Type, x: A) -> Sigma(y: A, Path(A, x, y)) by {
    split
    { exact x }
    { refl }
}

theorem applyTwice(A: Type, f: A -> A) -> A -> A by {
    intro x
    let first: A = by { apply f; exact x }
    apply f
    assumption
}
```

In `choose`, the first goal is `A`. Choosing `x` makes the second goal
`Path(A, x, x)`. The whole proof can also be written `by { exists x; refl }`.
In `applyTwice`, `assumption` selects `first`, the newest visible local
of type `A`.

| Step | Effect |
| --- | --- |
| `intro x y` | Introduce one argument per name. At a path goal the name denotes a dimension and both endpoints are checked. |
| `exact t` | Check an ordinary cubical expression against the goal. |
| `assumption` | Use the most recent visible local with a definitionally equal type. |
| `refl` or `rfl` | Check that the path family is constant and the endpoints agree by computation. |
| `let x: T = t` | Name an intermediate result for the rest of the current proof. The annotation is optional when `t` has an inferable type. |
| `apply f` | Supply missing function arguments as subgoals in order, stopping once the result has the goal type. |
| `split` or `constructor` | Prove the two fields of a `Sigma` in order. |
| `exists t` | Use `t` as the first field and continue with the second. |

For a bare lemma, `apply` tries to infer bracketed parameters from its
conclusion. You can supply a partial application like `apply equiv(f, g)`
or give the parameters explicitly with `apply equiv[A, B](f, g)`.
Ordinary arguments are checked in order, so a witness can determine
the type of the next argument.

## Case analysis and induction

For a variable `i: Fin(n)` with a constant bound from 1 to 32, `cases i`
runs the remaining steps once for each value of `fst(i)` in the goal.
This also specializes array reads such as `xs[i]`.

```jihoop check
theorem choose(i: Fin(3)) ->
    (if fst(i) == 0 { 0 } else { if fst(i) == 1 { 1 } else { 2 } }) == fst(i) by {
    cases i
    refl
}
```

The tactic splits the range in halves. Each branch uses `omega` with
`snd(i)` and the comparisons along that branch to prove the index value.
Transport applies the proof at that value to the original goal. The
other assumptions keep their original types. To examine both coordinates
of a grid, write `by { cases i; cases j; contract }`. This checks a proof
for each cell, so the number of branches multiplies.

On `Bool`, [finite records and sums](kernel.md#use-finite-records-and-variants),
`cases x` runs the rest of the current block separately for each value.
Use `{ cases x; refl }` to keep the split inside one subgoal. For a sum,
explicit patterns like `Some(p) => { decide }` bind each payload and
let you give a different proof for each constructor. This also supports the `return` clauses
and induction hypotheses of [higher inductive matches](hit.md).

```jihoop check
hit Nat { zero: Nat, suc(n: Nat): Nat }

def plusNat(a: Nat, b: Nat) -> Nat {
    match a { zero => b, suc(_) with (k) => suc(k) }
}

theorem zeroOnRight(n: Nat) -> Path(Nat, plusNat(n, zero), n) by {
    cases n {
        zero => { refl }
        suc(k) with (ih) => { rw ih; refl }
    }
}
```

In the successor branch, `ih` proves `Path(Nat, plusNat(k, zero), k)`.
Rewriting under `suc` makes both endpoints `suc(k)`. The ordinary
match checker checks coverage, dependent arguments and any higher
constructor boundaries. Split a variable before introducing arguments
whose types depend on it.

`decide` introduces finite inputs, tries `refl` and splits finite
variables that still occur in the equation. It stops at the first
branch it cannot close. The [traffic light example](../examples/tactics.jhp)
uses it to verify a three-step cycle. Change the theorem to two steps
to see the input `Amber` and the unequal endpoints `Green` and `Amber`.
The number of cases can grow exponentially. The usual
[checker limits](cubical.md#scope-and-trust) apply.

`decide` also handles the same `Fin` projections as `cases`. It uses
`omega` when splitting a bounded index. This example checks all six
entries of a table against its transpose.

```jihoop check
theorem table(i: Fin(2), j: Fin(3)) ->
    [[1,2,3],[4,5,6]][i][j] == [[1,4],[2,5],[3,6]][j][i] by decide
```

Replace the `5` in the first table with `9`. The diagnostic shows
`i : Fin(2) = 1` and `j : Fin(3) = 1` with `left = 9, right = 5`.
If a symbolic endpoint remains open, you see the remaining goal.

### Structural induction

`induction t` builds the patterns and induction hypotheses of an ordinary
match on a local variable. Give one focused block per constructor in
declaration order, or write a common script to run in every branch.

```jihoop check
hit Tree { leaf: Tree, fork(l: Tree, r: Tree): Tree }

def mirror(t: Tree) -> Tree by {
    induction t
    { exact leaf }
    { exact fork(ih2, ih) }
}

theorem mirrorTwice(t: Tree) -> Path(Tree, mirror(mirror(t)), t) by { induction t }
```

At `fork(l, r)`, the two recursive calls are `ih` and `ih2`. In the proof
of `mirrorTwice` they prove the two smaller equations. When `induction t`
ends the block, it runs the bounded `cubical` tactic in each method.
Here reflexivity solves the leaf and congruence combines the two paths
at a fork. The independent checker replays the resulting proof terms.

If automatic search cannot solve a method, give one block per constructor
or write a common script. A partial list of blocks is an error.
The common script consumes the rest of the current block. Use
`{ induction t; simp }` to keep it inside one subgoal.

Fields keep their declared names. The checker introduces a hypothesis
for each recursive field (`ih`, `ih2`, …) and a dimension for each path
layer (`i`, `i2`, …). It appends underscores to avoid capturing names.
Add `trace_state` to see the actual context. All methods must agree on
the open faces, as in the [torus and truncation example](../examples/induction_cells.jhp).

The tactic also handles finite types, nested folds and indexed families
at distinct variable indices. It generalizes local variables whose types
depend on the subject or its indices, including indirect dependencies.
Use `induction t generalizing n` to let recursive calls take a different
accumulator, as in [counting leaves](../examples/structural_induction.jhp).
List several names with spaces. The hypotheses take arguments in context
order. For a single fixed or computed index, the tactic can infer a
checked return clause as in [indexed families](families.md).
For repeated indices or dependent simultaneous induction, supply
the motives with `cases ... return`.

To name the patterns yourself, use `cases t generalizing n { ... }`
with a tactic block for each constructor. The same convention works
in a term-level [`match`](families.md#change-an-accumulator-in-a-match).

### Paths between constructors

Use `injection p with h1 h2` to extract field paths when both endpoints
start with the same constructor. Give one name per field in declaration
order. The parameters of the type are already fixed. Use `_` to skip a
field. For different constructors, `discriminate p` closes the goal.

```jihoop check
hit Chain(A: Type) { empty: Chain(A), link(x: A, xs: Chain(A)): Chain(A) }

theorem tails(A: Type, x: A, y: A, xs: Chain(A), ys: Chain(A),
    p: Path(Chain(A), link(A, x, xs), link(A, y, ys))) -> Path(Chain(A), xs, ys) by {
    injection p with _ rest
    exact rest
}

theorem conflict(A: Type, x: A, xs: Chain(A), p: Path(Chain(A), empty(A), link(A, x, xs)),
    C: Type) -> C by {
    discriminate p
}
```

Both tactics require a path in a fixed type. They work on nonindexed
inductive types whose whole declaration has only point constructors,
including mutually recursive types. A higher cell can identify two
constructors or relate their fields, so these tactics skip such types.
`discriminate` also works with distinct tags of a finite type.

Fields can depend on earlier ones. The generated match collects all the
fields in one dependent tuple, then projects a path for each field.
Here `values` lies over the particular path `keys`. Add `trace_state`
after `injection` to see `values : PathP(path i => F(keys(i)), a, b)`
while the earlier name is visible.

```jihoop check
hit Entry(K: Type, F: K -> Type) { store(k: K, v: F(k)): Entry(K, F) }

theorem fields(K: Type, F: K -> Type, x: K, y: K, a: F(x), b: F(y),
    p: Path(Entry(K, F), store(K, F, x, a), store(K, F, y, b)))
    -> Sigma(q: Path(K, x, y), PathP(path i => F(q(i)), a, b)) by {
    injection p with keys values
    exact (keys, values)
}
```

The projected paths work with `rw` and `simp`. For distinct constructors
the proof matches the first one to `C -> C` and every other one to
`C`, then transports the identity function along `p`.

`aesop` can use these arguments on its own. After ordinary search fails,
it looks through up to four constructor layers, with 32 temporary
bindings and at most 64 constructors in one declaration. Only the paths
it uses remain in the proof. The [prefix example](../examples/constructor_paths.jhp)
proves that removing a common prefix preserves equality with two steps,
`induction prefix` and `aesop only []`.

## Paths

```jihoop check
theorem meet(A: Type, x: A, y: A, z: A, p: Path(A, x, y), q: Path(A, z, y))
    -> Path(A, x, z) by {
    trans y
    { exact p }
    { symm; exact q }
}

theorem pointwise(A: Type, B: A -> Type, f: (x: A) -> B(x), g: (x: A) -> B(x),
    h: (x: A) -> Path(B(x), f(x), g(x))) -> Path((x: A) -> B(x), f, g) by {
    funext x
    exact h(x)
}
```

- `trans y` splits a path in a fixed type at `y`. It composes the two
  paths with the same box as [`concat`](https://github.com/jihoop-lang/libmath/blob/main/foundations/cubical.jhp).
- For `PathP(P, x, y)`, use `trans a at i0` to first prove
  `Path(P(i0), x, a)`, then `PathP(P, a, y)`. Use `trans b at i1`
  for `PathP(P, x, b)` followed by `Path(P(i1), b, y)`. The first form
  changes the left endpoint of the section and the second changes the right.
- `symm` reverses the goal. For `PathP` it also reverses the family.
- `funext x` turns a path of functions into a pointwise path at a fresh
  argument `x`. The domain must be fixed. The codomain may depend on
  the argument and the path dimension.
- `funext (x, y, p)` handles an argument whose type changes along `P`.
  It introduces `x: P(i0)`, `y: P(i1)` and `p: PathP(P, x, y)`.
  Parentheses group one argument. Use `funext x y` for two fixed arguments
  or `funext x (u, v, p)` to mix the two forms.

```jihoop check
theorem sections.{u, v}(A: Type.{u}, B: Type.{u}, P: Path(Type.{u}, A, B),
    F: A -> Type.{v}, G: B -> Type.{v}, Q: PathP(path i => P(i) -> Type.{v}, F, G),
    f: (x: A) -> F(x), g: (y: B) -> G(y),
    h: (x: A) -> (y: B) -> (s: PathP(P, x, y)) -> PathP(path i => Q(i, s(i)), f(x), g(y)))
    -> PathP(path i => (z: P(i)) -> Q(i, z), f, g) by {
    funext (x, y, p)
    exact h(x, y, p)
}
```

Here the pointwise goal follows `Q(i, p(i))` from `f(x)` to `g(y)`.
`ext (x, y, p)` introduces the same variables. On a moving domain, `ext`
alone leaves the whole pointwise statement, so `ext; exact h` also works.
`aesop` and `cubical` can search for that statement. The proof fills a
square of arguments, then transports the result back along its diagonal
when the codomain depends on the argument.

## Path induction and extensionality

For `p: Path(A, x, y)`, use `path_induction p` to fix `x` and prove
the case `y = x`, `p = refl`. A motive can mention both `y` and `p`.

```jihoop check
theorem based(A: Type, x: A, P: (y: A) -> Path(A, x, y) -> Type,
    z: P(x, refl), y: A, p: Path(A, x, y)) -> P(y, p) by {
    path_induction p
    exact z
}

theorem forward(A: Type, F: A -> Type, x: A, y: A, p: Path(A, x, y), z: F(x))
    -> F(y) by {
    path_induction <- p
    exact z
}
```

The first proof transports `z` along
`path i => P(p(i), path j => p(i & j))`. The reverse form fixes `y` and
moves `x`. In `forward` this also changes the type of `z` to `F(y)`.
The tactic abstracts over dependent locals before transport and introduces
them again with their original names. The moving endpoint must be a variable
that does not occur in the fixed endpoint or in the path's type family.
In particular, this rule cannot collapse an arbitrary loop to `refl`.

Path induction preserves the result family of a [finite match](cubical.md)
as its subject moves along the path. Here `canonical` returns a function.
At the fixed endpoint `true` it sends any loop to `refl`, so the base
case of `normalize` compares `refl` with itself.

```jihoop check
def canonical(b: Bool) -> Path(Bool, b, true) -> Path(Bool, b, true) {
    match b { false => fn p => p, true => fn _ => refl }
}

theorem normalize(b: Bool, p: Path(Bool, b, true))
    -> Path(Path(Bool, b, true), canonical(b, p), p) by {
    path_induction <- p
    refl
}
```

For `p: PathP(P, x, y)`, the endpoints can have different types. With `x`
fixed, `path_induction p` replaces `y` by `transport(P, x)` and `p` by
the section `fill(i => P(i), x, {})`. With `y` fixed, `path_induction <- p`
fills along the reversed family and reverses the resulting section so it
still follows `P`.

```jihoop check
theorem sectionJ.{u, v}(A: Type.{u}, B: Type.{u}, P: Path(Type.{u}, A, B), x: A,
    M: (y: B) -> PathP(P, x, y) -> Type.{v}, z: M(transport(P, x), fill(i => P(i), x, {})),
    y: B, p: PathP(P, x, y)) -> M(y, p) by {
    path_induction p
    exact z
}

theorem sectionBack.{u, v}(A: Type.{u}, B: Type.{u}, P: Path(Type.{u}, A, B), y: B,
    M: (x: A) -> PathP(P, x, y) -> Type.{v},
    z: M(transport(path i => P(~i), y), path i => fill(j => P(~j), y, {})(~i)),
    x: A, p: PathP(P, x, y)) -> M(x, p) by {
    path_induction <- p
    exact z
}
```

In `sectionJ` the section at stage `t` has value
`comp(k => P(i & (t | k)), p(i & t), { i = i0 => x, t = i1 => p(i) })`
at `i`. At `t = i0` this computes to the filler. At `t = i1` the second
side returns `p(i)`. Transport along the resulting path of types proves
the original goal. See [the explicit terms](../tests/section_induction.jhp)
for both directions.

`ext` chooses a pointwise proof according to the type of the endpoints.

- Between functions, `ext x` works like `funext x`.
- Between dependent pairs, first prove a path between the first projections.
  The second goal follows that path in the family of second components.
  With `ext h` the first proof is available as `h` in the second goal.
- Between paths, `ext j` asks for a path between their values at dimension
  `j`. The checker also checks the two lateral edges of the assembled square.

```jihoop check
theorem triangle(A: Type, x: A, y: A, p: Path(A, x, y))
    -> PathP(path i => Path(A, x, p(i)), refl, p) by {
    ext j
    exact path i => p(i & j)
}
```

For a dependent pair and a unit law for path composition, run
`jihoop check examples/path_induction.jhp`.

## Automatic path proofs

`cubical` introduces arguments, tries reflexivity and visible local
proofs, and looks for chains of paths. For a varying family it can
join paths in the first fiber, a section along the given family and
paths in the last fiber. It can reverse any link, including a section
along the reversed family. `aesop` also uses this search.

```jihoop check
theorem mapChain(A: Type, B: Type, f: A -> B, x: A, y: A, z: A,
    p: Path(A, x, y), q: Path(A, z, y)) -> Path(B, f(x), f(z)) by {
    cubical
}

theorem movePoint(A: Type, B: Type, P: Path(Type, A, B), x: A)
    -> PathP(P, x, transport(P, x)) by {
    cubical
}
```

The first proof lifts the chain from `x` to `z` through `f`. The second
fills the composition that defines transport. In the next proof the
chain visits `z` twice, once in each fiber. Omitting `middle` would
leave just a path in `A`, which need not follow `P`.

```jihoop check
theorem overLoop(A: Type, P: Path(Type, A, A), x: A, y: A, z: A,
    l: Path(A, x, z), middle: PathP(P, z, z), r: Path(A, z, y))
    -> PathP(P, x, y) by {
    cubical
}
```

The tactic also tries projections, extensionality and segments of a
path. It explores at most 64 endpoints, eight edges per chain and
twelve recursive steps. Visits to the same point in the initial and
final fibers count separately when the family varies.

For composition defined by the box used by `trans`, the tactic can
construct squares for both unit laws, inverse, cancellation and
associativity. These squares are ordinary path and composition terms.
Replay checks their boundaries and overlaps. Run
`jihoop check examples/cubical_automation.jhp` for these laws and a
transport calculation along Glue.

### Congruence closure

Use `cc` when the goal is a path in a fixed type and several local
equations interact. It follows paths in either direction. When both
the function and its argument change, it can lift their paths together
and then use another equation at the result.

```jihoop check
theorem lookup(A: Type, B: Type, x: A, y: A, f: A -> B, g: A -> B, saved: B,
    inputs: Path(A, x, y), readers: Path(A -> B, f, g), hit: Path(B, saved, g(y)))
    -> Path(B, f(x), saved) by {
    cc
}

theorem cancel(A: Type, B: Type, f: A -> B, g: B -> A,
    undo: (x: A) -> Path(A, g(f(x)), x), x: A, y: A, p: Path(B, f(x), f(y)))
    -> Path(A, x, y) by {
    cc only [undo(x), p, undo(y)]
}
```

`cc [undo(x), undo(y)]` adds these equations to the local paths.
`cc only [...]` selects the entire list of equations, so the second
proof lists `p` as well. Each listed expression must have an inferable
path type with a fixed family. `aesop` can also try congruence closure
on up to four goals during a search.

The graph contains typed subterms of the goal and the equations. It
supports applications, path evaluation at the same dimension, pairs,
projections and point constructors of nonindexed types. An argument
that determines a later type must stay fixed. An equality of outputs
does not imply an equality of inputs, and parallel paths can differ.
Use `cubical` or transport when a family varies.

Search considers up to 24 hints, 80 equations, 160 terms and 65,536
comparisons. It shares repeated subproofs in at most 96 generated
bindings. The ordinary checker replays the resulting path, including
every composition boundary. The [cache example](../examples/congruence_closure.jhp)
combines two projections of a shared reader result and a normalization
step that can be repeated without changing the output.

You can lift paths through integer expressions, comparisons, unsigned
word operations, casts and finite matches with a fixed result type.

```jihoop check
theorem sameThreshold(A: Type, x: A, y: A, inputs: Path(A, x, y),
    read: A -> Int64, limit: MathInt)
    -> Path(Bool, read(x) + 1 < limit, read(y) + 1 < limit) by {
    cc
}
```

Here `cc` applies the same operations at every point of `inputs`.
The proof needs no arithmetic decision rule. A signed input goes
through `int_value` to produce a mathematical integer. A cast or a
function is used only in the forward direction. An unsigned shift
retains the width of its count as well as the width of its value.
For two calls to the same `int_model` or `bv_model`, a path between
inputs yields a path between outputs. To use the postcondition of a
guarded function, supply its certificate and a proof of the guard.

### Combining congruence and integer reasoning

Use `grind` when arithmetic depends on a path through a function or a
projection. Here the two inequalities force the keys to agree. Applying
`read` to that path lets the proof use the bound at the other key.

```jihoop check
theorem orderedRead(x: Int64, y: Int64, read: Int64 -> MathInt,
    order: Path(Bool, x <= y && y <= x, true), m: MathInt, upper: Path(Bool, read(x) <= m, true))
    -> Path(Bool, read(y) < m + 1, true) by {
    grind
}
```

`grind` uses local paths in fixed types. `grind [p, fst(bounds)]`
adds explicit proofs and `grind only [p, fst(bounds)]` selects the
entire list. The same search limits as `cc` apply. Each arithmetic step
accepts up to 64 premises, including paths produced by congruence.

The tactic tries `cc` first. It can then use `omega` to prove equality
of integers from an asserted equality, a refuted disequality or two
opposite bounds. A true conjunction supplies both claims. A true
disjunction alone does not supply either. Congruence runs again with
those paths, and `omega` can use the resulting numerical equations to
finish an arithmetic goal. The proof works for any `read` without
assuming monotonicity or injectivity.

When a function takes `MathInt`, `grind` can also prove a path between
its arguments with `ring`. This works even in an empty proof context.

```jihoop check
theorem sameIndex(A: Type, read: MathInt -> A, x: MathInt, y: MathInt)
    -> Path(A, read((x + y) * (x + y)), read(x * x + 2 * x * y + y * y)) by {
    grind only []
}
```

This search skips arguments with more than 64 arithmetic nodes or
more than 64 summands before collecting like terms. The usual
coefficient, variable and product limits apply. For larger identities,
prove an index equality separately and supply it to `grind`.
`--deny-trust ring` rejects a proof using this normalization. An
existing path between the arguments takes priority.

The [worked examples](../examples/grind.jhp) include a guarded call
with `certificate(next)(read(y), safe)`. The guard must hold at that
input. `--deny-trust omega` rejects a proof that used arithmetic even
if the final goal concerns an abstract type. A direct congruence proof
passes that check.

### Dependent paths and transport

Let `P: Path(Type, A, B)`, `x: A` and `y: B`. Both `cubical` and `aesop`
can pass between `PathP(P, x, y)` and `Path(B, transport(P, x), y)`.
One direction transports the remainder of the section at each point.
The other follows the canonical filler and then the given path in `B`.
The checker compares the family at an open dimension, so using a
different path from `A` to `B` can invalidate the proof.

```jihoop check
theorem over(A: Type, B: Type, P: Path(Type, A, B), x: A, y: B, h: Path(B, transport(P, x), y))
    -> PathP(P, x, y) by {
    cubical
}

theorem commute(A: Type, F: A -> Type, f: (z: A) -> F(z), x: A, y: A, p: Path(A, x, y))
    -> Path(F(y), transport(path i => F(p(i)), f(x)), f(y)) by {
    cubical
}
```

For `commute`, the tactic first finds the dependent path
`path i => f(p(i))`. See [transport automation](../examples/transport_automation.jhp)
for a round trip that also changes the parameter and index of an
inductive family.

## Rewriting

Given `p: Path(A, x, y)`, `rw p` changes a goal `T(x)` to `T(y)`.
Use `rw <- p` for the opposite direction. A rewrite leaves the new
goal for the next tactic, even when `refl` suffices.

```jihoop check
theorem cancel(A: Type, f: A -> A, g: A -> A,
    undo: (a: A) -> Path(A, g(f(a)), a),
    y: A, z: A, p: Path(A, f(y), f(z))) -> Path(A, y, z) by {
    rw <- undo(y)
    rw p
    exact undo(z)
}

def move(A: Type, F: A -> Type, x: A, y: A, p: Path(A, x, y), v: F(x))
    -> F(y) by {
    rw <- p via z => F(z)
    exact v
}
```

The first rewrite in `cancel` expands `y` to `g(f(y))`. The second changes
`f(y)` to `f(z)`. The last step closes the goal with `undo(z)`.

Automatic rewriting looks for all matching endpoints in the normalized
goal. It can reconstruct common forms such as function applications,
projections, constructors, finite matches, recursive matches, paths,
compositions and Glue types. For a recursive match it reconstructs the
motives, patterns and induction hypotheses before checking the new
family. For [nested induction](nested.md), it keeps a separate set of
methods for every container application. This also works for a traversal
that starts at a list of trees, including when rewriting a hypothesis.
For selected occurrences or a more complex family, give the type
directly with `via z => T(z)`. The checker verifies the family at an
open dimension and compares its endpoint with the original goal.
For `move` the resulting term is `transport(path i => F(p(i)), v)`.

For a varying path `s: PathP(P, x, y)`, `rw s` rewrites
`transport(P, x)` to `y`, both in the last fiber. Use `rw <- s` for
the reverse direction. With an explicit `via`, the checker uses the
family you wrote directly. The simplifier also accepts `simp [s]` or
`simp only [<- s]`. List parameterized dependent lemmas explicitly
so the simplifier can infer their arguments.

If the goal or the type of `h` depends on the local section `s` itself,
`rw <- s`, `rw <- s at h` and `simp only [<- s]` use the same base case
as `path_induction s`. This moves the endpoint and the section together.
The same restriction on the moving endpoint applies.

### Rewriting a hypothesis

`rw p at h` transports `h: F(x)` to a proof of `F(y)`. It binds the result
to `h` for the following steps. Use `rw p at h as hy` to keep both
versions. The original goal and the other hypotheses retain their types.
You can combine `at h` with `<-`, an explicit family such as
`rw p via z => F(z) at h`, or a list of simplification rules.

```jihoop check
theorem moveEvidence(A: Type, F: A -> Type, G: (z: A) -> F(z) -> Type,
    x: A, y: A, p: Path(A, x, y), d: F(x), h: G(x, d))
    -> G(y, transport(path i => F(p(i)), d)) by {
    simp [p] at h as moved
    exact moved
}
```

Here `G(y, d)` would put `d` in the wrong fiber. The tactic transports
the pair `(d, h)` and projects its second component. The result lies over
the specific image of `d`. More dependencies give nested pairs. A single
`simp` call moves the package once along each selected path.

When a goal depends on the path itself, `rw` and `simp` can use path
induction to contract it to reflexivity. The replaced endpoint must
be a variable independent of the retained endpoint, as for
`path_induction`. In this example `<- p` contracts `y` to `x`, so the new
goal is exactly the type of `base`.

```jihoop check
theorem basedInduction(A: Type, x: A, y: A, p: Path(A, x, y),
    P: (z: A) -> Path(A, x, z) -> Type, base: P(x, refl)) -> P(y, p) by {
    simp [<- p]
}
```

See [dependent simplification](../examples/dependent_simplify.jhp) for
the other direction. Use `simp? [p, q] at h` to see which paths were used.

## Equations

```jihoop check
theorem chain(A: Type, f: A -> A, x: A, y: A, z: A,
    p: Path(A, x, y), q: Path(A, z, y)) -> Path(A, f(x), f(z)) by {
    calc {
        f(x) == f(y) by { congr; exact p }
        _ == f(z) by { simp only [<- q] }
    }
}
```

Each row of `calc` proves a path. Use `_` on the left to continue from
the previous endpoint. Supply a term with `by p` or a block with
`by { ... }`. Use `by <- p` or `by <- { ... }` to reverse the evidence.
The checker verifies every link and the final endpoint. A calculation
accepts up to 32 steps.

For `P: Path(Type, A, B)`, write `==[P]` on the row that changes
fibers. Earlier rows prove paths in `A` and later rows prove paths in `B`.

```jihoop check
theorem compareSections(A: Type, B: Type, P: Path(Type, A, B),
    x: A, a: A, b: B, y: B,
    l: Path(A, a, x), s: PathP(P, a, b), r: Path(B, b, y))
    -> PathP(P, x, y) by {
    calc {
        x == a by <- l
        _ ==[P] b by s
        _ == y by r
    }
}
```

The middle row has type `PathP(P, a, b)`. Reversing that row would
require evidence along `path i => P(~i)`. The marker must match the
goal family at an open dimension, even when `A` and `B` agree. Unmarked
steps stay in their current fiber and use `hcomp`, as in `trans a at i0`
and `trans b at i1`.

To follow several sections, mark each change of fiber. Their type paths
must meet and live in the same universe. The goal family must compute to
their composite. The name of the composition function is immaterial.

```jihoop check
def concat[A: Type, B: Type, C: Type](P: Path(Type, A, B), Q: Path(Type, B, C))
    -> Path(Type, A, C) {
    path i => hcomp(Type, P(i), j => { i = i0 => A, i = i1 => Q(j) })
}

theorem follow(A: Type, B: Type, C: Type, P: Path(Type, A, B), Q: Path(Type, B, C),
    x: A, y: B, z: C, p: PathP(P, x, y), q: PathP(Q, y, z))
    -> PathP(concat(P, Q), x, z) by {
    calc {
        x ==[P] y by p
        _ ==[Q] z by q
    }
}
```

The `hcomp` defining `concat` is the top of a square of types.
The proof uses `hfill` for the whole square, then `comp` inside it
with base `p(i)` and right side `q(j)`. All faces are checked again
during replay.

Three marked steps follow `concat(P, concat(Q, R))`. To prove a path
over `concat(concat(P, Q), R)`, write `==[concat(P, Q)]` and use a
nested `calc` for the first two sections. Ordinary `==` steps change
values in the current fiber without adding a type path. Use
`==[path i => A]` when the composite explicitly includes a constant line.

`congr` handles a common function, constructor, pair, projection,
path evaluation at a fixed dimension or match on different inputs.
It generates subgoals in argument order. Each later type uses the
paths already proved for the preceding arguments.
For a numeric operation it asks for paths between the operands,
including signed inputs before their embedding. A finite match with
a fixed result type gives the subject first, then the changed branches
in constructor order (`false` before `true` for `Bool`).

```jihoop check
theorem read(A: Type, B: A -> Type, C: Type, f: (x: A) -> B(x) -> C,
    x: A, y: A, p: Path(A, x, y), a: B(x), b: B(y),
    q: PathP(path i => B(p(i)), a, b)) -> Path(C, f(x, a), f(y, b)) by {
    congr
    exact p
    exact q
}
```

Once the first proof selects `p`, the second goal is the type of `q`.
Choosing a different path from `x` to `y` may change this goal.
An unchanged argument is skipped when its type stays fixed. A moving
type can still require a section with identical endpoint values.

The result can also be a `PathP`. For up to 16 arguments the tactics
can match the result family against the goal to identify a specified
path, even a loop. `congr` asks for the proof and `cubical` can supply
it automatically. The checker verifies each section and the assembled
line in the open family. The [record example](../examples/dependent_congruence.jhp)
uses three dependent fields and shows how a constructor's parameter
and index can change together.

When the functions differ, supply a path `h` between them. For a goal
from `f(x)` to `g(y)`, `congr h` asks for the argument path in the
domain of `h`. This gives the pointwise direction of `funext`.

```jihoop check
theorem action(A: Type, B: Type, P: Path(Type, A, B), F: A -> Type, G: B -> Type,
    Q: PathP(path i => P(i) -> Type, F, G), f: (x: A) -> F(x), g: (y: B) -> G(y),
    h: PathP(path i => (u: P(i)) -> Q(i, u), f, g), x: A, y: B, p: PathP(P, x, y))
    -> PathP(path i => Q(i, p(i)), f(x), g(y)) by {
    congr h
    exact p
}
```

The proof is `path i => h(i, p(i))`. To go backwards, use `symm` before
`congr h`. The same tactic can project a path of pairs or evaluate a path
of paths at one fixed dimension. For `snd`, the second component follows
`fst(h(i))`. The applications, projections or evaluations must still be
visible after normalization. `cubical` and `aesop` can find the relevant
local paths in either direction and check the whole result family.

For a function of several arguments, `congr h` starts at the applications
connected by `h`. Here the first proof `p` determines the second goal
`PathP(path i => Q(i, p(i)), a, b)`.

```jihoop check
theorem varyingRead(A: Type, B: Type, P: Path(Type, A, B), F: A -> Type, G: B -> Type,
    Q: PathP(path i => P(i) -> Type, F, G),
    f: (x: A) -> F(x) -> Bool, g: (y: B) -> G(y) -> Bool,
    h: PathP(path i => (u: P(i)) -> Q(i, u) -> Bool, f, g),
    x: A, y: B, p: PathP(P, x, y), a: F(x), b: G(y), q: PathP(path i => Q(i, p(i)), a, b))
    -> Path(Bool, f(x, a), g(y, b)) by {
    congr h
    exact p
    exact q
}
```

If `h` already connects `f(x)` and `g(y)`, only the last argument remains.
When a later argument requires a different earlier section, `aesop` and
`cubical` can try another local path, including a loop at an unchanged
argument.

`simp [lemma, <- p]` repeatedly rewrites using the listed equations,
then visible local paths. An explicit direction overrides the local
default. The simplifier can instantiate a parameterized local equation
such as an induction hypothesis. A parameter alone on the left would
match every term, so such a rule requires an explicit request.
The tactic closes goals by reflexivity or a matching
local assumption. `simp only [...]` omits the local rules and assumption
search. A first-order match can infer up to 16 lemma arguments from an
endpoint and their types. Give explicit arguments for more complex terms.
The [recursive example](../examples/equations.jhp) uses
`simp [plusZeroRight]` to remove two additions of zero. If rewriting
stops after making progress, continue with the simplified goal.
Use at most 32 rules and 24 rewrites per invocation. Opposite rules
can exhaust this limit.

Even `simp only []` can use fillers to remove empty boxes in a fixed
type and cancel a transport followed by transport along its inverse.
Each simplification builds a path for replay. For an arbitrary type
`A`, proving `Path(A, transport(path i => A, x), x)` can still require
this path even when `refl` fails. Transport along an arbitrary loop
need not fix `x`.

Use `simp?` with the same arguments to run the simplifier and print a
suggested replacement. The suggestion keeps the order, orientation and
explicit arguments of the rules it used. When a local hypothesis closes
the last goal, the suggestion keeps assumption search enabled.

```jihoop check
theorem simplify(A: Type, f: A -> A, x: A, y: A, z: A,
    p: Path(A, x, y), q: Path(A, y, z)) -> Path(A, f(y), f(x)) by {
    simp only [<- p]
}
```

Replace the last step with `simp? [<- p, q]`. The checker prints
`try simp only [<- p]` because reversing `p` already makes the endpoints
equal.

## Bit-vector equalities

`bv_decide` proves paths between unsigned words or Booleans. It
checks all possible bit patterns subject to the given equalities.
For a condition involving arithmetic, use a comparison in `Bool`.

```jihoop check
theorem keep(x: UInt32) -> Path(UInt32, (x ^ 15) ^ 15, x) by {
    bv_decide
}

theorem growing(x: UInt8, h: Path(Bool, x < 255, true))
    -> Path(Bool, x + 1 > x, true) by {
    bv_decide only [h]
}
```

The tactic picks up visible paths at these types. Add proofs with
`bv_decide [p, q]` or limit the inputs with `bv_decide only [p]`.
Use [program certificates](kernel.md) to connect a call to its specification.
Other neutral expressions stand for arbitrary words of the right width.
An abstract counterexample may assign them values that the program
cannot actually return. The diagnostic lists them in argument order.
At most 16 distinct inputs and 64 premises are supported. Replay checks
the premises and constructs the decision diagram again.

Repeated subexpressions can share a word calculation. Here each
doubling drops the high bit and appends a zero bit. After 32 doublings
every bit is zero. Try replacing the outer `shift16` with `shift8`.
The input `1` leaves a nonzero bit. A division checked under one
branch condition still needs a nonzero divisor on every other branch
that evaluates it.

```jihoop check
def shift1(x: UInt32) -> UInt32 { x + x }
def shift2(x: UInt32) -> UInt32 { shift1(shift1(x)) }
def shift4(x: UInt32) -> UInt32 { shift2(shift2(x)) }
def shift8(x: UInt32) -> UInt32 { shift4(shift4(x)) }
def shift16(x: UInt32) -> UInt32 { shift8(shift8(x)) }
theorem clear(x: UInt32) -> Path(UInt32, shift16(shift16(x)), 0) by {
    bv_decide
}
```

### Combining word decisions and congruence

Use `grind` to move a guard along a path before checking a word
calculation. In this example the two keys agree, so the bound on
one byte excludes wraparound at the other key.

```jihoop check
theorem byteIncrement(x: Int64, y: Int64, same: Path(Bool, x == y, true),
    read: Int64 -> UInt8, safe: Path(Bool, read(x) < 255, true))
    -> Path(Bool, read(y) + 1 > read(y), true) by {
    grind only [same, safe]
}
```

Here `omega` proves a path between the signed keys. Congruence
applies `read` to that path. Finally `bv_decide` checks the unsigned
increment at width eight. The trust summary records both rules.
An unsigned comparison can likewise provide a path for an integer
calculation. Each decision receives only paths of the right types.
Unsigned casts retain their widths, so equality after narrowing
does not establish equality of the original words.

After trying direct paths, `grind` uses `omega` for signed and
mathematical integers and Boolean formulas built from their
comparisons. It uses `bv_decide` for unsigned words and other Boolean
goals. A signed comparison inside a word conditional is a Boolean
input to that decision. An assumption about that exact comparison
can fix its value. Unrelated signed comparisons stay out of the bit
query unless you list their Boolean paths explicitly.

`grind` also recognizes bitwise identities in function arguments.
For example, widening the low byte again has the same effect as
masking off the upper bits.

```jihoop check
theorem lowByte(A: Type, read: UInt16 -> A, key: UInt16)
    -> Path(A, read((key as u8) as u16), read(key & 255)) by {
    grind
}
```

The search considers up to 128 pairs of arguments involving `&`,
`|`, `^` and unsigned casts. It checks candidates with at most four
distinct input words and 32 nodes across the two expressions.
Each match used in the proof needs a `bv_decide` check on the
complete words. For larger arguments or operations that mix bit
positions, prove their equality with `bv_decide` and pass the path
to `grind`.

## Polynomial identities

Use `ring` to expand products and collect like terms over
[`MathInt`](kernel.md#signed-integer-contracts-as-theorems). The
[worked example](../examples/polynomial.jhp) uses the resulting path
to move a value in a dependent family.

```jihoop check
theorem square(x: MathInt, y: MathInt)
    -> Path(MathInt, (x + y) * (x + y), x * x + 2 * x * y + y * y) by {
    ring
}

theorem difference(x: Int64, y: Int64)
    -> Path(Bool, (x + y) * (x - y) == x * x - y * y, true) by {
    ring
}
```

Change `2` to `3` in `square`. The coefficient of `x * y` now differs,
so the proof fails. Arithmetic embeds `Int64` operands into `MathInt`.
Write `int_value(x)` when an endpoint of a `MathInt` path is a word.
You can also assert that `==` is true or `!=` is false, in either
orientation of a Boolean path.

The checker expands `+`, `-` and `*`. Other integer expressions such as
`f(x)` act as variables, identified by definitional equality. The proof
does not use local equations. Use `rw` first if an assumption is needed.
The checker recomputes both polynomials from the goal on replay. This
rule adds the polynomial normalizer to the trusted arithmetic checker.
`refl` still requires equal endpoints by computation.

Each normalization allows 64 variables, exponents up to 65,535, up to
1,024 monomials in a sum and 16,384 monomial products. Coefficients use
the same checked precision as other `MathInt` expressions. The usual
kernel work limits also apply.

## Ring proofs with a library solver

For a path in an abstract ring `C`, write `by { ring C }` with a
module named `ringSolver` in scope. Use `ring C via S` to select another
module or a qualified path such as `algebra.solver`. The
[standalone example](../examples/ring_solver.jhp) supplies a solver
that can exchange the two summands of a sum. It leaves products alone
because its only algebraic assumption is commutativity of addition.
Run `jihoop check --deny-trust ring examples/ring_solver.jhp` to check
the example without the built-in integer rule.

With [libmath](https://github.com/jihoop-lang/libmath), write
`import "@libmath/algebra/ringsolver.jhp" { ringSolver }` and take
`C: CommRing(A)`. The solver proves polynomial identities in `A`.
For a path `p` from `a` to `b`, the difference of the squares factors
as $(a+b)(a-b)$. Use `ring C using [(plus(fst(C), a, b), p)]` to prove
that the squares agree. In `ring C via S using [p, (k, q)]` the two
paths have coefficients one and `k`. Supply the coefficients and
orient the paths so their weighted differences add up to the left
endpoint minus the right.

### Providing a solver module

The compiler looks up the following public, pure members in the
selected module. The implementer chooses the index, expression and
environment types and states exactly what each certificate proves.

| Members | Purpose |
| --- | --- |
| `zero(C)`, `one(C)`, `neg(C)`, `add(C)`, `mul(C)` | Two constants, one unary operation and two binary operations on the goal carrier |
| `first`, `next(i)`, `atom(i)` | Number the remaining expressions from the first index and refer to them in the syntax tree |
| `zeroTerm`, `oneTerm`, `negTerm(x)`, `addTerm(x,y)`, `mulTerm(x,y)` | Construct expressions for the five recognized operations |
| `empty(C)`, `push(C,x,v)` | Build the environment with the first variable at the head |
| `prove(C,v,e,f,refl)` | Check the certificate for the two expressions and return a path in the carrier |
| `weight(k,l,r)`, `join(s,t)` | For `using`, combine weighted premise expressions from right to left |
| `proveUsing(C,v,e,f,s,h,refl)` | Check the combination `s` and its evidence `h`, a path or a right-nested pair of paths |

The goal and all premises must be paths in a single fixed type.
Matching uses operations applied to fresh variables. An operation that
reduces to a projection may leave only the projected argument.
Definitionally equal atoms share an index across endpoints, coefficients
and premises. Reification allows 64 atoms, depth 96 and 4,096 expression
nodes. A deeply nested certificate can reach the kernel's term
depth limit earlier.

Replay checks an ordinary application of the selected proof against
the original goal. A bad match or a solver returning a path with
different endpoints fails this check. The proof inherits the trust
dependencies of its terms.

## Integer inequalities

Use `linarith` to combine integer comparisons and equalities in scope.
Use `omega` for Boolean combinations of comparisons, including negation,
conjunction, disjunction and `if`. Both handle `Path(Int64, x, y)`,
`Path(MathInt, x, y)` and a comparison asserted true or false.
`omega` also proves that two comparison formulas agree.

An integer comparison can select a value inside an arithmetic expression.
`omega` checks both branches, including the effect of the selection on
`+`, `-` and `*`. In this example each choice of signs gives linear
inequalities. Use `nlinarith` if the branches also need product bounds.

```jihoop check
def abs(x: MathInt) -> MathInt = if x < 0 { 0 - x } else { x }
theorem triangle(x: MathInt, y: MathInt) -> abs(x + y) <= abs(x) + abs(y) by omega
```

`omega` and `nlinarith` can simplify a condition that appears again
in one of its own branches. Even if a definition repeats its argument
twice at each call, the following proof uses the strict bound once.

```jihoop check
def twice(b: Bool) -> Bool { b && b }
theorem nextBelow(x: MathInt, y: MathInt, h: Path(Bool, twice(twice(x < y)), true))
    -> Path(Bool, x + 1 <= y, true) by {
    omega only [h]
}
```

```jihoop check
theorem transitive(x: MathInt, y: MathInt, z: MathInt,
    lo: Path(Bool, x < y, true), hi: Path(Bool, y <= z, true))
    -> Path(Bool, x + 1 <= z, true) by {
    linarith
}

theorem split(x: MathInt, y: MathInt, h: Path(Bool, x < 0 || y < 0, true),
    lower: Path(Bool, x >= 0, true)) -> Path(Bool, y <= -1, true) by {
    omega only [h, lower]
}
```

Remove `lower` from the list. The first alternative now allows `x < 0`
with any `y`, so the proof fails. A bare tactic uses all visible
arithmetic hypotheses it understands. Write `linarith [p, q(x)]` to
add proof expressions or `linarith only [p]` to select exactly one.
The same forms work with `omega`. In the
[certificate example](../examples/arithmetic.jhp) the caller proves a
guard and uses `linarith [certificate(next)(n, safe)]` to deduce a
bound on the result.

The checker forms one system per possible counterexample branch. It
uses the signed range for embedded words and mathematical integers for
operations. Thus `x + 1` can exceed the signed maximum even for an
`Int64` variable. It collects like monomials, then treats distinct
monomials as independent integers. A nonlinear fact such as
`x * x >= 0` can escape this search.

For a conjunction, `omega` can check each conjunct separately. It first
uses unconditional facts, then splits disjunctions that mention the
variables in the current goal. In this example the bound on `x` uses the
first disjunction, and the bound on `y` uses the second.

```jihoop check
theorem bits(x: MathInt, y: MathInt,
    h: Path(Bool, (x == 0 || x == 1) && (y == 0 || y == 1), true))
    -> Path(Bool, x <= 1 && y <= 1, true) by {
    omega
}
```

Replay reconstructs the premises and checks both children at each
split. A branch can close early if its current facts already imply a
contradiction. Each leaf combines inequalities with positive weights
and integer rounding steps. The [bundle examples](symbolic.md#find-an-exact-packing)
show how two distinct upper bounds can contradict one lower bound
and how one rounding step can tighten a bound for the next.
Replay checks with exact constants that
the result has zero variable coefficients and a negative constant.
The arithmetic rules, translation of comparisons and replay checker
are trusted. Search is incomplete. Failure to find a proof gives no
counterexample.

The limits include 64 premises, 32 nonconstant monomials, 256 cases
and 8,192 proof nodes. The [linear search limits](symbolic.md#limits)
on coefficients, constants and work also apply.

## Squares and products

`nlinarith` adds a bounded set of consequences to each `omega` branch.
For `boundSquare`, both `x` and `7 - x` are nonnegative. Expanding their
product gives `7 * x - x * x >= 0`. For `cross`, the checker uses the
nonnegativity of the square of `x - y`.

```jihoop check
theorem boundSquare(x: MathInt, h: Path(Bool, 0 <= x && x <= 7, true))
    -> Path(Bool, x * x <= 7 * x, true) by {
    nlinarith only [h]
}

theorem cross(x: MathInt, y: MathInt) -> Path(Bool, 2 * x * y <= x * x + y * y, true) by {
    nlinarith
}
```

The checker reconstructs these facts from the original expressions
on replay. It recognizes monomials with all exponents even, up to 16
explicit squares at the sides of comparisons, and the squares of
`x + y` and `x - y` when the monomial `x * y` occurs. It takes one round
of pairwise products from at most 12 nonnegative linear forms. Each
factor can have up to eight terms and a sum of absolute coefficients
up to 8,192, including the constant. A product is kept only when all
its nonconstant monomials already have columns. This does not decide
general nonlinear integer arithmetic.

## Proof checking

The compiler uses the goals to build a proof expression. Each branch of
`cases` or `decide` gets its own expression. Once an outer `by` block
finishes, the [cubical checker](cubical.md) checks the entire expression
again in the original context, including nested proofs. It reconstructs
implicit arguments and checks dependent operands in order. Replay rejects
unresolved goals and scripts. The compiler rejects extra steps even in
unused declarations.

Only the result of this second check is used by later declarations and
runtime lowering. A finite `def` can compute with it, as in the
[traffic light program](../examples/tactics.jhp). The
[work report](compiler.md#cubical-work-limits) counts completed replays.
