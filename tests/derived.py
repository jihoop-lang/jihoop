"""Check derived affine examples and independent low-degree substitutions."""

from itertools import product


OUTPUT = ("F2 tensor^L_R F2,  R = F2[e]/(e^2)\n"
          "n   d_(n+1)(1)    over F2     [0]  [1]\n"
          "0   e             0           0    1\n"
          "1   e             0           0    1\n"
          "2   e             0           0    1\n")

SHIFT_OUTPUT = ("A = F2 x F2,  M = F2 via the first projection\n"
                "A + M[1]    pi_0 = A,  pi_1 = M,  pi_n = 0 for n >= 2\n"
                "e        e*[0]  e*[1]\n"
                "(0,0)    0      0\n"
                "(1,0)    0      1\n"
                "(0,1)    0      0\n"
                "(1,1)    0      1\n")

OPERATORS = """
def oneN : Nat { suc(zero) }
def twoN : Nat { suc(oneN) }
def first : Slot(twoN) { firstSlot(Slot(oneN)) }
def second : Slot(twoN) { laterSlot(Slot(oneN), firstSlot(Empty)) }
def B : SimplicialRing(Bar(Bool)) { simplicialBar(f2CommRing, zeroRoot(f2CommRing)) }
def face2(i: SimplexOp(twoN, oneN)) -> Bar(Bool, twoN) -> DualF2 {
    fst(act[Bar(Bool)](B, twoN, oneN, i))
}
def repeat1(i: Slot(twoN)) -> DualF2 -> Bar(Bool, twoN) {
    fst(act[Bar(Bool)](B, oneN, twoN, degeneracyOp(oneN, i)))
}
def face1(i: SimplexOp(oneN, zero)) -> DualF2 -> Bool {
    fst(act[Bar(Bool)](B, oneN, zero, i))
}
def before(i: SimplexOp(oneN, zero)) -> Dual(DualF2) -> DualF2 {
    fst(act[Bar(DualF2)](simplicialBar(dualRing, (epsilon, epsilonSquare)), oneN, zero, i))
}
"""

# Vertices 0, 1, 2 have cuts (high, high), (low, high), (low, low).
# Test the square-zero summand in normalized vertex coordinates.
SHIFT = """
import "@libmath/algebra/f2.jhp" *
import "@libmath/algebra/module.jhp" *
import "@libmath/algebra/ring.jhp" *
import "@libmath/data/nat.jhp" *
import "@libmath/data/slots.jhp" *
import "@libmath/derived/interval.jhp" *
import "@libmath/derived/shift.jhp" *
import "@libmath/derived/simplex.jhp" *
import "@libmath/derived/simplicial.jhp" *
import "@libmath/foundations/empty.jhp" *
import "@libmath/foundations/product.jhp" *

def oneN : Nat { suc(zero) }
def twoN : Nat { suc(oneN) }
def first : Slot(twoN) { firstSlot(Slot(oneN)) }
def second : Slot(twoN) { laterSlot(Slot(oneN), firstSlot(Empty)) }
def V : Module(Bool, Bool, f2CommRing) { regularModule(f2CommRing) }
def X(n: Nat) -> Type { ShiftRing(Bool, Bool, f2Add, n) }
def S : SimplicialRing(X) { squareZeroShift[Bool, Bool](f2CommRing, V) }
def high(t: Cut(Empty)) -> Bool {
    match t { lowCut => false, highCut => true, insideCut(i) => match i {} }
}
def tri(a: Bool, x: Bool, y: Bool) -> X(twoN) {
    (a, (fn v => if high(fst(v)(first)) { x } else { and2(high(fst(v)(second)), y) }, refl))
}
def edgeRead(u: X(oneN)) -> Prod(Bool, Bool) { (fst(u), fst(snd(u))(finalOp(zero))) }
def d(r: SimplexOp(twoN, oneN), u: X(twoN)) -> Prod(Bool, Bool) {
    edgeRead(fst(act[X](S, twoN, oneN, r))(u))
}
def triRead(u: X(twoN)) -> Prod(Bool, Bool) {
    (snd(d(faceOp(oneN, second), u)), snd(d(faceOp(oneN, first), u)))
}
def repeat(i: Slot(twoN), x: Bool) -> Prod(Bool, Bool) {
    let e: X(oneN) = (false, (fn v => and2(high(fst(v)(firstSlot(Empty))), x), refl))
    triRead(fst(act[X](S, oneN, twoN, degeneracyOp(oneN, i)))(e))
}
def prodValues(x: X(twoN), y: X(twoN)) -> Prod(Bool, Bool) {
    triRead(times(fst(fst(S)(twoN)), x, y))
}
"""

