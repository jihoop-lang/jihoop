# Memory and proof requirements

Jihoop uses manual memory management. A handle returned by `arena()`
owns a group of allocations. A cell from `new_cell` has its own lifetime.
The compiler checks the program before optimization. It keeps its proof
data out of the executable. No garbage collector or reference counts are
needed.

## Choose the scope of a proof

| Scope | What the compiler checks |
| --- | --- |
| An ordinary `fn` | Calls with preconditions, known memory lifetimes and allocation bounds. Some functions also get a symbolic proof automatically. |
| A `fn` with `requires` or `ensures` | A proof of the body under its preconditions, including any stated result or memory properties. |
| A `fn` with `Fin`, `Vec` or a `Sigma` result | The corresponding bounds, lengths or result property, even without `verified`. |
| A `verified module` | Every member function, including private helpers and functions in nested namespaces. |
| A source compiled with `--verified` | Every function in the input file and its `include` fragments, including `main`. |
| `pub fn verified() = ["src"]` in [project.jhp](project.md) | Every function in modules loaded from that directory, on every build or check. |

Use `--verified` with `check`, `build`, `run` or `emit-core`. Write a named
entry point. Imports keep their own scope. A verified body may call other
verified functions and supported primitives such as arena operations.
An ordinary imported helper with an unchecked implementation cannot
supply a proof. An unsupported operation or an unfinished proof stops
compilation in a proof-required scope.

For a program with I/O, put the computation in a
[verified module](modules.md). Keep interaction with the operating system
in ordinary functions. For a packet with an eight-byte header and a
1500-byte size limit, the caller must establish the size range.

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

Use a nonnegative literal, an earlier `i64` parameter or the length of
an earlier `i64` slice or fixed array as the bound. Write the function's
result type explicitly. Additional `requires` and `ensures` clauses apply
alongside the bounds. The [reverse index example](../examples/dependent_indices.jhp)
uses both and proves that reversing an index twice recovers the original.

These annotations use the integer verifier. They work on concrete
signatures with `i64`, fixed `i64` arrays and `i64` slices. `Vec` is a
parameter type. The slice and index keep their usual runtime layouts.
Pass guarded functions directly so the caller can prove the bounds.
At both optimization levels the compiler uses verified preconditions at
closed call sites. In compatibility mode (`--runtime-checks`), `-O3` can
also remove checks justified by a private function's contract. See [dependent results](kernel.md#use-a-proof-in-a-program)
for the value and proof visible inside a theorem.

## Require bounds at compile time

By default `check`, `build`, `run` and `emit-core` require a proof for every
Jihoop array or slice access. At `-O0` and `-O3`, an unresolved obligation
stops compilation. The same rule applies to Jihoop code in a mixed build.
A value returned by C needs an independent bound in Jihoop. C code itself
follows the [C front end](c.md).

