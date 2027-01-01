# Memory and proof requirements

## What is checked by default

Jihoop checks array and slice bounds and integer division by default
in systems source. A failed check stops compilation. A function with a
contract also has to satisfy it. Use `requires` to record the caller's
obligations and `ensures` to describe the result. The checker may need
a loop invariant and a decreasing measure.

Choose the scope that fits the program.

| Scope | How to select it | What the compiler checks |
| --- | --- | --- |
| Checked actions | [A `.jihoop` file or `--checked`](checked.md) | Types, proofs, declared effects and the lifetime of scoped borrows. Native code generation remains trusted. |
| Selected systems code | `verified fn`, `verified module` or [`verified()`](project.md) | Contracts and body safety in the marked functions or modules. |
| One systems module | `--verified` | All its functions, nested modules and included fragments. Imports retain their own policies. |
| Complete systems program | `--certified` | Every concrete implementation in the loaded graph, including private and unused helpers, imports, packages and standard library code. |

`--verified` and `--certified` work with `check`, `emit-core`, `build`
and `run`. In a proof-required scope, every generic must have at least
one concrete use (`JH1046`). Each specialization is checked separately.
A `const` or `comptime` call must meet its preconditions. Evaluation
cannot supply live cells for `reads` or `owns`, even when the function
ignores its pointer.

With `--certified`, optimized Core must pass translation validation.
Building or running additionally requires a [replayable image](pcc.md).
`eval --certified` checks the expression before running it. An unsupported
proof stops the operation before writing or executing an image. Raw host
calls, pointer casts, C interoperation, open object files and runtime
fallbacks are outside certification.

For a packet with an eight-byte header and a 1500-byte size limit, the
caller must establish the size range.

```jihoop run
verified module Packet {
    pub fn payload(total: i64) -> i64
        requires 8 <= total <= 1500
        ensures result == total - 8
    = total - 8
}

fn payload_size(n: i64) -> i64 {
    if n < 8 || n > 1500 { return 0 }
    Packet.payload(n)
}

println(payload_size(50), payload_size(7))
```

The result is `42 0`. Removing the early return leaves `n` unrestricted
and the call fails to compile. A helper in `Packet` with no clauses still
has to prove operations such as signed addition safe. To promise a
particular answer to its callers, give it an `ensures` clause. Find more
examples in [symbolic verification](symbolic.md).

## Check an index at the call site

`Vec(i64, n)` is a read-only slice of length `n`. An index of type
`Fin(n)` is an `i64` with `0 <= i < n`. The compiler checks both facts
at each call. A function returning `Fin` must establish the bound on
every return path.

```jihoop run
fn get(n: i64, xs: Vec(i64, n), i: Fin(n)) -> i64 = xs[i]

fn last(xs: []i64) -> Fin(xs.len) requires xs.len > 0 = xs.len - 1

fn end_value(xs: []i64) -> i64 {
    if xs.len == 0 { return -1 }
    get(xs.len, xs, last(xs))
}

let xs = [7, 42]
println(end_value(xs), end_value(xs[..0]))
```

This prints `42 -1`. The early return establishes that `last` has a
valid answer. Its result supplies the bound for `get`. Try replacing
`last(xs)` with `xs.len` to see the failed precondition.

Use a nonnegative literal, a compile-time length, an earlier `i64`
parameter or the length of an earlier `i64` slice or fixed array as the
bound. Write the function's result type explicitly. Additional `requires`
and `ensures` clauses apply alongside the bounds.
The [reverse index example](../examples/dependent_indices.jhp)
uses both and proves that reversing an index twice recovers the original.

The [grid example](../examples/dependent_grid.jhp) uses `Fin(N - 1)`
to admit only columns with a successor. After `i: Fin(rows.len)`,
`j: Fin(rows[i].len)` bounds the column by the width of the selected
row. All rows have the same type, so reading this length requires no
runtime access. Each index must be a fixed position or a `Fin` whose
declared bound fits the dimension. To accept a slice exactly as wide as a row
inside a record, write `Vec(i64, panel.rows[0].len)`.

