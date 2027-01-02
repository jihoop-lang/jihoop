# Regular expressions

[한국어](ko/regex.md) · [Patterns and matches](api.md#match-regular-expressions) · [Editor support](compiler.md#edit-a-regular-expression) · [Lint](regex-analysis.md#check-a-pattern-and-its-replacement)

[Lookaround](regex-lookaround.md) · [Static patterns](regex-static.md) · [Typed captures](regex-extract.md) · [Canonical matching](regex-nfc.md) · [Language analysis](regex-analysis.md)

## Read an order into a record

This example reads a product name (`상품`) and quantity (`수량`), adds one to
the quantity and prints `사과 13`. The compiler checks the pattern and
matches group names to fields. Conversion checks the input against the
range of `u32` at runtime.

```jihoop run
import std.arena { arena, release }
import std.regex
import std.result { Ok, Err }

struct Order { 상품: str, 수량: u32 }
const ORDER = `\A(?<상품>\p{L}+)\s*[×x]\s*(?<수량>\d+)\z`

let mem = arena()
defer release(mem)
match regex.static_extract(Order, mem, ORDER, "사과 × 12") {
    Ok(order) => println(order.상품, (order.수량 as u64) + 1)
    Err(e) => println(e.field, e.message)
}
```

The anchors `\A` and `\z` require a match of the entire input. For many
orders, build one matcher with [`static_compile`](regex-static.md) and
call [`extract_full`](regex-extract.md) for each line.

Run `jihoop examples/script/regex_rewrite.jhp` to [read and rearrange dates](../examples/script/regex_rewrite.jhp).
The first day, `02`, starts at byte 15 in the original input. Ordinary
search results and captures borrow the input. Keep it alive while using
their views. Typed extraction copies `str` and `Match.text` into the
destination arena.

## Choose a search

| Call | Result |
| --- | --- |
| `is_match(re, text)` | Whether any part matches |
| `full_match(re, text)` | Whether the whole input matches |
| `find(re, text)` | First match as `Option(Match)` |
| `find_from(re, text, start)` | First match at or after a byte offset |
| `find_all(re, text)` | Cursor over non-overlapping matches |
| `find_overlapping(re, text)` | Cursor over preferred results at successive matching starts |
| `count(re, text)` | Number of results from `find_all` |

`is_match` stops as soon as any path accepts. For example, when searching
`abz!` for `a.*z|b`, the `b` alone establishes a match. `find` follows the
earlier start to its conclusion and returns `abz`.

For `ana` in `banana`, the two cursors give starts `[1]` and `[1, 3]`.
Overlapping search advances one scalar from the start of the previous match.
Both cursors return a final empty match at most once. `find_from` preserves
the original context for anchors and word boundaries. It returns `None` for
an offset outside the input or inside a valid UTF-8 scalar. Each malformed
byte counts as a separate scalar.

`captures(mem, re, text)` and `full_captures(mem, re, text)` store the
selected groups in `mem`. A missing match gives an empty slice. Within
a result, slot zero holds the whole match and the rest follow opening
parenthesis order. Look up a group by name with `named(re, groups, "day")`.
An empty capture gives `Some` with a zero-length view. A group skipped by
an alternative or a quantifier gives `None`.

`captures_all(mem, re, text)` materializes all non-overlapping results.
For incremental or overlapping searches, take a cursor and call
`next_captures(mem, &cursor)` until it returns an empty slice. Use a
separate scratch arena for the results if you want to reset it between
matches. Saved groups remain valid across searches until their arena or
the original input expires.

A single search takes linear time in the input length for a fixed
pattern. A required literal prefix lets the matcher skip bytes while
no older candidate is active. Character classes share ASCII lookup
masks. Empty matches, malformed UTF-8 and grapheme boundaries keep
the usual semantics. Successive searches can still revisit long
suffixes, for example with `a.*z|a` on a long run of `a`.

## Avoid repeated suffix searches

For `a.*z|a` on `aaaa`, the first alternative fails only after looking
for a `z` through the remaining input. `indexed` reads from right to left
once and records the preferred endpoint at each possible start. This
example prints four single-byte spans, starting with `0 1`.

```jihoop run
import std.arena { arena, release }
import std.regex
import std.result { Ok, Err }

let mem = arena()
defer release(mem)
let re = regex.static_compile(mem, "a.*z|a")
let original = regex.find_all(re, "aaaa")
let matches = match regex.indexed(mem, original) {
    Ok(cursor) => cursor
    Err(_) => original
}
for hit in matches { println(hit.start, hit.end) }
```

Pass a new or partly consumed cursor from `find_all`, `find_overlapping`,
`scan_nfc` or `look_matches`. The original remains usable. Keep the arena,
program, matcher and input alive. Calling `indexed` on an indexed cursor
returns it unchanged. Prefer the ordinary cursor if the first result
usually suffices.

For a fixed pattern, building the index and reading all its endpoints
takes linear time in the searched text, even with overlaps. The reverse pass
uses two rows of endpoints and independent ordered searches through
zero-width instructions. This keeps the same priority for a nullable loop
such as `(a?)*`. `next_captures` and `next_extract` replay the selected span
with the actual boundary context. Replay work scales with the sum of
span lengths, which can be quadratic for overlapping captures. Type
conversion costs extra. With `scan_nfc`, converting a position back to
the original text uses a binary search over the normalization edits.

Each index retains four bytes per input byte plus four for the final
boundary, measured on the searched text after any normalization. The
64 MiB index cap and a conservative 134,217,728 step and range check
budget are enforced before allocating the table. On `Err` the caller can
continue with the original cursor. Measure both options with
`jihoop run --offline -O3 bench/regex_index.jhp`.

## Reuse a cache for repeated yes or no questions

When you only need to know whether an input matches, `lazy_dfa` can save
work by remembering the transitions it has seen. Pass a prepared program
or a compiled matcher. Keep the program alive and give each worker its
own cache. The cache retains no input text.

```jihoop run
import std.arena { arena, release }
import std.regex
import std.result { Ok }

let mem = arena()
defer release(mem)
if let Ok(code) = regex.prepare(mem, `#\d+`) {
    let d = regex.lazy_dfa(mem, code)
    for input in ["서울 #42", "#42", "#x"] {
        let text = str(input)
        println(regex.dfa_is_match(d, text), regex.dfa_full_match(d, text))
    }
}
```

This prints `true false`, `true true`, then `false false`. The first
column checks for a match anywhere, the second checks the whole input.
Use the ordinary matcher when you need a span or captures.

`dfa_stats(d)` reports states, transitions and cache hits, including hits
at the end of the input. A cache can store up to 1,024 states, 16,384
transitions and 65,536 instruction references. If a limit is reached,
construction takes too much work or a pattern uses an unsupported atom
such as `\X`, the ordinary matcher retries the whole input and handles
all future calls. Check `reason` and `fallbacks` for the cause and number
of calls handled this way.

Building the first transitions can cost more than a single search.
Run `jihoop run --offline -O3 bench/regex.jhp` to [compare first queries
and warmed batches](../bench/regex.jhp) on your machine.

## Replace or split

Use `escape(mem, text)` to quote literal input for insertion into a
pattern outside a character class. To insert literal output, use
`replace(mem, re, text, replacement)`. Dollar signs pass through unchanged.

- `replace_first` takes the same arguments and replaces one occurrence.
- `replace_n(mem, re, text, replacement, n)` replaces up to `n` occurrences.
  Zero leaves the text unchanged and a negative limit replaces them all.
- `replace_with(mem, re, text, fn m => format(mem, f"[{m.text}]"))`
  calls the function once per match and copies its return value.
- `split_n(mem, re, text, n)` returns at most `n` fields and keeps the
  unsplit remainder in the last one. Zero yields no fields, one yields
  the entire input and a negative limit behaves like `split`.

For templates, `replace_expand(mem, re, text, template)` returns
`Result(str, RegexError)`. Write `$0` for the match, `$1` or `${1}` for
a numbered group, `$day` or `${day}` for a name, and `$$` for a dollar.
Use braces to separate a name from a following letter or digit. Missing
optional groups expand to empty text. Unknown groups and malformed
references report the dollar sign's byte offset in the template, even
when the input has no matches.

## Flags and Unicode

Use `(?im)` for the rest of the enclosing group, `(?i:abc)` for a single
group or `(?i-s:abc)` to set and clear flags together. An inner group
restores the surrounding flags when it ends.

| Flag | Effect |
| --- | --- |
| `i` | Unicode 18 simple case folding, including literals, ranges and properties |
| `m` | `^` also after LF and `$` also before LF |
| `s` | Dot also matches LF |
| `x` | Ignore ASCII whitespace and `#` comments through LF outside character classes |

