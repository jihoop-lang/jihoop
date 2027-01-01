# Programming in Jihoop 0.32

[한국어](language.ko.md) · [Modules](modules.md) · [Proof tactics](tactics.md) · [Memory](memory.md) · [Compiler](../compiler/) · [Build from source](bootstrap.md)

A program describes values. A theorem is an opaque definition whose type
states a property of those values. The compiler itself passes through the
same cubical type checker.

## First program

Try the [greeting](../examples/hello.jhl) in a source checkout. Run
`./bootstrap/stage1` to create `out/jihoop` on Linux or Apple Silicon.
On Windows run `.\bootstrap\stage1.ps1`. In a binary package use the
compiler in `bin` wherever this guide says `out/jihoop`.

```jhl
import "@std/console.jhl" as Console

def greeting(name: Bytes): Bytes =
    "Hello, " ++ (if len(name) == 0 then "Jihoop" else name) ++ "!"

theorem helloAda(): Path(Bytes, greeting("Ada"), "Hello, Ada!") = refl

def main() = do
    let name ← Console.readLine()
    Console.println(greeting(name))
```

```sh
out/jihoop check examples/hello.jhl
out/jihoop eval 'greeting("Ada")' examples/hello.jhl
printf 'Ada\n' | out/jihoop run examples/hello.jhl
out/jihoop prove examples/hello.jhl
```

`check` succeeds silently. `eval` displays the value `"Hello, Ada!"`.
`run` prints the greeting and a newline. Change the greeting without
changing the theorem and the checker reports the two different values.

`++` concatenates byte strings. `do` passes the rest of the block to
the preceding function as a callback. Both `←` and `<-` work. Here the
result is a [Process](tool.md). Only the generated host adapter interprets
its requests. `greeting` is a plain function and needs no terminal.
[Value lifetime](memory.md) follows the same rule inside a callback as
in an ordinary expression.

## Build a project

```sh
out/jihoop run examples/closure.jhl
out/jihoop build -o out/answer examples/closure.jhl
out/answer
out/jihoop build --target aarch64-linux -o out/answer-arm examples/closure.jhl
```

Both local programs print `42`. Without an explicit target, `build`
uses the host. See [targets](targets.md) for Windows, macOS and board
images. Use a new destination for `-o`. Without an output path, a build
writes the image to stdout unless the project specifies an output.
A shell redirection can overwrite a file before the compiler starts.

The compiler follows imports from an entry file. [File modules](modules.md)
provide local names, aliases and public re-exports. For an explicit list,
put all files after `--`. Plain files without imports or visibility markers
share a namespace. Declarations may refer to later definitions. If no
entry is given, `check` uses `jihoop.project` or reads stdin when there is
no project entry. A source error exits 1 and reports the filename, line
and byte column on stderr.

Use a single `-` for source on stdin even inside a project. Relative
imports start at the current directory. The project's package mappings
still apply, while its default entry and output are ignored.

```sh
printf 'def main(): Bytes = "42\\n"\n' | out/jihoop run -
printf 'theorem twice(): Path(U64, 21 + 21, 42) = refl\n' | out/jihoop prove -
```

This works with `check`, `prove`, `build`, `run`, `object`, `header` and
`verify`. The compiler reads through end of input. To send input to the
program itself, name a source file. `run - -- Ada` still passes `Ada` as
an argument. A source lock requires files on disk.

## Using libraries

The [collection example](../lib/data/README.md) counts lines in input
order. The [text example](../lib/text/README.md) validates UTF-8 and
counts Unicode scalar values.

```sh
printf 'red\nblue\nred\n' | out/jihoop run examples/collections.jhl
printf '한글🙂' | out/jihoop run examples/utf8.jhl
out/jihoop run examples/slots.jhl
out/jihoop run examples/ring.jhl
```

The [slot example](indexed.md) distinguishes empty slots from initialized
ones using a Boolean index. The [ring tactic](ring.md) builds proofs of
commutative ring identities. For older programs, [`jihoop port`](port.md)
converts a supported pure `.jhp` project into a tree of `.jhl` sources.

## Functions and proofs

