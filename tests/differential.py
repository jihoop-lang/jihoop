"""Finite oracles for derivations, exact forms and the de Rham examples."""

from itertools import product
from os.path import relpath


# Bits index square-free monomials, ordered 1,x,y,xy. A repeated
# variable in a product kills the entire monomial.
def multiplication(terms):
    basis = range(terms)
    ring = range(1 << terms)

    def mul(a, b):
        result = 0
        for i, j in product(basis, repeat=2):
            if a & (1 << i) and b & (1 << j) and not (i & j):
                result ^= 1 << (i | j)
        return result

    return [[mul(a, b) for b in ring] for a in ring]


def derivations(terms):
    # Enumerate every linear map killing 1, including arbitrary images
    # of xy. Keep exactly the maps satisfying Leibniz on the whole ring.
    mul = multiplication(terms)
    ring = range(len(mul))
    maps = {}
    for images in product(ring, repeat=terms - 1):
        values = [0, 0]
        for image in images:
            values += [v ^ image for v in values]
        if all(values[mul[a][b]] == mul[a][values[b]] ^ mul[b][values[a]] for a in ring for b in ring):
            key = (values[2],) if terms == 2 else (values[2], values[4])
            assert key not in maps
            maps[key] = values
    assert len(maps) == (4 if terms == 2 else 256)
    return maps


DUAL_MAPS = derivations(2)
PLANE_MAPS = derivations(4)
D = DUAL_MAPS[(1,)]
X, Y = PLANE_MAPS[1, 0], PLANE_MAPS[0, 1]


def polynomial(f, names):
    return "+".join(name for i, name in enumerate(names) if f & (1 << i)) or "0"


def dual_output():
    text = "B = F2[e]/(e^2),  d(a + be) = b de\nx     dx    [dx]   [x de]\n"
    for f in range(4):
        name = polynomial(f, ("1", "e"))
        derivative = "de" if D[f] else "0"
        exact = "0" if D[f] in D else "e de"
        form = "0" if f in D else "e de"
        text += f"{name:6}{derivative:6}{exact:7}{form}\n"
    return text


def plane_output():
    text = ("B = F2[x,y]/(x^2,y^2),   df = X(f) dx + Y(f) dy\n"
            "f          X(f)       Y(f)       [f dx ^ dy]\n")
    exact = {x ^ y for x in X for y in Y}
    for f in range(16):
        row = [polynomial(z, ("1", "x", "y", "xy")) for z in (f, X[f], Y[f])]
        text += "".join(f"{cell:11}" for cell in row) + ("0\n" if f in exact else "[xy dx ^ dy]\n")
    return text


def node_output():
    # Test the equation on actual dual-number lifts of every F2 point.
    # This uses multiplication in F2[e]/(e²), independently of the Jacobian.
    mul = multiplication(2)
    text = ("xy = 0 over F2,  d(xy) = y dx + x dy\n"
            "point   gradient   tangent vectors          dim\n")
    pairs = [(i & 1, i >> 1) for i in range(4)]
    for a, b in pairs:
        if mul[a][b]:
            continue
        lifts = [(u, v) for u, v in pairs if not mul[a + 2 * u][b + 2 * v]]
        dim = len(lifts).bit_length() - 1
        assert len(lifts) == 1 << dim
        vectors = " ".join(f"({u},{v})" for u, v in lifts)
        text += f"({a},{b})   ({b},{a})      {vectors:26}{dim}\n"
    return text


def projective_output():
    # In units of dt, the left chart contributes all exponents >= 0.
    # Since du = -t^(-2) dt the other chart contributes all exponents <= -2.
    terms = (("dt/t", -1), ("dt", 0), ("du", -2))
    text = "P^1 over F2,  u = 1/t\noverlap form      class in H^2\n"
    for bits in range(8):
        active = [(name, n) for i, (name, n) in enumerate(terms) if bits & (1 << i)]
        form = " + ".join(name for name, n in active) or "0"
        boundary = all(n >= 0 or n <= -2 for name, n in active)
        text += f"{form:18}" + ("0\n" if boundary else "[dt/t]\n")
    return text


PROJECTIVE_OUTPUT = projective_output()
NODE_OUTPUT = node_output()
OUTPUT = dual_output()
PLANE_OUTPUT = plane_output()


def check_coordinates(closed, exact, coordinates, size):
    # Compute each coset by addition of every exact form. Its elements
    # must coincide precisely with the fiber of the proposed coordinate.
    assert exact <= closed
    cosets = {frozenset(x ^ y for y in exact) for x in closed}
    assert len(cosets) == size
    for coset in cosets:
        coordinate = coordinates(next(iter(coset)))
        assert coset == {x for x in closed if coordinates(x) == coordinate}


