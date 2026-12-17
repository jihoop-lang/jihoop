"""Check optimization semantics with independent integer and memory oracles."""

from pathlib import Path
import operator
import platform
import random

import arithmetic
import reductions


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


def recurrence_program(path, large):
    # Different guards, return shapes, lags, operations and thresholds.
    # The base case of guarded(7) is reached only at n=1. Speculating
    # f(0) or evaluating it in the compiler would divide by zero.
    source = ['include "' + str(Path("lib/io.jhp").resolve()) + '"', """
fn guarded(n: i64) -> i64 {
    if n < 2 { return 30 / n }
    guarded(n - 2) + guarded(n - 2)
}
fn weighted(n: i64) -> i64 {
    if n <= 4 { (n * n) ^ 61 } else { n + weighted(n - 2) * weighted(n - 3) }
}
fn sparse(n: i64) -> i64 {
    if n < -5 { return n * n - 9 }
    let a = sparse(n + -2)
    var b = sparse(n - 1)
    b -= a
    b + n
}
fn distant(n: i64) -> i64 {
    if n < 9223372036854775799 { return n }
    distant(n - 8) ^ distant(n - 1) ^ distant(n - 3)
}
fn main() {
    print_int(guarded(7)); println("")
"""]
    expected = [240]
    for name, start, width, base, step in [
        ("weighted", 5, 3, lambda n: n * n ^ 61, lambda n, v: n + v[-2] * v[-3]),
        ("sparse", -5, 2, lambda n: n * n - 9, lambda n, v: v[-1] - v[-2] + n),
        ("distant", 2**63 - 9, 8, lambda n: n, lambda n, v: v[-8] ^ v[-1] ^ v[-3]),
    ]:
        values = [arithmetic.signed(base(n)) for n in range(start - width, start)]
        for d in range(2049 if large and name != "distant" else 9):
            values.append(arithmetic.signed(step(start + d, values)))
        for d in [-width, -1, 0, 1, 7, len(values) - width - 1]:
            source.append(f'    print_int({name}({start + d})); println("")')
            expected.append(values[d + width])
    path.write_text("\n".join(source) + "\n}\n")
    return "".join(f"{n}\n" for n in expected)


