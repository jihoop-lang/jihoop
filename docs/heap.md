# Inductive memory proofs

Extend [array and cell verification](memory.md) to runtime-sized arrays and
recursive structures. These examples need no external SMT solver.

## Runtime-sized buffers

[examples/verified_buffer.jhp](../examples/verified_buffer.jhp)

```jihoop check
import "@std/arena.jhp" { arena, alloc_array, release }

verified fn fill(a: *i64, n: i64, x: i64) -> i64
    requires buffer(a, n)
    ensures filled(a, n, x)
    ensures result == n
{
    var i = 0
    while i < n
        invariant 0 <= i && i <= n
        invariant filled(a, i, x)
        decreases n - i
    {
        a[i] = x
        i += 1
    }
    i
}

verified fn reset(a: *i64, n: i64) -> i64
    requires buffer(a, n)
    ensures filled(a, n, 0)
    ensures result == n
{
    fill(a, n, 0)
}
```

`buffer(a, n)` grants exclusive access to `n` consecutive initialized
and aligned `i64` elements. The length must be nonnegative. An empty
buffer permits no access. Its byte size must fit signed 64-bit offsets
and the target address space. A function may specify one buffer.

`filled(a, i, x)` asserts `0 <= i <= n` and that every element of
`[0, i)` equals `x`. The checker picks an arbitrary nonnegative position
`k`. The empty prefix satisfies the invariant initially. At `a[i] = x`
the checker proves bounds and updates the observed value only when
`k == i`. The next prefix `[0, i+1)` therefore satisfies the invariant.
The measure `n - i` decreases and at exit `i == n`. Changing the stored
value breaks the induction step.

Verified callers can pass a shorter prefix at the same base. `reset`
uses the postcondition of `fill`. The checker can forget the remaining
suffix after a shorter call and correlations between reads away from
the observed position. Write `filled` as a separate `invariant` or
`ensures` clause. Buffer contracts allow closed ghost templates but exclude
entry snapshots, other cell parameters
and taking local addresses. The 32-element limit on by-value arrays
does not apply here.

## Local arenas

[examples/verified_arena.jhp](../examples/verified_arena.jhp)

The caller can allocate the storage, prove a buffer call safe and release
the arena in the same function. The example reads back a value written by
`fill`, then proves that the next allocation starts at zero.

```jihoop check
import std.arena { arena, alloc_array, reset_arena, release }
import std.verified.buffer { fill }

fn samples(n: i64, index: i64, value: i64) -> [2]i64
    requires 0 <= index < n <= 134217728
    ensures result == [value, 0]
{
    let mem = arena()
    let first = alloc_array(i64, mem, n)
    fill(first, n, value)
    let before = first[index]
    reset_arena(mem)
    let second = alloc_array(i64, mem, n)
    let after = second[index]
    release(mem)
    [before, after]
}
```

Each allocation has a fresh identity in the proof. Copies of a pointer
share its identity and see the latest write to the same index. Moving
`let before = first[index]` below `reset_arena(mem)` fails verification,
even if the allocator reuses the address. Reset leaves the handle live.
Every return path must release it exactly once. These identities exist
only during verification.

`absorb(dst, src)` moves all live allocations from `src` to `dst` and
keeps their addresses and contents. A reset or release of `dst` now
invalidates those addresses. The empty `src` is reusable. Passing the
same handle twice has no effect.

The symbolic verifier supports `i64` arena cells and arrays from the
installed `std.arena` module. Raw byte allocations, pointer casts and
raw pointer arithmetic are outside these rules. For
`alloc_array(i64, mem, n)` and `alloc_slice(i64, mem, n)`, prove
`0 <= n <= 134217728` to meet
the allocator's 1 GiB limit. An empty allocation has no readable element.
`slice_from(first, n)` and subviews such as `view[2..]` must fit the
allocation. For a single cell, `alloc_one(i64, mem)` supports `owns`
and `reads` contracts.

A call can operate on part of an arena array. For example, given a view
of length `2 * n`, `swap(view[..n], view[n..])` from
[`std.verified.slices`](../lib/std/verified/slices.jhp) proves both
halves have equal length and do not overlap. Both `old` values refer to
the state before the call. Later reads use the callee's postcondition
inside each affected range and preserve previous writes outside it.
The checker also proves quantified preconditions such as the overflow
guard on `add`. All views in such a call must come from arena arrays.
Read-only inputs can overlap. Calls requiring a sorted input are
unsupported on arena views.

## Dynamic cells

[examples/verified_heap.jhp](../examples/verified_heap.jhp)

