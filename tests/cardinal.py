"""Check cardinal witnesses against finite computations outside the kernel."""

from itertools import product
from pathlib import Path


DEFAULT = ("0101", "1110", "1000", "0110")


def display(rows):
    bits = "".join(row[i] for i, row in enumerate(rows))
    missing = bits.translate(str.maketrans("01", "10"))
    assert missing not in rows
    return ("".join(f"row {i:<5} {row}\n" for i, row in enumerate(rows))
            + f"diagonal  {bits}\nmissing   {missing}\n")


def check_computations(source, compiler, invoke):
    # Generate the enumeration by walking diagonals, independent of the
    # triangular-number formula used for the forward map.
    pairs = [(i, d - i) for d in range(10) for i in range(d + 1)]
    lines = ['import "@libmath/cardinal.jhp" *', 'def n0 : Nat { zero }']
    lines.extend(f"def n{i} : Nat {{ suc(n{i-1}) }}" for i in range(1, len(pairs)))
    checks = []
    for rank, (x, y) in enumerate(pairs):
        tag = "onRight" if rank % 2 else "onLeft"
        side = f"{tag}(Nat, Nat, n{rank // 2})"
        checks.extend([
            f"Path(Nat, pairNat(n{x}, n{y}), n{rank})",
            f"Path(Prod(Nat, Nat), unpairNat(n{rank}), (n{x}, n{y}))",
            f"Path(Nat, interleaveNat({side}), n{rank})",
            f"Path(Alternative(Nat, Nat), splitNat(n{rank}), {side})",
        ])
    for i, j in product(range(8), repeat=2):
        checks.extend([
            f"Path(Bool, verdict(decideNat(n{i}, n{j})), {str(i == j).lower()})",
            f"Path(Bool, natLess(n{i}, n{j}), {str(i < j).lower()})",
        ])
    for i, j in product(range(5), repeat=2):
        checks.extend([f"Path(Nat, timesNat(n{i}, n{j}), n{i * j})",
                       f"Path(Nat, natOfSlot(n{i+j+1}, slotOfNat(n{i+j+1}, n{i}, refl)), n{i})"])
        if i ** j < len(pairs):
            checks.append(f"Path(Nat, powNat(n{i}, n{j}), n{i ** j})")
    lines.extend(f"theorem test{i} : {eq} {{ refl }}" for i, eq in enumerate(checks))
    comparisons = []
    for i, j in product(range(8), repeat=2):
        if i < j:
            comparisons.append(f"theorem smaller{i}_{j} : CardLT(finiteCard(n{i}), finiteCard(n{j})) "
                               f"{{ finiteLT(n{i}, n{j}, refl) }}")
            for name in ("aleph", "beth"):
                comparisons.append(f"theorem grow{name}{i}_{j}(em: ExcludedMiddle) -> "
                                   f"CardLT({name}(n{i}), {name}(n{j})) {{ {name}LT(em, n{i}, n{j}, refl) }}")
    for i, j in product(range(4), repeat=2):
        for operation, result in (("Add", i + j), ("Mul", i * j), ("Pow", i ** j)):
            comparisons.append(f"theorem finite{operation}{i}_{j} : Path(Cardinal, "
                               f"card{operation}(finiteCard(n{i}), finiteCard(n{j})), finiteCard(n{result})) "
                               f"{{ finite{operation}(n{i}, n{j}) }}")
    source.write_text("\n".join(lines + comparisons))
    invoke(compiler, "check", source)
    return len(checks), len(comparisons)