def vector_program(path):
    # Include starts at odd byte offsets, empty ranges, tails on both sides
    # of vector thresholds and large products with low-64-bit wrapping.
    signed = arithmetic.signed
    header = ['include "' + str(Path("lib/io.jhp").resolve()) + '"',
              'include "' + str(Path("lib/arena.jhp").resolve()) + '"']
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
    # Square a homogeneous matrix that advances both the final state
    # and the sum of all intermediate states.
    def apply(a, b, value, count):
        if count < 4096:
            total = 0
            for _ in range(count):
                value = arithmetic.signed(value * a + b)
                total += value
            return value, arithmetic.signed(total)
        def mul(u, v):
            return [[arithmetic.signed(sum(u[r][k] * v[k][c] for k in range(3)))
                     for c in range(3)] for r in range(3)]
        power = [[a, 0, b], [a, 1, b], [0, 0, 1]]
        result = [[1, 0, 0], [0, 1, 0], [0, 0, 1]]
        for bit in bin(count)[2:]:
            result = mul(result, result)
            if bit == "1":
                result = mul(result, power)
        return tuple(arithmetic.signed(row[0] * value + row[2]) for row in result[:2])

    source = ['include "' + str(Path("lib/io.jhp").resolve()) + '"']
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
    runtime = [
        ("x = a * x + b", lambda a, b: (a, b)),
        ("x = x * a - b", lambda a, b: (a, -b)),
        ("x *= a; x += a", lambda a, b: (a, a)),
        ("x = b + x * 17", lambda a, b: (17, b)),
        ("x *= a", lambda a, b: (a, 0)),
    ]
    for j, (update, _) in enumerate(runtime):
        source.append(f"""
fn dynamic{j}(seed: i64, start: i64, end: i64, a: i64, b: i64) {{
    var x = seed
    var i = start
    var total = 91
    while i < end {{
        {update}
        total += x
        i += 1
    }}
    print_int(x); println("")
    print_int(total); println("")
    print_int(i); println("")
    print_int(a ^ b); println("")
}}""")
    progressions = [
        ("total += i", lambda n, s, v: s),
        ("total -= i * -13 + 51", lambda n, s, v: 13 * s - 51 * n),
        ("total = (19 - (i << 4)) + total", lambda n, s, v: 19 * n - 16 * s),
        ("total += value", lambda n, s, v: n * v),
    ]
    for j, (update, _) in enumerate(progressions):
        source.append(f"""
fn series{j}(value: i64, start: i64, end: i64) -> i64 {{
    var total = -71
    var i = start
    while i < end {{
        {update}
        i += 1
    }}
    total ^ i
}}""")
    # Only additive folds support the extended jump-ahead formula.
    # Observe the final state, checksum and index independently.
    folds = [
        ("^", operator.xor, 1664525, 1013904223),
        ("+", operator.add, -13, 29),
        ("&", operator.and_, 1, 77),
        ("|", operator.or_, -1, 97),
        ("*", operator.mul, 123456789012345, -702),
        ("+", operator.add, 1, 37),
        ("+", operator.add, -5347960211872607731, 0),
    ]
    for j, (op, _, a, b) in enumerate(folds):
        source.append(f"""
fn fold{j}(seed: i64, start: i64, end: i64) {{
    var x = seed
    var i = start
    var total = -119
    while i < end {{
        x = x * {a} + {b}
        total = x {op} total
        i += 1
    }}
    print_int(x); println("")
    print_int(total); println("")
    print_int(i); println("")
}}""")
    bounds = [(9, 3), (1, 1), (-3, -2), (-17, 29), (0, 173), (3, 1027)]
    if huge:
        bounds += [(-(1 << 63), (1 << 63) - 1), (-(1 << 62), (1 << 62) + 17),
                   (-(1 << 63), 0)]
    # Leave the seed dynamic while making both bounds literal. The
    # update is split across two statements that write the same state.
    for j, (start, end) in enumerate(bounds):
        source.append(f"""
fn fixed_map{j}(seed: i64) -> i64 {{
    var x = seed
    var total = 183
    var i = {start}
    while i < {end} {{
        x *= 53
        x -= 193
        total += x
        i += 1
    }}
    total ^ x ^ i
}}""")
    source.append("fn main() {")
    expected = []
    rng = random.Random(23)
    for k, (start, end) in enumerate(bounds):
        n = max(0, end - start)
        seed = rng.randrange(-(1 << 63), 1 << 63)
        x, total = apply(53, -193, seed, n)
        expected.append(arithmetic.signed(total + 183) ^ x ^ max(start, end))
        source.append(f'    print_int(fixed_map{k}({seed})); println("")')
        for j, (_, params) in enumerate(runtime):
            a = [0, 1, -1, 37, -(1 << 63), (1 << 63) - 1][(k + j) % 6]
            b = -(1 << 63) if k == 3 else seed ^ 79
            factor, bias = params(a, b)
            x, total = apply(factor, bias, seed, n)
            source.append(f'    dynamic{j}({seed}, {start}, {end}, {a}, {b})')
            expected.extend([x, arithmetic.signed(total + 91), max(start, end), a ^ b])
        indices = n * (start + end - 1) // 2
        for j, (_, delta) in enumerate(progressions):
            value = rng.randrange(-(1 << 63), 1 << 63)
            expected.append(arithmetic.signed(-71 + delta(n, indices, value)) ^ max(start, end))
            source.append(f'    print_int(series{j}({value}, {start}, {end})); println("")')
        for j, (_, a, b) in enumerate(formulas):
            seed = rng.randint(-(1 << 63), (1 << 63) - 1)
            result, _ = apply(a, b, seed, n)
            expected.append(result ^ max(start, end))
            source.append(f'    print_int(advance{j}({seed}, {start}, {end})); println("")')
        if n >= 4096:
            for j, (op, _, a, b) in enumerate(folds):
                if op == "+":
                    seed = rng.randrange(-(1 << 63), 1 << 63)
                    x, total = apply(a, b, seed, n)
                    expected.extend([x, arithmetic.signed(total - 119), end])
                    source.append(f'    fold{j}({seed}, {start}, {end})')
    for count in [-7, 0, 1, 2, 3, 4, 5, 6, 7, 8, 15, 31, 512, 1026]:
        start = rng.choice([-11, 0, -(1 << 63) + 7, (1 << 63) - 1027])
        end = start + count
        for j, (_, op, a, b) in enumerate(folds):
            seed = x = rng.randrange(-(1 << 63), 1 << 63) | 1
            total = -119
            for _ in range(count):
                x = arithmetic.signed(x * a + b)
                total = arithmetic.signed(op(total, x))
            expected.extend([x, total, max(start, end)])
            source.append(f'    fold{j}({seed}, {start}, {end})')
    path.write_text("\n".join(source) + "\n}\n")
    return "".join(f"{n}\n" for n in expected)


