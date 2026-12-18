"""Check points, fractions and sections over two different four-element rings."""

from itertools import product


# Encode elements of F2 x F2 as bit masks. The low bit is the left coordinate.
RING = range(4)


def primes(mul):
    for mask in range(1 << len(RING)):
        p = {x for x in RING if mask & (1 << x)}
        if 0 not in p or 3 in p:
            continue
        if any(x ^ y not in p for x in p for y in p):
            continue
        if any(mul(x, y) not in p for x in RING for y in p):
            continue
        if all(mul(x, y) not in p or x in p or y in p for x, y in product(RING, repeat=2)):
            yield p


def stalk_values(p):
    # Compare with 0/1 and 1/1 via the usual cross-product criterion
    # with a multiplier. No assumption about cancellability is valid here.
    den = set(RING) - p

    def equal(x, s, y, t):
        return any(u & ((x & t) ^ (y & s)) == 0 for u in den)

    for x, s in product(RING, sorted(den)):
        zero = equal(x, s, 0, 3)
        one = equal(x, s, 3, 3)
        assert zero != one
        yield x, s, one


def bit(x):
    return "true" if x else "false"


def pair(x):
    return f"({bit(x & 1)}, {bit(x & 2)})"


PREFIX = '''import "@libmath/geometry.jhp" *
import "@libmath/geometry/twocharts.jhp" *
import "@libmath/geometry/twopoints.jhp" *
import "@libmath/geometry/twosections.jhp" *
import "@libmath/algebra/f2.jhp" *
def T : Space { zariski(twoRing) }
def O : RingSheaf(T) { structure(fst(twoScheme)) }
def V : Open(T) { whole(T) }
def glued : Bool -> Bool -> GlobalSections(twoScheme) { glueBits }
def atChart(b: Bool, a: GlobalSections(twoScheme)) -> Bool {
    fieldRead(fst(pullGlobal(fieldScheme, twoScheme, includePoint(b), a))(f2Point, star))
}
'''


BAD = (
    # The zero map is additive and multiplicative, but fails the unit law.
    ("""def bad : RingHom(Bool, Bool, f2CommRing, f2CommRing) {
        (fn x => false, (fn x => fn y => refl, (fn x => fn y => refl, refl)))
    }""", "refl endpoints differ"),
    # A vanishing product need not have zero first factor.
    ("""def bad : PrimeIdeal(twoRing, fn a => Path(F2Pair, a, (false, false))) {
        let P = fn (a: F2Pair) => Path(F2Pair, a, (false, false));
        (zeroIdeal(twoRing), (fn p => trueNonzero(path i => fst(p(i))),
            fn x => fn y => fn u => orLeft[P(x), P(y)](u)))
    }""", "type mismatch"),
    # The right idempotent is zero in the left stalk, not a denominator.
    ("""def bad : Stalk(twoRing, twoPoint(false)) {
        germ(twoRing, twoPoint(false), (true, true), idempotent(true), trueNonzero)
    }""", "type mismatch"),
    # The local maps go in the direction opposite to the original homomorphism.
    ("""def bad : SchemeMorphism(twoScheme, fieldScheme) {
        affineMap[F2Pair, Bool](twoRing, f2CommRing, coordinateHom(false))
    }""", "type mismatch"),
    # The same formulas that glue over disjoint opens disagree on two copies of the whole space.
    ("""def bad : CompatibleSections(T, fst(O), Bool, fn i => V,
        fn i => globalElement(twoRing, (i, i))) {
        fn i => fn j => fn p => fn u => fn v => refl
    }""", "refl endpoints differ"),
    # A projection does not interchange the two components.
    ("""theorem bad : Path(Bool, atChart(false, glued(false, true)), true) { refl }""",
     "refl endpoints differ (false != true)"),
)


