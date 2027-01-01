# How long values live

[한국어](memory.ko.md) · [Resource checks](stack.md) · [Running a program](targets.md)

A value is immutable and stays usable wherever the program can refer to
it. This includes a callback waiting for input. There is no allocator
setting, lifetime annotation or manual release operation.

```jhl
def remember(data: Bytes): U64 -> Bytes =
    let saved = slice(data, 1, 2) in
    λ n: U64 => slice(saved, 0, n)

def main(): Bytes =
    let original = "abcdef" in
    let saved = remember(original) in
    let edited = store(original, 2, 88) in
    saved(2) ++ " " ++ edited

theorem kept(): Path(Bytes, main(), "bc abXdef") = refl
```

The closure still sees `bc` after the edit. `slice` can share storage.
`store` returns a new value. When there is a single private owner, the
compiler can reuse the old buffer.

A tiny field should not keep an entire file alive. An escaping slice
of up to 8 bytes fits in the space used by a view. For a source of
at least 4 KiB, the native runtime also copies slices of up to 256 bytes.
It uses the length after clipping to the source. Larger views can still
retain their original payload. For an independent copy of an arbitrary
range, use `joinBytes(cons(view, nil[Bytes]()))`. These thresholds are
implementation details. The [fragment test](../tests/fixtures/fragments.jhl)
keeps a field from each of 96 different MiB-sized records.

## What runs

- The [storage pass](../compiler/lower_storage.jhl) places eligible local
  record fields, one-byte values and read-only views in the current frame.
  [Ownership analysis](../compiler/x64ownership.jhl) also handles certain
  tail-recursive buffer updates. These optimizations are shared by the
  x86-64 and ARM64 code generators.
- A call returning just a word can release temporary allocations all at
  once. For example, computing a length can discard an intermediate
  concatenation. A byte stream can do this after delivering each output
  because only a word crosses to the next step.
- All four hosted targets use the same [tracing algorithm](../compiler/heap_trace.jhl)
  and [block reclamation](../compiler/heap_sweep.jhl). When the current
  allocation block fills and the growth allowance is spent, the running
  thread saves its registers and scans the active stack. It follows
  references through reachable objects and retains backing storage for
  views. A private table records interior references. Up to 248 aligned
  bytes, an allocation's size fits in that same table. Larger allocations
  use an extra word. [Boundary cases](../tests/fixtures/spans.jhl) exercise
  both layouts. Reclamation frees whole dead mappings and never moves
  live values. A new allocation of at least one MiB gets a separate
  mapping. With a previous block available, small allocations continue
  in that block so they cannot pin the new mapping.
- Collection can pause execution. A word that happens to look like an
  address can keep storage alive. One live object can also hold a whole
  mapping. Large live data, deep calls and long computations can still
  exhaust memory. No fixed bound on time or total memory is implied.
- A board image or C object has no host allocator. The same operations
  must fit into values, registers and stack slots. A dependency on a
  runtime allocation is a compile error. Use [`verify`](stack.md) to
  check a function in isolation and require a known stack bound.

## Try it

[An old slice](../tests/fixtures/lifetime.jhl) survives one million
updates. [A callback](../tests/fixtures/turns.jhl) still has its original
argument and closure after 150,000 requests. Run from the checkout.

```sh
out/jihoop run tests/fixtures/lifetime.jhl
out/jihoop run tests/fixtures/turns.jhl -- xyz
out/jihoop verify tests/storage-fields.jhl
```

The first command exits successfully without output. The second prints
`ok`. The last reports a 160-byte stack bound and zero heap allocation
for the [freestanding calculation](../tests/storage-fields.jhl) on both
architectures.
