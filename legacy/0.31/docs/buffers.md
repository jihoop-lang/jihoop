# Checked buffers

[한국어](ko/buffers.md)

Use a scoped `Bytes` buffer for binary data. In
[buffers.jihoop](../examples/checked/buffers.jihoop) a two-byte length
selects the payload of a frame. `if let some(length) = getU16BE(header, 0)`
accepts a zero length and exits with status 1 if the read fails.
Only the payload is passed to the writer.
The program prints `ABCD` followed by its byte sum, `266`.

```sh
jihoop run --offline examples/checked/buffers.jihoop
jihoop build --offline --target jihoox examples/checked/buffers.jihoop -o out/buffers.jx
```

[Run the buffer example in your browser](https://jihoop-lang.github.io/jihoop/?example=checked/buffers.jihoop#playground)

## Call a checked function from systems code

The [systems caller](../examples/checked_header.jhp) owns a byte array.
It lends the array to [a checked module](../examples/checked/header.jihoop)
for one call. The module uppercases the ASCII name in `name=jihoop` using
a window. The caller sees `NAME=jihoop` in the same storage.

[Run the caller](https://jihoop-lang.github.io/jihoop/?example=checked_header#playground)
or [try changing the conversion](https://jihoop-lang.github.io/jihoop/?example=checked/header.jihoop#playground)
to see a counterexample. The caller always uses the original module.

```jihoop
import "checked/header.jihoop" { normalize }

fn main() -> i64 {
    var frame = zeroed([11]u8)
    for i, byte in "name=jihoop" { frame[i] = byte }
    if !normalize(frame[..], 0, 4) { return 1 }
    println(str(frame[..]))
    0
}
```

```sh
jihoop run --offline --static-safety examples/checked_header.jhp
jihoop test --offline checked_bridge checked_words checked_views
```

The compiler checks the imported module, then lowers the selected
operation directly to Core. No adapter, copy or separate runtime is
needed. The following limits apply to calls of actions.

* Use a direct call, including `()` when there are no arguments.
  The declared effects must be `! State` or `! {}`. A checked action
  cannot be used as a systems callback.
* Pass `Bool`, machine words and byte slices. An `&Bytes` parameter takes
  a read-only `[]u8` view. Multiple such views may refer to the same
  storage. For `&mut Bytes`, pass a writable `[var]u8` slice as the only
  buffer argument. Return a word, `Bool` or `Unit`.
* Use local scalar variables, Boolean branches, finite range and byte
  loops, `byteCount`, `window`, `splitAt`, `moveWithin`, `copyInto` and
  [byte and word operations](#decode-words). Bind a read directly to a
  local, for example `let item = getU32BE(data, offset)`, then use
  `valueOr(item, 0u32)` or match the result. The optional word stays
  local. Its value survives later writes to the same bytes.
* A module can export additional operations for checked callers.
  The compiler diagnoses unsupported operations such as `validUtf8`
  when a systems caller selects them.
* Keep action calls outside verified systems functions and
  `--certified` builds. The proof in the example establishes that
  applying `upper` twice to a byte gives the same result as applying
  it once. It makes no claim about the generated machine code.

## Choose the borrow mode

```jihoop check --checked
pub def version(image : &Bytes) : u32 ! State {
    let word = getU32LE(image, 4)
    valueOr(word, 0u32)
}
```

In checked code, call `version(&image)` to lend a buffer for reading.
The callee can read, count and traverse bytes. Windows and split
halves inherit the read-only mode. A call can take two shared
borrows of the same buffer. The borrow ends on return.

For a writer, declare `data : &mut Bytes` and call it with `&mut data`.
That call has exclusive access. To read one part while writing another,
split the buffer first and pass `&src` and `&mut dst` to the checked
helper. Neither kind of borrow may escape the call.

In systems code the spelling is `version(image)` with a `[]u8` parameter.
The caller can be a `readonly fn`. Reading memory rules out a `pure fn`.

## Bound an iteration

```jihoop check --checked
def weighted(data : &Bytes) : u64 ! State {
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

## Decode and encode UTF-8

```jihoop check --checked
def firstInvalid(text : &Bytes) : u64 ! State {
    let end = byteCount(text)
    var first : u64 = end
    for offset, scalar, valid in utf8(text) {
        if !valid && first == end { first = offset }
    }
    first
}
```

The function returns the byte offset of the first malformed sequence,
or the length for valid input. Use `validUtf8(text)` if you need only
a `Bool`. It stops at the first error. Empty input and NUL are valid.

* `for scalar in utf8(text)` reads a Unicode scalar as `u32`.
  `for offset, scalar in utf8(text)` also gives its byte offset as `u64`.
  An optional third name receives a `Bool` distinguishing a genuine
  U+FFFD from a decoding error.
* A malformed prefix yields U+FFFD with `valid == false` and consumes
  one byte. This includes truncated encodings, overlong sequences,
  surrogate code points and values above U+10FFFF. A window ends at
  its own boundary. Keep unfinished input between reads before decoding
  a stream. One visible glyph can span several scalars.
* `putUtf8(text, offset, scalar)` writes a complete encoding at a byte
  offset and returns its size as `u64`. An invalid scalar or insufficient
  space returns 0 without changing the buffer. Existing bytes after the
  encoding stay in place.

These operations require `State`. Each loop step saves the decoded
width before the body runs and reads later bytes after any writes.
Traversing a buffer is finite and needs no `Div`.

## Lend a byte range

Use `with buf = alloc(n) { ... } else { ... }` for zeroed storage or
`with buf = bytes(text) { ... } else { ... }` for a private copy. These
operations require `Alloc`. Handle allocation failure in the second arm.

```jihoop check --checked
def extract(data : &Bytes, lo hi : u64) : Option(String) ! State {
    with part = window(data, lo, hi) {
        let saved = copyBytes(part)
        some(saved)
    } else { none(String) }
}
```

The window covers `[lo, hi)` and succeeds if
`lo <= hi <= byteCount(data)`. Empty windows are valid. Checking the
range uses `State` and the window itself copies no data. Writes through
a writable window reach the original storage. While the window is live, the checker rejects
even a read through the parent name. You can lend a window again,
pass it as `&part` and return an independent copy. The window cannot
escape the success arm. The parent is available in the failure arm
and after the block.

## Work on two disjoint ranges

```jihoop check --checked
def repeatPrefix(frame : &mut Bytes, n : u64) : Bool ! State {
    with prefix, rest = splitAt(frame, n) {
        copyInto(rest, prefix)
    } else { false }
}
```

`splitAt(frame, n)` lends `[0, n)` and `[n, byteCount(frame))` together.
Both views refer to the same storage. Either view can be empty. If
`n` exceeds the frame length, only the failure arm runs. While the
views are live you can pass both to a function as `&mut prefix` and
`&mut rest`, or lend a subrange of one while using the other. The
checker prevents using `frame` during that time.

* `copyInto(dst, src)` copies the entire source to the start of a
  distinct buffer, leaving any remaining bytes untouched. For example,
  `repeatPrefix(&mut frame, 2)` changes `abcdef` to `ababef`. If the
  destination is too short, the call returns `false` without writing.
* `moveWithin(buf, to, from, count)` allows overlap within one buffer.
  On `abcdef`, moving four bytes from offset 0 to offset 2 gives
  `ababcd`. Both ranges must fit, even when the count is zero. Either
  offset may equal the buffer length for a zero-byte move.

All three operations require only `State`. They check bounds before
writing, use constant extra space and need no temporary buffer.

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
