# A bootable Jihoop kernel

[한국어](README.ko.md) · [Scheduling policy](round_robin.jhl) · [Preemption](preempt.jhl) · [Board operations](../../lib/kernel.jhl)

## Replay a button trace before booting

The [lamp](lamp.jhl) flips once per press. A held button does nothing.
The desktop program and the two kernels call the same `sample` function.
All three print `..#####...##` and a newline for `001110011010`. The
shorter trace `101` gives two presses and the output `##.`.

```sh
out/jihoop run examples/kernel/lamp.jhl
out/jihoop eval 'replay("101")' examples/kernel/lamp.jhl
out/jihoop prove examples/kernel/lamp.jhl
out/jihoop verify examples/kernel/lamp.jhl
out/jihoop build --target x86_64-multiboot -o out/lamp.bin examples/kernel/lamp.jhl
out/jihoop build --target aarch64-virt -o out/lamp.elf examples/kernel/lamp.jhl
```

Change `light` to toggle whenever the button is down. The `hold`
theorem catches that bug before boot. Restore it and lower the
[stack limit](../../docs/stack.md) to 96. The x86-64 bound is 88 bytes
and the ARM64 bound is 112, so the check points out the ARM64 excess.
Run `boot_jihoop_pc out/lamp.bin` using the function below or substitute
`out/lamp.elf` in the ARM64 example.

## Multiboot

From the checkout root, compile a complete Multiboot v1 image. The
compiler writes the startup code, page tables setup, interrupt handling,
scheduler entry and thread bodies. QEMU is only needed to boot it.

```sh
out/jihoop prove examples/kernel/round_robin.jhl
out/jihoop build --target x86_64-multiboot -o out/round.bin examples/kernel/round_robin.jhl
out/jihoop build --target x86_64-multiboot -o out/preempt.bin examples/kernel/preempt.jhl
```

Run this in a shell with QEMU installed. The extra debug device maps a
successful guest exit to host status 33 and a failure to 35.

```sh
boot_jihoop_pc() {
    status=0
    qemu-system-x86_64 -accel tcg -machine pc -smp 1 -m 32M \
        -nodefaults -display none -nic none -no-reboot \
        -debugcon stdio -device isa-debug-exit,iobase=0xf4,iosize=0x04 \
        -kernel "$1" || status=$?
    test "$status" -eq 33
}
boot_jihoop_pc out/round.bin
boot_jihoop_pc out/preempt.bin
```

The first prints `Jihoop 0.32` and a newline. The second prints `P` and
a newline. Each letter of the first line comes from a different task
than its neighbor. Each task remembers its own position. A timer
interrupt can arrive before a task emits its byte. Shared byte zero counts
completed writes. Each task checks the byte before printing and advances
it on its next turn. The second task can be scheduled first without
printing first. The worker in the second program never sleeps. The timer has to interrupt it, run an
observer on stack 8, return to the worker and interrupt it again. The
observer checks both ends of shared memory.

## ARM64 on QEMU virt

The same code builds as a freestanding ELF64 image for a single-core
QEMU virt board with GICv2 and a PL011 UART.

```sh
out/jihoop build --target aarch64-virt -o out/preempt.elf examples/kernel/preempt.jhl
qemu-system-aarch64 -M virt,gic-version=2 -cpu cortex-a53 -m 128M -smp 1 \
    -nographic -monitor none -nic none -kernel out/preempt.elf
```

Expect `P` and a newline. The guest shuts down using PSCI. For automated
tests of these trusted images, add `-semihosting-config enable=on,target=native`
to report guest success or failure as host status 0 or 1. Semihosting
grants the guest additional host access. Leave it disabled for other images.

The [arm64 board](../../compiler/armboard.jhl) runs the scheduler and
tasks at EL1. The generic timer raises IRQ 27 at about 100 Hz.
The image loads at 0x40200000 and may occupy up to 14 MiB. Each 1 MiB
stack slot includes a 4 KiB guard. Writable memory is non-executable.
A poll reads raw serial data. The two boards share the same kernel ABI.

## Entry contract

```jhl
import "../../lib/kernel.jhl" { KernelStep, schedule, emit, finish }

def kernel(id: U64, state: U64, tick: U64, input: U64): KernelStep =
    if id == 0 then schedule(0, 1) else
    if state == 0 then emit(1, 65) else finish()
```

Each call returns two words, `KernelStep(next, action)`. The adapter
stores `next` in the caller's private state. Scheduler state, task states
and inputs start at zero. The first timer interrupt has tick 0.

- **ID 0** runs the scheduler once per interrupt with the previous task
  ID as input. Use `schedule(next, id)` to choose 1 through 8, or 0 for
  idle. Invalid IDs stop the machine with a failure.
- **IDs 1 through 8** run on independent stacks. A task can be preempted
  during computation. An interrupted task resumes at its saved instruction.
- **All IDs** may call `finish()` or `fault()` to end the run.

| Task operation | Result |
|---|---|
| `emit(next, byte)` | Write one byte, then sleep until rescheduled |
| `waitTick(next)` | Sleep until rescheduled |
| `continueTask(next)` | Compute again without sleeping |
| `pollInput(next)` | Return an input byte or 256 if none is available |
| `readShared(next, offset)` | Return a byte of the initially zeroed 64 KiB region |
| `writeShared(next, offset, value)` | Write a byte and return zero |

Reads deliver their result in `input` on the next call. Other operations
supply zero. Byte values use their low eight bits, offsets their low
sixteen. On the PC the console writes to debug port 0xe9 and VGA text
memory, and polling reads PS/2 scan bytes. Shared bytes are separate
from the code, stacks and page tables.

## Scope and limits

The checker verifies the policy's legal choices and its two-decision
waiting bound. The `decide` proofs cover Boolean readiness combinations.
[An unfair variant](../../tests/kernel_fairness.reject) must produce a
counterexample. Those theorems refer to decisions in the model. They
assume a functioning clock, scheduler invocation and faithful execution.
[The bootstrap](../../compiler/pcboot.jhl), [interrupt code](../../compiler/pctasks.jhl),
hardware and stack bounds remain outside the proofs.

This is a single-core educational kernel for a virtual machine. The PC
board uses identity mappings in the first 4 MiB. It requires NX and
reserves 1 MiB for the image. After startup, code pages are read-only
and writable pages are non-executable. Each 128 KiB task slot has a
4 KiB unmapped guard and a 124 KiB stack. The [overflow test](../../tests/kernel_overflow.jhl)
reaches the guard, switches to a dedicated exception stack, prints `!`
and exits with status 35. A guard is no static bound on stack usage. A PIT interrupt at about 100 Hz switches
saved general registers and hardware interrupt frames. Generated code
uses no floating-point or SIMD state. The scheduler runs with interrupts
masked. Keep it short. The compiler rejects runtime or heap dependencies.
There is no user-mode isolation, filesystem or network stack.
Use a VM for these examples.
