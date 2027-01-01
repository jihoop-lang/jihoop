# UTF-8 in Jihoop Lambda

[한국어](README.ko.md) · [Public API](mod.jhl) · [Command example](../../examples/utf8.jhl)

These pure `.jhl` modules turn raw `Bytes` into checked Unicode scalar
values and checked text. Offsets start at zero and count bytes. A scalar
can take one to four bytes. One visible character can include several
scalars, for example an `e` followed by a combining accent.

## Try it

After [building Jihoop](../../docs/bootstrap.md), run the example from the checkout root. `printf` keeps the input free of a trailing newline.

```sh
out/jihoop check lib/text/mod.jhl
printf '한글🙂' | out/jihoop run examples/utf8.jhl
printf '한글🙂' | out/jihoop run examples/utf8.jhl -- --reverse
```

The first run prints `scalars=3 bytes=10`. The second writes `🙂글한`.
Reversal works on scalar values, so it also reverses the order of
combining marks and of CR and LF. Both commands read embedded NUL bytes.

```sh
printf '한\360\237' | out/jihoop run examples/utf8.jhl
```

The truncated four-byte sequence begins at byte 3. The program writes
`invalid UTF-8 at byte 3` to stderr, leaves stdout empty and exits with
status 1. Invalid arguments return status 2. Use `-- --help` for usage.

## Check a byte range

Save this program as `out/word.jhl`. The type `Utf8()` pairs the bytes
with a proof that the entire value is valid. A constant can supply that
proof by computation. At runtime, `checkedText` performs the validation.

```jhl
import "@lib/text/mod.jhl" { Utf8, Option, Some, None, checkedText, sliceUtf8, sliceBetween, getOr }

def sample(): Utf8() = ("A한🙂", refl)

theorem middle(): Path(Option(Bytes), sliceUtf8(sample(), 1, 4), Some(Bytes, "한")) =
    sliceBetween(sample(), 1, 4, refl, refl, refl)

def main(input: Bytes): Bytes =
    match checkedText(input) with
        None => "invalid UTF-8\n",
        Some(text) => cat(getOr(sliceUtf8(text, 1, 4), "bad cut"), "\n")
    end
```

```sh
printf 'A한🙂' | out/jihoop run --package lib lib out/word.jhl
printf 'A🙂' | out/jihoop run --package lib lib out/word.jhl
```

The first command prints `한`. The second prints `bad cut` because byte
4 lies inside the four-byte smiley. A range includes its start and
excludes its stop. The end of the input is always a boundary. Equal
endpoints at a boundary select the empty string.

## Choose an operation

| Module | Behavior |
| --- | --- |
| [scalar.jhl](scalar.jhl) | `isScalar(n)` accepts U+0000 through U+10FFFF except U+D800 through U+DFFF. `scalarWidth(n)` returns 1–4 or 0 on failure. `checkedScalar(n)` returns `Option(Scalar())`. `encode(s)` accepts a checked scalar. `encodeScalar(n)` returns `Option(Bytes)` for an arbitrary `U64`. |
| [decode.jhl](decode.jhl) | `decodeAt(input, i)` examines one sequence at byte `i`. `Point(s, next)` gives the checked scalar and the absolute offset of the next byte. Use `fst(s)` for its number. `End` means exactly the end of the input. `Invalid` covers malformed sequences, continuation bytes at the starting offset and offsets past the end. |
| [decode.jhl](decode.jhl) | `inspectUtf8(input)` returns `Complete(count)` or `Malformed(offset, prefix)`. The latter gives the start of the first bad sequence and the number of complete scalars before it. `validUtf8` returns a Boolean. `countUtf8` returns `None` on any error. |
| [boundary.jhl](boundary.jhl) | `checkedText(input)` returns `Option(Utf8())`. `isBoundary(text, i)` checks one offset. `sliceUtf8(text, start, stop)` returns `None` for an interior byte, an out-of-range endpoint or a reversed range. |
| [reverse.jhl](reverse.jhl) | `reverseUtf8(text)` returns the bytes in reversed scalar order. `reverseLength(text)` proves that the output has the same byte length as the input. |

The decoder rejects overlong forms, surrogates, out-of-range values and
truncation. It preserves a real U+FFFD, noncharacters and the byte order
mark. It performs no normalization. Validation and counting take one
tail-recursive pass. Boundary checks take constant time on checked text.
The command calls `isComplete(report)` to reuse the validation from
`inspectUtf8`. It can then reverse the text in one more pass. The
native backends use a single private output buffer. The original bytes
remain available even when the input is a slice.

## What is checked

The library proves that the count exists exactly when validation
succeeds, that any checked text has a count, and that two ordered
boundaries select the underlying byte range. It also checks ASCII
encoding and width, runs one symbolic ASCII byte through the scanner and
shows that an invalid scalar cannot be encoded. See [laws.jhl](laws.jhl)
and the proofs next to the definitions.

Run `out/jihoop test utf8 library` for the accepted definitions and
rejected claims. The [round-trip program](../../tests/utf8_roundtrip.jhl)
reads the block number from the first input byte. Blocks 0 through 67
cover all 1,112,064 scalar values and 2,048 surrogates. An invalid scalar
is represented by the byte `ff`.

```sh
out/jihoop build -o out/roundtrip tests/utf8_roundtrip.jhl
printf '\000' | out/roundtrip | wc -c
```
