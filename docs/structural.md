# Structural proofs

Specify how the values in [lists, trees and buffers](heap.md) change.
All examples run without an external SMT solver.

## User-defined recursive predicates

[examples/verified_predicate.jhp](../examples/verified_predicate.jhp)

```jihoop check
import "@std/heap.jhp" { ListNode, TreeNode, cons, fork_tree, free_list_node, free_tree_node }

verified fn clamp(p: *ListNode) -> i64
    predicate ByteList(xs) = node(xs, 0 <= value && value <= 255) ** ByteList(xs.next)
    requires list(p)
    ensures ByteList(p)
{
    if p == null { return 0 }
    if p.value < 0 { p.value = 0 }
    if p.value > 255 { p.value = 255 }
    clamp(p.next)
}

verified fn clear_negative(p: *TreeNode) -> i64
    predicate Natural(t) = node(t, value >= 0) ** Natural(t.left) ** Natural(t.right)
    requires tree(p)
    ensures Natural(p)
{
    if p == null { return 0 }
    if p.value < 0 { p.value = 0 }
    clear_negative(p.left)
    clear_negative(p.right)
}
```

Declare one function-local `predicate`. The empty case owns `emp()`.
In the nonempty case `node` owns the root and constrains its integer
`value`. The remaining predicates, separated by `**`, must apply once
to each direct child. Use `next` for a standard list and `left` then
`right` for a standard tree.

With `requires ByteList(p)` the root guard becomes available after
the null test. The example starts with `requires list(p)` and no range
assumption. Both the root and the tail must satisfy the guard at return.
Across calls the bound expressions must have identical structure,
regardless of predicate spelling.

## In-place list reversal

[examples/verified_reverse.jhp](../examples/verified_reverse.jhp)

```jihoop check
import "@std/heap.jhp" { ListNode, cons, free_list_node }

verified fn prepend_reverse(p: *ListNode, acc: *ListNode) -> *ListNode
    requires list(p) ** list(acc)
    ensures rev_append(result, p, acc)
{
    if p == null { return acc }
    let tail = p.next
    p.next = acc
    prepend_reverse(tail, p)
}

verified fn reverse(p: *ListNode) -> *ListNode
    requires list(p)
    ensures reversed(result, p)
{
    prepend_reverse(p, null)
}
```

`rev_append(result, p, acc)` specifies the reverse of the original node
sequence of `p` followed by the original `acc`. Ownership of both inputs
moves into the result. The empty case returns the accumulator. For head
`x` and tail `xs` the step uses `reverse(x :: xs) ++ acc` equal to
`reverse(xs) ++ (x :: acc)`. Save the tail before changing the head link.
`reversed` uses an empty accumulator. Each node retains its identity and
payload even when values repeat.

## Binary search trees

[examples/verified_bst.jhp](../examples/verified_bst.jhp)

```jihoop check
import "@std/heap.jhp" { TreeNode, fork_tree, free_tree_node }

verified fn join_ordered(p: *TreeNode, higher: *TreeNode) -> *TreeNode
    requires ordered_pair(p, higher)
    ensures joined(result, p, higher)
{
    if p == null { return higher }
    let right = join_ordered(p.right, higher)
    let t = fork_tree(p.value, p.left, right)
    free_tree_node(p)
    t
}

verified fn insert(p: *TreeNode, key: i64) -> *TreeNode
    requires bst(p)
    ensures inserted(result, p, key)
{
    if p == null { return fork_tree(key, null, null) }
    if key == p.value { return p }
    let t = if key < p.value {
        fork_tree(p.value, insert(p.left, key), p.right)
    } else {
        fork_tree(p.value, p.left, insert(p.right, key))
    }
    free_tree_node(p)
    t
}

verified fn erase(p: *TreeNode, key: i64) -> *TreeNode
    requires bst(p)
    ensures deleted(result, p, key)
{
    if p == null { return null }
    let t = if key == p.value {
        join_ordered(p.left, p.right)
    } else if key < p.value {
        fork_tree(p.value, erase(p.left, key), p.right)
    } else {
        fork_tree(p.value, p.left, erase(p.right, key))
    }
    free_tree_node(p)
    t
}
```

