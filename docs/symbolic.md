# Symbolic integer verification

A `verified fn` with `i64` parameters and an `i64` return value gets a
symbolic check before optimization. The compiler follows each branch
with constraints on the inputs. The check covers all signed 64-bit
values that satisfy the preconditions. It needs no external solver.

Mark a function with a contract to check that implementation. Use
`--verified` to cover the input module or `--certified` to include all
imports. The [safety guide](safety.md) explains which checks each command
performs and when a build requires executable replay.

Write `requires 0 <= n < 10` for `requires 0 <= n && n < 10`.
Use `ensures 1 <= result <= 10` to bound the output. The same notation
works in contracts over signed integers and unsigned words.

## Share bounds between a contract and its implementation

An arithmetic contract can use a `const` from the same file or a module.
The name follows the ordinary visibility rules. Parameters, local variables
in loop invariants and bound indices take precedence over constants.

```jihoop check
const PAGE: i64 = 4096
const END = 16 * PAGE

fn fits(base: i64, bytes: i64) -> bool
    ensures result == (0 <= base < END && 0 <= bytes && base + bytes <= END)
= 0 <= base < END && 0 <= bytes && bytes <= END - base

fn page(n: u64) -> u64
    ensures result == n / (PAGE as u64)
= n >> 12
```

Signed expressions accept `i64` constants. Bit-vector expressions keep
the declared or inferred unsigned width or Boolean type. To share an
`i64` bound, cast it explicitly as in `PAGE as u64`. The compiler checks
the initializer and its dependencies before using the value, even for a
name that appears only in a contract. Certificates contain the resulting
typed literals. Changing a bound also changes the expected Core.

## Verify a signed predicate

The signed integer verifier accepts a `bool` result with at least one
input. Inputs can include `i64` values, [fixed arrays, records, borrowed
cells and slices](memory.md). Write a Boolean postcondition describing
both outcomes. A function that updates a slice can also specify the
resulting elements. A caller must account for those writes on both
branches, even when it ignores the flag.

```jihoop run
verified fn positive(n: i64) -> bool
    ensures result == (n > 0)
= n > 0

verified fn clamp(n: i64) -> i64
    ensures result >= 0
= if positive(n) { n } else { 0 }

theorem threshold(n: Int64) -> positive(n) == (n >= 1) by contract

println(positive(0), clamp(-3), clamp(4))
```

The program prints `false 0 4`. In a checked caller the true branch
establishes `n > 0` and the false branch establishes `n <= 0`.
Changing the predicate's clause to `ensures true` leaves both answers
possible for every input. Neither `threshold` nor the postcondition of
`clamp` follows from that weaker contract. The caller must
also prove any `requires` clause before it can use the predicate.

