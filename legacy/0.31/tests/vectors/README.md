# Compiler regression vectors

These are the complete fixed-seed inputs and independent reference outputs
from the arithmetic, reduction and optimization generators at e1ab5d1.
The reference computations used arbitrary precision integers. Keeping the
answers as data lets us check the compiler without computing the answers
with the compiler being tested. The large directory overrides five inputs
for optimized builds. All other programs run unchanged in both modes.

When adding a case, derive its expected output independently and add the
program name to [the optimizer checks](../../testing/optimizer.jhp). Preserve byte order and final newlines.