```jhl
def plus(x: U64): U64 -> U64 = λ y: U64 => x + y
def twice(f: U64 -> U64, n: U64): U64 = f(f(n))
def identity(A: Type, x: A): A = x

def checked(n: U64): Sigma(x: U64, Path(U64, x, n)) =
    (n, refl)

def answer(): U64 = fst(checked(twice(plus(20), identity(U64, 2))))
theorem answerIs42(): Path(U64, answer(), 42) = refl
```

Use `\` or `λ` for a lambda, `->` or `→` for an arrow. Apply
a function with `f(x)(y)` or `f(x, y)`. A supplied prefix may yield
a function waiting for the remaining arguments. Use `let x = expression in body` and
`if condition then yes else no` for local definitions and branches.
Identifiers are ASCII. Comments begin with `//`.

`Type` is `Type(0)`, whose type is `Type(1)`. A dependent function
`Pi(x: A, B)` can mention x in B. A dependent pair `Sigma(x: A, B)`
has projections `fst` and `snd`. `Path(A, x, y)` asks for a path from
x to y. A reflexivity proof succeeds when the kernel can compute that
the endpoints agree. Try changing 42 to 41.

An [implicit parameter](implicit.md) can be a type or an endpoint.
[Universe parameters](../examples/levels.jhl) range over natural levels.
For instance, `def id.{u}[A: Type(u)](x: A): A = x` works for both
`id(true)` and `id(Bool)`. These calls use levels 0 and 1 respectively.
`Type.{u+1}` contains `Type(u)`. The function type between types at
levels `u` and `v` lives at `max(u,v)`. Supply `id.{1}[Type](Bool)`
when inference needs help. Levels do not affect generated values.

```jhl
data Empty = {}
def absurd[A: Type](e: Empty): A = match e with end
opaque twice(x: U64): U64 = x + x
theorem doubleNeg(b: Bool): Path(not(not(b)), b) by decide
theorem sym[A: Type, x: A, y: A](p: Path(x, y)): Path(y, x) by { rw p; refl }
```

An empty match needs an expected type or a motive. An `opaque` body is
checked and executable. Conversion keeps the name opaque. In a proof
block, use `intro` for parameters, `cases b` for both Boolean cases,
`rw p` or `rw <- p` to rewrite along a path, and `exact e` or `refl`
to finish. `decide` tries reflexivity and at most eight Boolean splits
along each branch. Every generated term is checked. Write `?` to see
the local context and goal. A hole prevents compilation.

A dimension variable in `path i => body` ranges over the interval.
Use `papp(p, i)` for path application and `i0`, `i1`, `rev`, `meet`,
`join` for dimension expressions. The checker verifies both endpoints.
`PathP` varies the carrier along a line. `comp` and `hcomp` check the
base, sides and overlaps. A dimension cannot be used as a Boolean.
The [cubical example](../examples/cubical.jhl) builds a path of types from
an equivalence with inverse laws. Transporting along it actually negates
a Boolean in the generated executable.

The [inverse transport library](../lib/paths.jhl) derives an equivalence
from a path in `Type`. The [round-trip proofs](../lib/path_laws.jhl)
show that `ua(pathToEquiv(A, B, p))` equals `p` and that going the
other way recovers both functions pointwise. The primitive `Equiv`
also stores two supplied inverse laws. These proofs do not identify
arbitrary choices of those laws. The [wire codec](../examples/inverse.jhl)
computes both directions and prints `YX XY`.

```sh
out/jihoop check lib/path_laws.jhl
out/jihoop build -o out/inverse examples/inverse.jhl
printf 'XY' | out/inverse
```

### Univalence at every universe level

The [equivalence library](../lib/equivalence.jhl) uses the usual
contractible-fibers definition. An equivalence contains a function
`f : A -> B`. For each `y : B` it gives a center of the fiber
`Sigma(x: A, Path(B, f(x), y))` and a path from that center to
every point of the fiber.

The [univalence theorem](../lib/univalence.jhl) proves that sending a
path of types to transport is itself an equivalence. For any
`A, B : Type(u)` and `e : Equivalence(A, B)` it contracts the type

```jhl
Sigma(p: Path(Type(u), A, B), Path(Equivalence(A, B), pathToEquivalence(A, B, p), e))
```

