"""Compare compiled and interpreted operations with Python integer arithmetic."""

from pathlib import Path


def signed(n):
    return (n + (1 << 63)) % (1 << 64) - (1 << 63)


def program(path):
    pairs = [
        (-(1 << 63), 3), ((1 << 63) - 1, -3), (-1, -1), (0, 1),
        (-1, 63), (-256, 64), (255, 65), (1 << 32, 127), (1, -65),
        (7, 7), (1 << 44, -(1 << 33)), (-(1 << 47), -(1 << 63)),
        (0x123456789ABCDEF, 0x1234567), (-10001, 333), (42, 11),
    ]
    source = ['include "' + str(Path("lib/io.jp").resolve()) + '"']
    source.append('fn show(x: i64) { print_int(x); println("") }')
    expected = []
    for index, (a, b) in enumerate(pairs):
        q = abs(a) // abs(b) * (-1 if (a < 0) != (b < 0) else 1)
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
