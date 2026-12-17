"""Compare repeated reductions with a fresh Python sum on every iteration."""

from pathlib import Path
import operator

from arithmetic import signed


def program(path):
    source = [f'include "{Path("lib/io.jhp").resolve()}"',
              f'include "{Path("lib/arena.jhp").resolve()}"']
    main = ["""fn main() {
    let mem = arena()
    let data = alloc(mem, 384 * 8) as *i64
    let bytes = alloc(mem, 384)
    var i = 0
    while i < 384 {
        data[i] = (i + 1) * 0x7846435210abcdef
        bytes[i] = (i * 19 + 245) as u8
        i += 1
    }"""]
    words = [signed((i + 1) * 0x7846435210abcdef) for i in range(384)]
    octets = [(i * 19 + 245) % 256 for i in range(384)]
    expected = []
    ops = [
        ("x[i] as i64", lambda a, b: a),
        ("x[i]", lambda a, b: a),
        ("x[i] + y[i]", operator.add),
        ("x[i] - y[i]", operator.sub),
        ("x[i] * y[i]", operator.mul),
        ("x[i] ^ y[i]", operator.xor),
        ("x[i] | y[i]", operator.or_),
        ("x[i] & y[i]", operator.and_),
    ]
    for k, (expr, op) in enumerate(ops):
        ty = "u8" if k == 0 else "i64"
        updated = "y" if k in (3, 5, 7) else "x"
        data = octets if k == 0 else words
        ptr = "bytes" if k == 0 else "data"
        # The reduction is declared after its caller. Use a nonzero seed,
        # a non-unit change, and sometimes update the right operand.
        source.append(f"""
fn update{k}(x: *{ty}, y: *{ty}, n: i64, rounds: i64) -> i64 {{
    var total = 13
    var j = 0
    while j < rounds {{
        {updated}[(j * 7) & 127] += 83
        total = (total * 19) ^ reduce{k}(x, y, n)
        j += 1
    }}
    total
}}
fn reduce{k}(x: *{ty}, y: *{ty}, n: i64) -> i64 {{
    var sum = -7
    var i = 0
    while i < n {{
        sum += {expr}
        i += 1
    }}
    sum
}}""")
        # Disjoint, adjacent, identical, overlapping in both directions,
        # outside the scanned prefix, empty scans, and zero trips.
        for a, b, n, rounds in [(0, 192, 128, 257), (128, 0, 128, 91), (9, 9, 100, 37),
                                (7, 15, 99, 55), (26, 9, 73, 59), (1, 179, 0, 19),
                                (44, 0, -3, 27), (11, 53, 125, 0)]:
            total = 13
            for j in range(rounds):
                pos = (b if updated == "y" else a) + (j * 7 & 127)
                value = data[pos] + 83
                data[pos] = value % 256 if k == 0 else signed(value)
                step = -7 + sum(op(data[a + i], data[b + i]) for i in range(n))
                total = signed((total * 19) ^ step)
            expected.append(total)
            main.append(f'    print_int(update{k}({ptr} + {a}, {ptr} + {b}, {n}, {rounds})); println("")')
    path.write_text("\n".join(source + main + ["    release(mem)", "}"]))
    return "".join(f"{v}\n" for v in expected)


