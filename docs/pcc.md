# Proof-carrying commands

Use `build --certified` or `run --certified` to [verify the complete
systems source](safety.md) and validate the resulting executable.
The Core snapshots must agree on the entry signature, result and output.
An unsupported proof stops compilation before publication or execution.

`build --pcc` requests standalone Core and image replay. For source
contracts and checked signed arithmetic across imports, add `--certified`
or use it alone. An ordinary native build carries no embedded proof.
For [checked actions](checked.md), the compiler verifies the source term
and trusts the native backend.

A recipient can check an executable with `jproof` without running it or
installing the compiler, source tree or an SMT solver. Build both tools
from the repository to try [the example](../examples/pcc.jhp).

```sh
./bootstrap/stage1
out/jihoop check --certified -O0 --core-proof out/demo.jpc examples/pcc.jhp
out/jproof out/demo.jpc --show
out/jihoop build --certified -O3 examples/pcc.jhp -o out/demo
out/jproof out/demo out/demo.jpc
out/demo a b
echo $?
```

Keep an independent `check --certified -O0 --core-proof` export from the trusted
source. Given the image and this reference, `jproof` replays both proofs
and compares the exact pre-optimization Core. Another program with the
same output and status fails this comparison. Use the same target and
proof format. An expected file supplied by the image producer alone
cannot establish provenance.

```jihoop check
import std.verified.cell { exchange }

// The two cells stay in this frame. Only the exit value is observable.
fn main(argc: i64) -> i64 {
    var x = argc
    var y = 5
    exchange(&x, &y)
    y
}
```

After exchange, `x` holds 5 and `y` holds the argument count including the
program name. The checker derives `argc`, so two arguments give status 3.
`--show` displays the inferred [separation procedures](separation.md)
`before` and `after`. Each `xN` identifies one stack cell and each `vN` stands
for an affine value. Allocation begins at first address-taking. A read
preserves ownership, a store replaces the value and returning releases local
cells. The caller retains the cells lent to a callee.

## Straight-line programs with cells

`--core-proof` saves a `JCORE 1` header line, two byte strings each prefixed
by an eight-byte little-endian length, then a `JSEP 1` witness. Each string
encodes the user entry with its direct callees expanded at call sites.
Frames begin with input and slot counts. Instructions contain opcode,
destination, x and y, all 64-bit little-endian words. A call is followed
by its frame, and a return ends the frame.

The standalone interpreter checks initialized slots, live references,
disjoint cell arguments and the absence of escaping references. It derives
both procedures again and replays the resource witnesses against them.
It compares both coefficients of `k * argc + b` modulo 2^64, covering every
input word. Only the result is observable. This checks each supplied pair
of programs. It gives no general theorem about all optimizer passes.

Use standard startup and `main()` or `main(argc: i64)` returning `i64`.
Supported operations include constants, copies, addition, subtraction,
multiplication by a constant, direct calls and single-word stack cell
accesses. Branches, loops, heap allocation, pointer arithmetic and I/O
are outside this fragment. Both snapshots must pass. Each allows 32 nested
calls, 1024 slots per frame, 65536 total slots, 64 cells and nine distinct
symbolic cell contents, subject to the code and separation checker limits.

A checked build uses a dedicated backend. Linux `x86_64` and `aarch64` keep
the certificate beyond the load segment. `wasm32` uses a WASI `proof` custom
section. The footer holds the certificate size, architecture byte and
`JPCCv1` line. Replay reconstructs the canonical image from the checked
result and compares every byte. The process exits with the low eight bits
under the standard ABI and successful argument setup. The checker and
producer share the interpreter, separation rules and image template.
These components, their runtime and the platform must be trusted.
Relating the embedded Core to a particular source file also relies on
the frontend and extraction step. Replay provides no author authentication.
Run it explicitly before executing an image from another party.

## Control flow and arrays

[This command](../examples/pcc_flow.jhp) adds two triangular numbers to the
low byte of `argc`. It computes one with a loop and one by recursion. With
two arguments the result is 3 + 6 + 6 = 15. The input bounds, invariants
and decreasing measures establish signed safety and termination.

```sh
./bootstrap/stage1
out/jihoop check --certified -O3 --core-proof out/flow.jpc examples/pcc_flow.jhp
out/jproof out/flow.jpc --show
out/jihoop build --certified -O3 examples/pcc_flow.jhp -o out/flow
out/jproof out/flow
out/flow a b
echo $?
```

