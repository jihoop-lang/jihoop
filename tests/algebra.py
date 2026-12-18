"""Compute with projected operations, including the composite loop parity map."""


BAD = [
    ("def bad: Semigroup(Bool) { (xor2, (boolSet, fn x => fn y => fn z => refl)) }", "refl endpoints differ"),
    ("def bad: Monoid(Bool) { makeMonoid(and2, boolSet, andAssoc, false, "
     "fn x => refl, fn x => refl) }", "refl endpoints differ"),
    ("def bad: Group(Bool) { makeGroup(f2Mul, fn x => x, fn x => refl, fn x => refl) }",
     "refl endpoints differ"),
    ("def bad: GroupHom(Bool,Bool,fst(f2Add),fst(f2Add)) { (fn x => true, fn x => fn y => refl) }",
     "refl endpoints differ"),
    ("def bad: GroupIso(Bool,Bool,fst(f2Add),fst(f2Add)) { "
     "makeGroupIso[Bool,Bool](fst(f2Add),fst(f2Add),idHom(fst(f2Add)),fn b=>!b,"
     "fn x=>refl,fn x=>refl) }", "refl endpoints differ"),
    ("def bad: GroupHom(Loops,Int,circlePi1,integerGroup) { (fn p=>Above(suc(zero)),windingConcat) }",
     "type mismatch"),
    ("def bad: CommRing(Bool) { makeCommRing(f2Add, fst(fst(f2Add)), xorComm, andDistrib) }",
     "type mismatch"),
    ("def bad: Field(Bool) { (f2CommRing, (trueNonzero, fn x => fn h => (false,refl))) }",
     "refl endpoints differ"),
    ("def bad: Bool { reciprocal(F2,false,trueNonzero) }", "type mismatch"),
    ("def bad: Bool { reciprocal(F2,true) }", "type mismatch"),
    ("def bad: Empty { trueNonzero(refl) }", "refl endpoints differ"),
    ("theorem bad: Path(Int,winding(sym(loop)),Above(suc(zero))) { refl }", "refl endpoints differ"),
    ("theorem bad: Path(Bool,fst(loopParity)(concat(loop,base,loop)),true) { refl }",
     "refl endpoints differ"),
    ("theorem bad: Path(Loops,loop,refl) { loopsSet }", "type mismatch"),
    ("theorem bad: Path(Path(Groups,integerObject,integerObject),changeSign,refl) {refl}",
     "refl endpoints differ"),
    ("theorem bad: Path(Int,transport(path i=>fst(changeSign(i)),Above(suc(zero))),Above(suc(zero))) "
     "{refl}", "refl endpoints differ"),
    ("theorem bad: Path(Groups, (Int,integerGroup), (Loops,circlePi1)) {circleGroupPath}",
     "type mismatch"),
    ("theorem bad: Path(Int,transport(path i=>fst(circleGroupPath(i)),loop),Below(zero)) {refl}",
     "refl endpoints differ"),
]


def integer(z):
    n = z if z >= 0 else -1 - z
    ctor = "Above" if z >= 0 else "Below"
    return ctor + "(" + "suc(" * n + "zero" + ")" * (n + 1)


def run(tmp, compiler, invoke):
    src = tmp / "algebra.jhp"
    prefix = ('import "@libmath/algebra.jhp" *\n'
              'import "@libmath/topology/loopparity.jhp" *\n'
              'import "@libmath/topology/circle.jhp" *\n'
              'import "@libmath/topology/pi1.jhp" *\n'
              'import "@libmath/topology/winding.jhp" *\n')
    src.write_text(prefix + 'import "@libmath/families.jhp" *\nimport "@libmath/hit.jhp" *\n')
    invoke(compiler, "check", src)
    for snippet, message in BAD:
        src.write_text(prefix + snippet + "\n")
        try:
            invoke(compiler, "check", src, status=1, error=message)
        except AssertionError as exc:
            raise AssertionError(snippet) from exc

    equations = []
    for z in range(-12, 13):
        value = integer(z)
        odd = str(bool(z % 2)).lower()
        equations.append(f"Int, inverse(integerGroup, {value}), {integer(-z)}")
        equations.append(f"Int, transport(path i=>fst(changeSign(i)), {value}), {integer(-z)}")
        equations.append(f"Int, transport(path i=>fst(circleGroupPath(i)), turns({value})), {value}")
        equations.append(f"Bool, fst(loopParity)(turns({value})), {odd}")
        for w in range(-8, 9):
            equations.append(f"Int, mul(integerGroup, {value}, {integer(w)}), {integer(z + w)}")
    for start in range(0, len(equations), 120):
        block = equations[start:start + 120]
        src.write_text(prefix + "".join(f"theorem t{i}: Path({eq}) {{ refl }}\n" for i, eq in enumerate(block)))
        invoke(compiler, "check", src)

    ir = invoke(compiler, "emit-core", "tests/algebra.jhp", output=None).stdout
    functions = {line.split()[1] for line in ir.splitlines() if line.startswith(b"fn ")}
    assert b"call oddRoute " in ir
    assert functions == {b"main", b"oddRoute", b"_start", b"__jihoop_exit"}
    assert all(name not in ir for name in (b"winding", b"loopParity", b"Group", b"F2", b"transport"))
    ir = invoke(compiler, "emit-core", "examples/orientation.jhp", output=None).stdout
    assert b"call before " in ir and b"call after " in ir
    assert all(name not in ir for name in (b"changeSign", b"groupUnivalence", b"circleGroupPath", b"count", b"transport"))
    print(f"Group univalence, circle, F2, {len(equations)} signed equations and {len(BAD)} rejections passed")
