# Freestanding stack bounds

[한국어](stack.ko.md) · [Targets](targets.md) · [Kernel examples](../examples/kernel/README.md)

Use `verify` to report heap allocation and the inferred stack bound for
a freestanding entry. Run from the repository root.

```sh
out/jihoop verify examples/object.jhl
out/jihoop verify --target aarch64-virt examples/kernel/round_robin.jhl
```

The [page counter](../examples/object.jhl) uses no heap. Its current bound
is 32 bytes on x86-64 and 48 on ARM64. The [scheduler](../examples/kernel/round_robin.jhl)
also uses no heap and has a 96-byte bound on ARM64. To enforce a budget
at compile time for a function named `main`, add this declaration.

```jhl
verify main { heap == 0 stack <= 256 }
```

The assertion covers freestanding instances for both x86-64 and ARM64.
A finite stack budget needs a known bound. A proof that recursion
terminates can still leave the number of simultaneous calls dependent
on an input.

Every `check`, `prove`, `build`, `run` and editor check enforces the
declarations in the complete import graph. A failed budget on an unused
definition still rejects the program. Use a qualified name such as
`verify board.emit { heap == 0 }` to check a public function in a dependency.
The heap clause is required. Leave out the stack clause to report unknown
peaks without enforcing a finite limit.

Without declarations, the command inspects `main` or, for a board, `kernel`.
With declarations, it reports the named roots. The target option filters
the report. A declaration always checks both architectures. It does not
alter evaluation, allocation or the meaning of a proof.

The bound is for the named function extracted as a freestanding entry,
including its callees. A hosted call may use a different calling convention.
The operation takes at most six U64 or Bool words, or one borrowed Bytes
value and at most four words. It returns a word or a pair of words. The
two native emitters must both accept the lowered code without runtime
services. For example, a [local byte view](../tests/storage-fields.jhl)
fits in the frame. A term that still requires concatenation fails with
the [operation and helper name](../tests/verify-heap.reject).

## What counts

The [analysis](../compiler/stack_budget.jhl) starts immediately before
the C or boot adapter calls the first internal function. It covers the
reachable scalar code after storage placement and pair lowering.

| Stack cost | x86-64 | ARM64 |
|---|---|---|
| Ordinary entry | 8-byte return address and 8-byte saved RBP | 16-byte FP/LR pair |
| Local storage | 8 bytes per slot | 8 bytes per slot, area rounded up to 16 |
| Pushed argument or single spill | 8 bytes | 16 bytes |
| Saved pair while computing a view length | 16 bytes | 16 bytes |

The bound includes earlier arguments while later ones are evaluated.
A tail call can reuse the caller's frame when the new arguments fit.
Preparing them still uses space. The analysis takes the largest peak
across branches, includes ordinary callees and may charge a full frame
for an optimized register-only leaf.

A cycle of tail jumps shares one peak. A cycle containing an ordinary
call gives an unknown result. Unsupported operations, malformed call
targets and exhausted analysis limits also give an unknown result.
Limits are 8,192 functions and 262,144 steps for scanning expressions
and call arguments. Each reachable function is summarized once.

Budget separately for the caller, adapter, initial argument area, boot
and interrupt handling. A per-call estimate does not size a whole
machine or establish a proof of the generated binary. Keep stack
guards and test the linked image on its target.

## Regression test

The [fixture](../tests/fixtures/stack_budget.jhl) checks frame sizes, spills,
stack views, call cycles and a graph with exponentially many paths.

```sh
out/jihoop build -o out/check-stack -- compiler/common.jhl compiler/x64code.jhl \
    compiler/x64select.jhl compiler/stack_budget.jhl tests/fixtures/stack_budget.jhl
out/check-stack
```