def bit_program(path, huge):
    # Reference the large jumps by squaring the actual 64x64 matrices.
    # This never computes a polynomial or assumes the map is invertible.
    signed = arithmetic.signed
    mask = (1 << 64) - 1
    cases = [
        (["x ^ (x << 13)", "x ^ ((x & 0x7fffffffffffffff) >> 7)", "x ^ (x << 17)"],
         [lambda x: x ^ (x << 13), lambda x: x ^ ((x & (mask >> 1)) >> 7),
          lambda x: x ^ (x << 17)]),
        (["x ^ (x >> 59)", "x ^ (x << 5)"],
         [lambda x: x ^ (x >> 59), lambda x: x ^ (x << 5)]),
        (["x & 0x7654321000012345"], [lambda x: x & 0x7654321000012345]),
        (["x >> -1"], [lambda x: x >> 63]),
        (["x ^ (x >> 1)", "x << 3"], [lambda x: x ^ (x >> 1), lambda x: x << 3]),
        (["x ^ x"], [lambda x: 0]),
    ]
    def apply(matrix, x):
        result = 0
        for j, col in enumerate(matrix):
            if x & (1 << j):
                result ^= col
        return result

    source = ['include "' + str(Path("lib/io.jhp").resolve()) + '"']
    main = ["fn main() {"]
    rng = random.Random(691)
    expected = []
    bounds = [(7, 1), (3, 3), (-5, -4), (1, 256), (0, 256), (13, 270),
              (-230, 281), (-230, 282), (0, 1025), (-17, 4096)]
    if huge:
        bounds += [(-(1 << 63), (1 << 63) - 1), (-(1 << 62), (1 << 62) + 769)]
    for j, (body, steps) in enumerate(cases):
        def step(x):
            for op in steps:
                x = signed(op(x))
            return x

        source.extend([f"fn transform{j}(seed: i64, start: i64, end: i64) -> i64 {{",
                       "    var x = seed", "    var i = start", "    while i < end {"])
        source.extend(f"        x = {expr}" for expr in body)
        source.extend(["        i += 1", "    }", "    x ^ i", "}"])
        matrices = [[step(signed(1 << k)) for k in range(64)]]
        for start, end in bounds:
            x = seed = rng.randrange(-(1 << 63), 1 << 63)
            count = end - start
            if count <= 8192:
                for _ in range(count):
                    x = step(x)
            else:
                for k in range(count.bit_length()):
                    if k >= len(matrices):
                        a = matrices[-1]
                        matrices.append([apply(a, col) for col in a])
                    if count & (1 << k):
                        x = apply(matrices[k], x)
            expected.append(x ^ max(start, end))
            main.append(f'    print_int(transform{j}({seed}, {start}, {end})); println("")')
            # Include compile-time trip counts on both sides of the
            # threshold and across the entire signed range.
            if j == 0 and (count in (255, 256, 4113) or count == mask):
                name = f"fixed{count}"
                source.extend([f"fn {name}(seed: i64) -> i64 {{",
                               "    var x = seed", f"    var i = {start}", f"    while i < {end} {{"])
                source.extend(f"        x = {expr}" for expr in body)
                source.extend(["        i += 1", "    }", "    x ^ i", "}"])
                expected.append(expected[-1])
                main.append(f'    print_int({name}({seed})); println("")')
    path.write_text("\n".join(source + main + ["}"]))
    return "".join(f"{n}\n" for n in expected)


