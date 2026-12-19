"""Native entry, register transfers, effects and errors in inline assembly."""

import platform
import resource
import signal
import subprocess


def rejection(tmp, compiler, invoke):
    source = tmp / "invalid-asm.jhp"
    cases = [
        ("wasm32", "fn main() { asm { nop } }", "asm is unavailable on wasm32"),
        ("wasm32", "fn _start() {}", "custom _start is unavailable on wasm32"),
        ("x86_64", "fn _start() -> i64 { 0 }", "expected fn _start()"),
        ("aarch64", "fn _start(s: i64) {}", "expected fn _start()"),
        ("x86_64", "fn _start(s: *i64, a: i64) {}", "expected fn _start()"),
        ("x86_64", "fn _start(comptime A: type) {}", "expected fn _start()"),
        ("x86_64", "fn _start() { _start() }", "only be entered by the kernel"),
        ("x86_64", "fn main() { _start() }", "only be entered by the kernel"),
        ("x86_64", "fn __jihoop_exit() {} fn main() {}", ":1:4: error: name reserved by libjihoop"),
        ("aarch64", "fn __jihoop_syscall6() {} fn _start() {}", ":1:4: error: name reserved by libjihoop"),
        ("x86_64", "fn __jihoop_clone() {} fn main() {}", "name reserved by libjihoop"),
        ("x86_64", "fn main() { asm { thread_entry worker, r9 } }", "unsupported x86_64 asm instruction"),
        ("aarch64", "fn main() { asm { ldar x0, [x1] } }", "undefined asm register"),
        ("aarch64", "fn main() { asm { stlr x1, [x0] } }", "undefined asm register"),
        ("aarch64", 'import "@std/thread.jhp" as t\nfn work(x: *u8) {}\n'
         'fn main() { var h = zeroed(t.Thread); var n = 42; t.spawn(&h, &n, work) }', "expected *i64"),
        ("x86_64", "def bad : Bool { asm }", "runtime name is unavailable in a cubical term: asm"),
        ("x86_64", "fn main() { let asm = 2 }", "reserved word"),
        ("x86_64", "fn main() { asm {} }", "asm requires an instruction"),
        ("x86_64", "fn main() { asm { in rax = 1; in rax = 2; nop } }", "duplicate asm input"),
        ("x86_64", "fn main() { asm { nop; in rdi = 1 } }", "asm inputs must precede"),
        ("x86_64", "fn main() { asm { mov rax, 0; out rax; out rax } }", "one final out"),
        ("x86_64", "fn main() { let x = asm { nop } }", "binding needs a value"),
        ("x86_64", "fn main() { asm { nop; out rax } }", "undefined asm register"),
        ("x86_64", "fn main() { asm { mov rdi, rax } }", "undefined asm register"),
        ("x86_64", "fn main() { asm { mov rcx, 2; syscall; out rcx } }", "undefined asm register"),
        ("x86_64", "fn main() { asm { mov r11, 2; syscall; out r11 } }", "undefined asm register"),
        ("x86_64", "fn main() { asm { mov rsp, 4 } }", "invalid x86_64 asm register"),
        ("x86_64", "fn main() { asm { in rbx = 5; nop } }", "invalid x86_64 asm register"),
        ("x86_64", "fn main() { asm { mov rax, 0; shl rax, 64 } }", "immediate out of range"),
        ("x86_64", "fn main() { asm { mov rax, 0; add rax, 2147483648 } }", "immediate out of range"),
        ("x86_64", "fn main() { asm { svc #0 } }", "unsupported x86_64 asm instruction"),
        ("x86_64", "fn main() { asm { nop nop } }", "expected newline"),
        ("x86_64", "fn main() { asm { ret } }", "unsupported x86_64 asm instruction"),
        ("aarch64", "fn main() { asm { syscall } }", "unsupported aarch64 asm instruction"),
        ("aarch64", "fn main() { asm { svc #65536 } }", "immediate out of range"),
        ("aarch64", "fn main() { asm { mov x13, #2 } }", "invalid aarch64 asm register"),
        ("aarch64", "fn main() { asm { mov sp, #0 } }", "invalid aarch64 asm register"),
        ("aarch64", "fn main() { asm { in x8 = 1; add x0, x8, #4096 } }", "immediate out of range"),
        ("aarch64", "fn main() { asm { ldr x2, [x1] } }", "undefined asm register"),
        ("aarch64", "struct S { x: i64 } fn main() { asm { in x1 = zeroed(S); nop } }",
         "asm input must be"),
        ("aarch64", "const C = asm { mov x0, #7; out x0 }\nfn main() {}", "asm is unavailable in comptime"),
        ("x86_64", "fn a() -> i64 { asm { mov rax, 1; out rax } }\nfn main() { comptime a() }",
         ":1:17: error: asm is unavailable in comptime"),
        ("x86_64", "fn main() { syscall() }", "syscall expects a number"),
        ("x86_64", "fn main() { syscall(0,1,2,3,4,5,6,7) }", "syscall expects a number"),
    ]
    for target, text, message in cases:
        source.write_text(text)
        invoke(compiler, "check", "--target", target, source, status=1, error=message)
    print(f"{len(cases)} entry point, asm and legacy call errors passed")