def dual_sections(source, compiler, invoke):
    # Truncated polynomial multiplication modulo epsilon squared.
    def mul(x, y):
        return ((x & 1) * y) ^ ((y & 1) * (x & 2))

    assert list(primes(mul)) == [{0, 2}]
    prefix = '''import "@libmath/algebra/dual.jhp" *
import "@libmath/geometry/fatpoint.jhp" *
import "@libmath/geometry.jhp" *
import "@libmath/geometry/twocharts.jhp" *
import "@libmath/geometry/twopoints.jhp" *
import "@libmath/geometry/twosections.jhp" *
import "@libmath/algebra/f2.jhp" *
def T : Space { zariski(dualRing) }
def O : RingSheaf(T) { structure(fst(fatPoint)) }
def V : Open(T) { whole(T) }
def s : DualF2 -> GlobalSections(fatPoint) { globalElement(dualRing) }
def readFat : GlobalSections(fatPoint) -> DualF2 { localValue(dualRing, dualLocal) }
def reduce(x: DualF2) -> Bool {
    fieldRead(fst(pullGlobal(fieldScheme, fatPoint, reducedPoint, s(x)))(f2Point, star))
}
'''
    checks = [f"theorem red{x} : Path(Bool, reduce({pair(x)}), {bit(x & 1)}) {{ refl }}" for x in RING]
    for x, y in product(RING, repeat=2):
        args = f"T, O, V, s({pair(x)}), s({pair(y)})"
        for op, result in (("Add", x ^ y), ("Mul", mul(x, y))):
            expr = f"readFat(section{op}({args}))"
            checks.append(f"theorem test{op}{x}{y} : Path(DualF2, {expr}, {pair(result)}) {{ refl }}")
    source.write_text(prefix + "\n".join(checks))
    invoke(compiler, "check", source)
    source.write_text(prefix + "theorem bad : Path(Bool, snd(readFat(infinitesimal)), false) { refl }")
    invoke(compiler, "check", source, status=1, error="refl endpoints differ (true != false)")
    print(f"One point, {len(checks)} dual number calculations and a nonzero nilpotent passed")


def run(tmp, compiler, invoke):
    source = tmp / "geometry.jhp"
    points = sorted(primes(lambda x, y: x & y), key=lambda p: 1 in p)
    assert points == [{0, 2}, {0, 1}]
    checks = []
    for i, p in enumerate(points):
        b = bit(i)
        checks.append((f"sideOf(twoPoint({b}))", i))
        for a in RING:
            checks.append((f"coordinate({b}, {pair(a)})", a not in p))
            checks.append((f"atChart({b}, glued{pair(a)})", a not in p))
        for x, s, one in stalk_values(p):
            z = f"germ(twoRing, twoPoint({b}), {pair(x)}, {pair(s)}, trueNonzero)"
            checks.append((f"readStalk({b}, {z})", one))
        for x, y in product(RING, repeat=2):
            args = f"T, O, V, glued{pair(x)}, glued{pair(y)}"
            checks.append((f"readSection({b}, sectionAdd({args}))", x ^ y not in p))
            checks.append((f"readSection({b}, sectionMul({args}))", x & y not in p))
    source.write_text(PREFIX + "\n".join(
        f"theorem check{i} : Path(Bool, {expr}, {bit(value)}) {{ refl }}"
        for i, (expr, value) in enumerate(checks)))
    invoke(compiler, "check", source)
    for snippet, error in BAD:
        source.write_text(PREFIX + snippet + "\n")
        invoke(compiler, "check", source, status=1, error=error)

    ir = invoke(compiler, "emit-core", "examples/scheme.jhp", output=None).stdout
    assert b"call row " in ir
    assert all(name not in ir for name in (b"Scheme", b"twoPoint", b"sideOf", b"glueBits", b"pullGlobal"))
    print(f"Two primes, {len(checks)} spectrum, stalk and section computations and {len(BAD)} rejections passed")
    dual_sections(source, compiler, invoke)
