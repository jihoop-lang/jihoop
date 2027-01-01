# Checking the x86-64 word encoders

From the repository root on x86-64 Linux, check the model on its own
and then check the compiler and library against it. A successful check
is silent.

```sh
./bootstrap/jihoop-"$(uname -m)"-linux build lambda --offline
cat lambda/proof/x86.jhl lambda/proof/laws.jhl | out/jihoop-lambda check

cat lambda/compiler/common.jhl lambda/compiler/x64code.jhl \
    lambda/compiler/x64select.jhl lambda/lib/word.jhl \
    lambda/proof/x86.jhl lambda/proof/laws.jhl lambda/proof/emission.jhl \
    > out/word-proofs.jhl
out/jihoop-lambda check < out/word-proofs.jhl
```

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

The checks assume the modeled instruction semantics, valid stack
arguments and the specified calling convention. They leave hardware
behavior, the compiler's pattern matcher, record allocation and linking
outside the proof. Both the model and library use the same base-2³²
identity for the high product word. Their agreement alone does not
prove that identity over arbitrary-precision integers.