`\A` and `\z` always refer to the beginning and end of the input. In
extended mode write `\#` or `[#]` for a literal number sign and `[ ]`
for a space. `(?i)Σ` matches `ς` and `σ`. One scalar always folds to one
scalar, so `(?i)ß` does not match `ss`. The shortcuts `\d`, `\w`, `\s`
and boundaries `\b`, `\B` stay ASCII in all modes.

Use `\p{L}` for a letter, `\p{Nd}` for a decimal digit, `\p{Hangul}` for
the Hangul script or `\p{Emoji}` for the Emoji property. Negate with
`\P`. These work in classes too. Try `[\p{L}\p{Nd}_]+`. To select a
namespace, use `gc=Lu`, `Script=Greek` or `scx=Hira`. Names and aliases
ignore ASCII case, whitespace, underscores and hyphens. Write
`\u{1F600}` for a scalar with up to six hex digits.

Use `\X` for one Unicode 18 extended grapheme cluster. For example, `é`,
`한`, `🇰🇷`, a joined emoji and CRLF each count as one. A match must start
at a cluster boundary in the original input. `find_from` skips any
remaining part of an earlier cluster. Invalid UTF-8 bytes form individual
clusters. `.` still consumes a single scalar. The same segmentation is
available incrementally as `std.grapheme.starts_cluster(&state, scalar)`
with a `zeroed(Segmenter)` and scalars from `std.utf8.decode_at`.