BAD = (
    # The exponent is the domain of the function space.
    ('arithmetic', 'theorem bad : Path(Cardinal, cardPow(cardTwo, cardZero), '
     'cardPow(cardZero, cardTwo)) { refl }', 'refl endpoints differ'),
    ('countable', 'theorem bad : Path(Nat, pairNat(zero, suc(zero)), '
     'pairNat(suc(zero), zero)) { refl }', 'refl endpoints differ'),
    ('finiteorder', 'theorem bad : CardLT(finiteCard(zero), finiteCard(zero)) '
     '{ finiteLT(zero, zero, refl) }', 'refl endpoints differ'),
    # The injection is in the wrong direction.
    ('finite', 'theorem bad(n: Nat) -> CardLE(aleph0, finiteCard(n)) '
     '{ fst(finiteLTAleph0(n)) }', 'type mismatch'),
    # Excluded middle must be supplied; the checker cannot manufacture it.
    ('beth', 'theorem bad : CardLT(aleph0, continuum) { cantorLT(aleph0) }', 'type mismatch'),
    ('natorder', 'theorem bad : NatBefore(suc(zero), zero) { refl }', 'refl endpoints differ'),
    ('limit', 'theorem bad(em: ExcludedMiddle, y: Cardinal, w: WellOrderable(y), '
     'h: (n: Nat) -> CardLE(beth(n), y)) -> CardLE(bethOmega, y) '
     '{ bethOmegaLeast(em, y, w, h) }', 'type mismatch'),
    ('hypothesis', 'theorem bad(em: ExcludedMiddle) -> CardLE(aleph1, continuum) '
     '{ aleph1LEContinuum(em) }', 'type mismatch'),
    ('exponent', 'theorem bad(em: ExcludedMiddle, x: Cardinal, y: Cardinal, h: CardLE(x, y)) '
     '-> CardLE(cardPow(cardZero, x), cardPow(cardZero, y)) '
     '{ cardPowMonoExponent(em, cardZero, x, y, h) }', 'type mismatch'),
    ('growth', 'theorem bad(em: ExcludedMiddle) -> CardLT(aleph1, aleph0) '
     '{ alephLT(em, suc(zero), zero, refl) }', 'refl endpoints differ'),
    ('stronglimit', 'theorem bad(em: ExcludedMiddle) -> StrongLimit(bethOmega) '
     '{ bethOmegaStrongLimit(em) }', 'type mismatch'),
    ('hypothesis', 'theorem bad(em: ExcludedMiddle, gch: GCHForWellOrders) '
     '-> Path(Cardinal, bethOmega, alephOmega) { gchBethAlephOmega(em, gch) }', 'type mismatch'),
    # Neither CH nor an inverse function follows by reflexivity or projection.
    ('aleph', 'import "@libmath/cardinal/continuum.jhp" *\n'
     'theorem bad : Path(Cardinal, aleph1, continuum) { refl }', 'refl endpoints differ'),
    ('basic', 'def bad(X: SetObject, Y: SetObject, p: Path(Cardinal, cardinality(X), cardinality(Y))) '
     '-> Equiv(fst(X), fst(Y)) { fst(cardinalEquality(X, Y))(p) }', 'type mismatch'),
)


def run(tmp, compiler, invoke):
    source = tmp / "cardinal.jhp"
    count, comparisons = check_computations(source, compiler, invoke)
    for name, body, error in BAD:
        source.write_text(f'import "@libmath/cardinal.jhp" *\nimport "@libmath/cardinal/{name}.jhp" *\n{body}\n')
        invoke(compiler, "check", source, status=1, error=error)

    example = Path("examples/cardinal.jhp")
    program = tmp / "diagonal"
    invoke(compiler, "build", "-O3", example, "-o", program)
    squares = 0
    for n in range(1, 4):
        words = map("".join, product("01", repeat=n))
        for rows in product(words, repeat=n):
            invoke(program, *rows, output=display(rows))
            squares += 1
    wide = ("0" * 11,) * 11
    invoke(program, *wide, output=display(wide))
    invoke(program, "01", "0", status=1, error="n rows of n bits each")
    invoke(program, "0x", "00", status=1, error="expected binary digits")
    ir = invoke(compiler, "emit-core", example, output=None).stdout
    assert b"call diagonalBit " in ir
    assert all(name not in ir for name in (b"missingRow", b"continuum", b"Cardinal", b"Injection"))
    print(f"{count} cardinal computations, {comparisons} inequalities and arithmetic laws, "
          f"{squares} binary squares and {len(BAD)} rejected proofs passed")
