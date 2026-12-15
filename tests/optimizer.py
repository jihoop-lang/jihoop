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


def affine_program(path, huge):
    # The large range covers unsigned trip counts up to 2**64 - 1.
    # Build the expected map by squaring a homogeneous 2x2 matrix.
    def apply(a, b, value, count):
        if count < 4096:
            for _ in range(count):
                value = arithmetic.signed(value * a + b)
            return value
        def mul(u, v):
            return [[arithmetic.signed(sum(u[r][k] * v[k][c] for k in range(2)))
                     for c in range(2)] for r in range(2)]
        power = [[a, b], [0, 1]]
        result = [[1, 0], [0, 1]]
        for bit in bin(count)[2:]:
            result = mul(result, result)
            if bit == "1":
                result = mul(result, power)
        return arithmetic.signed(result[0][0] * value + result[0][1])

    source = ['include "' + str(Path("lib/io.jp").resolve()) + '"']
    formulas = [
        ("x * 37 - 91", 37, -91),
        ("19 - x", -1, 19),
        ("(x - 23) * -31 + 7", -31, 23 * 31 + 7),
        ("(x << 3) + 1", 8, 1),
        ("x + 711", 1, 711),
        ("-13 * x", -13, 0),
    ]
    for j, (expr, _, _) in enumerate(formulas):
        source.append(f"""
fn advance{j}(seed: i64, start: i64, end: i64) -> i64 {{
    var i = start
    var x = seed
    while i < end {{
        x = {expr}
        i += 1
    }}
    x ^ i
}}""")
    source.append("fn main() {")
    bounds = [(9, 3), (1, 1), (-3, -2), (-17, 29), (0, 173), (3, 1027)]
    if huge:
        bounds += [(-(1 << 63), (1 << 63) - 1), (-(1 << 62), (1 << 62) + 17)]
    expected = []
    rng = random.Random(23)
    for start, end in bounds:
        for j, (_, a, b) in enumerate(formulas):
            seed = rng.randint(-(1 << 63), (1 << 63) - 1)
            result = apply(a, b, seed, max(0, end - start))
            expected.append(result ^ max(start, end))
            source.append(f'    print_int(advance{j}({seed}, {start}, {end})); println("")')
    path.write_text("\n".join(source) + "\n}\n")
    return "".join(f"{n}\n" for n in expected)


def pressure_program(path, seed=71, cases=12):
    # Preserve many values across a non-inlined call that returns into a
    # live slot. Exercise shifts, copy cycles and spills on both call paths.
    rng = random.Random(seed)
    signed = arithmetic.signed
    source = ['include "' + str(Path("lib/io.jp").resolve()) + '"',
              'fn step(x: i64) -> i64 { if x < 0 { x ^ 179 } else { x * 17 - 9 } }']
    output = []
    main = ["fn main() {"]
    for case in range(cases):
        width = rng.randrange(8, 23)
        initial = [rng.randrange(-5000, 5000) for _ in range(width)]
        source.append(f"fn stress{case}(seed: i64) -> i64 {{")
        source.extend(f"    var x{i} = seed + {v}" for i, v in enumerate(initial))
        source.extend(["    var i = 0", "    while i < 9 {"])
        program = []
        for row in range(width * 2):
            target, left, right = rng.sample(range(width), 3)
            op = rng.choice(["+", "-", "*", "^", "&", "|", ">>", "<<"])
            if row == width:
                op = "call"
                source.append(f"        x{target} = step(x{left})")
            else:
                source.append(f"        x{target} = x{left} {op} x{right}")
            program.append((target, left, right, op))
        source.extend(["        i += 1", "    }", "    " + " ^ ".join(f"x{i}" for i in range(width)), "}"])
        for arg in [-17, 242]:
            values = [v + arg for v in initial]
            for _ in range(9):
                for target, left, right, op in program:
                    a, b = values[left], values[right]
                    values[target] = signed({
                        "+": a + b, "-": a - b, "*": a * b, "^": a ^ b, "&": a & b, "|": a | b,
                        ">>": a >> (b & 63), "<<": a << (b & 63),
                        "call": a ^ 179 if a < 0 else a * 17 - 9,
                    }[op])
            result = 0
            for value in values:
                result ^= value
            output.append(result)
            main.append(f'    print_int(stress{case}({arg})); println("")')
    path.write_text("\n".join(source + main + ["}"]))
    return "".join(f"{v}\n" for v in output)


def optimize(tmp, compiler, invoke, cases):
    source = tmp / "vectors.jp"
    vectors = vector_program(source)
    integer = tmp / "optimized-arithmetic.jp"
    expected = arithmetic.program(integer)
    invoke(compiler, "run", "-O0", source, output=vectors)
    recurrence = tmp / "affine.jp"
    small = affine_program(recurrence, False)
    invoke(compiler, "run", "-O0", recurrence, output=small)
    advanced = affine_program(recurrence, True)
    pressure = tmp / "pressure.jp"
    registers = pressure_program(pressure)
    invoke(compiler, "run", "-O0", pressure, output=registers)
    for mode in modes():
        for path, args, status, output in cases:
            invoke(compiler, "run", *mode, path, "--", *args, status=status, output=output)
        invoke(compiler, "run", *mode, source, output=vectors)
        invoke(compiler, "run", *mode, integer, output=expected)
        invoke(compiler, "run", *mode, recurrence, output=advanced)
        invoke(compiler, "run", *mode, pressure, output=registers)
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
    print(f"{len(list(modes()))} optimized modes passed native tests, arithmetic, {len(vectors.splitlines())} reductions and {len(advanced.splitlines())} affine checks")

    first, second = tmp / "opt-first", tmp / "opt-second"
    invoke(compiler, "build", "-O3", "compiler/main.jp", "-o", first)
    invoke(first, "build", "-O3", "compiler/main.jp", "-o", second)
    assert first.read_bytes() == second.read_bytes()
    invoke(first, "build", "compiler/main.jp", "-o", first)
    invoke(compiler, "build", "compiler/main.jp", "-o", second)
    assert first.read_bytes() == second.read_bytes()
    print("the optimized compiler reproduces both optimized and default builds")