Group names follow Jihoop's identifier rules. Use `XID_Start` or `_` for
the first scalar and `XID_Continue` for the rest. Default-ignorable
characters such as zero-width joiners are excluded from names. Property
escapes still match the complete Unicode sets. Names are limited to 256
UTF-8 bytes and compare byte for byte. The pattern
`(?<도시>\p{Hangul}+) (?<번호>\p{Nd}+)` matches `서울 ٤٢`.
The template `$번호-${도시}` gives `٤٢-서울`.

## Stream bytes

Use `stream(mem, re)` for the first matching span or `full_stream(mem, re)`
to validate an entire stream. Both return `Result(*Stream, RegexError)`.
Each stream owns independent search storage and borrows the compiled program.
Feed chunks in order and always call `finish` to signal EOF.

```jihoop run
import std.arena { arena, release }
import std.option { Some }
import std.regex
import std.result { Ok }

let mem = arena()
defer release(mem)
if let Ok(re) = regex.compile(mem, `#(?<id>\d+)`) {
    if let Ok(s) = regex.stream(mem, re) {
        regex.feed(s, "서울 #4")
        regex.feed(s, "2")
        regex.finish(s)
        if let Some(id) = regex.stream_named(s, "id") { println(id.start, id.end) }
    }
}
```

This prints `8 10`. The input may split a UTF-8 scalar, an extended
cluster or a capture between any two bytes. No chunk is retained. Up to
three bytes of an incomplete scalar are copied between calls. EOF turns
each malformed trailing byte into one replacement scalar.

`feed` and `finish` return `Option(Span)` with absolute byte offsets.
`None` before EOF can mean a higher-priority path is still possible.
For `a.*z|b`, a first chunk of `ab` might still be followed by `z`.
A returned span is final, and later calls give the same result.
`stream_group(s, index)` and `stream_named(s, name)` read final captures.
To recover the matching bytes, retain the corresponding input yourself.

### Emit every non-overlapping match

Run [the ticket stream](../examples/script/regex_stream.jhp) with
`jihoop examples/script/regex_stream.jhp`. The first ticket spans bytes
7 through 9. Its `id` starts at 8. The second ticket is delivered at EOF.

1. Create `s` with `stream_all(mem, re, replay_bytes)`.
2. Call `feed_all(s, chunk, show)` for each byte slice.
3. Call `finish_all(s, show)` once to deliver any remaining matches.

Both calls return `Result(i64, RegexError)` with the number of matches
delivered during that call. The callback `show(hit: regex.Span, groups:
*regex.Stream)` receives a final span and a temporary capture view.
Read `stream_group` or `stream_named` inside the callback. Keep the
returned spans if needed. The chunk can expire after `feed_all` returns.
Repeated calls to `finish_all` deliver zero results.

The replay limit counts bytes after a provisional match. For example,
`a.*z|a` may need the entire suffix after the first `a` if a `z` never
arrives. The stream reserves the limit plus four decoder bytes. If the
limit is exceeded it stops and returns an error at the offending scalar's
absolute byte offset. Earlier callbacks remain valid. Time spent replaying
depends on how much of the window is revisited. For a complete input,
`indexed` avoids repeatedly examining long failed alternatives.

## Match many rules

`compile_set(mem, patterns)` combines a nonempty `[]str` into a single
instruction graph. On success, use `set_is_match(set, text)` for a boolean,
`matching(mem, set, text)` for all matching rule indices or
`matching_full(mem, set, text)` to require whole-input matches.
The indices are zero-based and appear once each in declaration order.
For example, patterns `["b", "a", "a"]` on `"abb"` yield `[0, 1, 2]`.
Each pattern can use its own group names and flags.

To split an expression into tokens, run
[`jihoop examples/script/regex_lexer.jhp`](../examples/script/regex_lexer.jhp).
Pass a slice of `Rule { kind, pattern }` to `lexer(mem, rules)`. The lexer
chooses the longest match starting at the current position. The earliest
rule wins a tie. For example, `if` can win over a later identifier rule,
while `iffy` selects the longer identifier. Even a lazy repeat or the
alternative `=|==` takes the longest possible token.

Iterate with `for tok in tokenize(lex, text)` or advance a saved cursor
with `next_token(&cursor)`. Each token gives its `kind`, `rule`, borrowed
`text` and byte range `[start, end)`. Unrecognized input produces rule
`-1` with an empty kind and consumes one scalar. The lexer rejects rules
with a potentially empty path, including assertions alone. Kinds must
contain 1 to 256 bytes. Sets and lexers accept up to 1,024 rules,
131,072 combined pattern bytes and 8,192 expanded instructions including
the branches between rules. A `RuleError` includes the rule index
(`-1` for a collection error), byte offset and message.
