"""Test descent, signed division and the isomorphism on actual classes."""

from pathlib import Path

from algebra import integer


BAD = (
    ("theorem bad: Path(ModTwo,modTwo(intZero),modTwo(up(intZero))) {refl}",
     "refl endpoints differ"),
    ("theorem bad: Path(ModTwo,modTwo(intZero),modTwo(up(up(intZero)))) {refl}",
     "refl endpoints differ"),
    ("theorem bad: Path(Bool, readModTwo(modTwo(Below(zero))),false) {refl}",
     "refl endpoints differ"),
    ("theorem bad: IsDouble(Above(suc(zero))) {(intZero,refl)}", "refl endpoints differ"),
    ("theorem bad: Even(Below(zero)) {refl}", "refl endpoints differ"),
    ("theorem bad: Path(Int,halfInt(Below(zero)),intZero) {refl}", "refl endpoints differ"),
    ("theorem bad: Surjective(Int,Bool,oddInt) {fn b=>inc(FiberOf(Int,Bool,oddInt,b),"
     "(intZero,refl))}", "refl endpoints differ"),
    ("theorem bad: Path(Bool,readModTwo(mul(modTwoGroup,modTwo(Below(zero)),"
     "modTwo(up(intZero)))),true) {refl}", "refl endpoints differ"),
    ("theorem bad: Stable(Int,integerGroup,CosetRel(integerGroup,Even)) "
     "{cosetStable(integerGroup,Even,fst(evenNormal))}", "type mismatch"),
    ("theorem bad: Even(intZero) {sameModTwo(intZero,intZero,refl)}", "type mismatch"),
    ("theorem bad: Path(ModTwo,modTwo(intZero),modTwo(up(intZero))) "
     "{fromDouble(intZero,up(intZero),(intZero,refl))}", "refl endpoints differ"),
    ("theorem bad: Path(Groups,(Bool,fst(f2Add)),(ModTwo,modTwoGroup)) {modTwoPath}",
     "type mismatch"),
)


def run(tmp, compiler, invoke):
    src = tmp / "quotient.jhp"
    prefix = f'include "{Path("lib/math/algebra/modtwo.jhp").resolve()}"\n'
    for snippet, message in BAD:
        src.write_text(prefix + snippet + "\n")
        try:
            invoke(compiler, "check", src, status=1, error=message)
        except AssertionError as exc:
            raise AssertionError(snippet) from exc

    equations = []
    for x in range(-12, 13):
        a = integer(x)
        q = f"modTwo({a})"
        bit = str(bool(x % 2)).lower()
        equations.extend((
            f"Int,halfInt({a}),{integer(x // 2)}",
            f"Int,rebuild(halfInt({a}),oddInt({a})),{a}",
            f"Bool,transport(path i=>fst(modTwoPath(i)),{q}),{bit}",
            f"Bool,readModTwo(inverse(modTwoGroup,{q})),{bit}",
        ))
        for y in range(-6, 7):
            b = integer(y)
            result = str(bool((x + y) % 2)).lower()
            equations.append(f"Bool,readModTwo(mul(modTwoGroup,{q},modTwo({b}))),{result}")
            if (y - x) % 2 == 0:
                half = integer((y - x) // 2)
                eq = f"fromDouble({a},{b},({half},refl))"
                equations.append(f"Int,fst(sameModTwo({a},{b},{eq})),{half}")
    for start in range(0, len(equations), 48):
        block = equations[start:start + 48]
        src.write_text(prefix + "".join(f"theorem t{i}: Path({eq}) {{refl}}\n" for i, eq in enumerate(block)))
        invoke(compiler, "check", src)

    ir = invoke(compiler, "emit-core", "examples/modtwo.jhp", output=None).stdout
    assert b"call residue " in ir
    assert all(name not in ir for name in (b"modTwo", b"quotRec", b"transport", b"firstIso", b"squashQ"))
    print(f"Quotient groups, {len(equations)} signed equations and {len(BAD)} rejections passed")