```jihoop check
import "@std/heap.jhp" { new_cell, free_cell }

verified fn exchange(p: *i64, q: *i64) -> i64
    requires owns(p) ** owns(q)
    ensures *p == old(*q) && *q == old(*p) && result == *p
{
    let x = *p
    *p = *q
    *q = x
    *p
}

verified fn choose(a: i64, b: i64) -> i64
    ensures result >= a && result >= b
    ensures result == a || result == b
{
    let p = new_cell(a)
    let q = new_cell(b)
    if *p < *q { exchange(p, q) }
    let answer = *p
    free_cell(q)
    free_cell(p)
    answer
}
```

When `new_cell(x)` returns, the caller owns a fresh cell containing `x`.
The pointer is non-null. `p[i]` and `*p` refer to the same word when
the checker can prove `i == 0`. A slice over this cell has length at most one.
After `exchange` returns both permissions, release each allocation exactly
once with `free_cell`. Aliases identify the same allocation. Reuse of
a physical address cannot revive an old alias. The checker rejects
reads and writes after release, double release, freeing a borrowed cell
and leaks on any return path.

## Separation logic for lists and trees

[examples/verified_shapes.jhp](../examples/verified_shapes.jhp)

```jihoop check
import "@std/heap.jhp" { ListNode, TreeNode, cons, fork_tree, free_list_node, free_tree_node }

verified fn clear_list(p: *ListNode) -> i64
    requires list(p)
    ensures zeros(p)
    ensures result == 0
{
    if p == null { return 0 }
    p.value = 0
    clear_list(p.next)
}

verified fn drop_list(p: *ListNode) -> i64
    requires list(p)
    ensures emp()
    ensures result == 0
{
    if p == null { return 0 }
    let tail = p.next
    free_list_node(p)
    drop_list(tail)
}

verified fn clear_tree(p: *TreeNode) -> i64
    requires tree(p)
    ensures zeros(p)
    ensures result == 0
{
    if p == null { return 0 }
    clear_tree(p.left)
    p.value = 0
    clear_tree(p.right)
}

verified fn drop_tree(p: *TreeNode) -> i64
    requires tree(p)
    ensures emp()
    ensures result == 0
{
    if p == null { return 0 }
    drop_tree(p.left)
    drop_tree(p.right)
    free_tree_node(p)
    0
}

verified fn demo(x: i64) -> i64
    ensures result == 0
{
    let xs = cons(x, cons(1, null))
    let t = fork_tree(x, fork_tree(1, null, null), fork_tree(2, null, null))
    clear_list(xs)
    clear_tree(t)
    drop_list(xs)
    drop_tree(t)
}
```

`list(p)` and `tree(p)` own entire finite acyclic structures. A null
root owns no storage. A nonempty list splits into the root record and
`list(p.next)`. A tree splits into its root, `tree(p.left)` and
`tree(p.right)`. The parts are pairwise disjoint. `cons` and `fork_tree`
take ownership of their children and build a single folded structure.
Passing the same tree twice fails.

A null check exposes the root and child permissions. Only direct children
justify the induction hypothesis at self-calls. The right child remains
in the frame while visiting the left. Links are read-only and `value` is
mutable. A recursive contract takes one standard node pointer and returns
an `i64`.

- `ensures list(p)` or `ensures tree(p)` returns ownership of the shape.
- `ensures zeros(p)` also proves that every payload is zero. Omit the
  right recursive call in `clear_tree` to see the missing child proof.
- `ensures emp()` consumes the whole input structure. `free_list_node`
  and `free_tree_node` release just the indicated record. Save the child
  pointer first when releasing a parent before its child as in `drop_list`.

## Limits and trust

The [standard heap module](../lib/std/heap.jhp) uses a separate page mapping per object.
The [ordinary memory checks](safety.md) track known allocations, aliases
and releases. Callers must supply valid inputs and maintain the invariants
of external storage. Never release arena objects
through this module. Allocation failure terminates the program.

[Symbolic verification](symbolic.md) limits work and allows 32 independent
integers per path. Each proof path can track 32 allocations in total
across dynamic cells, arena handles and arena allocations, plus 28 node
constructors. These limits do not bound the depth of an input structure.
Proofs assume enough stack and memory. Use `unroll` for loops with
allocation, reset or release. Loop induction can prove arena accesses
in bounds but may forget written values. Shared graphs and mutual
recursion are unsupported.
See [structural proofs](structural.md) for recursive payload guards,
ownership transfers, list rewiring and heap certificate replay.

Proofs target unoptimized Core. The kernel and `jproof` replay the
[arithmetic witnesses and ownership traces](separation.md#certificate-formats-and-trust),
including each arena transfer and the children spent at reset or release.
Standalone replay trusts the compiler to extract every path from Core and
to model array contents and calls correctly. The separation rules,
lowering, installed heap and arena modules and underlying memory operations
are trusted. Machine code correctness is outside the guarantee.
