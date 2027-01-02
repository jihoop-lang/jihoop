# Read typed records from regular expressions

[한국어](ko/regex-extract.md) · [Regular expressions](regex.md)

Give a capture the name of a struct field. `extract_full` checks the whole
input and converts the captured bytes into that field's type. This program
prints `Alice 24 true`.

```jihoop run
import std.arena { arena, release }
import std.regex
import std.result { Ok, Err }

struct User { name: str, age: i64, active: bool }

let mem = arena()
defer release(mem)
let pattern = `(?<name>\p{L}+) age=(?<age>\d+) active=(?<active>true|false)`
match regex.compile(mem, pattern) {
    Ok(re) => {
        match regex.extract_full(User, mem, re, "Alice age=23 active=true") {
            Ok(user) => println(user.name, user.age + 1, user.active)
            Err(e) => println(e.field, e.start, e.end, e.message)
        }
    }
    Err(e) => println(e.offset, e.message)
}
```

Run the [ticket log](../examples/script/regex_extract.jhp) with
`jihoop examples/script/regex_extract.jhp`. The second ticket contains
`2023-02-29`. Its spelling matches the pattern, but that date does not
exist. The program reports the `due` field at bytes 42 through 51 and
continues with the third ticket.

## Choose what to convert

Each function returns `Result(T, regex.ExtractError)`.

| Call | Input |
| --- | --- |
| `extract(T, mem, re, text)` | First match anywhere |
| `extract_full(T, mem, re, text)` | One match covering the whole input |
| `extract_captures(T, mem, re, groups)` | Saved groups from the same expression, without searching again |
| `next_extract(T, mem, &cursor)` | Next match from `find_all` or `find_overlapping` |

A cursor advances once even if conversion fails. Stop at
`regex.ExtractNoMatch`. Keep the input and matcher alive while advancing.
Direct searches and cursor reads use the matcher's capture slots without
allocating a list. Each returned record retains its strings, `Match.text`
and big integers in `mem`, so you can reuse the input buffer. Allocations
made before a later field fails stay in the same arena. For streaming a
large log, use a separate result arena and reset it after consuming each row.

## Select fields and types

The compiler [specializes the field visits](language.md#visit-the-fields-of-a-struct)
for the exact Jihoop struct. Use public fields. Unions and unsupported field
types give compile-time errors. Each field needs a named group, including
an `Option` field. Names match exactly, including case. Extra groups are
ignored. The first failed field in declaration order determines the error.

| Field type | Conversion |
| --- | --- |
| `str` | Exact bytes, including embedded NULs |
| `regex.Match` | Original half-open byte range and a copy of the matched bytes |
| `bool` | Exactly `true` or `false` |
| `i8`, `i16`, `i32`, `i64` | Signed decimal with a range check |
| `u8`, `u16`, `u32`, `u64` | Unsigned decimal with a range check, no minus sign |
| `f32`, `f64` | [Decimal input rules](api.md#read-a-number-or-a-line), including exponents |
| `std.date.Date`, `std.date.DateTime` | [Gregorian date or timestamp with an offset](api.md#dates-and-times) |
| `std.bigint.BigInt`, `std.bigint.BigUint` | Arbitrary-precision signed or unsigned decimal |
| `std.option.Option(T)` | `None` for a skipped group or `Some` after converting a participating group to one of the types above |

An empty group participates. An empty capture yields `Some("")` for
`Option(str)` and a conversion error for `Option(i64)`. Numeric parsers
allow surrounding ASCII whitespace. A repeated group supplies its last
participating capture.

## Handle errors

The `kind` field selects the reason. `field` is the field name, or `""` when
there is none. `group` is its numbered slot. `start` and `end` describe
`[start, end)` in the original input, measured in bytes. Missing indices
are `-1`. The name and `message` remain available independently of the input.

| Kind in `std.regex` | Reason |
| --- | --- |
| `ExtractNoMatch` | Search or cursor found nothing, or the saved group list is empty |
| `UnknownGroup` | The pattern has no group with this field name |
| `AbsentCapture` | A required group did not participate |
| `InvalidCapture` | The captured text cannot be parsed as the requested type |
| `CaptureOverflow` | The value exceeds the destination range or the allocation limit |
| `InvalidExtractInput` | Missing arena, matcher or cursor, or incomplete saved group list |
