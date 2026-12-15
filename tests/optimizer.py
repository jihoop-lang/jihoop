"""Check optimization semantics with independent integer and memory oracles."""

from pathlib import Path
import platform
import random

import arithmetic


def modes():
    yield ("-O3",)
    if platform.machine() != "x86_64":
        return
    yield ("-O3", "-march=native")
    flags = [set(line.split()) for line in Path("/proc/cpuinfo").read_text().splitlines()
             if line.startswith("flags")]
    if flags and all("avx2" in f for f in flags):
        yield ("-O3", "-march=x86-64-v3")
        if all({"avx512f", "avx512bw", "avx512dq"} <= f for f in flags):
            yield ("-O3", "-march=x86-64-v4")


def vector_program(path):
    # Include starts at odd byte offsets, empty ranges, tails on both sides
    # of vector thresholds and large products with low-64-bit wrapping.
    signed = arithmetic.signed
    header = ['include "' + str(Path("lib/io.jp").resolve()) + '"',
              'include "' + str(Path("lib/arena.jp").resolve()) + '"']
    ops = [
        ("a[i] as i64", lambda a, x, y: a),
        ("x[i]", lambda a, x, y: x),
        ("x[i] + y[i]", lambda a, x, y: x + y),
        ("x[i] - y[i]", lambda a, x, y: x - y),
        ("x[i] * y[i]", lambda a, x, y: x * y),
        ("x[i] & y[i]", lambda a, x, y: x & y),
        ("x[i] | y[i]", lambda a, x, y: x | y),
        ("x[i] ^ y[i]", lambda a, x, y: x ^ y),
    ]
    for j, (expression, _) in enumerate(ops):
        header.append(f"""
fn reduce{j}(a: *u8, x: *i64, y: *i64, start: i64, end: i64) -> i64 {{
    var sum = -17
    var i = start
    while i < end {{
        sum += {expression}
        i += 1
    }}
    sum ^ (i << 17)
}}""")
    header.append("""
fn main() {
    let mem = arena()
    let a = alloc(mem, 1056) + 3
    let x = (alloc(mem, 1056 * 8) as *i64) + 1
    let y = (alloc(mem, 1056 * 8) as *i64) + 3
    var i = 0
    while i < 1040 {
        a[i] = (13 + i * 19) as u8
        x[i] = 0x123456789abcdef * (i + 1)
        y[i] = -37 * (i + 9) + 0x735712f0185234
        i += 1
    }""")
    data = [((13 + i * 19) & 255, signed(0x123456789abcdef * (i + 1)),
             -37 * (i + 9) + 0x735712f0185234) for i in range(1040)]
    rng = random.Random(31337)
    expected = []
    for n in [-1, 0, 1, 7, 8, 9, 15, 16, 17, 31, 32, 33, 63, 64, 65,
              127, 128, 129, 255, 256, 257, 511, 512, 513, 1023]:
        start = rng.randrange(8)
        for j, (_, f) in enumerate(ops):
            total = -17 + sum(f(*data[i]) for i in range(start, start + n))
            expected.append(signed(total ^ (max(start, start + n) << 17)))
            header.append(f'    print_int(reduce{j}(a, x, y, {start}, {start + n})); println("")')
    header.append("    release(mem)\n}")
    path.write_text("\n".join(header))
    return "".join(f"{n}\n" for n in expected)


def optimize(tmp, compiler, invoke, cases):
    source = tmp / "vectors.jp"
    vectors = vector_program(source)
    integer = tmp / "optimized-arithmetic.jp"
    expected = arithmetic.program(integer)
    invoke(compiler, "run", "-O0", source, output=vectors)
    for mode in modes():
        for path, args, status, output in cases:
            invoke(compiler, "run", *mode, path, "--", *args, status=status, output=output)
        invoke(compiler, "run", *mode, source, output=vectors)
        invoke(compiler, "run", *mode, integer, output=expected)
    for bad in [("-O0", "-O3"), ("-O1",), ("-O3", "-O3"), ("-march=unknown",)]:
        invoke(compiler, "check", *bad, source, status=2, error="usage:")
    invoke(compiler, "check", "-march=native", source, status=1, error="requires -O3")
    invoke(compiler, "check", "-O3", "-march=native", "--target", "wasm32", source,
           status=1, error="native x86_64")
    deep = tmp / "deep.jp"
    deep.write_text("fn sum(n: i64) -> i64 { if n == 0 { return 0 }; n + sum(n - 1) }\n"
                    "fn main() -> i64 { if sum(200000) == 20000100000 { 42 } else { 1 } }")
    invoke(compiler, "run", "-O3", deep, status=42)
    code = tmp / "simplify.jp"
    code.write_text("fn f(x: i64) -> i64 { x * 10 + 2 }\nfn main() -> i64 { f(4) }")
    core = invoke(compiler, "emit-core", "-O3", code, output=None).stdout
    assert b"const 42\n" in core and b"call f" not in core and b"fn f " not in core
    code.write_text("fn main() { let a = 1 / 0; let b = -9223372036854775808 % -1 }")
    core = invoke(compiler, "emit-core", "-O3", code, output=None).stdout
    assert b"div " in core and b"mod " in core
    print(f"{len(list(modes()))} optimized modes passed native tests, arithmetic and {len(vectors.splitlines())} reduction checks")

    first, second = tmp / "opt-first", tmp / "opt-second"
    invoke(compiler, "build", "-O3", "compiler/main.jp", "-o", first)
    invoke(first, "build", "-O3", "compiler/main.jp", "-o", second)
    assert first.read_bytes() == second.read_bytes()
    invoke(first, "build", "compiler/main.jp", "-o", first)
    invoke(compiler, "build", "compiler/main.jp", "-o", second)
    assert first.read_bytes() == second.read_bytes()
    print("the optimized compiler reproduces both optimized and default builds")
