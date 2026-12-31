# Array, record and cell verification

[Symbolic verification](symbolic.md) accepts fixed `[N]i64` arrays as
by-value parameters and results of a `verified fn`. Each input element
gets its own symbol. Proofs cover all `i64` inputs satisfying the
preconditions and require no external SMT solver.

## Records of signed words

A record can contain `i64` fields, fixed `i64` arrays and other records of
the same kind. Use field names in the contract, including after `result`
and inside `old`. For example, changing one endpoint preserves the other.

```jihoop check
struct Span { lo: i64, hi: i64 }

fn fits(s: Span, x: i64) -> bool
    ensures result == (s.lo <= x < s.hi)
    = s.lo <= x < s.hi

fn extend(s: *Span, end: i64)
    requires owns(s)
    requires s.hi <= end
    ensures s.lo == old(s.lo) && s.hi == end
{
    s.hi = end
}
```

The signed model requires a nonempty layout of at most 32 contiguous
words. It excludes unions, padding, C records and pointer fields.
By-value records use declaration order in the logical model. For
example, `Span` corresponds to `[2]Int64`. The separate VC and cubical
exports for this model cover by-value records. Borrowed records use
the compiler's spatial checks.

## Indices and entry values

[examples/verified_arrays.jhp](../examples/verified_arrays.jhp)

```jihoop check
verified fn replace(a: [3]i64, i: i64, x: i64) -> [3]i64
    ghost first = a[0]
    requires 0 <= i && i < 3
    ensures (i != 0 || result[0] == x) && (i == 0 || result[0] == first)
    ensures (i != 1 || result[1] == x) && (i == 1 || result[1] == old(a[1]))
    ensures (i != 2 || result[2] == x) && (i == 2 || result[2] == old(a[2]))
{
    var copy = a
    copy[i] = x
    copy
}

verified fn get(a: [3]i64, i: i64) -> i64
    requires 0 <= i && i < 3
    ensures at_index(a, i, result)
{
    a[i]
}
```

For both reads and writes the checker first proves `0 <= i` and `i < N`.
It then splits on feasible positions and reads or updates just that
element. Change `i < 3` to `i <= 3` to see a possible out-of-bounds access.