This type lives in `Type(u+1)`. The proof uses the existing cubical
rules for Glue and `ua`. The [pin example](../examples/univalence.jhl)
uses both projections of the contraction in proofs. At runtime it uses
the computational map and its chosen inverse. Input `1` prints `low 1`.

```sh
out/jihoop build -o out/pin examples/univalence.jhl
printf 1 | out/pin
```

### Higher paths at runtime

The [circle](../examples/circle.jhl) is a higher inductive type with
point `circleBase()` and path `circleLoop()`. Both `circleRec` and
`circleInd` check a point and a compatible loop. The example defines a
family over the circle in which going around the loop once swaps two
sheets. The program computes the swap, and the kernel checks that
going around twice gives the original value.

The [channel example](../examples/paths.jhl) chooses a path at runtime.
A universe path carries maps in both directions. With empty input the
path fixes red. With nonempty input its forward action gives green and
its reverse gives blue. The [Kan example](../examples/kan.jhl) checks the
order of three actions across a universe box.

In the circle example an input starting with `0` selects the constant
path. Empty input selects the generating loop. The [extractor](../compiler/lower_choice.jhl)
computes both actions before erasing the path witness, then emits a
branch on the input Boolean. This also works for visible choices of
[paths through functions or pairs](../tests/choices.jhl).

Specialization handles a direct `transport` over a local choice or a
transparent definition that transports along its first value parameter.
Each alternative must reduce to executable code. Unresolved higher
eliminations and opaque theorems used as executable universe paths
fail at build time. Use a checked `def` for an action.

## Branch evidence

```jhl
def checkedAt(b: Bytes, i: U64, h: Path(Bool, i < len(b), true)): U64 =
    at(b, i)

def lookup(b: Bytes, i: U64): U64 =
    if i < len(b) as h then checkedAt(b, i, h) else 256
```

In `if test as h then yes else no`, the type of `h` is
`Path(Bool, test, true)` in the first branch and
`Path(Bool, test, false)` in the second. Each branch sees the evidence
for its own outcome. A witness cannot escape the scope of its branch
in an inferred type. The code generator emits an ordinary conditional.

Use `if test motive P then yes else no` when the result type depends
on the outcome. The branches have types `P(true)` and `P(false)`,
and the whole expression has type `P(test)`. Both annotations can
appear together in the order `as h motive P`.

## Inductive data

```jhl
data Tree(A: Type) = Leaf(value: A) | Fork(left: Tree(A), right: Tree(A))

def sum(t: Tree(U64)): U64 =
    match t with
        Leaf(x) => x,
        Fork(l, r) => sum(l) + sum(r)
    end
```

Type arguments on a constructor are explicit, as in `Leaf(U64, 21)`.
Patterns bind just its fields. Reordering branches is allowed. Each
constructor must have exactly one branch. The [tree example](../examples/tree.jhl)
maps a closure across a polymorphic tree. [Induction](../examples/induction.jhl)
defines Peano numbers and proves right identity and associativity of
addition with `match n motive (λ k: Nat => ... ) with ... end`. The
motive specifies the result type for each possible constructor.
[Safe byte access](../examples/safe_byte.jhl) pairs a machine word with
a proof that it is a valid index into a particular memory image.

[Transport](../examples/transport.jhl) shows how composition computes
on functions and dependent pairs. An argument moves backwards along
a path of domains. The second component of a dependent pair follows
the first component through intermediate fibers. A transport through
[lists and inductive data](../examples/transport_data.jhl) follows the
parameters in each constructor field. The example moves a runtime
Boolean under a nested packet constructor and a list.

When the constructor is unknown at compile time, the extractor emits
one [mapping function per family](../compiler/lower_map.jhl). Its closure
carries an action for each type argument. Lists use two tail-recursive
loops. The [wire example](../examples/transport_runtime.jhl) flips an input
sequence of ASCII bits by transporting a signal through an equivalence.
[Reverse Glue](../examples/reverse_glue.jhl) uses a path supplied by the
inverse law when repacking a value does not compute to the original.

## Proving a small compiler correct

