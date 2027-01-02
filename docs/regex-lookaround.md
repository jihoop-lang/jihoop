# Match text by checking its surroundings

[한국어](ko/regex-lookaround.md) · [Regular expressions](regex.md)

Use `compile_with_lookaround` to test what comes before or after a match
without including that context in the result. This pattern finds a price
between a `#` with optional whitespace and the Korean currency unit `원`.

```jihoop run
import std.arena { arena, release }
import std.regex
import std.result { Ok, Err }

let mem = arena()
defer release(mem)
let text = "#42원 #333점 # 7원"
match regex.compile_with_lookaround(mem, `(?<=#\s*)(?<price>\d+)(?=원)`) {
    Ok(code) => {
        match regex.look_matches(mem, code, text) {
            Ok(cursor) => {
                for price in cursor { println(price.start, price.end, price.text) }
            }
            Err(message) => println(message)
        }
    }
    Err(e) => println(e.offset, e.message)
}
```

The output is `1 3 42` and `17 18 7`. Offsets count UTF-8 bytes.
The middle value has a different unit, so the lookahead fails there.

## Four zero-width tests

| Syntax | Condition at the current position |
| --- | --- |
| `(?=p)` | A match of `p` starts here. |
| `(?!p)` | No match of `p` starts here. |
| `(?<=p)` | A match of `p` ends here. |
| `(?<!p)` | No match of `p` ends here. |

Both directions accept variable-length alternatives, unbounded repetition
and nested assertions. Anchors, ASCII word boundaries and `\X` use the
original input context. For example, `(?=\X)` finds every grapheme start.
A standalone assertion returns empty matches. `(?=aba)` on `ababa` visits
offsets 0 and 2.

Use `(?:...)` for grouping inside assertions. Captures inside an assertion,
backreferences and quantifiers directly on an assertion are rejected.
Outer groups keep their ordinary names, numbering and priority.

## Use a compiled program

- `compile_with_lookaround(mem, pattern)` returns
  `Result(*Lookaround, RegexError)`. Share this immutable program across
  inputs. The ordinary `compile` entry point rejects lookaround.
- `look_matches(mem, code, text)` returns `Result(Matches, str)`. Iterate
  with `for` or `next`, use `next_captures(mem, &cursor)` followed by
  `look_named(code, groups, "price")`, or read a typed record through
  `next_extract`. Keep the program, input and cursor arena alive.
  Ordinary matches and captures borrow the original input. Typed records
  copy their text into the destination arena.
- `look_full_match(mem, code, text)` returns `Result(bool, str)` and
  requires the consuming part to cover the entire input.

## Work and storage

Each call prepares all assertions once, innermost first. A forward scan
records every possible lookbehind end. A reverse scan records lookahead
starts. The outer matcher consults these results in constant time per
assertion. Preparation and one search each take linear time in the input
length for a fixed pattern. As with ordinary cursors, successive searches
can revisit input after a shorter alternative wins.

The compiler allows up to 32 assertions and charges all bodies and their
accept instructions against the shared 8,192-step limit. For `n` input
bytes the cursor arena stores `floor(n / 8) + 1` bytes per assertion, plus
one row of that size if any lookahead uses `\X`. The API reports an error
if the table exceeds the arena's single-allocation limit. Use a separate
arena per input when processing many texts. Lookaround requires a complete
input and has a separate program type from streaming and automata APIs.
