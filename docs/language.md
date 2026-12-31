# Language guide

The systems examples here use the `.jhp` extension. Save any complete example
on this page as `demo.jhp` and run `jihoop run demo.jhp`. The first
program prints `42`. The [standard library](packages.md#installed-libraries)
comes with the installation.

For programs with explicit effects, use [checked declarations](checked.md)
in a `.jihoop` file. You can also start a `.jhp` file with a line containing
`checked` or select `--checked` on the command line. Try a [bounded byte
loop](buffers.md) or a [child task](checked-jobs.md).

This page covers the systems language. Use [contracts](safety.md) to
verify selected functions and [`--certified`](pcc.md) to require proofs
across the loaded modules and check a supported executable.

## A first program

```jihoop run
println(6 * 7)
```

Try `println("answer", 6 * 7)`. It prints `answer 42`. The compiler picks
a standard library function for each value. There is no runtime type lookup.
Use `print` to stay on the same line and `println()` for a blank line.
For a label and a number, use `println("score", n)`. The `+` operator
does not join text. If you need the part after the first two bytes,
use `text[2..]`. Raw pointer offsets require an explicit pointer such
as `let p: *u8 = "abc"`.

To put a calculation inside a sentence, add `f` before the opening quote
and enclose each expression in braces. This prints three lines, starting
with `1 * 1 = 1` and ending with `3 * 3 = 9`.

```jihoop run
fn square(n) = n * n
for n in 1..4 {
    println(f"{n} * {n} = {square(n)}")
}
```

Inside `f"..."` you choose the spacing. Double the braces to print
them literally. For example, `println(f"{{{6 * 7}}}")` prints `{42}`.
Without the `f`, `"{n}"` prints `{n}`. Try changing the prices in the
[receipt example](../examples/learn/receipt.jhp) to see a different total.

Write this form on one line inside the built-in `print`, `println` or
`format`. The first two write each piece without allocating a combined
string. To [keep the text](#building-strings) for later, use
`format(mem, f"score={n}")`. The arena `mem` owns the result.

- Arguments are evaluated once from left to right before the call prints
  anything. Adjacent values have one space between them.
- You can print text (`str`), C strings (`*u8`), integers, floats, booleans,
  records and sum types. `Some(42)` displays the constructor and the value
  inside it. Only the active constructor's fields are read.
- A record prints its public fields in declaration order. Private fields
  appear as a single `...`, even inside their own module. For unions,
  C records and recursive structures, pick the field you want to see.
- `println(["ok", null])` prints `[ok, null]`. Bare `print` and `println`
  display both `null` and a null `*u8` as `null`. Every other `*u8` you
  print, including inside a record or constructor, must point to readable,
  zero-terminated text.
- Try `println([2, 4, 6])`. Arrays and slices of printable values use
  brackets and commas. A nested array keeps its rows. An array argument
  copies its elements. A slice captures its location and length, so a
  later argument can still change the elements before they are printed.
- Arrays, slices and records share one 2 KiB output buffer in the current
  stack frame. Nested fields use the same space. The compiler emits a flush
  at the end of the value, including when you use `print` without a newline.
- An explicit binding wins. For example, `import std.io { println }`
  brings in a function that takes just one string. Use `import std.io`
  and call `io.println` to keep both forms available.

In the entry file you can leave out `fn main() {` and the matching
`}`. For example, save these two lines and run `jihoop run demo.jhp`.

```text
import std.io
io.println("Hello, jihoop!")
```

Calls and declarations can appear in either order. The statements run
from top to bottom and share local variables across declarations. Here
the first call prints `36` and the last prints `42`.

```jihoop run
let n = 6
println(square(n))

fn square(x) = x * x

println(square(n) + n)
```

The compiler puts the statements in a zero-argument `main` that exits
with status zero. Its local `n` is in scope in both calls. `square`
has its own scope, so pass `n` as an argument. Imported and included
files contain declarations only. Use an explicit entry when
you need arguments, an exit code or a custom `_start`.

Every module has its own scope. Use `pub` to expose a declaration and
`pub import` to forward an imported name. See [modules and visibility](modules.md).

A [package alias](packages.md) such as `@math` selects a directory.
Relative paths start beside the file that mentions them. Native hosts
also accept absolute paths. The [target](targets.md) can select a
sibling file. The compiler reads each source once, reports cycles and
keeps the original filename, line and byte column for diagnostics.

The `main` function can take no arguments, `argc: i64`, or `argc: i64, argv: **u8`.
The argument count includes the program name. On
[Jihoox](targets.md#x86-64-jihoox), `fn main(args: []str)` receives a
read-only slice of the arguments after the program name. A returned `i64` becomes
the exit status. A `main` block without a result type exits with zero
when it returns. A program that always exits directly can use
`fn main() -> never`.
Linux and Jihoox programs can also define their own `_start`. Its optional parameter is
`stack: *i64` on [Linux](targets.md#linux-process-entry) and
`launch: *Launch` on [Jihoox](targets.md#x86-64-jihoox).

## Names, values and expressions

The rules below apply to ordinary `fn`, `const`, `type`, `struct` and `union`
declarations. [Cubical declarations](cubical.md)
use `def`, `theorem`, `opaque`, [`hit`](hit.md) and [`mutual` blocks](families.md)
in the same files, with a separate type checker.

In `fn square(n) = n * n`, `square` is the name of the function and `n`
is its parameter. After `let side = 6`, `square(side)` evaluates to `36`.

- Start a name with a letter or `_`. You can add digits, as in `side2`.
  Jihoop uses Unicode 18 `XID_Start` plus `_`, then
  `XID_Continue`. It excludes default-ignorable characters such as
  zero-width joiners. Names are case-sensitive and keep their exact
  spelling without Unicode normalization. These rules also apply to
  cubical declarations.
- Line comments start with `//`. Block comments use `/*` and `*/` and may nest.
- A newline, a semicolon or a closing brace can end a statement. Put a
  binary operator at the end of a line to continue the expression. Commas
  or newlines separate parameters, fields, arguments and match arms.
- The last expression of a block gives its value. A trailing semicolon
  discards that value. `return` can leave the function early. An inferred
  result must agree across all exits, including the final expression.
- `let` binds a copy of the value. `var` gives the copy writable storage.
  Passing a value copies it. A copied pointer still points at the same
  storage. Use `=` or a [compound assignment](#compound-assignments) to
  update a writable place. You can also
  [assign several locals at once](#assign-several-locals-at-once).
- `if` takes a boolean condition. Its two branches can produce a value of
  the same type. A missing `else` gives the expression no value.
- Use `0 <= i < items.len` to check both ends of an array. A chain of
  `<`, `<=`, `>` and `>=` compares adjacent numbers from left to right.
  For example, `0 <= next() < 10` calls `next()` just once. A failed
  comparison skips the remaining expressions. The first comparison
  sets the numeric type, so write `0.0 < 1 < 2.5` to start with floats.
  The operators `==`, `!=` and `is` do not join a chain.

### Compare two values

Use `==` for equality and `!=` for the opposite test. For example,
`[1, 2, 3][1..] == [2, 3]` is `true`. After importing `Some` and `None`
from `std.option`, `Some(42) != None` is also `true`.

- Constructors such as `Red` and `Green` compare by case. For matching
  cases, Jihoop compares the active payload. Records compare their fields.
- Arrays and SIMD vectors compare element by element. Two fixed arrays
  must have the same type, including the length. A slice can also be
  compared with a slice or array of the same element type. Different
  slice lengths give `false`.
- Both operands run once, left to right. Comparisons stop at the first
  difference. Floats retain their usual rules. Even inside a record,
  `NaN` differs from itself and negative zero equals positive zero.
- `str` compares bytes. Pointer fields compare addresses. For a union,
  choose its active field. For private fields, define the comparison in
  their module. Recursive views need an explicit comparison function.

### Count or visit values with `for`

What will this print? In `1..10`, the first number is included and the
second is excluded. So `i` visits 1 through 9.

```jihoop run
var total = 0
for i in 1..10 {
    total += i
}
println(total)
```

The answer is `45`. Change `1..10` to `1..4` to get `6`, or to
`[10, 20, 12]` to add the three elements and print `42`.

- `for i in start..stop` evaluates both `i64` bounds once, left to right.
  If `start >= stop`, the body never runs. No list of numbers is built.
- To include the last number, use `..=`. Both `1..=3` and `1..4` visit
  1, 2 and 3. A closed range with identical endpoints runs once, even
  at the largest `i64`.
- `for x in values` visits an array or slice in order. It picks the
  storage and length once, then copies one element at a time. Writes
  to later elements are visible. Reassigning a slice variable leaves
  the current loop on the original storage.
- `for i, x in values` gives you a zero-based index and a copy of the
  element. For example, `for i, x in scores { scores[i] = x + 1 }`
  adds one to each score in a `var` array. Both names are read-only
  in the guard and body. Use `for i in 0..values.len` for indices alone.
- Use `while condition { ... }` when the number of steps depends on a
  condition. In either loop, `break` exits the innermost loop and
  `continue` skips to its next iteration. A `for` loop advances for you.

### Count by a fixed step

Add `by` after a numeric range to change the step. A positive step counts
up and a negative step counts down. For example, `for i in 7..=2 by -2`
visits 7, 5 and 3. Even with `..=`, the loop visits the endpoint only
when a step lands on it. If the step points away from the endpoint,
the loop is empty. The counter stops before it could wrap at either
end of `i64`.

```jihoop run
let odds: [4]i64 = [for i in 7..=1 by -2 => i]
let total = fold s = 0 for i in 0..10 by 2 => s + i
println(odds, total)
```

This prints `[7, 5, 3, 1] 20`. The step must be a nonzero `i64` known
at compile time. Use a literal, a `const`, a fixed array length or
arithmetic on these values. Use `comptime` for a compile-time call.
For a step stored in a local `let` or `var`, use `while`.
See [every other measurement](../examples/stepped_ranges.jhp)
for a loop over slice indices and a fixed array in reverse order.

For a stepped range in a comprehension, the number of visits before
filtering sets the array length or slice capacity. It must be positive.
With multiple `for` clauses, a range with a step other than 1 needs
fixed endpoints independent of earlier indices. Its index cannot
determine a later range bound either.

### Step through a collection

Use `by` with one array, slice, SIMD vector or string. A positive step
starts at index zero. A negative step starts at the last element, so
`by -1` visits every element in reverse order. An empty input makes
no visits. For strings, the step and index count bytes.

```jihoop run
let samples = [12, 3, 20, 8, 10, 4]
let values = fold total = 0 for x in samples by 2 => total + x
let recent = [for i, x in samples by -2 => [i, x]]
println(values, recent)
```

The output is `42 [[5, 4], [3, 8], [1, 3]]`. The first expression adds
the even positions. The second starts at index 5 and keeps the original
indices. A failed pattern or guard and a `continue` each advance by
one step. The source is evaluated once and elements are read as the
loop reaches them. Use a separate loop for a custom iterator or
comma-separated inputs.

A step of magnitude `k` visits the input length divided by `k`, rounded
up. A comprehension uses this count for a fixed array or applies the
same rule to a known capacity for a bounded slice. A string literal
has an exact byte count, even with embedded zeros. Converting a fixed
byte array or bounded byte slice with `str` keeps its bound. For a slice
or string parameter of unknown length, use a loop or `fold`.

### Read several sources together

Separate sources with commas to take one element from each at the same
index. The loop stops as soon as any source runs out.

```jihoop run
let names = ["oak", "elm", "pine"]
let counts = [3, 7]
for i, name in names, count in counts {
    println(i, name, count)
}
```

This prints `0 oak 3` and `1 elm 7`. There is no count for `"pine"`.
You can combine arrays, SIMD vectors, slices and the bytes of a string.
For a numeric range or a user-defined iterator, use a separate loop.

Jihoop evaluates all sources once, left to right, even when the first
is empty. Source expressions see the names from outside the loop.
Patterns then match from left to right. A failed `let` pattern or an
`if` guard skips the entire row. The optional shared index goes before
the first element and keeps counting skipped rows.
See [weighted scores](../examples/lockstep.jhp) for a function taking
two slice parameters.

### Unpack each element

Use a binding pattern in place of the element name in a `for` loop or
array comprehension. For instance, unpack a point into its fields, then
pick the first and last values of each row.

```jihoop run
struct Point { x: i64, y: i64 }
let points = [Point { x: 2, y: 3 }, Point { x: 4, y: 5 }]
let rows = [for { x, y } in points => [x, x + y, y]]
for i, [first, .., last] in rows {
    println(i, first + last)
}
```

This prints `0 5` and `1 9`. A plain pattern must match every element.
You can nest record and fixed array patterns, skip fields with `..`, or
unpack a sum with a single constructor. Each name holds a read-only copy
for the current iteration. The index is also visible in loop invariants.
For a numeric range, keep a single name such as `for i in 0..n`.

To skip elements that do not match, put `let` before the pattern. If you
need the original index, write it before `let`.

```jihoop run
import std.option { Some, None }
let values = [Some(20), None, Some(22)]
for i, let Some(x) in values { println(i, x) }
let kept = [for let Some(x) in values if x > 20 => x]
println(kept)
```

This prints `0 20`, `2 22` and `[22]`. Each skipped element still counts as
one iteration. A `for let` comprehension takes a fixed-size source and
returns a read-only slice, even when every element matches. Later guards
see the matched names. A bare name in `for None in values` binds each
element. Use `for let None in values` to test the constructor.

### Run the body only when a guard passes

Put `if` after the source in a `for` statement. Separate tests and
`let` patterns with commas. Each clause can use names from earlier
matches.

```jihoop run
import std.input { parse_int, Ok }
import std.option { Option, Some, None }
let rows: [6]Option(str) = [None, Some(""), Some("20"), Some("?"), Some("-1"), Some("22")]
for i, let Some(text) in rows if text.len > 0,
    let Ok(n) = parse_int(text), n > 0 {
    println(i, n)
}
```

This prints `2 20` and `5 22`. The element pattern skips `None` before
the guard runs. An empty string skips parsing, and a parse error skips
`n > 0`. Each test runs once when reached. The first failure advances
the loop by one item, keeping the original indices.

Guards work with any loop source, including numeric ranges such as
`for n in 1..10 if n % 2 == 0 { println(n) }`. In a verified loop,
write `unroll`, `invariant` or `decreases` after the guard. Skipped items
still count toward the bound. The invariant can use the index and
outer locals. Element and guard bindings belong to the current iteration.
In [comprehensions](#pick-the-values-you-want), repeat `if` for each test.

### Get a value from a loop

Use `loop { ... }` when the body decides both when to stop and which
value to produce. This search returns the first digit's byte index, or
`-1` if it reaches the end of the text.

```jihoop run
let text: str = "ID42"
var i = 0
let first_digit = loop {
    if i >= text.len { break -1 }
    if '0' <= text[i] <= '9' { break i }
    i += 1
}
println(first_digit)
```

This prints `2`. Start the value on the same line as `break`. All breaks
that exit the same loop must agree on a type, just like arms of a `match`.
A bare `break` gives the loop type `()`. Reaching the end of the body or
using `continue` starts another iteration. Only the innermost loop receives
the break. In a `while` or `for`, use a bare `break`. A visible variable
or record named `loop` keeps its meaning before `{`.

The value is saved before deferred calls run. If no `break` can exit the
loop, its type is `never`. In a verified integer function, use
`loop unroll 2 { ... }` to prove that at most two iterations run, including
the one that breaks. You can also prove termination with an
[invariant and a decreasing measure](symbolic.md).

### Walk an iterator

Try `import std.text { words }` and `for word in words("red blue") { println(word) }`.
The [scoreboard](api.md#work-with-text) uses two loops like this.

You can also make a struct iterable. Define `fn next(it: *State) -> Option(Item)`
in the same module as `State`. Make `next` public for use from another
module. The loop finds it through the type, so you can import just the
function that makes a cursor. The result needs exactly two cases,
`Some(item)` and `None`. The order of the cases does not matter.

`for i, x in source` evaluates `source` once, copies the cursor and calls
`next` on that copy until it returns `None`. A second loop starts with a
fresh copy. Pointers inside the copy still share the original storage.
Keep the cursor address local to the loop. To resume a saved position,
use `while let Some(x) = next(&cursor)` on a `var` instead. Array
comprehensions need a fixed size. Verified loops need a range or an
indexed collection.

### Scalars and operators

Use the width in the name to choose how much space a number occupies.

| Bytes | Signed | Unsigned | Floating point |
| --- | --- | --- | --- |
| 1 | `i8` | `u8` | |
| 2 | `i16` | `u16` | |
| 4 | `i32` | `u32` | `f32` |
| 8 | `i64` | `u64` | `f64` |

`bool` holds `true` or `false`. A single-quoted literal like `'a'`
represents one byte. Decimal, hexadecimal (`0x`), octal (`0o`) and binary
(`0b`) integers accept underscores between digits. An integer defaults
to `i64`. A literal that fits can initialize a narrower type or `u64`.
Use a suffix to fix its type anywhere, as in `-128i8`, `32u16` or
`0xffff_ffff_ffff_ffffu64`.

An `i64` destination accepts a `u8` value directly, including arguments,
constructor payloads, returns and assignments. For example, `push(b, ' ')`
appends one space. The conversion preserves values from 0 to 255. It occurs
after evaluating the expression. For a byte `x` holding 255, `let n: i64 = x + 1`
stores 0, while `let n: i64 = (x as i64) + 1` stores 256. Mixing variables of
different integer types in arithmetic still requires a cast. Pointers and
generic containers keep their exact types.

Integer addition, subtraction and multiplication wrap at the operand width.
Division truncates toward zero. The remainder has the dividend's sign.
Before compiling integer `/` and `%`, Jihoop proves the divisor cannot
be zero and the smallest `i64` cannot be paired with `-1`. An unresolved
case is a [compile error](safety.md#prove-integer-division-safe).
Narrow signed division
runs in a word and wraps back to its width. Every integer width accepts
an `i64` shift count. Shifts use only its low six bits and keep the width
of the left operand. Right shift copies the sign bit for signed values and
shifts zeros into unsigned values. `as` narrows to the low bits or widens
according to the source's signedness. For example, `300 as u8` is 44.

See [unsigned word verification](symbolic.md) for modular contracts and
checks that rule out overflow.

### Compound assignments

Use `+=`, `-=`, `*=`, `/=` or `%=` for arithmetic, `&=`, `|=` or `^=` for
bitwise operations and `<<=` or `>>=` for shifts. Each update follows the
type and overflow rules of its binary operator. It produces `()`, so you
can use it as a statement or a match arm.

```jihoop run
var flags = 0
flags |= 1 << 3
flags ^= 1 << 1
flags &= ~(1 << 3)
println(flags)
```

This prints `2`. In `items[next()] ^= mask()`, Jihoop calls `next()` once
and reads the selected item before calling `mask()`. It writes the result
back to that same place.

### Floating point

A decimal point between digits, an exponent or a suffix makes a floating
literal. `1.25` and `2e-3` default to IEEE binary64. Use `0.1f32`,
`1f64` or an expected type such as `let gain: f32 = 0.1`. Decimal input
rounds directly to the chosen precision, with ties going to even.
Overflowing literals are errors. Tiny values can round to zero.

Try the same function with a whole number and a decimal.

```jihoop run
fn half(x) = x / 2
println(half(5), half(5.0))
```

You get `2 2.5`. Two integers give integer division. The second call
uses `2` as a float because the other operand is already a float.

- An integer literal with no suffix can fill an `f32` or `f64` position,
  as in `let speed: f32 = 3`, `2 * 1.5`, `float_sqrt(9)` or `[1, 2.5]`.
  All-literal branches in `if` and `match` work too.
- This only happens for exact values. `16777217` would lose a bit in
  `f32`. Use `16777217 as f32` to round it explicitly. Use `-0.0` to
  write negative zero.
- Variables, integer expressions, casts and suffixed integers keep their
  types. Write `n as f64` to convert an integer variable. Try `1 / 2.0`
  for a floating-point quotient.

Use `+`, `-`, `*`, `/`, comparisons and `float_sqrt(x)` on floats.
Convert between numeric types with `as`. Arithmetic keeps the same
precision throughout. Division by zero can produce infinity or NaN.
Only `!=` is true for a comparison involving NaN. Conversion to `i64`
or `u64` truncates toward zero, clamps to range and maps NaN to zero.
A smaller integer destination takes the low bits of the `i64` conversion.

`std.number.print_f32`, `print_f64` and `print_u64` write decimal text.
The corresponding `format_f32`, `format_f64` and `format_u64` take a
`*NumberBuffer` first and return a borrowed `*u8`. Finite values use
enough digits to recover the same bits at the original precision.
The special spellings are `-0.0`, `inf`, `-inf` and `nan`.

### Precedence

From lowest to highest precedence the operators are

```text
|>
||
&&
==  !=  <  <=  >  >=  is
|
^
&
<<  >>
+  -
*  /  %
as
prefix -  !  ~  *  &
call, indexing, field access, postfix ?
```

Binary operators associate to the left. Operands and arguments are
evaluated from left to right. `&&` and `||` short-circuit. A pipeline
`x |> f(y) |> g` calls `g(f(x, y))` and evaluates `x` once.
By default the first parameter of `f` provides the expected type of
`x`. Write `_` as a complete argument to select another parameter.

```jihoop run
fn subtract(a: i64, b: i64) = a - b
7 |> subtract(49, _) |> println("answer", _)
```

This prints `answer 42`. In `x |> f(y, _)`, the second parameter guides
the type of `x`. Jihoop evaluates and saves `x` before evaluating `y`,
then calls `f(y, x)`. Each stage accepts one such slot among its ordinary
arguments. A name already bound to `_` keeps its value. Wildcards in
patterns and slots in nested pipelines belong to their own expressions.

For a tuple input, `_` passes the whole tuple and `.._` spreads its
elements into consecutive arguments. With `let pair = (49, 7)`,
`pair |> subtract(.._)` returns `42`. In `pair |> f(a, .._, b)`, Jihoop
saves the pair before evaluating `a` and `b`. The spread uses the stage's
one slot.

The result annotation can fill a missing type argument. It cannot
change an already inferred payload type.

If `gain` takes an `f32`, `-0.25 |> gain` rounds the input just as
`gain(-0.25)` does. In `comptime -0.25 |> gain`, the compiler evaluates
the input and the program calls `gain` at runtime.

A stage with a `u64` parameter accepts `18446744073709551615`
without a suffix. You can pass a function address too.
If `apply` takes a `fn(i64) -> i64`, `&twice |> apply` specializes
`fn twice(x) = x + x` for integers.

If the stage leaves its input type open, an ungrouped negative decimal
or large unsigned literal can keep its enclosing precision. Given
`fn id(x) = x`, `let n: f32 = -0.25 |> id` uses `f32`. Write
`-0.25f32` to keep that precision when grouping the input or calling
`id` directly.

You can start a program with `6 * 7 |> println`. Multiplication comes
before the pipeline, so it prints `42`. A slice works too. After
`import std.slice { sum }`, `[7, 14, 28][1..] |> sum |> println` prints
the same answer.

## Write a function with one expression

Name the input between parentheses. Put the value you want back after `=`.

```jihoop run
fn square(x) = x * x
println(square(6), square(1.5))
```

Try changing `6` to `7`. The first number becomes `49`. The second stays
`2.25`. Each call tells the compiler the type of `x`. It checks the body
once per set of input types and emits ordinary, statically typed code.
Each unannotated input has its own type. An unused generic body is checked
when it is specialized.

Now try `square(true)`. Look for `while checking square(x: bool)`.
The first marker points at the multiplication that failed. The next one
points at the call that supplied the boolean. For a template in an imported
module, the editor highlights your call and can link to the failing line.

- To accept only integers, write `fn square(x: i64) = x * x`.
- A function can take another function. For example, a typed binding
  `let f: fn(i64) -> i64 = square` chooses the integer version.
- Use `fn show(x) { println(x) }` for a series of actions with no result.
- To check a contract, give the parameters and result explicit types.
  After the contract, use `= expression` or a block.

### Take an argument apart in the parameter list

Use a pattern where you would write a parameter name. The type after
the pattern describes the whole argument. If you omit it, each call
supplies the type.

```jihoop run
struct Point { x: i64, y: i64 }
fn sum([x, y]: [2]i64) = x + y
fn product({ x, y }) = x * y
fn first(pair @ [x, _]: [2]i64) -> i64 ensures result == pair[0] = x
println(sum([20, 22]), product(Point { x: 6, y: 7 }), first([42, 0]))
```

Each argument is evaluated once. The parts are read-only names in the
body. An outer alias such as `pair` also names the whole input in a
contract or a later parameter's type.

The pattern must cover every possible input. A slice pattern like
`xs @ [head, ..]: []i64` needs a proof such as `requires xs.len > 0`.
To handle an empty slice yourself, accept `xs: []i64` and use `if let`
in the body.

### State what a function must prove

Put the contract directly on `fn`. Suppose a room has at most 50 seats.
To reserve one, the caller must show that at least one seat remains.

```jihoop run
fn reserve(seats: i64) -> i64
    requires 1 <= seats <= 50
    ensures result == seats - 1
    ensures result >= 0
= seats - 1

fn remaining(seats: i64) -> i64 {
    if 1 <= seats <= 50 { reserve(seats) } else { 0 }
}

println(remaining(0), remaining(43))
```

The output is `0 42`. The condition in `remaining` establishes the
`requires` clause before the call. The compiler checks each `ensures`
clause for every permitted input. Here `result` is the number returned by
`reserve`. Try calling `reserve(0)` directly or changing the subtraction
to addition. The first change fails at the call and the second fails
when checking the function body.

A plain `fn` with only `requires` gets the same checks as one ending its
contract with `ensures true`. The compiler still checks the body for
errors such as integer overflow or indexing outside an array. Callers
can rely only on stated guarantees. An explicit `verified fn` still needs
a result or memory specification. Both spellings use the same verifier.

For [integer contracts](symbolic.md), put local `ghost` definitions before
the clauses. They are available only in the proof. A [recursive heap
predicate](heap.md) starts with `predicate` and needs explicit entry and
exit conditions. For a [finite type](kernel.md), `implements` can name
a transparent `def` that the function must agree with.

### Check which calls can change memory

Use `pure fn` for a computation on values and `readonly fn` for a
function that can also read through a pointer or a slice. For example,
after checking a slice once, you can count values and then search it.

```jihoop run
import std.slice { count }
import std.verified.bounds { is_sorted, lower_bound }

pure fn below(x: i64, k: i64) -> bool = x < k

readonly fn agree(xs: []i64, k: i64) -> bool {
    if !is_sorted(xs) { return false }
    let n = xs |> count(fn x => below(x, k))
    n == lower_bound(xs, k)
}

println(agree([1, 2, 2, 5], 2))
```

The compiler infers effects for direct calls on unoptimized Core, including
recursive calls and each specialization of a compile-time callback.
The check works without annotations. Add a modifier to make the build fail
if a later edit exceeds that limit. Use `check --explain` to see the inferred
effect for each annotated function.

- Both forms permit local assignments. A store through a pointer, an
  indirect call, assembly or an unknown external call fails both checks.
  A callback that changes the input through another view invalidates the
  order check even when its own parameter is read-only.
- `pure fn` also excludes indirect reads and creating addresses, including
  addresses of local storage and string literals. An effect check alone
  provides no guarantee about termination, arithmetic or bounds.
  Use [contracts](symbolic.md) to prove those properties.

See the [complete example](../examples/callback_effects.jhp) for a
comparison with an upper bound search.

A function that writes memory can still restrict one particular
callback. Put `pure` or `readonly` before the callback's `fn` type.

```jihoop run
fn update(p: *i64, comptime step: pure fn(i64) -> i64) {
    *p = step(*p)
}

var n = 40
let k = 2
update(&n, fn x => x + k)
println(n)
```

This prints `42`. The callback may copy `k`. Reading through a captured
pointer instead requires at least `readonly`. The compiler checks the
selected callback even if the receiving function ignores the argument.
The [example](../examples/callback_requirements.jhp) also uses a
read-only observer.

### Call a function from itself

Build a [triangle of dots](../examples/learn/triangles.jhp). Start
with one dot in the first row, two in the next and three in the third.
How many dots do you have after each row?

```jihoop run
fn triangle(n) = if n <= 0 { 0 } else { n + triangle(n - 1) }
println([for n in 1..=5 => triangle(n)])
```

You get `[1, 3, 6, 10, 15]`. To find `triangle(3)`, add three dots to
`triangle(2)`. At zero rows there are no dots. This **base case** stops
the calls. Try changing `5` to `6`. Which number comes next?

Jihoop learns the result type from the first `0` returned by the function.
An earlier `return` or a completed arm of a returned `if` or `match` can
supply that type. All other results must fit it. If the recursive call
comes first, write the type as in `fn triangle(n) -> i64 = ...`. For
two functions that call each other, giving one a result type can be enough.

### Return early from a block

Use braces when a calculation needs several steps. What does the
function return for a group of three?

```jihoop run
fn price(count) {
    if count < 1 { return 0 }
    let each = 7
    count * each
}
println(price(0), price(6))
```

The first call returns `0` immediately. The second reaches the final
expression and returns `42`. Writing `return count * each` also works.

Adding an input type leaves that rule alone. Both `fn square(n) { n * n }`
and `fn square(n: i64) { n * n }` return the square. The second accepts
only integer inputs that fit its parameter. A function without inputs
works the same way, as in `fn answer() { 42 }`.

A declared return type can fill in a missing type in the final call.
Suppose `count` takes a byte and returns `T`, which defaults to `u8`.
In `fn size(last: u8) -> i64 { last + 0 |> count }`, the call selects
`i64`, just as in `return count(last + 0)`. The addition still uses
the input's byte type.

A call whose value is discarded gets no result type from the block.
Given `fn blank(comptime T: type = i64) -> T = zeroed(T)`, the two calls
in `fn amount() -> f32 { blank(); blank() }` select different types.
The semicolon discards the first result, so that call uses its default
`i64`. The second supplies the function's result and selects `f32`.

A trailing semicolon discards the last value. If an older procedure ends
in a call like `write_all(fd, text, size)` and should still return nothing,
write `write_all(fd, text, size);` or declare `-> ()`. Both `fn(i64)` and
`fn(i64) -> ()` describe a callback with no result. A recursive
procedure can omit `-> ()`.
A `main` block needs `-> i64` to return an exit status.

### Release storage when a block ends

Put `defer release(mem)` beside the allocation. Both paths below release
the arena, including the early return through `?` when the input is invalid.

```jihoop run
import std.arena { arena, release }
import std.input { parse_int }
import std.result { Ok }
import std.text { replace }

fn positive(text: str) {
    let mem = arena()
    defer release(mem)
    let digits = replace(mem, text, "_", "")
    let n = parse_int(digits)?
    Ok(n > 0)
}

println(positive("42_000"), positive("oops"))
```

This prints `Ok(true) Err(InvalidInteger)`. The temporary text stays live
through parsing. Jihoop saves the result before running the deferred call.
The same rule applies to `return` and to the final expression of a block.

Arguments are evaluated once, left to right, when execution reaches
`defer`. A saved pointer still refers to the same storage. The call becomes
pending only once every argument succeeds. Each block runs its pending
calls in reverse order when it ends. A `break` or `continue` runs the calls
in the blocks it leaves. Process exit and traps do not unwind blocks.

Use a direct call to a Jihoop function that returns `()`, such as
`defer free_cell(p)`. Wrap C calls, runtime callbacks and formatted output
in a named Jihoop function. Use braces for a `match` arm that contains
`defer`. The compiler inserts ordinary calls at each exit and applies the
same checks as for a handwritten call.
Returning `*p` can copy its value before the free. Returning `p` itself
would leave the caller with a pointer to released storage.

### Declare a function that never returns

Use `-> never` when control cannot return to the caller. Here the error
arm ends the process. Only the successful arm supplies an integer.

```jihoop run
import std.input { parse_int }
import std.io { fatal }
import std.result { Err, Ok }

fn invalid() -> never { fatal("expected a whole number") }

fn number(text: str) -> i64 {
    match parse_int(text) {
        Ok(n) => n
        Err(_) => invalid()
    }
}

println(number("42"))
```

Try `"four"` instead. The program prints the error to standard error and
exits with status 1. Both `std.io.fatal` and `std.io.exit` have result type
`never`. Jihoop can infer it for `invalid` too. Use `fn(i64) -> never` for
a callback like `exit`. A native `c_callback` can also carry a type such
as `cfn(i64) -> never`. The type `never` is only for function results.
Use a plain `fn` without a result contract. The compiler checks the
absence of a returning path from the body itself.

The compiler rejects a reachable return, a path to the end of the body
or an early return through `?` in a `-> never` function. Both `loop` and
`while true` qualify if no `break` targets them. In an `if` or `match`, only paths
that reach the end of the expression have to agree on a value.

In a declared `-> never` body, the compiler also rejects statements after
a terminating path in the same block. In ordinary blocks it diagnoses
statements after `return`, `break`, `continue` and calls with an explicit
`-> never` signature. Older fallback statements after calls with an
inferred `never` result can still compile.

### Pass a calculation to another function

`Some(21)` holds a number. `map` takes it out, applies `fn n => n * 2`
and puts the result back. `value_or(0)` gives us the number to print.

```jihoop run
import std.option { Some, map, value_or }

let answer = Some(21) |> map(fn n => n * 2) |> value_or(0)
println(answer)
```

Try `fn n => n + 1` instead. You should see `22`. The `|>` operator
passes the value on the left as the first ordinary argument by default.
An empty input needs a type here. Try `None |> map(i64, fn n => n * 2)`
after adding `None` to the import list.

- The caller supplies the parameter type. Without that context, write
  `let twice = fn(n: i64) => n * 2` or name a generic function with
  `fn twice(n) = n * 2`. Use `fn(a, b) => a + b` for two parameters.
- To use a local value, try `let factor = 2` above the calculation and
  `map(fn n => n * factor)`. The compiler passes a read-only copy of
  `factor` as an extra argument. This works with `comptime` callbacks
  such as those in `map`, `find` and `fold`. They call the function directly
  and need no heap allocation.
- A copy of an array includes its elements. A pointer or slice still
  refers to the same storage. A callback cannot reassign the captured
  binding. If you need to update a total, use the accumulator in `fold`.
- A function stored in a runtime function pointer can use constants,
  named functions and its own arguments. To keep a local value from
  an enclosing call, give the function a closure type.

### Leave arguments open

Use an unbound `_` for each argument you want to supply later. The
result is a function whose inputs follow the underscores from left to
right.

```jihoop run
import std.option { Some, map, value_or }

fn add(a: i64, b: i64) = a + b
let suffix = add(40, _)
println(suffix(2), add(_, _)(20, 22))
println(Some(40) |> map(add(_, 2)) |> value_or(0))
```

This prints `42 42` and then `42`. In `40 |> add(_, 2)` the pipeline
fills the slot immediately. In `Some(40) |> map(add(_, 2))` the nested
call creates a callback and the pipeline supplies the first argument
of `map`. The spread slot `.._` belongs only to a pipeline stage.

Jihoop evaluates the fixed arguments once, from left to right, when
creating the function. In `let f = add(next(), _)`, even if you call
`f` twice, `next()` runs once. A bare scalar literal such as `2` can
go directly into the function code. Saving a local or a call result
uses a closure whose capacity Jihoop infers. You can also give it a
type such as `fn[1](i64) -> i64`.

Stored closures copy arrays and cannot save pointers or slices. A
partial call supplied directly to a `comptime` callback can borrow a
slice for that call. Use this syntax with named Jihoop functions that
take ordinary arguments. For a borrowed closure parameter or a target
that itself takes a `comptime` callback, write a function expression.
An existing name `_` keeps its value. Wildcards in patterns stay local
to their patterns.

### Take an argument apart in a function expression

A pattern can name the parts of one argument. Give the type of the
whole argument after the pattern.

```jihoop run
struct Point { x: i64, y: i64 }
let sum = fn([x, y]: [2]i64) => x + y
let product = fn({ x, y }: Point) => x * y
println(sum([20, 22]), product(Point { x: 6, y: 7 }))
```

This prints `42 42`. The caller evaluates each argument once. The names
are read-only inside the function. Use `pair @ [x, y]` to keep the
original array too.

When the caller supplies the type, write `fn([x, y]) => x + y`.
For one array or record pattern, you can also write `fn [x, y] => x + y`
or `fn { x, y } => x * y`. Every possible input must match.
For example, `[head, ..]` needs a nonempty input. For a slice that
could be empty, take `xs` and use `if let [head, ..] = xs` in the body.

### Return a closure

Choose a calculation at runtime and keep it after `offset` returns.
Both alternatives copy `origin` when you create the closure.

```jihoop run
fn offset(origin: i64, backwards: bool) -> fn[1](i64) -> i64 {
    if backwards { fn n => origin - n } else { fn n => origin + n }
}

let add = offset(40, false)
let subtract = offset(40, true)
println(add(2), subtract(2))
```

This prints `42 38`. Try [the full example](../examples/closures.jhp)
with `jihoop run examples/closures.jhp -- back`. It passes the chosen
closure to a second function that applies it to an array.

- The `1` in `fn[1](i64) -> i64` reserves one 64-bit word for captures.
  Give the closure type on a binding, parameter, field or result.
  Each distinct local takes its size rounded up to whole words, even
  when the body reads it twice. Reading a field copies the whole record.
- A closure owns a read-only copy of those values. Later assignments
  to the original variables leave the copy unchanged. A closure can
  capture another `fn[N]` value or a plain Jihoop function pointer.
  A pointer, slice, `str` or aggregate containing addresses could keep
  a reference to expired storage, so the compiler rejects those captures.
- `fn[N]` occupies `8 * (N + 1)` bytes, including the code address.
  Unused words are zero. It needs no heap allocation. The capacity is
  part of the type, so both branches can reserve the larger amount.
- Call a closure with parentheses. It has no equality comparison or
  implicit conversion to a plain `fn` or `cfn` pointer. The compiler must
  prove that the closure has a code address. It rejects calls through a
  closure from `zeroed`. It can follow a known closure through copies
  and direct calls. Call a named function when you need its contract.

### Borrow a local for one call

Here `change` calls `read` twice. In between, it updates an array
element through a pointer. Each call to `read` sees a fresh read-only
copy of the array, so the result is `[40, 42]`.

```jihoop run
fn change(entry: *i64, read: fn[&1]() -> i64) -> [2]i64 {
    let before = read()
    *entry += 2
    [before, read()]
}

var scores = [12, 14, 14]
println(change(&scores[1], fn() => scores[0] + scores[1] + scores[2]))
```

In [this example](../examples/borrowed_closures.jhp) the `1` counts
one borrowed binding, `scores`. Its three elements share one address.
The copy happens when `read` starts. Try replacing `fn[&1]` with
`fn[3]` to copy all three words when the function expression is
created. Both reads then give `40`.

- Reserve `fn[&N]` for a parameter and supply the function expression
  directly in the argument list. The receiving function can invoke it
  repeatedly. It cannot save, return, forward or capture it. Call the
  receiver by name and keep that call out of `defer`.
- Borrow only locals that contain no addresses. This includes arrays
  and records of plain data. A borrowed binding is read-only even when
  the caller declared it with `var`.
- Both closure kinds can take a pointer or slice of plain data or a
  `str` argument. They cannot take a pointer to another address or an
  aggregate containing addresses. Return plain data, a `fn[N]` value
  or a Jihoop function pointer. This keeps references to local storage
  from escaping through an indirect result or an output parameter.
  The compiler also rejects known addresses cast to integers in captures,
  results and writes through output parameters. Follow the
  [raw memory rules](safety.md#know-what-was-proved).

### Apply a function to each row

An earlier argument can supply the input type for a generic function
passed as a runtime function pointer. Here `rows` gives `H = 3`, `W = 2`
and `T = i64`. Each callback takes a slice of integers. Its result
determines `U`. The output has one element per row.

```jihoop run
import std.slice

fn map_rows(comptime H: i64, comptime W: i64, comptime T: type, comptime U: type,
    rows: [H][W]T, f: fn([]T) -> U) -> [H]U {
    [for row in rows => f(row)]
}

fn increasing(row) = row[0] < row[1]

let rows = [[1, 2], [4, 3], [5, 6]]
println(map_rows(rows, slice.sum))
println(rows |> map_rows(increasing))
```

`slice.sum` gives `[3, 7, 11]`. The second call checks whether the
numbers in each row increase and prints `[true, false, true]`.

### See what a search found

Each lamp has a name and a charge. `find` stops at the first lamp
that meets the condition. Each search gets the current value of `minimum`.
Try changing `[3, 8]` to `[2, 5]`.

```jihoop run
import std.slice { find }

struct Lamp { name: *u8, charge: i64 }

let lamps = [Lamp { name: "Oak", charge: 2 }, Lamp { name: "Pine", charge: 5 }]
for minimum in [3, 8] {
    println(lamps |> find(fn lamp => lamp.charge >= minimum))
}
```

The first search prints `Some(Lamp { name: Pine, charge: 5 })`.
The second prints `None`. You can see the difference between a missing
result and a lamp with no charge.

### Join fixed arrays

Write `..xs` inside an array literal to insert all the elements of `xs`.
The compiler adds up the lengths. The example prints `[7, 7, 9, 6, 8, 8]`.

```jihoop run
fn pad(comptime N: i64, xs: [N]i64) -> [N + 2]i64 =
    [xs[0], ..xs, xs[N - 1]]

let morning = [7, 9]
let evening = [6, 8]
println(pad([..morning, ..evening]))
```

Each expression runs once, from left to right. A later change to the
source leaves the elements already copied intact. A spread copies one
level, so spreading a matrix inserts whole rows. The same syntax accepts
SIMD vectors in lane order. The element type must fit the destination
without changing the storage layout.

When the destination has a fixed length, the last spread can use the
remaining space. In `packet`, the two ordinary elements leave three bytes
for `zeros()`. In `longer`, `packet` already supplies five bytes, so the
second call supplies two.

```jihoop run
fn zeros(comptime N: i64) -> [N]u8 = zeroed([N]u8)
fn grow(comptime N: i64, comptime T: type, xs: [N]T) -> [N + 1]T = [..xs, xs[0]]

let packet: [5]u8 = [1, ..zeros(), 255]
let longer: [8]u8 = [..packet, ..zeros(), 42]
let frame: [6]u8 = grow([1, ..zeros(), 255])
println(packet)
println(longer)
println(frame)
```

The result type of `frame` tells `grow` that `N` is 5 and `T` is `u8`.
Its argument therefore has room for three zeros. The last line prints
`[1, 0, 0, 0, 255, 1]`. The same rule works for nested rows and for
arrays inside records or constructors such as `Some([1, ..zeros()])`.
For a calculated input length such as `[N - 1]T`, supply the length
independently or let an earlier argument determine `N`.
Scalar payloads still supply their own type. If a function takes
`Option(T)`, use `Some(42u8)` to select a byte. `Some(42)` selects `i64`.

Each earlier spread must have a length of its own, and the remaining
length must be positive. For `[..zeros(), ..zeros()]`, give the first
call a type in a separate binding, such as `let prefix: [2]u8 = zeros()`.

See [three-point windows](../examples/array_spreads.jhp)
for a generic function that joins arrays of different lengths.

### Spread bounded array views

A slice of a fixed array can also supply elements. If every length is
known and the total is positive, the result is a fixed array like `tail`.

```jihoop run
let xs = [-2, 5, 0, 7]
let tail: [2]i64 = [..xs[2..]]
let pos = [for x in xs if x > 0 => x]
let joined = [0, ..pos, 42]
println(tail, joined)
println([for x in joined => x * 2])
```

`joined` prints as `[0, 5, 7, 42]`. The filter can keep anywhere from
zero to four values. Jihoop reserves six slots and exposes just the
filled prefix as a read-only local slice. A later spread or comprehension
can use that same capacity. A literal containing only empty views also
gives an empty slice.

Each spread copies its elements before the next expression runs.
Slice bounds are checked against the actual length. A variable length
cannot fill a fixed array or determine the width of a later `zeros()`.
Keep the result local. For an arbitrary slice parameter or a reassignable
slice binding, use a `for` loop.

For borrowed rows of plain values or strings, use a read-only element
type, as in `let joined: [][]i64 = [..rows[..k]]`. The copied rows still
refer to the original data. Use fixed arrays for raw pointers and
writable view elements. Verified functions require fixed results.

### Build an array with one expression

The `for` inside `[ ]` makes one element per step. Read the first line
as "for each n from 1 up to 4, put n times n in the array."

```jihoop run
let squares = [for n in 1..4 => n * n]
println(squares)
println([for n in squares => n + 1])
```

The output is `[1, 4, 9]` followed by `[2, 5, 10]`. Try starting at
`-2`, or use a variable from the surrounding code instead of `1` in
the second calculation. For an index, try
`[for i, x in squares => x + i]`. It gives `[1, 5, 11]`.

An array comprehension takes a fixed array, a bounded view of one, a SIMD
vector, text with a known byte bound or a nonempty range with compile-time
bounds. You can combine
integer literals, `const` names and fixed array lengths with `i64` arithmetic.
For example, an array of four readings has three differences between
consecutive readings.

```jihoop run
let xs = [7, 10, 12, 11]
println([for i in 0..xs.len - 1 => xs[i + 1] - xs[i]])
```

This prints `[3, 2, -1]`. The upper bound keeps `i + 1` inside the array.
Bind the array first, as above, so the bound only needs its length.
For a numeric bound that needs a function call or a branch, use
[`const` or `comptime`](#compile-time-execution). A number stored in a
local `let` or `var` cannot determine the array length.

Each expression runs once per element in order. A fixed result uses
the same layout as an array literal. In a verified integer function,
up to 64 iterations use the existing bounded loop checker.
See [a checked reversal](../examples/learn/reverse.jhp).

### Read part of an array

Slice the array in the `for` clause or save the slice with `let`. Its
backing array tells the compiler how much space to reserve even when
the number of elements depends on the input.

```jihoop run
let xs = [3, 7, 0, 9]
let tail: [3]i64 = [for x in xs[1..] => x]
let used = 3
let filled = xs[..used]
let kept = [for i, x in filled if x > 0 => [i, x]]
println(tail, kept)
```

This prints `[7, 0, 9] [[0, 3], [1, 7]]`. Indices start at zero in the
view. Jihoop evaluates the array and both endpoints once and checks
the range as usual. A `let` fixes the view's start and length. If the
array is mutable, a write to a later element is visible on its turn.

Without a filter, a known positive width gives a fixed array. As with
numeric ranges, the endpoints can combine literals, integer constants,
specialized lengths and the array's `.len` with `i64` arithmetic. For
example, `[for x in xs[1..xs.len - 1] => x]` gives the middle two
elements here. A `let` copy keeps the same bound. You can slice it
again and use its own `.len` in arithmetic when its length is exact.

An empty range, a runtime endpoint or a filter gives a read-only slice
of local storage. Use it inside the function. Verified functions
require a fixed result.

Each new slice must fit its parent's actual length. For example,
check `filled.len >= 2` before using `filled[..2]` for a two-element
result. See [a partially filled buffer](../examples/bounded_slices.jhp).

A slice read from a `var`, a field, a function parameter, a call result,
a captured binding or a runtime branch has no known capacity. Use a
`for` loop or a [slice operation](#count-and-combine-values) there.

### Pair elements at the same index

Separate inputs with commas inside one `for` to stop at the shortest
input. Here `weights` gives the result room for up to three elements,
even though the length of `scores` is unknown.

```jihoop run
fn show(scores: []i64) {
    let weights = [2, 1, 3]
    let points = [for score in scores, weight in weights => score * weight]
    println(points)
}
show([7, 8, 3, 9])
show([4])
```

The first call prints `[14, 8, 9]`. The last score has no weight. The
second call prints `[8]`. The result is a read-only local slice. At
least one input must have a known length or capacity. It can come
anywhere in the group. If all lengths are exact and positive and there
is no filter, the result is a fixed array, as in
[weighted scores](../examples/lockstep.jhp).

As in a [for loop](#read-several-sources-together), each group reads
its inputs once from left to right before matching any patterns.
An `if` guard or a `let` pattern on any input can skip the whole row.
The index in `[for i, x in xs, y in ys if x < y => i]` still refers
to the original position in both inputs.

Every index of the result of one group fits all the original inputs.
Jihoop can prove this for slice parameters and bounded local views.
Here the third input limits the result to three sums.

```jihoop run
fn show(xs: []i64, ys: []i64) {
    let sums = [for x in xs, y in ys, _ in [1, 2, 3] => x + y]
    for i, sum in sums { println(xs[i], ys[i], sum) }
}
show([2, 4, 6], [10, 20])
```

This prints `2 10 12` and `4 20 24`. A filter can shorten the result
further. Its positions still fit each input, but a skipped row changes
which items correspond. To keep the original position, collect
`[i, x + y]` with `for i, x in xs, y in ys`. A slice you reassign later
can have a different length. See [paired readings](../examples/paired_readings.jhp).

A small helper can choose which slice to read. Index the slice it
returns, since another input may be shorter.

```jihoop run
fn choose(a: []i64, b: []i64, first: bool) -> []i64 {
    if first { return a }
    b
}
fn show(a: []i64, b: []i64, first: bool) {
    let picked = choose(a, b, first)
    let adjusted = [for x in picked, delta in [1, 2, 3] => x + delta]
    for i, v in adjusted { println(picked[i], v) }
}
show([7], [10, 20], false)
```

This prints `10 11` and `20 22`. For a direct call Jihoop can follow
copies through each return. When every path forwards the same length,
even through a generic identity function, the caller keeps that length.
Here `choose` can return either input, so only the selected slice is
safe to index. The fixed array of adjustments still supplies the capacity.
For indirect calls, loops or lengths read through pointers, check the
index against the returned slice's `.len` if Jihoop needs more evidence.

### Combine several inputs

Repeat `for` to put the elements of several rows in one array. The
rightmost loop runs fastest. The inner input can use earlier bindings.

```jihoop run
let grid = [[3, 0, 7], [0, 5, 0]]
let flat: [6]i64 = [for row in grid for x in row => x]
let cells = [for i, row in grid
    for j, x in row if x != 0
    => [i, j, x]]
println(flat)
println(cells)
```

The first line prints `[3, 0, 7, 0, 5, 0]`. For rows of equal width,
multiply the input lengths to get the unfiltered result length.
The second line prints `[[0, 0, 3], [0, 2, 7], [1, 1, 5]]`. Each match
keeps its original row and column.

You can put `if`, `if let` or `for let` at any level. Each inner input runs
once for each combination that passed the earlier tests. If any clause
can skip an item, the result is a read-only slice. See
[array pairs](../examples/array_pairs.jhp) for a generic `flatten` and a
search for duplicate names.

You can also slice the input at any level. Each row can supply a
different number of values, including zero. Here the guard checks
each width before using it to slice that row.

```jihoop run
let rows = [[7, 8, 0], [0, 0, 0], [9, 10, 11]]
let widths = [2, 0, 3]
let flat = [for i, n in widths if 0 <= n && n <= rows[i].len
    for x in rows[i][..n] => x]
println(flat)
```

This prints `[7, 8, 9, 10, 11]`. If any input has a variable length,
the result is a read-only slice. Jihoop reserves enough space for
the maximum row widths and stores just the selected values in order.

To visit each pair once, start the second range just past the first
index. Here the four rows contribute three, two, one and zero pairs,
so the result has type `[6][2]i64`.

```jihoop run
fn pairs(comptime N: i64, comptime T: type, xs: [N]T) -> [N * (N - 1) / 2][2]T =
    [for i, x in xs for j in i + 1..N => [x, xs[j]]]

println(pairs([7, 8, 9, 10]))
```

With two `for` clauses, the second range can use the first range's value
or the index of a fixed array, a bounded view of one or a SIMD vector.
Use `0..i` for earlier positions. You can add or subtract fixed values
as in `i + 1..N`.
Each endpoint and the row length may change by at most one per row,
without overflow. A row can have length zero. Negative lengths and an
empty overall range are rejected. Filters can still leave an empty slice.

### Name an intermediate result

Put `let` after a source to calculate a value once for each element.
These time intervals give a fixed array of hours and minutes.

```jihoop run
let intervals = [[60, 135], [420, 462], [900, 1020]]
let durations: [3][2]i64 = [for interval in intervals
    let [start, stop] = interval
    let minutes = stop - start
    => [minutes / 60, minutes % 60]]
println(durations)
```

This prints `[[1, 15], [0, 42], [2, 0]]`. Each name is read-only from
the end of its initializer to the closing `]`. Later `for` sources,
`let` clauses and tests can use it. For example, add `if minutes >= 60`
before `=>` and remove the fixed type to get `[[1, 15], [2, 0]]`.

A `let` keeps one result per input. Its pattern must always match.
Use `if let` to skip a failed match. An earlier failed test also skips
all later initializers for that item.

### Pick the values you want

Put `if` before `=>` to keep only the values that pass a test. Here
only even numbers reach `n * n`. The second comprehension uses `if let`
to parse a number, then `if n > 0` to keep positive values.

```jihoop run
import std.input { parse_int, Ok }
import std.slice { sum }

let even_squares = [for n in 1..=6 if n % 2 == 0 => n * n]
let texts = ["14", "oops", "0", "-7", "28"]
let numbers = [for text in texts if let Ok(n) = parse_int(text) if n > 0 => n]
println(even_squares)
println(numbers, sum(numbers))
```

The first line prints `[4, 16, 36]`. The next prints `[14, 28] 42`.
You can repeat `if` and `if let` in any order. Each test runs once
when reached, from left to right. A failed test skips the remaining
tests and the result expression for that item. Here `"oops"` never
reaches `n > 0`. A name bound by `if let` is available to later tests
and the result expression until the closing `]`.

With a fixed input, `[for x in values let y = x + 1 => y * y]` gives a
fixed array. Writing `if let y = x + 1` there keeps every element and
still returns a read-only slice, like other filters.

Try changing `n > 0` to `n > 30`. If nothing passes, the result is
empty and `sum` returns zero.

Use the result as the input to another comprehension. Here a negative
number marks a missing reading. Remove the gaps first, then compare
neighboring valid readings.

```jihoop run
let readings = [8, -1, 4, 5, -2]
let valid = [for x in readings if x >= 0 => x]
let changes = [for i, x in valid if i > 0 => x - valid[i - 1]]
println(valid, changes)
```

This prints `[8, 4, 5] [-4, 1]`. The first comprehension finishes before
the second starts. The index `i` counts positions in `valid`, so the
first change is `4 - 8`. Each comprehension reserves its own space.

A single `for` without a filter preserves the input length. For example,
after `let doubled = [for x in valid => 2 * x]`, you can read `valid[i]`
inside `for i, y in doubled` and `doubled[i]` inside `for i, x in valid`.
Adding a filter to `doubled` can shorten it, so check the index again.

The result is a read-only slice (`[]i64` here) with the exact number
of matches. Its elements stay in order, in space reserved in the
current function. Use the slice there.
To return the matches, you can take a writable slice from your caller
and return `slice.retain(xs, fn n => n % 2 == 0)`. Verified array
comprehensions require one result per input, so leave the guard out.

### Count and combine values

Count the lanterns in three gardens. The first line adds the numbers.
The second counts gardens with more than two lanterns. The last starts
at `1` and multiplies by each number, giving `36`.

```jihoop run
import std.slice { sum, count, fold }

let gardens = [1, 4, 9]
println(sum(gardens))
println(gardens |> count(fn n => n > 2))
println(gardens |> fold(1, fn(product, n) => product * n))
```

[`std.slice`](../lib/std/slice.jhp) takes arrays and slices. Its read-only
parameters borrow the elements for the call. The operations below keep
their original order and need no extra collection.

| Operation | Result on an empty slice |
| --- | --- |
| `sum(xs)` adds in the element type | Zero |
| `fold(xs, initial, step)` updates the running result | `initial` |
| `count(xs, test)` counts matches | `0` |
| `any(xs, test)` stops on the first match | `false` |
| `all(xs, test)` stops on the first failure | `true` |
| `find(xs, test)` returns the first match as `Some(value)` | `None` |

For a wider accumulator, try `fold(bytes, 0, fn(a, b) => a + (b as i64))`.
To keep only the matches in a writable array, use
`slice.retain(xs[..], fn n => n > 2)` with `import std.slice`. This moves
the matches to the front. Use the returned slice for the new length.
If the test writes through another view, `retain` keeps the value it
passed to the test. Changes to later elements are visible on their turn.

### Fold an iteration into one result

A `fold` expression can combine a slice of any length without building
another collection. This example prints `42 0` and then `6`.

```jihoop run
fn positives(xs: []i64) -> i64 {
    fold total = 0 for x in xs if x > 0 => total + x
}

let xs = [12, -4, 30]
println(positives(xs), positives(xs[..0]))
println(fold n = 0 for i in 0..4 for j in 0..i => n + 1)
```

Jihoop evaluates the initial value once, then the first group of
sources from left to right. These expressions see the surrounding
names. The accumulator is read-only in guards, nested sources and steps.
The expression after `=>` supplies its next value for each match.
If nothing matches, the result is the initial value. You can specify
its type, as in `fold total: i64 = 0`. Put parentheses around the
fold to apply another operation to its result.

Use the same indices, patterns, `for let` and comma-separated guards
as in a `for` statement. Arrays, SIMD vectors, slices and text can run
in lockstep (`for x in xs, y in ys`) up to the shortest length. Each
additional `for` starts a fresh iteration for every surviving outer
item. The [readings example](../examples/folds.jhp) shows both forms.
Use a statement loop for a custom iterator.

A view in the accumulator must stay valid across iterations. Borrow
the original row by index to keep a view of it. Calls to
`std.slice.fold` still work.

In a verified integer function, small fixed inputs can unroll
automatically. You can supply a bound with `for x in xs unroll 3 => n + 1`.
Every visit counts, including skipped items. To prove a fold for any
nonnegative length, give a loop invariant.

```jihoop run
verified fn visits(k: i64) -> i64
    requires k >= 0
    ensures result == k {
    fold n = 0 for i in 0..k invariant n == i => n + 1
}

println(visits(0), visits(1000))
```

The verifier checks `n == i` at entry and on every return to the loop
head. Each `for` can have its own invariants after the guard, optionally
followed by a measure such as `decreases k - i`. The accumulator and
index are in scope there. The current element and guard bindings only
exist after the test. If a guard can skip a step, try
`invariant 0 <= n <= i` as in the [alert counter](../examples/verified_folds.jhp).
Use `-O0` when exporting an inductive proof for independent replay.

### Keep a new slice

What if you only learn the length at runtime and want to keep the input?
[Pick the readings](../examples/learn/alerts.jhp) above an alarm threshold
with `filter`, then double each one with `transform`.

```jihoop run
import std.arena { arena, release }
import std.slice { filter, transform }

let mem = arena()
let readings = [2, 5, 1, 4]
let alarm = 3
let high = readings[..] |> filter(mem, fn n => n > alarm)
let scores = high |> transform(mem, fn n => n * 2)
println(scores)
println(readings)
release(mem)
```

The result is `[10, 8]` and the input still holds `[2, 5, 1, 4]`.
Try changing `alarm` to `5`. With no matches, `high.len` is zero and
`transform` never calls its function. Write `.len` without parentheses.

Each step creates a writable slice in the [arena](#records-and-memory)
`mem`. It reserves room for the input length, even when fewer items
match. The callback sees each input once in order. `transform` can
change the element type. Try `fn n => n > 4`. If an element contains
a pointer or view, copying it still shares the underlying data.
Finish using both slices before `release(mem)`. To return one, have
the caller pass in the arena.

## Tuples

Use a tuple to return several values together. Each position has its own
type. Read the first element with `.0`, the second with `.1`, and so on.

```jihoop run
fn classify(n: i64) -> (i64, bool) = (n, n > 0)

var pair = classify(42)
let original = pair
pair.0 += 1
println(original, pair.0, pair.1)
```

This prints `(42, true) 43 true`. Jihoop evaluates the elements from left
to right, copying each value before the next expression runs. Copies of
pointers and slices still share the underlying storage. Use `var` to update
an element. Nested projections work too, as in `rows[i].1.0`.

A tuple needs at least two elements. `(x)` groups an expression and `()`
as a function result means the function returns no value. Tuple types
match when the element types agree in order. A named record has its own
type even with the same layout. Tuples follow the alignment rules for
record fields. For example, `offset_of((u8, i64), 1)` is `8`.

### Spread a tuple

Write `..pair` inside a tuple to insert the elements of `pair` in order.

```jihoop run
let pair = (42, true)
let row = ("score", ..pair, 7)
println(row)
```

This prints `(score, 42, true, 7)`. Each spread evaluates its operand once
and copies its elements before the next expression runs. A spread opens
only the outer tuple, so a nested tuple stays one element. You can combine
several spreads or copy a single tuple with `(..pair)`. A destination
such as `(u8, bool, i16)` guides literals in `(..(255, true), -9)`.

In an integer contract, `ensures result == (..a, ..b)` checks the
components of both tuples in order. You can also compare against
their original values with `old((..a, ..b))`.

### Pass a tuple as arguments

Write `..pair` in a call to fill consecutive positional parameters.

```jihoop run
fn add(a: i64, b: i64) = a + b
fn score(start: i64, a: i64, b: i64, bonus: i64) = start + a + b + bonus
let pair = (20, 22)
println(add(..pair), score(1, ..pair, 2))
```

This prints `42 45`. Arguments run from left to right. Each spread reads
one tuple once, and nested tuples stay intact. You can mix several spreads
with other arguments in a function call, a constructor or `println`.
Parameter types guide literals in `f(..(255, true))`. An array in a tuple
is copied, so a `[]T` parameter borrows that copy. Put `xs[..]` in the
tuple to share the original storage. Write compile-time callbacks and
borrowed closures as separate arguments outside the spread.

### Take a tuple apart

Use `_` to ignore one element. A single unnamed `..` skips zero or more
consecutive elements. For example, `let (first, .., last) = (20, true, 22)`
binds `first` to `20` and `last` to `22`. Here `for let` skips rows whose
second element is `false`.

```jihoop run
let rows = [(20, true), (5, false), (22, true)]
let (first, _) = rows[0]
var total = 0
for let (n, true) in rows { total += n }
println(first, total)
```

This prints `20 42`. Tuple patterns also work inside other patterns, in
`match`, in `if let` and in function parameters. For example,
`fn sum((x, y): (i64, i64)) = x + y` takes one tuple argument. A test
such as `row is (_, true)` returns a Boolean and introduces no names.

With two existing writable locals, `(a, b) = (b, a)` swaps their values.
Jihoop finishes evaluating the right side before assigning to either name.

### Check a tuple result

Use the same positions and literals in an integer contract. This function
orders two values and promises to retain both, including duplicates.

```jihoop run
verified fn ordered(a: i64, b: i64) -> (i64, i64)
    ensures result.0 <= result.1
    ensures result == (a, b) || result == (b, a)
= if a <= b { (a, b) } else { (b, a) }

println(ordered(42, 7))
```

This prints `(7, 42)`. Tuples in integer contracts follow the same
signed-word layout rules as records. If `p` has type `(i64, [3]i64)`,
`Fin(p.1.len)` bounds an index into its second component.
See [ranked pairs](../examples/ranked_pairs.jhp) for an array of tuples.

## Records and memory

```jihoop run
import "@std/io.jhp" { print_int, println }

struct Point { x: i64, y: i64 }

fn move_right(p: *Point) { p.x += 1 }

fn main() {
    var p = Point { x: 20, y: 0 }
    let old = p
    move_right(&p)
    print_int(old.x + p.x + 1)
    println("")
}
```

When a local or parameter has the field's name, write it once.
`Point { x, y }` means `Point { x: x, y: y }`. You can mix the two forms,
as in `Point { x, y: 0 }`.

List the fields in any order, separated by commas or newlines. Each
field can appear only once. Jihoop evaluates the expressions from left
to right, copying each value before evaluating the next. Bind the
literal with `var` to update a field or take its address.

To change a few fields in a copy, put `..base` last. It supplies every
field you left out. Here the new point keeps its height.

```jihoop run
struct Point { x: i64, y: i64 }
let start = Point { x: 20, y: 7 }
let next = Point { x: start.x + 1, ..start }
println(start.x, next.x, next.y)
```

This prints `20 21 7`. Jihoop evaluates the base once, after the explicit
fields. It must have the same record type, including type arguments.
The usual field visibility rules apply to the whole literal. Unions
still take exactly one explicit field.

For a generic record, you can leave out the type arguments. The
following two pairs have the same type.

```jihoop run
struct Pair(T, U) { first: T, second: U }
let a = Pair { first: 40, second: 2u8 }
let b: Pair(i64, u8) = Pair { first: 40, second: 2 }
println(a == b, b.second + 254)
```

This prints `true 0`. The suffix in `a` and the annotation on `b` make
both second fields bytes. A function parameter, a declared return type
or a trailing `..base` can also supply the record type. Otherwise,
Jihoop infers each type argument from the first field that determines
it, in the order you write them. If a parameter is still unknown, for
example because its only use is a null pointer, give the type arguments
explicitly, as in `Pair(i64, *u8) { first: 40, second: null }`.

Use [`private` fields](modules.md#publish-an-interface) to keep a
record or union member inside its defining module. For a complete
example, see [module signatures](modules.md#module-signatures).

### Bind several fields at once

Put the fields inside braces after `let` or `var`. Write `x` to keep a
field's name, `y: height` to choose a new one and `..` at the end to
skip any fields you haven't named.

```jihoop run
struct Point { x: i64, y: i64 }
struct Label { at: Point, text: str }
let label = Label { at: Point { x: 40, y: 2 }, text: "home" }
let { at: { x, y: height }, .. } = label
println(x + height)
```

This prints `42`. The right side runs once, before any new name is in
scope. Each name binds a copy, so changing `x` in
`var { x, y } = label.at` leaves `label.at` alone. As with other copies,
pointers still refer to the same storage. Write `y: _` to ignore one
field or `let { x, y }: Point = label.at` to specify the record type.
Use `..` for fields you cannot access. Unions have no record pattern.

### Assign several locals at once

Use a bracket or brace pattern with `=` to update existing `var` locals.
You can swap two values without naming a temporary.

```jihoop run
struct Point { x: i64, y: i64 }
var x = 0
var y = 0
{ x, y } = Point { x: 20, y: 22 }
[x, y] = [y, x]
println(x, y)
```

This prints `22 20`. Jihoop evaluates the right side once and reads all
the selected values before writing any of them. If `?` or `return` exits
early, the assignment makes no writes. Effects of evaluating the right
side still happen.

Each target must be a distinct mutable local. You can nest patterns
as in `[a, [b, c]] = rows`, rename fields with `{ x: width, .. } = point`
or skip values with `_`. The pattern must always match. For slices,
establish the length first or use `if let` to handle a mismatch. Use
individual assignments for fields, indexed elements and pointer stores.
Like other assignments, this form is a statement or a `match` arm.

### Layout and pointers

`zeroed(T)` returns a value whose bytes are zero. A record lays its fields
out in declaration order with natural alignment. `size_of(T)` and
`align_of(T)` produce byte counts. The dot operator follows a pointer to
a record automatically. `&place` takes the address of a writable place.
`*p` reads or writes through a pointer, `p[i]` indexes it, and `p + n`
advances by `n` elements.

A string literal can supply [text](#compare-and-slice-text) or a
zero-terminated `*u8`. Treat its bytes as read-only. Source
text may contain UTF-8 inside strings. Escapes include `\n`, `\r`, `\t`,
`\0`, `\\`, `\"`, `\'` and `\xNN`. A pair of backticks delimits a raw string
that preserves newlines and backslashes. The next backtick ends it.
The helpers in [io.jhp](../lib/std/io.jhp) stop at the first zero byte.

**Pointer lifetimes.** Jihoop tracks known allocations, releases, aliases
and byte extents across ordinary code. [Require a proof](safety.md) to
check every function in a module or file. For raw memory, maintain
alignment and bounds and only write through pointers to writable storage.
A local's address expires when the function returns. The compiler uses
[arena.jhp](../lib/std/arena.jhp) for longer-lived data. `arena()` creates an
arena, `alloc(a, n)` reserves zeroed bytes and `release(a)` frees every
mapping in the arena. Pointers use 8 bytes on all native targets and
4 bytes on wasm32.

Use `alloc_one(Node, a)` for one zero-filled record in an arena, or
`alloc_array(*Node, a, n)` for `n` null pointers. The result types are
`*Node` and `**Node`. The array helper checks the element count against
the 1 GiB allocation limit before multiplying by the target's element size.
A zero count is valid. Resetting or releasing `a` invalidates both results.
Use `alloc_slice(Node, a, n)` to keep the count in a writable `[var]Node`
with checked subscripts. Its elements have the same arena lifetime.
See [allocation bounds](safety.md) for the proof rules.
To move its blocks to another arena, call `absorb(dst, a)`. Existing
pointers now depend on `dst`. Both handles still need a release.

For a growing array, start with a null pointer `data` and zero capacity
`cap`. Call `reserve_array(a, &data, len, &cap, need)` with the total number
of slots required. Growth rounds up to a power of two, copies the first
`len` elements and clears the remaining slots. It updates the pointer and
capacity in place. Reacquire pointers to elements after growth. Use
`copy_array(dst, src, n)` to copy `n` elements of the same type in increasing
index order. Both ranges must have room for all `n` elements.

## Fixed arrays and unions

`[4]f32` stores four consecutive values, aligned like one `f32`. A length
must be a positive `i64` known at compile time. Combine integer literals
and named constants with arithmetic, bitwise operators and parentheses.
The input and output types below both depend on `WIDTH`.

```jihoop run
fn with_border(row: [WIDTH]i64) -> [WIDTH + 2]i64 {
    var result = zeroed([WIDTH + 2]i64)
    for i, x in row { result[i + 1] = x }
    result
}

const WIDTH = 2 + 2
println(with_border([1, 2, 3, 4]))
```

This prints `[0, 1, 2, 3, 4, 0]`. Fields, function signatures and typed
constants can use earlier, later or imported `i64` constants. Each
initializer they depend on must itself use integer expressions of this
form. Jihoop reads those types before checking function bodies and
laying out records, so calls and `size_of` are unavailable and signed
overflow is an error. Inside a function, a length may also refer to a
`const` computed by a call. Length expressions use constant names even
when a local has the same name. Closure capacities such as
`fn[WIDTH - 1](i64) -> i64` follow the same rules.

`[2][3]i16` stores two rows of three integers. Use `zeroed([4]f32)`
or list all elements, as in `var a: [3]i16 = [-1, 0, 1]`. Assignment and
array parameters copy the array. Pass `&a` to a `*[3]i16` parameter to share it.
Read `a.len` for the number of elements, here `3`.

In `let codes = [0, 1, 65535u16]`, the last element sets the type to
`[3]u16` because both earlier literals fit. A variable or a suffixed
integer keeps its own type. A `u8` already fits an `i64` destination,
so `[250, 10u8]` gives `[2]i64`. Write `[250u8, 10]` for two bytes.

In `let pair: [2]u8 = [[7, 14], [28, 42]][1]`, the type describes one row.
Jihoop checks all four numbers as bytes and selects `[28, 42]`. You can
also write `([[7, 14], [28, 42]][1..])[0]` to take a slice and select its
first row. Indexing an existing array keeps the element type it already has.

Use a pattern to pick several elements in one step.

```jihoop run
let readings = [7, 20, 22, 9]
let [first, ..middle, last] = readings
let [a, b] = middle
println(first, a + b, last)
```

This prints `7 42 9`. The compiler knows that `middle` has type `[2]i64`.
Each binding gets a copy. Use `var` to change the copies. A pattern
with no `..` must cover every element. Use `_` to skip one element,
`..` to skip any number or `..name` to copy one or more into a fixed
array. A pattern can have one `..`, anywhere. These rules also apply
to SIMD lanes. You can nest patterns, as in
`let [[x, _], [_, y]] = [[10, 2], [7, 32]]`.

Indices are zero-based `i64` values. A literal outside the array is
a compile error. For a dynamic index the compiler must establish
`0 <= i < a.len` on every path to the access. This also applies to
`(*p)[i]` for an array pointer. `&a[0]` gives a raw element pointer. The compiler checks known
extents, but a raw pointer carries no runtime count.
Types and the entire virtual frame of one function each have a 1 MiB
limit. Use an arena and a pointer for large collections.

A `union` gives every field offset zero. Its size is the largest member
size rounded up to the strictest member alignment. Initialize exactly
one field in a literal. The remaining bytes start at zero. Writing a
member updates only its bytes. Reading a different member interprets
the shared bytes as the new type. There is no tag or validity check.
Use a sum type and `match` if the program must track the active variant.

Length parameters let a union give the same elements two different
shapes. The rows in this example determine all three arguments of
`Grid(2, 3, i64)`.

```jihoop run
union Grid(comptime H: i64, comptime W: i64, T) {
    rows: [H][W]T
    flat: [H * W]T
}

var grid = Grid { rows: [[1, 2, 3], [4, 5, 6]] }
grid.flat[4] = 9
println(grid.rows[1])
```

This prints `[4, 9, 6]`. Both fields start at the same byte. The product
`H * W` alone cannot determine both dimensions. If a function expects
`Grid(H, 2, i64)`, six elements in `flat` determine that `H` is 3. You
can also write `Grid(3, 2, i64) { flat: grid.flat }` explicitly. See
the [reshape example](../examples/reshape.jhp).

## Slices

A slice borrows part of an array or another slice. Use `a[lo..hi]` for
the half-open interval from `lo` up to but excluding `hi`. Either end
can be omitted. `a[..]` borrows the whole array. The two endpoints are
evaluated once, left to right. Both endpoints and indices are `i64`.
To include the last element at a given index, use `a[lo..=last]`.
For example, `a[..=1]` takes the first two elements. The last index
must be present and satisfy `0 <= last < a.len`. As with `a[lo..last + 1]`,
`lo == last + 1` gives an empty slice.
An invalid literal array range is a compile error. Dynamic ranges must
satisfy `0 <= lo <= hi <= length`. Indexing requires `0 <= i < s.len`.
The compiler requires both proofs even when the result is unused.

[This example](../examples/slices.jhp) prints `52`. The write through
`middle` also changes `xs[1]` to 22.

```jihoop run
import std.io { print_int, println }

fn sum(xs: []i64) -> i64 {
    var total = 0
    var i = 0
    while i < xs.len {
        total += xs[i]
        i += 1
    }
    total
}

fn main() {
    var xs = [10, 20, 30, 40]
    let middle = xs[1..3]
    middle[0] += 2
    print_int(sum(middle))
    println("")
}
```

A `let` array gives a read-only `[]T`. A writable array gives a
`[var]T`, which also passes to a `[]T` parameter. A subrange preserves
the same permissions. A `let` binding fixes the view itself. The view's
type controls element writes. Reading a pointer element still lets you
follow the pointer. Both views store a pointer and an aligned length in
16 bytes on all targets. Passing a slice copies those two words.

A slice pattern can check the length and take elements from either end.
For a `str`, the elements are bytes and the middle is another `str`.
This example prints `42 0`. The second input is too short, so the function
returns before reading either byte.

```jihoop run
fn trim(frame: str) -> str {
    let [open, ..word, close] = frame else { return "" }
    if open == '[' && close == ']' { word } else { "" }
}

println(trim("[42]"), trim("[").len)
```

`[a, b]` requires exactly two elements, `[]` matches an empty slice and
`[a, ..tail]` requires at least one element. Each `_` counts as one
element. Individual values are copies. A named rest borrows the original
storage, can be empty and keeps the permissions of the slice. For example,
`let [_, ..tail]: []i64 = xs` makes `tail` read-only even for a writable
input.

You can omit `else` when a previous length check, a `requires` clause or
a length-indexed type proves the shape. If the compiler cannot establish
the length, it reports `JH1048` by default. With `--runtime-checks`,
an unmatched pattern without `else` traps. The
[packet example](../examples/slice_patterns.jhp) checks the frame first
and passes its middle to a function that accepts `Vec(i64, 2)`.

Use `match` to cover several lengths at once. For example, `[]`, `[x]`
and `[first, ..middle, last]` cover every possible slice. You can combine
string literals and byte patterns on a `str`, `[]u8` or `[var]u8`.

```jihoop run
fn body(text: str) = match text {
    "" | "skip" => ""
    ['<', ..inside, '>'] => inside
    [_, ..] => text
}

println(body("<go>"), body("skip").len, body("ready"))
```

This prints `go 0 ready`. The last arm covers every remaining nonempty
string. A one-byte string has the same first and last byte, so `[.., 0]`
also covers `[0]`. The subject is evaluated once. A guard can still change
the underlying storage. If a guard might write, later arms read the updated
elements and the compiler keeps only coverage that survives such changes,
including checks on the original length.

Inside a pattern on `str`, `[]u8`, `[var]u8` or `[N]u8`, a nonempty
string literal matches its exact bytes. For example, `["JH", v, ..body]`
reads a version byte after the two-byte header. On `[2]str`, `["A", "B"]`
still matches two strings.

```jihoop run
fn path(s: str) = match s {
    ["GET " | "PUT ", ..p, " HTTP/1.1"] => p
    _ => "-"
}
println(path("GET /news HTTP/1.1"), path("PUT /42 HTTP/1.1"))
```

This prints `/news /42`. Alternatives in one position must have the same
byte length. To match prefixes of different lengths, write
`["GET ", ..p] | ["POST ", ..p]`. Count bytes after decoding escapes.
`"지"` takes three bytes and `"A\0"` takes two. Use `[]` for an empty
sequence. An alias such as `tag @ "A"` binds a single `u8`. For several
bytes, `tag @ "JH"` borrows a view or copies a fixed array, just like
a named rest.

Given `var a = [1, 2]` and `let b = [3]`, both `[a[..], b[..]]` and
`[b[..], a[..]]` hold two read-only `[]i64` views. Changes through `a`
stay visible. Mixing a `str` and a `[]u8` in an array gives two byte
slices, preserving the length of each.

With `let grid = [[1, 2], [3, 4]]`, the expression
`[for i in 0..2 => grid[i][..]]` gives a separate view of each row.
`let copy = grid[i]` instead copies a complete row. Take a view of
the original row if later updates should be visible.

You can pass `xs` directly to a parameter declared as `[]T`. This borrows
the storage just like `xs[..]`. Later arguments can still change its
elements through another reference. The caller must keep the array alive
while any resulting view is in use. A parameter declared as `[var]T`
always requires an explicit writable view. A plain generic parameter `T`
still takes the whole array by value.

If you plan to **return a slice**, write `fn tail(xs: []i64) = xs[1..]`.
Then `tail([1, 2, 3])` borrows the caller's array. With `fn tail(xs)`,
the parameter would be a private copy. Its storage goes away at return.
Jihoop reports `JH1035` for a view of that copy or a local array.
For a new array, return its elements together and slice the result in
the caller. The same lifetime rule applies to `str(bytes)`.

A comprehension also reuses the space for its loop variable. If you
see `JH1036` for `[for row in grid => row[..]]`, borrow `grid[i][..]`
by index as above. These checks follow copies, branches and direct
calls. If a fixed table holds slices, returning `table[i][j]` requires
every slice those indices can select to outlive the function.
In a one-element array, a write to `rows[i]` that passes the bounds
check always replaces `rows[0]`. Returning `rows[0]` then checks the new view.
Keep track of storage yourself across raw memory accesses,
indirect calls and foreign functions.

Use `slice_from(p, count)` for a writable range at a raw `*T`. The
compiler checks the byte count against the target limit and permits
null only at length zero. A writable view exposes its raw pointer as
`s.data`. You must supply aligned writable storage for all elements and
keep it alive. Never return a view into a local array or use a view after
its arena is released or reset. A view cannot track storage moved by a
growing collection. Reacquire it after growth.

To see what changed in 0.26.0, compare
`jihoop emit-core --runtime-checks -O0 examples/slices.jhp` with
`jihoop emit-core -O0 examples/slices.jhp`. The default output has
no `index` instructions. See [bounds proofs](safety.md#require-bounds-at-compile-time).

## Function pointers and SIMD

The [sample processor](../examples/samples.jhp) places the same four
samples in an array and a vector. It passes a function at runtime and
prints `21.0 42.0 63.0 84.0`.

```jihoop run
import std.io
import std.number

union Samples { values: [4]f32, lanes: f32x4 }

fn amplify(x: f32x4) -> f32x4 { x * f32x4(1.5) }

fn process(samples: [4]f32, filter: fn(f32x4) -> f32x4) -> [4]f32 {
    let input = Samples { values: samples }
    let output = Samples { lanes: filter(input.lanes) }
    output.values
}

fn main() {
    let result = process([14.0, 28.0, 42.0, 56.0], amplify)
    var i = 0
    while i < 4 {
        if i != 0 { io.print(" ") }
        number.print_f32(result[i])
        i += 1
    }
    io.println("")
}
```

A concrete function name or `&amplify` produces a typed function pointer.
`fn(f32x4) -> f32x4` fixes the parameter and result types. Omit the arrow
for a function returning no value. You can store a pointer in a record,
put it in an array, return it or call it with ordinary parentheses.
Check nullable pointers before calling them. A function pointer carries
no captured variables. Use [`cfn`](targets.md#calling-c-on-linux) for
a C calling convention on Linux, Jihoox, macOS or Windows.

| Lanes | Vector types |
| --- | --- |
| 16 | `i8x16`, `u8x16` |
| 8 | `i16x8`, `u16x8` |
| 4 | `i32x4`, `u32x4`, `f32x4` |
| 2 | `i64x2`, `u64x2`, `f64x2` |

A vector occupies 16 bytes with alignment 8. Supply one value to evaluate
it once and repeat it, or one value per lane in memory order. Index lanes
like array elements. `+`, `-` and `*` work lane by lane on matching vectors.
Integer lanes also support `&`, `|` and `^`. Float lanes support `/` and
`float_sqrt`. The [target notes](optimization.md) cover generated instructions.

What if the same operation applies to every sample?

```jihoop run
let samples = f32x4(14, 28, 42, 56)
let louder = samples * 1.5
println(louder)
println([for x in louder => x / 3])
```

A scalar on either side acts like a single-argument vector constructor.
`samples * 1.5` uses the same lane operations as `samples * f32x4(1.5)`.
The scalar runs once and must fit the lane type. The first line of output
is `[21.0, 42.0, 63.0, 84.0]`. The comprehension builds a fixed array.
You can use `for x in louder` and `louder.len` to visit or count the four
lanes. A vector does not provide a slice view.

## Compare and slice text

Give a move a score. Jihoop infers an array of five `str` values and
checks each command by its bytes. What happens if you replace `"slide"`
with `"Slide"` in the array?

```jihoop run
fn points(move) = match move {
    "jump" => 10,
    "turn" => 1,
    "slide" => 20,
    _ => 0
}

let moves = ["jump", "turn", "slide", "jump", "turn"]
var total = 0
for move in moves {
    total += points(move)
}
println(total)
```

The five moves score `42`. The change takes the score down to `22`.
An unrecognized command takes the `_` branch. When matching only string
literals, finish with an unguarded wildcard. Two spellings of the same bytes, like `"A"` and
`"\x41"`, count as the same pattern.

- `let name: str = "Ada"` gives you a read-only view of three bytes.
  Try `name == "Ada"`, `name.len` and `name[1..]`. The last expression
  is another `str` containing `"da"`. Slicing never copies the bytes.
- `str` measures **bytes**. `"☀".len` is `3`. Indexing and iteration give
  `u8` values. `==` and `!=` compare every byte, including zeros, with no
  case folding or Unicode normalization. `println("A\0B")` writes
  all three bytes and a newline.
- `str(bytes)` borrows a `u8` array or slice. Keep the underlying storage
  alive as long as you use the view. Edits to that storage are visible.
  Pass a `str` or a quote to a function expecting `[]u8` to read its
  bytes. For example, `let bytes: []u8 = "A\0B"` gives `[65, 0, 66]`.
  A byte slice compares with text by content. When a function returns
  `str` on one path and `[]u8` on another, it infers `[]u8` in either
  order. The result borrows the bytes and keeps the original length.
- A list of quotes such as `["Ada", "Lin"]` becomes `[2]str`. An
  untyped parameter in `fn size(s) = s.len` receives a `str` when
  you call `size("Ada")`. An inferred function result, an `if` or a
  `match` that chooses between quotes also keeps the length.
- Write `var name: str = "Ada"` for editable text. An unannotated
  `var name = "Ada"` keeps the C pointer type `*u8` and can later hold
  an arbitrary pointer. An immutable `let` or `const` that names a
  literal keeps its length for text operations. Indexing a known literal
  checks the bounds and lets you read the terminator at `name.len`.
  With `str` or `[]u8` the last readable byte is at `name.len - 1`.
  Raw pointer operations still require you to check the bounds.
- For a C interface, use `fn title() -> *u8 = "Game"` and
  `let args: [2]*u8 = ["one", "two"]`. A list ending in `null` also
  infers pointers. A `[]*u8` parameter accepts both `["git", "status"]`
  and `["git", "status"][..]`. If you already have an array of `str`,
  slicing it still produces `[]str`. A literal or an immutable choice of literals can fill
  a `*u8` parameter. A slice of text has no such guarantee.
- Two ordinary `*u8` pointers compare addresses. If `p` points to a
  readable NUL-terminated string, `str(p)` scans to the first zero.
  The compiler requires proof that `p` is non-null. Use a byte slice when you already have a length,
  as in `str(buffer[..n])` after reading `n` bytes.

## Building strings

[Make a greeting](../examples/learn/message.jhp) for each name. Change
`Ada` to `Jo` in the array. What will the second line print?

```jihoop run
import std.arena { arena, release }

fn greet(mem, name) = format(mem, f"Hello, {name}!")

let mem = arena()
let greetings = [for name in ["Ada", "Lin"] => greet(mem, name)]
println(greetings)
println(greetings[0] == "Hello, Ada!")
release(mem)
```

Each call to `format` stores new text in `mem`. You can compare, slice
and return that `str`. Use it before `release(mem)` or `reset_arena(mem)`.
The example prints `[Hello, Ada!, Hello, Lin!]` and `true`. Changing the
first name makes the second line `false`.

`format(mem, "answer", 42)` produces `"answer 42"`. It spaces and formats
the values exactly like `print` and preserves zero bytes in counted text.
Use `format(mem, f"{left}{right}")` to join two pieces without a space.
If you only need to display them, `print` needs no arena.

### Working with C strings and buffers

Use `std.bytes.has_prefix`, `has_suffix` and `compare` with NUL-terminated
strings. An empty prefix or suffix always matches. The sign of `compare`
gives lexicographic order by unsigned byte. `ascii_digit` and `ascii_lower`
only recognize ASCII digits and uppercase letters respectively.
`ascii_space` accepts a space or a byte from 9 through 13.
`equal_bytes(left, right, count)` compares a fixed number of bytes,
including any zeros. Both ranges must contain at least `count` bytes.
`copy_bytes(dst, src, count)` copies in increasing address order. If
`dst` starts inside `src`, later reads see earlier writes. For example,
`copy_bytes(p + 2, p, 4)` turns a writable buffer containing `abcdef`
into `ababab`. Both functions accept any byte alignment.

For slices, `std.bytes.copy_into(dst, src)` accepts a writable `[var]u8`
destination and a read-only `[]u8` source, including a `str`. It copies
all source bytes in the same forward order, including embedded zeros,
and leaves the remaining destination bytes alone. A short destination
returns `false` before the first write.

Use `std.bytes.move_within(data, to, from, count)` when an overlapping copy must preserve
the original source bytes. For example, shifting the first four bytes of
`abcdef` two places to the right produces `ababcd`. The length check and
the treatment of any unused destination bytes are the same as for `copy_into`.

```jihoop run
import std.bytes { copy_into }

var packet = [0u8, 0, 0, '!']
let source: str = "abc"
let replacement: str = "xyz"
println(copy_into(packet[..], source), str(packet[..]))
println(copy_into(packet[..2], replacement), str(packet[..]))
```

This prints `true abc!` followed by `false abc!`. The second destination
has space for just two bytes.

```jihoop run
import std.arena *
import std.io { println }

fn main() {
    let a = arena()
    let b = buffer(a)
    append_string(b, "score =")
    push(b, ' ')
    append_int(b, -42)
    println(as_c_string(b))
    release(a)
}
```

The program prints `score = -42`. `as_c_string` borrows the buffer until its
next mutation. It writes a trailing zero without changing `b.len`. Use
`append(b, data, count)` and `write_all(fd, b.data, b.len)` for binary data
that can contain zeros. To keep a copy, use `substring(a, b.data, b.len)`.

`int_string(a, value)` returns an arena-owned decimal string. For a local
temporary, pass the address of a `std.bytes.IntBuffer` to
`std.bytes.format_int` for a NUL-terminated pointer or
`std.bytes.format_int_text` for a `str`. Both results borrow the buffer
until its next use and handle the entire signed 64-bit range.

```jihoop run
import std.bytes { IntBuffer, format_int_text }

var digits = zeroed(IntBuffer)
let text = format_int_text(&digits, -42)
println(text, text.len)
```

This prints `-42 3`. The length counts the sign and digits.

## Inline assembly

A native `asm` expression names its input registers, gives a sequence of
instructions and optionally selects one result register. This x86-64
function doubles its argument.

```text
fn twice(n: i64) -> i64 {
    asm {
        in rax = n
        add rax, rax
        out rax
    }
}
```

The [AArch64 version](../examples/native/double.aarch64.jhp) uses
`in x1 = n`, `add x0, x1, x1` and `out x0`. Use a target-specific
[source file](targets.md) when building for both architectures.

- Each `in` takes an integer, boolean or pointer expression. The compiler
  evaluates and copies inputs once from left to right before loading the
  registers together. Each register can have one input.
- Separate instructions with newlines or semicolons. Explicit register
  reads require a preceding input or write. Use a final `out` for an
  `i64` result. Omitting it gives the block no value.
- The compiler treats every block as having side effects, including
  possible memory writes. The caller is responsible for addresses and
  the operating system's register conventions. Ordinary inline blocks
  have no labels, jumps, calls or stack manipulation.

| Target | Registers | Instructions |
| --- | --- | --- |
| x86-64 | `rax rcx rdx rdi rsi r8 r9 r10 r11` | `mov movzx xchg add sub imul and or xor shl sar neg not nop pause mfence rdtsc syscall ud2` |
| AArch64 | `x0` through `x12` | `mov add sub mul and orr eor lsl asr neg mvn ldr str ldar stlr nop yield svc brk` |

Use `syscall` on x86-64 Linux or Jihoox and `svc` on AArch64 Linux.
Operands default to 64 bits. Use `mov rax, [rdi]` or `ldr x0, [x1]` for a load,
and `mov [rdi], rax` or `str x0, [x1]` for a store. An immediate shift
count is in 0–63. AArch64 immediates accept an optional `#`. On x86-64
`syscall` overwrites `rcx` and `r11`. The block must define them again
before reading them. Inline assembly is unavailable in `comptime` and
on wasm32.

For an 8-bit or 16-bit x86-64 device register, use `movzx eax, byte [rcx]`
or `movzx eax, word [rcx]`. Both read only the requested width and
zero-extend the result to all of `rax`. Use `out rax` to return it.
For a store, bind the value to `rax` and use `mov [rcx], al` for its low
byte or `mov [rcx], ax` for its low 16 bits. Neither reads the destination.

On x86-64, use `mov eax, [rcx]` or `mov [rcx], eax` to access exactly
four bytes, for example a 32-bit device register. The load clears the
upper half of `rax`. The store writes its low 32 bits. Bind `rax` for
inputs and results. Use `mfence` to order memory reads and writes.

On x86-64, `xchg [rcx], rax` atomically replaces an aligned 64-bit word
with the value in `rax` and returns the previous word in `rax`. Both
registers need initial values. Use [`std.atomic.exchange`](../lib/std/atomic.jhp)
for the same operation in Jihoop code on x86-64.

`rdtsc` puts the high and low halves of the time-stamp counter in
`rdx` and `rax`. It does not serialize instruction execution. See the
[UEFI timing example](targets.md#x86-64-uefi) for how to combine the halves.

### x86-64 system instructions and entry points

The UEFI target also accepts `cli`, `sti`, `hlt`, `int n`, `lgdt [reg]`,
`lidt [reg]`, `ltr ax`, `invlpg [reg]`, `mov` to and from `cr0`, `cr2`,
`cr3` and `cr4`, `rdmsr` and `wrmsr`. Set `rcx` to the MSR number and
use `rdx:rax` for its high and low 32-bit halves.

For port I/O, bind the port number to `rdx` and any value to write to
`rax`. Reads zero-extend the result into `rax`. Choose the width that
matches the register.

| Width | Read | Write |
| --- | --- | --- |
| 8 bits | `inb al, dx` | `outb dx, al` |
| 16 bits | `inw ax, dx` | `outw dx, ax` |
| 32 bits | `inl eax, dx` | `outl dx, eax` |

```text
fn read_byte(port: u16) -> u8 {
    asm { in rdx = port; inb al, dx; out rax } as u8
}
```

Use `asm entry` for a hardware entry point that needs to save registers
before a function prologue. Evaluating it returns a `*u8` pointing to its
first instruction. The compiler skips the body during evaluation.

```text
fn switch_stack() -> *u8 {
    asm entry {
        mov [-4096], rsp
        mov rsp, [-4088]
        jmp [-4080]
    }
}
```

This example presumes an OS has mapped the last virtual page with a slot
for the old stack, a new stack pointer and a continuation address. The
entry receives all 16 integer registers directly, without `in` or `out`.
It can use `[base + displacement]` and `[displacement]` with signed
32-bit displacements, `push` (register, memory or signed 32-bit value),
`pop` (register), `cld`, `mov` from `ax` to `ds`, `es` or `ss`,
`fxsave64` and `fxrstor64` on aligned memory, and `call reg` or
`call [address]`. A callback received in `r8` can be invoked with
`call r8`. End the entry with `ret`, `retfq`, `iretq`, `jmp reg`,
`jmp [address]` or `ud2`.
The caller supplies a valid stack, alignment and saved state. A call to
a UEFI `c_callback` requires the x64 calling convention, including
32 bytes of home space. The compiler cannot verify this contract.

`import "@std/prelude.jhp" *` provides I/O and allocation on hosted targets.
On [x86-64 UEFI](targets.md#x86-64-uefi), use the firmware console and boot services.
The [Linux wrappers](../lib/libjihoop/linux.jhp) use the target's
[assembly routine](../lib/libjihoop/crt.jhp). Existing Linux calls to
`syscall(number, ...)` use the same routine, accepting up to six integer
or pointer arguments and filling missing words with zero. Wasm uses WASI.

## Sum types and patterns

```jihoop run
type Token = End | Number(i64) | Pair(i64, i64)

var total = 0
for token in [Number(19), Pair(20, 3), End, Number(4)] {
    match token {
        Number(n) => total += n
        Pair(a, b) => total += a + b
        End => break
    }
}
println(total)
```

The loop stops at `End`, so it prints `42`. Move `End` past `Number(4)` to
get `46`. Each arm can give a value, make one assignment or leave with
`return`, `break` or `continue`. Use braces for several statements.
An assignment has type `()`. Only arms that reach the end of the match
have to agree on a result type.

A constructor creates an ordinary value with a tag and enough inline space
for the largest payload. No allocation is implicit. Use explicit pointers
for recursive data as in [tree.jhp](../examples/tree.jhp).

A `match` evaluates the subject once. The compiler checks constructor
names, payload arity, duplicate bindings, result types and coverage. The
pattern `_` handles remaining constructors. A payload binding can also
be `_`. Nest constructor patterns to inspect a sum in a payload.
Constructors share the scope of their defining module. Use `opt.Some(n)`
in a pattern when you import the Option module as `opt`.

You can also match booleans and integers in ordinary code. For example,
`match ready { true => "go", false => "wait" }` covers both values.
For numbers, use literal patterns and a final `_` for the remaining values.

```jihoop run
fn label(n) = match n {
    0 => "none"
    1 => "one"
    _ => "many"
}
println(label(0), label(1), label(12))
```

The compiler checks that each literal fits the input type. Two spellings
of the same number (`1` and `0x01`) count as the same pattern. A byte
subject can also use a pattern like `'a'`.

### Match a range of integers

Use `lo..hi` to stop before `hi` or `lo..=hi` to include it. In this
ASCII classifier, `0..32` leaves out the space character and
`'0'..='9'` includes all ten digits.

```jihoop run
fn classify(b: u8) = match b {
    0..32 | 127 => "control"
    '0'..='9' => "digit"
    'A'..='Z' | 'a'..='z' => "letter"
    _ => "other"
}
println(classify(10), classify(' '), classify('9'), classify('J'))
```

This prints `control other digit letter`. Both endpoints must be literals
that fit the input type. The compiler rejects empty ranges like `4..4`,
while `4..=4` matches 4.

Each pattern must cover at least one value left by earlier unguarded
arms and earlier alternatives in the same arm.
For example, after `0..10` a later `5..15` handles 10 through 14.
Omit the final `_` when the unguarded patterns cover the entire type,
even for `i64` and `u64`.

### Test a pattern with `is`

Use `value is pattern` when you only need a `bool`. Jihoop evaluates
`value` once and checks the same patterns as a `match` arm.

```jihoop run
fn accepted(n: i64) -> bool = n is 1..=3 | 7
fn request(line: str) -> bool = line is ["GET " | "PUT ", ..]

println(accepted(7), accepted(4))
println(request("GET /"), request("POST /"))
let tag = 2
let row = [2, 42]
println(row is [^tag, _] && row[1] is 1..=100)
```

The first two lines both print `true false`. The last line prints `true`.
Here `^tag` checks an existing value and `_` ignores the second element.
You can also test constructors with `item is Some(_)` and record fields
with `point is { x: 0, .. }`. To bind a name, use `if let Some(x) = item`.

A single `|` separates pattern alternatives. Use `||` for separate tests,
as in `n is 0 || m is 1`. The operator has comparison precedence. To
compare its result, write `(n is 0) == flag`.

### Match an existing value

Use `^name` to compare with a value already in scope. In the first pattern
below, `^tag` checks the first byte and `text` names the remaining string.

```jihoop run
fn after(tag: u8, line: str) = match line {
    [^tag, ..text] => text
    _ => "-"
}
println(after('#', "#42"), after('#', "!42"))
let chosen = 7
for let [^chosen, score] in [[7, 20], [8, 99], [7, 22]] {
    println(score)
}
```

This prints `42 -`, then `20` and `22` on separate lines. A pin reads the
current value of a local, parameter or visible constant such as `^codes.OK`
when the test runs. Use an earlier binding for a call, field or subscript.
In `[x, ^x]` the pin uses the outer `x`. To compare the two elements with
each other, write `if let [x, y] = pair, x == y { ... }`.

Both values must have the same type. Pins use ordinary `==` on integers,
booleans, strings and comparable sums, structs and sequences. The compiler
treats each pin like a guard when checking coverage, even for a constant.
For example, `Some(^n | 0)` always handles `Some(0)`. Keep a fallback for
the other numbers.

### Add a guard to a match arm

A ticket costs seven credits. A group can buy one to six tickets.
Put `if` after a pattern to check the number before computing the price.

```jihoop run
import std.input { parse_int, Ok, Err }

fn price(text) = match parse_int(text) {
    Ok(n) if 1 <= n <= 6 => n * 7
    Ok(_) => 0
    Err(_) => -1
}

println(price("6"), price("9"), price("?"))
```

This prints `42 0 -1`. The guard runs only when the pattern matches.
For `"9"`, the guard is false, so the next arm handles the same `Ok(9)`.
For `"?"`, the parser returns an error and the guard never runs.

Use `if let` to match another value in a guard. Here only a `Buy` request
needs a number, so a cancellation skips the call to `parse_int`.

```jihoop run
import std.input { parse_int, Ok }

type Request = Buy(str) | Cancel

fn price(request: Request) = match request {
    Buy(text) if let Ok(n) = parse_int(text), 1 <= n <= 6 => n * 7
    Buy(_) => 0
    Cancel => -1
}

println(price(Buy("6")), price(Buy("9")), price(Buy("?")), price(Cancel))
```

This prints `42 0 0 -1`. Before `=>`, commas separate the guard's clauses.
Jihoop checks each `bool` expression or `let` pattern once, from left to
right. The first failure skips the remaining clauses and tries the next
arm. A successful `let` makes its names available to later clauses and
the body of this arm. In this example, both the quantity check and the
price calculation use `n`.

You can guard any pattern, including `_`. Only unguarded arms count
toward coverage. After an unguarded arm, repeating its pattern is an error.

### Share an arm across patterns

Use `|` to give several patterns the same guard and body. Add up the
positive travel times, whether the trip was on foot or by train.

```jihoop run
type Leg = Walk(i64) | Train(str, i64) | Cancelled

var minutes = 0
for leg in [Walk(20), Train("A", 22), Cancelled, Train("B", -1)] {
    match leg {
        Walk(n) | Train(_, n) if n > 0 => minutes += n
        _ => continue
    }
}
println(minutes)
```

The result is `42`. Each alternative binds `n` as an `i64`. The train
pattern ignores the line name. Alternatives must bind the same names
with the same types, even if the fields appear in a different order.
After a pattern matches, the guard runs once. If it fails, the next arm
gets a turn.

You can also group cases like `Red | Blue`, `1 | 3 | 5` or `"yes" | "y"`.
The compiler rejects duplicate literals within an arm. Keep a top-level
`_` in its own arm.

### Match nested values

Here each reading is optional. Choose the first available one, or use
zero if both are missing.

```jihoop run
import std.option { Option, Some, None }

fn first(pair: [2]Option(i64)) = match pair {
    [Some(x), ..] | [.., Some(x)] => x
    [None(), None()] => 0
}

println(first([Some(20), Some(22)]), first([None, Some(42)]), first([None, None]))
```

This prints `20 42 0`. The first matching alternative supplies `x`. When
both readings are present, the first one wins. Inside a pattern a bare
name binds a value. Write `None()` or a qualified name like `opt.None`
to test a constructor with no payload.

You can also match a struct, a vector or a constructor containing more
patterns, such as `Some({ point: [x, y], .. })`. The compiler checks which
combinations remain. For example, `[A(), A()]` and `[B(), B()]` leave out
both mixed pairs. Field order, binding names and equivalent placements of
`..` do not affect this check.

Inside a pattern, test flags with `true` or `false` and integers with
literals or ranges. Here a reading carries a validity flag, a quality
score and a value. Only valid readings with a score of at least 80 count.

```jihoop run
type Reading = Sample(bool, u8, i64) | Missing

fn accept(r: Reading) = match r {
    Sample(true, 80..=255, value) => value
    Sample(true, 0..80, _) | Sample(false, _, _) | Missing => 0
}

println(accept(Sample(true, 80, 42)), accept(Sample(false, 90, 7)))
```

This prints `42 0`. If you change `0..80` to `0..79`, the compiler reports
the missing case `Sample(true, 79, _)`. You can use the same tests in
`if let`, `while let`, comprehension filters and `let` with `else`. For
example, `let ['J', 'H', '0'..='9', ..body] = text else { return }`
checks three bytes before making the rest of the string available as `body`.

You can use `|` inside a constructor argument, a record field or a single
sequence element. Here a packet contains a turn and a version number.
Read the distance for either direction in versions 1 and 2.

```jihoop run
type Turn = Left(i64) | Right(i64)
type Message = Packet(Turn, u8) | End

fn distance(msg: Message) = match msg {
    Packet(Left(n) | Right(n), 1 | 2) => n
    _ => 0
}

println(distance(Packet(Left(20), 1)), distance(Packet(Right(22), 2)),
    distance(Packet(Right(10), 3)))
```

This prints `20 22 0`. The comma separates two independent choices.
Each side of the first `|` binds `n` as an `i64`. The second `|` tests the
version. The same rules apply in bindings, loops and comprehensions.
For example, `[0 | 1, value]` tests the first element and names the
second. Use `{ code: 1 | 2, .. }` to test a field.

Each alternative must handle some input left by earlier patterns.
When checking coverage, Jihoop considers up to 1,024 combinations in
one nested pattern. Split large groups into separate matches if needed.

### Name a matched value

Use `name @ pattern` to keep the value that matched a pattern. Here a
batch needs at least three readings and its first score must be in the
range 1 through 100.

```jihoop run
import std.option { Option, Some, None }

fn score(input: Option([]i64)) = match input {
    Some(batch @ [n @ 1..=100, ..]) if batch.len >= 3 => n
    _ => 0
}

let readings = [42, 22, 0]
println(score(Some(readings[..])), score(Some(readings[..1])), score(None))
```

This prints `42 0 0`. The guard sees the whole slice as `batch` and the
arm returns its first element as `n`. Naming a pattern leaves its coverage
unchanged. Use `other @ _` to name the remaining values. With alternatives,
bind the same names and types on each side, as in `n @ 1..4 | n @ 8..10`.

You can also name values in `let`, `var`, `if let`, `while let` and element
patterns in loops and comprehensions. In `var pair @ [x, y] = [20, 22]`,
changing `x` leaves `pair` intact. A copied slice still refers to the same
elements and keeps its original access permissions.

### Open a single case

Which score is the first to reach the minimum? Use `if let` to name
the value inside `Some` only when the search succeeds.

```jihoop run
import std.slice { find }
import std.option { Some }

let scores = [1, 4, 9]
for minimum in [3, 10] {
    if let Some(score) = scores |> find(fn n => n >= minimum) {
        println(score)
    } else {
        println("no score")
    }
}
```

The first search prints `4`. No score reaches 10, so the second search
prints `no score`. Change `10` to `9` and predict the next result.

- The expression after `=` runs once. A successful match makes `score`
  available to later conditions and the body. The `else` is optional.
  Use `match` to check every case.
- A pattern can contain nested fields, elements or constructors.
  For example, `if let Some([x, _]) = p { println(x) }` picks the first
  element of a pair. A type after the pattern describes the entire
  subject, as in `if let Some(n): Option(u8) = read() { println(n) }`.
- `while let` repeats the test before every iteration. With `read_int`
  and `Ok` from [`std.input`](api.md#read-a-number-or-a-line),
  `while let Ok(n) = read_int() { println(n) }` echoes integers up to
  the first invalid line or end of input. Use `match` for a distinct
  error message on invalid input.

Separate conditions in `if` or `while` with commas. Tests run from left
to right and stop at the first failure. Here the second number is parsed
only if the first one is positive.

```jihoop run
import std.input { parse_int, Ok }

fn add(a: str, b: str) {
    if let Ok(x) = parse_int(a), x > 0, let Ok(y) = parse_int(b) {
        x + y
    } else { 0 }
}
println(add("20", "22"), add("0", "oops"))
```

This prints `42 0`. Each condition keeps the usual operator precedence.
For instance, `let false = p && q` tests the result of `p && q`.

Use a simple binding to name an intermediate result, as in
`if let n: i64 = xs.len, n > 0 { println(xs[n - 1]) }`. In `if`, `while`
and guards on `for` statements and `match` arms, the name is read-only.
Include a boolean test or a pattern that can fail in the same chain.

In a condition on a sum, a bare name always tests a constructor.
For instance, `let None = item` tests the tag. A misspelled constructor
is an error. Use `let copy @ _ = item` to name the entire sum. A visible
constructor also remains a test if the value has the wrong type.

For a slice, `while let` can borrow a shorter view on each iteration.
The first call stops at zero and returns `42`. The second input is
empty, so the first test fails and the result is `0`.

```jihoop run
fn total(readings: []i64) {
    var remaining = readings
    var sum = 0
    while let [head, ..tail] = remaining, head != 0 {
        sum += head
        remaining = tail
    }
    sum
}

let readings = [20, 22, 0, 9]
println(total(readings), total(readings[..0]))
```

The update `remaining = tail` advances the loop. An invariant or
`decreases` clause sees the state before the tests, so it can use
`remaining` but cannot use `head` or `tail`. In a comprehension, repeat
`if` before each filter.

### Keep a binding after a successful match

Use `let … else` when a failed match should leave the current iteration
or function. Here `"oops"` skips the addition. The other lines contribute
20 and 22, so the program prints `42`.

```jihoop run
import std.input { parse_int, Ok }

var total = 0
for text in ["20", "oops", "22"] {
    let Ok(n) = parse_int(text) else { continue }
    total += n
}
println(total)
```

The initializer runs once. The new names become available after the `else`
block, which must exit with `return`, `break`, `continue` or a call that
never returns. An outer `n` still denotes its old value in the initializer
and the failure block. Use `var` for writable copies of the matched values.

You can combine constructors, record fields and array elements in one
pattern, as in `let Some({ point: [x, y], .. }) = entry else { return }`.
Any mismatch takes the same exit. Inside a pattern a bare name binds a
value, so write `Some(None())` or `Some(opt.None)` to test a nested
constructor with no payload. At the top level `let None = item else { return }`
tests the constructor directly. If a single pattern always matches, omit `else`.
For example, given `type Pair = Both(i64, i64)`, use `let Both(a, b) = p`.

Several patterns and tests can share one `else`. For example, compute
the distance between two positive numbers only when the second is larger.

```jihoop run
import std.input { parse_int, Ok }

fn span(a: str, b: str) {
    let Ok(x) = parse_int(a), x > 0,
        let Ok(y) = parse_int(b), y > x else { return 0 }
    y - x
}

println(span("4", "46"), span("6", "3"), span("?", "40"))
```

This prints `42 0 0`. Jihoop checks the clauses from left to right. A
failed pattern or false `bool` skips the rest and enters `else`. For
`"?"`, the second call to `parse_int` never runs. Each new name is
available to later clauses and after the statement. The `else` block
sees the names from before the first clause.

Start each new binding with `let` or `var`. A `var` makes only its own
bindings writable. The chain needs an `else` and at least one `bool` test
or a pattern that can fail. A simple binding can come first.

```jihoop run
fn last(xs: []i64) {
    let n = xs.len, n > 0 else { return -1 }
    xs[n - 1]
}
let values = [20, 42]
println(last(values), last(values[..0]))
```

This prints `42 -1`. The test establishes that the last index is valid.
You can also put a binding after the test, as in
`let n = xs.len, n > 0, var x = xs[n - 1] else { return -1 }`.
Here the empty slice takes the exit before the subscript runs.

### Bind the same names in several patterns

Use `|` between complete patterns. Either direction gives a distance.
For a `Wait` step, the function returns zero and the comprehension
skips the step.

```jihoop run
type Move = Left(i64) | Right(i64) | Wait

fn distance(step: Move) {
    let Left(n) | Right(n) = step else { return 0 }
    n
}

let steps = [Left(20), Wait, Right(22)]
println([for let Left(n) | Right(n) in steps => n], distance(Wait))
```

This prints `[20, 22] 0`. Each alternative must bind the same names with
the same types. Jihoop evaluates the input once and uses the first match.
In `if let Left(n) | Right(n) = step, n > 0 { … }`, a failed condition
ends the test without trying another pattern. The same rule applies to
`while let` and comprehension filters.

If `Move` had only `Left` and `Right`, the two patterns would cover every
value. You could then write `let Left(n) | Right(n) = step` without an
`else` or use `for Left(n) | Right(n) in steps { … }`. Use `var` for
writable copies.

## Compile-time execution

```jihoop run
import "@std/io.jhp" { print_int, println }

const SIX = 2 * 3

fn twice(n: i64) -> i64 { n + n }

fn main(argc: i64) {
    let base = comptime { twice(SIX) + 28 }
    print_int(base + twice(argc))
    println("")
}
```

The compiler evaluates `const` initializers and explicit `comptime`
expressions. Use parentheses or a block to include a whole calculation.
The example computes `base` as 40 and then reads `argc` at runtime.

Functions with contracts and [verified modules](modules.md) can use
compile-time results. Their constant expressions must call verified
functions directly. The compiler follows dependencies through ordinary
constants, imports and array lengths.

```jihoop run
fn columns(n: i64) -> i64 requires 0 <= n < 10 = n + 1
const WIDTH = columns(5)
const ROW = WIDTH * 2

fn cells() -> i64 ensures result == 12 = comptime ROW
println(cells())
```

This prints `12`. Remove the `requires` clause and `columns` becomes an
ordinary function. The compiler then rejects the use of `ROW` in `cells`
and names `WIDTH` as the source of the unchecked call. A signed `i64`
overflow or raw pointer cast used to compute a constant also prevents
its use in verified code. Unsigned arithmetic still wraps at its declared width.

To name a string, write `const HELLO = "Hello"`. A second name such as
`const GREETING = HELLO` refers to the same zero-terminated bytes. The
default type is `*u8`. Use `const HELLO: str = "Hello"` to keep the length
with the address. The compiler emits the literal once when used.

You can also name a whole list. With `const MOVES = ["jump", "turn", "slide"]`,
the type of `MOVES` is `[3]str`. A literal index selects another constant,
as in `const LAST = MOVES[2]`. Its byte count `LAST.len` is available at
compile time. Nested lists work the same way.

In ordinary `.jhp` code, a constant calculation can read a literal through
`str` or `[]u8`. You can index it, take a subview, match it or pass it to
a function that reads it. Use `str` to count bytes after an embedded zero.

```jihoop run
fn payload(text: str) {
    let [first, ..body, last] = text else { return 0 }
    if first == '[' && last == ']' { body.len } else { 0 }
}
const SIZE = payload("[A\0B]")
const WORD: str = "ABC"
println(SIZE, comptime WORD[1])
```

This prints `3 66`. The view excludes the trailing terminator. Keep the
view inside the calculation. Functions may borrow it as a direct argument
but cannot return it during constant evaluation. Verified code cannot
depend on these reads, including through another constant.

The same rules apply to a read-only slice of a fixed array whose elements
contain no addresses. Pass the array directly to a `[]T` parameter, slice a
`let` array or read the result of a filtered comprehension.

```jihoop run
fn total(xs: []i64) {
    var n = 0
    for x in xs { n += x }
    n
}
const ANSWER = comptime {
    let data = [20, 15, 22]
    total([for x in data if x >= 20 => x])
}
println(ANSWER)
```

This prints `42`. To slice an array inside a record or another array,
copy it to a local binding first. Writable slices and raw pointers remain
unavailable during constant evaluation.

The calculation supports local bindings, loops, recursive calls, matches,
fixed arrays, union fields, floating-point arithmetic and explicit vectors. You can read and write fields of local records, including
nested records. The following calculation returns a record by value.

```jihoop run
import "@std/io.jhp" { print_int, println }

struct Pair(A, B) { first: A, second: B }

const DATA = comptime {
    var p = Pair(i64, u8) { first: 39, second: 2 }
    p.first += 1
    p
}

fn main() {
    print_int(DATA.first + DATA.second as i64)
    println("")
}
```

The expression cannot read its enclosing function's runtime
locals. System calls, string addresses and memory operations through
pointers are unavailable. Runtime function addresses and indirect calls
are unavailable as well. The result must contain no pointer types.
Each evaluation has a budget of one million units for instructions,
frame slots and copied words, plus a call-depth limit of 128. Cyclic
dependencies between constants or unfinished function bodies are errors.

## Types and functions as compile-time arguments

```jihoop run
import "@std/io.jhp" { print_int, println }
import "@std/option.jhp" { Option, Some, map, value_or }

fn double(n: i64) -> i64 { n * 2 }

fn main() {
    let x: Option(i64) = Some(21)
    let answer = x |> map(double) |> value_or(0)
    print_int(answer)
    println("")
}
```

The declaration `type Option(T) = None | Some(T)` defines a family of sum
types. Records and sums can have several type parameters. Type applications
supply them in order, as in `Pair(i64, u8)`. `Some(21)` gives
`Option(i64)`. A payload-free constructor may use an expected type, as
in `let x: Option(i64) = None`, or a qualifier such as `Option(i64).None`.

In `[None, Some(42)]`, the second element tells the compiler what the
first one could contain. The same rule works across `if` branches, `match`
arms and returns in one function. For example, `if ready { None } else
{ Some(42) }` gives `Option(i64)`. If both branches give `None`, supply
the type yourself.

An empty branch also leaves the expected type available to a call in
another branch. Suppose `read()` returns `Option(T)`. In
`let n: i64 = value_or(if offline { None } else { read() }, 0u8)`,
`read()` can infer `T` as `i64` in either branch order.

A generic function can start with several parameters such as
`comptime T: type, comptime U: type`. You can supply a leading prefix of
the type arguments explicitly. For example, `map(i64, Some(21), double)`
leaves the output type to inference. The compiler uses ordinary arguments
in order, then the callback signatures in order. An expected
result type can fill remaining gaps.

Use a leading `comptime N: i64` to name a fixed array's length. For example,
one function can reverse arrays of different lengths and element types.

```jihoop run
fn reverse(comptime N: i64, comptime T: type, xs: [N]T) -> [N]T =
    [for i in 0..N => xs[N - 1 - i]]

let a = reverse([1, 2, 3])     // [3]i64
let b = reverse(u8, [7, 9])    // [2]u8
println(a, b)
```

The compiler infers each positive length from a fixed array type in an
argument, a callback signature or the expected result. Calls omit the
length, even when supplying `T` explicitly. Repeated occurrences of `N`
must agree. Slices, filtered comprehensions and SIMD vectors cannot
supply a length. Each specialization checks its own body and contracts,
and the length occupies no runtime argument.
In [proofs](symbolic.md), `get(xs, i)` can infer the length from
`xs: [4]i64`. The selector `get[4]` names the same instance explicitly.

The size can also be an expression. For example, four totals give
three differences. Their middle element is at index 1.

```jihoop run
fn differences(comptime N: i64, totals: [N + 1]i64) -> [N]i64 =
    [for i in 0..N => totals[i + 1] - totals[i]]

fn middle(comptime N: i64, comptime T: type, xs: [2 * N + 1]T) -> T = xs[N]

let changes = differences([1, 3, 6, 10])
println(changes, middle(changes))
```

This prints `[2, 3, 4] 3`. In `differences`, the compiler solves
`N + 1 = 4`. In `middle`, it solves `2 * N + 1 = 3`. Each solution must
be an exact positive integer. The compiler substitutes it back into
the original expression and checks every intermediate result for
overflow. A list of one or four elements cannot supply `N` for `middle`.

Two independent dimensions can determine two lengths together. For
example, `center` drops the same number of elements from each end.

```jihoop run
fn center(comptime N: i64, comptime M: i64, comptime T: type, xs: [N + M]T) -> [N - M]T =
    [for i in M..N => xs[i]]

let sample: [3]i64 = center([10, 20, 30, 40, 50, 60, 70])
println(sample)
```

This prints `[30, 40, 50]`. The input gives `N + M = 7` and the expected
result gives `N - M = 3`. This makes `N = 5` and `M = 2`. Without the
annotation on `sample`, the input alone leaves the lengths ambiguous.

Two argument types or two dimensions of a nested array can supply the
equations. For example, lengths 3 and 5 for `[N + M]T` and `[2 * N + M]T`
give `N = 2` and `M = 1`. Either expression can appear first in the
signature. A later argument can supply other lengths before the compiler
solves for the remaining pair.

Inference uses addition, subtraction and multiplication by known integers.
It solves for one length or for the same two unknowns in two independent
equations. Repeating `N + M` or doubling it gives no second constraint.
Larger systems, products of unknowns and expressions such as `N / 2`
need more information. All arithmetic must fit in `i64`, including the
products and both signs of the determinants used to solve a pair.
Each inferred length is a positive `i64` constant. Ordinary array size
limits apply. Closure capacities in signatures must already be concrete.

See [array dimensions](../examples/array_dimensions.jhp) for `append`
and `transpose`. Integer contracts can also use `N`, including `Fin(N)`
and `forall(i, 0, N, ...)`, within their usual proof limits. For a result
of type `[N + 1]i64`, `ensures result[N] == x` specifies its last element.
See [fixed-range quantifiers](symbolic.md#quantify-over-a-fixed-range)
for an example using `result[i + 1]`.

A struct can also have length parameters. The dimensions are part of
the type. A function taking `Matrix(H, W, T)` can infer both lengths and
the element type from its argument. The matrix stores only its rows.

```jihoop run
struct Matrix(comptime H: i64, comptime W: i64, T) { rows: [H][W]T }

fn area(comptime H: i64, comptime W: i64, comptime T: type, m: Matrix(H, W, T)) -> i64 = H * W

let a = Matrix(2, 3, i64) { rows: [[1, 2, 3], [4, 5, 6]] }
let b: Matrix(1, 2, u8) = Matrix { rows: [[7, 8]] }
let c = Matrix { rows: [[true, false]] }
println(area(a), area(b), area(c))
```

This prints `6 2 2`. In `a`, the arguments follow declaration order.
In `b`, the annotation supplies all three arguments. In `c`, Jihoop
infers `Matrix(1, 2, bool)` from the rows. A parameter of type
`Matrix(H, W, u8)` guides integer literals to `u8` while the lists
determine both dimensions. A trailing `..base` supplies the whole
struct type. Every field must agree with the final dimensions.

Length arguments use checked signature expressions even inside a
function. They range from 1 to 1,048,576, and the usual 1 MiB layout
limit still applies. Functions, structs, unions and sum types accept
length parameters.
The [matrix example](../examples/matrix.jhp) also shows how to swap
dimensions in a result type.

In a sum type, the length belongs to every variant, including one
without a payload.

```jihoop run
type Series(comptime N: i64) = Values([N]i64) | Totals([N + 1]i64) | Missing

fn width(comptime N: i64, data: Series(N)) = N
fn readings(ok: bool) = if ok { Values([2, 3, 4]) } else { Missing }

let sums = Totals([1, 3, 6, 10])
println(width(readings(false)), width(sums), width(Series(2).Missing))
```

This prints `3 3 2`. In `readings`, the three values determine the
length even when the function returns `Missing`. The four totals
determine the type `Series(3)` of `sums`. A later argument can supply
a length for `Missing`, as in the [daily readings example](../examples/series.jhp).
When using `?`, any error payload must still have the same type,
including its dimensions.

When a parameter has type `T` and the declared result contains `T`,
the expected result can guide a constructor, an array literal or another
call passed as that argument. The same rule applies in a pipeline.

```jihoop run
import std.result { Result, Ok, Err }

fn id(comptime T: type, x: T) -> T = x
fn one(comptime T: type, x: T) -> [1]T = [x]
fn zeros(comptime N: i64) -> [N]u8 = zeroed([N]u8)

let packet: Result([2]u8, str) = id(Ok([1, 2]))
let row: [5]u8 = id([1, ..zeros(), 255])
let rows: [1][3]u8 = [7, ..zeros()] |> one
println(packet, row, rows)
```

This prints `Ok([1, 2]) [1, 0, 0, 0, 255] [[7, 0, 0]]`. The result
of `one` tells the compiler that its input is a row of three bytes.
An explicit type argument or an already typed value still takes
precedence. An `i64` result alone leaves room for a `u8` input, and
a slice consumer can still borrow a fixed array.

With `let data: Result([3]u8, str) = try { id(Ok([1, ..zeros()]))? }`,
the three-byte success type determines the spread length. The enclosing
result supplies the missing error type. An explicit error still has to
match exactly, so `id(Err(1u8))?` cannot return an `i64` error.

In `None |> value_or(42)`, the fallback `42` makes the missing value an
`Option(i64)`. Likewise, `result_or(Err("sold out"), 0)` uses the error
for one type and the fallback for the other. The compiler checks all
arguments in their original order. A callback can also supply a type
missing from the payload. For example, if
`even` takes an `i64` and returns a `bool`, both `map(None, even)` and
`None |> map(even)` give `Option(bool)`. A bare `null` gives no type information.
Type-checking the body happens once for each concrete instance used.

In `let n: i64 = value_or(None, 255u8)`, the fallback selects `u8` and
the caller widens the result to `i64`. Arithmetic inside a generic
function still uses the selected width. To use `i64` inside the function,
pass it explicitly, as in `value_or(i64, None, 255u8)`.

The fallback also selects `u8` after an earlier `?`. For example, if
`x` has type `Option(i64)`, then `let prior = x?` followed by
`let n = value_or(None, 255u8)` still gives a byte. When `x` is
`Some(42)`, adding one to `n` gives 0.

Declare one or more `comptime` function parameters after the ordinary
parameters. In [map](../lib/std/option.jhp) the parameter
`comptime f: fn(T) -> U` can change the element type. Pass a function
expression, a partial call or a function name with a matching signature.
You can forward that name to another function taking a compile-time callback.

An expected result can also fill a gap in a generic callback's signature.
In `let total: Option(i64) = None |> map(slice.sum)`, the result tells
[`slice.sum`](../lib/std/slice.jhp) to return an `i64`. It takes a
slice of that same type, so the missing row has type `[]i64`. A callback
such as `fn twice(x) = x + x` does not declare that relationship. Give
the input type explicitly with `None |> map(i64, twice)`.

In the [fold example](../examples/callbacks.jhp), `fold` takes two callbacks,
`comptime success: fn(T) -> R` and `comptime failure: fn(E) -> R`.
`Ok(21) |> fold(twice, fallback)` calls `twice` and returns `42`.
`fold(Err(true), twice, fallback)` calls `fallback` and returns `7`.
Both calls share one specialization. The compiler uses the type arguments
and the identity of each callback in argument order. It emits direct calls
and passes no runtime arguments for the callbacks.

### Choose code by type

Give a type parameter a default when callers can leave it out entirely.
For example, `fn blank(comptime T: type = i64) -> T = zeroed(T)` returns
`0` for `blank()`. Writing `blank(bool)` or `let ready: bool = blank()`
gives `false`. Explicit arguments, values and a known result type take
priority. A default may use an earlier type parameter. When a named
callback or a lambda still needs an input type, the compiler can use the
enclosing call's result type or default. It keeps any type already
selected by the callback's own signature and defaults.

In `let n: i64 = (read()) + 1`, the annotation applies to the sum.
Parentheses around the call leave its type arguments alone. If `read`
defaults to `u8` and returns 255, both `read() + 1` and `(read()) + 1`
give 0. Write `read(i64) + 1` to get 256. Supply the type explicitly
when the call has no default or other way to infer it.

The same rule applies when an `if` or `match` supplies the byte.
In `let n: i64 = (if ready { read() } else { 0u8 }) + 1`, the selected
byte is incremented before the result widens. With the same `read` as
above, `n` is 0 when ready and 1 otherwise.

Prefix operators also use the operand's width. For the same byte,
`let n: i64 = -read()` gives 1 and `~read()` gives 0. To negate in
`i64`, write `-read(i64)` and the result is `-255`.

An `f32` or `u64` destination can still guide numeric literals, as in
`let rate: f32 = 1 + 0.25` or `let next: u64 = 18446744073709551615 + 1`.
This precision alone cannot supply a generic operand's type. Given
`fn quarter(comptime T: type = f64) -> T = 0.25`, the `1` in
`1 + quarter()` leaves the call at its default `f64`. In
`1f32 + quarter() + 1`, the first operand supplies `f32` to the call.
You can also write `1 + quarter(f32)`.

Inside the function, `if comptime T == bool { !x } else { x + 1 }`
chooses a block using the exact type of `T`. You can use `!=` too. The
compiler checks and emits the selected block for that specialization.
There is no type test at runtime. Test both cases because a call using
one type leaves the other block unchecked.

[Parsing an integer](api.md#read-a-number-or-a-line) uses this feature
to handle both a text view with a known length and a C string.

## Returning a value or an error

[Result](../lib/std/result.jhp) defines `type Result(T, E) = Ok(T) | Err(E)`.
An annotation on a variable, argument or function result can supply both
types. In isolation, `Ok(42)` leaves the error type unknown. Use a
qualified constructor such as `Result(i64, u8).Ok(42)` in that case.

```jihoop run
import "@std/io.jhp" { println }
import "@std/result.jhp" { Ok, Result, map_ok, result_or }

fn even(n: i64) -> bool { n % 2 == 0 }

fn main() {
    let parity: Result(bool, *u8) = Ok(42) |> map_ok(even)
    if result_or(parity, false) { println("42") }
}
```

Here `42` determines the input type `i64`, `even` returns `bool` and the
annotation supplies the missing error type `*u8`. The direct call
`map_ok(Ok(42), even)` works with the same annotation. Removing it
leaves the error type unknown. The callback runs only on a
success. Use `map_err` to transform an error, or `and_then` to call another
function that can fail with the same error type. Use `is_ok` and `is_err`
for a boolean test. `result_or` takes an eagerly evaluated fallback.
The [division example](../examples/result.jhp) handles both paths with
a match.

The next stage can also supply the missing type. Here `show` takes a
`Result(i64, *u8)`, so the successful input needs no error annotation.
The two lines print `42` and `sold out`.

```jihoop run
import std.result { Result, Ok, Err, map_ok }

fn twice(n: i64) = n * 2
fn show(item: Result(i64, *u8)) {
    match item { Ok(n) => println(n), Err(message) => println(message) }
}

Ok(21) |> map_ok(twice) |> show
Err("sold out") |> map_ok(twice) |> show
```

### Stop at the first missing value or error

A ticket costs seven credits. Before multiplying, check that enough
seats are available.

```jihoop run
import std.result { Ok, Err }

fn tickets(count) {
    if count < 1 { return Err("choose at least one seat") }
    if count > 6 { return Err("not enough seats") }
    Ok(count)
}

fn cost(count) = Ok(tickets(count)? * 7)

println(cost(6))
println(cost(0))
println(cost(8))
```

You get `Ok(42)`, `Err(choose at least one seat)` and `Err(not enough seats)`.
In `tickets(count)?` the call runs once. `Ok(n)` gives you `n`. An `Err`
immediately returns from `cost` with the same error, skipping the
multiplication. In `tickets`, `Ok(count)` supplies the success type and
the two `Err` returns supply the error type. `cost` inherits that error type.

The same operator works for `Option`. Use `Some(x? + y?)` inside an
option-returning function. If `x` is `None` the function returns `None`
without evaluating `y`. Chain operations such as `find(items, ready)?.name`
or `items |> find(ready)?`. A question mark exits the nearest `try` block
in the current function, or the function itself when there is no such
block. An anonymous callback starts a new function.

A left operand with a known type can also guide a call through `?`.
Suppose `rate(day)` returns `Option(T)` and `T` defaults to `f64`.
Both `1f32 + rate(day)?` and `1f32 + (day |> rate)?` use `f32`.
Writing `1 + rate(day)?` leaves the call at its default `f64`.

In `let n: i64 = last |> count?`, the annotation guides `count` just
as in `let n: i64 = count(last)?`. If `count` returns `Option(T)` and
its input leaves `T` unknown, both calls select `i64` even inside a
function that returns `Option(u8)`.

If `T` defaults to `u8`, both `let n = count(last)?` and
`let n = (count(last))?` keep that default, even in a function returning
`Option(i64)`. The function can return a different success type. With
`Result`, the error type must match, so it takes priority over a default.

When a function infers its result, an early `None` or `Err` after `?`
can wait for a later success. For example, this function returns
`Option(bool)`. If every return is `None`, the input to `?` supplies
the missing type.

```jihoop
import std.option { Option, Some, None }

fn positive(x: Option(i64)) {
    let n = x?
    if n == 0 { return None }
    Some(n > 0)
}

println(positive(Some(42)), positive(Some(0)), positive(None))
```

In a function returning `Result(bool, *u8)`, you can write
`let n = (if ready { Ok(42) } else { Ok(0) })?`. The two arms supply
`i64` and the function supplies the missing error type `*u8`.
An explicit `Err` in either arm must carry that exact error type.

The error type also guides literals. In a function returning
`Result(bool, str)`, `(if ready { Ok(42) } else { Err("offline") })?`
reads `"offline"` as a `str`. This works through `map_ok` too. For a
`u8` error, `Err(255)` fits and `Err(256)` is rejected. An explicit
suffix fixes the type, so `Err(255u8)` cannot propagate an `i64` error.

The two types can come from different places. Suppose `x` has type
`Result(u8, *u8)` and `count` returns `Result(T, E)`. In
`let n: i64 = count(x?)?`, the binding supplies `T` and the inner
`?` supplies `E` as `*u8`, even when the function's result is inferred.

Both the operand and the enclosing result must come from the
same sum declaration. Its only two constructors must be `Some(T)` and
`None`, or `Ok(T)` and `Err(E)`, in either order. The success type can
change. The error type must agree exactly. Use `map_err` first if you
need a conversion. The operator lowers to an ordinary tag test and return.
The separate proof notation `by ?` still reports an unfinished goal.

### Keep a failure local

Use `try` to give one expression its own result. Here each row can fail
independently, so a bad quantity still leaves the next row to process.

```jihoop run
import std.input { parse_int }

let rows: [3][2]str = [["6", "7"], ["?", "8"], ["5", "4"]]
for [count, price] in rows {
    let total = try { parse_int(count)? * parse_int(price)? }
    println(total)
}
```

This prints `Ok(42)`, `Err(InvalidInteger)` and `Ok(20)`. On the second
row the first `?` ends the block before the second call. On success the
last expression becomes the payload of `Ok` or `Some`. The first `?`
determines the sum family and error type. An annotation such as
`let n: Option(u8) = try { 42 }` can supply the type on its own.

Nested blocks handle their own failures. Write `try { ... }?` to pass
the result on to the next enclosing scope. A `defer` inside the block runs
on both exits. A `return` still exits the function, and `break` and
`continue` still target the surrounding loop.

An error can share a length parameter with the success value. Here
`add_total` adds a third number and keeps all four error bytes.

```jihoop run
type Block(comptime N: i64, comptime M: i64) = Ok([N]i64) | Err([N + M]u8)

fn add_total(x: Block(2, 2)) = try {
    let [a, b] = x?
    [a, b, a + b]
}

let totals: Block(3, 1) = add_total(Ok([20, 22]))
println(totals, add_total(Err([1, 2, 3, 4])))
```

This prints `Ok([20, 22, 42]) Err([1, 2, 3, 4])`. The final array in
`try` sets `N` to 3. The error from `x?` still has type `[4]u8`, so
`N + M = 4` gives `M = 1`. The same rule applies to `?` in a function.

### Recover with a fallback

Add `catch` to get the value directly. Only a failed `?` runs the fallback.
Here `parse_int` returns a `Result` and `percent` returns an `Option`.

```jihoop run
import std.input { parse_int }
import std.option { Option, Some, None }

fn percent(n: i64) -> Option(u8) = if 0 <= n <= 100 { Some(n as u8) } else { None }
fn progress(text: str) -> u8 = try { percent(parse_int(text)?)? } catch { 50 }

println(progress("0"), progress("42"), progress("-1"), progress("unknown"))
```

This prints `0 42 50 50`. An unnamed handler ignores the reason for
failure, so it can handle both `None` and `Err`. If every failure carries
the same type of error, use `catch problem { ... }` to read it. In that
case an earlier `?` can supply the error type for a later one, even
when they use different sum declarations. The
[complete example](../examples/try_catch.jhp) reports the first error
from two inputs.

The handler runs after the inner block's deferred calls. It can see
outer names and its own error binding. A `?` in the handler goes to the
next enclosing `try` or function.