The [stack compiler](../examples/verified_stack.jhl) translates expressions
into a stack program. Its induction theorem quantifies over an expression
`e`, any remaining program `k` and any initial stack `s`.

```text
execute(emit(e, k), s) = execute(k, Push(evaluate(e), s))
```

The proof connects two induction hypotheses by filling a cubical square.
Swapping the operands in the target operation breaks the proof. This
theorem covers the example's expression compiler. The native compiler
has a separate set of [instruction proofs](../proof/README.md).

## Total recursion

A recursive component may call itself or another member only on a
strictly smaller first value argument, after leading type parameters. A positive U64 admits subtraction by
one, division by a literal at least two, or a nonzero masked right
shift. A nonempty list admits its tail. Matching an inductive value gives access to its smaller constructor fields. The checker follows guards on
the relevant branch. Underflow from zero and the empty-list tail would
break the measure, so an unguarded recursive call is rejected.

```jhl
def fill(n: U64, b: Bytes): Bytes =
    if n == 0 then b else fill(n - 1, store(b, n - 1, n + 64))

def main(input: Bytes): Bytes = cat(fill(len(input), input), input)
```

For input `abc` the answer is `ABCabc`. Both versions of the input
remain observable. The [ownership pass](../compiler/x64ownership.jhl)
can use a private buffer for the loop and a single machine store per
iteration.

## Machine values and the process boundary

| Form | Meaning |
| --- | --- |
| `U64` | Unsigned integers modulo 2⁶⁴. Division and remainder by zero both give zero. Shifts mask their count to six bits. |
| `Bool` | `true`, `false`, `not`, short-circuit `&&` and `\|\|` |
| `Bytes` | Counted bytes, including zero. Literals accept `\xNN`, `\n`, `\r`, `\t`, `\\`, `\"`. |
| `len(b)`, `at(b,i)` | Length and unsigned byte. Out-of-range reads give zero. |
| `byte(x)`, `store(b,i,x)` | Low eight bits. An out-of-range update preserves b. |
| `slice(b,i,n)`, `a ++ b` or `cat(a,b)`, `same(a,b)`, `joinBytes(xs)` | Clamped slice, concatenation, content equality and bulk concatenation |
| `List[A]` | `nil[A]()`, `cons(x,xs)`, `empty(xs)`, `tail(xs)`, `headOr(xs,default)` |
| `record R(a: A, b: B)` | Strictly positive, immutable fields with constructor `R(a,b)` and projection `r.a` |

A simple `main` accepts any prefix of `(Bytes, List[Bytes], U64)`. These
values are the standard input, command arguments without the executable
name and [target identifier](targets.md). The result can be a `U64` exit
code, `Bytes` for stdout, or `record Output(status: U64, stdout: Bytes,
stderr: Bytes)`. The [binary frame](../examples/frame.jhl) shows how to
return a failure.

For [interactive I/O](tool.md) a `main` returning `Process` takes no
arguments, a `List[Bytes]`, or a `List[Bytes]` and the target identifier.
The generated adapter performs requests. A function never reads hidden
process state.

### Input files as values

A program that consumes a complete list of named inputs can use this
entry shape. The example copies the first file and returns empty bytes
when given an empty list.

```jhl
record Source(name: Bytes, contents: Bytes)
record Output(status: U64, stdout: Bytes, stderr: Bytes)
def main(files: List[Source], args: List[Bytes], machine: U64): Output =
    let file = headOr(files, Source("", "")) in
    Output(0, file.contents, "")
```

Here only the caller can name a file. The adapter consumes `-o NEW`
before the first `--` and passes through the remaining arguments before
the separator. Every argument after it names a source, even `-o`.
A bare `--` passes an empty list. Without the separator, the single
source has an empty name and contains stdin. A lone `--help` or
`--version` receives an empty list without waiting for input. These
conventions apply only to this entry shape.

With `-o`, a nonzero result leaves the destination untouched. A failed
read exits 66. Failure to create a new file exits 73. A failed result
write exits 74 and may leave a partial new file. Malformed or repeated
`-o` options exit 2. The caller can never be asked by the returned
`Output` to open an additional path.

## Words with a checked width

