# Library reference

Search for a declaration by name, or choose a module below. Each module
lists its direct imports and public declarations. A `pub` next to an
import marks a [re-export](modules.md#publish-an-interface).
The source link beside each name opens the implementation at its first line.

A `*` for a module means all its public names. An alias such as `as io` in
[the standard library root](../lib/std/mod.jhp) exposes a namespace.

At a terminal, `jihoop doc sum` prints an import and a short example.
Inside `jihoop repl`, try `:doc sum`. Use `jihoop doc std` to
[browse public names](compiler.md#terminal-documentation) offline.

## Work with a project

Use [std.package](project.md) for project metadata and [std.testing](testing.md)
for expectations. On a native host, import [std.task, std.build or std.ci](tasks.md)
directly to run commands and build programs. The compiler also uses
`std.file.write_new` for exclusive file creation and
`std.path.executable_path` for target-specific output names.
`std.file.write_new_mode` accepts a Unix permission mode as its fourth
argument. For published assets, use `std.task.publish_file`.

## Read a number or a line

Type `42` in **Program input** and press **Run**. You should see `Ok(42)`.
Try `4.2` for `Err(InvalidInteger)`. Clear the input and run again to see
`Err(EndOfInput)`.

In a terminal, run `out/jihoop run examples/learn/input.jhp`, type `42`
and press Enter. [The program](../examples/learn/input.jhp) is the same.

```jihoop run stdin
import std.input { read_int }

println(read_int())
```

The line and integer readers in [`std.input`](../lib/std/input.jhp)
return `Result(T, InputError)`.
Use `match` to choose what to do with the answer or error. The module
also exports [`Result`, `Ok` and `Err`](../lib/std/result.jhp).

- `read_int()` reads one line from standard input and returns an `i64`
  on success. For text you already have, `parse_int("  -42 ")` returns
  `Ok(-42)`. Its `*u8` argument ends at the first NUL.
- Both accept surrounding ASCII whitespace, an optional `+` or `-` and
  one or more decimal digits `0` through `9`. Blank text gives `EmptyLine`.
  Malformed text or a null pointer gives `InvalidInteger`. Values outside
  −9223372036854775808 through 9223372036854775807 give `IntegerOutOfRange`.
- `read_line(mem)` keeps a NUL-terminated string in the arena until you
  reset or release it. A blank line yields `Ok("")`. Reaching EOF before
  any bytes yields `Err(EndOfInput)`.

[Add the numbers in a list](../examples/learn/parse.jhp). The middle
entry fails to parse, so only `14` and `28` count. Change `"oops"` to
`"-2"` to get `40`.

```jihoop run
import std.input { parse_int, Ok }

var total = 0
for text in ["14", "oops", "28"] {
    if let Ok(n) = parse_int(text) { total += n }
}
println(total)
```

Each element here is a `str`. You can also pass a `u8` array or slice.
The parser stops at the view's end, so `parse_int("42x"[..2])` gives
`Ok(42)`. An embedded NUL in a view is invalid. A plain quoted argument
or a `*u8` uses the C string rule above.

For decimal measurements use `parse_f32` or `parse_f64`. Try these
[readings](../examples/learn/readings.jhp). The last one has an extra
unit, so it gives `Err(InvalidFloat)`.

```jihoop run
import std.input { parse_f32, parse_f64 }

println(parse_f32(".125"))
for s in [" -2.5 ", "3e-2", "12kg"] { println(parse_f64(s)) }
```

Both functions accept the same text and byte inputs as `parse_int`.
They allow surrounding ASCII whitespace, a leading sign, a decimal point
and an optional `e` or `E` exponent with its own sign. Write at least one
digit before or after the point. An exponent needs at least one digit.
Blank input, underscores, type suffixes, `inf` and `nan` give `InvalidFloat`.
The other `FloatError` case is `FloatOutOfRange` for overflow.
Rounding goes directly to the requested precision, with ties to even.
Very small values can round to signed zero.

What if you want a name? Enter `Robin` below and run the program to see
`Hello, Robin`. The arena holds the line until `release(mem)`.

```jihoop run stdin
import std.arena { arena, release }
import std.input { read_line, Ok, Err }

let mem = arena()
match read_line(mem) {
    Ok(name) => println("Hello,", name)
    Err(reason) => println(reason)
}
release(mem)
```

`read_line` and `read_int` accept up to `LINE_LIMIT` (4096) bytes per
line. For a different limit, pass a writable slice to
`read_line_into(storage)`. It reserves one byte for the NUL and returns
the number of bytes before it. For example, `var buf = zeroed([33]u8)`
gives `read_line_into(buf[..])` room for 32 bytes. On failure the first
byte is cleared. An empty slice or null arena gives `MissingStorage`
without consuming input.

All three readers strip LF or CRLF, accept a final unterminated line
and keep a lone CR as data. They consume the rest of a rejected line
before returning `LineTooLong` or `EmbeddedNul`, so the next call starts
on a fresh line. Interrupted reads retry. Other system errors give
`ReadFailed(code)` with the negative status from `os_read`.

For many lines from an open file or pipe, create one reader with
`let r = line_reader(mem, fd, limit)`. Use `0` for standard input. The
limit counts bytes per line, excluding LF or CRLF. A null arena, negative
descriptor or limit outside 0 through 536870911 returns a null pointer.

- `next_line(r)` returns `Ok(line)` with a borrowed `str`, preserving
  embedded zeros and a final line without LF. Consume or copy it before
  the next call. Keep the reader's arena alive throughout the loop.
- After `Err(LineTooLong)`, continue with the next line. `Err(EndOfInput)`
  and `Err(ReadFailed(code))` end the stream.
- The reader buffers ahead. Use it exclusively until finished, then close
  your file descriptor. For a prompt that shares stdin, use `read_line`.

The [JSON Lines report](../examples/script/jsonl.jhp) uses a second arena
for decoded values and resets it after each record.

## Work with text

[Add up the scores](../examples/learn/scoreboard.jhp) for each player.
The first field in a row holds a name. Each remaining field can add
points. Change `17` to `22` to make all three scores equal.

```jihoop run
import std.text { lines, split }
import std.input { parse_int, Ok }

let results = "Ada,12,30\nLin,20,17\nMax,9,8,25"
for row in lines(results) {
    var total = 0
    for i, field in split(row, ",") {
        if i == 0 {
            print(f"{field}: ")
            continue
        }
        if let Ok(points) = parse_int(field) { total += points }
    }
    println(total)
}
```

[`std.text`](../lib/std/text.jhp) works on borrowed `str` values.
Every piece still uses the original bytes, so keep that storage alive.
A loop asks for one piece at a time and stops immediately on `break`.

- `lines(s)` strips LF or CRLF from each line. It keeps blank lines
  between breaks. A final break ends the last line.
- `split(s, ",")` keeps empty fields, even at the start or end.
  The separator can span multiple bytes. Fields have no quoting rules.
- `words(s)` skips runs of ASCII whitespace. `trim(s)` drops it at
  both ends of the view.
- `unicode_words(s)` splits on Unicode `White_Space`, including nonbreaking
  spaces and ideographic spaces. Punctuation stays attached to words.
  Use `unicode_space(cp)` for the same test on one decoded scalar.
  For example, `unicode_space(0x3000)` returns `true`, while a zero-width
  space (`0x200b`) returns `false`.
- `chars(s)` and `split(s, "")` yield one Unicode scalar at a time.
  A malformed byte makes a one-byte piece. A letter and a combining
  mark are two pieces. A loop directly over `s` visits bytes.
- To keep a letter and its accents together, import `clusters` from
  `std.grapheme`. The [example](../examples/script/graphemes.jhp) visits
  four pieces in `"é한🇰🇷👩🏾‍🚀"`. Each piece borrows the original bytes.
  `clusters(s)` follows the Unicode 18 default extended grapheme rules
  in [UAX #29](https://www.unicode.org/reports/tr29/tr29-49.html).
  A malformed byte forms its own piece. To advance manually, pass
  `&cursor` to `std.grapheme.next` for a `Some(str)` or `None`.
- `index_of(s, part)` returns `Some(byteOffset)` or `None`. The empty
  pattern starts at 0. To ask a yes-or-no question, use `contains`,
  `starts_with` or `ends_with`. All three accept an empty pattern.
- `collect(mem, parts)` gathers the remaining views from a cursor such as
  `split(text, ",")` into a mutable slice. You can index and reorder the
  fields. They still borrow the input, and the original cursor stays put.
- `count(text, pattern)` counts non-overlapping matches. An empty pattern
  matches every boundary between characters and both ends, as in `replace`.
- `repeat(mem, text, times)` concatenates copies in the arena. Zero or
  negative counts return an empty string.
- `join(mem, values, separator)` copies a slice of strings into `mem`,
  preserving empty fields and NUL bytes. An empty slice produces `""`.
  For example, `join(mem, ["a", "", "b"], ":")` gives `"a::b"`.
  Both `repeat` and `join` allocate the result once. They check the total
  byte count against the arena's 1 GiB limit per allocation before copying.
- `replace(mem, s, part, value)` copies the result into the arena `mem`.
  It replaces non-overlapping matches from left to right. An empty pattern
  inserts `value` at both ends and between the pieces produced by `chars`.
- `upper(mem, s)` and `lower(mem, s)` copy Unicode 18 uppercase and
  lowercase text into `mem`. They use default casing independent of the
  system locale. For example, `upper(mem, "Straße")` gives `"STRASSE"`
  and `lower(mem, "ΟΣ")` gives `"ος"`. Embedded zeros and malformed UTF-8
  bytes pass through unchanged.
- `casefold(mem, text)` applies Unicode 18 full default folding for
  caseless comparisons. Both `"Straße"` and `"STRASSE"` fold to `"strasse"`.
  Both forms of lowercase Greek sigma fold to `"σ"`. Folding preserves
  embedded zeros and malformed bytes and does not normalize the text.
- `nfc(mem, text)` and `nfd(mem, text)` copy text into the arena in Unicode
  18 canonical composed or decomposed form. For example, `nfc(mem, "é")`
  gives `"é"`. `nfd(mem, "é")` gives `e` followed by a combining acute accent.
  Both preserve embedded zeros and malformed bytes. Neither applies
  compatibility mappings, so `"①"` stays distinct from `"1"`.
- Use `casefold_nfc(mem, text)` for a composed key that ignores case and
  canonical spelling differences. Both `"CAFÉ"` and `"café"` give `"café"`.
  The [word counter](../examples/script/top.jhp) uses these keys. Original
  strings, identifiers and ordinary byte comparisons stay unchanged.

## Decode JSON

Use [`std.json`](../lib/std/json.jhp) to decode strings and inspect
fields. `json.decode(mem, source)` returns a pointer to the root or
null on invalid input. Pass a field such as `json.field(root, "amount")`
to `json.as_int` for an `Option(i64)`, `json.as_string` for an `Option(str)`
or `json.as_bool` for an `Option(bool)`. A boolean `false` gives
`Some(false)`. Missing fields, JSON null and mismatched types give
`None`. Integers must fit in a signed 64-bit word and have no decimal
point or exponent. A string borrows the decoded bytes, including zero
bytes. `json.encode_string(mem, s)` quotes and escapes them for output.
To write directly to an arena buffer, use `json.quote_slice(b, bytes)`.
It returns the number of bytes appended, including the two quotes.
Pass `null` for `b` to measure the result without writing it. Both
encoders replace each malformed UTF-8 byte with `\ufffd`.

Use `json.append_value(b, value)` for any decoded node, including an
object or array. It returns the byte count and accepts a null buffer
to measure the output. A missing node adds nothing. A JSON null adds
the four bytes `null`. Pass unmodified nodes from the reader.

The reader accepts up to 131,072 values, counting each container as one
value. The root has depth 0 and the deepest value can have depth 64.
Object names must contain no NUL bytes. Strings must use valid UTF-8.
The reader and encoder track nesting with a fixed array of 64 parent
pointers. You can build the [JSON selector](../examples/script/json_get.jhp)
with `--target wasm32 --static-safety`.

For input already in a byte slice, `json.parse_slice(mem, bytes, null)`
reads directly from that view and returns null on failure. Pass
`&issue` for the location, with `var issue = zeroed(json.JsonError)`.
The decoded tree owns its keys, strings and number spellings in `mem`.
You can reuse the input buffer as soon as the call returns.

Use `json.try_decode(mem, source)` for a `Result(*json.Value, json.JsonError)`.
On failure, `offset` counts bytes from zero. `line` and `column` start at
one. Each Unicode scalar counts as one column, including a tab. CRLF, CR
and LF each count as one line break. The error's `message` is a static
C string. This example prints `1 13 trailing comma`.

```jihoop run
import std.arena { arena, release }
import std.json
import std.result { Ok, Err }

let mem = arena()
match json.try_decode(mem, `{"id": ["🌒",]}`) {
    Ok(_) => println("ok")
    Err(e) => println(e.line, e.column, e.message)
}
release(mem)
```

Use `json.as_f64(value)` for measurements written as integers, fractions
or numbers with exponents. It returns `Some` with the nearest `f64`,
including signed zero, or `None` on overflow or a type mismatch. Use
`as_int` for exact integer identifiers that may exceed 53 bits.

`json.at(items, 0)` returns the first array element. A negative index,
an absent element or a non-array gives a null pointer. A JSON `null`
element has a node whose kind is `json.NIL`. Each lookup walks from the
start. Use `for item in json.children(items)` for a single pass over an
array or object. Object members keep their input order and any repeated
keys. Read the name with `str(item.key)`. Missing values and scalars
yield no children. See the [city averages](../examples/script/averages.jhp).

For repeated lookups, use `let rows = json.collect(mem, json.children(items))`
once. The resulting slice gives constant-time access to `rows[i]` when
`0 <= i < rows.len`. Collection takes linear time and stores one pointer
per remaining child in `mem`. It leaves the cursor in place. Reordering the
slice leaves the tree unchanged. Keep the decoded tree alive while using
the pointers.

### Select and print a JSON value

`json.pointer(root, path)` follows a JSON Pointer (RFC 6901) without
allocating. The result borrows a node from the decoded tree. This
example prints `{"n":1.20,"ok":false}`.

```jihoop run
import std.arena { arena, release }
import std.json

let mem = arena()
let root = json.decode(mem, `{"a/b": [{"~key": {"n": 1.20, "ok": false}}]}`)
let value = json.pointer(root, "/a~1b/0/~0key")
if value != null { println(json.encode(mem, value)) }
release(mem)
```

- `""` selects the root. Each `/` begins a new token, so `"/"` selects
  the empty name in an object. Write `~0` for `~` and `~1` for `/`.
  Names match exactly, without Unicode normalization or URL decoding.
- Array indices start at `0`. Use decimal digits without signs, whitespace
  or leading zeros. An object can still have a name such as `"01"`.
- An invalid path, a missing value or a repeated name along the path
  gives a null pointer. A JSON `null` gives a node of kind `json.NIL`.

`json.encode(mem, value)` copies one decoded subtree into `mem` as compact
JSON. It keeps object order, duplicate names, exact number spellings and
embedded zero bytes in strings. It escapes strings again, so their spelling
can change. A missing pointer gives an empty string. A JSON `null` encodes
as `null`. Pass unmodified nodes from the reader, within its depth and
value limits above. The output must fit in one arena allocation (1 GiB).

## Read CSV records

[`std.csv`](../lib/std/csv.jhp) reads comma-separated fields, including
quoted commas, doubled quotes and embedded newlines. The
[city example](../examples/learn/records.jhp) prints `city count` followed
by `Seoul, KR 42`. Both records in this input have two fields.

```jihoop run
import std.arena { arena, release }
import std.csv
import std.result { Ok, Err }

let mem = arena()
let input = csv.rows(mem, "city,count\n\"Seoul, KR\",42")
while true {
    match csv.read_row(input) {
        Ok(fields) => {
            if fields.len != 2 { println("expected two columns"); break }
            println(fields[0], fields[1])
        }
        Err(reason) => {
            if reason != csv.EndOfCsv { println(reason) }
            break
        }
    }
}
release(mem)
```

- `csv.rows(mem, text)` borrows the input. For an open file or stdin,
  use `csv.stream(mem, fd, limit)`. Keep the arena alive and close your
  file when finished. A null arena, negative descriptor or limit outside
  0 through 536870911 gives a null reader.
- `csv.read_row(input)` returns `Result([]str, CsvError)`. Copy any fields
  you need to keep before the next call. Records end with LF, CRLF, CR
  or the end of input. An initial UTF-8 BOM and blank lines are skipped.
  `input.record` counts records from 1, including the header.
- The stream limit counts encoded bytes in a record, including quotes,
  commas and quoted newlines. It excludes the outer line ending.
  `RecordTooLong` indicates overflow. `QuoteInField`, `UnterminatedQuote`
  and `InvalidDelimiter` report malformed quoting. `CsvReadFailed(code)`
  reports a system error. A missing reader gives `InvalidReader`.
  All errors stop the reader. Only `EndOfCsv` signals normal completion.

Use `csv.encode_row(mem, fields)` to copy one record into the arena.
Add the line ending yourself. The following example prints `"Seoul, KR",42`.

```jihoop run
import std.arena { arena, release }
import std.csv

let mem = arena()
println(csv.encode_row(mem, ["Seoul, KR", "42"]))
release(mem)
```

Fields with a comma, quote, CR or LF are quoted. Inside a quoted field,
each quote appears twice. Spaces, zero bytes and a leading UTF-8 BOM
survive a round trip. An empty list produces no record. A single empty
field produces `""`, so the reader keeps the row.

The [sales report](../examples/script/sales.jhp) checks the header and
row width before using field indices. Use `--csv` to export its results.

## Numbers, bytes and native code

- [`std.number`](../lib/std/number.jhp) formats `f32`, `f64` and `u64`.
  Reuse a `NumberBuffer` after consuming its previous string.
  For signed 64-bit amounts, use `number.checked_mul(quantity, price)`
  and `number.checked_add(total, amount)`. Each returns `Some(result)`
  if the exact result fits and `None` on overflow.
- [`std.file.read`](../lib/std/file.jhp) reads a regular file into an
  arena up to a byte limit. It returns null on error. Use the buffer's
  `len` for binary data. The extra zero byte is outside that length.
- `std.file.read_stream(mem, fd, limit)` reads through EOF from an open
  descriptor such as standard input (`0`) and leaves it open. It preserves
  embedded zeros and line endings. On error or overflow it returns null.
  Checking for overflow consumes one byte beyond the limit.
- [`std.utf8.decode`](../lib/std/utf8.jhp) reads one scalar from a
  pointer and a byte count. On malformed input it reports `valid = false`,
  U+FFFD and width 1. Empty input has width 0.
  `utf8.decode_slice(bytes)` does the same for a byte slice or `str`.
  To start at a byte offset, use `utf8.decode_at(bytes, offset)`.
  An offset outside the slice returns width zero. Starting on a
  continuation byte returns an invalid scalar with width one.
  `utf8.encode(code, &bytes)` writes one scalar into a `[4]u8` array
  and returns its byte count without a terminator. Invalid scalars
  return 0 and leave the array untouched.
- [`std.env.get`](../lib/std/env.jhp) looks up a borrowed value in a
  null-terminated array of `NAME=value` pointers. On native hosts pass
  `argv + argc + 1`. Windows compares ASCII names without regard to case. A missing name yields null. An empty value points
  to a zero byte.
- Use `std.ffi` to load C functions on [Linux](targets.md#calling-c-on-linux),
  [macOS and Windows](targets.md#macos-and-windows). Linux programs can also
  [send descriptors](targets.md#unix-sockets-and-shared-memory)
  with `libjihoop.socket`.

- See [processes and paths](targets.md#native-processes-and-paths) for `std.process`,
  `std.path`, `std.time` and `std.env.with_value`.
- On Linux and [Jihoox](targets.md#x86-64-jihoox), use `std.thread.cpu_count()` and
  `std.thread.current_cpu()` to inspect CPU availability and placement.
  See [native threads](targets.md#native-threads-and-terminals) for `spawn` and `join`.
- `std.path.file_uri(mem, path)` percent-encodes an absolute path for a
  language server. `std.path.file_path(mem, uri)` decodes a local file URI
  and returns null for an invalid escape, invalid UTF-8 or a remote host.
  Both accept NUL-terminated strings and allocate the result in `mem`.
- [`std.sha256.hex`](../lib/std/sha256.jhp) fills a `[65]u8` with 64 lowercase
  hexadecimal digits and a terminating NUL.

## Slices and collections

A [slice](language.md#slices) is a view. The examples below use an
arena to keep the elements alive. [This program](../examples/slice_collections.jhp)
prints `42`. It borrows a vector after its last push, sorts it, then
looks up a byte string in a map.

```jihoop run
import std.arena { arena, release }
import std.vec
import std.hashmap as map
import std.string
import std.sort
import std.io { print_int, println }
import std.option { value_or }

fn main() {
    let mem = arena()
    let values = vec.new(i64, mem)
    vec.append(values, [19, 7, 42, 3][..])
    vec.push(values, 8)
    let xs = vec.view(values)
    sort.insertion_sort(xs)
    let index = sort.binary_search(xs, 42)

    let positions = map.new([]u8, i64, mem, string.hash, string.equal)
    let key = string.trim_ascii(string.from_c("  answer  "))
    map.put(positions, key, index)
    let i = value_or(map.get(positions, string.from_c("answer")), -1)
    if i >= 0 && i < xs.len { print_int(xs[i]); println("") }
    release(mem)
}
```

- [`std.slice`](../lib/std/slice.jhp) provides `get`, returning `None` for
  either invalid end, plus `swap`, `reverse` and a shallow `clone` into an arena.
- [`std.vec`](../lib/std/vec.jhp) grows with `push` and `append`. `reserve`
  takes the total desired capacity. `pop` returns an option. `clear` keeps
  the storage. Reacquire `view` after changing the length or capacity.
- [`std.string`](../lib/std/string.jhp) works on byte slices. `from_c`
  borrows a NUL-terminated string. `view` borrows an arena buffer and
  `append` preserves embedded zeros. `to_c` copies into an arena and
  returns null on embedded zeros. `trim_ascii` removes ASCII whitespace
  at the ends. Equality and hashing compare bytes without normalization.
- Import [`std.sort`](../lib/std/sort.jhp) separately to opt into the
  [verified insertion sort](structural.md) and [binary search](memory.md#binary-search-on-a-slice)
  for `i64`. For any element type, `by(xs, less)` sorts in place without
  allocating. It takes linear time on ordered or strictly descending input,
  and on `n` elements with at most `n` out-of-order pairs (inversions).
  It reverses the first descending run and tries a bounded insertion pass.
  For larger disordered slices it partitions around a median of three
  keys, with a fixed stack and a heapsort fallback. This bounds the
  worst case at O(n log n).
  Use `lower_bound(xs, key, less)` to find the first insertion position
  in a sorted slice. Supply the same strict ordering to both functions.
  Use `first_by(mem, xs, k, less)` for a sorted copy of just the first
  `k` elements under that ordering. It leaves `xs` untouched and allocates
  only the result. As with `by`, equivalent elements can change order.
  All three functions are also available from
  [`std.sort.generic`](../lib/std/sort/generic.jhp) on their own.
- [`std.hashmap`](../lib/std/hashmap.jhp) uses linear probing. Provide
  functions `fn(K) -> i64` and `fn(K, K) -> bool`. Equal keys must hash
  alike. `put` returns true on insertion and false on replacement.
  `get` copies a value into an option. `erase` reports whether a key was
  removed. A slice key borrows its bytes. Keep those bytes live and
  unchanged until removal. Use `slice.clone` for temporary keys.
  See the [probe, growth and deletion proofs](pcc.md) for the model and its assumptions.
- [`std.counter`](../lib/std/counter.jhp) totals signed integers by string
  key. Start with `let counts = counter.new(mem)` and call
  `counter.add(counts, word, 1)` for each word. New keys are copied into
  the arena. `add` wraps on overflow like ordinary `i64` addition.
  `counter.try_add(counts, name, amount)` returns `false` on overflow and
  leaves the previous count unchanged.
  `counter.items(counts)` borrows the rows in first-seen order
  until the next addition. `counter.ranked(counts)` returns a copy in
  descending order by count, keeping ties in first-seen order. Each row
  has a `name`, `count` and zero-based insertion `index`. To keep only
  the [ten most frequent words](../examples/script/top.jhp), use
  `counter.top(counts, 10)`. It copies at most ten rows and keeps the
  same tie order. Both `top` and `first_by` return an empty slice for a
  nonpositive limit.

Treat collection metadata as read-only. Arena reset or release invalidates
the collections and all borrowed storage. The generic map and sorting
functions are tested separately from the verified integer algorithms.

## Reading a declaration

Consider the type of `map` in [option.jhp](../lib/std/option.jhp).

```text
pub fn map(comptime T: type, comptime U: type, x: Option(T), comptime f: fn(T) -> U) -> Option(U)
```

The input holds a `T` and the output holds a `U`. Supply a function from
`T` to `U`. The compiler can infer both types from the value and function.
Here an integer becomes a Boolean.

```jihoop run
import "@std/io.jhp" { println }
import "@std/option.jhp" { None, Some, map, value_or }

fn positive(n: i64) -> bool { n > 0 }

fn main() {
    let answer = Some(42) |> map(positive) |> value_or(false)
    println(if answer { "yes" } else { "no" })
}
```

Try replacing `Some(42)` with `None`. The fallback now supplies the
answer. See [type and function arguments](language.md#types-and-functions-as-compile-time-arguments)
for more about specialization.

## Checking a module locally

Read the same sources in `lib/` beside the installed `bin/` and `docs/`.
Use `jihoop check --lib FILE.jhp` to check a library source without a
`main` function. For mathematical declarations and their sources, see
the [libmath reference](https://jihoop-lang.github.io/libmath/docs/api/).