def pressure_program(path, seed=71, cases=12):
    # Preserve many values across a non-inlined call that returns into a
    # live slot. Exercise shifts, copy cycles and spills on both call paths.
    rng = random.Random(seed)
    signed = arithmetic.signed
    source = ['include "' + str(Path("lib/io.jhp").resolve()) + '"',
              'fn step(x: i64) -> i64 { if x < 0 { x ^ 179 } else { x * 17 - 9 } }']
    output = []
    main = ["fn main() {"]
    for case in range(cases):
        width = rng.randrange(8, 23)
        initial = [rng.randrange(-5000, 5000) for _ in range(width)]
        source.append(f"fn stress{case}(seed: i64) -> i64 {{")
        source.extend(f"    var x{i} = seed + {v}" for i, v in enumerate(initial))
        # Calls outside the loop can force long-lived inputs to spill,
        # leaving registers free to borrow in the loop itself.
        if case % 2:
            source.extend(["    x0 = step(x0)", "    x0 = step(x0)"])
        source.extend(["    var i = 0", "    while i < 9 {"])
        program = []
        for row in range(width * 2):
            target, left, right = rng.sample(range(width), 3)
            op = rng.choice(["+", "-", "*", "^", "&", "|", ">>", "<<"])
            if row == width and case % 2 == 0:
                op = "call"
                source.append(f"        x{target} = step(x{left})")
            else:
                source.append(f"        x{target} = x{left} {op} x{right}")
            program.append((target, left, right, op))
        source.extend(["        i += 1", "    }", "    " + " ^ ".join(f"x{i}" for i in range(width)), "}"])
        for arg in [-17, 242]:
            values = [v + arg for v in initial]
            if case % 2:
                for _ in range(2):
                    a = values[0]
                    values[0] = signed(a ^ 179 if a < 0 else a * 17 - 9)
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


def wide_program(path):
    # More live scalars than the ARM register pool or the Wasm local
    # budget. Cross an eleven-word call with an unused middle argument,
    # a three-word return, and several long-lived values on both sides.
    width = 153
    lines = [f'include "{Path("lib/io.jhp").resolve()}"', """
struct Scores { low: i64, mid: i64, high: i64 }
fn score(a: i64, b: i64, c: i64, d: i64, skipped: i64, e: i64, f: i64,
         g: i64, h: i64, i: i64, j: i64) -> Scores {
    var r = zeroed(Scores)
    r.low = (a * b) ^ c
    r.mid = (d - e) * f + g
    r.high = (h ^ i) + j
    r
}
fn mix(seed: i64) -> i64 {"""]
    indices = [9, 77, 3, 14, 81, 0, 5, 22, 8, 152, 96]
    for n in range(width):
        lines.append(f"    let v{n} = (seed + {n}) * {n + 7}")
    lines.append("    let r = score(" + ", ".join(f"v{n}" for n in indices) + ")")
    lines.append("    var x = (r.low + r.mid) ^ r.high")
    for n in reversed(range(width)):
        lines.append(f"    x = (x * 17) ^ v{n}")
    lines.extend(["    x", "}", "fn main() {"])
    expected = []
    for seed in [-37, 0, 123456, (1 << 63) - 4]:
        values = [arithmetic.signed((seed + n) * (n + 7)) for n in range(width)]
        a, b, c, d, _, e, f, g, h, i, j = [values[n] for n in indices]
        x = ((a * b ^ c) + (d - e) * f + g) ^ ((h ^ i) + j)
        for v in reversed(values):
            x = arithmetic.signed(x * 17 ^ v)
        expected.append(x)
        lines.append(f'    print_int(mix({seed})); println("")')
    path.write_text("\n".join(lines + ["}"]))
    return "".join(f"{n}\n" for n in expected)


