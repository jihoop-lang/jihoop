"""Compare compiled and interpreted operations with Python integer arithmetic."""

from pathlib import Path
import random


def signed(n):
    return (n + (1 << 63)) % (1 << 64) - (1 << 63)


def quotient(a, b):
    return abs(a) // abs(b) * (-1 if (a < 0) != (b < 0) else 1)


def gcd_program(path):
    source = [f'include "{Path("lib/io.jhp").resolve()}"', """
fn euclid(x: i64, y: i64) -> i64 {
    var a = x
    var b = y
    while b != 0 {
        let t = a % b
        a = b
        b = t
    }
    a + 37 * b
}
fn main() {"""]
    minimum = -(1 << 63)
    maximum = (1 << 63) - 1
    pairs = [(0, 0), (0, 17), (19, 0), (42, 42), (99, 11), (1, maximum),
             (1 << 62, 1 << 61), (maximum, maximum - 1), (minimum, 3),
             (55, minimum), (minimum, minimum), (-13, 21), (21, -13)]
    rng = random.Random(290)
    pairs.extend((rng.randint(1, maximum), rng.randint(1, maximum)) for _ in range(128))
    pairs.extend((rng.randint(minimum, maximum), rng.randint(minimum, maximum)) for _ in range(64))
    expected = []
    for a, b in pairs:
        source.append(f'    print_int(euclid({a}, {b})); println("")')
        while b:
            a, b = b, a - quotient(a, b) * b
        expected.append(a)
    path.write_text("\n".join(source + ["}"]))
    return "".join(f"{n}\n" for n in expected)


def program(path):
    pairs = [
        (-(1 << 63), 3), ((1 << 63) - 1, -3), (-1, -1), (0, 1),
        (-1, 63), (-256, 64), (255, 65), (1 << 32, 127), (1, -65),
        (7, 7), (1 << 44, -(1 << 33)), (-(1 << 47), -(1 << 63)),
        (0x123456789ABCDEF, 0x1234567), (-10001, 333), (42, 11),
    ]
    source = ['include "' + str(Path("lib/io.jhp").resolve()) + '"']
    source.append('fn show(x: i64) { print_int(x); println("") }')
    expected = []
    for index, (a, b) in enumerate(pairs):
        q = quotient(a, b)
        operations = {
            "+": a + b, "-": a - b, "*": a * b, "/": q, "%": a - q * b,
            "&": a & b, "|": a | b, "^": a ^ b, "<<": a << (b & 63), ">>": a >> (b & 63),
            "==": a == b, "!=": a != b, "<": a < b, ">": a > b, "<=": a <= b, ">=": a >= b,
        }
        source.append(f"fn pair{index}(x: i64, y: i64) {{")
        for op, result in operations.items():
            runtime = f"(x {op} y)"
            folded = f"({a} {op} {b})"
            if isinstance(result, bool):
                runtime += " as i64"
                folded += " as i64"
            source.append(f"    show({runtime})")
            source.append(f"    show(comptime ({folded}))")
            expected.extend([signed(result)] * 2)
        source.append("}")
    source.append("fn main() {")
    for i, (a, b) in enumerate(pairs):
        source.append(f"    pair{i}({a}, {b})")
    source.append("}")
    path.write_text("\n".join(source))
    return "".join(f"{n}\n" for n in expected)


def division_program(path):
    """Exercise constant quotients, remainders and both orders of a pair."""
    rng = random.Random(472)
    low, high = -(1 << 63), (1 << 63) - 1
    divisors = [low, low + 1, high, 1, 2, 3, 5, 7, 10, 37, 127, 128, 129, 1000000007]
    divisors += [sign * ((1 << k) + delta)
                 for k in (8, 16, 31, 32, 48, 62)
                 for delta in (-1, 0, 1) for sign in (-1, 1)]
    divisors += [rng.randrange(2, 1 << k) * rng.choice((-1, 1)) for k in range(3, 64)]
    inputs = [low, low + 1, high, high - 1, -1, 0, 1, 37, -37, 0x100000001]
    for d in divisors:
        # Near an exact multiple close to either endpoint.
        for a in (low, high):
            multiple = quotient(a, d) * d
            inputs.extend(x for x in (multiple - 1, multiple, multiple + 1) if low <= x <= high)
    inputs = sorted(set(inputs + [rng.randint(low, high) for _ in range(37)]))
    source = [f'include "{Path("lib/io.jhp").resolve()}"',
              "fn digest(x: i64) -> i64 {", "    var h = 7"]
    for i, d in enumerate(divisors):
        pair = [f"    let q{i} = x / {d}", f"    let r{i} = x % {d}"]
        source.extend(reversed(pair) if i % 2 else pair)
        source.append(f"    h = (h * 131 + q{i}) ^ (r{i} * 65537)")
    # Vary which result is multiplied, the ordering of both operations
    # and whether the other term is added or subtracted.
    scaled = []
    for j in range(32):
        d = rng.choice([low, high, 8, -17, 37, -(1 << 39), 0x111111111111111])
        scale = rng.choice([low, high, 3, 5, -9, 1000000007, rng.randint(low, high)])
        scaled.append((d, scale))
        pair = [f"    let quot{j} = x / {d}", f"    let rem{j} = x % {d}"]
        source.extend(reversed(pair) if j & 1 else pair)
        a, b = (f"quot{j}", f"rem{j}") if j & 2 else (f"rem{j}", f"quot{j}")
        source.append(f"    let scaled{j} = {a} * {scale}")
        left, right = (b, f"scaled{j}") if j & 4 else (f"scaled{j}", b)
        op = "-" if j & 8 else "+"
        source.append(f"    let z{j} = {left} {op} {right}")
        source.append(f"    h = (h * 17) ^ z{j}")
        if j & 16:
            source.append(f"    h += quot{j}")
    source.extend(["    h", "}", "fn main() {"])
    expected = []
    for a in inputs:
        h = 7
        for d in divisors:
            q = quotient(a, d)
            h = signed((h * 131 + q) ^ ((a - q * d) * 65537))
        for j, (d, scale) in enumerate(scaled):
            q = quotient(a, d)
            r = a - q * d
            x, y = (q * scale, r) if j & 2 else (r * scale, q)
            if j & 4:
                x, y = y, x
            h = signed((h * 17) ^ (x - y if j & 8 else x + y))
            if j & 16:
                h = signed(h + q)
        expected.append(h)
        source.append(f'    print_int(digest({a})); println("")')
    path.write_text("\n".join(source + ["}"]))
    return "".join(f"{n}\n" for n in expected)
