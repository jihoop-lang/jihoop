# Match canonical spellings and keep original offsets

[한국어](ko/regex-nfc.md) · [Regular expressions](regex.md)

A city name written with Hangul jamo can have more bytes than the same
name written with precomposed syllables. Use `compile_nfc` and
`find_all_nfc` to find both spellings and retain the exact input slices.

```jihoop run
import std.arena { arena, release }
import std.regex
import std.result { Ok, Err }

let mem = arena()
defer release(mem)
match regex.compile_nfc(mem, `서\uC6B8`) {
    Ok(re) => {
        for city in regex.find_all_nfc(mem, re, "서울 서울") {
            println(city.start, city.end, city.text)
        }
    }
    Err(e) => println(e.offset, e.message)
}
```

The first line prints `0 9 서울`. The next prints `10 16 서울`. The first
syllable occupies six UTF-8 bytes in the first spelling and three in
the second.

## Choose which side to normalize

- `compile_nfc(mem, pattern)` normalizes runs of literal scalars after
  parsing escapes. `prepare_nfc` produces a shareable program for
  `matcher`. Syntax errors refer to the original pattern bytes. The
  compiler checks its expansion budget before and after normalization.
- `find_nfc(mem, re, text)`, `find_all_nfc`, `captures_nfc`,
  `full_match_nfc` and `full_captures_nfc` apply NFC to the input.
  All take the same three arguments. Their return types match those of
  `find`, `find_all`, `captures`, `full_match` and `full_captures`.
- Use an ordinary `compile` when the pattern already uses NFC. Regular
  search functions and stream matching always consume the given input
  directly. A normalization sequence can extend across chunk boundaries.
- To reuse the normalized text and byte map, call
  `let input = regex.nfc_text(mem, text)` once and start a fresh
  `regex.scan_nfc(re, input)` cursor per expression. Use `for`, `next`
  or `next_captures` with the cursor. Keep the original input unchanged
  and its storage, the arena and the expression alive while iterating.
  Returned `Match.text` views borrow the original input.

For many inputs, keep the compiled pattern in one arena and reset a
separate input arena after each search. A view that passes the NFC quick
check borrows the original bytes directly. Normalization uses a stable
counting sort for out-of-order marks, so even long combining sequences
take linear time to prepare. The byte map stores adjacent changes of
equal input and output widths as one run with separate match boundaries.

## Keep pattern syntax intact

`e\u0301` composes into `é`. Group boundaries, assertions, changes of flags,
classes and quantifiers separate literal runs. Write `(?:e\u0301)+` to
repeat the whole spelling. In `e\u0301+` the plus applies only to the
combining mark. Even `{1}` keeps the quantified literal separate from
its neighbors. `[e\u0301]` still selects one of two scalars. Capture
names keep their original spelling. NFC preserves compatibility
distinctions such as `①` and `1`. Malformed bytes remain separate units.

## Interpret spans after reordering

NFC can split a scalar, reorder marks or compose across a mark. Whenever
there is no source byte boundary between adjacent output scalars, the
map groups them into a shared source span. A nonempty hit or capture
that touches part of this span includes it in full. An empty capture
inside maps to its end. Captures can therefore share the same source
bytes.

For example, `क़` (U+0958) becomes `क` plus `़` in NFC. With `(क)()(़)`,
groups 1 and 3 both refer to bytes `[0, 3)` and group 2 to `[3, 3)`.
Iteration resumes after a shared span, so `.` yields one original slice
for this input and the empty pattern visits just offsets 0 and 3.
