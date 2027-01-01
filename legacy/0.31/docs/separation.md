# Separation logic and standalone replay

A `.jsl` file states heap propositions and gives their proofs. `jihoop prove`
finds matching resources and emits a certificate. `jproof` checks each
recorded choice. Neither tool requires an external SMT solver. Run these
commands from the repository root.

```sh
./bootstrap/stage1
out/jihoop prove examples/separation.jsl -o out/logic.jpc
out/jproof out/logic.jpc
out/jproof out/logic.jpc examples/separation.jsl
```

Passing the source in the second replay command also checks that the
declarations and proof steps match, ignoring comments and whitespace.
Without a source, replay checks the statement embedded in the certificate.
The checker runs independently of the compiler and Core. The two tools
share the [separation rules](../proof/separation.jhp).

## Write an induction proof

The [complete example](../examples/separation.jsl) converts list
representations, preserves a frame, releases a ternary tree and swaps cells.

```jsl
// A value and a tail pointer per node. The base case owns no memory.
predicate Chain {
    empty = nil;
    link = cell(_, Chain);
}
predicate List {
    stop = nil;
    more = cell(_, List);
}
predicate Rose {
    leaf = cell(_);
    fork = cell(_, Rose, Rose, Rose);
}

lemma convert(x) requires Chain(x) ensures List(x) {
    unfold Chain(x) {
        case empty() { fold List(x) by stop(); }
        case link(v, t) {
            induct convert(t);
            fold List(x) by more(v, t);
        }
    }
}

lemma framed(x, p, v)
    requires cell(p, v) ** Chain(x)
    ensures List(x) ** cell(p, v)
{
    apply convert(x);
}

proc dispose(x) requires Rose(x) ensures emp {
    unfold Rose(x) {
        case leaf(v) { free cell(x, v); }
        case fork(v, a, b, c) {
            free cell(x, v, a, b, c);
            induct dispose(a);
            induct dispose(b);
            induct dispose(c);
        }
    }
}

proc swap(p, q, a, b)
    requires cell(p, a) ** cell(q, b)
    ensures cell(p, b) ** cell(q, a)
{
    read cell(p, a);
    alloc tmp = cell(a);
    write cell(p, a) as cell(p, b);
    read cell(tmp, a);
    write cell(q, b) as cell(q, a);
    free cell(tmp, a);
}
```

- `emp` is the empty heap. `nil(x)` asserts an empty heap and a null
  address. `cell(x, a, b)` exclusively owns a record at `x` with values
  `a` and `b`. `**` separates disjoint footprints. An underscore field
  places no ownership requirement on the stored value.
- A `predicate` denotes a least fixed point. Constructors use `nil` or
  `cell(...)`. Fields can name an earlier predicate or the predicate
  being defined. At least one constructor must avoid self-reference.
- `unfold` requires every case in declaration order with fresh field
  names. Each case proves the entire postcondition, so unfolding ends
  the block. `fold ... by ...` consumes the record and its children.
- A `lemma` proves entailment without changing the heap. `apply` uses an
  earlier rule and preserves the unused frame. `induct` uses the current
  rule on an unchanged strict subheap of the first precondition atom.
  Refolding or replacing that resource through a call loses this privilege.
- A `proc` proves a contract for abstract heap commands. `read`, `write`
  and `free` require the current record. Writes preserve address and width.
  `alloc` binds a fresh name. `forget nil(x)` discards a null fact.
  No resources outside the postcondition may remain at return. These
  commands operate in the proof model. They have no automatic binding
  to a `.jhp` function.

## Verified standard collections

Run the [client](../examples/verified_library.jhp) with
`out/jihoop run examples/verified_library.jhp`. Importing `std.verified`
checks the bodies of its `pub verified fn` declarations. Individual
submodules can also be imported directly.