def register_pressure(arm):
    # Reverse the sources and give every caller-saved asm register a
    # different value. A weighted sum exposes a swap or lost input.
    regs = ([f"x{n}" for n in range(13)] if arm else
            "rdi rsi r8 r9 r10 r11 rax rcx rdx".split())
    args = [f"a{n}" for n in range(len(regs))]
    header = ", ".join(f"{arg}: i64" for arg in args)
    body = [f"fn pressure({header}) -> i64 {{", "    asm {"]
    for reg, arg in zip(regs, reversed(args)):
        body.append(f"        in {reg} = {arg}")
    total = len(regs)
    for n, reg in enumerate(regs[1:], 1):
        total = total * 2 + len(regs) - n
        if arm:
            body += ["        lsl x0, x0, #1", f"        add x0, x0, {reg}"]
        else:
            body += ["        shl rdi, 1", f"        add rdi, {reg}"]
    body += [f"        out {regs[0]}", "    }", "}", "fn main(argc: i64) -> i64 {"]
    # Keep values live through a block that overwrites every asm register.
    live = [f"n{n}" for n in range(24)]
    for n, name in enumerate(live):
        body.append(f"    let {name} = argc + {n}")
    body.append("    asm {")
    body += [f"        mov {reg}, 71" for reg in regs]
    body.append("    }")
    body.append("    if " + " + ".join(live) + " != 300 { return 1 }")
    call = ", ".join(live[:len(regs)])
    body += [f"    if pressure({call}) != {total} {{ return 2 }}", "    42", "}"]
    return "\n".join(body)


def effects(arm):
    if arm:
        first, second = "x12", "x1"
        add = "add x12, x12, x1"
        store = "str x1, [x12]"
        load = "ldr x0, [x12]; out x0"
        extra = "mov x1, #-21; neg x2, x1; mul x0, x2, x2; sub x0, x0, #399; out x0"
    else:
        first, second = "r11", "rcx"
        add = "add r11, rcx"
        store = "mov [r11], rcx"
        load = "mov rax, [r11]; out rax"
        extra = "mov r8, -21; neg r8; imul r8, r8; sub r8, 399; out r8"
    return f"""fn set(p: *i64, n: i64) {{
    asm {{ in {first} = p; in {second} = n; {store} }}
}}
fn main(argc: i64) -> i64 {{
    var x = argc
    let y = asm {{
        in {first} = x
        in {second} = {{ x += 40; x }}
        {add}
        out {first}
    }}
    if x != 41 || y != 42 {{ return 1 }}
    var i = 0
    while i < 5 {{ set(&x, x + 1); i += 1 }}
    let z = asm {{ in {first} = &x; {load} }}
    if x != 46 || z != 46 {{ return 2 }}
    // The result is ignored. The write must stay before the following read.
    asm {{ in {first} = &x; in {second} = y; {store}; out {second} }}
    if x != 42 {{ return 3 }}
    asm {{ {extra} }}
}}"""


def operands(arm):
    # Narrow input values, full-width immediates and scratch registers.
    if arm:
        ops = """in x0 = true; in x1 = 'A'
        mov x2, #-9223372036854775808
        asr x2, x2, #63
        and x3, x1, x2
        eor x3, x3, x0
        mov x4, #5
        asr x3, x3, x4
        lsl x3, x3, x0
        mov x5, x3
        mvn x5, x5
        mov x6, #2
        orr x5, x5, x6
        sub x7, x0, x5
        add x7, x7, #36
        nop; yield; out x7"""
    else:
        ops = """in r8 = true; in r9 = 'A'
        mov r10, -9223372036854775808
        sar r10, 63
        and r9, r10
        xor r9, r8
        sar r9, 5
        shl r9, 1
        mov r11, r9
        not r11
        or r11, 2
        sub r8, r11
        xor rdx, rdx
        add r8, rdx
        add r8, 36
        nop; pause; out r8"""
    return f"fn main() -> i64 {{ asm {{ {ops} }} }}"


