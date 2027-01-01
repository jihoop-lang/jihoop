# Native compiler proofs

[한국어](README.ko.md)

Jihoop checks the object code for **16 scalar programs and a lamp
controller** on Linux x86-64, Linux ARM64, Windows x64 and Apple Silicon.
The proofs cover every input word under the instruction models below.
Structural induction also covers the compiler's lowering pass for
expression trees within its depth limit. A separate stack model
composes the 16 scalar functions.

From the repository root, build the checker and submit the real compiler
sources together with the word library and proofs.

```sh
./bootstrap/stage1
out/jihoop prove -- compiler/*.jhl lib/word.jhl proof/*.jhl
```

Any supported host can check all four targets. A full compiler
correctness theorem remains open.

## From source text to a result

The [arithmetic family](scalar_source.jhl) varies the operator in
`def main(x:U64,y:U64):U64=x+y`. It covers `+`, `-`, `*`, `/`, `%`, `<<`,
`>>`, `&`, `|` and `^`. The [branch family](scalar_branch.jhl) varies the
comparison in `def main(x:U64,y:U64)=if x<y then 1 else 0`. It covers
`==`, `!=`, `<`, `>=`, `<=` and `>`. The second family also checks that the
compiler infers a `U64` result.

| Stage | What the paths establish |
| --- | --- |
| [Parsing](single.jhl) | The compiler's `parse` produces the specified declaration and reaches the exact end of the input. The proof unfolds one step of `declarations` and checks the scanner and `readDecl` separately. |
| [Type checking](scalar_source.jhl) | `verify` accepts the parsed file with the expected parameters, result type and expression. |
| [Lowering](scalar_lowering.jhl) | The proof driver calls `entryDefinitions`, `boundary`, `lowerProgram`, `nativeOrder`, `objectProgram` and `xObjectFunctions`. The list contains exactly one binary function with the expected operand slots. |
| [Arithmetic emission](scalar_machine.jhl) | `scalarXCorrect` and `scalarACorrect` connect the source text to the modeled return value of the collected x86-64 or AArch64 function. |
| [Branch emission](scalar_branch_machine.jhl) | `testXCorrect` and `testACorrect` include the comparison, condition direction, branch displacements and both return values. |

The target models check that `xCollect` or `aCollect` produced one body
and a zero runtime service mask. They compare the entire body with
independently specified bytes, including the frame setup, ordered argument
loads, instructions, frame teardown and return. Unrecognized images give
`InvalidScalar`. A valid function returning zero gives `ReturnedScalar(0)`.

The source and target interpretations use unsigned 64-bit operations.
Addition, subtraction and multiplication wrap, shift counts use their
low six bits, and division and remainder yield zero at divisor zero.
The recognizers assume the corresponding semantics of each complete
instruction sequence, including the x86-64 division guard and the
AArch64 remainder selection. The models start with valid arguments in
the expected stack slots.

## Reading back the object code

The [object reader](object_text.jhl) calls the compiler's `compileEntry`
on a single source declaration. It checks for successful compilation
without diagnostics, reads selected ELF, COFF or Mach-O header fields and
extracts the code section using the recorded offset and length.

- [`scalarObjectCorrect`](scalar_object.jhl) checks the bytes for the C
  calling convention and relative function table. It proves the remaining
  bytes equal the collected body for each of the 64 target and operator
  combinations. The body model then gives the source result for every pair
  of `U64` inputs.
- [`lampCorrect`](lamp_machine.jhl) covers `light` from the
  [lamp example](../examples/kernel/lamp.jhl). The model recognizes the
  entire code section and interprets the two branches. For every triple
  of C words, its result matches `light` with each nonzero input taken as
  true. A [separate test](../tests/formats/objects.md) compares both
  declarations with the example and checks the bytes when the CLI compiles
  the full module with its imports.

## Lowering a whole expression into one function