def check_plane():
    ring = range(16)
    mul = multiplication(4)
    for (u, v), values in PLANE_MAPS.items():
        assert values == [mul[u][X[f]] ^ mul[v][Y[f]] for f in ring]
    # Pack u dx + v dy into two nibbles to make addition XOR.
    exact_one = {X[f] | (Y[f] << 4) for f in ring}
    curl = {u | (v << 4): Y[u] ^ X[v] for u, v in product(ring, repeat=2)}
    closed_one = {p for p, value in curl.items() if value == 0}
    assert {f for f in ring if X[f] == Y[f] == 0} == {0, 1}
    assert (len(exact_one), len(closed_one), len(set(curl.values()))) == (8, 32, 8)
    check_coordinates(closed_one, exact_one, lambda p: (bool(p & 2), bool((p >> 4) & 4)), 4)
    check_coordinates(set(ring), set(curl.values()), lambda f: bool(f & 8), 2)
    assert {f for f in range(4) if not D[f]} == {0, 1}
    check_coordinates(set(range(4)), set(D), lambda f: bool(f & 2), 2)


def modular_dual(n):
    # Over Z/n a linear derivation killing constants can only be
    # D(a+be) = b*m. Test each m against every product independently.
    ring = list(product(range(n), repeat=2))

    def add(x, y):
        return (x[0] + y[0]) % n, (x[1] + y[1]) % n

    def mul(x, y):
        return x[0] * y[0] % n, (x[0] * y[1] + x[1] * y[0]) % n

    maps = {}
    for m in ring:
        d = {z: mul((z[1], 0), m) for z in ring}
        if all(d[mul(a, b)] == add(mul(a, d[b]), mul(b, d[a])) for a in ring for b in ring):
            maps[m] = d
    assert set(maps) == {m for m in ring if 2 * m[0] % n == 0}
    # Ω¹ is the quotient by the multiples of 2e. Mod out further by
    # exact forms to get H¹, which vanishes for n=3 and has size 2 for n=4.
    relation = {mul((0, 2), r) for r in ring}
    exact = {add((b, 0), r) for b in range(n) for r in relation}
    assert len({frozenset(add(x, y) for y in exact) for x in ring}) == {3: 1, 4: 2}[n]
    assert len(maps) == len(ring) // len(relation)
    return maps


DUAL = """
import "@libmath/algebra/dual.jhp" { DualF2, dualRing }
import "@libmath/algebra/f2.jhp" { f2CommRing }
import "@libmath/algebra/module.jhp" { regularModule }
import "@libmath/differential/dualcohomology.jhp" { dualFormClass, dualHOne }
import "@libmath/differential/dualderivation.jhp" { DualRelation, deriveDual }

def act(m: DualF2, r: DualRelation[Bool, DualF2](f2CommRing, regularModule(dualRing), m),
    f: DualF2) -> DualF2 {
    fst(fst(deriveDual[Bool, DualF2](f2CommRing, regularModule(dualRing), m, r)))(f)
}
def residue(f: DualF2) -> Bool {
    fst(fst(dualHOne(f2CommRing, refl)))(dualFormClass(f2CommRing, refl, f))
}
"""

PLANE = """
import "@libmath/algebra/f2.jhp" { f2CommRing }
import "@libmath/algebra/ring.jhp" { plus, times }
import "@libmath/derham/first.jhp" { firstDForm }
import "@libmath/derham/plane.jhp" { Plane, planePartialX, planePartialY, planeRing, planeScalar, planeX, planeY }
import "@libmath/derham/planearea.jhp" { planeArea, planeCoefficient, planeTrace }
import "@libmath/derham/planebasis.jhp" { planeComponents, planeCovector }
import "@libmath/derham/planecoordinates.jhp" { planePeriods }
import "@libmath/foundations/product.jhp" { Prod }

def B : Type { Plane(Bool) }
def dx : B -> B { fst(fst(planePartialX(f2CommRing, refl))) }
def dy : B -> B { fst(fst(planePartialY(f2CommRing, refl))) }
def curl(u: B, v: B) -> B {
    let w = fst(fst(planeCovector(f2CommRing)))((u, v))
    planeCoefficient(f2CommRing, refl, firstDForm[Bool, B](f2CommRing, planeRing(f2CommRing),
        planeScalar(f2CommRing), w))
}
def periods(u: B, v: B) -> Prod(Bool, Bool) {
    let w = fst(fst(planeCovector(f2CommRing)))((u, v))
    planePeriods[Bool](fst(fst(planeComponents(f2CommRing, refl)))(w))
}
def top(f: B) -> Bool {
    fst(planeTrace(f2CommRing, refl))(planeArea(f2CommRing, f))
}
"""