```jihoop check
// Compute the same triangular number twice, by recursion and by iteration.
fn triangle(n: i64) -> i64
    requires 0 <= n <= 7
    ensures 0 <= result <= 7 * n
    decreases n
{
    if n == 0 { return 0 }
    n + triangle(n - 1)
}

fn main(argc: i64) -> i64 {
    var k = argc & 7
    var total = 0
    while k > 0
        invariant 0 <= k <= 7 && 0 <= total && total + 7 * k <= 49
        decreases k
    {
        total += k
        k -= 1
    }
    (argc & 255) + triangle(argc & 7) + total
}
```

The compiler automatically chooses `JFLOW 1` for branches, loops, bit
masks and array bounds checks. It writes two length-prefixed Core graphs. Each has a tag of -1,
a function count and a table starting at main. Each function stores its
arity, slot count, instruction count and five-word instructions. The fifth
word is a label position, a callee index or 4 for a Wasm 32-bit mask. A direct recursive call refers
back to the same function. Unused fields must be zero. The checker validates
all edges and slot indices before following any path.

For each residue `r` from 0 to 255, `--show` prints the full return word
as a function of the unknown quotient `q` where `argc = 256*q + r`.
Every scalar is affine in `q` modulo 2^64. Coefficients of `q` remain
multiples of 256, so masking with `& 7`, for example, yields a constant.
This covers every word, including inputs above 255. Arithmetic supports
addition, subtraction and multiplication by a per-class constant.
Compare two per-class constants or compare the original `argc` with a
constant from 0 to 255. The latter splits the proof into `q < 0`, `q = 0`
and `q > 0`, so `argc == 1` distinguishes 1 from 257. Core comparison
includes negative inputs. Process argument counts are nonnegative, so
the executable needs only the statuses below 256 and those at or above
256. Comparisons such as `argc + 1 > 0` can wrap and are rejected.

Both graphs must finish and agree on both coefficients for every class.
Each class has a budget of 32768 steps, 128 nested calls and 65536
cumulative frame slots per graph. With no entry arguments, one closed
execution covers all launch counts. Each graph then has 262144 steps,
128 nested calls and 131072 cumulative frame slots. Exhaustion rejects the proof without
concluding that the program diverges. Each graph allows up to 128
functions, 8192 instructions per function, 1024 slots per frame and
512 KiB total. Copies, loads and stores cost one step per word.

[An array example](../examples/pcc_array.jhp) updates a dynamic index
and passes the array by value. [A slice example](../examples/pcc_slice.jhp)
borrows part of its caller's array and mutates it. Helpers can take
`i64` and `bool` values, fixed `i64` arrays, [records of signed
words](memory.md), permitted cell and record pointers, `[]i64` and
`[var]i64`. They can return scalar words, arrays, records or `()`. The checker
tracks each reference's remaining span in a live stack frame. Indices
must be constant within a class. A one-past reference cannot be read or
written. A multiword transfer must fit both the reference and its
register range. Shifted overlaps are rejected. Every transferred word
is checked, so references cannot be stored through a pointer or returned.
Heap effects are excluded. Separate cell proofs use `JCORE 1`.

```sh
out/jihoop build --certified -O3 examples/pcc_slice.jhp -o out/view
out/jproof out/view --show
out/view a b
echo $?
```

For three arguments the slice sums to 36 and the updated element is 13,
giving status 49. The dedicated backend stores one status byte per
residue in each applicable range. The checker
replays the graphs, compares the canonical file and independently decodes
the fixed lookup instructions and table address on all three targets.
It checks every entry against the derived status. The instruction decoder
assumes the documented ABI and container layout.

### Output and target checks

`JFLOW 1` can record literal bytes and typed reads of `i64` and `bool`.
You can print a fixed array, a signed record or a nested combination
of up to 32 `i64` words. The checker sees the punctuation, labels and
individual visible words of each argument snapshot. Private fields
contribute only `...`, even inside the declaring module. For example,
`jihoop run --certified examples/verified_split.jhp` prints
`[[1, 2, 3], [4, 5, 6]]`.

