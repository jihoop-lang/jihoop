"""Compare winding in both coordinates with a signed count of steps."""

from pathlib import Path
import random

from algebra import integer


def path(rng, steps):
    if steps == 0:
        return "refl(origin)", 0, 0
    if steps == 1:
        p, x, y = rng.choice((("lon", 1, 0), ("lat", 0, 1)))
    else:
        k = rng.randrange(1, steps)
        a, ax, ay = path(rng, k)
        b, bx, by = path(rng, steps - k)
        p, x, y = f"concat({a},origin,{b})", ax + bx, ay + by
    if rng.randrange(2):
        return f"sym({p})", -x, -y
    return p, x, y


def run(tmp, compiler, invoke):
    source = tmp / "torusgroup.jhp"
    prefix = f'include "{Path("lib/math/topology.jhp").resolve()}"\n'
    rng = random.Random(991028)
    checks = []
    for i in range(169):
        walk, x, y = path(rng, i % 13)
        actual = f"transport(path j => fst(torusGroupPath(j)),{walk})"
        by_product = f"pairedWinding(loopClass(Torus,origin,{walk}))"
        expect = f"({integer(x)},{integer(y)})"
        checks.append(f"theorem r{i}: Path(Lattice,{actual},{expect}) {{refl}}\n"
                      f"theorem s{i}: Path(Lattice,{by_product},{expect}) {{refl}}\n")
    for i in range(0, len(checks), 26):
        source.write_text(prefix + "".join(checks[i:i + 26]))
        invoke(compiler, "check", source)

    for claim in ("TorusLoops,lon,lat", "Lattice,torusWinding(lon),torusWinding(lat)",
                  "Lattice,torusWinding(sym(lat)),(intZero,Above(suc(zero)))",
                  "Lattice,torusWinding(concat(lon,origin,lat)),(intZero,intZero)",
                  "Pi1(Circle,base),loopClass(Circle,base,loop),loopClass(Circle,base,refl)",
                  "Lattice,pairedWinding(loopClass(Torus,origin,lat)),(Above(suc(zero)),intZero)"):
        source.write_text(prefix + f"theorem bad: Path({claim}) {{refl}}\n")
        invoke(compiler, "check", source, status=1, error="refl endpoints differ")

    ir = invoke(compiler, "emit-core", "examples/torus.jhp", output=None).stdout
    assert b"call longitude " in ir and b"call latitude " in ir
    assert all(name not in ir for name in (b"torusGroupPath", b"journey", b"splitTorus", b"transport"))
    print(f"Torus group, {len(checks)} signed walks by two routes and 6 rejections passed")