MOD4 = """
import "@libmath/algebra/dual.jhp" { DualF2 }
import "@libmath/algebra/dualextension.jhp" { Dual, dualExtension }
import "@libmath/algebra/module.jhp" { regularModule }
import "@libmath/differential/dualderivation.jhp" { DualRelation, deriveDual }

def B : Type { Dual(DualF2) }
def Allowed(m: B) -> Type { DualRelation[DualF2, B](z4, regularModule(dualExtension(z4)), m) }
def act(m: B, r: Allowed(m), f: B) -> B {
    fst(fst(deriveDual[DualF2, B](z4, regularModule(dualExtension(z4)), m, r)))(f)
}
"""


def bit(x):
    return "true" if x else "false"


def pair(x):
    return f"({bit(x & 1)}, {bit(x & 2)})"


def plane(x):
    return f"({pair(x)}, {pair(x >> 2)})"


def dual_cases():
    for (m,), values in DUAL_MAPS.items():
        for f, value in enumerate(values):
            yield "DualF2", f"act({pair(m)}, refl, {pair(f)})", pair(value)
    for f in range(4):
        yield "Bool", f"residue({pair(f)})", bit(f not in D)


def plane_cases():
    for f in range(16):
        yield "B", f"dx({plane(f)})", plane(X[f])
        yield "B", f"dy({plane(f)})", plane(Y[f])
        yield "Bool", f"top({plane(f)})", bit(f & 8)
    for u, v in product(range(16), repeat=2):
        value = Y[u] ^ X[v]
        yield "B", f"curl({plane(u)}, {plane(v)})", plane(value)
        if not value:
            yield "Prod(Bool, Bool)", f"periods({plane(u)}, {plane(v)})", f"({bit(u & 2)}, {bit(v & 4)})"


def mod4_cases():
    def encode(x):
        return f"({pair(x[0])}, {pair(x[1])})"

    for m, values in modular_dual(4).items():
        for f, value in values.items():
            yield "B", f"act({encode(m)}, refl, {encode(f)})", encode(value)


BAD_PRODUCT = """
// Extracting the xy coefficient is additive but fails Leibniz at x*y.
def fake(z: B) -> B { ((snd(snd(z)), false), (false, false)) }
theorem bad : Path(Bool, fst(fst(fake(times(fst(planeRing(f2CommRing)), planeX(f2CommRing), planeY(f2CommRing))))),
    fst(fst(plus(fst(planeRing(f2CommRing)),
        times(fst(planeRing(f2CommRing)), planeX(f2CommRing), fake(planeY(f2CommRing))),
        times(fst(planeRing(f2CommRing)), planeY(f2CommRing), fake(planeX(f2CommRing))))))) { refl }
"""


def run(tmp, compiler, invoke):
    check_plane()
    assert len(modular_dual(3)) == 3
    source = tmp / "differential.jhp"
    fixture = relpath("tests/dualquotient.jhp", tmp)
    mod4 = f'import "{fixture}" {{ z4 }}\n' + MOD4
    checks = 0
    for definitions, cases in ((DUAL, dual_cases()), (PLANE, plane_cases()), (mod4, mod4_cases())):
        proofs = [f"theorem check{i} : Path({ty}, {expr}, {value}) {{ refl }}\n"
                  for i, (ty, expr, value) in enumerate(cases)]
        source.write_text(definitions + "".join(proofs))
        invoke(compiler, "check", "--offline", source)
        checks += len(proofs)

    # Reject a zero derivative on the generator, a collapsed H¹ class,
    # a bad product rule, and a forbidden value D(e)=1 over Z/4.
    wrong_bit = "refl endpoints differ (true != false)"
    wrong_relation = f"refl endpoints differ ({plane(8)} != {plane(0)})"
    bad = [(DUAL, f"theorem bad : Path(Bool, fst(act({pair(1)}, refl, {pair(2)})), false) {{ refl }}", wrong_bit),
           (DUAL, f"theorem bad : Path(Bool, residue({pair(2)}), false) {{ refl }}", wrong_bit),
           (PLANE, BAD_PRODUCT, wrong_bit),
           (mod4, f"theorem bad : Allowed({plane(1)}) {{ refl }}", wrong_relation)]
    for definitions, claim, error in bad:
        source.write_text(definitions + claim)
        invoke(compiler, "check", "--offline", source, status=1, error=error)
    print(f"Differentials, {checks} coordinate checks, de Rham dimensions and {len(bad)} rejections passed")