[`checkedLowering`](scalar_depth.jhl) covers every binary tree of the
16 operations above, variables `x` and `y` and arbitrary `U64` constants.
Its premise is `fitsLowering(e, 8192) == true`. The number 8192 is the
depth budget that [`lowerProgram`](../compiler/lower.jhl) gives a function
body. This counts recursive calls, including visits to operand lists.
It places no fixed limit of 8192 on the total number of nodes.

The proof starts with a `Term` constructed by `expressionTerm(e)` as the
body of a two-argument `main`. For every environment and every input pair
it proves that the generated function returns `expressionValue(e, x, y)`
in the model of the intermediate representation (IR).

- [`expressionLowering`](scalar_tree.jhl) uses induction on the tree to
  check the real `lower`, `lowerArgs` and `lowerNode`. Each step preserves
  the entire non-failed compilation plan and produces the specified IR.
- [`expressionFunctions`](scalar_program.jhl) checks `lowerProgram` and
  `nativeOrder`. The result contains exactly one function with two
  parameters, two slots and the ordered body from `expressionIR`.
- [`loweredProgramCorrect`](scalar_ir.jhl) applies an independent IR
  interpreter. It receives only the emitted functions, inputs and depth
  budget. It checks operand order, indices, opcodes and both literal
  arms of each comparison, distinguishing errors from a return of zero.
- [`proveDepth`](scalar_depth.jhl) converts a successful Boolean depth test
  into the paths that discharge the compiler's nonzero guards.

The example `nestedGate()` represents `if x + y < x * 13 then 1 else 0`.
At depth 8 the test fails and the compiler stops. Depth 9 suffices.
Inspect the test and the specified IR on inputs 2 and 4 with these commands.
The first two queries print `true` and `ReturnedScalar(1)`. The last
reports the byte length of the Windows lamp code section, `139`.

```sh
cat compiler/*.jhl lib/word.jhl proof/*.jhl > out/word-proofs.jhl
out/jihoop eval 'fitsLowering(nestedGate(), 9)' out/word-proofs.jhl
out/jihoop eval 'evalIR(9, expressionIR(nestedGate()), 2, 4)' out/word-proofs.jhl
out/jihoop eval 'len(lampText(WinX))' out/word-proofs.jhl
```

This induction starts after parsing and type checking and ends at IR.
It leaves native emission of an entire nested expression open.

## Composing functions

[The composition proof](scalar_composition.jhl) uses `ReadX`, `ReadY`,
`ConstantWord` and binary applications of any of the 16 operations.
`emitSchedule` emits a stack schedule. Each `Invoke` contains the
collected machine image for one separately compiled source program.
Execution identifies the operation from its bytes alone.

`scheduleCorrect` proves by structural induction that evaluating a tree
leaves its result above the original stack before running any supplied
continuation. `scalarComposition` specializes this to an empty stack and
a single result. The schedule is a proof model. Production compilation
of a whole nested expression into one function is outside this theorem.

## Register-returning fast paths

The [instruction selection proofs](selection.jhl) start from eight
specified IR trees, with arbitrary symbol names and function indices.
They check `xFunction` and `aFunction` in freestanding mode, including
the service mask. A near miss with `sum <= x` instead of `sum < x` must
decline the fast path, even when named `addCarry`. At two zero inputs
the former condition would signal an incorrect carry.

| Operation | Modeled outputs |
| --- | --- |
| ADD, ADC, SUB, SBB | Sum or difference and outgoing carry or borrow |
| MUL | Low and high words of the unsigned product |
| ROL, ROR | Rotation by the low six bits of the second operand |
| BSWAP | Reversed bytes |

The [x86-64 model](x86.jhl), [laws](laws.jhl) and
[encoder proofs](emission.jhl) use RAX, RCX and optionally RDX for
operands. RAX and RDX carry results. `BT RDX,0` supplies the incoming
bit for ADC and SBB. `SETB DL` and `MOVZX EDX,DL` capture the outgoing
flag. The [AArch64 model](aarch64.jhl) uses X0, X1 and optionally X2,
returning values in X0 and X1. For subtraction C means no borrow.
`CMP XZR,X2` supplies the complement of the incoming bit to SBCS,
and `CSET LO` recovers the borrow.

