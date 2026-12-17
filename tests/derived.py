"""Check the simplicial bar against independent low-degree substitutions."""

from itertools import product


OUTPUT = ("F2 tensor^L_R F2,  R = F2[e]/(e^2)\n"
          "n   d_(n+1)(1)    over F2     [0]  [1]\n"
          "0   e             0           0    1\n"
          "1   e             0           0    1\n"
          "2   e             0           0    1\n")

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


def run(tmp, compiler, invoke):
    source = tmp / "derived.jhp"
    prefix = 'include "@std/math/derived/bar.jhp"\ninclude "@std/math/algebra/dual.jhp"\n'
    cases = list(substitutions())
    source.write_text(prefix + OPERATORS + "".join(
        f"theorem check{i} : Path({ty}, {expr}, {value}) {{ refl }}\n"
        for i, (ty, expr, value) in enumerate(cases)))
    invoke(compiler, "check", "--offline", source)

    # Specialize after composing the maps. This should compute without
    # constructing the full degree-100 tower of ring structures.
    point = 'include "@std/math/derived/point.jhp"\n'
    high = "suc(" * 100 + "zero" + ")" * 100
    source.write_text(point + f"theorem high(b: Bool) -> Path(Bool, classCoordinate({high}, b), b) {{ refl }}")
    invoke(compiler, "check", "--offline", source)

    # A non-nilpotent endpoint, reversing the two cuts, and collapsing a
    # positive class must each fail at the offending equality.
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
    print(f"Derived self-intersection, {len(cases)} bar substitutions and three rejections passed")
