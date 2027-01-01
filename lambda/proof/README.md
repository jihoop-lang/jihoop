# Checking the x86-64 and AArch64 word encoders

From the repository root on x86-64 or AArch64 Linux, check the word
model on its own and then check both backends against it. Each host can
check both instruction sets. A successful check is silent.

```sh
./bootstrap/jihoop-"$(uname -m)"-linux build lambda --offline
out/jihoop-lambda check -- lambda/proof/x86.jhl lambda/proof/laws.jhl

cat lambda/compiler/*.jhl lambda/lib/word.jhl lambda/proof/*.jhl \
    > out/word-proofs.jhl
out/jihoop-lambda check < out/word-proofs.jhl
```

## x86-64

[The model](x86.jhl) describes eight complete register-returning functions.
The decoder checks stack offsets, register choices, instruction widths,
flag handling and the final `RET`. It rejects extra or missing bytes.
`Registers` describes the operands after the argument loads. RAX holds
the first word, RCX the second and RDX the optional third. CF is the
only flag in the model.

| Instruction | Result |
| --- | --- |
| ADD, ADC | RAX holds the sum and RDX holds the outgoing carry |
| SUB, SBB | RAX holds the difference and RDX holds the outgoing borrow |
| MUL | RDX and RAX hold the high and low words of the unsigned product |
| ROL, ROR | RAX holds the rotation by the low six bits of RCX |
| BSWAP | RAX holds the reversed bytes |

[The laws](laws.jhl) check decoding, malformed encodings and equations
on register values. For ADC and SBB, `BT RDX,0` loads the incoming bit.
A separate `SETB DL` and `MOVZX EDX,DL` pair captures the outgoing flag.

[The binding proofs](emission.jhl) compare the actual
[backend encoders](../compiler/x64select.jhl) with the model byte for
byte. `emittedAction` composes that equality with the decoder round trip
using a cubical square. Applying the transition to the resulting path
connects each encoded function to [word arithmetic](../lib/word.jhl)
for arbitrary input registers.

Try reversing the operands of the backend's register encoder. The
following check must fail with `refl endpoints differ`.

```sh
sed 's/xRegister(opcode, 0, 1)/xRegister(opcode, 1, 0)/' out/word-proofs.jhl |
  out/jihoop-lambda check
```

## AArch64

[The AArch64 paths](aarch64.jhl) decode each complete
[register-returning leaf](../compiler/a64select.jhl) and lift its
decoder path through the same arithmetic equations. The three input
slots now denote X0, X1 and X2. X0 returns the first word. X1 returns
the carry, borrow or high product word when a second result is needed.

After subtraction, C means *no borrow*. `CMP XZR,X2` supplies the
complement of the incoming Boolean to `SBCS`. `CSET LO` then converts
the outgoing C to a borrow. Exchanging the conditions used by `CSET`
breaks the decoder proof.

```sh
sed 's/aBool(1, if sub then aLo() else aHs())/aBool(1, if sub then aHs() else aLo())/' \
    out/word-proofs.jhl | out/jihoop-lambda check
```

## Instruction selection

The [selection theorems](selection.jhl) give the real `xFunction` and
`aFunction` emitters eight specified IR trees, in freestanding mode.
Each path quantifies over the function name and function index. It
checks the entire returned `XText`, which includes the instruction bytes
and the mask of required runtime services. These bytes are the inputs to
the decoder proofs above. The expected service mask is zero.

Two further theorems check that the fast path declines a near miss.
Using `sum <= x` for the outgoing carry sets it incorrectly when both
inputs are zero. Naming this function `addCarry` cannot force a match.

## Scope

The checks assume the modeled instruction semantics, valid stack
arguments and the specified calling convention. They cover the listed
IR shapes. Parsing, lowering, the general correctness of the matcher on
other trees, hardware behavior, allocation and linking remain outside
the proofs. The model and machine library use
the same base-2³² identity for the high product word.

## The arithmetic behind the high word

The [natural number proof](../lib/product.jhl) independently derives
the identity for any positive radix b. Let `split(v)` give the remainder
and quotient of v divided by b. The proof uses four partial products.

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
out/jihoop-lambda check -- lambda/lib/bits.jhl lambda/lib/bits_laws.jhl lambda/lib/product.jhl
```

For b = 2³² the inputs to each split fit in a 64-bit register when the
input digits are below b. For example, each cross product plus a carried
digit is at most (b − 1)² + (b − 1). The conversion between machine
bit operations and natural-number splits, including these bounds on
intermediate registers, has no formal refinement proof here.
