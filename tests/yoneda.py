"""Enumerate natural endomorphisms of the presheaf represented by Bool."""

from itertools import product
from pathlib import Path


# An arrow is a pair of outputs, one for each input.
ARROWS = tuple(product((False, True), repeat=2))
IDENTITY = (False, True)


def compose(f, g):
    return tuple(g[x] for x in f)


def transformations():
    # Test all 4**4 component tables directly against the naturality
    # square. Do not construct the expected tables by Yoneda lifting.
    for values in product(ARROWS, repeat=len(ARROWS)):
        t = dict(zip(ARROWS, values))
        if all(t[compose(f, h)] == compose(f, t[h]) for f in ARROWS for h in ARROWS):
            yield t


BAD = (
    # Negation is not an identity.
    ("""def bad : Category(One) {
        makeCategory[One](Hom(C), fn x => neg, compose(C), homSet(C), catLaws(C))
    }""", "type mismatch"),
    # A constant arrow map fails to preserve the identity.
    ("""def bad : Functor[One, One](C, C) {
        (fn x => x, (fn x => fn y => fn f => neg,
            (fn x => refl, fn x => fn y => fn z => fn f => fn g => refl)))
    }""", "refl endpoints differ"),
    # The covariant action on Bool has the wrong composition order.
    ("""def bad : Presheaf(C) {
        (fn x => Bool, (fn x => boolSet, (fn x => fn y => fn f => f,
            (fn x => fn u => refl, fn x => fn y => fn z => fn f => fn g => fn u => refl))))
    }""", "refl endpoints differ"),
    # Negating after the constant false map produces true.
    ("theorem bad : Path(Bool, fst(yonedaMap(C,star,star,neg))(star,fn b => false,false), false) {refl}",
     "refl endpoints differ (true != false)"),
)


def run(tmp, compiler, invoke):
    lib = Path("lib").resolve()
    prefix = f'''include "{lib}/math/category/yoneda.jhp"
include "{lib}/math/foundations/contractible.jhp"
def C : Category(One) {{ setCategory[One](fn x => Bool, fn x => boolSet) }}
def Y : Presheaf(C) {{ representable(C, star) }}
def e : Equiv(NatTrans(C,Y,Y), Bool -> Bool) {{ yoneda(C, star, Y) }}
def neg(b: Bool) -> Bool {{ !b }}
'''
    source = tmp / "yoneda.jhp"
    tables = list(transformations())
    assert len(tables) == len(ARROWS) and {t[IDENTITY] for t in tables} == set(ARROWS)
    definitions = []
    equations = []
    for i, (lo, hi) in enumerate(ARROWS):
        definitions.append(f"def a{i}(b:Bool) -> Bool {{ if b {{ {str(hi).lower()} }} else {{ {str(lo).lower()} }} }}")
    for i, t in enumerate(tables):
        seed = ARROWS.index(t[IDENTITY])
        definitions.append(f"def t{i} : NatTrans(C,Y,Y) {{ fst(snd(snd(e)))(a{seed}) }}")
        for b in (0, 1):
            bit = str(bool(b)).lower()
            equations.append((f"fst(e)(t{i},{bit})", t[IDENTITY][b]))
            for j, h in enumerate(ARROWS):
                equations.append((f"fst(t{i})(star,a{j},{bit})", t[h][b]))
            for j, s in enumerate(tables):
                equations.append((f"fst(e)(composeNat(C,Y,Y,Y,t{i},t{j}),{bit})", s[t[IDENTITY]][b]))
    checks = [f"theorem r{i}: Path(Bool,{term},{str(value).lower()}) {{ refl }}"
              for i, (term, value) in enumerate(equations)]
    source.write_text(prefix + "\n".join(definitions + checks))
    invoke(compiler, "check", source)
    for snippet, error in BAD:
        source.write_text(prefix + snippet + "\n")
        invoke(compiler, "check", source, status=1, error=error)

    ir = invoke(compiler, "emit-core", "examples/yoneda.jhp", output=None).stdout
    assert b"call lit " in ir
    assert all(name not in ir for name in (b"yoneda", b"NatTrans", b"representable", b"lights", b"restrict"))
    print(f"Yoneda, {len(tables)} natural tables among 256, {len(checks)} equations and {len(BAD)} rejections passed")
