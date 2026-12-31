# Checked effects and proofs in Jihoop

Use `def` to define a value, prove a property or describe an action.
In [counter.jihoop](../examples/checked/counter.jihoop), the result types
tell you which is which.

```jihoop run --checked
pub def flip(b : Bool) : Bool = !b

pub def twice(b : Bool) : Path(Bool, flip(flip(b)), b) = by decide

pub def increment(x : &mut u64) : Unit ! State {
    x.* += 1
}

def main() : Unit ! {IO, State, Div} {
    var count : u64 = 40
    while count < 42 {
        increment(&mut count)
    }
    println(count)
    for arg in getArgs() { println(arg) }
}
```

`flip` computes a Boolean. `twice` proves that flipping twice returns
the starting value for both possible inputs. `increment` changes a borrowed
word. The `!` after `Unit` introduces the effects the caller must allow.

[Run the counter in your browser](https://jihoop-lang.github.io/jihoop/?example=checked/counter.jihoop#playground)

## Run the counter

From the repository root on x86-64 or AArch64 Linux, build both tools
with the bundled seed.

```sh
./bootstrap/stage1
out/jihoop check --offline examples/checked/counter.jihoop
out/jihoop run --offline examples/checked/counter.jihoop -- "two words" "" Jihoop
out/jihoop test --offline checked checked_state checked_sources checked_buffers checked_utf8 checked_jobs
```

The counter prints `42`, `two words`, a blank line and `Jihoop`. The blank
line comes from the empty argument. You can also run the file directly
with `out/jihoop examples/checked/counter.jihoop Jihoop`. A `.jihoop` file always uses checked declarations. In a systems project,
start a `.jhp` file with a line containing `checked` or pass `--checked`.
Syntax and type errors stop compilation in the selected mode.

Try `out/jihoop init --checked hello`. The new project contains the
program, a pure manifest and a proof about the greeting. Change the text
in `hello/src/main.jihoop` and run `out/jihoop -C hello test --offline` to
see which claim no longer holds. With `out/jihoop repl --checked` you can
inspect a request using `:type readLine` without reading any input.

A systems program can import a checked module to transform a byte
slice in place. See [the header example and supported operations](buffers.md#call-a-checked-function-from-systems-code).

## Read an effect annotation

An effect list is an upper bound. A caller can use a helper with fewer
effects, even across modules. Use `! IO` for a single effect or a set like
`! {IO, State}` for several. Each effect can appear once. Even `Unit ! {}`
describes an action, so you can use it as the result of a parameterless
`main`. Remove `Div` from the counter and `check` reports the `while` loop.

`JH1047` shows the effects a call needs and points to the definition's `!`.
For example, `sleepMillis(2)` in a definition with `! IO` needs `Clock`.
Use `! {IO, Clock}` if the wait is intentional, or remove the call.
The compiler offers no automatic edit because widening a Jihoox entry's
effects can request additional services. See `jihoop doc JH1047`.

| Effect | Operations it permits |
| --- | --- |
| `IO` | Console input and output, `getArgs()` and `exit(1u8)` |
| `State` | Mutable words, `Bool`, shared and exclusive borrows, byte access |
| `Div` | `while` loops whose termination the kernel does not require you to prove |
| `Alloc` | Scoped allocation with `with` and an `else` arm |
| `Files` | `readFile` and `createFile` |
| `Clock` | Clock queries, waits and timeouts |
| `Tasks` | Launching a child and capturing its output |
| `Hardware` | UEFI revision queries and firmware console output |

In an action block, `let line = readLine()` binds the result of a request.
A pure `def` can describe a request but cannot run it to obtain a string.
Use a pure initializer for `var`. Reading a mutable word takes its current
value, so `let before = count` keeps that value across later writes.

A block accepts up to 512 statements. Long runs of actions keep their
order while the compiler groups them into a shallow tree. Declarations
stay in scope through the rest of the block. Deeply nested expressions
and long chains of dependent bindings still have separate limits. Split
them into named helpers if the checker reports excessive depth.

Unsigned arithmetic wraps at the declared width. If `x` has type `u8`,
the literals in `x + (1 + 2)` and `x + (if b then 1 else 2)` also have
type `u8`. An explicit suffix fixes the width, so `x + (1u16 + 2)`
requires a cast. Signed `i64` addition, subtraction and multiplication
produce `MathInt`, so an `i64` location cannot accept the result of
`+=` or `-=`.
Use `return` only for a final result, where no statement follows it.

Pass `&mut count` directly to a named action with all its arguments.
The borrow ends when the call returns. An exclusive borrow prevents
passing the same location twice in one call. For a read-only buffer,
use `&Bytes` and pass `&buf` as in [inspect.jihoop](../examples/checked/inspect.jihoop).
For a writer, use `&mut Bytes` and pass `&mut buf`.
See [how to choose the borrow mode](buffers.md#choose-the-borrow-mode).

## Choose between actions

An `else if` chain runs the first branch whose condition is true.
This loop prints `first`, `second` and `last` on separate lines.

```jihoop run --checked
def main() : Unit ! IO {
    for n in 0..3 {
        if n == 0 { println("first") }
        else if n == 1 { println("second") }
        else { println("last") }
    }
}
```

Each branch has its own local names. You can omit the last `else` when
the result is `Unit`. If the chain supplies a value such as a byte,
provide that value on every path, including the last `else`.

## Give a list its element type

An annotation on a `let` binding or the result of an action supplies the element
type of a list literal. Here `List(u8)` gives `[]` its type and makes `42`
a byte. The program prints `42` and then `0`.

```jihoop run --checked
def first(ready : Bool) : u8 ! {} {
    let values : List(u8) = if ready then [42] else []
    valueOr(headList(values), 0u8)
}

def main() : Unit ! IO {
    let a = first(true)
    let b = first(false)
    println(a)
    println(b)
}
```

The same type applies to every branch of a `match`. Try replacing `42`
with `256`. The compiler points to the literal that does not fit in a byte.

## Spread elements into a list

Inside a list literal, `..xs` inserts all the elements of `xs` in order.
You can spread several lists, including at the beginning or end. This
program prints the numbers from `0` through `5`, one per line.

```jihoop run --checked
def join(xs : List Nat, ys : List Nat) : List Nat =
    [0, ..xs, 3, ..ys]

theorem order : join [1,2] [4,5] ≡ [0,1,2,3,4,5] by refl

def main() : Unit ! IO {
    for n in join([1,2], [4,5]) { println(n) }
}
```

All elements must share one type. In `[1, ..[2u8]]`, the spread gives
`1` the type `u8`. For an empty result such as `[..[], ..[]]`, supply a
type like `List Nat`.

A final spread supplies the tail directly, so `[..xs]` is `xs` and
`[x, ..xs]` is `x :: xs`. Earlier spreads use `appendList`. The
[tree example](../examples/checked/mirror.jihoop) uses
`[..inorder l, x, ..inorder r]` to put the root between the two subtrees.
A list pattern uses at most one `..`, as in `[first, ..middle, last]`.

## Transform a list

Write `[for x in xs => f(x)]` to apply `f` to each element in order.
Add one or more `if` conditions to keep only elements that pass every
test. This program prints `4` and `16` on separate lines.

```jihoop run --checked
def evenSquares(xs : List Nat) : List Nat =
    [for n in xs if n > 0 if n % 2 == 0 => n * n]

theorem example : evenSquares [0, 2, 3, 4] ≡ [4, 16] by refl

def main() : Unit ! IO {
    forEach(evenSquares([0, 2, 3, 4]), printlnNat)
}
```

The source must be a `List`. For an empty source, give its element
type with `nil(Nat)` or a typed binding. When reading arguments,
bind `let args = getArgs()` before using `args` as the source.
These comprehensions use the checked `mapList` and `filterList` definitions.

## Name an intermediate value

Within a comprehension, `let` gives a read-only name to a value for
the current element. Later `let`, `if` and `for` clauses and the result
can use the name. For example, `[for x in xs let y = f(x) if y > 0 => y + y]`
uses the same `y` in the filter and the result.

```jihoop run --checked
data Line = line Nat Nat

def totals(items : List Line) =
    [for item in items
        let line(count, price) = item
        let total : Nat = count * price
        if total >= 10 => total]

def main() : Unit ! IO {
    for total in totals([line(3,4), line(1,2), line(5,6)]) { println(total) }
}
```

This prints `12` and `30`. The first binding covers every `Line` because
`line` is its only constructor. The second gives `total` an explicit
type. A bare name always binds the value, even in `let none = x`.
For a pattern that can fail, use `if let` or `for let`. For example,
`if let none = x` keeps only the missing values.

These clauses use ordinary checked bindings inside the fold. They do
not run requests. For example, `let action = readLine()` names an
`IO String` value. Read the line in an action block to obtain the text.

## Keep values that match a pattern

A comprehension can match the result of a computation with `if let`.
It skips a failed match. A successful match binds names for later guards
and the result expression. Each word below is parsed once. The program
prints `14` and `28` on separate lines.

```jihoop run --checked
def main() : Unit ! IO {
    let words = ["14", "skip", "0", "28"]
    let positive = [for s in words if let some(n) = parseNat(s) if n > 0 => n]
    forEach(positive, printlnNat)
}
```

List patterns work too. `[for row in rows if let [a, b] = row => a + b]`
sums only the rows with two elements. With one `for`, a pattern guard
uses one checked `foldList`. Try the
[numbers example](../examples/checked/numbers.jihoop) to read words
from the command line and print their sum.

## Combine lists in a comprehension

Write `[for row in rows for x in row => x]` to flatten a list of lists.
It takes every element of the first row in order before moving to the
next row. Each `for` can use names from earlier patterns and guards.

Use `for let` to skip elements that fail a pattern. Here the first
number of each row sets a limit for the readings that follow it.
The empty row is skipped. The program prints `5`, `4` and `8`.

```jihoop run --checked
def above(rows : List (List Nat)) : List Nat =
    [for let [limit, ..readings] in rows
        for n in readings if n > limit => n]

theorem order : above [[3, 5, 1, 4], [], [6, 8, 6]] ≡ [5, 4, 8] by refl

def main() : Unit ! IO {
    for n in above([[3, 5, 1, 4], [], [6, 8, 6]]) { println(n) }
}
```

Each source must be a pure `List` expression. In a comprehension with
several `for` clauses, each clause uses one checked `foldList`. The
inner fold prepends its results to the outer fold's accumulated list.

## Pair elements at the same position

Separate inputs with a comma to move through them together. The
shortest list determines the number of rows. This example prints
`8`, `14` and `20`. There is no weight for the last score.

```jihoop run --checked
def points(scores : List Nat, weights : List Nat) =
    [for score in scores, weight in weights => score * weight]

theorem totals : points [8,7,10,5] [1,2,2] ≡ [8,14,20] by refl

def main() : Unit ! IO {
    for n in points([8,7,10,5], [1,2,2]) { println(n) }
}
```

A group can have more than two inputs of different types. Each source
uses the names visible before the group. To read the current elements
in another source, start a nested `for` after the group.

In `[for i, let some(n) in readings, w in weights if w > 0 => [i,n*w]]`,
the shared `Nat` index starts at zero. A failed pattern or guard skips
the whole row. The next reading still uses the weight at its original
position.

## Keep source positions in a comprehension

In `[for i, x in xs => ...]`, `i` is the zero-based position of `x` in
`xs`. Its type is `Nat`. A failed test or pattern skips the element and
leaves later positions unchanged.

Here `i` counts rows, including the empty one. Each row starts its own
`j` at zero. The program prints `0:1=14`, `2:0=28` and `2:2=42`.

```jihoop run --checked
def offsets(rows : List (List (Option Nat))) : List String =
    [for i, row in rows
        for j, let some(n) in row if n > 0 =>
            showNat(i) ++ ":" ++ showNat(j) ++ "=" ++ showNat(n)]

def main() : Unit ! IO {
    let rows = [[none, some(14)], [], [some(28), some(0), some(42)]]
    for entry in offsets(rows) { println(entry) }
}
```

Write `for i, let pattern in xs` to bind both the position and the
matching fields. To keep just the positions, use `[for i, _ in xs => i]`.
The checked fold advances the position once for every input element.

## Fold a list into one value

`fold total = 0 for x in xs => total + x` starts at zero and visits
the list from left to right. The accumulator `total` is read-only.
The expression after `=>` gives its next value. An empty list or a
filter that skips every element leaves the initial value unchanged.

This example takes parsed values below ten as decimal digits. It
prints `42`. Use one `if` and separate its tests with commas.

```jihoop run --checked
def digits(words : List String) : Nat =
    fold n = 0 for word in words
        if let some(d) = parseNat(word), d < 10 => n * 10 + d

theorem order : digits ["4", "bad", "12", "2"] ≡ 42 by refl
theorem empty : digits [] ≡ 0 by refl

def main() : Unit ! IO {
    println(digits(["4", "bad", "12", "2"]))
}
```

Use `for i, let some(x) in xs` to keep the original position of each
match. In `fold s = 0 for x in xs, y in ys => s + x * y`, the shorter
list determines how many pairs contribute. Another `for` starts a
nested loop. Its sources and any earlier `let` bindings keep the
values they had when that loop began.

The initial value and the first group of sources use the surrounding
scope. Later tests, bindings and nested sources can read the current
accumulator. Give it a type when the initial value is ambiguous, as
in `fold ys : List Nat = [] for x in xs => x :: ys`.

An unsigned word on the left can supply the width of a fold on the
right. With `offset : u8`, the expression
`offset + (fold n = 0 for b in bytes => n + b)` uses `u8` for the
initial value and every update. A shift count has its own width.
You can specify it with `fold n : u16 = 0` even when shifting a byte.

The update can also determine the width of an unsized initial value.
With `bytes : List u8`, `fold n = 0 for b in bytes => n + b` uses
`u8` and gives `1u8` for `[255u8, 2]`. In
`fold n = 0 for b in bytes if b > 0 => n + 1`, only the test reads
`b`, so the count stays a `Nat`. To sum the same bytes at a wider
width, write `fold n = 0 for b in bytes => n + (b as u16)`.
If the update leaves the width unclear, give the accumulator a type.
Every branch must agree with that type.

This pure expression uses the checked `foldList` definition. It passes
each updated value to the rest of the fold. For a request such as
`getArgs()`, bind the result in an action block before folding it.

## Run an action for each list element

In an action block, `for x in xs { ... }` visits the elements from
first to last. The source can be a list or a request returning a list.
The counter's `for arg in getArgs() { println(arg) }` reads the arguments
once. Each iteration finishes before the next one starts.

Use `for let` to skip elements that fail a pattern. This example ignores
`"skip"` and prints the running totals `14` and `42`.

```jihoop run --checked
def main() : Unit ! {IO, State} {
    let words = ["14", "skip", "28"]
    let numbers = [for s in words => parseUInt(s)]
    var total : u64 = 0
    for let some(n) in numbers {
        total += n
        println(total)
    }
}
```

The pattern binds immutable names for the conditions and body. The body returns
`Unit` and can update outer variables. List iteration needs no `Div` or
`State` of its own. Here `State` allows the update to `total` and `IO`
allows printing. The checker verifies the body even for an empty list.

To use the original position in an action, write `for i, x in xs`.
For example, `for i, arg in getArgs() { println(i); println(arg) }`
prints each argument after its zero-based `Nat` index. The request
runs once. Each nested List loop starts counting from zero.

You can put `let` after the comma to match the element. The empty
command below still occupies position 1, so the program prints
`0=build` and `2=test`.

```jihoop run --checked
def main() : Unit ! IO {
    let commands = [["build", "release"], [], ["test"]]
    for i, let [name, ..] in commands {
        println(showNat(i) ++ "=" ++ name)
    }
}
```

## Run one action per pair

Use commas between List inputs to visit elements at the same position.
Here the three weights produce a total of `42`. The last score has no
weight, so the loop stops before it.

```jihoop run --checked
def main() : Unit ! {IO, State} {
    let scores : List u64 = [8, 7, 10, 5]
    let weights : List u64 = [1, 2, 2]
    var total : u64 = 0
    for score in scores, weight in weights if weight > 0 {
        total += score * weight
    }
    println(total)
}
```

The inputs can mix lists and requests that return lists. They run once
from left to right before the first iteration, even if an earlier list
is empty. Each input sees earlier writes. All use the scope outside the
loop, and the index and element names must be fresh.

In `for i, let some(x) in xs, let some(y) in ys if x > 0, y > 0 { ... }`,
both patterns must match before the tests run. If either pattern or
test fails, the next pair keeps its original zero-based index. The
loop stops at the shortest list, even with three or more inputs.

## Skip iterations with a condition

Put `if` after the source to run the body only for matching values.
Separate the tests with commas. Here the first loop skips missing,
invalid and zero entries. It prints `0=14` and `4=28` with the original
positions. The range loop then prints `2` and `4`.

```jihoop run --checked
def main() : Unit ! IO {
    let entries = [some("14"), none, some("0"), some("bad"), some("28")]
    for i, let some(text) in entries if let some(n) = parseNat(text), n > 0 {
        println(showNat(i) ++ "=" ++ showNat(n))
    }
    for k in 1..=4 if k % 2 == 0 { println(k) }
}
```

The source is evaluated once. For each element, Jihoop checks the
element pattern first, then the conditions from left to right. A failed
test skips the remaining conditions and the body for that element.
Each successful pattern binds names for the rest of that iteration.

As in an action `if`, Boolean tests are pure. A `let` condition can run
a request once when reached. For example,
`for arg in getArgs() if arg != "", let some(s) = readLineOption() { println(s) }`
reads a line only for a nonempty argument. Earlier writes remain visible
even if a later test fails. You can also filter byte and UTF-8 loops,
as in `for i, cp, valid in utf8(buf) if valid { println(i) }`.

## Match a list by length

In a `match` or a function equation, `[src, dst]` matches exactly two
elements. Add `..extra` after the prefix to bind the rest as a list,
or use `..` to discard it. Patterns are tried in order, so the last arm
here sees only lists with at least three elements.

```jihoop run --checked
def describe(words : List(String)) : String =
    match words {
        [] => "missing file"
        [file] => file
        [src, dst] => src ++ " -> " ++ dst
        [_, _, ..extra] => "extra arguments = " ++ showNat(lengthList(extra))
    }

def main() : Unit ! IO {
    println(describe(["a", "b"]))
    println(describe(["a", "b", "c"]))
}
```

This prints `a -> b` and `extra arguments = 1`. The pattern `[x, ..xs]`
means `x :: xs`. You can recurse on `xs` because it is the immediate
tail. In `[x, y, ..ys]`, `ys` is two steps into the list.

## Match the end of a list

`[first, ..middle, last]` needs at least two elements. The middle keeps
its original order and can be empty. To take just the last two elements
and keep everything before them, use `[..prefix, a, b]`. Use `..` without
a name to ignore the intervening elements.

```jihoop run --checked
def main() : Unit ! IO {
    let routes = [["A", "B", "C", "D"], ["E", "F"], ["G"], []]
    for let [start, ..via, finish] in routes {
        println(start ++ " -> " ++ finish ++ " via " ++ showNat(lengthList(via)))
    }
    let ends = [for let [.., stop] in routes => stop]
    for stop in ends { println(stop) }
}
```

The loop prints `A -> D via 2` and `E -> F via 0`. The comprehension
also accepts single stops, so it gives `["D", "F", "G"]`.

A list pattern can have one `..` and needs at least one element pattern
beside it. Matching a suffix traverses the remaining list with
`reverseList`. A named middle is put back in order with another reversal.
For structural recursion, use an immediate tail such as `[x, ..xs]`.
A computed middle cannot serve as the smaller argument.

## Keep the whole matched value

Use `name @ pattern` when you need the value as well as its parts.
Here `suffixes` keeps the current list as `row` and visits its tail.
The loop prints `a -> 3`, `b -> 2` and `c -> 1`.

```jihoop run --checked
def suffixes {A} : List A → List (List A)
  | [] => []
  | row @ [_, ..rest] => row :: suffixes rest

def main() : Unit ! IO {
    for let row @ [first, ..] in suffixes(["a", "b", "c"]) {
        println(first ++ " -> " ++ showNat(lengthList(row)))
    }
}
```

A capture is available only where its pattern succeeds. This applies to
`match`, `if let`, `while let` and `for let`, including comprehensions.
For example,
`if let line @ some(s) = readLineOption() { println(s) }` reads one line.
You can pass `line` on as an `Option String` in that branch.

`row @ x :: xs` captures the entire list. In `(item @ some(x)) :: xs`,
`item` is just the first option. A `match` can name a catch-all with
`other @ _`. Use a constructor, list pattern or pin in `if let`,
`while let` and `for let`.

For structural recursion use equations or match a parameter directly
without explicit `with (ih)` bindings. Only a direct recursive field such as
`rest` above is smaller. Calling `suffixes row` would repeat the same input.

## Match a value already in scope

A pin `^tag` compares a value with the current `tag`. Here the first
element must equal the requested tag. The second element supplies the
score, so this program prints `20` and `22`.

```jihoop run --checked
def scores(tag : Nat, rows : List (List Nat)) =
    [for let [^tag, score] in rows => score]

theorem chosen : scores(7, [[7, 20], [8, 99], [7, 22]]) ≡ [20, 22] by refl

def main() : Unit ! IO {
    let rows = [[7, 20], [8, 99], [7, 22]]
    for score in scores(7, rows) { println(score) }
}
```

Both values must have the same type and support checked `==`, as
`Nat`, `Bool`, `String` and `u8` do. Bind the result of a call before
pinning it. In `[x, ^x]`, the pin reads the outer `x`. To compare two
fields of one pattern, use `[x, y] if x == y`. An index or an earlier
binding can supply a pin, as in `[for i, let [^i, x] in rows => x]`.

A failed pin tries the next alternative or arm. Keep a fallback even
when the pinned name refers to a constant. In an action,
`if let some(^key) = readLineOption() { println(key) }` reads one line
and prints it only if it equals `key`. A mutable pin reads its value
after the request and again on each loop iteration.

## Share a branch between patterns

Separate whole patterns with `|` when they should run the same code.
Here both kinds of reading supply a number. The filter skips `missing`,
so the program prints `14` and `28`.

```jihoop run --checked
data Reading = measured Nat | estimated Nat | missing

def main() : Unit ! IO {
    let readings = [measured(14), missing, estimated(28)]
    let values = [for r in readings if let measured(n) | estimated(n) = r => n]
    for n in values { println(n) }
}
```

Use alternatives in `match`, `if let`, `while let`, `for let` or an
equation with one pattern argument. Each alternative must bind the same
names with the same types, including any `@` captures. Use `_` to ignore a field.
To match nested values, repeat the outer constructor, as in
`some(measured(n)) | some(estimated(n))`.

The subject is evaluated once. The first matching pattern supplies the
bindings. For example, `[a, b] | [b, a, ..]` binds `a` to the first element
of a two-element list and to the second element of a longer list.
If a later guard fails, matching does not restart. A recursive call
must use a direct recursive field in every alternative.

## Add a condition to a match arm

Put `if` between a pattern and `=>` to test the values it binds. This
function accepts copy counts from 1 to 100. An invalid argument yields
zero copies. Omitting the argument gives one copy. The program prints
`42`, `0`, `0` and `1`.

```jihoop run --checked
def copies(argument : Option String) : Nat =
    match argument {
        some(text) if let some(n) = parseNat(text), n > 0, n <= 100 => n,
        some(_) => 0,
        none => 1
    }

def main() : Unit ! IO {
    println(copies(some("42")))
    println(copies(some("200")))
    println(copies(some("bad")))
    println(copies(none))
}
```

Conditions run left to right. Each `let` pattern binds names for the
remaining tests and the arm's result. A failed test continues at the
next arm with the original subject and scope. If an arm uses `|`, only
the first matching alternative supplies values to its guard. Include
unguarded arms that cover every input, even if a guard is always true.

Keep the tests pure. In an action, read the subject before the match
and put any further requests in the selected arm. Function equations
also accept guards, as in `| [x, ..xs], limit if x > limit => x`.
Recursive calls in a guard or result still require a direct recursive
field. For a match with an explicit `with (ih)`, `return` or
`generalizing` clause, put `if test { value } else { fallback }`
in the arm's result.

## Bind a pattern in an expression

Use `if let` when you need one pattern and a fallback. This function
distinguishes an empty file from a failed read. It prints `bytes = 0`
and then `read failed`.

```jihoop run --checked
def describe(contents : Option(String)) : String =
    if let some(text) = contents
    then "bytes = " ++ showNat(lengthString(text))
    else "read failed"

def main() : Unit ! IO {
    println(describe(some("")))
    println(describe(none(String)))
}
```

Here only the `then` expression can use `text`. The `else` expression handles
every other case. You can also match a list, as in
`if let [file] = args then file else ""`. To call `describe` with the
result of a request, first bind it with `let contents = readFile(path)`.
Use function equations or a direct `match` to introduce structural recursion.

In a nested pattern such as `some(closed)`, a bare name denotes a known
constructor from the prelude or an earlier `data` declaration. Other
bare names bind values. For an imported constructor with no fields,
write `some(closed())` or qualify the constructor with its module alias.

## Match a request in an action block

In a block, `if let` can match a value or run a request once and match
its result. This buffer holds one byte, so the program prints `65` and
then `short header`.

```jihoop run --checked
def main() : Unit ! {Alloc, State, IO} {
    with buf = bytes("A") {
        if let some(byte) = getByte(buf, 0) { println(byte) }
        if let some(word) = getU16BE(buf, 0) { println(word) }
        else { println("short header") }
    } else { exit(1u8) }
}
```

Use fresh names for pattern variables. Each is immutable and available
in later conditions and the success block. Either branch can update an outer `var`.
You can continue with `else if let` and omit the final `else` for `Unit`.
When returning a value, supply one on every path.

## Combine tests and patterns in an if

Separate conditions with commas. Jihoop checks them from left to right.
The first false test or failed match skips the remaining conditions and
selects the same `else`. Names from a pattern are in scope for later tests
and the successful branch. The `else` keeps the scope from before the `if`.

This program prints `42`. It reads the two digits only if the first byte
is `P`, then accepts the number only if it is positive.

```jihoop run --checked
def positive(text : String) : Option Nat =
    if let some(n) = parseNat(text), n > 0 then some(n) else none

theorem skipZero : positive "0" ≡ none(Nat) by refl

def main() : Unit ! {Alloc, State, IO} {
    with buf = bytes("P42") {
        if let some(tag) = getByte(buf, 0), tag == 'P',
            let some(text) = sliceBytes(buf, 1, 3),
            let some(n) = positive(text) {
            println(n)
        } else { println("invalid") }
    } else { exit(1u8) }
}
```

Boolean tests must be pure. In an action block each `let` condition can
also run a request once. Later conditions see its writes. In an expression
with `then`, bind requests separately before testing their results.
The [header inspector](../examples/checked/inspect.jihoop) checks a file's
length, magic and version before reading its service mask.

## Repeat while a pattern matches

Use `while let` to read a new value before each iteration. The loop
below counts the leading digits of `42px`. It stops at `p` and prints
`42`. For a buffer containing only digits, `getByte` returns `none` at
the end and the loop stops there.

```jihoop run --checked
def main() : Unit ! {Alloc, State, IO, Div} {
    with buf = bytes("42px") {
        var i : u64 = 0
        while let some(c) = getByte(buf, i), c >= '0', c <= '9' {
            i += 1
        }
        if let some(digits) = sliceBytes(buf, 0, i) { println(digits) }
    } else { exit(1u8) }
}
```

Each check starts with the first condition. As in `if`, you can mix
pure Boolean tests and `let` patterns. Each request runs once when
reached. A failed condition ends the loop immediately, skipping the
remaining tests and the body. For example,
`while let some(s) = readLineOption(), s != "" { println(s) }`
consumes the first empty line and leaves later lines unread.

Pattern names are immutable and local to later tests and the body.
The body must return `Unit`. Include `Div` for the loop and the effects
of all conditions and actions, even those that might be skipped.

## Copy bytes out of a scope

Save this program as `out/prefix.jihoop` and run
`out/jihoop out/prefix.jihoop`. It prints `Ax` after the buffer has been
released.

```jihoop run --checked
def prefix() : String ! {Alloc, State} {
    with buf = bytes("ABC") {
        let ok = putByte(buf, 1, 120)
        let piece = sliceBytes(buf, 0, 2)
        if ok { valueOr(piece, "bad range") } else { "bad offset" }
    } else {
        "allocation failed"
    }
}

def main() : Unit ! {Alloc, State, IO} {
    let text = prefix()
    println(text)
}
```

`bytes(text)` copies a string into mutable storage. `alloc(n)` requests
`n` zeroed bytes, with `n` of type `u64`. The runtime accepts sizes from
zero through 536,870,911 bytes, subject to available memory. An invalid
size or a failed mapping takes the required `else` arm. Only the success
arm can use the buffer. Its storage is released on exit. The compiler
rejects a reference that escapes.

| Operation | Result |
| --- | --- |
| `byteCount(buf)` | Length in bytes as `u64` |
| `getByte(buf, i)` | `Option(u8)`, with `none` for an invalid offset |
| `putByte(buf, i, x)` | `true` on a write, `false` for an invalid offset |
| `validUtf8(buf)` | `true` when all bytes form valid UTF-8 |
| `putUtf8(buf, i, code)` | UTF-8 byte count as `u64`, or zero if the scalar or byte range is invalid |
| `sliceBytes(buf, start, end)` | `Option(String)` containing a copy of the half-open range `[start, end)`, or `none` for an invalid range |
| `copyBytes(buf)` | An independent `String` containing every byte |
| `copyInto(dst, src)` | Copies all of `src` to a distinct buffer. Returns `false` if it does not fit |
| `moveWithin(buf, to, from, count)` | Copies inside one buffer, allowing overlap. Returns `false` if either range is invalid |

Use `with head, body = splitAt(buf, n) { ... } else { ... }` to work on
both sides of a boundary without copying. The [buffer guide](buffers.md)
shows how to lend each side independently and handle invalid ranges.

`readFile(path)` returns `Option(String)` for a regular file.
`createFile(path, data)` returns `Bool` and refuses to replace an existing
path. Both preserve embedded zero bytes in the data. Paths must contain
1–4,095 bytes and no NUL. File contents and the input to `bytes(text)`
are limited to 16 MiB.

## Break on a statement

On Linux, build with `-g` to set breakpoints in an effect block. With GDB
installed, these commands stop at line 6 where `increment` updates its
borrowed word.

```sh
out/jihoop build --offline -g examples/checked/counter.jihoop -o out/counter
gdb -ex 'break counter.jihoop:6' -ex run out/counter
```

Inlined actions from other files keep their source locations. For Jihoox,
build with `-g --target jihoox` to map JX64 addresses to the original path,
line and byte column. Statements removed by optimization have no breakpoint
address. Checked builds hide generated temporaries. Pure computations and
entry points written as `IO` values do not have per-statement locations.

## Check the proof separately

[services.jihoop](../examples/checked/services.jihoop) proves that a child
can only pass on Jihoox services its parent granted. It builds a path
between two implementations of the permission check, then uses
`transport` to reuse the proof for the second implementation.

```sh
out/jihoop check --trust-summary examples/checked/services.jihoop
out/jihoop check --cubical-proof out/services.jcube examples/checked/services.jihoop
out/jihoop check --cubical-goals out/services.jgoals examples/checked/services.jihoop
out/jproof out/services.jcube out/services.jgoals
```

The trust summary names `bv_decide`. The independent checker reports four
proofs and `matched expected cubical goals`. Export selects definitions
in the entry module whose result normalizes to a path after any parameters.
For one proof, add `--theorem same` to both export commands.

To register a proof test, use `pub def test_name` with a path as its
result. The test command checks the whole selected file without running
its actions. In [tests/checked/state.jihoop](../tests/checked/state.jihoop), `test_store`
proves that `x.* += 1` and `x = x + 1` describe the same update.

## Build for Jihoox and UEFI

```sh
out/jihoop build --offline -O3 --target jihoox examples/checked/counter.jihoop -o out/counter.jx
out/jihoop run --offline examples/checked/inspect.jihoop -- out/counter.jx
out/jihoop build --offline -O3 --target uefi examples/checked/firmware.jihoop -o out/BOOTX64.EFI
```

The inspector runs on the host and reads the JX64 v1 header. A Jihoox
`main` requests console service (bit value 1) for `IO` and file service
(2) for `Files` by default. The counter requests 1. Building the inspector
for Jihoox requests 3. Specifying `--services console` for the inspector
fails because it reads a file. The Jihoox loader validates the complete
image and checks its request against the parent grant.

The [UEFI example](../examples/checked/firmware.jihoop) uses
`def efi_main() : u64 ! Hardware`. It reads the system table revision,
writes a fixed message on UEFI 2 or later and returns an EFI status.
This x86-64 entry supports heap-free code with `Hardware`, `State` and
`Div`. The adapter keeps both firmware pointers private.

## What the checks cover

Finite loops require no `Div`. The [buffer guide](buffers.md) shows how
to borrow a window without copying it and read a word. [Checked jobs](checked-jobs.md)
covers service grants, child output and timeouts on Jihoox.

The cubical kernel checks that a caller allows every effect its callee
requests. Checking a description performs no application I/O. The compiler
enforces borrow scope and the runtime checks byte bounds. Replaying a path
with `jproof` checks a source claim. Native execution also relies on the
code generator, runtime and target platform.

Jihoop builds [its own source](bootstrap.md) and the [Jihoox kernel](ecosystem.md)
directly. The [translator example](../examples/checked/translator/README.md)
is a separate experiment that emits GNU C11 for a small subset.
