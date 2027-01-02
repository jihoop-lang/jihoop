# Regular expressions

[한국어](ko/regex.md) · [Patterns and matches](api.md#match-regular-expressions)

Run `jihoop examples/script/regex_rewrite.jhp` to [read and rearrange dates](../examples/script/regex_rewrite.jhp).
The first day, `02`, starts at byte 15 in the original input. All matches
borrow their text. Keep the input alive as long as you need any of the views.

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