`bst(p)` owns a finite tree with every left key strictly below the root
and every right key strictly above it, recursively. `ordered_pair`
requires two disjoint BSTs with every key in the first below every key
in the second. `joined` concatenates their inorder sequences.

`inserted` specifies union with a singleton. `deleted` specifies set
difference with a singleton. Both require a strictly ordered result.
Inserting a duplicate or dropping an absent key preserves the key set.
At equality deletion can join the two children. Otherwise only the
child interval containing the key justifies recursion. These examples
rebuild the search path and release its old records. Callers must use
the returned root.

## Insertion sort for runtime-sized arrays

[examples/verified_insertion.jhp](../examples/verified_insertion.jhp)

```jihoop check
import "@std/arena.jhp" { arena, alloc_array, release }

verified fn insertion_sort(a: *i64, n: i64) -> i64
    requires buffer(a, n)
    ensures sorted(a)
    ensures stable_permutation(a, old(a))
    ensures result == n
{
    var i = 0
    while i < n
        invariant prefix(a, i)
        invariant 0 <= i && i <= n
        decreases n - i
    {
        var j = i
        while j > 0
            invariant inserting(a, i, j)
            invariant 0 <= j && j <= i
            decreases j
        {
            let left = a[j - 1]
            let right = a[j]
            if left > right {
                a[j - 1] = right
                a[j] = left
            }
            j -= 1
        }
        i += 1
    }
    i
}
```

`prefix(a, i)` means that `[0, i)` is sorted. Inside `inserting(a, i, j)`
all adjacent pairs in `[0, i]` are ordered except possibly `(j-1, j)`.
Where both neighbors exist, `a[j-1] <= a[j+1]` also holds. Each step
orders that pair and decrements `j` by one. At `j == 0` the sorted
prefix has gained an element.

The step must keep both occurrences or swap them. Change `a[j] = left`
to `a[j] = right` to break permutation preservation. Induction covers
every valid `buffer` length, including zero, and checks bounds, overflow,
termination of both loops and the postconditions.

### Independent insertion replay

```sh
out/jihoop build jproof --offline
out/jihoop check --vc-core out/sort.jvir examples/verified_insertion.jhp
out/jihoop check --vc-proof out/sort.jvc examples/verified_insertion.jhp
out/jproof out/sort.jvc out/sort.jvir
out/jihoop test insertion-replay insertion-forged
```

Keep the [Core snapshot](separation.md) from a trusted build of the program.
The file includes the imported sorter. `jproof` checks the empty prefix,
the initial cursor `j == i`, both loop invariants and measures, the
one-step advances and the full prefix at every return.

The independent reader follows the actual byte offsets, comparisons,
loads and stores on each path. It tracks the two neighboring words in
execution order. After the updates they must be ordered and must retain
the original two occurrences, possibly exchanged. For four consecutive
values `A B C D` around the pair `B C` the old invariant gives `A <= B`,
`C <= D` and `B <= D`. The reader checks that the new right word lies
between `A` and `D`. Missing neighbors can be padded with the least and
greatest signed words. These local facts establish the new bridge and the
edge to the untouched suffix. They are discarded after that step.

### Using the sorted snapshot in a theorem

`int_model(insertion_sort)(a, n)` pairs the returned length with the
updated lookup function. For insertion sort `int_spec` returns a type
that combines three proofs. To use `certificate(insertion_sort)`,
supply the initial lookup `a`, the length `n` and the extent proof.

