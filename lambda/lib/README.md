# Words and memory in Jihoop Lambda

[Word arithmetic](word.jhl) and [memory](memory.jhl) are independent
Lambda source files. Combine the ones a program uses with one entry
point. Run these commands from the repository root on x86-64 or AArch64 Linux.
Use a fresh name for each output file.

~~~sh
./bootstrap/jihoop-"$(uname -m)"-linux build lambda --offline
out/jihoop-lambda check -- lambda/lib/*.jhl
out/jihoop-lambda -o out/dot -- lambda/lib/word.jhl lambda/lib/memory.jhl lambda/examples/dot.jhl
printf '\003\0\0\0\0\0\0\0\005\0\0\0\0\0\0\0' | out/dot | od -An -tx1
~~~

The last line gives `0f` followed by fifteen zero bytes. Each 16-byte
record in [dot.jhl](../examples/dot.jhl) contains two little-endian
unsigned 64-bit words. The state transition multiplies them and adds
the full product to two accumulator words, passing the low carry into
the high addition. Each recursive call consumes one record. Reading
from the end preserves the exact sum because every product is
nonnegative. The empty input gives zero. A partial record exits 1 and
overflow beyond 128 bits exits 2. Neither case writes a partial sum.

## Proof libraries

| Sources | Property |
| --- | --- |
| [bits](bits.jhl) and [bits_laws](bits_laws.jhl) | Carry and borrow equations by induction over arbitrary bit columns, interpreted as natural numbers |
| [product](product.jhl) with bits and bits_laws | A two-word product, quotient and remainder bounds for any positive radix |
| [width](width.md) and [width_laws](width_laws.jhl) | Word widths, masking invariants, conversions and checked constructors |
| [bounded](bounded.jhl) and [bounded_laws](bounded_laws.jhl) | A length-indexed image and address type, updates, and the values preserved by an exchange |
| [paths](paths.jhl) and [path_laws](path_laws.jhl) | Inverting transport, recovering both actions, and the round trip for paths |
| [equivalence](equivalence.jhl) and [univalence](univalence.jhl) | Univalence at every universe level via contractible fibers |

The [guide](../README.md) explains which files each example uses.

## Arithmetic

Let M = 2⁶⁴ and let a flag denote 0 or 1. All results below describe
unsigned integers. The equations are over mathematical integers, even
when a machine result wraps.

| Call | Returned fields and meaning |
| --- | --- |
| `addWithCarry(x, y, c)` | sum + M × carry = x + y + c |
| `subWithBorrow(x, y, b)` | difference − M × borrow = x − y − b |
| `addCarry(x, y)`, `subBorrow(x, y)` | Same equations with input flag zero |
| `mulWide(x, y)` | low + M × high = x × y |
| `rotateLeft(x, n)`, `rotateRight(x, n)` | Rotate by n modulo 64 positions |
| `byteSwap(x)` | Reverse the order of eight bytes |
| `popcount(x)` | Number of set bits |
| `countLeadingZeros(x)`, `countTrailingZeros(x)` | Number of zero bits before the first set bit from the specified end, 64 for zero |

The low word of a wide product is the modular product `x * y`. The high
word uses four 32-by-32 multiplications. For B = 2³² the largest partial
product is (B − 1)². Adding one half-word contributes at most B − 1, so
each intermediate cross term stays below B².

## Memory

Offsets are unsigned byte indices, with no alignment requirement.
A range fits when the offset is at most the image length and the
width is at most the remaining length. Checking the subtraction
after the offset comparison avoids a wrapped end address.

| Operation | Result |
| --- | --- |
| `load8`, `load16LE`, `load32LE`, `load64LE` | `WordRead` with `ok` and `value`. A failed read gives false and zero. |
| `encode16LE`, `encode32LE`, `encode64LE` | Bytes containing the low 16, 32 or 64 bits |
| `store8`, `store16LE`, `store32LE`, `store64LE` | `MemoryWrite` with `ok` and `memory`. A failed write gives false and the original bytes. |
| `writeBytes(memory, offset, payload)` | Replace exactly the payload length, even for overlapping input slices |
| `loadWord(memory, offset, width, little)` | Read 1–8 bytes. The width is in bytes. An invalid width fails. |

Use `BE` in place of `LE` for big-endian order. Byte i of a little-endian
word contributes `byte × 256^i`. In big-endian order the exponent is
`width − 1 − i`. A successful write preserves both length and all bytes
outside the selected range. The caller can still use the old value.

The [entry example](../examples/entry.jhl) reads an ELF64 executable
as bytes and finds its entry point and corresponding file offset.

~~~sh
out/jihoop-lambda -o out/entry -- lambda/lib/memory.jhl lambda/examples/entry.jhl
out/entry < out/jihoop-lambda
out/entry < out/entry
~~~

It accepts little-endian x86-64 and AArch64 `ET_EXEC` headers with ordinary 56-byte
program headers. It requires the entry byte to lie in the file-backed
part of an executable load segment. It checks only the fields needed
for that lookup.

## What the kernel checks

The [laws](laws.jhl) use path equality and computation. Parameterized
paths cover arbitrary arguments, including reading a byte after a
write and preserving the memory length. Closed paths exercise specific
boundary cases, such as the largest word product, unaligned loads and
overlapping writes. These checks concern source definitions. They do
not certify every arithmetic equation above or the emitted binary.
