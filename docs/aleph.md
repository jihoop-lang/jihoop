# Jihoop Aleph

Use `def` to define a value, prove a property or describe an action.
In [counter.aleph](../examples/aleph/counter.aleph), the result types
tell you which is which.

```jihoop
pub def flip(b : Bool) : Bool = !b

pub def twice(b : Bool) : Path(Bool, flip(flip(b)), b) = by decide

pub def increment(x : &mut u64) : Unit ! State {
    x.* += 1
}

def main() : Unit ! {IO, State, Div} {
    var count : u64 = 40
    while count < 42 {
        increment(&mut count)
    }
    println(count)
    let args = getArgs()
    forEach(args, println)
}
```

`flip` computes a Boolean. `twice` proves that flipping twice returns
the starting value for both possible inputs. `increment` changes a borrowed
word. The `!` after `Unit` introduces the effects the caller must allow.

## Run the counter

From the repository root on x86-64 or AArch64 Linux, build both tools
with the bundled seed.

```sh
./bootstrap/stage1
out/jihoop check --offline examples/aleph/counter.aleph
out/jihoop run --offline examples/aleph/counter.aleph -- "two words" "" Aleph
out/jihoop test --offline aleph
```

The counter prints `42`, `two words`, a blank line and `Aleph`. The blank
line comes from the empty argument. You can also run the file directly
with `out/jihoop examples/aleph/counter.aleph Aleph`. The compiler accepts
`.aleph`, `.omega` and `.jhp` with the same grammar.

## Read an effect annotation

An effect list is an upper bound. A caller can use a helper with fewer
effects, even across modules. Use `! IO` for a single effect or a set like
`! {IO, State}` for several. Each effect can appear once. Even `Unit ! {}`
describes an action, so you can use it as the result of a parameterless
`main`. Remove `Div` from the counter and `check` reports the `while` loop.

| Effect | Operations it permits |
| --- | --- |
| `IO` | Console input and output, `getArgs()` and `exit(1u8)` |
| `State` | Mutable words, `Bool`, exclusive borrows and byte access |
| `Div` | `while` loops whose termination the kernel does not require you to prove |
| `Alloc` | Scoped allocation with `with` and an `else` arm |
| `Files` | `readFile` and `createFile` |
| `Hardware` | UEFI revision queries and firmware console output |

In an action block, `let line = readLine()` binds the result of a request.
A pure `def` can describe a request but cannot run it to obtain a string.
Use a pure initializer for `var`. Reading a mutable word takes its current
value, so `let before = count` keeps that value across later writes.
Unsigned arithmetic wraps at the declared width. Signed `i64` addition,
subtraction and multiplication produce `MathInt`, so an `i64` location
cannot accept the result of `+=` or `-=`.
Use `return` only for a final result, where no statement follows it.

Pass `&mut count` directly to a named action with all its arguments.
The borrow ends when the call returns. Borrowing the same location twice
in one call fails at the second argument. A buffer parameter uses
`&mut Bytes`, as in [inspect.aleph](../examples/aleph/inspect.aleph).

## Copy bytes out of a scope

Save this program as `out/prefix.aleph` and run
`out/jihoop out/prefix.aleph`. It prints `Ax` after the buffer has been
released.

```jihoop
def prefix() : String ! {Alloc, State} {
    with buf = bytes("ABC") {
        let ok = putByte(buf, 1, 120)
        let piece = sliceBytes(buf, 0, 2)
        if ok { valueOr(piece, "bad range") } else { "bad offset" }
    } else {
        "allocation failed"
    }
}

def main() : Unit ! {Alloc, State, IO} {
    let text = prefix()
    println(text)
}
```

`bytes(text)` copies a string into mutable storage. `alloc(n)` requests
`n` zeroed bytes, with `n` of type `u64`. The runtime accepts sizes from
zero through 536,870,911 bytes, subject to available memory. An invalid
size or a failed mapping takes the required `else` arm. Only the success
arm can use the buffer. Its storage is released on exit. The compiler
rejects a reference that escapes.

