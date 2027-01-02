# Check a change to a regular expression

[한국어](ko/regex-analysis.md) · [Pattern syntax and matching](regex.md)

You plan to replace a ticket validator. Which tickets would stop working?
Put the current pattern on the left and the proposed one on the right.

```sh
jihoop regex compare --full '#[0-9]{2,4}' '#[0-9]{3,5}'
```

```text
Not equivalent
Left pattern only   "#00"
Right pattern only  "#00000"
```

The first example would stop working. The second would become valid.
Each example has the fewest Unicode scalars in its direction. Ties go
to the lexicographically first scalar sequence. This command exits with
status 1 because the accepted inputs changed.

All four analysis commands use **full matches**. You can omit `--full`.
For example, `a|ab` and `ab|a` accept the same inputs. A call to `find`
on `ab` still picks different spans. Equivalence says nothing about
alternative priority, group names, capture contents or replacement text.

## Generate examples

```sh
jihoop regex example 'aa|😀'
jihoop regex example --json 'a*'
jihoop regex compare --json 'a*' 'a+'
```

The first command prints `"😀"` because one scalar is shorter than two.
The other two commands print the following lines.

```text
{"example":""}
{"equivalent":false,"left_only":"","right_only":null}
```

A JSON string contains an actual example. The empty string is a valid
word. A JSON `null` means no such word exists. For instance, the pattern
`a^` cannot match any input.
The text output also quotes witnesses as JSON, including embedded NULs.

Use `--` before the patterns if the first one starts with two hyphens,
as in `jihoop regex example -- '--help'`. Put `--ko` or `--en` after
the subcommand to choose the language of the messages.

## Check a relation in a program

```jihoop run
import std.arena { arena, release }
import std.regex
import std.result { Ok }

let mem = arena()
defer release(mem)
if let Ok(before) = regex.compile(mem, `#\d{2,4}`) {
    if let Ok(after) = regex.compile(mem, `#\d{3,5}`) {
        match regex.subset(mem, before, after) {
            regex.Holds => println("All existing tickets still work")
            regex.Refuted(ticket) => println("Rejected ticket", ticket)
            regex.Unknown(reason) => println("Inconclusive", reason)
        }
        let shared = regex.intersect(before, after)
        let removed = regex.difference(before, after)
        println(regex.accepts(shared, "#107"), regex.accepts(removed, "#42"))
        println(regex.shortest_example(mem, shared))
    }
}
```

Expect `Rejected ticket #00`, `true true` and `Ok(Some(#000))`.

| Call | What `Holds` means | What `Refuted(text)` gives |
| --- | --- | --- |
| `equivalent(mem, a, b)` | Exactly the same accepted inputs | A word accepted by just one |
| `subset(mem, a, b)` | Every input accepted by `a` is accepted by `b` | A word accepted only by `a` |
| `disjoint(mem, a, b)` | No common inputs | A word accepted by both |

All three return a `Decision`. Handle `Unknown(reason)` separately when
the analysis is unsupported or exceeds its budget. When only the witness
matters, `counterexample(mem, a, b)` gives the shortest word distinguishing
the two languages. `shortest_example(mem, x)` takes either a compiled
`*Regex` or a `Language` from `intersect` or `difference`. Both witness
functions return `Result(Option(str), str)`. The possible results are
`Ok(Some(text))`, `Ok(None)` and `Err(reason)`.

The two product constructors borrow their matchers. Keep both matchers
alive while using the product. `accepts` runs the ordinary full-match
engine on them, so membership still works when analysis is unavailable.
Returned words and certificates live in `mem`. Temporary search storage
is released before the call returns.

## Produce and replay a certificate

To check that every nonempty sequence of ASCII digits is also a word, run

```sh
jihoop regex prove --subset '\d+' '\w+' |
  jihoop regex verify --subset '\d+' '\w+' -
```

The last command prints `Verified`. Use a JSON file path in place of
`-` to replay a saved proof. The verifier accepts up to 1 MiB and
checks both pattern spellings and the requested relation before replay.
Use `--equivalent` (the default), `--subset` or `--disjoint` on both
commands. When the claim fails, `prove` writes a shortest counterexample
to standard error and leaves standard output empty.

In a program, call `prove(mem, relation, a, b)` with `regex.Equivalent`,
`regex.Subset` or `regex.Disjoint`. Success returns `Ok(edges)`. Failure
returns `Err(Refuted(text))` or `Err(Unknown(reason))`.
`verify(relation, a, b, edges)` returns `Ok(true)` for a valid certificate,
`Ok(false)` for a rejected tree and `Err(reason)` for an inconclusive check.

| Exit status | Meaning |
| --- | --- |
| 0 | An example was found, the languages agree, or a proof succeeded |
| 1 | Empty language, changed inputs, counterexample or rejected certificate |
| 2 | Invalid command or pattern, I/O error or inconclusive analysis |

## What replay checks

A state records both sets of pending instructions and the preceding
context needed for anchors and ASCII word boundaries. Each Unicode
interval has constant test results. The search explores these symbols
in breadth-first order. A pair with no possible future counterexample
can share a single dead state.

In version 1 of the JSON format, `tree[i]` is `[parent, scalar]` for
state `i + 1`. State zero is the initial pair. The checker reconstructs
the states, rejects invalid edges or duplicate states, checks acceptance
at the end of every prefix and requires every transition to stay within
the set. These checks establish the requested relation for all inputs
under the analyzed semantics. Replay uses the standard library's regex
compiler, partition and transition code. Its certificate belongs to this
checker and does not add a theorem to Jihoop's proof kernel.

Analysis supports scalar patterns, groups, flags, anchors, ASCII boundaries
and Unicode properties. Atoms requiring additional context, including
`\X`, return an inconclusive result. The limits per search are 16,384
states, 1,048,576 transitions, 2,097,152 stored instruction references,
16,777,216 weighted instruction visits, 262,144 interval cuts and
1,048,576 range visits during alphabet construction. Replay separately
budgets reconstruction and closure. The [tests](../tests/regex_automata.jhp)
check witnesses against full matches and exercise these distinctions.