def record_program(path):
    # Copy a packed record at every byte offset within a word. Include
    # widths on both sides of the one- and two-word ABI boundaries.
    widths = (1, 2, 3, 4, 7, 8, 9, 15, 16, 17)
    src = [f'include "{Path("lib/io.jhp").resolve()}"',
           'struct Frame(P, T) { prefix: P, data: T, tail: u8 }']
    for n in sorted(set(range(1, 9)) | set(widths)):
        fields = ", ".join(f"b{i}: u8" for i in range(n))
        src.append(f"struct Bytes{n} {{ {fields} }}")
    main = ["fn main(argc: i64) {"]
    output = []
    for offset in range(1, 9):
        for n in widths:
            func = f"test_{offset}_{n}"
            src.extend([f"fn {func}(seed: i64) -> i64 {{",
                        f"    var frame = zeroed(Frame(Bytes{offset}, Bytes{n}))",
                        f"    frame.prefix.b{offset - 1} = 123",
                        "    frame.tail = 231",
                        f"    var data = zeroed(Bytes{n})"])
            for i in range(n):
                src.append(f"    data.b{i} = (seed + {i * 31}) as u8")
            src.extend(["    frame.data = data", "    let saved = frame.data",
                        "    frame.data.b0 = 0", "    data.b0 = 0",
                        f"    var h = frame.prefix.b{offset - 1} as i64"])
            value = 123
            for i in range(n):
                src.append(f"    h = h * 257 + saved.b{i} as i64")
                value = arithmetic.signed(value * 257 + (1 + i * 31) % 256)
            src.extend(["    h * 257 + frame.tail as i64", "}"])
            for expr in (f"comptime {func}(1)", f"{func}(argc)"):
                main.append(f'    print_int({expr}); println("")')
                output.append(arithmetic.signed(value * 257 + 231))
    path.write_text("\n".join(src + main + ["}"]))
    return "".join(f"{n}\n" for n in output)


def generated(tmp, large):
    """Share the same arithmetic oracles across all hosts and targets."""
    programs = {
        "arithmetic": arithmetic.program,
        "record-layouts": record_program,
        "euclid": arithmetic.gcd_program,
        "divisions": arithmetic.division_program,
        "vectors": vector_program,
        "affine": lambda path: affine_program(path, large),
        "recursion": lambda path: recurrence_program(path, large),
        "bitloop": lambda path: bit_program(path, large),
        "scans": reductions.program,
        "periodic": lambda path: reductions.periodic(path, large),
        "feedback": lambda path: reductions.feedback(path, large),
        "array-updates": reductions.vectors,
        "pressure": pressure_program,
        "wide": wide_program,
    }
    return {tmp / (name + ".jhp"): generate(tmp / (name + ".jhp"))
            for name, generate in programs.items()}


def check_transforms(tmp, compiler, invoke):
    def function(core, name):
        return core.split(b"fn " + name + b" ")[1].split(b"\nfn ")[0]

    source = "tests/unreachable.jhp"
    core = invoke(compiler, "emit-core", "-O3", source, output=None).stdout
    assert b"trace" not in core and b"div " not in core
    for target in ("x86_64", "aarch64", "wasm32"):
        program = tmp / ("pruned-" + target)
        for mode in ("-O0", "-O3"):
            invoke(compiler, "build", mode, source, "--target", target, "-o", program)
            image = program.read_bytes()
            assert (b"UNREACHABLE-TRACE" in image) == (mode == "-O0")
            if target == "wasm32":
                assert (b"fd_write" in image) == (mode == "-O0")

    # A scalar leaf needs neither a saved ARM frame nor a write to
    # Wasm's stack-pointer global. Check the same source in both modes.
    leaf = tmp / "leaf.jhp"
    leaf.write_text("""
fn main(argc: i64) -> i64 {
    let x = ((argc + 2) * 4) >> 1
    if x < 7 { x + 36 } else { x - 3 }
}
""")
    for target, frame_setup in [("aarch64", bytes.fromhex("fd7bbfa9")), ("wasm32", b"\x24\x00")]:
        image = tmp / ("leaf-" + target)
        invoke(compiler, "build", "-O0", leaf, "--target", target, "-o", image)
        plain = image.read_bytes()
        invoke(compiler, "build", "-O3", leaf, "--target", target, "-o", image)
        optimized = image.read_bytes()
        assert frame_setup in plain and frame_setup not in optimized, target
        assert len(optimized) < len(plain), target

    core = invoke(compiler, "emit-core", "-O3", tmp / "recursion.jhp", output=None).stdout
    for name in (b"weighted", b"sparse", b"distant"):
        body = function(core, name)
        assert b"call " not in body and b"jump " in body
    core = invoke(compiler, "emit-core", "-O3", tmp / "bitloop.jhp", output=None).stdout
    assert b"string " in function(core, b"transform0")
    assert b" = lt " in function(core, b"fixed255")
    for count in (256, 4113, 2**64 - 1):
        body = function(core, f"fixed{count}".encode())
        assert b"string " not in body and b" = lt " not in body
    core = invoke(compiler, "emit-core", "-O3", tmp / "affine.jhp", output=None).stdout
    assert b"jump " not in function(core, b"fixed_map5")
    assert b"jump " not in function(core, b"series0")
    core = invoke(compiler, "emit-core", "-O3", tmp / "array-updates.jhp", output=None).stdout
    # The optimized path has a final call to apply all pending scales.
    for case in range(4):
        body = function(core, f"repeat{case}".encode())
        assert body.count(b"call scale") == (1 if case == 3 else 2)