| Operation | Result |
| --- | --- |
| `byteCount(buf)` | Length in bytes as `u64` |
| `getByte(buf, i)` | `Option(u8)`, with `none` for an invalid offset |
| `putByte(buf, i, x)` | `true` on a write, `false` for an invalid offset |
| `sliceBytes(buf, start, end)` | `Option(String)` containing a copy of the half-open range `[start, end)`, or `none` for an invalid range |
| `copyBytes(buf)` | An independent `String` containing every byte |

`readFile(path)` returns `Option(String)` for a regular file.
`createFile(path, data)` returns `Bool` and refuses to replace an existing
path. Both preserve embedded zero bytes in the data. Paths must contain
1–4,095 bytes and no NUL. File contents and the input to `bytes(text)`
are limited to 16 MiB.

## Check the proof separately

[services.aleph](../examples/aleph/services.aleph) proves that a child
can only pass on Jihoox services its parent granted. It builds a path
between two implementations of the permission check, then uses
`transport` to reuse the proof for the second implementation.

```sh
out/jihoop check --trust-summary examples/aleph/services.aleph
out/jihoop check --cubical-proof out/services.jcube examples/aleph/services.aleph
out/jihoop check --cubical-goals out/services.jgoals examples/aleph/services.aleph
out/jproof out/services.jcube out/services.jgoals
```

The trust summary names `bv_decide`. The independent checker reports four
proofs and `matched expected cubical goals`. Export selects definitions
in the entry module whose result normalizes to a path after any parameters.
For one proof, add `--theorem same` to both export commands.

To register a proof test, use `pub def test_name` with a path as its
result. The test command checks the whole selected file without running
its actions. In [tests/aleph.aleph](../tests/aleph.aleph), `test_store`
proves that `x.* += 1` and `x = x + 1` describe the same update.

## Build for Jihoox and UEFI

```sh
out/jihoop build --offline -O3 --target jihoox examples/aleph/counter.aleph -o out/counter.jx
out/jihoop run --offline examples/aleph/inspect.aleph -- out/counter.jx
out/jihoop build --offline -O3 --target uefi examples/aleph/firmware.aleph -o out/BOOTX64.EFI
```

The inspector runs on the host and reads the JX64 v1 header. A Jihoox
`main` requests console service (bit value 1) for `IO` and file service
(2) for `Files` by default. The counter requests 1. Building the inspector
for Jihoox requests 3. Specifying `--services console` for the inspector
fails because it reads a file. The Jihoox loader validates the complete
image and checks its request against the parent grant.

The [UEFI example](../examples/aleph/firmware.aleph) uses
`def efi_main() : u64 ! Hardware`. It reads the system table revision,
writes a fixed message on UEFI 2 or later and returns an EFI status.
This x86-64 entry supports heap-free code with `Hardware`, `State` and
`Div`. The adapter keeps both firmware pointers private.

## What the checks cover

The compiler translates action blocks into the private
[`AlephAction` type](../lib/std/aleph/actions.jhp), indexed by the effect
mask and result type. The cubical kernel checks witnesses that each
operation is allowed and each callee's effects fit the caller's mask.
Checking a description performs no application I/O.

The compiler enforces borrow scope and the runtime checks byte bounds.
Executing a program trusts the compiler, its translation to native code,
the runtime and the target platform. Replaying a path with `jproof` checks
a source claim. It gives no certificate for the machine code. The full
compiler still builds from the bundled seed. Jihoox commands and UEFI
applications are supported, while the full Jihoox kernel port remains open.

Try the [bootstrap experiment](../examples/aleph/bootstrap/README.md)
to see an Aleph translator process its own source. It targets GNU C11 for
a small subset and relies on `out/jihoop` for cubical checking.