def vectors(path):
    """Check every predicate and forward dependencies at vector boundaries."""
    source = [f'include "{Path("lib/io.jhp").resolve()}"',
              f'include "{Path("lib/arena.jhp").resolve()}"', """
fn checksum(p: *i64, end: i64) -> i64 {
    var h = end
    var i = 0
    while i < 256 {
        h = h * 65537 + p[i]
        i += 1
    }
    h
}"""]
    main = ["""fn main() {
    let mem = arena()
    let data = alloc(mem, 2048) as *i64
    var i = 0
    while i < 256 {
        data[i] = (i + 1) * 0x7846435210abcdef
        i += 1
    }
    data[4] = -9223372036854775808
    data[5] = 9223372036854775807
    data[6] = 0"""]
    data = [signed((i + 1) * 0x7846435210abcdef) for i in range(256)]
    data[4:7] = [-(1 << 63), (1 << 63) - 1, 0]
    expected = []
    for k, (op, cmp) in enumerate([("<", operator.lt), (">", operator.gt), ("==", operator.eq),
                                   ("!=", operator.ne), ("<=", operator.le), (">=", operator.ge)]):
        for swap in (False, True):
            expr = f"v {op} x[i]" if swap else f"x[i] {op} v"
            name = f"count{k}_{int(swap)}"
            source.append(f"""
fn {name}(x: *i64, n: i64, v: i64) -> i64 {{
    var count = -9
    var i = 1
    while i < n {{
        count += ({expr}) as i64
        i += 1
    }}
    count ^ (i << 20)
}}""")
            for stop, v in [(0, 0), (9, -3), (16, 1), (33, data[4]), (34, data[5]),
                            (67, 0), (157, data[30]), (256, -12345678)]:
                count = sum(cmp(v, x) if swap else cmp(x, v) for x in data[1:stop])
                expected.append((count - 9) ^ (max(stop, 1) << 20))
                main.append(f'    print_int({name}(data, {stop}, {v})); println("")')
    for k, (statement, op) in enumerate([
        ("x[i] += y[i]", lambda x, y, a: x + y),
        ("x[i] *= y[i]", lambda x, y, a: x * y),
        ("x[i] += y[i] * a", lambda x, y, a: x + y * a),
        ("x[i] -= a * y[i]", lambda x, y, a: x - y * a),
    ]):
        source.append(f"""
fn change{k}(x: *i64, y: *i64, start: i64, stop: i64, a: i64) -> i64 {{
    var i = start
    while i < stop {{
        {statement}
        i += 1
    }}
    i
}}""")
        for offset in [-35, -1, 0, 1, 7, 8, 15, 16, 31, 32, 35, 111]:
            for start, stop in [(5, 3), (-2, 31), (3, 99)]:
                scale = signed(0x2456123471234567 * (offset + 7))
                y = 42
                x = y + offset
                for i in range(start, stop):
                    data[x + i] = signed(op(data[x + i], data[y + i], scale))
                h = max(start, stop)
                for value in data:
                    h = signed(h * 65537 + value)
                expected.append(h)
                call = f"change{k}(data + {x}, data + {y}, {start}, {stop}, {scale})"
                main.append(f'    print_int(checksum(data, {call})); println("")')
    # Repeated vector updates can be combined only with stable, disjoint
    # inputs. Run an ordinary forward loop in Python, even for aliases.
    for k, (op, expr, changing) in enumerate([
        ("+", "x[(i & 63) - 1] ^ i", False),
        ("-", "x[i & 31] * 11 - 5", False),
        ("+", "1 - 2 * (i & 1)", False),
        ("-", "x[i & 31] * 37", True),
    ]):
        src = "y + (i & 3)" if changing else "y"
        source.append(f"""
fn scale{k}(factor: i64, x: *i64, count: i64, y: *i64) {{
    var j = 0
    while j < count {{
        x[j] {op}= y[j] * factor
        j += 1
    }}
}}
fn repeat{k}(x: *i64, y: *i64, n: i64, rounds: i64) -> i64 {{
    var i = 0
    while i < rounds {{
        scale{k}({expr}, x, n, {src})
        i += 1
    }}
    i
}}""")
        main.append("    i = 0; while i < 256 { data[i] = (i + 7) * 331; i += 1 }")
        data = [(i + 7) * 331 for i in range(256)]
        for x, y, n, rounds in [(8, 144, 63, 0), (8, 144, 63, 1), (8, 144, 63, 19),
                                (81, 17, 64, 67), (8, 164, 31, 71), (41, 41, 19, 13),
                                (19, 31, 78, 5), (34, 31, 65, 7), (5, 168, -1, 7),
                                (7, 12, 0, 5), (4, 128, 115, 17)]:
            for i in range(rounds):
                a = data[x + (i & 31)]
                factor = (data[x + (i & 63) - 1] ^ i, a * 11 - 5, 1 - 2 * (i & 1), a * 37)[k]
                if op == "-":
                    factor = -factor
                for j in range(n):
                    index = y + j + ((i & 3) if changing else 0)
                    data[x + j] = signed(data[x + j] + data[index] * factor)
            h = rounds
            for value in data:
                h = signed(h * 65537 + value)
            expected.append(h)
            call = f"repeat{k}(data + {x}, data + {y}, {n}, {rounds})"
            main.append(f'    print_int(checksum(data, {call})); println("")')
    path.write_text("\n".join(source + main + ["    release(mem)", "}"]))
    return "".join(f"{v}\n" for v in expected)