SHIFT_MAP = """
import "@libmath/algebra/f2.jhp" *
import "@libmath/algebra/module.jhp" *
import "@libmath/derived/shiftmap.jhp" *
import "@libmath/geometry/twopoints.jhp" *

def atPoint(p: Bool, e: F2Pair, x: Bool) -> Bool {
    let V = restrictScalars[F2Pair, Bool, Bool](twoRing, f2CommRing, coordinateHom(p), regularModule(f2CommRing))
    shiftCoordinate[F2Pair, Bool, Bool](twoRing, V, V, multiplyLinear[F2Pair, Bool](twoRing, V, e), x)
}
"""

BAR_ACTION = """
import "@libmath/algebra/f2.jhp" *
import "@libmath/data/nat.jhp" *
import "@libmath/derived/barlinear.jhp" *
"""


def pair(x, y):
    return f"({str(x).lower()}, {str(y).lower()})"


def substitutions():
    # (a + b*t2) + t1*(c + d*t2). The three maps put t1 = 0,
    # identify t1 and t2, or put t2 = 0. The middle face kills t1*t2.
    for a, b, c, d in product((False, True), repeat=4):
        x = pair(pair(a, b), pair(c, d))
        yield "DualF2", f"face2(faceOp(oneN, first), {x})", pair(a, b)
        yield "DualF2", f"face2(faceOp(oneN, second), {x})", pair(a, b ^ c)
        yield "DualF2", f"face2(finalOp(oneN), {x})", pair(a, c)

        # The same bits in P_1 represent (a+b*e) + t1*(c+d*e).
        yield "DualF2", f"before(faceOp(zero, firstSlot(Empty)), {x})", pair(a, b)
        yield "DualF2", f"before(finalOp(zero), {x})", pair(a, b ^ c)

    for a, b in product((False, True), repeat=2):
        x = pair(a, b)
        z = pair(False, False)
        yield "Bool", f"face1(faceOp(zero, firstSlot(Empty)), {x})", str(a).lower()
        yield "Bool", f"face1(finalOp(zero), {x})", str(a).lower()
        yield "Bar(Bool, twoN)", f"repeat1(first, {x})", pair(x, z)
        yield "Bar(Bool, twoN)", f"repeat1(second, {x})", pair(pair(a, False), pair(b, False))


def shifted():
    def tri(a, x, y):
        return f"tri({a}, {x}, {y})".lower()

    for a, x, y in product((False, True), repeat=3):
        # Delete one vertex from (x,y,0), then subtract the new last value.
        for face, value in zip(("faceOp(oneN, first)", "faceOp(oneN, second)", "finalOp(oneN)"),
                               (y, x, x ^ y)):
            yield "Prod(Bool, Bool)", f"d({face}, {tri(a, x, y)})", pair(a, value)
        for b, u, v in product((False, True), repeat=3):
            # (a,m)(b,n) has module coordinate an + bm.
            yield ("Prod(Bool, Bool)", f"prodValues({tri(a, x, y)}, {tri(b, u, v)})",
                   pair((a and u) ^ (b and x), (a and v) ^ (b and y)))
    for x in (False, True):
        yield "Prod(Bool, Bool)", f"repeat(first, {str(x).lower()})", pair(x, x)
        yield "Prod(Bool, Bool)", f"repeat(second, {str(x).lower()})", pair(x, False)