[Word(n)](../lib/width.md) pairs a U64 with paths showing that
`1 <= n <= 64` and masking to n bits leaves the value unchanged.
`exactWord` requires both proofs. `truncateWord` computes the low bits,
and `checkedWord` returns a sum that reports a possible overflow.
Narrowing and signed or unsigned widening check their direction.
The [sensor example](../examples/width.jhl) decodes a signed 12-bit reading.
The input below gives `-10.1250 C`.

```sh
out/jihoop build -o out/sensor examples/width.jhl
printf '\365\340' | out/sensor
```

## Exact addition and subtraction

The [bit operations](../lib/bits.jhl) work on any finite number of bit
columns. The [proofs](../lib/bits_laws.jhl) interpret words as inductive
natural numbers. For n columns, inputs x and y, incoming bit c and
outgoing flag f, they establish

- `sum + f × 2ⁿ = c + x + y` for addition
- `x + f × 2ⁿ = c + difference + y` for subtraction

Both inductions include zero columns. The example computes `1000`
with carry 1 and `1110` with borrow 1. These proofs concern the ripple
algorithms. The register encoders have separate proofs below.

```sh
out/jihoop build -o out/ripple examples/ripple.jhl
printf '1011 1101\n' | out/ripple
```

## Multiplication with a high word

The [natural number model](../lib/product.jhl) splits each argument into
two parts at a positive radix b. The value of the first argument is
`xl + b × xh`. The same definition applies to the second. For their
product, `exactProduct` computes lo, hi and a distance d together with
proofs of both equations.

- `lo + b² × hi = (xl + b × xh) × (yl + b × yh)`
- `d + lo = b² − 1`

The second equation bounds the low word and makes hi the exact quotient.
The [decimal example](../examples/product.jhl) uses b = 10. The input
`9973` multiplies 99 by 73 and prints `7227`. The example uses unary
numbers for clarity. Use [mulWide](../lib/word.jhl) for machine words.
The [instruction checks](../proof/README.md) describe the remaining assumptions.

```sh
out/jihoop build -o out/product examples/product.jhl
printf '9973\n' | out/product
```

## Memory indexed by length

In the [bounded memory library](../lib/bounded.jhl), `Image(n)` stores bytes
and a length proof. `Address(n)` requires an index below n. A write of
a `Word(8)` returns another `Image(n)`, preserving the validity of
all existing addresses. The [laws](../lib/bounded_laws.jhl) show that
reading the updated address gives the written value and that a distinct
address retains its old value. Further proofs apply those two rules to
a byte exchange.

The [port example](../examples/ports.jhl) exchanges the two UDP ports.
It requires at least eight bytes and prints
`00 35 1f 90 00 09 00 00 58` in the following test.

```sh
out/jihoop build -o out/ports examples/ports.jhl
printf '\037\220\000\065\000\011\000\000X' | out/ports | od -An -tx1
```

## Reactive programs and freestanding code

The [stream example](../examples/stream.jhl) normalizes CR, LF and CRLF.
It declares `record Transition(next: U64, output: Bytes)` and a pure
`main(state: U64, input: U64): Transition`. The driver starts at state
zero and calls the function once per byte. It writes each response
without waiting for EOF. Only the next U64 crosses the step boundary,
so the driver can reclaim all temporary storage after each response.

```sh
out/jihoop build -o out/filter examples/stream.jhl
printf 'one\r\ntwo\r' | out/filter
out/jihoop object -o out/pages.o examples/object.jhl
```

The [object example](../examples/object.jhl) defines page rounding with
an overflow-safe formula. [`object` and `header`](abi.md) emit a matching
object and header for the selected C ABI. `jihoop_main` accepts up to six
`U64` or `Bool` arguments. An optional leading `Bytes` takes two argument
slots, leaving space for up to four more words.

The [UDP example](../examples/object_bytes.jhl)
exports `uint64_t jihoop_main(const unsigned char *data, uint64_t length, uint64_t offset)`.
The caller must keep the range readable and unchanged for the whole call.
The view uses a stack descriptor and borrows the bytes without copying.
A null pointer is valid only when the length is zero. The compiler rejects a reachable computation that
requires an allocator or OS runtime. The emitted object has no startup
code, syscalls or external library dependencies.