Use `--verified` to require proofs of the functions themselves. For a
Jihoop-only build, `--static-safety` also rejects foreign inputs and asks
for a stack bound on Wasm. To migrate an older project, see
[compatibility and diagnostics](compiler.md#understand-an-error-during-a-run).

In [static_bounds.jhp](../examples/static_bounds.jhp), the argument count
is unknown until the program runs. Its low bit is always 0 or 1.

```jihoop check
fn at(xs: [2]i64, i: i64) -> i64 requires 0 <= i < 2 = xs[i]

fn main(argc: i64) -> i64 = at([10, 42], argc & 1)
```

Compare the two instruction lists. The second keeps the `load` in `at`
and removes the `bounds` instruction.

```sh
out/jihoop emit-core --runtime-checks examples/static_bounds.jhp
out/jihoop emit-core --static-safety --verified examples/static_bounds.jhp
```

Passing `argc` directly fails to prove the precondition. To handle arbitrary
input, branch on `0 <= argc < 2` before calling `at` and choose a result
for the other case. Your branch still decides what happens at runtime.

The compiler checks concrete functions in the input file and its includes,
even unused helpers, and follows their references into imports. In a complete
Jihoop program it can check every caller of a public function. For
`check --lib` without an entry point, a public function must establish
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

A call before the first use of `&i` can preserve a checked local index
`i`. In a loop, consider earlier iterations too. A pointer saved at the
bottom of one iteration can change the index at the top of the next.

At a join in a large function, the compiler retains ranges for values
that later paths can read. A temporary used by just one condition need
not occupy space at every subsequent branch. Loop analysis follows
back edges until the set of required values stops changing. If the
analysis reaches its budget, the compiler still requires a proof for
every remaining check.

For example, the first element of a binary heap has no parent. For every
other valid position, the parent index is nonnegative and smaller than the
position. A chained comparison supplies both facts needed for the access.

```jihoop check
fn parent(xs: []i64, i: i64) -> i64 {
    if 0 < i < xs.len { return xs[(i - 1) >> 1] }
    0
}
```

You can also write `(i - 1) / 2`. With `0 < i <= xs.len`, even `i / 2` is
strictly below the length. The lower bound matters for an empty slice.

To use one index in two slices that can have different lengths, check
both lengths. The compiler tracks both upper bounds. An index equal to
either length is valid as a slice endpoint but would read past that slice.

```jihoop check
fn same_at(xs: []i64, ys: []i64, i: i64) -> bool {
    if i < 0 || i >= xs.len || i >= ys.len { return false }
    xs[i] == ys[i]
}
```

To process only the shared prefix, stop at the shorter length. A helper
can return either input. Jihoop checks that every return is at most both
inputs and carries those bounds back to the loop. This prints `42`.
Change `<` to `>` in `shorter` and the second slice would run out first.
The compiler rejects the access.

```jihoop run
fn shorter(x: i64, y: i64) -> i64 = if x < y { x } else { y }

fn dot(xs: []i64, ys: []i64) -> i64 {
    var total = 0
    for i in 0..shorter(xs.len, ys.len) {
        total += xs[i] * ys[i]
    }
    total
}

println(dot([3, 4, 5], [6, 6]))
```

When both lengths must match, test equality once before the loop.
On the remaining path, either length bounds the index into both slices.
Replacing a slice needs a fresh check.

```jihoop check
fn same_values(xs: []i64, ys: []i64) -> bool {
    if xs.len != ys.len { return false }
    for i in 0..xs.len {
        if xs[i] != ys[i] { return false }
    }
    true
}
```

For a fixed-width window, compare the start with the last possible
start. When fewer than two elements remain, the guard below returns
before slicing. Otherwise the view has exactly two elements, even if
its end is the end of the input.

```jihoop check
fn rising(xs: []i64, i: i64) -> bool {
    if i < 0 || i > xs.len - 2 { return false }
    let pair = xs[i..i + 2]
    pair[0] < pair[1]
}
```

The width can also come from another slice. Check the remaining space
before adding the two offsets, so a large sum cannot wrap. The view
keeps the checked width, including zero at the end of the input.

```jihoop check
fn matches_at(text: str, pattern: str, i: i64) -> bool {
    if i < 0 || pattern.len > text.len - i { return false }
    let window = text[i..i + pattern.len]
    for j in 0..pattern.len {
        if window[j] != pattern[j] { return false }
    }
    true
}
```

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

Try changing `d <= 0` to `d == 0`. The remaining path permits `-1` with
the minimum signed dividend, so the compiler rejects it. If all callers
pass `42` as the dividend, excluding zero is enough. The backends omit
the extra AArch64 division guards and the Wasm signed remainder guard.

For an `i64` divisor supplied at runtime, you can handle both exceptions
with one match. This prints `14`, `skip` and `-21` on separate lines.
Use `checked_rem` from the same module for the remainder.

```jihoop run
import std.number { checked_div }
import std.option { Some, None }

for divisor in [3, 0, -2] {
    match checked_div(42, divisor) {
        Some(q) => println(q)
        None => println("skip")
    }
}
```

The check can refer directly to the same array or slice element.

```jihoop check
fn ratio(a: []i64, i: i64, n: i64) -> i64 {
    if i < 0 || i >= a.len { return 0 }
    if a[i] <= 0 { return 0 }
    n / a[i]
}
fn main() -> i64 = ratio([2, 4][..], 1, 168)
```

The compiler remembers recent reads with the same address and width.
A write through another view can change the divisor. If you need the
original value after a write or call, save it in a local and check that
local before dividing.

### Wasm stack and host boundaries

Default Wasm builds isolate the 8 MiB linear-memory stack and link each
frame to its caller without adding a stack-limit branch. An exhausted
stack can still trap in the Wasm engine. Add `--static-safety` to require
a finite bound after frame layout. This works with `check`, `emit-core`
and `build`. Unbounded recursion or an unresolved indirect call can
prevent that proof. See [Wasm code generation](optimization.md#webassembly-code-generation).

The compiler can follow an unchanged callback through several direct
calls when every caller passes the same function. For example, the
stack bound for `apply` below includes the frame of `inc`.

```jihoop
fn inc(x: i64) -> i64 = x + 1
fn apply(f: fn(i64) -> i64, x: i64) -> i64 = f(x)
fn main(argc: i64) -> i64 = apply(inc, argc)
```

If another caller passes a different function, or if `apply` itself
is passed as a callback, the compiler cannot use that argument to prove
the stack bound. A callback loaded from mutable storage can also leave
the target unresolved. The default linked stack still works in these cases.

Raw storage validity, native stack capacity and host resources remain
outside these proofs. Branches written by the program and error handling
for WASI argument queries and memory growth still run. The platform can
still trap, for example on an invalid raw memory access.

## Choose when to release storage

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

`alloc_slice` gives you a zero-filled writable slice. The compiler requires
a proof that the subscript will succeed. In ordinary code compiled with
`--runtime-checks`, an invalid subscript traps before touching memory.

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

In [manual_memory.jhp](../examples/manual_memory.jhp), `stage` allocates
a cell in a temporary arena. After `absorb(store, scratch)` it releases
`scratch` and reads the cell. The contract proves the returned value
equals the input for every `i64`. Removing the transfer makes the read
invalid. From the checkout, run these commands after the stage 1 build.

```sh
out/jihoop build jproof
out/jihoop check --verified --explain --proof out/manual.jpc examples/manual_memory.jhp
out/jproof out/manual.jpc
```

The compiler reports both `stage` and `main`. The checker replays the
arithmetic witnesses and the heap path. Running the example with
`out/jihoop run --verified examples/manual_memory.jhp` returns process
status 42 and writes no output.

## Know what was proved

An ordinary named function that keeps its cells and arenas local can
enter the integer prover automatically. This covers straight-line code
and branches with supported integer and fixed-array signatures, typed
`i64` storage and supported calls. A failed proof is an error. Adding
operations outside that fragment, such as I/O, can change the analysis
used for an unannotated function. Use a contract, a verified module,
`--verified` or a project declaration wherever the proof must remain mandatory.

The ordinary memory analysis follows known pointers through copies,
branches, fields and direct calls. It keeps pending calls on an explicit
stack. In a [chain of helpers](../tests/cases/lifetime_paths.jhp),
the caller can see a release hundreds of functions away even when
the last helper is defined at the end of the file. The analysis can
reject a leak on an early return, a stale alias, a known null dereference
or a buffer too small for a verified call. Its summaries have limits.
Arbitrary pointer arithmetic, external storage, recursive helpers,
dynamic tables and foreign calls can hide aliases or effects.
The programmer must maintain
the validity and alignment of raw memory, including the storage behind
`slice_from` and the invariants of mutable containers.

These ordinary checks do not produce a certificate for the entire
program. The [heap proof](heap.md) describes symbolic paths in
unoptimized Core. Standalone replay trusts the compiler's extraction
of paths and memory contents, the runtime operations and the backend.
The proof assumes sufficient resources and says only what the
specification and the checked operations establish.