def induced():
    for p, a, b, x in product((False, True), repeat=4):
        call = f"atPoint({str(p).lower()}, {pair(a, b)}, {str(x).lower()})"
        yield "Bool", call, str((b if p else a) and x).lower()


def bar_scalars():
    for n, r, x in product(range(4), (False, True), (False, True)):
        degree = "suc(" * n + "zero" + ")" * n
        call = f"barAction(f2CommRing, {degree}, {str(r).lower()}, {str(x).lower()})"
        yield "Bool", call, str(r and x).lower()


def run(tmp, compiler, invoke):
    source = tmp / "derived.jhp"
    prefix = """import "@libmath/algebra/dual.jhp" *
import "@libmath/algebra/dualextension.jhp" *
import "@libmath/algebra/f2.jhp" *
import "@libmath/data/nat.jhp" *
import "@libmath/data/slots.jhp" *
import "@libmath/derived/bar.jhp" *
import "@libmath/derived/interval.jhp" *
import "@libmath/derived/operators.jhp" *
import "@libmath/derived/power.jhp" *
import "@libmath/derived/simplex.jhp" *
import "@libmath/derived/simplicial.jhp" *
import "@libmath/foundations/empty.jhp" *
"""
    cases = list(substitutions())
    shift = list(shifted())
    maps = list(induced())
    scalars = list(bar_scalars())
    for definitions, checks in ((prefix + OPERATORS, cases), (SHIFT, shift), (SHIFT_MAP, maps),
                                (BAR_ACTION, scalars)):
        source.write_text(definitions + "".join(
            f"theorem check{i} : Path({ty}, {expr}, {value}) {{ refl }}\n"
            for i, (ty, expr, value) in enumerate(checks)))
        invoke(compiler, "check", "--offline", source)

    # Specialize after composing the maps. This should compute without
    # constructing the full degree-100 tower of ring structures.
    point = 'import "@libmath/data/nat.jhp" *\nimport "@libmath/derived/point.jhp" *\n'
    high = "suc(" * 100 + "zero" + ")" * 100
    source.write_text(point + f"theorem high(b: Bool) -> Path(Bool, classCoordinate({high}, b), b) {{ refl }}")
    invoke(compiler, "check", "--offline", source)

    # A non-nilpotent endpoint, reversed cuts, a collapsed positive class
    # and the wrong idempotent must each fail at the offending equality.
    source.write_text(prefix + "def bad : Root(f2CommRing) { (true, refl) }")
    invoke(compiler, "check", source, status=1, error="refl endpoints differ (true != false)")
    source.write_text(prefix + OPERATORS + """
def flipCut(i: Slot(twoN)) -> Cut(Slot(zero)) {
    match i { firstSlot => highCut(Empty), laterSlot(_) => lowCut(Empty) }
}
theorem bad : Path(Bool, cutLe(zero, flipCut(first), flipCut(second)), true) { refl }
""")
    invoke(compiler, "check", source, status=1, error="refl endpoints differ (false != true)")
    source.write_text(point + """
def seven : Nat { suc(suc(suc(suc(suc(suc(suc(zero))))))) }
theorem bad : Path(Bool, classCoordinate(seven, true), false) { refl }
""")
    invoke(compiler, "check", source, status=1, error="refl endpoints differ (true != false)")
    source.write_text(SHIFT_MAP + """
theorem bad : Path(Bool, atPoint(false, idempotent(true), true), true) { refl }
""")
    invoke(compiler, "check", source, status=1, error="refl endpoints differ (false != true)")
    print(f"Derived affines, {len(cases)} bar substitutions, {len(shift)} square-zero calculations, "
          f"{len(maps)} induced maps, {len(scalars)} scalar actions and four rejections passed")
