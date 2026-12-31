# Checked buffers

[한국어](ko/buffers.md)

Use a scoped `Bytes` buffer for binary data. In
[buffers.jihoop](../examples/checked/buffers.jihoop) a two-byte length
selects the payload of a frame. Only the payload is passed to the writer.
The program prints `ABCD` followed by its byte sum, `266`.

```sh
jihoop run --offline examples/checked/buffers.jihoop
jihoop build --offline --target jihoox examples/checked/buffers.jihoop -o out/buffers.jx
```

## Bound an iteration

```jihoop
def weighted(data : &mut Bytes) : u64 ! State {
    var total : u64 = 0
    for i, byte in data { total += (i + 1) * (byte as u64) }
    total
}
```

* `for i in first..end` excludes the end. `first..=last` includes the
  last value. Both bounds are `u64`, evaluated once. Reversed ranges
  are empty. Inclusive ranges stop even at the largest `u64`.
* `for byte in data` reads a `u8` at the start of each iteration.
  `for i, byte in data` also binds the zero-based `u64` offset.
  Writes to the current offset leave `byte` unchanged. Writes to
  later offsets are visible when the loop reaches them.
* These loops are finite. Only operations in the body or the bounds
  can add `Div`. Reading a buffer requires `State`. The loop variables
  are immutable and local to the body.

## Lend a byte range

Use `with buf = alloc(n) { ... } else { ... }` for zeroed storage or
`with buf = bytes(text) { ... } else { ... }` for a private copy. These
operations require `Alloc`. Handle allocation failure in the second arm.

```jihoop
def extract(data : &mut Bytes, lo hi : u64) : Option(String) ! State {
    with part = window(data, lo, hi) {
        let saved = copyBytes(part)
        some(saved)
    } else { none(String) }
}
```

The window covers `[lo, hi)` and succeeds if
`lo <= hi <= byteCount(data)`. Empty windows are valid. Checking the
range uses `State` and the window itself copies no data. Writes reach
the original storage. While the window is live, the checker rejects
even a read through the parent name. You can lend a window again,
pass it as `&mut part`, and return an independent copy. The window cannot
escape the success arm. The parent is available in the failure arm
and after the block.

## Decode words

Offsets count bytes and may be unaligned. Each operation requires
`State`. Choose a width of 16, 32 or 64 bits and a byte order of
`LE` (little-endian) or `BE` (big-endian).

| Expression | Result on success | Result out of bounds |
| --- | --- | --- |
| `getByte(buf, i)` | `some(byte)` of type `Option(u8)` | `none` |
| `getU16BE(buf, i)` | `some(word)` of type `Option(u16)` | `none` |
| `getU64LE(buf, i)` | `some(word)` of type `Option(u64)` | `none` |
| `putByte(buf, i, x)` | `true` | `false` |
| `putU32LE(buf, i, x)` | `true` | `false` |

A write checks the full range before changing any byte. A word
crossing the end of a window fails even when the parent has room.

## Compare traversals

On Linux x86-64, prepare a second Jihoop checkout at v0.29.0 with
its own `out/jihoop` and `lib/`. From the current checkout run

```sh
out/jihoop bench/buffers.jhp -- ../baseline --repeats 15 --json out/buffers.json
```

The [benchmark](../bench/buffers.jhp) builds one native loop with both
compilers and two checked variants with the current compiler at `-O3`.
It pins a CPU, discards one warmup, rotates execution order, and checks
the exact output of each run. Timings include startup, allocation,
traversal and output. The 4 MiB case includes an indexed `getByte`
loop as a control. The 64 MiB case measures the three direct loops.
The JSON file includes raw times and hashes of the compilers, sources
and executables. Compare the native binaries' hashes before interpreting
small timing differences.