def native(tmp, compiler, invoke, verify, target, engine, opts):
    arm = target == "aarch64"
    program = tmp / f"asm-{target}"
    source = tmp / f"asm-{target}.jhp"
    flags = (*opts, "--target", target)

    def build(text, status=42, output="", args=()):
        source.write_text(text)
        invoke(compiler, "build", *flags, source, "-o", program)
        image = verify(program, target)
        invoke(*engine, program, *args, status=status, output=output)
        return image

    build(register_pressure(arm))
    build(effects(arm))
    build(operands(arm))
    # The default CRT handles each supported main signature and maps
    # unit to zero even when the last expression has a nonzero value.
    for params, result in [("", "42"), ("n: i64", "n + 40"),
                           ("n: i64, v: **u8", "v[n - 1][0] as i64")]:
        build(f"fn main({params}) -> i64 {{ {result} }}", args=("*",))
        build(f"fn main({params}) {{ {result} }}", status=0, args=("*",))
    build('''import "@std/io.jhp" { exit }
fn main(ok: bool) -> i64 { if ok { 42 } else { 1 } }
fn _start() { exit(main(true)) }
''')
    build('''import "@std/io.jhp" { exit, println }
import "@std/bytes.jhp" { equal }
fn main() -> i64 { println("unused"); 99 }
fn _start(stack: *i64) {
    let argv = (stack + 1) as **u8
    if ((stack as i64) & 15) != 0 || stack[0] != 3 || argv[3] != null { exit(1) }
    if !equal(argv[1], "first") || !equal(argv[2], "둘") { exit(2) }
    exit(42)
}''', args=("first", "둘"))
    core = invoke(compiler, "emit-core", *flags, source, output=None).stdout
    assert b"fn _start " in core and b"fn main " not in core and b"asm {" in core

    # The entry can also supply its own termination. There must be no
    # second exit path in the image, even at -O0.
    stop = "mov x0, #42; mov x8, #93; svc #0" if arm else "mov rdi, 42; mov rax, 60; syscall"
    image = build(f"fn _start() {{ asm {{ {stop} }} }}")
    trap = bytes.fromhex("010000d4" if arm else "0f05")
    assert image.count(trap) == 1
    core = invoke(compiler, "emit-core", *flags, source, output=None).stdout
    assert core.count(b"fn ") == 1 and b"fn _start (0 words)" in core

    build('''import "@libjihoop/linux.jhp" { os_close, os_id, os_unmap }
import "@libjihoop/numbers.jhp" { LINUX_NR_GETPID, LINUX_NR_MMAP, LINUX_NR_WRITE }
fn main() -> i64 {
    if syscall(LINUX_NR_GETPID) != os_id() { return 1 }
    if syscall(LINUX_NR_WRITE, 1, "ok", 2) != 2 { return 2 }
    if os_close(-1) >= 0 { return 3 }
    let p = syscall(LINUX_NR_MMAP, 0, 4096, 3, 0x22, -1, 0)
    if p < 0 { return 4 }
    let data = p as *u8
    data[4095] = 42
    let answer = data[4095] as i64
    os_unmap(data, 4096)
    answer
}''', output="ok")

    invoke(compiler, "build", *flags, "examples/native/start.jhp", "-o", program)
    invoke(*engine, program, "answer", output="answer = 42\n")
    if target == platform.machine():
        invoke(compiler, "run", *flags, "examples/native/start.jhp", "--", "answer", output="answer = 42\n")

    # There is no caller of _start and hence no return address.
    source.write_text("fn _start() {}")
    invoke(compiler, "build", *flags, source, "-o", program)
    result = subprocess.run([*engine, program], capture_output=True, timeout=5,
                            preexec_fn=lambda: resource.setrlimit(resource.RLIMIT_CORE, (0, 0)))
    expected = signal.SIGTRAP if arm else signal.SIGILL
    assert result.returncode in (-expected, 128 + expected), result
    print(f"{target} {opts or 'default'} asm, libjihoop and ELF entry passed")