```jihoop check
import std.verified as verified

verified fn swap_back(a: i64, b: i64) -> i64
    ensures result == a
{
    var x = a
    var y = b
    verified.cell.exchange(&x, &y)
    verified.cell.exchange(&x, &y)
}

fn main() -> i64 {
    var root = verified.tree.insert(null, 5)
    root = verified.tree.insert(root, 3)
    root = verified.tree.erase(root, 5)
    let found = verified.tree.contains(root, 3)
    verified.tree.drop_tree(root)
    if found == 1 && swap_back(7, 0) == 7 { 0 } else { 1 }
}
```

| Module | Operations and requirements |
| --- | --- |
| [list](../lib/std/verified/list.jhp) | `push` adds a head. `pop` releases the head and returns the tail, or returns `null` for an empty list. `reverse` rewires existing nodes. `prepend_reverse` requires separate inputs. `clear_list` zeros payloads and `drop_list` releases the list. |
| [tree](../lib/std/verified/tree.jhp) | On a strict BST, `insert` and `erase` return the updated root. `contains` borrows the tree and returns 1 or 0. `join_ordered` requires disjoint trees with all keys of the first below those of the second. `drop_tree` releases the tree. For general trees `clear_tree` zeros values, losing strict ordering on multi-node trees. |
| [buffer](../lib/std/verified/buffer.jhp) | `fill`, `reset` and `insertion_sort` require exclusive access to a valid contiguous buffer of nonnegative length. |
| [interval](../lib/std/verified/interval.jhp) | A checked signed midpoint supports [induction in both directions](kernel.md#induction-over-signed-intervals) between ordered endpoints. |
| [matches](../lib/std/verified/matches.jhp) | `sort_equal_range` sorts a writable slice in place and finds all copies of a key. |
| [functional](../lib/std/verified/functional.jhp) | Verified signed slice operations with concrete predicates, mappers and reducers. |
| [scan](../lib/std/verified/scan.jhp) | `next_match` searches a read-only suffix. `next_start` advances past a hit. |
| [stability](../lib/std/verified/stability.jhp) | [Stable sorts agree](structural.md#why-a-stable-sort-has-unique-positions) on each value and both directions of the permutation, including ties. |
| [agreement](../lib/std/verified/agreement.jhp) | [Compare the wrapper with two separate calls](structural.md#compare-the-wrapper-with-two-separate-calls) on both cuts and every live position. |
| [transport](../lib/std/verified/transport.jhp) | [Reuse proofs and bounded indices](kernel.md#reuse-a-proof-after-replacing-a-function) along a path between implementation results. |
| [locations](../lib/std/verified/locations.jhp) | [Cursor laws](structural.md) connect the scan to the stable permutation and both binary search bounds. |
| [cell](../lib/std/verified/cell.jhp) | `exchange` swaps two disjoint writable cells and returns the new first value. |

Import each slice operation from its own module when using a subset.
For example, `import std.verified.functional.filter { filter }` loads just
the filter loop. The [collection example](../examples/verified_collections.jhp)
uses all seven operations through `import std.verified.functional as seq`.
With `--certified`, every loaded generic needs a verified specialization,
including names outside a selective import list. An unused generic in
that scope reports `JH1046`.

### Node lifetimes in ordinary functions

`cons` and `fork_tree` each allocate one [heap node](../lib/std/heap.jhp).
Every returning path must release it or transfer ownership. A shallow
`free_list_node` or `free_tree_node` leaves the children live. In this
example, `reverse` preserves the identity of both nodes. Freeing the new
head leaves the original head available through its old pointer.

```jihoop check
import std.heap { cons, free_list_node }
import std.verified.list { reverse, drop_list }

fn main() -> i64 {
    let last = cons(7, null)
    let first = cons(3, last)
    let root = reverse(first)
    let ok = root == last && root.next == first
    free_list_node(root)
    drop_list(first)
    if ok { 0 } else { 1 }
}
```

The compiler follows known child links, checks for cycles and shared
descendants, and invalidates aliases on a recursive drop. A BST update
can replace nodes, so use its returned root. The compiler can track
constant keys in sorted order across updates. It checks a custom recursive
predicate against each known payload or a matching postcondition.

An ordinary helper can return a structure whose individual links are
unknown to the caller. Use the returned root in this case and release it
with `drop_tree` or `drop_list`. A shallow free requires a separately
tracked node.

This analysis covers local allocations and the links and effects visible
at a call. It can reject code when it cannot recover a link or prove
the key order. It does not infer an invariant for an unbounded loop
that builds a graph. A caller outside the analyzed program must still
supply live, disjoint inputs satisfying the declared predicates.
The ordinary lifetime checks run at compile time and do not add paths
to the standalone [structural proof](structural.md).

## Reconstruct verification conditions from Core

Use `--vc-proof` to export a program with evidence for the paths through it.
The [lower bound example](../examples/verified_lower_bound.jhp) includes
the imported search routine and two callers. Each caller uses a different
half of the partition to justify a read. The `first_hit` theorem proves a
boundary for 4097 elements. Replay also covers the views of the local
array passed from `main`. Use `--certified` to include that caller and
the imported functions in the same proof scope. Run the example with
`out/jihoop run --certified examples/verified_lower_bound.jhp`.

```sh
./bootstrap/stage1
out/jihoop check --certified --vc-core out/bounds.jvir examples/verified_lower_bound.jhp
out/jihoop check --certified --vc-proof out/bounds.jvc examples/verified_lower_bound.jhp
out/jproof out/bounds.jvc out/bounds.jvir
```

Use ASCII function names of up to 256 bytes for `--vc-core` and
`--vc-proof`. Arguments and local variables can use Unicode names.

After ordinary source checks, `-O0 --vc-core` validates the graph structure
without requesting a separate set of arithmetic witnesses. Keep the
`.jvir` from a trusted build of the intended program. With two arguments,
`jproof` requires an exact match of the target pointer width,
function table, contracts, instructions and loop annotations. With just
`out/bounds.jvc` it checks the program inside that file. An author could
substitute a different correct program or weaken its contract. Comparing
against a separately obtained `.jvir` detects either change.

A `JVC 1` file starts with the Core snapshot through `end-core`. The
checker symbolically executes every listed function. Calls normally
target an earlier declaration. A function with a `decreases` line can
also call itself after proving progress from its entry arguments.

For a bounded loop the reader counts each successful entry, including
one that ends with `break` or `return`. By default, the first `unless`
that targets the loop exit tests entry. When several conditions must
hold, `guard` on the `loop` line names the instruction that completes
the test. The reader checks that it belongs to this loop and branches
to its exit. Use a current `jproof` for files with `guard`. Regenerate
older proofs of chained conditions if the first test alone can pass
after the final iteration.

For a [selected row](symbolic.md#check-a-row-or-an-array-field), the
`permutation` line lists the first input word followed by one
`axis slot count stride` per variable dimension, innermost first.
The stride counts words and must cover the inner range. The checker
proves each index bound on every return path, checks the whole range
against the input layout and requires an `array_case` refutation to
skip a row. Use a matching `jproof` for files containing `axis`.
Fixed rows still use the single input offset.

When several postconditions contain alternatives, a `reduce-call` line
in the obligations selects a shorter derivation for one call. The checker
substitutes the actual arguments and reconstructs the comparisons. An
alternative that adds only true constant inequalities already covers
the incoming path. To eliminate a false comparison, the proof must close
each of its cases with a `call_condition` refutation. Other alternatives
remain available to the caller. This leaves the expected Core unchanged.
Use a matching `jproof` for new certificates. It also accepts earlier
certificates that enumerate every combination.

When disproving `(c && a) || (!c && b)`, a `split-if` line asks the
checker to compare both occurrences of `c`, including every operand
and array range. If they match, the checker considers `c && !a` and
`!c && !b` separately. Both branches still need refutations. This
avoids pairing failures from mutually exclusive branches of a callback.
The same Core also accepts the longer derivation without `split-if`.

For a procedure such as `fn idle() {}` in a [verified module](modules.md),
the function header records zero result slots. When the procedure has no
buffer, a separate `unit` line must follow the header. This makes an omitted
result detectable. Even an empty frame can use `return 0 0`, since returning
`()` reads no slots.

For [mutual recursion](../examples/verified_halves.jhp), `mutual 2`
groups the next two functions. Forward calls must stay inside the group.
The reader checks the input and result slots against the actual target
declaration before executing any function. Every group member needs a
measure of the same arity. Each call within the group must prove a
decrease, including calls to earlier members. The `lex` prefix records
the arity of a tuple measure in a function or loop. The checker proves
nonnegative source values, then nonincrease on each tied prefix and a
strict decrease at the last component when all earlier values tie.

It reconstructs the hypotheses for each branch, checks signed arithmetic and access bounds, and proves call guards and return
conditions. For induction it checks the initial invariant, forgets all
potential writes and checks preservation and a decreasing nonnegative
rank on back edges. A slice uses one arbitrary index. A load must also
prove that its byte offset equals eight times its checked index.
In a contract, `old(a[i])` denotes the entry sample. It equals `a[i]`
in a precondition and remains fixed across stores and calls in loop
invariants and postconditions. Each callee has its own entry samples.

For [insertion sort](structural.md), `sorted_permutation s` names a single
writable buffer at slot `s`. The `prefix i` and `inserting i j` loop
annotations identify the frontier and cursor slots. Replay checks the
adjacent pair directly. It rejects calls, unrolling and arbitrary sample
formulas in this fragment. A `stable_permutation s` header also requires
a `stable_swap` proof of strict descent of the original keys for each
transposition. The ordinary `sorted_permutation s` header permits ties.

The compiler and `jproof` both follow order from a verified sort
into a later [search](symbolic.md). On each path, the actual argument
must start at zero and span the original buffer. Both endpoints are
compared as affine expressions. Sorting a prefix or a shifted view
cannot establish order for the entire allocation. A store through
any alias or another call with write access discards that fact for
the affected buffer. A loop that may write drops the order facts for
all mutable buffers at its head.

A `stable_call s` header carries this proof through a
[wrapper](../lib/std/verified/matches.jhp). There must be one writable
buffer. Direct stores are forbidden. Each writable call must run a
verified stable insertion over the full buffer. Every return requires
a completed sort. Read-only calls and ordinary postconditions can
observe the updated slice. Replay derives the position maps from
the verified stable permutations along that path.

For [multiple slices](../examples/verified_slices.jhp), one `buffer` line per
view gives the base and length slots, write permission and order assumption.
Every writable view is separate from all the others. The `cellat` and
`oldcellat` operands name the base slot of the current and entry sample.
The checker traces each address and call argument back to its original
buffer and checks the corresponding permission and extent.

An integer caller with no buffer parameters can borrow up to 32 adjacent
`i64` slots of a local array. The `local` instruction records the result
slot, first array slot, word count and write permission. Replay checks
initialization, byte offsets, lengths, disjointness for writes and any
required ordering. A call can change only the words in its writable
views. Replay applies the postcondition to each updated word with its
own old value. For a varying offset or length, replay first proves the
bounds and then checks every possible position. A `view` can end at the
array limit. Each load or store needs a separate `address` strictly
inside the array. A successful `is_sorted` call establishes order only
for the words it saw. A later write cannot reuse the comparison for a
new value. Use bounded loops and `-O0` for these VC exports.

For [in-place updates](../examples/verified_update.jhp), the checker
instantiates a quantified input condition at a checked load. At a loop
head it can also use a proved invariant clause about current elements.
The scalar variables in that clause keep their values from the loop
head. Every referenced buffer must supply a load at the same index.
A store or writable call invalidates these facts about mutable inputs.
A later invariant cannot reuse a mutable load from before that write.

For [subviews](../examples/verified_windows.jhp), `endpoint` permits an
index equal to the extent. A `view` instruction adds the checked offset
to the original start and cannot itself authorize a load or store. The
checker requires an `address` with a strict upper bound for that. When
two arguments share an origin and either allows writes, `call_disjoint`
must rule out overlap. The checker reconstructs both ranges from the
actual slots. It preserves the observed word outside each writable
range and translates quantified contracts to relative indices inside it.

For [signed division](../proof/vc/division.jhp), both `div` and `mod`
require proof that the divisor is nonzero and that the quotient fits.
The checker explores each possible sign and computes quotient bounds
from the operands. With a symbolic product it separates the case
`|x| < |d|`, where the quotient is zero. Otherwise `|q|` and `|d|` are
at least one, so `|q*d| >= |q| + |d| - 1`. On each path it recovers
the remainder as `x - q*d`. A second operation can reuse the pair
only when both operand forms match in order.

For a signed `and` instruction the checker recovers a contiguous low
mask from the actual operands. It introduces a fresh integer quotient
and reconstructs both residual bounds, even for negative inputs. The
`narrow` instruction used for 32-bit addresses has its own pointer rule.

The checker rebuilds symbolic products from their factors before
discharging each obligation. It reads bounds from the reconstructed
rows, checks all four corners with [signed interval arithmetic](../proof/interval.jhp)
and recognizes equal factors by comparing every coefficient. A proof
file cannot supply its own interval or label a product as a square.

Each `vc` record identifies a serial number, function, instruction,
purpose and number of terms. A leaf selects a reconstructed hypothesis
by zero-based position and supplies a positive weight and a rounding
divisor. A `cut w d n` term combines its next `n` terms, checks that
every resulting coefficient is divisible by `d`, rounds the constant
down to a multiple of `d` and then applies weight `w`. The checker
reconstructs each intermediate sum from the leaves. A branch with
zero terms is explored. A required obligation needs a refutation.
For a postcondition, call guard or loop invariant, a direct query with
zero terms can lead to a second check at a scalar result of a call on
an immutable slice. The reader determines the slice and offset from Core,
checks `probe_lower` and `probe_upper` before using a candidate, and
introduces a fresh cell at that position. Every branch left by the
instantiated contracts must close. The temporary cell and any products
that depend on it go out of scope after this check. See the
[two-key example](symbolic.md#use-two-different-keys).
Removing an obligation and correcting the footer
counts still fails at the missing position. Verification uses the
[standalone reader](../proof/vc.jhp) without the compiler or proof search.

The export includes all verified functions in the compilation, including
imports. It supports integer contracts with products, direct calls and ranked
self-calls, fixed arrays with selection and permutation, and one raw
buffer or multiple slices per function. Unsupported contracts, including finite enum models, ownership
of individual cells, arena operations and structural heap proofs,
stop the export. Use one output option per check outside incremental
sessions. Limits include 128 functions, 8,192 instructions per
function, 32 independent integers per path, 100,000 queries and 8 MiB per
file.

The result concerns the exported, unoptimized Core. It relies on faithful
translation from source, the checker's rules and the stated input and
memory conditions. It does not authenticate the source or validate a
generated executable. See [proof-carrying commands](pcc.md) for executable
checks.

## Compare optimized integer Core

Use `-O3 --vc-proof` to compare the actual Core before and after
optimization. In the [refund example](../examples/verified_refund.jhp)
either argument meets the postcondition `0 <= result`. Only the original
balance is the correct refund. The same example inlines a guarded call
and replaces three loop iterations with a single addition.

```sh
./bootstrap/stage1
out/jihoop check --vc-core out/refund.jvir examples/verified_refund.jhp
out/jihoop check -O3 --vc-proof out/refund.jvc examples/verified_refund.jhp
out/jproof out/refund.jvc out/refund.jvir
out/jihoop check -O3 --vc-core out/pair.jvir examples/verified_refund.jhp
out/jproof out/refund.jvc out/pair.jvir
```

`-O3 --vc-core` also requires a successful equivalence proof before
writing the pair. The first replay pins the original program and contract. The second
also pins the optimized instructions. Obtain the reference graph
independently when checking someone else's proof. A `JVC 2` file includes
the complete `JVC 1` graph followed by the optimized bodies in the same
order. Only the original graph supplies preconditions.

The [reader](../proof/vc/translation.jhp) rechecks each original path
and its postcondition. At each possible return it runs the optimized body
with the same symbolic inputs in a fresh frame. It checks arithmetic
safety and call preconditions again, even for unused results. At each
optimized return it rules out both strict inequalities for every result
word. The `vc` and `ovc` records carry arithmetic evidence for the original
and optimized paths respectively. No optimizer trace or pass name can
establish equality.

This mode accepts pure integer functions with branches, fixed-size
word results, loops bounded by `unroll`, and calls to earlier checked
functions. The reader can reuse a pure call on identical arguments.
If an earlier translation proved that the callee returns a range of
input words, the reader can also reuse those words after checking
the call precondition.
Inlining a function with a weak contract can still leave too little
information to prove equality. Slices, dynamic array transfers,
inductive loops and recursion are outside this mode. The usual resource
limits apply across both graphs. With no `-O3`, the original `JVC 1`
checks remain available. Neither mode checks machine code.

## Certificate formats and trust

```sh
out/jihoop check --proof out/collections.jpc examples/verified_library.jhp
out/jproof out/collections.jpc
out/jihoop check --heap-proof out/paths.jpc examples/verified_bst.jhp
out/jproof out/paths.jpc
out/jihoop check --proof out/arena.jpc examples/verified_arena.jhp
out/jproof out/arena.jpc
```

- `JSEP 1` stores the normalized proof, a `uses` sequence of zero-based
  resource indices and the rule count. Removal swaps the last resource
  into the consumed slot. Replay checks the predicate and every argument
  at each supplied index.
- `JHEAP 1` records nonempty ownership traces by path. `+` grants a fresh
  identity, `?` uses it and `-` transfers or releases it. An identity
  may be granted only once per path. No permissions may remain at exit.
- `JPROOF 1` combines heap traces and linear contradictions. A
  `row w h l ...` represents a nonnegative affine expression with constant
  `h * 2^32 + l` and positive weight `w`. Replay checks that all variable
  coefficients cancel and that the weighted constant is negative.
  A `round k w h l ...` row includes the original numbers. Replay checks
  that every coefficient is divisible by `2^k` for `1 <= k <= 26` and
  rounds the constant down to that multiple. A `roundby d w h l ...` row
  supplies a divisor between 2 and 67108864 directly. Both rules use floor
  rounding on the entire signed constant. A `cut w d` line through its
  matching `endcut` applies that rule to the sum of the enclosed rows
  before weighting the result by `w`. Both formats require nonempty
  cuts and permit at most 32 levels. Older readers reject new rows.

Bundles containing [local arenas](heap.md#local-arenas) use `JHEAP 2` or
`JPROOF 2`. Within a path, `A1` opens handle 1 and `H1` checks that it
is live. `N3@1` grants child 3 to
that handle and `U3@1` checks its use. With both handles live, `T2@1`
moves every child of 1 to 2. A subsequent use must say `U3@2`.
`X3@2` spends that child. All child spends for one handle must be
consecutive and immediately followed by its reset (`R2`) or release
(`D2`). Replay checks that no live child of that handle remains.
Reset keeps the handle live. Plain `?` and `-` cannot act on arena tokens.
A verified `exchange` between a dynamic cell and an arena child records
both uses, such as `?4` for the cell and `U3@2` for the child.

For both versions the reader verifies the included obligations. It trusts
the compiler's extraction of all paths from source and Core, its model of
memory contents and the structural induction rules. Machine
code correctness is outside the guarantee. To check correspondence with
source, regenerate using the same compiler and target and compare the files.
Certificates carry no signature.

Files are limited to 8 MiB. Separation proofs allow 32,000 tokens, 255
interned names including four built-ins, 64 simultaneous spatial resources,
eight fields per record, nine parameters per rule and 48 nested case splits.