Combine fixed lengths and literals with `+`, `-`, `*`, `/`, `%` and parentheses.
The compiler checks each intermediate `i64` result, field access and
subscript at each specialization. The final bound must be nonnegative.
For a runtime length such as `xs.len`, use the length directly. Put extra
conditions such as `i + 1 < xs.len` in `requires`.

These annotations use the integer verifier. They work on concrete
signatures with `i64`, fixed arrays and records of `i64` values, and `i64`
slices. `Vec` is a parameter type. The slice and index keep their usual
runtime layouts.
Pass guarded functions directly so the caller can prove the bounds.
Both optimization levels use verified preconditions at closed call sites.
See [dependent results](kernel.md#use-a-proof-in-a-program)
for the value and proof visible inside a theorem.

## Require bounds at compile time

At both `-O0` and `-O3`, an unproved array or slice access stops
compilation. An explicit `--static-safety` also requests a Wasm stack bound.

In [static_bounds.jhp](../examples/static_bounds.jhp), the argument count
is unknown until the program runs. Its low bit is always 0 or 1.

```jihoop check
fn at(xs: [2]i64, i: i64) -> i64 requires 0 <= i < 2 = xs[i]

fn main(argc: i64) -> i64 = at([10, 42], argc & 1)
```

Compare Core after checking the same bounds at both optimization levels.

```sh
out/jihoop emit-core -O0 examples/static_bounds.jhp
out/jihoop emit-core -O3 examples/static_bounds.jhp
```

Passing `argc` directly fails to prove the precondition. To handle arbitrary
input, branch on `0 <= argc < 2` before calling `at` and choose a result
for the other case. Your branch still decides what happens at runtime.

For `check --lib` without an entry point, a public function must establish
bounds in its own body even if it declares a precondition. A check of
declarations alone, or a proof export without an entry point, can verify
a theorem under its declared assumptions. This produces no executable.
An explicit `--static-safety` checks the open boundary as well.

The compiler follows ranges through copies, branches, loop counters,
direct calls and known closure targets. It accounts for wrapping
arithmetic. A write through an alias can invalidate a previous length
test. For a mutable field, save the slice in a local variable and
check that snapshot before indexing it. If a proof fails, the program
may still be safe. The diagnostic identifies the condition to establish.

Successful builds leave no `bounds`, `index` or `endpoint` instructions
in emitted Core. These also cover text and SIMD indexing, length and null
checks when constructing views, and checks for empty closures. An export
with [`--vc-proof`](separation.md#compare-optimized-integer-core) records
the original obligations before the compiler removes the checks.

### Prove integer division safe

The compiler also requires a nonzero divisor for integer `/` and `%`, even
when the result is unused. For signed words it also rules out the pair
`-9223372036854775808` and `-1`. A positive divisor satisfies both rules.

```jihoop check
fn quotient(x: i64, d: i64) -> i64 {
    if d <= 0 { return 0 }
    x / d
}
fn main(argc: i64) -> i64 = quotient(-9223372036854775808, argc)
```

Try changing `d <= 0` to `d == 0`. The remaining path admits `-1` with
the minimum dividend. A successful source check can still be followed by
a build error when replay cannot model a variable divisor.

### Wasm stack and host boundaries

`--static-safety` asks for a finite Wasm stack bound after frame layout.
The host must implement its ABI, including memory and I/O, as specified.
The verifier cannot guarantee available stack space or successful writes.

## Choose when to release storage

Systems code can use heap cells and arenas. Their implementations depend
on raw memory operations outside the scope of `--certified`. For checked
binary processing, use [scoped buffers](buffers.md). For a replayable
image, use [stack cells](pcc.md) or a local array with a bounded view.

```jihoop run
import std.heap { new_cell, free_cell }

fn read(done: bool) -> i64 {
    let p = new_cell(42)
    defer free_cell(p)
    if done { return 0 }
    *p
}

println(read(true), read(false))
```

This prints `0 42`. The explicit `defer` captures the pointer once. The
return value is evaluated before the call to `free_cell`. Normal exits
from a block run its deferred calls in reverse order, including exits
through `?`, `break` and `continue`. A trap or process exit does not
unwind blocks. See the [language guide](language.md) for the call syntax.

* Free a cell exactly once at its base address. Returning an owned cell
  passes the obligation to the caller. Copies of a pointer still name
  the same cell.
* Use `reset_arena(a)` to retire all data while keeping the handle.
  `release(a)` retires the handle too. Keep a returned view in storage
  owned by the caller, or return its arena handle with it.
* `absorb(dst, src)` transfers the blocks without copying the data.
  Existing pointers now depend on `dst`. The emptied `src` is reusable
  and must still be released. Passing the same handle twice has no effect.
* For a linked structure, distinguish freeing a single node from dropping
  its children. See [list and tree lifetimes](separation.md).

## Open and close a record

An initializer can put a new arena in a caller's record and return a
Boolean. Here only a successful call transfers a handle to `visit`.

```jihoop run
import std.arena { Arena, arena, release }

struct Session { mem: *Arena }

fn open(s: *Session, ready: bool) -> bool {
    if !ready { return false }
    s.mem = arena()
    true
}

fn close(s: *Session) {
    if s.mem == null { return }
    release(s.mem)
    s.mem = null
}

fn visit(ready: bool) {
    var s = zeroed(Session)
    if open(&s, ready) { close(&s) }
    println(s.mem == null)
}

visit(true)
visit(false)
```

Both visits print `true`. Delete the call to `close` and the successful
path leaves an arena live. Clearing the field after release lets you call
`close` again. A copy of the old handle still refers to the released arena.

For a table populated in a loop, the analysis can treat insertion as a
transfer to the table. It cannot follow every index or every replacement
inside a complex event handler. The owner must release each live entry
when the entry is replaced or the table is destroyed. Releasing the
table's backing storage alone does not release its independent arenas.

## Keep the length with the allocation

`alloc_slice` gives you a zero-filled writable slice.

```jihoop check
import std.arena { arena, alloc_slice, release }

fn put(n: i64, k: i64, value: i64) -> [2]i64
    requires 0 <= k < n <= 4096
    ensures result == [n, value]
{
    let mem = arena()
    defer release(mem)
    let xs = alloc_slice(i64, mem, n)
    xs[k] = value
    [xs.len, xs[k]]
}
```

Changing `k < n` to `k <= n` permits a write just past the last element.
The compiler rejects that write. The result copies both integers before
the deferred release, so it remains valid after the function returns.

Use `alloc_array` when you need a raw pointer. Ordinary code that indexes
a known local `i64` allocation must justify the index. It can form the end
pointer but cannot dereference it. Taking `xs.data` also gives you a raw
pointer. Keep a slice when passing a variable length through a loop.

## Replay a transfer

Run [the cell exchange](../examples/pcc.jhp). The caller supplies two
disjoint cells, the callee exchanges their contents and the entry returns
the original argument count. Passing the same cell twice is rejected.

```sh
./bootstrap/stage1
out/jihoop check --certified -O0 --core-proof out/cells.jpc examples/pcc.jhp
out/jproof out/cells.jpc --show
out/jihoop build --certified -O3 examples/pcc.jhp -o out/cells
out/jproof out/cells out/cells.jpc
```

## Know what was proved

The compiler checks the source. A separate [checker](pcc.md) replays the
embedded Core and checks the exact image, including its entry point and
permissions. To establish a particular source claim independently, compare
the certificate to a separately obtained expected program or goal in a
supported proof format. A self-contained image alone does not identify
the original source.

* Linux x86-64, Linux AArch64, WASI and Jihoox support a checked exit
  status from `main()` or `main(argc: i64)`. A fixed output trace can
  request one write of up to 4096 bytes with a fixed status. Jihoox
  requires `main()` and explicit `--services console` for that write.
* On x86-64 UEFI, [a status-only entry](../examples/native/verified_uefi.jhp)
  can compare opaque inputs with null or each other. Dereferencing the
  firmware table and calling services have no proof yet.
* The verifier, its lowering rules, the replay checker, the pinned
  bootstrap seed and the machine and host models remain trusted. A proof
  covers the stated properties. It cannot infer an unstated specification.

The [self-hosting build](bootstrap.md) uses the systems compiler and the
bundled seed. Compiling the compiler, the test harness and the Jihoox
kernel requires raw memory operations outside the certified fragment.
Successful bootstrap and a replayable executable proof give different
assurances.
