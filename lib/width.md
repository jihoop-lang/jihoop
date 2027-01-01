# Width-indexed words

[width.jhl](width.jhl) defines `Word(n)` for every bit width from 1 to 64.
Use `fst(x)` to read the unsigned bits. The other half of the dependent
pair contains two paths. `fst(snd(x))` proves the width is valid and
`snd(snd(x))` proves that masking the bits to that width leaves them
unchanged. This also works for non-byte widths such as `Word(12)`.

From a source file in `examples/`, import the constructors by relative
path. Both conversions preserve the low byte of `0x80`. Only the signed
conversion extends its high bit into the upper byte.

~~~jhl
import "../lib/width.jhl" { Word, exactWord, zeroExtend, signExtend }

def octet(): Word(8) = exactWord(8, 0x80, refl, refl)
def unsigned(): Word(16) = zeroExtend(8, 16, octet(), refl, refl)
def signed(): Word(16) = signExtend(8, 16, octet(), refl, refl)
theorem unsignedBits(): Path(U64, fst(unsigned()), 0x0080) = refl
theorem signedBits(): Path(U64, fst(signed()), 0xff80) = refl
~~~

## Choosing a constructor

| Expression | Result |
| --- | --- |
| `exactWord(8, 255, refl, refl)` | The kernel checks the width and the input range. Replacing 255 with 256 fails at the second proof. |
| `checkedWord(8, x, refl)` | A runtime check returns `InRange` with a word for x ≤ 255 and `Overflow` otherwise. |
| `wordOr(8, result, octet())` | Extract the checked word, using the supplied fallback on overflow. |
| `truncateWord(8, x, refl)` | Keep the low eight bits, including for out-of-range x. |

A literal width admits `refl` exactly when it lies in 1…64. A generic
function can take `valid: WidthProof(n)` explicitly or recover it from
an existing `Word(n)`. The kernel reduces `(x & m) & m` to `x & m`,
which proves the mask invariant of `truncateWord` even for variable
widths and values.

## Semantics

Write M = 2ⁿ and u = `fst(x)`. The signed value s is u when u < M/2,
and u − M otherwise. All equations use mathematical integers.

| Operation | Meaning |
| --- | --- |
| `wordAdd`, `wordSub`, `wordMul` | Sum, difference and product modulo M, with both inputs at width n |
| `negative`, `signedLess` | Compare s with zero or the other signed operand |
| `narrow(n, m, x, valid, smaller)` | u modulo 2ᵐ, with m ≤ n |
| `zeroExtend(n, m, x, valid, wider)` | u at width m, with n ≤ m |
| `signExtend(n, m, x, valid, wider)` | s modulo 2ᵐ, with n ≤ m |
| `wordShl(n, x, k)` | u × 2ᵏ modulo M |
| `wordShr(n, x, k)` | ⌊u / 2ᵏ⌋ |
| `wordSar(n, x, k)` | ⌊s / 2ᵏ⌋ modulo M |

Conversions check the destination width and the direction separately.
For any count k ≥ n both logical shifts return zero. Arithmetic right
shift returns all ones for a negative input and zero otherwise.
This includes k = 64 and larger counts. The implementation handles
that boundary before the primitive `U64` shift can wrap its count.

## Check the laws and run a sensor decoder

~~~sh
out/jihoop prove lib/width_laws.jhl
out/jihoop build -o out/temperature examples/width.jhl
printf '\365\340' | out/temperature
~~~

The [decoder](../examples/width.jhl) reads two bytes in big-endian
order. The top 12 bits represent a signed temperature in sixteenths
of a degree Celsius. The low four bits must be zero. The bytes
`f5 e0` encode −162 sixteenths and print `-10.1250 C`. A malformed
frame exits 1 and writes a diagnostic to stderr.

The [laws](width_laws.jhl) include closed boundary cases and proofs
for arbitrary words. In `checkedRoundTrip`, cubical composition joins
the successful check to the range proof, showing that every input word
survives validation with its bits intact for every fallback.

To see a rejected proof, put the following in a separate file under
`examples/` and run `out/jihoop check` on that file. The two masks differ,
so the types cannot be identified by reflexivity.

~~~jhl
import "../lib/width.jhl" { Word }

theorem wrongWidth(): Path(Type, Word(8), Word(16)) = refl
~~~

## Freestanding arithmetic

The [12-bit bias example](../examples/object_width.jhl) adds two
12-bit values modulo 4096, then sign-extends the result to 64 bits.
Its C signature is `uint64_t jihoop_main(uint64_t sample, uint64_t bias)`.

~~~sh
out/jihoop prove examples/object_width.jhl
out/jihoop object -o out/bias.o examples/object_width.jhl
~~~

The [object pass](../compiler/x64scalar.jhl) checks the entire reachable
call graph before using a single word to represent a product. Every
trailing component must reduce to a literal zero in this representation.
The erased path witnesses meet this condition. Recognized two-register
arithmetic operations keep their own calling convention. General products
that would require an allocator remain outside the freestanding ABI.
The [Apple Silicon guide](../docs/macos.md) shows how to link a C caller
against an object that also takes an immutable byte range.