Direct subscripts in contracts such as `a[0]` require in-range integer
literals or [bound indices](symbolic.md#quantify-over-a-fixed-range).
`at_index(a, i, x)` means that `i` is in bounds and selects `x`.
Use `old` to refer to entry values. A `ghost` declaration before the
preconditions names an entry expression for use only in specifications.

### Select and update whole rows

The same index check applies to a local array of fixed `i64` rows or
records made of signed words. This function replaces one row and returns
the other. Both words of the returned row keep their original values.

```jihoop check
verified fn keep(i: i64, x: i64) -> [2]i64
    requires 0 <= i && i < 2
    ensures result[0] == 1 - i && result[1] == 11
{
    var rows = [[0, 11], [1, 11]]
    rows[i] = [i, x]
    rows[1 - i]
}
```

Try returning `rows[i]` to see a counterexample. A spread such as
`[0, ..rows[i], 0]` uses the same checked read.

## Sorting and permutations

[examples/verified_sort.jhp](../examples/verified_sort.jhp)

```jihoop check
// A four-wire sorting network with five compare-exchanges.
verified fn sort4(a: [4]i64) -> [4]i64
    ensures sorted(result)
    ensures permutation(result, old(a))
{
    var b = a
    if b[0] > b[1] { let t = b[0]; b[0] = b[1]; b[1] = t }
    if b[2] > b[3] { let t = b[2]; b[2] = b[3]; b[3] = t }
    if b[0] > b[2] { let t = b[0]; b[0] = b[2]; b[2] = t }
    if b[1] > b[3] { let t = b[1]; b[1] = b[3]; b[3] = t }
    if b[1] > b[2] { let t = b[1]; b[1] = b[2]; b[2] = t }
    b
}
```

`sorted` checks adjacent elements for nondecreasing order. Returning
a constant array would satisfy this condition alone. The separate
`ensures permutation(result, old(a))` clause matches each output on
each return path to an unused input with the same affine expression.
This preserves multiplicities. Matching can fail when equality follows
only from path constraints. Callers can use the ordering guarantee.
The checker verifies the permutation witness inside the callee only.

## Binary search and termination

[examples/verified_fixed_search.jhp](../examples/verified_fixed_search.jhp)

```jihoop check
// Half-open search interval. Every input must exit within three rounds.
verified fn binary_search(a: [7]i64, key: i64) -> i64
    requires sorted(a)
    ensures search_result(a, key, result)
{
    var lo = 0
    var hi = 7
    while lo < hi unroll 3 {
        let mid = lo + (hi - lo) / 2
        let probe = a[mid]
        if probe == key { return mid }
        if probe < key { lo = mid + 1 } else { hi = mid }
    }
    -1
}

// The search contract proves that a nonnegative result is in bounds
// and that reading it gives the requested key.
verified fn find_or(a: [7]i64, key: i64, fallback: i64) -> i64
    requires sorted(a)
    ensures result == key || result == fallback
{
    let i = binary_search(a, key)
    if i < 0 { fallback } else { a[i] }
}
```

`search_result(a, key, i)` requires a matching index or `-1` exactly
when the key is absent. Any matching position works for duplicate keys.
`find_or` uses this contract to prove both safety and the value of a read.

`unroll k` accepts bounds from 1 to 64. The bound can use integer literals,
module constants of type `i64`, length parameters, fixed array lengths and
checked arithmetic (`+`, `-`, `*`, `/`, `%`). In the
[span example](../examples/verified_span.jhp), `unroll N` and
`unroll xs.len` give the same bound for `xs: [N]i64`. Each iteration
counts even if a `for` guard skips its body. Verification fails if the guard
can still hold after the last iteration. Try lowering the bound to 2.
The executable keeps the loop. When both operands are constant on the
current path, the verifier can evaluate [signed division](symbolic.md#divide-signed-words)
directly after checking its guards.

Write `unroll` on its own to [infer a bound](symbolic.md) from the
reachable paths. Run `jihoop check --explain` to see the bound. For
longer loops use an invariant and a decreasing measure.

## Binary search on a slice

Open the [editable binary search](https://jihoop-lang.github.io/jihoop/?example=binary_search#playground)
and choose **Try lo = mid**. When only one element remains, that assignment
can leave the interval unchanged. Select the highlighted `decreases` clause
to inspect the failed condition. Restore the update to check it again.

[The standard search](../lib/std/verified/search.jhp) takes a read-only
[slice](language.md#slices) of any valid length, including zero. Its
`sorted(a)` precondition allows duplicate keys. The interval shrinks on
every back edge, so no unrolling bound is needed.

```jihoop check
// Any matching index is allowed when a key occurs more than once.
pub verified fn binary_search(a: []i64, key: i64) -> i64
    requires sorted(a)
    ensures search_result(a, key, result)
{
    var lo = 0
    var hi = a.len
    while lo < hi
        invariant 0 <= lo && lo <= hi && hi <= a.len
        invariant search_range(a, key, lo, hi)
        decreases hi - lo
    {
        let mid = lo + (hi - lo) / 2
        let probe = a[mid]
        if probe == key { return mid }
        if probe < key { lo = mid + 1 } else { hi = mid }
    }
    -1
}
```

For an arbitrary nonnegative position `k`, `search_range(a, key, lo, hi)`
says that if `k < a.len` and `a[k] == key`, then `lo <= k < hi`.
At a probe the checker considers positions before, at and after the
midpoint and positions beyond the slice. Order relates the two elements
only for valid positions. This proves that discarding either side cannot
lose a match. Removing `requires sorted(a)` breaks that proof.

Here `hi - lo` is nonnegative, so the verifier rules out the negative
dividend branch and introduces a quotient `q` with `0 <= hi - lo - 2*q < 2`.
It checks
the subtraction, addition, byte offsets and access bounds in the body.
The kernel replays the linear contradictions. The interpretation of
division, order and the quantified position belongs to the symbolic checker.

Each `[]i64` or `[var]i64` parameter borrows a live, initialized
[buffer](heap.md#runtime-sized-buffers) of the indicated length. Only a read-only slice may have the separate
`requires sorted(a)` clause. Write `search_range` and `search_result` as
separate positive clauses. A fixed array in the same signature still uses
the fixed-length rules for its own order and search clauses. Insertion
induction tracks a pair of neighbors and cannot also track an arbitrary
search position in that buffer. A verified caller can reuse the match at the
returned index on a read-only buffer. Ordinary callers must ensure order,
storage validity and freedom from concurrent changes themselves.

```sh
out/jihoop check --proof out/search.jpc examples/verified_search.jhp
out/jproof out/search.jpc
out/jihoop run -O3 examples/verified_search.jhp
```

[The example](../examples/verified_search.jhp) includes a verified caller
and tests duplicates, an empty view and a 4097-element arena allocation.
Build the independent arithmetic checker with `out/jihoop build jproof --offline`.

## Copy between slices

Use `import std.verified.slices { copy }` for a [checked copy](../lib/std/verified/slices.jhp).
The procedure returns no value. Its postcondition describes every destination
word using the source at function entry. The quantified invariant also
proves `0 <= i` and bounds the prefix by both lengths.

```jihoop check
verified fn copy(dst: [var]i64, src: []i64)
    requires dst.len == src.len
    requires disjoint(dst, src)
    ensures forall(i, 0, dst.len, dst[i] == old(src[i]))
{
    var i = 0
    while i < dst.len
        invariant forall(j, 0, i, dst[j] == src[j])
        decreases dst.len - i
    {
        dst[i] = src[i]
        i += 1
    }
}
```

For each pair containing a writable slice, state a separate
`requires disjoint(a, b)`. The two views must cover nonoverlapping
storage. Read-only views may overlap. A verified caller can pass
separate buffers or prove that two ranges in one buffer are disjoint.
An ordinary caller must supply valid views and meet all preconditions.
The compiler inserts no alias check.

## Borrow disjoint ranges in one slice

[This example](../examples/verified_windows.jhp) copies the second half
over the first. At destination index `k`, the source is at `n + k`.
Knowing every source word equals `x` establishes the result for the
whole slice, including when `n == 0`.

```jihoop check
import std.verified.slices { copy }

verified fn duplicate(a: [var]i64, n: i64, x: i64)
    requires n >= 0 && a.len == 2 * n
    requires forall(k, n, a.len, a[k] == x)
    ensures forall(k, 0, a.len, a[k] == x)
{
    copy(a[..n], a[n..])
}
```

The checker verifies `0 <= lo <= hi <= a.len` for each `a[lo..hi]`.
An empty view overlaps nothing. Nonempty views may touch at their
endpoints. Try replacing the source with `a[..n]` to see the separation
check fail. A caller may reuse entry facts about a writable source at
translated positions until the first possible write. A loop that could
write the source also invalidates these facts.

The checker tracks one arbitrary index across all slices, with a
separate entry and current value per buffer. A store updates only
the matching view at the selected index. Loop induction forgets every
possibly written buffer. A verified call updates only the borrowed
ranges and preserves positions outside them. Raw pointer permissions and insertion
sort induction retain their single-buffer rules.

Inside a quantified loop invariant, `old(a[j])` refers to the element
at function entry. Writes before the loop count too. The in-place
[`swap`](../lib/std/verified/slices.jhp) proof tracks the exchanged prefix
and the unchanged suffix separately.

```jihoop check
verified fn exchange(a: [var]i64, b: [var]i64)
    requires disjoint(a, b)
    requires a.len == b.len
    ensures forall(j, 0, a.len, a[j] == old(b[j]) && b[j] == old(a[j]))
{
    var i = 0
    while i < a.len
        invariant forall(j, 0, i, a[j] == old(b[j]) && b[j] == old(a[j]))
        invariant forall(j, i, a.len, a[j] == old(a[j]) && b[j] == old(b[j]))
        decreases a.len - i
    {
        let temp = a[i]
        a[i] = b[i]
        b[i] = temp
        i += 1
    }
}
```

Omitting the suffix loses the values needed for the next exchange.
The [round trip](../examples/verified_swap.jhp) uses two calls to show that
each element returns to its original value. Each call takes its own
logical snapshot. The generated code needs only one temporary word.

Try [the example](../examples/verified_slices.jhp) to copy a subrange
and compute pointwise maxima from two overlapping read-only inputs.

```sh
out/jihoop run -O3 examples/verified_slices.jhp
out/jihoop check --vc-core out/slices.jvir examples/verified_slices.jhp
out/jihoop check --vc-proof out/slices.jvc examples/verified_slices.jhp
out/jproof out/slices.jvc out/slices.jvir
```

## Cell ownership and separation logic

[examples/verified_cells.jhp](../examples/verified_cells.jhp)

```jihoop check
verified fn swap_cells(p: *i64, q: *i64) -> i64
    ghost before = *p
    requires owns(p) ** owns(q)
    ensures *p == old(*q)
    ensures *q == before
    ensures result == *p
{
    let t = *p
    *p = *q
    *q = t
    *p
}

// The third cell stays in the caller's frame.
verified fn framed_swap(p: *i64, q: *i64, r: *i64) -> i64
    requires owns(p) ** owns(q) ** reads(r)
    ensures *p == old(*q) && *q == old(*p)
    ensures *r == old(*r) && result == old(*r)
{
    swap_cells(p, q)
    *r
}

verified fn demo(a: i64, b: i64) -> i64
    ensures result == b
{
    var x = a
    var y = b
    var saved = 42
    framed_swap(&x, &y, &saved)
    x
}
```

Write one spatial precondition after any ghosts and before ordinary
preconditions. Each `*i64` parameter must designate one initialized,
aligned cell live throughout the call. `owns` allows reads and writes.
`reads` allows only reads. Cells joined by `**` must be disjoint,
even for read-only permissions.

Verified callers can pass incoming cells or take `&x` of a mutable
`i64` local in the outermost function block. Passing two aliases of the
same cell to `swap_cells` fails. Permissions return after the call.
Only writable cells passed to the callee receive fresh values constrained
by its postconditions. The frame rule preserves `r` across `swap_cells`.

For a record pointer, `owns` and `reads` cover all fields. A caller can
lend individual fields to separate parameters. Lending both `&s` and
`&s.hi` in the same separating conjunction fails because their storage
overlaps. An unrestricted write to the record invalidates the previous
value of every field. Include any preserved fields in the postcondition.

You can pass slices of a fixed array in the outermost function block,
including disjoint ranges of one array. The checker proves both endpoints
and considers every possible index within the fixed extent. A writable
slice needs a mutable array or an owned array field. A call refreshes
only the words inside its writable ranges. Use `unroll` for loops that
change local storage through a borrowed view.

## Scope of the guarantee

- Ordinary callers must meet all preconditions themselves. Permissions
  have no runtime checks. Only [structural contracts](structural.md)
  support returning owned nodes. Arbitrary pointer arithmetic is unsupported. Use `unroll` for loops with scalar
  cell effects. See [inductive memory proofs](heap.md) for buffer loops,
  allocation, release and recursive predicates.
- By-value arrays have at most 32 elements. Each path has at most 32 independent
  symbols including call results and refreshed cells. Branching can
  exhaust the work budget sooner.
- Verification targets unoptimized Core. The kernel replays arithmetic
  contradictions. The checker trusts lowering, path partitioning,
  permutation matching and cell permissions. Machine code correctness
  remains outside the guarantee.
