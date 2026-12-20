# Jihoop Script

Jihoop Script is a dynamically typed language for automation and data
processing. A `.jhps` file runs from the first line. It can call public
functions from `.jhp` files. The compiler and runtime are written in
Jihoop. Build this checkout with `./dev` to get the commands below.

In the web manual, edit a `jhps` example and press Ctrl+Enter or Cmd+Enter.
Each example runs in a fresh workspace with the arguments `red blue red`
and the original `scores.jhps` and `math.jhp` modules. Use the
[playground](https://jihoop-lang.github.io/jihoop/?example=script/top.jhps#playground)
to change the arguments or paste standard input.

## Run a script

Save this [pipeline](../examples/script/pipeline.jhps) as `demo.jhps`.
The two even numbers are 2 and 4. Their squares add up to 20.

```jhps
let result = [1, 2, 3, 4, 5]
    |> filter(x => x % 2 == 0)
    |> map(x => x * x)
    |> sum()

println(result)  // 20
```

```sh
out/jihoop check demo.jhps
out/jihoop run demo.jhps
out/jihoop repl
```

Try the same program in the [playground](https://jihoop-lang.github.io/jihoop/?example=script/pipeline.jhps#playground).
The Linux REPL remembers bindings between entries. Enter `let n = 6`
and then `n * 7` to see `42`. A block can span several lines.
Use `:quit` or Ctrl+D to leave. Try importing a Script module and calling
a function in the same session.

```text
>>> import "@std/statistics.jhps" { mean }
>>> mean([1, 2, 3, 4])
2.5
```

The REPL resolves relative paths from the working directory and keeps
each loaded module for the session. Restart it to reload changed files.
Use `run` or `build` for modules that import native `.jhp` functions.

For a quick calculation, pass code with `-c`. Use `-` to read the whole
program from standard input. You can also omit `run` for a `.jhps` file.
These three commands print `45`, `42` and two word counts.

```sh
out/jihoop -c 'println(sum(range(10)))'
printf 'println(6 * 7)\n' | out/jihoop -
out/jihoop examples/script/count.jhps red blue red
```

Direct invocation passes subsequent arguments to `args`, including flags.
An optional initial `--` separates the program from its arguments. With an
explicit `run`, use `--` before arguments. For executable files on Linux
with `jihoop` on PATH, use `#!/usr/bin/env jihoop` as the first line.

`check`, `run` and `build` accept both `-c CODE` and `-`. Imports resolve
relative to the working directory in these modes. `-c` leaves standard input
available to the script. Diagnostics use `<command>` or `<stdin>`.

## Bindings and control flow

Use `let` for a fixed binding and `var` for one you can reassign.
Lists, dictionaries and sets are shared, so a `let` binding still allows edits
to their contents. The [word counter](../examples/script/count.jhps)
keeps the order in which words first appear.

```jhps
let counts = {}
for word in args {
    counts[word] = counts.get(word, 0) + 1
}
for word in counts {
    println("{word} {counts[word]}")
}
```

`out/jihoop run examples/script/count.jhps -- red blue red` prints
`red 2` and `blue 1` on separate lines. `args` contains the strings after
`--`. In a standalone program it contains the arguments after the program
name.

Script names can use letters from many writing systems. Here a function
calculates the total price of a basket. Change the quantities to try it.

```jhps
fn 금액(단가, 수량 = 1) { 단가 * 수량 }
let 장바구니 = [[1200, 3], [800, 2]]
let 합계 = sum(금액(가격, 개수) for 가격, 개수 in 장바구니)
println("합계 {합계:,}원")
```

A name starts with `_` or a Unicode 18 `XID_Start` character and continues
with `XID_Continue` characters, including digits. Default-ignorable code
points are excluded. Names are case-sensitive and keep their exact Unicode
spelling without normalization. Native `.jhp` identifiers still use ASCII.

Unpack an iterable with `let name, price = row` or
`for i, word in enumerate(args) { println(i, word) }`. Brackets allow
nesting, as in `var [label, [x, y], _] = point`. Inside a pattern `_`
discards a value. A dictionary yields its keys.

Each level requires an exact match unless it includes one rest binding.
In `let first, ...middle, last = range(5)`, `middle` is a fresh list
`[1, 2, 3]`. It can also be empty. Use `..._` to skip values without
building that list. The same syntax works in loops and comprehensions.
For generators and lines, `let first, ..._, last = source` reads to the end
but keeps only the two requested items. Without a rest binding, an extra
item raises an error as soon as it is read.

With multiple names you can also write `var a, b = 0, 1` and
`a, b = b, a + b`. Reassignment accepts existing `var` names, `_` and
one rest binding. The right side runs left to right. Unpacking and all
type checks finish before the first store, so `a, b = b, a` swaps the values.

- End a statement with a newline, a semicolon or a closing brace. Use
  `//` or nested `/* … */` comments.
- `if` and `while` require booleans. An `if` expression evaluates just
  the selected branch. A missing branch gives `null`. Use `break` or
  `continue` in a `while` or `for` loop.
- `range(stop)` starts at zero. `range(start, stop, step)` excludes the
  stop value. The step defaults to one and can be negative. A range
  uses constant space. The endpoints, step and number of elements must each
  fit in a signed 64-bit integer. The distance between the endpoints can be larger.
- Operators follow the [Jihoop precedence rules](language.md#scalars-and-operators).
  `&&` and `||` short-circuit. `==` compares lists and dictionaries by contents.
- Assign with `=` or update a variable or indexed element with `+=`, `-=`,
  `*=`, `/=`, `%=`, `**=`, `&=`, `|=`, `^=`, `<<=` or `>>=`. In
  `xs[index()] **= 2`, `index()` runs once. A compound assignment stores
  the result of the corresponding binary operator. For example, `d |= extra`
  binds `d` to a new dictionary and leaves other references to the old one intact.

## Functions and pipelines

A function returns its final expression or the value passed to `return`.
A trailing semicolon discards the final value. Declare names before use.
A named function can call itself. Each block has its own scope.

```jhps
fn counter(start: int) -> fn {
    var total = start
    fn add(n: int) -> int {
        total += n
        total
    }
    add
}

let next = counter(10)
println(next(2), next(3))  // 12 15
```

`next` retains the same `total` across calls. You can also write
`x => x * x`, `(x, y) => x + y` or `fn(x) { x * x }`. Both
`items |> map(f)` and `items.map(f)` call `map(items, f)`. A pipeline
may start on the next line. The input is evaluated once.

Trailing parameters can have defaults. In
`fn copy(x, n: int = 2) { [x] * n }`, `copy(7)` returns `[7, 7]`.
An omitted argument evaluates its default at call time and can use earlier
parameters. A default `[]` creates a fresh list each time. Passing `null`
explicitly supplies a value.

A final `...rest` parameter collects extra positional arguments in a fresh
list. For example, `fn total(...xs) { sum(xs) }` accepts any number of
values. Use `...` in a call or list to expand an iterable. Thus
`total(1, ...[2, 3])` returns `6` and `[0, ...range(1, 4)]` gives
`[0, 1, 2, 3]`. Each spread reads its items before the next expression
runs. Write spreads before named arguments. Calls with spreads check
their final argument list at runtime.

Write positional arguments first, then use `name=value` in any order.
For example, `sorted([2, 1, 4], reverse=true)` keeps the default key and
returns `[4, 2, 1]`. Arguments are evaluated left to right before defaults
are evaluated in declaration order. An unknown name, duplicate value
or missing required argument is an error. The compiler checks direct
calls. Calls through variables are checked at runtime. Native `.jhp`
functions and variadic builtins such as `println` are positional only.

Optional annotations check values at runtime on initialization,
reassignment, function entry and return. Types are `any`, `null`,
`bool`, `int` (also `i64`), `float`, `str` (also `string`), `bytes`, `list`, `dict`, `set`,
`range`, `lines`, `generator` and `fn`. Use `type(value)` for a value's type name.

Integers are signed 64-bit values. Addition, subtraction and multiplication
wrap. Division truncates toward zero. Division by zero and the smallest
integer divided by `-1` report errors. There are no arbitrary-precision integers.

`int(text, base=10)` reads ASCII digits from strings or bytes. Bases 2 through
36 use `0–9` and `a–z` in either case. For example, `int("AC00", 16)` is
`44032`. Base 0 recognizes `0b`, `0o` and `0x` prefixes and rejects nonzero
decimal values with leading zeros. Matching prefixes also work with an explicit
base. Surrounding ASCII whitespace, a sign and underscores between digits or
after a prefix are allowed.

Use `base ** exponent` or `pow(base, exponent)` with an integer exponent.
Powers group from the right, so `2 ** 3 ** 2` gives `512` and `-2 ** 2` gives
`-4`. A nonnegative power of an integer wraps like multiplication. A float
base or negative exponent gives a float. `0 ** 0` gives `1`, and raising
zero to a negative power reports division by zero.

Use a decimal point or exponent for a finite binary64 `float`, such as
`2.5`, `.5` or `6.02e23`. Arithmetic with a float converts an integer operand
to float. Thus `5 / 2` gives `2`, and `5.0 / 2` gives `2.5`. The remainder
has the sign of the dividend. `float("1.25e2")` gives `125.0` and `int(-3.9)`
gives `-3`. Comparisons keep the full precision of integer operands.

Each result rounds to the nearest binary64 value, breaking ties toward
an even significand. For example, `0.1 + 0.2` prints
`0.30000000000000004`. Overflow and division by zero raise errors.
The [arithmetic](../lib/std/script/float.jhp) and
[decimal conversion](../lib/std/script/decimal.jhp) use the same
integer operations on all three targets.

## Strings and collections

Double quotes interpolate expressions. Use `{{` and `}}` for literal
braces. Single quotes allow escapes without interpolation. Backticks
preserve all characters, including newlines.

Write `"{value:spec}"` or pass a computed spec to `format(value, spec)`.
For example, `"{0.025:+8.1%}"` gives `"   +2.5%"` and `format(42, "#06x")`
gives `"0x002a"`.

| Part, in order | Options |
| --- | --- |
| Fill and alignment | An optional fill character followed by `<`, `>`, `^` or `=` for left, right, center or padding after the sign and base prefix |
| Sign and prefix | `+`, `-` or space for the sign, then `#` for a base prefix or a decimal point at zero precision |
| Width | Optional zero padding and a minimum field width up to 1,000,000. `"{7:04d}"` gives `"0007"`. |
| Grouping | `,` or `_` every three decimal digits. Use `_` for groups of four in other bases. |
| Precision | A dot and 0 to 350 digits of precision. For `s`, limit text length. For `f`, `e`, `E` and `%`, set the digits after the decimal point (default 6). |
| Type | `s` for text, `d`, `x`, `X`, `o`, `b` for integers, `f` for fixed-point, `e` or `E` for scientific notation, `%` for a percentage |

Width and text precision count Unicode scalars. Numeric precision rounds
the stored value to nearest, with ties to even. Without a type or precision,
the usual representation is used.

```jhps
let names = ["지후", "Alice", "Bob"]
let user = {"name": names[0], "last": names[-1]}
println("Hello, {user.name}! {len(user.name)}")  // Hello, 지후! 2
println(names |> map(s => s[0]) |> join(" / "))  // 지 / A / B
```

UTF-8 strings count and index Unicode scalar values. Indices begin at
zero. A negative index counts back from the end. Missing keys and
out-of-range indices are errors. Dictionary keys can be strings, bytes, numbers,
booleans or `null`. Equal numbers such as `1` and `1.0` refer to the same
entry. `user.name` reads `user["name"]`.

Use `item in xs` to test list or range membership, a dictionary key
or a substring. Repeat strings and lists with `"ab" * 3` or `[0] * 5`.
Lists share their nested elements when repeated or sliced.

`xs[start:stop:step]` slices a list, string or range. The stop is
exclusive. Bounds are clipped to the sequence, and omitted bounds extend
to either end in the direction of the step. The default step is 1 and
zero is an error. `xs[:3]` takes up to three elements, `xs[1::2]` takes
alternate elements starting at index 1, and `"지후"[::-1]` gives `"후지"`.
Slicing a range produces another constant-space range.

| Operation | Functions |
| --- | --- |
| Inspect or convert | `len(x)`, `type(x)`, `str(x)`, `int(x)`, `get(x, key, fallback)` with default `null`, `contains(x, item)` |
| Edit a list | `push(list, item)` appends. `pop(list)` removes and returns the last item, `pop(list, i)` the item at position `i`. |
| Edit a dictionary | `pop(d, key)` removes the entry and returns its value. A third argument gives a fallback for missing keys. `left \| right` merges into a new dictionary with the right side winning on duplicate keys. |
| Clear | `clear(xs)` empties a list, set or dictionary in place. |
| Inspect a dictionary | `keys(d)`, `values(d)` and `items(d)` in insertion order. Items are `[key, value]` pairs. |
| Build | `list(xs)`, `dict(pairs)` or `dict(d)`. Omit the argument for an empty collection. |
| Transform | `map(xs, f)`, `filter(xs, f)`, `enumerate(xs, start = 0)` and `zip(xs, ys, …)` return lists. Zip stops at the shortest input. |
| Combine | `sum(xs, start = 0)`, `reduce(xs, initial, f)`, `any(xs, test)`, `all(xs, test)`. Omit the test for a sequence of booleans. |
| Order | `sorted(xs, key, reverse)`, `min(xs, key)`, `max(xs, key)`. Omit the key to compare the values themselves. |
| Search | `find(xs, item, start = 0)` gives the first index at or after `start`, or −1. Negative starts count from the end. `count(xs, item)` counts matches in lists or non-overlapping matches in strings. |
| Work with text | `trim(s)`, `split(s, separator)`, `join(parts, separator)`, `replace(s, old, new)`, `starts_with(s, prefix)`, `ends_with(s, suffix)` |
| Characters | `ord(ch)` and `chr(code)` convert between a character and a Unicode scalar. `lower(s)`, `upper(s)` and `casefold(s)` use Unicode 18. |
| Numbers | `abs(x)`, `sqrt(x)`, `floor(x)`, `ceil(x)`. The square root returns a float. Floor and ceiling return integers. |
| Rounding | `round(x)` returns the nearest integer, with ties to even. `round(x, digits)` keeps the input type. `round(145, -1)` gives `140`, and `round(2.675, 2)` gives `2.67`. |
| Division | `floor_div(-7, 3)` rounds down to −3. |

Case conversion uses the default Unicode rules without locale overrides.
`"ΟΣ".lower()` produces `"ος"` with a final sigma. For caseless matching,
compare folded strings. Both `"Straße".casefold()` and `"STRASSE".casefold()`
give `"strasse"`. These operations do not normalize accents.

`split(text)` splits on runs of Unicode whitespace. Giving an explicit
separator keeps empty fields. The [word ranking example](../examples/script/top.jhps)
folds standard input and uses `sorted(pairs, key=p => p[1], reverse=true)` to rank
the pairs by descending frequency. Sorting creates a new list, computes
each key once and preserves the order of ties. The default is ascending.

```sh
printf 'Blue 봄 BLUE\n봄 봄 여름\n' | out/jihoop run examples/script/top.jhps -- 2
```

## Generators

A function with `yield` produces a one-pass generator. Calling it checks
its arguments and evaluates defaults. The first request for an item starts
the body. Each `yield` pauses the function until the next request.

```jhps
fn countdown(n: int) -> generator {
    var i = n
    while i > 0 {
        yield i
        i -= 1
    }
    yield null
}

let stream = countdown(3)
println(next(stream), next(stream))  // 3 2
println(list(stream))                // [1, null]
println(next(stream, "done"))        // done
```

- `iter(xs)` makes a generator over an iterable, or returns the same generator
  if given one. `next(g)` raises an error on exhaustion. `next(g, fallback)`
  returns the fallback then. A yielded `null` is an ordinary item.
- Use `for`, comprehensions or functions such as `sum` and `any` to consume
  a generator. A `break` in the caller leaves it ready to resume. Use
  `list(g)` to collect all remaining items. Avoid this for infinite streams.
- A bare `return`, the end of the body or an uncaught error finishes the
  generator. Only `yield` sends items to the caller. Use `close(g)` to stop
  early and close files opened by suspended `for line in lines(path)` loops.
  Closing an already finished generator is safe. A generator cannot call
  `next` or `close` on itself while running.
- `yield from xs` passes along every item from `xs` before continuing.
  For example, `fn both(a, b) { yield from a; yield from b }` joins two
  streams. Closing `both(a, b)` during the first stream also closes `a` if
  it is a generator. A normal `for x in a { yield x }` leaves `a` open.

Write `(x * x for x in xs if x > 0)` to build a generator expression.
The first iterable is evaluated immediately. Filters, nested loops and
item calculations run as needed. A sole argument can omit the extra
parentheses, as in `sum(x * x for x in range(1000))`. Keep them for
`sum((x * x for x in xs), start=10)`.

## Processing streams

The [itertools module](../lib/std/itertools.jhps) returns generators. In
this example the counter can continue indefinitely. Only the first five
even readings are needed to produce the three batches.

```jhps
import "@std/itertools.jhps" as it
let readings = it.count(1) |> it.filter(x => x % 2 == 0) |> it.islice(5)
for batch in it.batched(readings, 2) { println(batch, sum(batch)) }
```

- `it.count(start=0, step=1)` adds the step after each value using ordinary
  Script arithmetic. `it.repeat(value, times)` repeats the same value. Omit
  `times` to repeat forever. `it.chain(a, b, …)` reads each input in turn.
- `it.islice(xs, stop)` reads at most `stop` items. Use
  `it.islice(xs, start, stop, step=1)` to skip a prefix and read items at
  intervals of `step`. Bounds are nonnegative, the stop is exclusive, and `null`
  as the stop means no upper bound. The step must be positive.
- `it.map(xs, transform)`, `it.filter(xs, keep)`, `it.enumerate(xs, start=0)`
  and `it.zip(a, b, …)` are lazy versions of the list-producing functions.
  Zip reads inputs from left to right and stops at the shortest.
- `it.takewhile(xs, test)` yields the matching prefix and consumes the first
  nonmatch. `it.dropwhile(xs, test)` skips that prefix and yields the rest.
- `it.pairwise(xs)` yields adjacent pairs. `it.batched(xs, n)` yields lists of
  up to `n` items. Set `strict=true` to reject a short final batch.
- `it.accumulate(xs)` yields running totals. Supply `combine` to change the
  operation or `initial` to yield a starting value before reading any items.

## Sets

`{3, 1, 3}` and `set([1, 3])` contain the same elements. `set()` creates
an empty set, while `{}` creates an empty dictionary. A set accepts the
same elements as dictionary keys. Iteration follows first insertion order.
Equality ignores order. `{x % 3 for x in range(10)}` gives `{0, 1, 2}`.

Use `x in a` to test membership, `a | b` for union, `a & b` for intersection,
`a - b` for difference and `a ^ b` for symmetric difference. `a <= b`
tests for a subset and `a < b` for a proper subset. `a.add(x)` inserts
an element. `a.discard(x)` removes it if present. `a.pop()` removes and
returns the last inserted element. Use `list(a)` before indexing or
encoding as JSON.

## Binary data

A `bytes` value is an immutable sequence of integers from 0 through 255.
Use `b"\x00\xff"` or `b'abc'` for literals. Both accept byte escapes and
treat braces literally. `bytes(text)` encodes UTF-8 and `decode(data)`
checks UTF-8. `bytes()` is empty, `bytes(n)` gives n zero bytes and
`bytes([65, 66])` gives `b"AB"`.

```jhps
let header = b"JH\0" + to_bytes(513, 2, "little")
println(to_hex(header))                          // 4a48000102
println(int_from_bytes(header[3:], "little"))   // 513
println(bytes("지후").decode())                   // 지후
```

`from_hex("00 FF")` reads hexadecimal pairs with optional whitespace
between pairs. `to_bytes(n, width, order, signed)` writes one through
eight bytes. `int_from_bytes(data, order, signed)` reads up to eight
bytes. Both default to `"big"` byte order and `signed = false`.
Use `"little"` for least significant byte first and `true` for two's
complement. Values must fit the chosen width and the Script integer range.

Indexing, iteration, slicing, concatenation and repetition work on bytes.
`in`, `find` and `count` accept a byte number or another byte sequence.
`split`, `join`, `replace`, `starts_with` and `ends_with` accept bytes
with byte separators, prefixes or suffixes. Use `to_hex` or `decode`
before encoding bytes as JSON.

## List and dictionary comprehensions

The [averages example](../examples/script/averages.jhps) skips missing
readings. A city without any readings keeps a `null` average.

```jhps
let samples = {"서울": [18.5, null, 21], "부산": [20, 23.5], "제주": []}

fn average(values) {
    let valid = [x for x in values if x != null]
    if len(valid) == 0 { return null }
    sum(valid, 0.0) / len(valid)
}

let means = {city: average(xs) for city, xs in samples.items()}
println(json_stringify(means))
```

This prints `{"서울":19.75,"부산":21.75,"제주":null}`. A comprehension runs
the `for` and `if` clauses left to right. Only matching rows evaluate
the result expression. Each iteration has its own bindings.
`[x for row in rows for x in row]` flattens one level of lists.
Try [city averages in the playground](https://jihoop-lang.github.io/jihoop/?example=script/averages.jhps#playground).

## Recover from an error

`try { int(text) } catch err { 0 }` returns the converted integer or a
fallback. The catch block also handles errors from called functions.
Use `throw "missing field"` to signal your own error. The dictionary
`err` gives the `message`, `file`, `line` and byte `column`. Its `trace`
lists up to eight call sites, most recent first.

Changes made before the error remain visible. A syntax error stops
compilation, and `exit` ends the program even inside `try`. The
[JSON Lines example](../examples/script/jsonl.jhps) reads one record at a time
from a file or standard input. It sends diagnostics to standard error with
`eprintln` and writes one result to standard output.

```sh
printf '%s\n' '{"quantity":12}' 'bad' '{"quantity":30}' | out/jihoop run examples/script/jsonl.jhps
```

## Files, JSON and processes

Use `print` or `println` with any number of space-separated values.
`eprint` and `eprintln` write to standard error.
`input(prompt)` reads one line, returning `null` at EOF. The prompt is
optional. `assert(condition, message)` reports a failure with an optional
message. `exit(status)` stops with a code from 0 to 255.

```jhps
let orders = json_parse(`[{"price": 12}, {"price": 30}]`)
let total = orders |> map(order => order.price) |> sum()
println(json_stringify({"total": total}))  // {"total":42}
```

- `read_text(path)` and `write_text(path, text)` use UTF-8 and paths
  relative to the working directory. A write replaces a regular file
  only after the new contents have been written successfully.
- `write_text` also accepts a generator of strings. `write_bytes` accepts
  a generator of byte strings. Each chunk is written as given, with no
  added separators. If the generator raises an error or yields the wrong
  type, the original file stays in place. An empty generator writes an
  empty file.
- `for line in lines(path) { println(line) }` reads one UTF-8 line at a time.
  Each loop opens its own file and closes it on completion, `break`, `return`
  or error. `lines()` reads standard input from its current position. Use
  `lines(path, keepends=true)` or `lines(null, keepends=true)` to preserve line
  endings. By default LF and CRLF are stripped.
- A `lines` source works in loops, comprehensions, unpacking, spreads and
  functions such as `any`, `min` and `reduce`. Use `list(lines(path))` when
  you need all the lines for indexing, `len` or `zip`.
- `read_bytes(path)` and `write_bytes(path, data)` preserve all bytes.
  `read_stdin()` reads the remaining input as bytes, and `write_stdout(data)`
  writes bytes directly. `print(data)` prints the escaped literal.
- `exists(path)`, `is_file(path)`, `is_dir(path)` and `is_link(path)`
  inspect a path. Only `is_link` checks the link itself. `file_size(path)`
  counts bytes in a regular file. On Linux, `cwd()` returns the current
  directory, `mkdir(path)` creates one directory and `listdir(path)` lists
  entry names, including hidden files. Omit the path for the current
  directory. Use `sorted(listdir(path))` for reproducible ordering.
- On Linux, `tempdir(parent)` creates a private directory and returns its
  path. The parent defaults to the working directory. Remove files and
  symlinks with `unlink(path)`, then remove an empty directory with
  `rmdir(path)`. Cleanup is explicit.
- JSON supports strings, numbers, booleans, `null`, lists and objects
  with string keys. Integers must fit in `i64`. A fraction or exponent
  produces a `float`. Serialization preserves the value on reading it back.
- Linux clocks return integers in nanoseconds. Use `time_ns()` for time
  since the Unix epoch and `monotonic_ns()` to measure elapsed time.
  `sleep_ms(ms)` pauses for 0 through 2,147,483,647 milliseconds.
- On Linux, `env(name, fallback)` reads an environment variable. The
  fallback defaults to `null`. `env()` returns a copy of all variables as
  a dictionary. Edit it to pass a modified environment to a child.
  `run(["program", "arg"])` passes an
  argument list directly to the child process and returns a dictionary
  with `status`, `stdout` and `stderr`. By default it decodes both streams
  as UTF-8. Pass `{"binary": true}` as the second argument to receive bytes.
  In the same options dictionary, `input` supplies text or bytes on standard input,
  `cwd` selects the child's working directory and `env` replaces its entire
  environment, including `PATH`. Omitted options inherit the parent's settings.
  For example, `run(["cat"], {"input": "hello"}).stdout` returns `"hello"`.
  Add `"timeout_ms": 5000` to limit a command to five seconds. The
  default is no timeout. A timeout from 1 through 2,147,483,647 ms
  applies to the direct child. When it expires, `run` terminates that
  child, waits for it to exit and raises an error that `catch` can handle.
  Processes started by the child can continue to run.
- `http_get(url)` uses `curl` on the Linux `PATH` to fetch HTTP or HTTPS
  text. Other operations do not require curl. For a JSON endpoint use
  `http_get(url) |> json_parse()`.
- WASI uses the preopened directory (`cwd()` returns `"."`), returns the
  fallback for `env(name, fallback)` and an empty dictionary for `env()`.
  Subprocesses and directory management require Linux.
  On Linux, scripts run with your permissions.
  Run trusted code.

Run `./dev test --script` for a complete example of test automation without
Python. The [Writer test](../tests/monad.jhps) generates Jihoop source, invokes
the compiler and checks both successful proofs and expected diagnostics.

## Command-line arguments

Describe the arguments once with [argparse](../lib/std/argparse.jhps).
`parse` takes a list of strings so a test can supply the arguments directly.

```jhps
import "@std/argparse.jhps" as cli
let spec = [
    cli.flag("json", "j"),
    cli.option("top", "n", convert=int, default=5, help="Max rows"),
    cli.positional("file"),
]
let opts = cli.parse(spec, ["-jn3", "orders.csv"])
println(opts.file, opts.top, opts.json)
```

This prints `orders.csv 3 true`. In the
[word counter](https://jihoop-lang.github.io/jihoop/?example=script/count.jhps#playground),
open **Arguments and standard input** and try `"a b" c "a b"`. Quotes keep
spaces within an argument. Ctrl+Enter or Cmd+Enter runs the current script.

In a program use `cli.parse_args(spec, prog="report")`
to read `args`. It prints help and exits with status 0 for `-h` or `--help`.
For invalid input it prints usage and a diagnostic to standard error and exits
with status 2. For control over errors, `cli.parse(spec, argv=args)` returns
`null` on help and throws on invalid arguments. `cli.usage` and `cli.help_text`
return strings.

- `--top 3`, `--top=3`, `-n 3` and `-n3` are equivalent. Put `--` before
  filenames starting with a dash. `--output-mode` becomes `opts.output_mode`.
- Options and positional arguments accept a `convert` function and a list of
  `choices` checked after conversion. Defaults are used as supplied. An option
  with `repeat=true` collects all values in a list. Otherwise the last one wins.
- Positional arguments are required by default. Use `required=false` for
  optional ones and `many=true` on the last one to collect remaining values.
  A flag is `false` until supplied.

## Paths and file discovery

Use `import "@std/path.jhps" as path` for [POSIX paths](../lib/std/path.jhps).
`path.join("data", "2026", "sales.csv")` gives `"data/2026/sales.csv"`.
A component beginning with `/` starts a new path. `path.normalize` handles
`.`, `..` and repeated slashes without looking up symlinks.

- `path.dirname`, `path.basename`, `path.stem` and `path.suffix` separate
  components. `path.splitext("a/b.csv")` returns `["a/b", ".csv"]`.
  `path.is_absolute` checks for a leading slash. `path.absolute` and
  `path.relative(target, start=".")` use the Linux working directory to
  resolve relative inputs.
- On Linux `path.files("src")` returns paths to regular files, including
  hidden files, in depth-first name order. Set `recursive=false` for one
  level or `file_links=true` to include symlinks to regular files.
  Links to directories below the root are skipped.
- `path.glob("**/*.jhps", root="lib")` finds regular files under `lib`.
  The pattern is relative to the root and supports `*`, `?`, `[a-z]`,
  `[!abc]` and `**` as a whole component for recursion. Hidden entries
  need a leading dot in that component or `hidden=true`. Both traversal
  functions default to the current directory.

## Descriptive statistics

`fsum(numbers, divisor = 1)` adds a list of integers and floats, then
divides by a positive integer. It accumulates the exact sum and rounds
the final quotient once to a float. For example, `fsum([1e16, 1, -1e16])`
returns `1.0`. Ordinary `sum` keeps its sequential arithmetic.

The [statistics module](../lib/std/statistics.jhps) works with numeric lists.

```jhps
import "@std/statistics.jhps" { mean, median, mode, pstdev }
let samples = [2, 4, 4, 4, 5, 5, 7, 9]
println(mean(samples), median(samples), mode(samples), pstdev(samples))  // 5.0 4.5 4 2.0
```

- `mean` and `median` require at least one value. The mean is a float,
  even for integers. The median of an odd number of values is the middle value.
- `variance` and `stdev` use a sample of at least two values and divide
  the sum of squared deviations by **n − 1**. `pvariance` and `pstdev`
  use the whole population and divide by **n**. These functions scale and
  center the data, and intermediate float operations can round.
- `frequencies` builds a count dictionary for any iterable of valid keys.
  `multimode` returns every most frequent key in order of first appearance.
  `mode` returns the first one and raises an error on empty input.

## Dates and times

The [datetime module](../lib/std/datetime.jhps) represents instants as whole
seconds since 1970-01-01 00:00 UTC. The offset is in minutes east of UTC.
Here a meeting starts on March 1 in Korea and on February 29 in UTC.

```jhps
import "@std/datetime.jhps" as dt
let start = dt.parse_iso("2024-03-01T00:20:00+09:00")
println(dt.isoformat(start))
println(dt.isoformat(start + 90 * 60, offset=540))
```

- `timestamp(year, month, day, hour=0, minute=0, second=0, offset=0)`
  builds a timestamp. `from_timestamp(seconds, offset=0)` returns a dictionary
  with those fields and `weekday`. The local year must be in 1 through 9999.
- `parse_iso(text, offset=0)` reads `YYYY-MM-DD`, optionally followed by `T`
  or a space and `HH:MM` or `HH:MM:SS`. A final `Z` or `±HH:MM` on a time
  overrides the default offset. `isoformat(seconds, offset=0)` includes
  seconds and a zone, using `Z` for UTC. The offset must be less than 24 hours
  in either direction. There are no named time zones, daylight saving
  adjustments, fractional seconds or leap seconds.
- `weekday(year, month, day)` counts from Monday (0) to Sunday (6).
  `is_leap_year(year)` and `days_in_month(year, month)` use Gregorian rules.
  `now()` reads the Linux clock. All other operations also work in the browser.

## Read and write CSV

The [CSV module](../lib/std/csv.jhps) handles quoted commas, doubled quotes,
embedded line breaks, blank records and empty fields. It keeps field values
as strings, including leading zeros. Convert numbers explicitly.

```jhps
import "@std/csv.jhps" { csv_dicts }
let rows = csv_dicts('product,quantity,price\n"노트, A5",2,3500\n연필,3,800')
let total = sum(int(r.quantity) * int(r.price) for r in rows)
println("{total:,}원")  // 9,400원
```

- `csv_parse(text, delimiter)` returns a list of rows. A blank line is
  `[]`. A row containing only `""` is `[""]`.
- `csv_rows(text, delimiter)` yields one row at a time.
  `csv_dicts(text, delimiter)` does the same for dictionaries. These generators only
  validate records as they reach them.
- `csv_each(text, visit, delimiter)` calls `visit(row)` for each row.
- `csv_records(text, delimiter)` uses the first nonempty row for dictionary
  keys. It skips blank lines and rejects missing or duplicate column names
  and rows with the wrong field count. Use `csv_each_record(text, visit, delimiter)`
  to process these dictionaries one at a time without keeping a list of them.
  A callback can run before an error in a later row.
- `csv_stringify(rows, delimiter, ending)` escapes fields and terminates
  each row with `"\r\n"` by default. It writes `null` as an empty field.
  The delimiter defaults to a comma. Use `"\t"` for tab-separated values.
  `csv_lines(rows, delimiter, ending)` yields one encoded record at a time,
  including the specified line ending. Use `write_text("output.csv", csv_lines(rows))`
  to write a large table without assembling a single string.

The readers accept text, a `lines` source or a generator of physical lines.
For large files, use `csv_dicts(lines(path, keepends=true))`. This preserves
line endings inside quoted fields, including CRLF. With `lines(path)` they
become LF. Call `close(rows)` if you stop early and no longer need the file.

The [sales report](../examples/script/sales.jhps) takes one or more files,
or `-` for standard input. With no files it uses the
[online sample](https://jihoop-lang.github.io/jihoop/?example=script/sales.jhps#playground).
`--top` limits the products shown. The total still covers all orders.
In the playground, set the arguments to `--top 1 --json -` and paste a CSV
with a `product,quantity,price` header into **Standard input**.

```sh
out/jihoop examples/script/sales.jhps --top 1 --json
out/jihoop examples/script/sales.jhps jan.csv feb.csv
printf 'product,quantity,price\nPen,2,800\n' | out/jihoop examples/script/sales.jhps -
```

## Regular expressions

The [regular expression module](../lib/std/re.jhps) matches Unicode text.
Use a backtick string to preserve backslashes.

```jhps
import "@std/re.jhps" as re
let line = "서울 12ms, 대전 24ms"
for city, ms in re.findall(`([가-힣]+)\s+(\d+)ms`, line) {
    println(city, int(ms))
}
```

- `re.search(pattern, text)` returns the first match or `null`. A match has
  `text`, `start`, `end` and `groups`. Positions count Unicode scalars,
  starting at zero and excluding the end. Unmatched groups are `null`.
  Pass `start=...` to search from a given position. `re.match` starts at
  the beginning and `re.fullmatch` requires the entire input.
- `re.finditer` returns a list of non-overlapping match records.
  `re.findall` returns strings for zero or one capturing group and lists
  for multiple groups. Missing captures become empty strings here.
- `re.split(pattern, text, maxsplit=0)` keeps captured separators.
  `re.sub(pattern, repl, text, count=0)` accepts a function from a match
  to a string or a replacement template. Write `\1` or `\g<1>` for a group,
  `\g<0>` for the whole match. Zero means no limit. `re.subn` returns
  `[new_text, replacements]`.
- Use `re.compile(pattern, flags)` to reuse a pattern. The result is a
  search function that also works as a pattern in the operations above.
  Combine flags with `|`. `re.I` ignores ASCII case, `re.M` lets `^` and
  `$` match line boundaries and `re.S` lets `.` match newlines.
  `re.escape(text)` quotes literal text for a pattern.

Patterns support character classes, ranges, alternatives, groups,
`(?:...)`, `\b`, `\A`, `\Z`, and greedy or lazy repetitions such as
`*`, `+?`, `?` and `{2,4}`. The shorthand classes `\w`, `\s`, `\d` and
their complements use ASCII rules. Lookaround and backreferences in
patterns are unsupported. Patterns allow up to 8,192 characters, 64
captures and 1,000 per repeat bound. Expansion is also limited.

[Analyze request logs](https://jihoop-lang.github.io/jihoop/?example=script/logs.jhps#playground)
in the playground, or run [the same script](../examples/script/logs.jhps)
locally with `out/jihoop examples/script/logs.jhps access.log`.

## Import a module

Save the first file as `scores.jhps` and the second beside it as `main.jhps`.

```jhps
let bonus = 2
pub fn score(n) { n + bonus }
```

```jhps
import "scores.jhps" { score as adjust }
println(adjust(40))
```

To keep names together, use `import "@std/statistics.jhps" as stats`.
Then `stats.mean([2, 4])` returns `3.0` and `let f = stats.mean` stores a
function. A module alias is a namespace resolved at compile time. It must
be followed by a member name. Use a list of names for native `.jhp` imports.

Only `pub fn` and `pub let` are visible to importers. A script module
runs once at its first import. Paths are relative to the importing file.
Cycles are errors. Use `@name/path.jhps` to load a module from a
[project dependency or installed library](packages.md). The importing
package determines the meaning of `@name`, including for native calls.
An installed library lives under `lib/name/` or `$JIHOOP_LIB/name/`.
You can set the project's `entry` to a `.jhps` file and use `jihoop run`
or `jihoop build` from the project directory.

The [native example](../examples/script/native.jhps) uses functions from
[math.jhp](../examples/script/math.jhp) as callbacks. Plain public Jihoop
functions can take `i64` and `bool` and return either type or no value.
A function without a result returns `null` to Script.

```jhps
import "math.jhp" { square, even }

let numbers = range(1, 6)
println(numbers |> filter(even) |> map(square) |> sum())
```

## Check and build

```sh
out/jihoop build examples/script/count.jhps -o out/count
out/count red blue red
out/jihoop build --target wasm32 examples/script/pipeline.jhps -o out/pipeline.wasm
node scripts/wasi.cjs out/pipeline.wasm
```

`check` validates syntax, names and known call arities without executing
the script. Dynamic errors report a file, line and byte column with
the caller locations. The `--lib`, `--incremental` and `--watch` modes
apply to `.jhp` files.

`run` compiles a script to bytecode and executes it in the built-in
[virtual machine](../lib/std/script.jhp). The runtime reclaims unreachable
objects, including cycles. `build` embeds the same bytecode and runtime
into one Linux executable or WASI module. The result runs independently
of the compiler, source files and Python. Building and calling `.jhp`
functions use the matching installed `@std` sources. A script with
`.jhp` imports runs through the native build path on Linux. For WASI,
build it first and run the resulting module.