In the predicate's postcondition, use `result`, `!result`, `&&`, `||`,
`==` and `!=`. Both sides of a Boolean equality must be predicates.
Parenthesize a comparison such as `(n > 0)` on either side. Ordinary
calls still return `bool`. In proofs the result is a
[`Bool`](kernel.md#signed-integer-contracts-as-theorems).
For a writable slice the logical model pairs the flag with the final
slice. Use `fst(int_model(f)(n,a))` for the flag and
`snd(int_model(f)(n,a))(i)` for element `i` after the call.
The [predicate example](../examples/verified_predicates.jhp) passes
`positive` to a verified `comptime` callback and to `std.slice.count`.

## Verify a generic function

Give every parameter a type. A contract may use an explicit `comptime`
type parameter. Each call selects a body and a proof engine. The integer,
finite and bit-vector checks below are independent.

```jihoop run
verified fn keep(comptime T: type, n: T) -> T
    ensures result == n
= n

theorem kept(n: Int64) -> keep[Int64](n) == n by contract
theorem keptBool(n: Bool) -> Path(Bool, keep[Bool](n), n) { certificate(keep[Bool])(n) }
theorem keptByte(n: UInt8) -> Path(Bool, bv_model(keep[UInt8])(n) == n, true) { certificate(keep[UInt8])(n) }

println(keep(42), keep(true))
```

A proof-required template without a concrete instance is rejected
(`JH1046`). A call or proof selects an instance. Each instance needs
its own proof. An unsupported signature or a failed
precondition stops the build. In the logic, put lengths, types and any
named `comptime` callbacks in brackets, in declaration order. For example,
`bv_model(keep[UInt8])` uses the eight-bit instance. A different callback
selects a fresh body even if its type is unchanged.

When the only `comptime` parameters are lengths, a direct call in a
proof can infer them from fixed `i64` array arguments. In the
[finite lookup example](../examples/finite_lookup.jhp), `xs: [4]i64`
selects the same instance for `get(xs, i)`, `get[4](xs, i)` and the
executable call `get([14, 28, 42, 56], 2)`. The index is checked against
`Fin(4)`. A smaller positive constant bound also fits.
The same length equations apply to proofs and executable calls.
Five elements in `[2 * N + 1]i64` give `N = 2`.

An argument of type `[2][3]i64` supplies both lengths for `[H][W]i64`.
A nested literal such as `[[1, 2, 3], [4, 5, 6]]` does the same.
Each axis can have its own equation. A `[3][4]i64` argument to
`[H + 1][2 * W]i64` determines `H = 2` and `W = 2`.

The proof can also supply the words in row order. Six
words determine `H = 2` in `[H][3]i64`. In `[H][W]i64` a second argument
of type `[W]i64` can supply the missing row width. A repeated parameter
must give the exact total, so nine words fit `[N][N]i64` with `N = 3`
and eight words do not fit.

Write the lengths as positive integers when the arguments leave a choice.
For example, six words alone could describe either two rows of three or
three rows of two. Also select the instance explicitly when referring to
the function itself, as in `int_spec(get[4])`, `int_model(get[4])` and
`certificate(get[4])`.

See [verified_specializations.jhp](../examples/verified_specializations.jhp)
for a named callback and independent proofs in all three domains.

## Check a slice pipeline

```jihoop run
import std.slice { count }

fn above(xs: []i64, limit: i64) -> i64
    ensures 0 <= result <= xs.len
{
    xs |> count(fn x => x > limit)
}

println(above([2, 3, 3, 5], 2))
```

This prints `3`. For an unannotated template taking an immutable
`[]i64` and a `comptime fn(i64) -> bool`, returning `i64`, a verified
integer caller asks the checker to prove a length bound. For a simple
scan it also tries to bound mutable accumulators by the visited prefix.
A failing candidate stops the check. The name of the function carries no
proof. Use `--explain` to inspect the bounds and `--vc-proof` to export
the scan together with its caller.

The checker expands a concrete scalar callback into the checked body.
Branches and early returns keep their control flow. Every captured
`i64` is a separate input and each call copies its current value. A
callback with a declared contract keeps its own proof obligations and
the caller must establish its preconditions. Undeclared effects, loops
in expanded callbacks and captured addresses are rejected. Ordinary
calls to `std.slice.count` still allow effectful callbacks.

[The example](../examples/verified_count.jhp) also covers two captured
limits, an empty slice and duplicate values. For a caller with
`requires sorted(xs)` and a quantified slice postcondition, the checker
also tries to identify exactly which elements passed. Compare the element
directly with a constant or a captured limit using `<`, `<=`, `>` or `>=`.
For `x > k`, the first match is at `xs.len - result` when a match exists.
For `x <= k`, the first failure is at `result` when a failure exists.
Both cuts allow an empty side. The [binary search comparison](../examples/count_equivalence.jhp)
uses this inferred partition to transport an existing proof to a new
implementation. Other predicates keep the length bound.

## State what a callback computes

```jihoop run
pure fn clamp(x: i64) -> i64 = if x < 0 { 0 } else { x }

verified fn apply(n: i64, comptime step: fn(i64) -> i64) -> i64
    ensures result == step(n)
= step(n)

theorem nonnegative(n: Int64) -> 0 <= apply[clamp](n) by contract

println(apply(-3, clamp))
```

A signed contract can use a `comptime` callback in `requires`, `ensures`
and `invariant`, including inside a slice quantifier. Pass signed words.
The result may be an `i64` or a `bool` predicate. The checker translates
the selected body into arithmetic and logic. It supports comparisons,
addition, subtraction, multiplication, branches and short circuiting.
It rejects unsupported operations such as memory access, loops and
nested calls inside the callback expression.

An occurrence also requires the callback's precondition and the absence
of signed overflow at each executed step. In a `requires` clause the caller
proves those facts. In an `ensures` clause the implementation proves them.
For example, `(x + 1) - 1` needs a proof that `x` is below the largest
signed word. See [contract_callbacks.jhp](../examples/contract_callbacks.jhp)
for a captured bound and a theorem about its caller.

## Use verified collection operations

```jihoop run
import std.verified.functional.filter { filter }
import std.verified.functional.find { find }

let xs = [1, 3, 3, 4, 5]
let k = 3
var out = [0, 0, 0, 0, 0]
let n = xs |> filter(out[..], fn x => x > k)
println(n, out)
println(xs |> find(fn x => x > k))
```

This prints `2 [4, 5, 0, 0, 0]` and `3`. These modules operate on signed
word slices. Callers supply storage for the output and must prove it is
disjoint from the input. Here is what the contracts establish.

| Operation | Guarantee |
| --- | --- |
| `map` | Equal lengths. Each destination word equals the callback applied to the corresponding input. The caller establishes the callback domain on the whole input. |
| `filter` | Exactly the matching words, in input order and with duplicates. Returns the number written and leaves the rest of the destination unchanged. |
| `find` | First matching index, with the input length denoting absence. |
| `count` | Each matching occurrence contributes exactly one. The result is between zero and the input length. |
| `count_suffix` | On sorted input, every element before the cut fails and every element from the cut passes. A predicate that cannot establish this partition fails verification. |
| `fold` | Starts at the initial value and applies the reducer once per input from left to right. The empty slice returns the initial value. |
| `fold_invariant` | A left fold applies the reducer once per input in order and preserves the supplied accumulator predicate. |

### Check every step of a traversal

Each of these postconditions describes one complete loop. Pair it with
the first invariant after `while i < xs.len infer`. The cursor and
accumulator must be distinct mutable `i64` locals.

| Postcondition | Loop invariant |
| --- | --- |
| `ensures counted(xs, test)` | `invariant counted(i, total)` |
| `ensures filtered(xs, dst, test)` | `invariant filtered(i, kept)` |
| `ensures folded(xs, initial, step)` | `invariant folded(i, acc)` |

The compiler checks the initial state, reads at the current cursor,
the update on every branch and the final return. A filter must append
the actual input word at the next free position exactly when the test
succeeds. A fold must return the accumulator that starts at `initial`
and takes the step `step(acc, xs[i])` at each position. The callback
is a `comptime` parameter. Its domain must hold wherever a step is due.
Both `fold` and `fold_invariant` expose a [traversal certificate](kernel.md#use-a-traversal-certificate).
Choose `fold_invariant` when the next step needs a fact about the current
accumulator or when callers need that fact for the result.

Use the clauses alongside ordinary invariants such as `0 <= kept <= i`.
Ordinary callers can use the explicit arithmetic and pointwise clauses.
The [collection examples](../examples/verified_collections.jhp) reuse
an output slice and fold with a captured lower bound. Export with
`--vc-proof` to replay the traversal against its Core independently.

### Prove that two maps can run in one pass

[Map fusion](../examples/verified_map_fusion.jhp) clamps signed words to
the interval from 0 to 100. `twoPass` first replaces negative values with
zero in a temporary slice. A second map caps the remaining values at 100.
`onePass` applies both tests in a single map and needs no temporary slice.
Both implementations require equal lengths and disjoint storage.

`composed` uses `contract at [i]` to compare the three specialized maps
at an arbitrary live index. `sameAt` compares the executable functions,
even when their destinations start with different contents. The path in
`fusion` covers the whole output as a function `Fin(n) -> Int64`.
`reuse` transports a proof or data along this path. Callers that also
observe the temporary slice need a separate argument about its contents.

```sh
out/jihoop run examples/verified_map_fusion.jhp
out/jihoop test verified_map_fusion/replay
```

## Check the price of six tickets

Tickets cost 7 each. A group can buy one to six. Can the total ever
exceed 42? `requires` describes the orders to check. `ensures` says
what must be true of the price. The line starting with `=` computes it.

```jihoop run
verified fn price(count: i64) -> i64
    requires 1 <= count <= 6
    ensures 7 <= result <= 42
= count * 7

theorem fullHouse: price(6) == 42 by refl

println(price(1), price(6))
```

You should see `7 42`. Change `count * 7` to `count * 8` and run it
again. The compiler stops at the upper bound and gives a counterexample,
`price(count = 6)` with `result = 48`. The theorem checks a particular
order. The contract
covers every order in the allowed range.

You can also write `{ count * 7 }`. Both forms produce the same code and
proofs.

## Establish a precondition in ordinary code

Jihoop checks the arguments at each call before optimization, including
calls from ordinary functions and constant expressions. In the example
above, `price(4)` passes. Both `price(7)` and an unconditional call to
`price(n)` with an unrestricted `i64` fail with
`could not prove precondition of price`. Decide how to handle invalid
input in the caller.

```jihoop run
verified fn price(count: i64) -> i64
    requires 1 <= count <= 6
    ensures 7 <= result <= 42
= count * 7

fn quote(n: i64) -> i64 = if 1 <= n <= 6 { price(n) } else { 0 }

println(quote(4), quote(7))
```

This prints `28 0`. Only the first branch reaches `price`. The compiler
also understands early returns and simple increasing loop counters.
It drops facts about values that may have changed through a pointer.
For instance, after checking `n >= 0`, `n + 1` might still wrap at the
largest signed word. Establish an upper bound too. A `requires` clause
adds no runtime check.

The compiler can check a sorted slice directly when it knows the elements,
after a verified sort, or after a simple loop that fills consecutive
positions with a nondecreasing expression such as `2 * i` without overflow.
For external data, explicitly check the order before searching.

```jihoop run
import std.verified.bounds { is_sorted, lower_bound }

fn insertion_point(a: []i64, key: i64) -> i64 {
    if !is_sorted(a) { return -1 }
    lower_bound(a, key)
}

let a = [1, 2, 2, 5]
let b = [2, 1]
println(insertion_point(a[..], 2), insertion_point(b[..], 2))
```

The result is `1 -1`. The explicit `is_sorted` scan allows ties. The
compiler checks the adjacent comparisons in its body. A possible write
through an alias invalidates the evidence even if you saved the Boolean.

For a pointwise `requires forall(...)`, the checker can use known words
of local arrays or reason about an arbitrary index of an unknown slice.
For example, `std.verified.update.add_scalar` needs every sum to fit in
`i64`. Adding one to a slice containing `9223372036854775807` fails at
the call. A checked update can establish new element values for the
next call when its postcondition gives concrete equalities.

The analysis is conservative. It can reject valid calls when it loses
track of a memory update, a loop invariant, or a complex unsigned
expression. Give a wrapper an explicit branch, or use a verified caller
with a suitable contract and invariants. Function pointer types and C
callbacks cannot carry a precondition. Pass a wrapper that handles every
input. The compiler checks ordinary call sites internally. The standalone
`--proof` file still covers the verified declarations.

## Verify unsigned words

A verified function with an unsigned return type, or a Boolean result and
at least one unsigned input, uses fixed-width bit vectors. It may take
`u8`, `u16`, `u32`, `u64` and `bool` arguments. Every arithmetic operation in
the contract wraps at its operand width. For example, a byte increment
satisfies `result == x + 1` even for 255. Claiming `result > x` gives the
counterexample `inc(255)` with result 0. To rule out overflow, bound the
input or widen the operands before addition.

These functions can also take opaque pointer parameters. A body may
copy a pointer, compare it for equality or inequality, or forward it to
another verified pointer parameter. The checker treats every `ptr` input
in the JBV graph as an arbitrary 64-bit word, including zero. It assumes
no address is valid, aligned or distinct. Pointer arithmetic, casts,
memory access and pointer terms in contracts or cubical word models
are unsupported. The [UEFI entry](targets.md#x86-64-uefi) uses this
fragment to return a status for every pair of firmware arguments.

```jihoop check
verified fn inc(x: u8) -> u8
    requires x < 255
    ensures result > x
    ensures (result as u16) == (x as u16) + 1
{
    x + 1
}

verified fn highBit(x: u64) -> bool
    ensures result == (x >= 0x8000_0000_0000_0000u64)
{
    (x >> 63) == 1
}
```

Use `+`, `-`, `*`, `/`, `%`, `&`, `|`, `^`, `<<`, `>>`, comparisons, Boolean
operators and casts between unsigned widths. Operands must have the same
width except for shift counts. A bare numeral takes the other operand's
width, or 64 bits for two bare numerals and for shift counts. An explicit
suffix fixes the width. Shifts use the low six count bits. Right shifts
of unsigned words fill with zeros. `old(x)` and `x` both name the incoming
argument. Guard divisors against zero, including in the specification.
Boolean operators short-circuit. Every function must admit some input.

The [word examples](../examples/verified_bits.jhp) include packing two
bytes, undoing a variable rotation, averaging without losing the carry
and saturating addition with a checked call.

```sh
out/jihoop build jproof --offline
out/jihoop check --bv-proof out/words.jbv examples/verified_bits.jhp
out/jproof out/words.jbv
out/jihoop run -O3 examples/verified_bits.jhp
```

Use ASCII names of up to 256 bytes for verified bit-vector functions.
Even an ordinary check replays these functions in the JBV format.
Parameters and local variables can use Unicode names.

The `JBV 1` file records widths, typed predicates and unoptimized Core.
`jproof` reconstructs reduced ordered binary decision diagrams from the
graph. It checks branch coverage, return widths, every admitted input
and all preconditions at direct calls. A second, previously reviewed
`.jbv` file as an argument also requires a byte-for-byte program match.
A valid graph alone establishes the contracts it carries.

## Check an optimized word program

With `-O3` the compiler writes a `JBV 2` file containing the original
`JBV 1` graph and the optimized bodies. The second table shares the
original argument widths, return types and contracts. It includes every
verified function, even if all calls were inlined or the library has no
entry point.

```sh
out/jihoop check -O3 --bv-proof out/fast.jbv examples/verified_bits.jhp
out/jproof out/fast.jbv out/words.jbv
```

For each function `jproof` executes both graphs on the same symbolic
inputs. It checks that every input allowed by the original precondition
returns the same word without trapping. Even `ensures true` requires
exact agreement. On a mismatch the diagnostic gives the arguments,
optimized value and original value. A reviewed `JBV 1` file pins the
original bytes. A reviewed `JBV 2` file pins both graphs. Without a
review file the check concerns the two graphs in the certificate.
The check covers this Core transformation. Source translation, machine
code generation and inputs outside the precondition remain out of scope.

Only forward branches and direct calls to verified word functions are
supported. The checker accepts at most 16 arguments, 128 functions per
graph and 4,096 slots per function. A single root check stops at
524,288 decision nodes or its work or storage limit. Multiplication
and division with two wide symbolic operands can reach these limits.
Exhaustion stops verification without accepting a partial proof.

## Specify a maximum

```jihoop check
verified fn maximum(a: i64, b: i64) -> i64
    ensures result >= a
    ensures result >= b
    ensures result == a || result == b
{
    if a > b { a } else { b }
}
```

The first two clauses say the return value is an upper bound. The last
requires it to be one of the arguments. On the first branch the checker
knows `a > b` and substitutes `a` for `result`. On the other it knows
`a <= b` and substitutes `b`. Reverse the comparison to see which clause
the compiler cannot prove.

## Prove arithmetic safe

```jihoop check
verified fn next(x: i64) -> i64
    requires x < 9223372036854775807
    ensures result == x + 1
    ensures result > x
{
    x + 1
}
```

Remove `requires` to get `possible i64 overflow`. Contract expressions use
mathematical integers. Each executed addition, subtraction and multiplication
in unoptimized Core must stay within the signed range, including intermediate
results in expressions such as `x + 1 - 1`. Ordinary jihoop arithmetic
[wraps at the operand width](language.md#scalars-and-operators).

Use zero or more `requires` clauses followed by one or more `ensures`
clauses. Repeated clauses are conjoined. `result` denotes the returned
value in a postcondition. Write unsuffixed signed integer literals,
parameters, parentheses, `+`, `-` and `*`.
Combine comparisons (`==`, `!=`, `<`, `<=`, `>`, `>=`) and `true` or
`false` with `!`, `&&` and `||`.

A verified integer function may directly call another verified integer
function. The caller must prove the preconditions at the call. It can
then use the callee's postconditions for a fresh symbolic result. See
[advance](../examples/integers_verified.jhp) for a call to `next` after
`maximum`. [Ordinary callers](#establish-a-precondition-in-ordinary-code)
also have to establish the precondition at compile time.

## Divide signed words

A verified `i64` body can use `/` and `%` with either sign and a variable
divisor. Before each operation, prove `d != 0` and exclude the pair
`x == -9223372036854775808 && d == -1`. A precondition or a branch can
supply either guard. Even computing just the remainder needs both.

The quotient rounds toward zero. For example, `-17 / 5` is `-3` and
`-17 % 5` is `-2`. The two instructions on the same values share a
quotient `q` and remainder `r`, with `x == q*d + r`. The magnitude of
`r` is smaller than that of `d`, and a nonzero remainder has the sign
of `x`. Write these relations using mathematical arithmetic in contracts.
The following function computes a floor by correcting a negative remainder.

```jihoop check
verified fn cell(x: i64, width: i64) -> i64
    requires width > 0
    ensures result * width <= x && x < (result + 1) * width
{
    let r = x % width
    let q = x / width
    if r < 0 { return q - 1 }
    q
}
```

The [division example](../examples/verified_division.jhp) also returns
both words, computes a block count without adding to the dividend, and
proves that repeatedly dividing a positive value by a radix of at least
two terminates. Its `cover` theorem uses `certificate` and `omega` to show
that the blocks cover the input. The mathematical product in that
theorem can exceed the largest word.

## Check a decimal round trip

The [decimal model](../proof/theorems/decimal_words.jhp) represents the
24 bytes of `std.bytes.IntBuffer` with one word per byte. It writes a NUL
at position 23, up to 19 digits backwards and a minus sign for negative
inputs. Keeping the accumulator nonpositive lets it encode the smallest
`i64` without negating that value. The decoder checks the first digit
against the final accumulator, then reads at most 18 more digits.

`decimalRoundTrip` proves that decoding recovers every input.
`fitsStorage` places the first byte in positions 3 through 22. This
excludes the failure result at position zero, so all digit-range,
leading-zero and terminator checks pass. The verifier checks each
known array position directly. For a branch that contradicts a single
earlier bound, it replays the two inequalities before trying elimination.

Run `jihoop test decimal_proof` to replay the verification conditions
against the exported Core. A [Jihoop test](../testing/decimal.jhp)
compares that same model with the [formatter](../lib/std/bytes.jhp)
at `-O0` and `-O3` on Linux x86-64 and AArch64, macOS, Windows and Wasm.
It checks initialization, a digit step with arbitrary live words, both
loop branches, stores and the returned address. It also follows the model's
decoder through each success and failure branch. The connection to byte
stores relies on this test and a live, writable `IntBuffer` whose addresses
fit the target. The kernel theorems concern the word model. A native
test compares results at both signed limits and around every representable
power of ten.

## Index signed keys by their low bits

A verified `i64` body can mask either operand with a constant `2^n − 1`
for `0 ≤ n ≤ 26`. If `x = 2^n q + r` and `0 ≤ r < 2^n`, the result
is `r`. This also covers negative inputs. For instance, `-1 & 3` is 3.
The [four-slot map](../lib/std/verified/hashmap.jhp) uses this rule to
bound the initial bucket and wrap slot 4 back to 0.

```jihoop check
verified fn low(x: i64, q: i64, r: i64) -> i64
    requires x == 4 * q + r && 0 <= r && r < 4
    ensures result == r
{
    x & 3
}
```

Write the contract in arithmetic terms. A nonzero mask on a symbolic
value needs one extra integer variable. If the first elimination order
loses a divisibility constraint on a small system, the solver can retry
with a variable whose nonzero coefficients are all 1 or −1. Both orders
use the same checked rounding rules.

## Use equations to sharpen integer bounds

Both verified functions and `omega` can use a linear equality to sharpen
another inequality. Suppose `x` and `y` are nonnegative and
`3*x + 5*y == 7`. Adding the equality to `y >= 0` gives
`3*x + 6*y >= 7`. The left side is a multiple of three, so it is at
least nine. Subtracting the same equality now gives `y >= 2`,
contradicting `3*x + 5*y == 7`.

```jihoop check
theorem gap(x: MathInt, y: MathInt, h: Path(Bool, x >= 0 && y >= 0, true))
    -> Path(Bool, 3*x + 5*y != 7, true) by {
    omega
}
```

The [interleaving example](../examples/verified_interleave.jhp) uses
the same rule for a cycle with eight lanes at stride five. Each signed
tick has a unique decomposition `tick == 5 * lane + 8 * offset` with
`0 <= lane && lane < 8`. The equation is mathematical. To test a proposed
schedule without overflowing, `scheduled` compares both components with
the output of `locate`. Run `jihoop test integer_congruence/interleave`
to check the theorems and independently replay the arithmetic and Core
certificates.

## Find an exact packing

Can you fill an order with bundles of 5, 7 and 13? For 11 items, suppose
`5*x + 7*y + 13*z == 11` with nonnegative counts. Put `s = 2*x + 3*y + 5*z`.
Multiplying the original equation by three gives `7*s + x + 4*z == 33`,
so `s <= 4`. Multiplying by five gives `13*s - x - 4*y == 55`, so
`s >= 5`. These two rounded bounds cannot hold together.

```jihoop check
theorem noEleven(x: MathInt, y: MathInt, z: MathInt,
    h: Path(Bool, x >= 0 && y >= 0 && z >= 0, true))
    -> Path(Bool, 5 * x + 7 * y + 13 * z != 11, true) by {
    omega
}
```

The [packing example](../examples/verified_pack.jhp) constructs a solution
from the remainder modulo five. `sound` proves the returned counts fill the
order on success. `complete` rules out failure whenever **any** nonnegative
mathematical counts fit. It uses `certificate(pack)` and two cuts even
for an interval of excluded sizes, such as 8 through 9. The other theorems
show that 16 is impossible and every signed input from 17 up is feasible.
Run `jihoop test integer_gaps/pack` to execute the example and replay
the linear proofs, the Core obligations and all six cubical theorems.

Try bundles of 7, 11 and 13 for an order of 23. This time the checker
combines two different upper bounds. Multiply the equation by 2 and
round down after dividing by 7 to get `2*x + 3*y + 3*z <= 6`.
Multiplying by 6 and dividing by 13 gives `3*x + 5*y + 6*z <= 10`.
Add the first bound to twice the second. The result says
`8*x + 13*y + 15*z <= 26`. But seven times this sum is
`8*23 + 3*y + z`, so the sum must be at least 27.

```jihoop check
theorem noTwentyThree(x: MathInt, y: MathInt, z: MathInt,
    h: Path(Bool, x >= 0 && y >= 0 && z >= 0, true))
    -> Path(Bool, 7 * x + 11 * y + 13 * z != 23, true) by {
    omega
}
```

Run `jihoop test integer_gaps/paired` to replay the three cuts for
contracts and theorems. The same test covers a shifted origin, signed
endpoints and larger gaps such as 565 for bundles of 31, 47 and 61.

Limited stock can also rule out an order. Suppose that there is one
bundle of two and there are two bundles of three. Even with an arbitrary
integer `z`, the equation `2*x + 3*y + 5*z == 9` would force
`5*(x + y + 2*z) == 18 + x - y`. The right side is between 16 and 19,
an interval containing no multiple of five.

```jihoop check
theorem stockLimit(x: MathInt, y: MathInt, z: MathInt,
    h: Path(Bool, x >= 0 && x <= 1 && y >= 0 && y <= 2, true))
    -> Path(Bool, 2 * x + 3 * y + 5 * z != 9, true) by {
    omega
}
```

Increase the limit on `x` to two and `(2, 0, 1)` fills the order.
Run `jihoop test integer_gaps/bounded gap_errors/more_stock` to
check the proof and the counterexample.

One rounding step can also give the next step a tighter bound.
Consider an order of 714 with at most ten bundles of 59, seven of five
and seven of 80. Multiply the proposed equation by `-11` and take
remainders modulo 59. Then `4*y + 5*z` has remainder 52. Since
`5*z <= 35`, at least five bundles of five are needed. Now multiply
the original equation by 14. The remainder of `11*y - z` must be 25
modulo 59. With `5 <= y <= 7` the expression lies between 48 and 77.
The nearest possible values are 25 and 84.

```jihoop check
theorem limited(x: MathInt, y: MathInt, z: MathInt,
    h: Path(Bool, 0 <= x && x <= 10 && 0 <= y && y <= 7 && 0 <= z && z <= 7, true))
    -> Path(Bool, 59 * x + 5 * y + 80 * z != 714, true) by {
    omega
}
```

An eighth bundle of five brings the order within reach at `(6, 8, 4)`.
Run `jihoop test integer_gaps/narrowing gap_errors/eighth` to see both
outcomes. `integer-gaps/stock` checks all orders from 690 through 749
against enumeration at both stock limits.

## Bound products before multiplying

A contract may guard the mathematical product itself. The following
guard accepts `(-9223372036854775808, 1)` and excludes the same input
paired with `-1`. The checker still has to prove both signed bounds at
the multiplication instruction.

```jihoop check
verified fn multiply(x: i64, y: i64) -> i64
    requires -9223372036854775808 <= x * y && x * y <= 9223372036854775807
    ensures result == y * x
{
    x * y
}
```

Alternatively, bound the factors. For a square, the range
`-3037000499 <= x && x <= 3037000499` suffices. The checker uses the
four corners of the factor intervals and the nonnegativity of squares.
An overflowing corner discards the affected bound. A later product
can use the established bounds of an earlier one, as in the
[fourth power](../examples/verified_products.jhp).

Products share a symbol on the same path when both factors have the
same affine forms, in either order. Each new symbol counts toward
the path limit. Bounds come from matching inequalities on that path.
When one factor stays fixed and the other changes by one, the checker
also relates the two products using `x*(y+1) == x*y+x` or the corresponding
subtraction. More general distributive identities and correlated factors
can still defeat the proof. A failed interval proof does not
supply a concrete counterexample. Closed signed models evaluate guards
and results with the kernel's `MathInt` operations.

## Prove recursive calls terminate

Put `decreases` after the last `ensures` of a recursive function.
In this example each recursive call receives a smaller nonnegative input.
The postcondition specifies the floor of half the input.

```jihoop check
verified fn half(n: i64) -> i64
    requires n >= 0
    ensures 2 * result <= n && n < 2 * result + 2
    decreases n
{
    if n < 2 { 0 } else { 1 + half(n - 2) }
}
```

The checker proves the callee's preconditions and strict progress before
using its postcondition. A recursive measure refers to the arguments on
entry, so a result or a local cannot appear in it.

A loop or function can use a lexicographic tuple of up to 32 integer
expressions. With `decreases blocks, left`, every component must be
nonnegative at the source of a recursive step. Either `blocks` falls,
or `blocks` stays equal and `left` falls. After the first strict drop,
later components can reset. The same comparison applies across loop
back edges. Measures use mathematical integers.

Mutually recursive verified integer functions each declare a measure
with the same number of components. The compiler finds the groups from
calls in Core. Within a group, every call must lower the measure. The
caller uses its entry arguments. The callee uses its own expression on
the actual arguments, even if their types or positions differ. The
checker verifies the entire group before exposing any receipt.

In [rounding halves](../examples/verified_halves.jhp), `half(n)` has
measure `n, 1`. It calls `round_half(0, n)` with measure `n, 0`. The second
component decreases although `n` stays the same. The return call to
`half` reduces `n`, so the second component can go back to one.
Two theorems show that the rounded halves sum to the input and that
rounding down agrees with machine division on nonnegative inputs.

```sh
out/jihoop run -O3 examples/verified_halves.jhp
out/jihoop check --explain --vc-proof out/halves.jvc examples/verified_halves.jhp
out/jihoop check --vc-core out/halves.jvir examples/verified_halves.jhp
out/jproof out/halves.jvc out/halves.jvir
out/jihoop check --cubical-proof out/halves.jcube examples/verified_halves.jhp
out/jihoop check --cubical-goals out/halves.jgoals examples/verified_halves.jhp
out/jproof out/halves.jcube out/halves.jgoals
```

Try `out/jihoop check --explain examples/verified_recursion.jhp`.
The [byte counter](../examples/verified_recursion.jhp) checks the recursive
and iterative forms, computes a small signed model by reflexivity and
uses a certificate for a large input. Termination says nothing about
available stack space. Logical evaluation leaves a signed call neutral
beyond depth 128. A finite tag projection must still evaluate every row.

## Understand a failed proof

Try the [overflow lesson](https://jihoop-lang.github.io/jihoop/?example=verified_increment#playground)
in your browser. Choose **Remove the guard** to recheck the example.
Select the error to jump to the operation, then restore the guard.
The original lesson also offers a proof file for `jproof verified_increment.jpc`.
It checks the arithmetic certificates independently of the editor.

Remove the precondition from `next` above. The diagnostic shows one
input that violates the signed range and a possible restriction.

```text
counterexample: next(x = 9223372036854775807)
to exclude this case, consider requires x < 9223372036854775807
```

Choose a restriction only if it fits your callers. You can also handle
the boundary in the body. Run `jihoop check --explain FILE.jhp` to see
the last 24 guard decisions on a failing symbolic path. A successful
check reports the number of arithmetic certificates per verified integer
function and which loops used induction or an unroll bound.

For scalar and fixed-array arguments the checker tries to construct
integers from the projected bounds and checks every original path
inequality, including the violated obligation. When a postcondition
fails on a confirmed path, the checker evaluates the returned word or
array at those inputs. It never runs the failing program. If simple values and
endpoints fail, the checker can retry a path with at most eight
variables and 24 inequalities. For example, try to prove that
`47*x + 53*y + 61*z != 281` for nonnegative inputs. At `x = 0` the
negated claim requires `53*y` to equal 281 modulo 61. The checker
tries `y = 3` and finds `counterexample: f(x = 0, y = 3, z = 2)` for
a function named `f`. The retry tries up to 64 values on either side
of zero per interval, within a shared work limit.

When one variable has a much wider range, the checker can solve
for it last. Suppose `0 <= x <= 128` and `y` and `z` each range
from 0 through 13. To refute `-x + 129*y - 127*z != 1077`, it
can try `y = 9` and `z = 0` and solve for `x = 84`. This final
attempt tries at most 4,096 combinations of the other variables.
It discards fractional roots and values outside `i64`, then checks
the whole path again. Run `jihoop test counterexamples/wide_first`
to reproduce the diagnostic.

This diagnostic search cannot turn a failed verification into a success. A possible
state after an inductive loop, an abstract memory read or a call
summarized by its contract can be unreachable. In those cases, or when
the search finds no assignment, the message says
`no concrete counterexample established`.

## Verify a loop by induction

```jihoop check
verified fn count(n: i64) -> i64
    requires n >= 0
    ensures result == n
{
    var i = 0
    while i < n
        invariant 0 <= i && i <= n
        decreases n - i
    {
        i += 1
    }
    i
}
```

1. The initial value `0` satisfies the invariant because `n >= 0`.
2. At an arbitrary iteration the verifier gives each modified integer slot a
   fresh signed value and assumes the invariant. With `i < n` it can
   prove `i + 1 <= n`, so the increment is safe and preserves the invariant.
3. The mathematical measure `n - i` is nonnegative when the body starts.
   Each path returning to the header must strictly decrease it. This
   also applies to `continue`.
4. A false guard gives `i >= n`. Together with `i <= n` this proves the
   return value is `n`. A `break` leaves with its own path facts. A
   `return` must satisfy the postconditions immediately.

When `for` or `fold` reads a slice, it saves the source address and
length before the first iteration. Assigning a different slice to the
local variable in the body leaves that saved source unchanged. At an
inductive loop header, the proof checker forgets the address of a local
view that the loop can reassign. To access a new view in the body,
assign it on every path to that access. Unchanged copies remain usable.

A loop can use a [checked unroll bound](memory.md). In
[verified_span.jhp](../examples/verified_span.jhp), a single loop
updates both ends of an interval. Its bound `unroll N` is evaluated
for each array length. A fixed projection such as `rows[0].items.len`
can also supply a bound. A slice length depends on the input, so it
cannot serve as a fixed bound.

To infer the bound, write `unroll` without a number. Here the loop
adds three at a time until it reaches or passes `n`.

```jihoop check
verified fn step(n: i64) -> i64
    requires 0 <= n <= 12
    ensures n <= result <= n + 2
{
    var i = 0
    loop unroll {
        if i >= n { break i }
        i += 3
    }
}
```

`jihoop check --explain` reports a bound of 5. For `n = 12` the loop
adds three four times, then enters once more to return the result.
The verifier records the largest number of entries on any path it
explores, separately for each loop. It uses 1 for a loop that never
runs and rejects a possible 65th entry. The proof checker replays
the bound just as it would for `unroll 5`. An explicit bound stays
fixed, so `unroll 4` fails here.

Explicit induction uses at least one `invariant` followed by
one `decreases` expression. They can reference in-scope `i64` locals.
Nested loops have separate measures. The [transfer example](../examples/verified_loops.jhp)
uses two invariants to prove that moving units preserves a sum.

### Let `for` handle the counter

In a verified signed integer loop, write the relationship you care
about. Here `total` counts the completed steps.

```jihoop check
verified fn count(n: i64) -> i64
    requires n >= 0
    ensures result == n
{
    var total = 0
    for i in 0..n invariant total == i { total += 1 }
    total
}
```

For `for i in start..stop`, the checker proposes
`i == start || (start < i && i <= stop)` and the measure `stop - i`
using the saved endpoints. The first case covers empty ranges with
`start > stop`. Each `invariant` adds a claim. An explicit `decreases`
replaces the measure. The checker verifies all these claims, including
the increment on `continue`. You can also use a checked `unroll` bound.
In a proof-required function with an implicit contract, a small literal range
or fixed array can supply an automatic bound of up to 64 iterations.
The verifier checks the bound. Explicit `invariant` and `unroll`
annotations still take precedence.

For a slice parameter `a`, `for i in 0..a.len` uses the same bounds
and prefix inference as `while i < a.len infer` below.

For `for i in start..=last`, the measure is `last - i`. At `i == last`
both fall-through and `continue` exit without adding one. For
`for i, x in a`, the index `i` is in scope in the invariant. The element
`x` is loaded after the bounds check and is only in scope in the body.

## Infer counter bounds and define local predicates

Try `out/jihoop check --explain examples/verified_counter.jhp`.
The [counter](../examples/verified_counter.jhp) uses `while i < n infer`.
This proposes `invariant i <= n` and `decreases n - i`. For `i > n` the
roles reverse. Each operand can be an in-scope i64 name, an array or slice
length, or a nonnegative integer literal. Additional invariants follow `infer`. An explicit
`decreases` replaces the proposed measure. The checker proves entry,
preservation and termination as usual. A step of two can overshoot,
so inference can fail even on a terminating loop.

For `while i < a.len infer`, the checker proposes `0 <= i && i <= a.len`
and `decreases a.len - i`. It also tries each `forall(j, 0, a.len, P)`
postcondition on the completed prefix `[0, i)`. The endpoint must name
the same slice length. If `P` uses an entry sample of a writable slice,
the checker proposes that the suffix `[i, a.len)` still has its original
values. Run `out/jihoop check --explain examples/verified_swap.jhp` to
see both proposals. The [slice library](../lib/std/verified/slices.jhp)
uses these inferred invariants for copy, addition and exchange.

```jihoop check
verified fn positions(a: [var]i64)
    ensures forall(j, 0, a.len, a[j] == j)
{
    var i = 0
    while i < a.len infer {
        a[i] = i
        i += 1
    }
}
```

An in-place addition needs the input bound again at each load. If the
suffix keeps the original values of every writable input mentioned by a
pointwise entry condition, `infer` proposes that condition on the current
suffix too. The loop must prove it at entry and on each back edge.
For example, `a[i] += 1` uses `a[i] < 9223372036854775807` to avoid overflow.

```jihoop check
verified fn increment(a: [var]i64)
    requires forall(j, 0, a.len, a[j] < 9223372036854775807)
    ensures forall(j, 0, a.len, a[j] == old(a[j]) + 1)
{
    var i = 0
    while i < a.len infer {
        a[i] += 1
        i += 1
    }
}
```

The [update library](../lib/std/verified/update.jhp) works on writable
`i64` slices. Use `fill(dst[lo..hi], value)` to replace every element in
that range while preserving those outside it. `add_scalar(dst, delta)`
adds a common offset. `add_assign(dst, src)` adds a disjoint slice of the
same length. Both additions accept any representable per-element sum.
The [comparison](../examples/verified_update.jhp) uses one precondition
to prove that `add_assign` and `add` give equal values at every valid
index. It also checks both signed limits and empty slices at runtime.

```sh
out/jihoop run -O3 examples/verified_update.jhp
out/jihoop check --explain lib/std/verified/update.jhp
out/jihoop check --cubical-proof out/update.jcube examples/verified_update.jhp
out/jihoop check --cubical-goals out/update.jgoals examples/verified_update.jhp
out/jproof out/update.jcube out/update.jgoals
```

Clauses that depend on `result` or use fixed-array search are checked at
return and skipped during prefix inference. To write your own segment
invariants, put an explicit `invariant` after `infer`. This keeps the
counter bounds and rank. All generated clauses also appear in the Core
graph for standalone replay.

Before the first contract clause, define a local predicate with
`ghost within(x, limit): Prop = 0 <= x && x <= limit`. Use
`within(result, n)` in a postcondition or `within(i, n)` in a loop.
A template takes one to eight mathematical integer arguments. Its body
can use its formals, literals, `i64` constants, earlier templates and ordinary contract operators.
The checker substitutes arguments at each use. There is no runtime call.
Optional annotations `int` and `Prop` check integer and predicate results.
A ghost without parameters, such as `ghost target: int = n`, still names
an entry expression for preconditions and postconditions.

## Compare fixed arrays

The [reversal example](../examples/learn/reverse.jhp) describes all the
outputs in the order you expect to see them. In a signed integer contract,
`ensures result == [a[2], a[1], a[0]]` asks the checker to prove three
equations. Change just the last index to `1`. The checker can show both
the input and the actual result of the reversal.

Both operands must have the same type. Compare fixed arrays, signed
records or projections such as `items[i].values`. A list in brackets
can contain integer expressions, rows or records of the same type.
`a != b` means at least one pair differs. You can use these comparisons
in `requires`, `ensures` and `invariant`. In a postcondition, `old(a)`
refers to the entire input at entry. To compare a range in a slice, use
`forall` on its indices.

Here the result contains both rows in reverse order. The caller supplies
the row width.

```jihoop run
verified fn swap(comptime W: i64, rows: [2][W]i64) -> [2][W]i64
    ensures result == [rows[1], rows[0]]
= [rows[1], rows[0]]

let swapped = swap([[1, 2, 3], [4, 5, 6]])
println(swapped[0])
```

This prints `[4, 5, 6]`. To check one row at a time, write
`ensures forall(i, 0, rows.len, result[i] == old(rows[1 - i]))`.
Each dimension must match, so a `[2][3]i64` cannot equal a `[6]i64`.
Records must have the same declaration and type arguments, and every
field in the comparison must be visible. Each operand can contain
up to 32 signed words in total.

Use `..` to spread a fixed array into a contract literal. For example,
the [split example](../examples/verified_split.jhp) checks a function
that divides a `[2 * N]i64` into two rows of length `N`. The contract
`ensures [..result[0], ..result[1]] == xs` puts the rows back together
and compares every element with the input. Each spread opens one
dimension, so `[..result]` still has two rows.

### Check a row or an array field

Select a fixed array of `i64` values in a contract just as you would
in the body. For example, return the second row in ascending order.

```jihoop run
verified fn order_pair(rows: [2][2]i64) -> [2]i64
    ensures sorted(result)
    ensures permutation(result, old(rows[1]))
{
    let [a, b] = rows[1]
    if a <= b { [a, b] } else { [b, a] }
}

println(order_pair([[1, 2], [42, 7]]))
```

The output is `[7, 42]`. The permutation counts duplicates in the
selected row. Returning two copies of the smaller number would pass
`sorted` and fail `permutation`.

For records, write `sorted(batch.items)`, `at_index(result.items, i, value)`
or `search_result(old(batch.items), key, result)`. The index starts at
zero within the selected array. To check every row, use
`forall(i, 0, rows.len, sorted(rows[i]))`.

A `Fin` argument can choose the row at runtime. Here the first row is
unsorted. Only the row named by `i` must be sorted, so this prints `42`.

```jihoop run
verified fn last(rows: [2][3]i64, i: Fin(2)) -> i64
    requires sorted(rows[i])
    ensures at_index(rows[i], 2, result)
    ensures rows[i][0] <= result
= rows[i][2]

println(last([[3, 2, 1], [20, 22, 42]], 1))
```

The same selection works in `search_result`. A miss means the key is
absent from that row, even if another row contains it. A `Fin` result
can also select the row in a postcondition.

Use a `Fin` input in `permutation` to select the row at entry.
The result must preserve the number of occurrences of each value in
that particular row, even if nearby rows contain the same values.

```jihoop run
fn reverse(rows: [2][3]i64, i: Fin(rows.len)) -> [3]i64
    ensures permutation(result, old(rows[i]))
= [rows[i][2], rows[i][1], rows[i][0]]

println(reverse([[1, 1, 2], [1, 2, 42]], 1))
```

This prints `[42, 2, 1]`. You can also select several dimensions with
`old(cube[i][j])` or project through a field with `old(groups[i].pairs[j])`.
The [selected pairs example](../examples/selected_pairs.jhp) combines
order and permutation in a `Sigma` result and proves a theorem about it.

## Quantify over a fixed range

The [maximum example](../examples/verified_quantifiers.jhp) uses both clauses
below. The first says the result bounds every element. The second rules out
returning a larger number absent from the input.

```jihoop check
verified fn max3(a: [3]i64) -> i64
    ensures forall(i, 0, a.len, result >= a[i])
    ensures exists(i, 0, a.len, result == a[i])
{
    var m = a[0]
    if m < a[1] { m = a[1] }
    if m < a[2] { m = a[2] }
    m
}
```

Both forms bind an integer in the body from the lower endpoint inclusive
to the upper endpoint exclusive. Each endpoint must evaluate to an integer
from 0 through 32. Here `a.len` is the constant `3`.
Use the index as an integer or in a fixed-array subscript. Each expanded
subscript must be in bounds. The checker expands the body as a conjunction
or disjunction. Empty ranges give true for `forall` and false for `exists`,
with one type check at index zero. Nested binders need distinct names.
A function signature or loop annotation allows 256 body expansions in total,
including nested expansions. Ordinary formula depth and search limits apply.

Endpoints can use literals, inferred lengths, fixed array lengths and
enclosing finite indices with `+`, `-`, `*`, `/`, `%` and parentheses. For example,
`forall(i, 0, N - M, result[i] == xs[M + i])` checks the middle of an
array after removing `M` elements from each end of an input of length
`N + M`. Each intermediate result must fit `i64`.

To compare each pair exactly once, start the inner range at `i + 1`.
For the last element the inner range is empty.

```jihoop run
verified fn first(xs: [3]i64) -> i64
    requires xs[0] <= xs[1] && xs[1] <= xs[2]
    ensures forall(i, 0, xs.len, forall(j, i + 1, xs.len, xs[i] <= xs[j]))
= xs[0]

println(first([20, 21, 22]))
```

A ghost template can also quantify over a range, as in
`ghost bit(y): Prop = exists(i, 0, 2, y == i)`.

To describe inserting an element at the front, compare each input at
`i` with the output at `i + 1`.

```jihoop run
verified fn prepend(comptime N: i64, xs: [N]i64, x: i64) -> [N + 1]i64
    ensures result[0] == x
    ensures forall(i, 0, N, result[i + 1] == xs[i])
= [x, ..xs]

println(prepend([20, 22], 10))
```

This prints `[10, 20, 22]`. For this call, `N` is 2 and the two comparisons
select `result[1]` and `result[2]`. Changing `i + 1` to `i + 2` selects
`result[3]` on the last comparison, so the checker rejects the contract.
For two arrays, [verified concatenation](../examples/verified_concat.jhp)
checks both parts of `[..left, ..right]` using the first array's length
as the offset into the second part.

In a fixed-array subscript, combine integer literals, inferred lengths
such as `N`, fixed array lengths such as `xs.len` and finite indices with
`+`, `-`, `*`, `/`, `%` and parentheses. Each intermediate result must fit `i64`.
For example, `xs[N - 1]` selects the last element of `xs: [N]i64`.
For a runtime `i64` position, use `at_index(xs, position, value)`. A slice
quantifier still uses the bound index directly in a slice subscript.

For a flat position `k` in a grid with `W` columns, write `a[k / W][k % W]`.
The [pairs example](../examples/verified_pairs.jhp) uses `i * (i - 1) / 2 + j`
to locate a pair in a triangular traversal. In fixed subscripts and finite
endpoints, division truncates toward zero and a nonzero remainder has the
sign of the dividend. Both operators reject a zero divisor and the smallest
`i64` divided by `-1`. These operators require fixed operands and do not
extend to general symbolic arithmetic.

### Verify a grid by row and column

Nest two finite ranges to describe every cell. For a grid with `W`
columns, row `i` starts at `i * W` in the flat array.

```jihoop run
verified fn flatten(comptime H: i64, comptime W: i64, rows: [H][W]i64) -> [H * W]i64
    ensures forall(i, 0, H, forall(j, 0, W, result[i * W + j] == rows[i][j]))
= [for row in rows for x in row => x]

println(flatten([[1, 2, 3], [4, 5, 6]]))
```

This prints `[1, 2, 3, 4, 5, 6]`. Each subscript has its own bound.
Here `rows[0][3]` exceeds the width even though a second row follows.
`rows.len` and `Fin(rows.len)` refer to the two rows. Each `rows[i].len`
is 3. The [complete example](../examples/verified_flatten.jhp) uses
`rows[i].len` as the inner endpoint and in the flat subscript
`i * rows[i].len + j`. It also verifies transposition by comparing
`result[j][i]` with `rows[i][j]`.

You can mix fields and subscripts, as in `items[i].grid[j][k]`. Reading
only the length, as in `items[i].grid[j].len`, still checks access to
the field and both indices.

### Read a cell at a finite position

In a precondition or postcondition, a `Fin` parameter can select an
element or a whole row. The [grid example](../examples/dependent_grid.jhp)
uses the same expression in the postcondition and the body.

```jihoop run
fn cell(comptime H: i64, comptime W: i64, rows: [H][W]i64,
    i: Fin(rows.len), j: Fin(rows[i].len)) -> i64
    ensures result == rows[i][j]
= rows[i][j]

theorem lookup(rows: [2][3]i64, i: Fin(2), j: Fin(3)) -> cell(rows, i, j) == rows[i][j] by contract

println(cell([[1, 2], [3, 42]], 1, 1))
```

This prints `42`. Each index must be a single name whose declared
bound fits that dimension. For instance, `Fin(rows[i].len + 1)` would
allow a column past the end of the row. You can mix these names with
fixed indices and finite quantifier variables in other dimensions.
The same rule applies to a `Fin` result in a postcondition, as in
`ensures xs[result] == key`. A result is unavailable in `old(...)`.

Each array or record must fit in 32 adjacent `i64` words. The integer
model uses one flat tuple in declaration and row order. In a theorem,
keep `[2][3]i64` for two-dimensional indexing, or write `[6]Int64` for
the flat input. A function returning `[2][3]i64` now exposes the rows
directly. Use `f(xs)[1][2]` to read the last word of the result.

### Borrow two rows

The [row exchange example](../examples/exchange_rows.jhp) calls
`swap(changed[0][..], changed[2][..])` on a mutable copy of a grid.
The verifier checks that the two slices have equal lengths and do not
overlap. The postcondition `result == [rows[2], rows[1], rows[0]]` also
proves that the middle row stays unchanged.

Use a literal index to borrow a row of a fixed array in a verified
function. The grid can be a parameter or a function-scope local.
Pass `rows[1]` directly to a read-only slice parameter. A writable
slice needs a `var` owner and explicit `[..]`.

## Quantify over a slice

The verified [lower bound](../lib/std/verified/bounds.jhp) splits a sorted
slice at the first position where the key can be inserted. Its two
postconditions put equal elements in the suffix. Changing the comparison
in the loop to `<=` fails to preserve the prefix invariant.
Try the change in the [lower bound lesson](https://jihoop-lang.github.io/jihoop/?example=lower_bound#playground).
Restore the original to download its [proof and expected Core](separation.md).
Check them with `jproof lower_bound.jvc lower_bound.jvir`.

```jihoop check
import std.verified.bounds { lower_bound }

pub ghost before(x, key): Prop = x < key

verified fn cut(a: []i64, key: i64) -> i64
    requires sorted(a)
    ensures forall(i, 0, result, before(a[i], key))
    ensures forall(i, result, a.len, !before(a[i], key))
{
    lower_bound(a, key)
}

verified fn first(a: []i64) -> i64
    requires a.len > 0
    ensures exists(i, 0, a.len, a[i] == result) by 0
{
    a[0]
}
```

Use a separate `requires`, `invariant` or `ensures` for each dynamic
quantifier. Both endpoints must be in `[0, a.len]`. The upper endpoint is
exclusive and a reversed interval is empty. The index can occur in
arithmetic and as the direct subscript `a[i]`. The checker tracks one
arbitrary position across reads, writes and calls. There is no expansion
by slice length. A caller with an immutable slice can instantiate the
contract again at a checked read, as in the [caller example](../examples/verified_lower_bound.jhp).

Use the same index in every view when comparing slices, as in
`forall(i, 0, dst.len, dst[i] == src[i])`. The checker verifies both
endpoints against every slice mentioned in the body. Try removing
`requires disjoint(src, dst)` in the [copy example](../examples/verified_slices.jhp)
to see the missing separation premise for a writable argument.

After a checked read from each immutable input, a relation like
`forall(i, 0, a.len, a[i] + b[i] <= limit)` also applies at the index
just read. The indices must reduce to the same affine expression, so
`a[j + 0]` and `b[j]` match. The [addition example](../examples/verified_zip.jhp)
uses `std.verified.slices.add` with exact lower and upper bounds on each
sum. Its inputs may overlap, and each must be disjoint from the output.
The checker and `jproof` keep the reads on each control path separate.

For `exists`, `by` gives an index outside the binder's scope. The checker
proves membership and the predicate at that index. An unconditional
conjunct such as `i == result` can supply the witness implicitly.
A shared `ghost` accepts the same integer parameters as local templates
and can call previously declared templates. Export it with `pub` and use
ordinary imports. Ghosts are erased.

### Find all copies of a key

[`std.verified.ranges`](../lib/std/verified/ranges.jhp) exports `lower_bound`,
`upper_bound`, `equal_range` and `inclusive_range`. All require a sorted `[]i64`.
The first two return the insertion positions before and after equal keys.
`upper_bound` compares against the key directly, even at `9223372036854775807`.

`equal_range(a, key)` returns a two-element array `[lo, hi]` with
`0 <= lo <= hi <= a.len`. Elements before `lo` are smaller, elements
in `[lo, hi)` equal the key and those from `hi` onward are larger.
For `[1, 2, 2, 4]`, the answer is `[1, 3]` for `2` and `[3, 3]` for `3`.
Subtract the endpoints to count the matches. When the count is positive,
the last match is at `hi - 1`.

```jihoop check
import std.verified.ranges { equal_range }

verified fn last_match(a: []i64, key: i64) -> i64
    requires sorted(a)
    ensures search_result(a, key, result)
    ensures forall(i, 0, a.len, a[i] != key || i <= result)
{
    let r = equal_range(a, key)
    if r[0] == r[1] { -1 } else { r[1] - 1 }
}
```

The second binary search runs on `a[lo..]`. It returns a relative
position, so `equal_range` adds `lo` to recover `hi`. The
[example](../examples/verified_ranges.jhp) proves that both endpoints
agree with two full searches and that a live index belongs to the
interval exactly when its element equals the key. In the
[playground](https://jihoop-lang.github.io/jihoop/?example=verified_ranges#playground),
try returning `r[0]` for a nonempty interval. It is a match, but a later
copy can violate the last postcondition.

### Sort and search in one call

For unsorted input, [`sort_equal_range`](../lib/std/verified/matches.jhp)
takes a writable slice. It sorts in place and returns the same three
partitions as `equal_range` on the updated slice. For `[3, 1, 3, 2]`
and key `3` it leaves `[1, 2, 3, 3]` and returns `[2, 4]`. On empty
input it returns `[0, 0]`.

```jihoop check
import std.verified.matches { sort_equal_range }

verified fn count(a: [var]i64, key: i64) -> i64
    ensures 0 <= result && result <= a.len
{
    let r = sort_equal_range(a, key)
    r[1] - r[0]
}
```

The implementation calls `insertion_sort(a.data, a.len)` before
`equal_range(a[..], key)`. The first call proves the second call's
order requirement. The verifier can also use this order for a search
in a suffix or to prove `a[0]` is a minimum when `a.len > 0`.
See [which writes invalidate order](separation.md).

### Find the original indices

To keep the input intact, start `next_match(a, key, start)` at zero.
It returns the first matching index in `[start, a.len)` or `a.len` if
the suffix has no match. Stop at `a.len`. Otherwise use `next_start`
to resume just past the hit. Each scan visits a fresh part of the input.

```jihoop check
import std.verified.scan { next_match, next_start }

verified fn after(a: []i64, key: i64, i: i64) -> i64
    requires 0 <= i && i < a.len
    ensures i < result && result <= a.len
    ensures forall(j, i + 1, result, a[j] != key)
{
    next_match(a, key, next_start(i))
}
```

[`std.verified.scan`](../lib/std/verified/scan.jhp) needs no ordering
assumption. The [cursor proof](structural.md) relates each successive
hit to its place in `sort_equal_range` on a copy of the same input.

### Use two different keys

`inclusive_range(a, low, high)` requires `low <= high`. The **values**
include both endpoints. The returned **positions** delimit a half-open slice.
For `[1, 2, 2, 4]` and keys `2` through `4` the result is `[1, 4]`. For
`3` through `3` it is `[3, 3]`. The `between` theorem in the
[example](../examples/verified_ranges.jhp) proves this membership rule for
every valid index.

```jihoop check
import std.verified.ranges { lower_bound, upper_bound }

verified fn count_between(a: []i64, low: i64, high: i64) -> i64
    requires sorted(a)
    requires low <= high
    ensures 0 <= result && result <= a.len
{
    upper_bound(a, high) - lower_bound(a, low)
}
```

Why is the subtraction nonnegative? Suppose the upper bound `u` came
before the lower bound. Then `u` is a valid index. At that position the
two contracts give `a[u] > high` and `a[u] < low`, a contradiction.
The checker can test the quantified clauses at a scalar call result
when proving a postcondition, call guard or loop invariant. It must
prove that index is in range. The calls must observe the same immutable
input. Subviews translate to positions in that input. A read-only view
of a writable input does not qualify. This reasoning introduces no
runtime loads. See [standalone replay](separation.md).

## Inspect a proof

```sh
out/jihoop check --cubical-stats examples/verified_loops.jhp
out/jihoop run examples/integers_verified.jhp
```

The `symbolic` line counts checked linear certificates. The `replayed`
field on a cubical row counts tactic scripts separately. The checker
negates each goal and searches for a contradiction by Fourier–Motzkin
elimination. For integers, `a > b` means `a - b - 1 >= 0`.
A certificate combines inequalities with positive integer weights.
When all variable coefficients have a common divisor, the constant
can be rounded down to a multiple of that divisor. The same rule
applies after eliminating a variable. The final sum must have zero
coefficients and a negative constant.

For example, `x + y == 1` and `x - y == 0` give both `2*x - 1 >= 0`
and `1 - 2*x >= 0`. Rounding yields `2*x - 2 >= 0` and `-2*x >= 0`.
Their sum would imply `-2 >= 0`. The [parity example](../examples/verified_rounding.jhp)
uses the resulting certificate in a theorem about all signed inputs.

The order of elimination can affect which bounds get rounded. With
`x <= 2` and `x > 2*y`, eliminating `x` gives `2*y <= 1`. For integer
`y`, this implies `y <= 0`, so `3*x + 4*y <= 6`. For small problems
with two variables, the prover can try both orders. The checker verifies
the resulting cuts in exactly the same way.

It can also reuse a rounded endpoint in the other inequality. For
example, suppose `-2 <= y` and `6*x + 7*y <= 1`. To prove
`7*x + 4*y <= 6`, assume `7*x + 4*y >= 7`. Eliminating `x` gives
`25*y <= -35`, so `y` must be `-2`. Substituting this value back gives
both `6*x <= 15` and `7*x >= 15`. No integer satisfies both.

```sh
out/jihoop check --vc-proof out/round.jvc examples/verified_rounding.jhp
out/jproof out/round.jvc
```

[Replay](../compiler/symbolic/reflect.jhp) recomputes that sum using
the kernel's Boolean case operation and checks the resulting Boolean
equation by reflexivity. It ignores the searcher's derived coefficients.
The widths of the bit adders cover the bounded coefficients and total
weight. This checks arithmetic witnesses. Source lowering, symbolic
execution, generation of obligations, and encoding the arithmetic check
are trusted. To reuse a scalar contract in a theorem, use
[`certificate(f)`](kernel.md#signed-integer-contracts-as-theorems) for
signed inputs satisfying the precondition, or
[`certificate(f, T)`](kernel.md#finite-projections-of-integer-functions)
for a finite model. The signed form also requires successful replay of
the [Core verification conditions](separation.md#reconstruct-verification-conditions-from-core).
Optimization and machine-code correctness remain outside the guarantee.

## Limits

- The checker handles linear arithmetic, scalar copies, branches, returns,
  annotated loops, direct calls and decreasing self-calls. Division by
  a constant of magnitude at most 67,108,864 uses an affine residual, as in
  [binary search](memory.md#binary-search-on-a-slice). For a variable or
  larger divisor, a symbolic product and sign and magnitude cases give
  a conservative approximation. Arbitrary pointer arithmetic and
  unverified calls are unsupported.
- Rounding uses the greatest common divisor of the variable coefficients.
  It rules out `3 * x == 1` and `6 * x - 15 * y == -1`, for example.
  A retry with at most eight variables and 24 rows can strengthen bounds
  using up to four equalities per projection. The
  [packing search](../compiler/symbolic/gap.jhp) also tries up to four
  pairs of opposite bounds. After shifting variables to their bounds,
  it tries up to 128 distinct vectors of upper coefficients. It can
  combine two with positive integer weights whose sum is at most 128.
  With [finite bounds](../compiler/symbolic/bounded_gap.jhp) it also
  tries to round the coefficients to multiples of a common divisor
  from 2 through 128, paying for each adjustment with a bound on
  the corresponding variable. For an equation in up to four variables
  with coefficient magnitudes at most 128 and interval widths below 128,
  it can [tighten an endpoint](../compiler/symbolic/narrow.jhp) up to
  four times. It also tries a grid wider than the whole range to isolate
  one variable. Replay checks each new bound from its premises.
  The search remains incomplete. It can miss the
  impossibility of `47*x + 53*y + 61*z == 539` for nonnegative counts.
  The checker rejects preconditions it proves contradictory but does not guarantee
  a satisfying input. A failed proof need not have a counterexample.
- Each path can introduce up to 32 independent integers, counting
  parameters, modified loop slots, call results, quotients and symbolic
  products. There are separate
  bounds on search work, frame copies, expression depth, coefficients
  and proof weights. Exceeding a limit fails verification. The
  [kernel budgets](compiler.md#cubical-work-limits) also apply.