The [x86-64](../compiler/x64select.jhl) and
[AArch64](../compiler/a64select.jhl) encoders must match the expected
bytes exactly. For example, `emittedAction` combines the x86-64 encoding
path with the decoder round trip by filling a cubical square. Applying
the register transition to this path connects the emitted functions to
[word arithmetic](../lib/word.jhl) for arbitrary input registers.

Check the standalone x86-64 model and its laws with this command.

```sh
out/jihoop prove -- proof/x86.jhl proof/laws.jhl
```

## Checking that a change is caught

Try a mutation in a scratch copy. Shifting the allocation of every
parameter by one slot makes `scalarLowering` fail with
`refl endpoints differ`.

```sh
cat compiler/*.jhl lib/word.jhl proof/*.jhl > out/word-proofs.jhl
sed 's/Binding(first(ps).name, slot(i))/Binding(first(ps).name, slot(i + 1))/' \
    out/word-proofs.jhl > out/word-mutant.jhl
out/jihoop prove -- out/word-mutant.jhl
```

These independent changes to the original copy should also fail.

| Replace | With | Failure |
| --- | --- | --- |
| `xRegister(0x29, 0, 1)` | `xRegister(0x29, 1, 0)` | Reversed subtraction operands |
| `aChooseReg(0, 0, 31, aNe())` | `aChooseReg(0, 0, 31, aEq())` | Inverted remainder guard |
| `if same(op, "<") then xBelow()` | `if same(op, "<") then xAtMost()` | Non-strict comparison |
| `xRegister(opcode, 0, 1)` | `xRegister(opcode, 1, 0)` | Reversed register operands on the x86-64 fast path |
| `aBool(1, if sub then aLo() else aHs())` | `aBool(1, if sub then aHs() else aLo())` | Inverted carry and borrow flags on AArch64 |
| `Operands(cons(item.code, rest.parts), rest.after)` | `Operands(rest.parts, rest.after)` | Lost operand in `lowerArgs` |
| `Fun(g.gName, n, body.plan.width, body.code)` | `Fun(g.gName, n + 1, body.plan.width, body.code)` | Wrong function arity in `lowerProgram` |
| `if same(op, "-") then ReturnedScalar(x - y)` | `if same(op, "-") then ReturnedScalar(y - x)` | Reversed subtraction in the IR interpreter |
| `runGate(image, arm, left, right)` | `runGate(image, arm, right, left)` | Stack order breaks the path boundary at `i0` |

## What remains outside the proofs

The proof checker, primitive word and byte semantics, calling conventions
and instruction models are trusted. The models assign behavior to
recognized byte sequences. The proofs do not verify individual CPU steps,
the CLI, module loader, complete object metadata, linker or operating
system. General instruction selection, memory allocation and the
correctness of the compiler on its own source remain open.

### The arithmetic behind the high product word

The [natural number proof](../lib/product.jhl) independently derives the
identity for any positive radix b. Let `split(v)` give the remainder
and quotient of v divided by b.

```text
(pl, ph) = split(xl × yl)
(ql, qh) = split(xh × yl + ph)
(rl, rh) = split(xl × yh + ql)
lo       = pl + b × rl
hi       = xh × yh + qh + rh
```

The kernel checks that `lo + b² × hi` equals the product and that
`lo < b²`. The function `digitAt` supplies each division with a range
proof and a reconstruction proof. In `exactProduct` the first parameter
is b − 1, so division by zero is excluded by construction.

```sh
out/jihoop prove -- lib/bits.jhl lib/bits_laws.jhl lib/product.jhl
```

At b = 2³² the machine library and instruction models use the same
high-word identity. For digits below b, each cross product with its
incoming carry is at most (b − 1)² + (b − 1), which fits in a 64-bit
register. The bridge between bit operations and these natural
number splits, including the intermediate register bounds, still needs
a formal refinement proof.