def optimize(tmp, compiler, invoke, cases):
    for path, expected in generated(tmp, False).items():
        invoke(compiler, "run", "-O0", path, output=expected)
    programs = generated(tmp, True)
    check_transforms(tmp, compiler, invoke)
    settings = list(modes())
    # A tail call writes the result of a call directly to an unread
    # parameter. Dereference a caller local on return to check its frame.
    ignored = tmp / "ignored.jhp"
    ignored.write_text(f'include "{Path("lib/io.jhp").resolve()}"\n' + """
fn next_char() -> i64 {
    var c: u8 = 0
    if os_read(0, &c, 1) > 0 { return c as i64 }
    0
}
fn skip(ignored: i64) -> i64 {
    if next_char() == 0 { return 42 }
    skip(next_char())
}
fn main(argc: i64) -> i64 {
    var n = argc
    let p = &n
    let v = skip(argc)
    v + *p - 1
}""")
    invoke(compiler, "run", "-O0", ignored, stdin=b"abc", status=42)
    for mode in settings:
        invoke(compiler, "run", *mode, ignored, stdin=b"abc", status=42)
        for path, args, status, output in cases:
            invoke(compiler, "run", *mode, path, "--", *args, status=status, output=output)
        for path, expected in programs.items():
            invoke(compiler, "run", *mode, path, output=expected)
    source = tmp / "vectors.jhp"
    for bad in [("-O0", "-O3"), ("-O1",), ("-O3", "-O3"), ("-march=unknown",)]:
        invoke(compiler, "check", *bad, source, status=2, error="usage:")
    invoke(compiler, "check", "-march=native", source, status=1, error="requires -O3")
    invoke(compiler, "check", "-O3", "-march=native", "--target", "wasm32", source,
           status=1, error="native x86_64")
    deep = tmp / "deep.jhp"
    deep.write_text("fn sum(n: i64) -> i64 { if n == 0 { return 0 }; n + sum(n - 1) }\n"
                    "fn main() -> i64 { if sum(200000) == 20000100000 { 42 } else { 1 } }")
    invoke(compiler, "run", "-O3", deep, status=42)
    code = tmp / "simplify.jhp"
    code.write_text("fn f(x: i64) -> i64 { x * 10 + 2 }\nfn main() -> i64 { f(4) }")
    core = invoke(compiler, "emit-core", "-O3", code, output=None).stdout
    assert b"const 42\n" in core and b"call f" not in core and b"fn f " not in core
    code.write_text("fn main() { let a = 1 / 0; let b = -9223372036854775808 % -1 }")
    core = invoke(compiler, "emit-core", "-O3", code, output=None).stdout
    assert b"div " in core and b"mod " in core
    results = sum(len(output.splitlines()) for output in programs.values())
    print(f"{len(settings)} optimized modes passed native tests and {results} generated results each")

    first, second = tmp / "opt-first", tmp / "opt-second"
    for mode in settings:
        if len(mode) > 1 and "-march=native" not in mode:
            continue
        invoke(compiler, "build", *mode, "compiler/main.jhp", "-o", first)
        invoke(first, "build", *mode, "compiler/main.jhp", "-o", second)
        assert first.read_bytes() == second.read_bytes()
    invoke(first, "build", "compiler/main.jhp", "-o", first)
    invoke(compiler, "build", "compiler/main.jhp", "-o", second)
    assert first.read_bytes() == second.read_bytes()
    print("the optimized compiler reproduces both optimized and default builds")
