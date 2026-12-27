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

[`std.input`](../lib/std/input.jhp) returns `Result(T, InputError)`.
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
- `chars(s)` and `split(s, "")` yield one Unicode scalar at a time.
  A malformed byte makes a one-byte piece. A letter and a combining
  mark are two pieces. A loop directly over `s` visits bytes.
- `index_of(s, part)` returns `Some(byteOffset)` or `None`. The empty
  pattern starts at 0. To ask a yes-or-no question, use `contains`,
  `starts_with` or `ends_with`. All three accept an empty pattern.

## Numbers, bytes and native code

- [`std.number`](../lib/std/number.jhp) formats `f32`, `f64` and `u64`.
  Reuse a `NumberBuffer` after consuming its previous string.
- [`std.file.read`](../lib/std/file.jhp) reads a regular file into an
  arena up to a byte limit. It returns null on error. Use the buffer's
  `len` for binary data. The extra zero byte is outside that length.
- [`std.utf8.decode`](../lib/std/utf8.jhp) reads one scalar from a
  pointer and a byte count. On malformed input it reports `valid = false`,
  U+FFFD and width 1. Empty input has width 0.
  `utf8.decode_slice(bytes)` does the same for a byte slice or `str`.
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

    let positions = map.new([]u8, i64, mem, string.hash, string.equal)
    let key = string.trim_ascii(string.from_c("  answer  "))
    map.put(positions, key, sort.binary_search(xs, 42))
    let i = value_or(map.get(positions, string.from_c("answer")), -1)
    if i >= 0 { print_int(xs[i]); println("") }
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
  for `i64`. For other types use `by(xs, less)` for in-place heapsort
  and `lower_bound(xs, key, less)` for the first insertion position.
  Supply the same strict ordering and keep the searched input sorted.
  The generic `by` and `lower_bound` functions are also available from
  [`std.sort.generic`](../lib/std/sort/generic.jhp) on their own.
- [`std.hashmap`](../lib/std/hashmap.jhp) uses linear probing. Provide
  functions `fn(K) -> i64` and `fn(K, K) -> bool`. Equal keys must hash
  alike. `put` returns true on insertion and false on replacement.
  `get` copies a value into an option. `erase` reports whether a key was
  removed. A slice key borrows its bytes. Keep those bytes live and
  unchanged until removal. Use `slice.clone` for temporary keys.
  See the [probe, growth and deletion proofs](pcc.md) for the model and its assumptions.

Treat collection metadata as read-only. Arena reset or release invalidates
the collections and all borrowed storage. The generic map and heapsort
are tested separately from the verified integer algorithms.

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