For a sum with no payloads, branches select the literal constructor name.
An image with output needs the same bytes and a fixed result across all
inputs. Linux, WASI and Jihoox request one write of up to 4096 bytes.
The host may complete only part of the request. Jihoox requires `main()`
and `--services console` for output. Status-only JX64 commands request no
services. [UEFI](targets.md#x86-64-uefi) uses a separate bit-vector proof.

## Full-word induction and source comparison

The examples below use standalone `--pcc --inductive` with wrapping word
arithmetic. Replay proves the stated Core behavior modulo 2⁶⁴. The source
loops have no invariants. Selecting `--certified` would require these
invariants, termination arguments and proofs of signed arithmetic safety.

Use `--inductive` for a counter that may cross many byte boundaries.
[This example](../examples/pcc_induction.jhp) computes `3*n + 7` twice.
For three arguments including the program name the exit status is 32.

```sh
./bootstrap/stage1
out/jihoop check -O3 --inductive --core-proof out/count.jpc examples/pcc_induction.jhp
out/jproof out/count.jpc --show
out/jihoop build -O3 --pcc --inductive examples/pcc_induction.jhp -o out/count
out/jproof out/count examples/pcc_induction.jhp
out/count a b
echo $?
```

```jihoop check
fn count(n: i64) -> i64 {
    if n == 0 { return 7 }
    count(n - 1) + 3
}
fn main(n: i64) -> i64 {
    var i = n
    var acc = 7
    while i != 0 {
        i -= 1
        acc += 3
    }
    count(n) + acc
}
```

`JINDU 1` carries both Core graphs. The checker reconstructs the proof
on each side of optimization without running the loop or unfolding a call
chain. It compares the full 64-bit results. The same graph size limits
apply. Each function returns one word. A unary function may contain
straight-line code, one loop or one recursive case split. Straight-line
helpers take zero to eight arguments. Substitution at these call sites
has a cumulative budget of 65536 slots. Symbolic execution allows 262144
steps. Calls other than self-recursion must form an acyclic graph.

[The helper example](../examples/pcc_helpers.jhp) combines a loop result,
the original input and the result of a nullary function. These commands
check the result `7 * argc + 11`.

```sh
out/jihoop build -O3 --pcc --inductive examples/pcc_helpers.jhp -o out/helpers
out/jproof out/helpers examples/pcc_helpers.jhp
```

### Checking a sum in two ways

[The summation example](../examples/pcc_sum.jhp) subtracts the recursive
sum from the loop sum. The checker proves the difference is zero for
every 64-bit input, even when the running total wraps.

```sh
out/jihoop check -O3 --inductive --core-proof out/sum.jpc examples/pcc_sum.jhp
out/jproof out/sum.jpc --show
out/jproof out/sum.jpc examples/pcc_sum.jhp
jihoop test quadratic_pcc quadratic_errors quadratic_replay
```

Both helpers have base 0, first difference 1 and second difference 1.
Their result is `choose2(n) + n`, where `choose2(x)` means `x*(x-1)/2`
on the unsigned representative, with exact division before reduction
modulo 2^64. `--show` reports these coefficients on both sides of
optimization, including when `-O3` turns the recursion into a loop.

* At a loop header, initialized slots have candidate forms
  `b + a*n + d*t + q*choose2(n) + r*n*t + s*choose2(t)` for input `n`
  and iteration `t`. For example, after `t` additions the descending
  loop has accumulated `n*t - choose2(t)`. The first two steps suggest
  coefficients. Symbolic execution must prove preservation at `t+1` by
  comparing all six coefficients. The comparison gap must be affine and
  move by +1 or -1 per step. Its unsigned distance to zero gives the exit
  iteration, so the iteration count itself never wraps.
* Recursion tests `n == 0` and calls itself only on `n-1`. The checker
  takes differences at 0, 1 and 2, then verifies the successor equation
  coefficient by coefficient. The step may use a constant multiple of
  the smaller result. Cubic sums, mutual recursion and unsupported control
  flow fail. The proof assumes mathematical call frames and supplies no
  stack-space bound for an ordinary recursive build.
* Substitution has a boundary case. Adding 2^64 to `x` changes
  `choose2(x)` by 2^63 modulo 2^64. For an odd multiplier the checker
  therefore allows a constant or a single unmodified variable as the
  argument. For example, it rejects a triangular sum at `n+1`. An even
  multiplier lets it cancel the division first, provided the resulting
  product stays within degree two.

You can check a Core certificate or executable made from a file with
Unicode identifiers. The optional original-source comparison below
supports ASCII identifiers only.

Passing a source file to `jproof` adds an independent comparison of
full-word results. Supply a well-formed single file with `i64` arguments
and results. Define helpers with up to eight arguments before their
callers and place `main` with zero or one argument last. The reader
substitutes actual arguments in order. It accepts nonnegative decimal
literals up to 2147483647, parentheses, addition, subtraction, affine
products, local `let` and `var` initializers and calls to earlier functions.
Unary functions may also multiply two affine expressions.

A source loop compares a variable with a variable or literal. It may
add or subtract literals and accumulate a variable that itself changes
only by literals. The reader sums the first observed term and its drift,
respecting statement order. A recursive definition starts with a literal
base and adds or subtracts affine terms after the smaller call. The reader
does not type-check arbitrary Jihoop or authenticate files. Another source
with the same result can pass.

For ELF and WASI images, a second decoder checks load addresses and
instructions. It compares immediate coefficients for affine results.
For quadratic results the low byte repeats after 512 inputs because
`choose2(n+512) - choose2(n) = 512*n + 256*511`. A shift by 256 alone
can change the status by 128. The decoder checks the nine-bit index and
all 512 table entries against the closed form. Together these checks
validate a specific source, Core pair and executable under the stated
semantics. The independent reader, Core rules, decoder and target ABI
are trusted. The procedure gives no general proof of compiler correctness.

## Unbounded kernel theorems

```sh
out/jihoop check --offline proof/theorems/balance.jhp
out/jihoop check --offline proof/theorems/avl_minimum.jhp
out/jihoop check --offline proof/theorems/balanced_sets.jhp
out/jihoop check --offline proof/theorems/rb_top_correct.jhp
out/jihoop check --offline proof/theorems/dispatch.jhp
jihoop test structural_theorems tree_insertion tree_query tree_errors flow_proof
jihoop test tree_edits tree_edit_errors avl_delete_errors rb_delete_errors rb_top_errors
```

[The balance model](../proof/theorems/balance.jhp) indexes AVL trees by
height and represents left-leaning red-black trees by 2–3 nodes indexed
by black height. After erasing indices, `avlHeight` computes ordinary
height and `blackHeight` quantifies over every root-to-leaf direction
sequence. The insertion functions preserve these shapes by construction.
An insertion keeps the index or increases it by one. `rotate` proves
in-order sequence preservation for arbitrary subtrees. The kernel checks
these statements without a node bound. They concern functional models.
[The insertion laws](../proof/theorems/order.jhp) compare the entire
in-order sequence with a recursive descent that inserts without rotations.
`insertKeysA` tracks the two repairs passed back by a growing AVL subtree.
`insertKeysB` covers every position in a 2–3 node and a split at the root.
Both allow an arbitrary comparator and suffix. With the natural-number
order, [memberA and memberB](../proof/theorems/membership.jhp) prove
that the inserted key occurs in the final traversal, including when the
descent encounters an equal key. Neither proof assumes a size bound.

[The set laws](../proof/theorems/updates.jhp) quantify over a separate
query key `q`. For both AVL and red-black insertion of `k`, a full
traversal finds `q` afterwards exactly when `q == k` or the original
traversal found `q`. This also rules out losing unrelated keys and
introducing spurious ones. The laws hold even for unordered input.

[Ordered lookup](../proof/theorems/lookup.jhp) compares a single descent
with the complete traversal. At every node, each subtree must itself
be ordered. The left subtree excludes every key greater than or equal
to the root and the right excludes every key less than or equal to it.
`lookupCorrect` proves the two observations agree.

[Strict order](../proof/theorems/sorted.jhp) is equivalent to sortedness
of the entire in-order sequence. The `sameOrder` theorem transfers this
invariant across any sequence-preserving rotation. The
[insertion proof](../proof/theorems/ordered_insert.jhp) constructs an
ordered witness for each descent and carries its order across repairs.
`queryInsertA` and `queryInsertB` therefore need ordering evidence only for
the input. The result comes with its own proof, ready for another update.
`sameQueries` proves both implementations give identical fast lookup
results after inserting any finite list of keys, including duplicates.

[Mixed edits](../proof/theorems/edits.jhp) start from an arbitrary
certified set. The functional deletion specification filters the full
traversal and rebuilds a balanced set. `queryRemoveA` and `queryRemoveB`
prove the selected key is absent and all other answers are unchanged.
`sameEdits` covers any finite history of insertions and deletions.
Two sets that initially agree on a query still agree afterwards, with
the last edit to that key determining the answer. This model rebuilds
the set on each deletion. The mutable library uses local repairs.

[Direct AVL deletion](../proof/theorems/avl_delete.jhp) removes a key
along one search path, extracts a successor when necessary and repairs
the tree on the way back up. Its `Shrink` result records an unchanged
height or a decrease of one level. The [traversal proof](../proof/theorems/avl_delete_order.jhp)
covers both rotations, all three inner balance factors of a double turn
and the case where an even sibling keeps the parent's original height.
[The correctness theorem](../proof/theorems/avl_delete_correct.jhp)
identifies the entire traversal with the filtered sequence, transports
strict order and proves direct deletion agrees with rebuilding on every
query. `directHistory` covers arbitrary interleavings with insertion.
[The minimum proof](../proof/theorems/avl_minimum.jhp) relates the
one-pass extraction to a separate leftmost lookup followed by deletion.
It proves equality of the key, resulting tree and height change.

[Direct red-black deletion](../proof/theorems/rb_delete.jhp) works
bottom up on a 2–3 tree. Its `Deficit` index permits an unchanged black
height or a drop of one. A short child borrows a key from a 3-node
sibling or merges with a 2-node sibling. Only a 2-node parent can pass
the deficit up. The [traversal proof](../proof/theorems/rb_delete_order.jhp)
covers each repair and successor extraction. [`deleteRBKeys`](../proof/theorems/rb_delete_correct.jhp)
proves that the resulting sequence is the original sequence with exactly
the requested key filtered out. Both direct deletion proofs use the
[same order and lookup lemmas](../proof/theorems/delete_order.jhp).

After erasing the indices, [`balancedAfterDelete`](../proof/theorems/balanced_sets.jhp)
checks a black root, no right red links, no adjacent red links and equal
black height on all paths. `sameDirect` proves equal lookup results
for direct AVL and red-black deletion interleaved with insertions after
building from any initial key list. The mutable red-black implementation
repairs on descent, so its shape can differ from the bottom-up model.

The [top-down red-black model](../proof/theorems/rb_top.jhp) follows
the library's choice of repairs. After an initial lookup, a missing key
leaves the tree unchanged. For a present key each plan names the child,
the key passed to the recursive call and the surrounding nodes retained
for repair. A [black 3-node](../proof/theorems/rb_top_black.jhp) descends
into a red pair and returns a black root. A loan from the left can expose
a temporary red right link. The proof establishes that the query is at
least the black key in that case. A [red root](../proof/theorems/rb_top_red.jhp)
can return either color at unchanged black height. At most one black
3-node step separates successive red calls, so induction on black height
suffices.

[The correctness proof](../proof/theorems/rb_top_correct.jhp) derives
membership at each recursive call. When replacing a separator, the
[minimum lemma](../proof/theorems/tree_minimum.jhp) shows that prepending
the leftmost key to the shortened traversal restores the full sequence.
`topKeys`, `orderedTop`, `balancedTop` and `topQuery` prove the filter,
order, color, height and lookup laws. `sameTop` compares the top-down and
bottom-up algorithms after any edit history on the same ordered set.
In `tree-edits/rb-cases`, deleting 0 from a ten-key tree leaves different
roots, 6 and 4 respectively, with the same keys.

## Relate mutable Core to the tree models

Run `jihoop test tree_layers delete_layers pointer_refinement` to check the mutable
[standard library](../lib/std/verified/balanced.jhp) against these models.
The [Core interpreter](../testing/tree_core.jhp) reads unoptimized
`emit-core` output. It runs one lookup iteration on an empty tree and
on every comparison outcome at a node. A back edge must keep the same
query and select a strict child. The [test](../testing/tree_layers.jhp)
uses the observed branches to construct the recursive lookup function.
The kernel proves that function agrees with a full traversal of every
ordered tree, with no height limit.

The [counted lookup](../proof/theorems/tree_bounds.jhp) charges one
visit per nonempty loop iteration. For either [balanced model](../proof/theorems/tree_cost.jhp),
if a search visits at least `2m` nodes, the tree has at least `2^m − 1`
nodes. This logarithmic bound covers hits and misses. Counting each
missing child as an external leaf gives exactly one more leaf than node.
At AVL height `n` the leaf count lies between `F(n+2)` and `2^n`, where
`F` is the Fibonacci sequence starting with 0 and 1. In a red-black
tree of black height `n`, ordinary height lies between `n` and `2n`,
and the leaf count between `2^n` and `3^n`.
Run `jihoop test tree_cost tree_cost_errors` to check the bounds and
examples against the observed Core branches.

For insertion, the interpreter exposes the nodes involved in one update
and gives each remaining subtree an arbitrary height-indexed variable.
A recursive call must consume the selected child exactly once with the
same key and arena. The interpreter assumes the recursive result has the
model's shape. It checks actual field accesses, the final cached heights
and that every node and framed subtree occurs exactly once. For AVL,
`growthCases` proves which repairs can accompany a growing nonempty child.
For a 2–3 node the cases cover all key positions under the assumption
that the two separators are strictly ordered. There are 22 AVL cases
and 28 red-black cases, including both a pending red link and the final
black root. The kernel checks the resulting shapes and the in-order
sequence across repairs. [Five equations](../proof/theorems/transitions.jhp)
link the case expressions to `insertA` and `insertB`.

For [AVL deletion](../testing/tree_delete.jhp), 34 cases cover the empty
tree, unlinking a root with at most one child, both recursive directions,
successor replacement and all repairs after a child shrinks. The
interpreter checks one iteration of `minimum` with and without a left
child. A back edge must select that child. A return must give the last
key. With two live children, `avl_erase` must store this key and remove
it from the right subtree. The [layer equations](../proof/theorems/avl_layers.jhp)
connect that operation to indexed extraction on an ordered tree.
The recursive call still assumes the corresponding indexed result.
`jihoop test delete_frames` checks changes to the selected key, recursive
operation, loop and retained nodes.

For [top-down red-black deletion](../testing/rb_delete.jhp), 35 cases
cover the public guard and root recoloring, the final leaf, both possible
returns from a red root and all direct, loan and merge descents. The interpreter records
the selected subtree **after** any rotations, together with the key
passed to `remove_known`. It checks that a recursive descent consumes
a strict subtree, removes those nodes from the caller's available memory
and supplies an arbitrary return of the required type. A successor lookup
must read the same subtree and the returned key must be passed on.
The [layer equations](../proof/theorems/rb_layers.jhp) determine the
return type from the observed child, including the temporary right red
link. The kernel checks the child, key and final shape against the
top-down plan. The initial guard also reuses the lookup proof.
`jihoop test rb_layer_errors rb_frame_errors` exercises rejected changes
to the Core, including a skipped recursive call and stale heights.

These checks trust the interpretation of Core instructions and field
offsets, the case enumeration and the framing of disjoint, finite trees.
They assume successful fresh allocation, signed comparisons that agree
with the modeled order, and heights that fit in a word. The interpreter
summarizes `height`, `refresh`, `red` and `leaf` only after matching their
Core bodies. The kernel sees the extracted recurrence and transition
equations. It does not interpret memory addresses or the allocator.

The rotation test reads actual unoptimized Core for both pointer rotations,
checks the height helpers against their expected bodies and symbolically
executes field updates with two distinct writable nodes and three disjoint
framed subtrees. It checks cached heights and passes the resulting shapes
and in-order laws to the kernel. This assumes the node layout and heights
that fit in a word.

`out/jproof --refinements` emits 1214 insertion statements.
`out/jproof --deletion-refinements` emits 1214 deletion statements.
Each batch compares the result computed from the indexed input with
the keys, link shape and colors read from the actual heap. Deletion
uses `deleteAVL` and the top-down `eraseTop` so the kernel can compare
the exact shape. The 974 AVL and 240 red-black cases for each operation
cover every occupied rank and every gap on valid inputs through eight
nodes. Run `jihoop test pointer_refinement` to check the batches and
the tampered key and color examples. A kernel proof of complete mutable
updates from machine semantics remains open.

## Hash maps with arbitrary finite probe routes

Run `jihoop test hash_probe hash_probe_errors`. The
[probe model](../proof/theorems/hash_probe.jhp) gives every key its own
finite route through one shared array of slots. Distinct natural number
tags stand for distinct keys and values. Routes may be empty or repeat
a slot. `walkLaw` proves that carrying the first vacancy in the loop
returns the same choice as a recursive search. A matching live entry
wins over every tombstone. The first never-used slot ends the search.

A [legal array](../proof/theorems/hash_lookup.jhp) stores each live key
at most once and reaches that slot on the key's route before any unused
slot. `exactLookup` returns its address and payload or proves the key
absent from the whole array. [Writes](../proof/theorems/hash_update.jhp)
preserve legality and every unrelated key's address and payload. Deleting
a key leaves a tombstone so overlapping routes stay open.

[Count slots](../proof/theorems/hash_count.jhp) using an inventory
that lists each physical slot once and includes every probe destination.
The new count grows only for a fresh insertion and drops exactly on
successful deletion. When each route also visits the entire inventory,
[admission](../proof/theorems/hash_capacity.jhp) depends only on available
capacity and whether the key exists. [`hashHistory`](../proof/theorems/hash_history.jhp)
proves that after any sequence of puts and erases, all queries and
the size agree with a reference dictionary that has no slots.

The [inline specialization](../proof/theorems/hash_four.jhp) checks
that each of the four possible homes visits every position exactly
once, including the wrap from three to zero. `inlineHistory` starts
from an empty table and assumes the bound on the home function.
The library's [Map](../lib/std/verified/hashmap.jhp) still has four
slots.

Run `jihoop test hash_core hash_core_errors hash_core_frames` for the
connection to the implementation. The [Core interpreter](../testing/hash_core.jhp)
checks the bucket mask and uses its independently replayed VC contract
for the home range and wrap. It interprets four loop entries, 320 body
cases and 20 exits from `emit-core -O0`. Each body case fixes one
position, probe count, saved vacancy and slot class. The only accessible
slot is the current one. A back edge must preserve the map and key,
advance the index modulo four and increment the probe count.

The interpreter reconstructs an untagged return index and the responses
of `get`, `put` and `erase` for every possible index and slot state,
including the failure sentinel. The [kernel proof](../proof/theorems/hash_core.jhp)
recovers the tag, checks both new counts against the capacity, rules out
deletion underflow and connects these responses to `hashHistory` from
an empty map. This proof assumes faithful Core emission, the interpreter,
the case split, valid exclusive access to the map and the 24-byte entry
layout with the count at offset 96. It covers clients using these methods
and treating returned pointers as temporary read-only borrows. The
optimizer and machine code remain outside this argument.

### Dynamic tables

The [generic map](../lib/std/hashmap.jhp) copies values out of the
table and reports a fresh insertion with `true`. It has no persistent
tombstones. The [fast search proof](../proof/theorems/hash_scan.jhp)
allows lookup to stop at the first non-live entry when the array is
clean. It covers the empty-table shortcut and the return value on
replacement. A separate traversal of the physical inventory recovers
the same values and size as probing a legal array.

[Rehashing](../proof/theorems/hash_grow.jhp) scans that inventory in
reverse list order so an inventory of descending addresses models the
increasing copy loop. Every live source entry reaches a fresh slot in
an initially empty destination with enough capacity and complete probe
routes. The two arrays can use different homes and sizes. [`growReady`](../proof/theorems/hash_growth.jhp)
proves that starting with eight slots or doubling leaves room for a
new entry. `growAndPut` then agrees with an ordinary dictionary update.
Run `jihoop test hash_growth hash_growth_errors programs/hashmap`.

Run `jihoop test hash_shift hash_shift_errors` for
[backward-shift deletion](../proof/theorems/hash_delete.jhp).
`shiftDelete` assumes a legal array without tombstones. A nonempty
inventory must have a free slot. Each address starts a simple turn
covering the array, and key probes and these turns follow the same
successor. The proof derives a [first gap](../proof/theorems/hash_orbit.jhp)
and shows the mutable scan stops there. The four-position test supplies
the turn witnesses explicitly and exercises wraparound, skipped entries
and cascaded moves.

The [distance test](../proof/theorems/hash_distance.jhp) compares the
positions of the hole and the current entry on the entry's route. The
[dependency proof](../proof/theorems/hash_schedule.jhp) places every
live key that crosses the hole in the unscanned suffix. A [move](../proof/theorems/hash_move.jhp)
preserves size and values and transfers this invariant to the new hole.
The [physical copies](../proof/theorems/hash_shadow.jhp) may leave a
stale value there until the loop clears the final slot. The result
again has no tombstones and agrees with dictionary deletion, including
the success flag and the zero-count shortcut.

Run `jihoop test hash_dynamic_core hash_dynamic_frames` to connect the
model to the `i64` key and two-word value specialization in
[`tests/hashmap.jhp`](../tests/hashmap.jhp). The
[Core interpreter](../testing/hash_dynamic.jhp) executes each branch
of lookup, insertion and deletion and one step of each loop at `-O0`.
It checks callback arguments, 40-byte entry copies, the insertion
destination after growth, the new hole after a move and count updates.
Other slots are inaccessible to each step.

The interpreter extracts the mask, home, successor, displacement,
comparison, growth and reservation calculations as seven verified
word functions. `jproof` checks their `-O3` graphs against the
unoptimized formulas. On a positive signed power-of-two capacity,
masked offsets are nonnegative. They start at zero at home and increase
by one until the next return home. [`distanceDelete`](../proof/theorems/hash_rank.jhp)
uses these two facts to identify offsets with probe positions on any
complete simple route and prove the ranked deletion loop correct.
For power-of-two capacities from eight to below `2^62`, the three-quarter
growth guard leaves a spare slot after a fresh insertion.

[`dynamicHistory`](../proof/theorems/hash_dynamic.jhp) composes these
steps by induction on an arbitrary sequence of assignments and erases.
After each edit the cached count and every lookup agree with an unbounded
dictionary. The step lemmas prove the operation's status and keep a free
slot in every allocated table. The theorem assumes `Configured` layouts
at every level, with complete cyclic routes, correct offsets, growth to
eight slots then doubling, and a policy that grows before the last vacancy
is filled. Real machines can exhaust memory or run out of address space.
Run `jihoop test hash_history hash_history_errors` for the proofs and a
collision crossing the end of the initial eight-slot array.

The functional theorems assume complete routes and a valid initial count.
The correspondence also assumes faithful Core emission, the interpreter,
the layout and case split, stable equality and hashes with no interfering
callback effects, representable byte offsets and successful allocation of
separate zeroed memory. The optimization check covers the extracted word
functions. The complete generic client also runs at `-O3` as a regression.

## Compiler model

[The compiler model](../proof/theorems/dispatch.jhp) proves by induction
that specializing scalar expressions with residue-based tests preserves
the projected result, assuming each operation commutes with projection.
A second induction proves that lookup in a generated table returns the
specified entry at every bit width. `compilerCorrect` composes these
results. The proof concerns the expression and table model. It assumes
the arithmetic projection laws and does not formalize the frontend,
graph interpreter, optimizer, physical byte layout or CPU semantics.
The concrete checks above validate individual artifacts.

## Finite collection models

Run `out/jproof --collections` to exercise the actual library operations
against separate reference checks. This mode is independent of Core PCC.
It checks one operation from every valid input in the following finite models.

| Module | States | Operations |
| --- | ---: | ---: |
| AVL | 68 | 2922 |
| Left-leaning red-black | 20 | 720 |
| Four-slot HashMap | 762 | 15816 |

For trees, preorder node/null strings enumerate all shapes through eight
nodes. The checker tries every coloring for red-black trees. Even keys
represent sorted ranks and odd keys query every gap. Lookup, insertion
and deletion must preserve exact set contents, strict order, heights and
balance or red-black invariants. Insertions can produce nine nodes.
Larger inputs have no inductive guarantee. Keep the returned root, use a
single balancing discipline and release the arena to reclaim erased nodes.

For the map, each of four slots is empty, deleted or live with one of four
home buckets. Of 1296 layouts, 762 satisfy probe reachability. Distinct
keys and payloads label live slots. Queries hit every existing key and
one absent key per bucket. A linear scan checks lookup, overwrite, capacity
failure, deletion and unchanged bindings. The reduction depends on keys
being used only for equality and bucket selection, and values only copied.
Treat `get` results as read-only borrows until the next mutation.
These checks assume valid memory and do not prove allocator safety.

```jihoop check
import std.arena { arena, release }
import std.verified.balanced as set
import std.verified.hashmap as map

fn main() -> i64 {
    let mem = arena()
    defer release(mem)
    var a: *set.Node = null
    var b: *set.Node = null
    var k = -100
    while k <= 100 {
        a = set.avl_insert(mem, a, k)
        b = set.rb_insert(mem, b, k)
        k += 1
    }
    while k > -99 {
        k -= 2
        a = set.avl_erase(a, k)
        b = set.rb_erase(b, k)
    }
    k = -100
    while k <= 100 {
        let even = (k & 1) == 0
        if set.contains(a, k) != even || set.contains(b, k) != even { return 1 }
        k += 1
    }

    var m = zeroed(map.Map)
    if !map.put(&m, -1, 10) || !map.put(&m, 3, 20) { return 2 }
    if !map.erase(&m, -1) || !map.put(&m, 3, 42) { return 3 }
    if m.count != 1 || map.get(&m, 3).value != 42 { return 4 }
    0
}
```
