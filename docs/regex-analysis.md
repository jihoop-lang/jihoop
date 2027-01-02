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

`example`, `compare`, `prove` and `verify` use **full matches**. You can omit `--full`.
For example, `a|ab` and `ab|a` accept the same inputs. A call to `find`
on `ab` still picks different spans. Equivalence says nothing about
alternative priority, group names, capture contents or replacement text.

## Check a pattern and its replacement

```sh
jihoop regex lint --replace '$id' '(?<id>a|a)(b){0}c{1}'
jihoop regex lint --json --replace '$1' '(a)(b)'
jihoop regex lint '\Ba'
```

The first command reports a duplicate `a`, a group inside a zero
repeat, and a redundant `{1}`. The second reports the second capture
as unused. Omitting `--replace` disables that warning. Names, numbers,
escaped dollars and malformed references follow `replace_expand`.

`lint` looks for **a match anywhere**. Its shortest input can include
context. For example, `\Ba` matches the `a` in `0a` even though no whole
input matches. `a^` cannot match anywhere. If the pattern matches empty input,
the shortest example is already known. Otherwise an analysis limit or
an unsupported atom such as `\X` produces an inconclusive report.
That report can still include structural warnings. Exit status is 0 for no warnings,
1 for warnings and 2 for a syntax error or an inconclusive analysis.
Use `--` before a pattern that starts with two dashes.

The library calls `lint(mem, pattern)` and `lint_replace(mem, pattern,
template)` return `Result(LintReport, LintError)`. An error's `template`
flag identifies the source of its byte offset. A report owns the
required literal prefix found by the optimizer, instruction and group
counts, `matches_empty`, `example`, `inconclusive` and `warnings`.
Offsets form half-open UTF-8 byte ranges. Duplicate detection compares
identical source alternatives at the same nesting level and in the same
flag mode. It does not attempt to rewrite equivalent expressions.

| Warning code | Meaning |
| --- | --- |
| `duplicate-alternative` | The same branch appears earlier at `related` |
| `unreachable-capture` | A zero repeat excludes `group` |
| `unused-capture` | The replacement never references `group` |
| `unit-repeat` | The quantifier repeats its operand exactly once |
| `empty-language` | No possible input can contain a match |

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

## Export a complete transition table

Use `full_machine(mem, source)` with a prepared `*Program` or a compiled
`*Regex`. It returns `Result(Machine, str)`. The table owns its data in
`mem` and can outlive the program. This example prints `true false`.

```jihoop run
import std.arena { arena, release }
import std.regex
import std.result { Ok }
import std.utf8 { decode_at }

fn run(m: regex.Machine, text: str) -> bool {
    var state = 0
    var pos = 0
    while pos < text.len {
        let ch = decode_at(text, pos)
        var col = 0
        for cut in m.cuts {
            if cut.start > ch.code { break }
            col = cut.column
        }
        let i = state * m.width + col
        let next = m.next
        if i < 0 || i >= next.len { return false }
        state = next[i]
        pos += ch.width
    }
    let bits = m.accepting
    0 <= state < bits.len && bits[state]
}

let mem = arena()
defer release(mem)
if let Ok(code) = regex.prepare(mem, `(?i:k)\d+`) {
    if let Ok(m) = regex.full_machine(mem, code) {
        println(run(m, "K42"), run(m, "xK42"))
    }
}
```

Start in state zero. Each cut starts a half-open interval ending at the
next cut or 0x110000. The first start is zero. Inputs are Unicode scalars,
excluding the surrogate range. `decode_at` yields one U+FFFD for each
malformed input byte. The example looks up the last cut at or below the
scalar. Use binary search for large interval lists.

`next` is a row-major table with `accepting.len` states and `width` columns.
Intervals share a column when every state takes the same transition.
Adjacent intervals with equal columns merge. States retain the context
needed for anchors and word boundaries. Only test the acceptance bit once
the input ends. The search budgets above also apply to table construction,
including 16,384 states and 1,048,576 transitions before column compression.

## Check a cubical proof with jproof

For a small pair of expressions, `prove --cubical` generates a standalone
Jihoop file. Use `--subset`, `--disjoint` or the default `--equivalent`.
With `jihoop` and `jproof` on your path, run

```sh
jihoop regex prove --cubical --subset '\d+' '\w+' > digits.jhp
jihoop check --cubical-proof digits.jcube digits.jhp
jihoop regex prove --cubical --subset '\d+' '\w+' > expected.jhp
jihoop check --cubical-goals expected.jgoals expected.jhp
jproof digits.jcube expected.jgoals
```

Expect `matched expected cubical goals`. To check a proof from someone
else, generate the expected goals yourself from the patterns and relation
you intend to check. The goals include the scalar classifier and both
transition tables. Changing `a*` to `b*` can preserve the shape of a
graph while changing its input classes.

The generated `preserves` theorem uses induction over words of arbitrary
length. Each empty-word branch checks the two acceptance bits. Every
symbol branch must apply the induction hypothesis at the pair reached
by both machines. The second theorem starts the machines at state zero
on the classes of the input scalars. [Cubical replay](kernel.md) checks
the theorem about these models. The translation from regex text to the
models, including the Unicode tables, still relies on the compiler and
standard library.

This export supports up to 64 states per machine, 64 reachable pairs,
64 distinct joint symbols, 4,096 scalar intervals and 256 KiB of source.
Exceeding a limit exits with status 2. The JSON certificate path has its
own budgets and remains available for larger graphs.