```jihoop check
import std.verified.buffer { insertion_sort }

theorem sortedResult(a: Int64 -> Int64, n: Int64, ok: int_requires(insertion_sort)(a, n))
    -> int_spec(insertion_sort)(a, n, int_model(insertion_sort)(a, n)) {
    certificate(insertion_sort)(a, n, ok)
}

theorem firstTwo(a: Int64 -> Int64)
    -> Path(Bool, snd(int_model(insertion_sort)(a, 2))(0)
        <= snd(int_model(insertion_sort)(a, 2))(1), true) {
    fst(snd(sortedResult(a, 2, refl)))(0, 1, refl)
}
```

For `c = sortedResult(a, n, ok)` the components are as follows.

- `fst(c)` proves the ordinary postcondition on the return value.
- `fst(snd(c))(i, j, h)` proves that the new value at `i` is at most
  the one at `j` when `h` establishes `0 <= i && i <= j && j < n`.
- `p = snd(snd(c))` gives two index maps. `fst(p)` sends each old
  position to its new one. `fst(snd(p))` goes back. For both directions
  `snd(snd(p))` supplies proofs that the image stays in range, that the
  opposite map recovers the original position and that the value agrees.

The maps are opaque. They describe a permutation inside the buffer.
Different positions remain distinct even when their values agree.
The ordinary certificate leaves the relative order of ties unspecified.
All position claims are confined to `[0, n)`. The [worked example](../examples/verified_insertion.jhp)
uses `calc` to prove injectivity and `omega` to show that the first
output is at most every input value. `jproof` replays the embedded JVC
before reconstructing the type of the certificate.

```sh
out/jihoop check --cubical-proof out/sort.jcube examples/verified_insertion.jhp
out/jihoop check --cubical-goals out/sort.jgoals examples/verified_insertion.jhp
out/jproof out/sort.jcube out/sort.jgoals
```

### Preserve the order of equal keys

Write `ensures stable_permutation(a, old(a))` after `ensures sorted(a)`
to verify a stable sort. An adjacent swap can reverse the relative order
of just the two occurrences involved. On each path that exchanges them,
the compiler and `jproof` require a proof that the original left word was
strictly greater than the right word. Equal keys therefore never cross.

Try changing `left > right` to `left >= right`. The output values are
unchanged, but the swap on a tie fails the stability check. The ordinary
`ensures permutation(a, old(a))` clause still accepts this implementation.

For the [standard sorter](../lib/std/verified/buffer.jhp),
`certificate(insertion_sort, stable)` returns a dependent pair. Its first
component is the usual `certificate(insertion_sort)`. Its second proves
a strict inequality for the images of tied inputs under **that same**
forward map. The corresponding specification is
`int_spec(insertion_sort, stable)`. Both forms of the certificate use
one checked `ireceipt`.

```jihoop check
import std.verified.buffer { insertion_sort }

theorem complete(a: Int64 -> Int64, n: Int64, ok: int_requires(insertion_sort)(a, n))
    -> int_spec(insertion_sort, stable)(a, n, int_model(insertion_sort)(a, n)) {
    certificate(insertion_sort, stable)(a, n, ok)
}

def image(a: Int64 -> Int64, n: Int64, ok: int_requires(insertion_sort)(a, n)) -> Int64 -> Int64 {
    fst(snd(snd(certificate(insertion_sort)(a, n, ok))))
}

theorem ties(a: Int64 -> Int64, n: Int64, ok: int_requires(insertion_sort)(a, n), i: Int64, j: Int64,
    h: Path(Bool, 0 <= i && i < j && j < n && a(i) == a(j), true))
    -> Path(Bool, image(a, n, ok)(i) < image(a, n, ok)(j), true) {
    snd(certificate(insertion_sort, stable)(a, n, ok))(i, j, h)
}
```

The [complete example](../tests/stable.jhp) proves that the ordinary
projection agrees by reflexivity. For a two-word input with equal keys,
it uses `omega` and the image bounds to prove that the two original
occurrences stay at positions `0` and `1` respectively.

```sh
out/jihoop check --cubical-proof out/stable.jcube tests/stable.jhp
out/jihoop check --cubical-goals out/stable.jgoals tests/stable.jhp
out/jproof out/stable.jcube out/stable.jgoals
out/jihoop test stability stability-errors stability-forged
```

