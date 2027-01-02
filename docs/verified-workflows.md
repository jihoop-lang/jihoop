# From a callback to a reusable proof

How many readings exceed a limit? First check that the count is in
range. Then, if the readings come sorted, replace the scan with binary
search and keep the bounds proof for a rank among the matches.

## Check a captured limit

```jihoop run
import std.slice { count }

fn above(xs: []i64, limit: i64) -> i64
    ensures 0 <= result <= xs.len
{
    xs |> count(fn x => x > limit)
}

println(above([1, 2, 2, 3, 5, 6], 2))
```

This prints `3`. The contract also covers empty inputs, repeated
readings and every signed value of `limit`. The compiler specializes
the loop for this predicate. It treats the captured limit as another
input and proves the inferred bound on the loop's result. Change the
lower bound to `0 < result` and the proof fails. An empty slice already
explains why.

From the repository root, try the [example with two predicates](../examples/verified_count.jhp).
If needed, [build the compiler](bootstrap.md) first.

```sh
out/jihoop run examples/verified_count.jhp
out/jihoop check --explain examples/verified_count.jhp
```

Look for `inferred and proved` for both specializations. The first
predicate captures one bound. The second captures two. The
[callback effects example](../examples/callback_effects.jhp) checks the
order of a slice once and reuses that fact after a read-only scan.
A call that may write to the slice can invalidate the fact.

## Replace the scan

The [two implementations](../examples/count_equivalence.jhp) require
`sorted(xs)`. Both prove that the words before `xs.len - result` are at
most `k` and all remaining words are greater than `k`. The scan counts
matches. The other implementation subtracts `upper_bound(xs, k)` from
the length. Using a lower bound instead would count equal keys too.

If the cuts differed, the value at the smaller cut would have to
satisfy both comparisons. The theorem `same_count` uses
`contract at [cut(n, x), cut(n, y)]` to instantiate both contracts at
the two candidate cuts. The bounds on the intervals handle a cut at
the end without reading past the slice.

Now consider a caller with `r: Fin(x)`, a rank strictly below the old
count. The equality from `same_count` lets `move_rank` use `castFin` to
produce a `Fin(y)`. The proof `rank_unchanged` shows that the numeric
rank stays the same. For a general family `P`, the theorem `reuse`
transports a value of `P(x)` to `P(y)`. See [slice certificates](kernel.md)
and the [transport library](../lib/std/verified/transport.jhp).

## Replay both checks

Keep the expected Core and goals from the source you intended to check.
The first replay checks the verification conditions of the programs.
The second checks the cubical proofs and matches each theorem to its goal.

```sh
out/jihoop build jproof --offline
out/jihoop check --vc-core out/count.jvir examples/count_equivalence.jhp
out/jihoop check --vc-proof out/count.jvc examples/count_equivalence.jhp
out/jproof out/count.jvc out/count.jvir
out/jihoop check --cubical-goals out/count.jgoals examples/count_equivalence.jhp
out/jihoop check --cubical-proof out/count.jcube examples/count_equivalence.jhp
out/jproof out/count.jcube out/count.jgoals
out/jihoop check --trust-summary examples/count_equivalence.jhp
```

Expect `matched expected Core` and `matched expected cubical goals`.
The last command reports the rules each theorem uses. This comparison
still relies on the compiler to translate source into Core and goals.
Checking an [optimized Core program](optimization.md) is a separate step.

## Find the first difference

The [common prefix example](../examples/verified_common_prefix.jhp)
compares two read-only slices. They can overlap or have different lengths.
`common_prefix` returns `[i, end]`, where `i` is the number of matching
initial words and `end` is the shorter length. The loop maintains
equality before `i`. The final `forall` ranges over positions below
`end` and requires a mismatch at `i` if it lies in that range. This
proves the prefix is maximal without reading past either input.

Run the example and replay its proof with the checker built above.

```sh
out/jihoop run examples/verified_common_prefix.jhp
out/jihoop check --vc-core out/prefix.jvir examples/verified_common_prefix.jhp
out/jihoop check --vc-proof out/prefix.jvc examples/verified_common_prefix.jhp
out/jproof out/prefix.jvc out/prefix.jvir
```

The program prints `[2, 3]` and then `1 -1 0`. The first comparison
reaches the largest and smallest signed words. `compare` uses `i < end`
to justify both reads and compares the words directly to avoid overflow.
When `i == end`, lengths decide the order. A proper prefix comes first
and two empty inputs compare equal.

## Pick the property you need

| Goal | Working example |
| --- | --- |
| Count matches in any order, including duplicates, and locate each retained word | [Count and filter](../examples/count_filter.jhp) uses the two loops' prefix histories. |
| Prove a maximum came from the input or the initial value | [Left fold](../examples/fold_maximum.jhp) uses an accumulator invariant and interval induction. |
| Fuse two maps while preserving every live result index | [Map fusion](../examples/verified_map_fusion.jhp) allows callers that only observe the final output. |
| Check each concrete type or predicate separately | [Generic functions](../examples/verified_specializations.jhp) and [signed predicates](../examples/verified_predicates.jhp) expose their own certificates. |
| Check a callback over a finite record or variant | [Option and Result](../examples/verified_option.jhp) and [captured records](../examples/finite_callbacks.jhp) use finite enumeration. |
| Store a runtime callback or borrow a local value | [Copied captures](../examples/closures.jhp) and [borrowed captures](../examples/borrowed_closures.jhp) use different lifetime rules. |
| Prove laws for recursive data | [Indexed induction](../examples/indexed_induction.jhp) generalizes the accumulator. [Functor laws](functors.md) reuse identity and composition. |

The [verified collection operations](symbolic.md) work on signed
`i64` slices. They take compile-time callbacks. A runtime closure can
be passed around without selecting a fixed body for symbolic verification.
The [language guide](language.md) describes what the compiler can track
about its effects and storage.
