# Proof-carrying commands

A recipient can check an executable with `jproof` without running it or
installing the compiler, source tree or an SMT solver. Build both tools
from the repository to try [the example](../examples/pcc.jhp).

```sh
jbuild build jproof
out/jihoop check -O3 --core-proof out/demo.jpc examples/pcc.jhp
out/jproof out/demo.jpc --show
out/jihoop build -O3 --pcc examples/pcc.jhp -o out/demo
out/jproof out/demo
out/demo a b
echo $?
```

```jihoop check
import std.verified.cell { exchange }

// The two cells stay in this frame. Only the exit value is observable.
fn main(argc: i64) -> i64 {
    var x = argc
    var y = 5
    exchange(&x, &y)
    x * 2 + y - 11
}
```

After exchange, `x` holds 5 and `y` holds the argument count including the
program name. The checker derives `argc - 1`, so two arguments give status 2.
`--show` displays the inferred [separation procedures](separation.md)
`before` and `after`. Each `xN` identifies one stack cell and each `vN` stands
for an affine value. Allocation begins at first address-taking. A read
preserves ownership, a store replaces the value and returning releases local
cells. The caller retains the cells lent to a callee.

## What replay establishes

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

`--pcc` uses a small dedicated backend. Linux `x86_64` and `aarch64` keep
the certificate beyond the load segment. `wasm32` uses a WASI `proof` custom
section. The footer holds the certificate size, architecture byte and
`JPCCv1` line. Replay reconstructs the canonical image from the checked
result and compares every byte. The process exits with the low eight bits
under the standard ABI and successful argument setup. The checker and
producer share the interpreter, separation rules and image template.
These components, their runtime and the platform must be trusted.
Relating the embedded Core to a particular source file also relies on
the frontend and extraction step. Replay provides no author authentication
or guarantee about ordinary builds. Run it explicitly before execution.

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
    release(mem)

    var m = zeroed(map.Map)
    if !map.put(&m, -1, 10) || !map.put(&m, 3, 20) { return 2 }
    if !map.erase(&m, -1) || !map.put(&m, 3, 42) { return 3 }
    if m.count != 1 || map.get(&m, 3).value != 42 { return 4 }
    0
}
```