### Why a stable sort has unique positions

[`std.verified.stability`](../lib/std/verified/stability.jhp) lets two
programs return different kinds of results while comparing what they do
to the same input. `stableView(certificate(insertion_sort, stable)(a, n, ok))`
keeps the order proof, the permutation and its action on ties. Its type
is `Stable(n, a, b)`, where `b` reads the sorted values.

For two such witnesses `c` and `e` with the same `n` and `a`, a proof of
`0 <= i && i < n` gives all three comparisons.

| Lemma | What agrees at `i` |
| --- | --- |
| `rankUnique(c, e, i, live)` | The new position of original element `i` |
| `originUnique(c, e, i, live)` | The original position of sorted element `i` |
| `sortedUnique(c, e, i, live)` | The value stored at sorted position `i` |

If a pair changed relative order, the two sorted outputs would force its
keys to be equal. Stability then fixes the order of the pair. Hence
`rank(e)(origin(c)(i))` increases strictly with `i`. By
[interval induction](kernel.md#induction-over-signed-intervals), this position is at
least `i`. Exchanging `c` and `e` gives the other inequality.

On ordered input, `unchanged` builds an identity permutation. Even a
duplicate must keep its position. In particular, a second stable sort
preserves every position because `sortedOrder(c)` supplies the order
proof for the first output.

```jihoop check
import std.verified.stability { Stable, Ordered, rank, rankUnique, unchanged }

theorem fixed(n: Int64, a: Int64 -> Int64, b: Int64 -> Int64,
    c: Stable(n, a, b), order: Ordered(n, a), i: Int64,
    live: Path(Bool, 0 <= i && i < n, true)) -> Path(Int64, rank(c)(i), i) {
    rankUnique(c, unchanged(n, a, order), i, live)
}
```

### Track duplicates through sorting

The [worked example](../examples/verified_matches.jhp) calls
[`sort_equal_range`](../lib/std/verified/matches.jhp) on an unsorted
writable slice. For `[3, 1, 3, 2]` and key `3`, original positions
`0` and `2` correspond one-to-one to the returned positions `2` and `3`.
The bijection accounts for both copies. The stability proof above also
places the image of `0` before the image of `2`.

Take any entry lookup `a`, valid length `n` and signed `key`.
The `ready` theorem derives `equal_range`'s order premise from the
output of `insertion_sort`. Write `[lo, hi)` for the interval returned
by applying the search model to that output. Then `correspondence` proves
an equivalence between two types of positions.

| Input | After sorting |
| --- | --- |
| `0 <= i && i < n && a(i) == key` | `lo <= j && j < hi` |

`intoRange` maps each original hit to its new position. `fromRange`
uses the search bounds to show that every interval position has a
preimage. Each step proves that the other map recovers the same index.
The types may both be empty.

[`std.verified.positions`](../lib/std/verified/positions.jhp) defines
`Positions(P)` as an index paired with a proof that `P(i)` is true.
`Maps(P, Q, f, g)` asks for membership of `f(i)` in `Q` and a path from
`g(f(i))` to `i` on the selected indices. `positionEquiv` uses both
directions to build inverse paths for the whole pairs. It proves
uniqueness of the Boolean evidence by path induction. In the example,
`reindex` uses `Glue` to turn the equivalence into a path of types, and
`moved` shows that transport uses the same forward map.

The proofs distinguish the wrapper from the two individual models.
`composed` shows that their composition satisfies `int_spec(sort_equal_range)`.
`partition` uses the wrapper's own certificate to classify each index
in its updated slice. The wrapper model is opaque. Here `correspondence`
uses the composition. The [comparison below](#compare-the-wrapper-with-two-separate-calls)
proves equality of the observations through a path.
The executable returns just the interval and updates the slice. The
permutation maps are proof terms, and replay checks the embedded Core.

The wrapper also proves its own stable permutation. The clause
`ensures stable_permutation(a, old(a)) by call` after `ensures sorted(a)`
delegates the writes to [checked full-buffer sorts](separation.md).
This lets another verified caller use the sorted result. To recover
the original positions of the updated values, request the stronger
receipt directly.

```jihoop check
import std.verified.matches { sort_equal_range }

theorem complete(n: Int64, a: Int64 -> Int64, key: Int64, ok: int_requires(sort_equal_range)(n, a, key))
    -> int_spec(sort_equal_range, stable)(n, a, key, int_model(sort_equal_range)(n, a, key)) {
    certificate(sort_equal_range, stable)(n, a, key, ok)
}
```

For `c = complete(n, a, key, ok)` the ordinary receipt is `fst(fst(c))`.
`snd(fst(c))` pairs the order proof with the permutation maps, and
`snd(c)` proves stability of that very permutation. All observations
of the partition share the same maps. The [replay test](../tests/delegated_sort.jhp)
also checks that the first projection agrees with the original interface.

In the [playground](https://jihoop-lang.github.io/jihoop/?example=verified_matches#playground),
include the upper endpoint. The index `hi` can equal `n`, so the inverse
step loses its bounds proof.

```sh
out/jihoop run examples/verified_matches.jhp
out/jihoop check --cubical-proof out/matches.jcube examples/verified_matches.jhp
out/jihoop check --cubical-goals out/matches.jgoals examples/verified_matches.jhp
out/jproof out/matches.jcube out/matches.jgoals
out/jihoop test matches match-errors match-replay
```

## Compare the wrapper with two separate calls

[`std.verified.agreement`](../lib/std/verified/agreement.jhp) proves that
`sort_equal_range` gives the same observable result as `insertion_sort`
followed by `equal_range`. The proof uses both programs' checked
contracts. It works for any valid length, an empty slice and missing
or repeated keys.

- `sameRank` and `sameOrigin` identify the two position maps.
- `sameOutput` identifies the sorted values. All three theorems ask
  for a proof of `0 <= i && i < n`. Lookup functions have no specified
  values outside the slice.
- `sameRange` identifies the pair of cuts. The proof first transfers
  the partition to the other sorted output. Testing each partition at
  the other one's cuts gives inequalities in both directions. A cut
  may equal `n`, where no array read is necessary.

Project the lower endpoint from the path to compare the first positions.

```jihoop check
import std.verified.agreement { inserted, sameRange }
import std.verified.buffer { insertion_sort }
import std.verified.locations { span }
import std.verified.ranges { equal_range }

theorem start(n: Int64, a: Int64 -> Int64, key: Int64, ok: int_requires(insertion_sort)(a, n))
    -> Path(Int64, fst(span(n, a, key)), fst(int_model(equal_range)(n, inserted(n, a), key))) {
    path t => fst(sameRange(n, a, key, ok)(t))
}
```

In the [example](../examples/verified_agreement.jhp), `agreement`
packages all four paths into one. The path `matches` identifies the
types of positions in the two returned intervals. When a position
is transported along this path, `sameIndex` checks by `refl` that its
index stays fixed. `sameSource` then identifies the original occurrence
even when multiple elements have the same key.

Run the [playground example](https://jihoop-lang.github.io/jihoop/?example=verified_agreement#playground)
with `[3, 1, 3, 2]` and key `3`. Both calls give `1 2 3 3` and `[2, 4)`.
Set the separate search key to zero. The proof now fails at endpoint
`i1` because the two queries can disagree.

```sh
out/jihoop run examples/verified_agreement.jhp
out/jihoop check --cubical-proof out/agreement.jcube examples/verified_agreement.jhp
out/jihoop check --cubical-goals out/agreement.jgoals examples/verified_agreement.jhp
out/jproof out/agreement.jcube out/agreement.jgoals
out/jihoop test sort-agreement agreement-errors agreement-replay
```

## Enumerate original positions

In [this example](../examples/verified_locations.jhp), sorting a copy of
`[7, 42, 7, 9, -4, 7, -4]` puts the three copies of `7` in `[2, 5)`.
A scan of the untouched input prints `0 2 5`. Which original index
belongs to each position in the sorted interval?

| Sorted position | 2 | 3 | 4 |
| --- | --- | --- | --- |
| Original index | 0 | 2 | 5 |

[`std.verified.locations`](../lib/std/verified/locations.jhp) uses
`certificate(sort_equal_range, stable)` directly. For the wrapper's
own interval `[lo, hi)`, `occurrences` proves that `originalIndex` and
`sortedIndex` give a bijection with all original hits. The inverse laws
exclude repeats. Stability rules out reversals, so `increasing` proves
that the original indices strictly increase. The `endpoints` theorem
identifies `lo` and `hi` with `lower_bound` and `upper_bound` applied
to the wrapper's updated slice.

A `Cursor` connects the next sorted position `j` with a scan starting
at `start` in the original slice. All preceding positions in the interval
map below `start`. If `j < hi`, its original index is still available.

| Theorem | Guarantee |
| --- | --- |
| `begin` | Start at `(lo, 0)`, even for an empty interval. |
| `current` | If `j < hi`, `next_match` returns `originalIndex(j)`. |
| `step` | After a hit at `i`, advancing to `(j + 1, i + 1)` preserves the cursor. |
| `finish` | At `j == hi`, the next scan returns the input length. |

Combine the first two laws for the first hit of a nonempty interval.

```jihoop check
import std.verified.matches { sort_equal_range }
import std.verified.locations { span, originalIndex, next_match, begin, current }

theorem first(n: Int64, a: Int64 -> Int64, key: Int64, ok: int_requires(sort_equal_range)(n, a, key),
    one: Path(Bool, fst(span(n, a, key)) < snd(span(n, a, key)), true))
    -> Path(Int64, int_model(next_match)(n, a, key, 0), originalIndex(n, a, key, ok)(fst(span(n, a, key)))) {
    current(n, a, key, ok, fst(span(n, a, key)), 0, begin(n, a, key, ok), one)
}
```

The [scanner](../lib/std/verified/scan.jhp) runs without sorting.
The correspondence uses the signed models of the checked functions.
The permutation maps are erased. The example's `main` is an ordinary
caller that preserves the original and sorts a copy. In the
[playground](https://jihoop-lang.github.io/jihoop/?example=verified_locations#playground),
resume at the first hit itself. The proof for the second hit fails.

```sh
out/jihoop run examples/verified_locations.jhp
out/jihoop check --lib --cubical-proof out/loc.jcube lib/std/verified/locations.jhp
out/jihoop check --lib --cubical-goals out/loc.jgoals lib/std/verified/locations.jhp
out/jproof out/loc.jcube out/loc.jgoals
out/jihoop test locations scan-errors location-errors location-replay
```

## Kernel replay and limits

```sh
out/jihoop check --cubical-stats examples/verified_bst.jhp
```

- `heap certificates` counts replayed path traces. Kernel Boolean
  elimination and path equality check freshness, liveness at use,
  ownership transfer and absence of leftover resources.
- For BSTs an arbitrary query key falls into one of the order cases
  relative to the pivot and edit key. With child membership represented
  by bits, the kernel checks the updated membership and child intervals.
  Sorting maps four neighboring values to bits above an arbitrary
  threshold and replays the invariant step in all 16 cases.
- The verifier follows branches and accesses in unoptimized Core.
  Lowering, the connection between paths and certificates, induction
  rules and the standard heap implementation remain trusted. Structural
  heap proofs produce no reusable `certificate(f)`. Ordinary callers must meet the
  preconditions. Execution assumes sufficient stack and memory.
- Pointer returns are limited to checked structural operations, including
  [stack push and pop](separation.md), and matching lemmas. Sorting supports the nested loops with adjacent exchange
  and excludes calls in the body. Other sorting algorithms, arbitrary
  heap predicate grammars, shared graphs and mutual recursion are outside
  this fragment.
