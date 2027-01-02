# Check a regex at build time

[한국어](ko/regex-static.md) · [Regular expressions](regex.md) · [Typed captures](regex-extract.md)

Use a literal or a named text constant for a pattern that ships with the
program. The compiler checks the pattern, expands repetitions and emits
an instruction table. Equal decoded literals share an image within a
compilation. Each record type is checked separately. This example prints
`true` and `서울 42`.

```jihoop run
import std.arena { arena, release }
import std.regex
import std.result { Ok, Err }

struct Ticket { team: str, id: u32 }
const TICKET = `(?<team>\p{L}+)-(?<id>[0-9]+)`

let mem = arena()
defer release(mem)
let re = regex.static_compile(mem, TICKET)
println(regex.full_match(re, "서울-42"))
match regex.static_extract(Ticket, mem, TICKET, "서울-42") {
    Ok(ticket) => println(ticket.team, ticket.id)
    Err(e) => println(e.field, e.message)
}
```

Try removing `?<id>` from the second group. `jihoop check` points to the
call and to the `id` field that needs a name. An unclosed group points
to the opening parenthesis in the source, even in an escaped string.
Pattern offsets count decoded UTF-8 bytes from zero.

## Choose when to allocate

- `static_compile(mem, pattern)` materializes a matcher in a live arena.
  Reuse the matcher in a loop. It has the same search and capture semantics
  as `compile` and returns a pointer directly. A null arena gives a null pointer.
- `static_extract(T, mem, pattern, text)` loads a matcher and converts the
  first match to `T`. All fields must be public and each needs a named
  group, including optional fields. Missing matches, unmatched required
  groups and invalid values still return `Err` at run time. For repeated
  conversions, load once with `static_compile` and pass the matcher to
  `extract` or `extract_full`.
- `const IMAGE = regex.static_pattern(TICKET)` embeds just the table.
  `regex.load(mem, IMAGE)` returns a fresh matcher as a `Result`.
  See the [complete example](../examples/script/regex_static.jhp).

These three static calls must be direct. Import aliases and immutable
bindings such as `let pattern: str = TICKET` keep the original literal
and its source position. Use `compile(mem, pattern)` for a mutable
binding or a pattern computed at run time.

## Reusing compiled data

`encode(mem, re)` returns `Result(str, RegexError)`. The successful
value is a binary `str` that can contain zero bytes. Keep it as bytes.
`load` checks instruction bounds, links,
classes, names and group slots and rebuilds mutable search queues. The
input bytes can expire after loading. A malformed image returns a
`RegexError` whose offset is in the image.

The format is internal to a compiler and standard library revision.
Rebuild images when upgrading, including after Unicode table changes.
For long-lived storage keep the pattern and compile it again. Use
`prepare` and `matcher` to share a program between workers in one process.