A [12-bit adder](../examples/object_width.jhl) uses the same checked
`Word(12)` definitions as the sensor. The compiler checks the whole
call graph before representing a value with erased trailing fields as
one machine word. No allocation is needed in the resulting object.

```sh
out/jihoop object -o out/bias.o examples/object_width.jhl
```

### Higher-order functions without a heap

The [two-channel example](../examples/object_fold.jhl) calls the same
recursive accumulator twice with different functions. For each complete
pair of bytes it adds `a × left + b × right` modulo 2⁶⁴. An odd byte
at the end is ignored. One of its functions captures another function.

```sh
out/jihoop object -o out/fold.o examples/object_fold.jhl
out/jihoop test object
```

```c
#include <stdint.h>
extern uint64_t jihoop_main(const unsigned char *samples, uint64_t length,
                            uint64_t a, uint64_t b);
```

When the compiler can determine the function at each call site, it
[specializes the callee](../compiler/lower_object.jhl) and passes captured
values as ordinary arguments. A recursive call can reuse the same code
with different values. A closed function takes no environment slots.
The freestanding subset excludes calls through a function selected at
runtime and recursion that grows the captured environment indefinitely.
Ordinary executables can allocate closures for both cases.

### Returning a state and a result

A two-field record of `U64` or `Bool` returns two 64-bit integers in
field order. Linux x86-64 uses RAX and RDX. ARM64 uses X0 and X1. On Windows
the caller supplies a hidden pointer to the result. A Boolean occupies a full
word with value 0 or 1. The [ring reader](../examples/object_pair.jhl)
returns the next cursor and a byte. An invalid cursor is preserved and
the byte slot contains 256.

```sh
out/jihoop object -o out/ring.o examples/object_pair.jhl
```

```c
#include <stdint.h>
struct sample { uint64_t next, value; };
extern struct sample jihoop_main(const unsigned char *, uint64_t, uint64_t);
```

Build a pair in return position, including under `let` and `if`.
A tail call can forward the result of a recognized arithmetic operation
such as `mulWide`. Some [local records](../tests/storage-fields.jhl) can
be split into fields. Others need a representation that freestanding
code cannot provide. With a system C compiler, try the [multifunction
ABI test](../tests/formats/README.md).

## Check and reproduce the compiler

The [compiler proofs](../proof/README.md) relate 16 scalar programs and
the [lamp function](../examples/kernel/lamp.jhl) to models of their
object code on all four targets. Induction covers lowering expression
trees up to a checked depth. Start with the smaller
[stack machine](../examples/verified_stack.jhl).

```sh
out/jihoop prove examples/verified_stack.jhl
out/jihoop prove -- compiler/*.jhl lib/word.jhl proof/*.jhl
out/jihoop build selfhost -o out/next
cmp out/jihoop out/next
out/jihoop test
```

The [bootstrap guide](bootstrap.md) describes the four native seeds
and their provenance. `build selfhost` reads the sources in `compiler`
in bytewise name order. Jihoop's own `main` goes through the regular
program entry checks and code generation.

## Trust and limits

This is an experimental cubical calculus. It supports explicit universe
levels, Pi, Sigma, positive records, lists, computational paths, a
free De Morgan interval, composition and a computational fragment of
Glue and univalence. The checker may leave open computations stuck or
reject a term at an implementation limit. The extractor rejects a
reachable cubical eliminator that cannot be reduced to executable code.
Universe paths can have an observable runtime action.

The [instruction selector](../compiler/x64select.jhl) recognizes complete
arithmetic expression trees, including flag formulas. All other trees
take the general compilation path. A scope or kernel judgement about a
source term does not establish machine-code correctness. The seed,
kernel, extraction, emitter and process boundary still require trust.
Byte-for-byte bootstrap comparison tests reproducibility.

[Collection](memory.md) can pause execution. Large inputs, deep recursion
and allocations can still exhaust resources. [Board and C entries](stack.md)
must be compilable without a heap. The [systems examples](../lib/README.md)
cover a 128-bit accumulator, endian conversion and ELF entry lookup.