def periodic(path, huge):
    """Check masked index sums, including skipped cycles and partial periods."""
    source = [f'include "{Path("lib/io.jhp").resolve()}"',
              f'include "{Path("lib/arena.jhp").resolve()}"', """
fn term(p: *i64, i: i64) -> i64 {
    if i < 0 { return 0 }
    p[i] ^ (p[i + 1] >> 7)
}
fn change(p: *i64, i: i64) -> i64 {
    p[i] += 1
    p[i]
}
fn writes(p: *i64, n: i64) -> i64 {
    var i = 0
    var total = 0
    while i < n {
        total += change(p, i & 3)
        i += 1
    }
    total
}
fn unmasked(n: i64) -> i64 {
    var i = 0
    var total = 0
    while i < n {
        total += ((i * 13) & 7) ^ i
        i += 1
    }
    total
}
fn dependent(n: i64) -> i64 {
    var i = 0
    var total = 3
    while i < n {
        total += (i & 7) ^ total
        i += 1
    }
    total
}"""]
    main = ["""fn main() {
    let mem = arena()
    let p = alloc(mem, 65 * 8) as *i64
    var i = 0
    while i < 65 {
        p[i] = i * 0x12567890abcdef - 97771
        i += 1
    }"""]
    data = [signed(i * 0x12567890abcdef - 97771) for i in range(65)]
    expected = []
    lower, upper = -(1 << 63), (1 << 63) - 1
    bounds = [(-7, -9), (3, 3), (12, 13), (upper - 3, upper)]
    bounds.extend((-127, -127 + n) for n in [17, 63, 64, 65, 109, 128, 192, 451, 8127])
    if huge:
        bounds.extend([(lower, upper), (lower, 0), (lower + 17, 1729)])
    for name, update, mask, value in [
        ("plus", "total += term(p, (i * 7 + seed) & 63)", 63,
         lambda k: data[k & 63] ^ (data[(k & 63) + 1] >> 7)),
        ("minus", "total -= p[(i * 7 + seed) & 21]", 21, lambda k: -data[k & 21]),
        ("xor", "total = total ^ (((i * 7 + seed) & 1) * 113)", 1, lambda k: (k & 1) * 113),
    ]:
        source.append(f"""
fn cycle_{name}(p: *i64, start: i64, end: i64, seed: i64) -> i64 {{
    var total = -113
    var i = start
    while i < end {{
        {update}
        i += 1
    }}
    total ^ (i << 7)
}}""")
        for start, end in bounds:
            # Count occurrences of each residue independently.
            total = -113
            period = 1 << mask.bit_length()
            for j in range(period):
                freq = max(0, (end - start + period - j - 1) // period)
                v = value((start + j) * 7 - 39)
                if name == "xor":
                    if freq & 1:
                        total ^= v
                else:
                    total += freq * v
            expected.append(signed(total ^ (max(start, end) << 7)))
            main.append(f'    print_int(cycle_{name}(p, {start}, {end}, -39)); println("")')
    changed, raw, dep = 0, 0, 3
    for i in range(78):
        data[i & 3] += 1
        changed += data[i & 3]
        raw += (i * 13 & 7) ^ i
        dep = signed(dep + ((i & 7) ^ dep))
    expected.extend([signed(changed), raw, dep])
    main.extend(f'    print_int({expr}); println("")'
                for expr in ["writes(p, 78)", "unmasked(78)", "dependent(78)"])
    path.write_text("\n".join(source + main + ["    release(mem)", "}"]))
    return "".join(f"{v}\n" for v in expected)


def feedback(path, huge):
    """Exercise repeated low bits, longer cycles and the scalar fallback."""
    source = [f'include "{Path("lib/io.jhp").resolve()}"',
              f'include "{Path("lib/arena.jhp").resolve()}"']
    main = ["""fn main() {
    let mem = arena()
    let data = alloc(mem, 32)
    let zeros = alloc(mem, 32)
    var i = 0
    while i < 32 {
        data[i] = (i * 13 + 51) as u8
        i += 1
    }"""]
    expected = []
    cases = [
        ("x ^ data[i & 31] as i64", lambda x, i: x ^ (((i & 31) * 13 + 51) & 255), 179),
        ("data[i & 31] as i64 ^ x", lambda x, i: (((i & 31) * 13 + 51) & 255) ^ x, -12),
        ("x + ((i * 3) & 13)", lambda x, i: x + (i * 3 & 13), -123456789012345),
        ("x - ((i + 11) & 7)", lambda x, i: x - ((i + 11) & 7), 0x123456789abcd),
        ("x ^ (((i & 63) + 15) & 7)", lambda x, i: x ^ (((i & 63) + 15) & 7), -127),
        # A full-width XOR input cannot use the low-byte argument.
        ("x ^ (((i & 3) + 1) << 33)", lambda x, i: x ^ (((i & 3) + 1) << 33), 29),
    ]
    for j, (expr, op, scale) in enumerate(cases):
        source.append(f"""
fn rolling{j}(data: *u8, value: i64, start: i64, end: i64) -> i64 {{
    var i = start
    var x = value
    while i < end {{
        x = ({expr}) * {scale}
        i += 1
    }}
    x ^ i
}}""")
        for n in [-3, 0, 1, 31, 32, 33, 63, 64, 65, 95, 127, 129, 513, 4097, 32791]:
            start = (1 << 63) - 32792 if n & 1 else -186
            seed = x = -1125899906842597 + n * 19
            for i in range(start, start + n):
                x = signed(op(x, i) * scale)
            expected.append(x ^ max(start, start + n))
            main.append(f'    print_int(rolling{j}(data, {seed}, {start}, {start + n})); println("")')
    if huge:
        # Zero input makes the mathematical result an ordinary power.
        n = 2**64 - 1
        expected.append(signed(83 * pow(179, n, 2**64)) ^ (2**63 - 1))
        main.append(f'    print_int(rolling0(zeros, 83, {-2**63}, {2**63 - 1})); println("")')
    path.write_text("\n".join(source + main + ["    release(mem)", "}"]))
    return "".join(f"{v}\n" for v in expected)
