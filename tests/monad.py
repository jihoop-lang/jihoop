"""Check the Writer example against direct execution of each button."""

from itertools import product
from pathlib import Path


def execute(keys, lamp):
    for key in keys:
        if key == "Flip":
            lamp = not lamp
        else:
            lamp = key == "On"
    return lamp


def run(tmp, compiler, invoke):
    source = tmp / "monad.jhp"
    example = Path("examples/monad.jhp").resolve()
    definitions = [f'include "{example}"', """
def chain : Hom(panel, zero, zero) -> Hom(panel, zero, zero) -> Hom(panel, zero, zero) {
    compose(panel, zero, zero, zero)
}"""]
    equations = []
    programs = list(product(("On", "Off", "Flip"), repeat=3))
    for i, keys in enumerate(programs):
        a, b, c = [f"press({key})" for key in keys]
        for side, term in (("l", f"chain(chain({a},{b}),{c})"), ("r", f"chain({a},chain({b},{c}))")):
            name = f"{side}{i}"
            definitions.append(f"def {name} : Hom(panel, zero, zero) {{ {term} }}")
            for odd in (False, True):
                value = f"{name}({str(odd).lower()})"
                for lamp in (False, True):
                    equations.append((f"fst({value})({str(lamp).lower()})", execute(keys, lamp)))
                equations.append((f"snd({value})", odd ^ (keys.count("Flip") % 2 == 1)))
    checks = [f"theorem eq{i} : Path(Bool, {term}, {str(value).lower()}) {{ refl }}"
              for i, (term, value) in enumerate(equations)]
    source.write_text("\n".join(definitions + checks))
    invoke(compiler, "check", source)

    # Dropping the inner log violates the left unit law. Dropping the
    # outer log violates the right one. Both projections are natural.
    prefix = '''import "@libmath/category.jhp" *
import "@libmath/algebra/f2.jhp" *
import "@libmath/foundations/sets.jhp" *
import "@libmath/data/nat.jhp" *
def C : Category(Nat) { writerCategory[Bool, Bool](f2Mul, boolSet) }
def T : Endofunctor(C) { writerFunctor[Bool, Bool](f2Mul, boolSet) }
'''
    for log in ("fst(p)", "fst(snd(p))"):
        source.write_text(prefix + """def bad : Monad(C) {
    let e = monadUnit(C, writerMonad[Bool, Bool](f2Mul, boolSet))
    let m: Transformation[Nat, Nat](C, C, composeFunctor[Nat, Nat, Nat](C, C, C, T, T), T) =
        (fn n => fn p => (LOG, snd(snd(p))), fn x => fn y => fn f => refl);
    (T, (e, (m, (fn n => refl, (fn n => refl, fn n => refl)))))
}""".replace("LOG", log))
        invoke(compiler, "check", source, status=1, error="refl endpoints differ")

    # Negation does not commute with every function on Bool.
    source.write_text('import "@libmath/category.jhp" *\nimport "@libmath/foundations/sets.jhp" *\n' + """
def C : Category(Bool) { setCategory[Bool](fn x => Bool, fn x => boolSet) }
def bad : Transformation[Bool, Bool](C, C, idFunctor(C), idFunctor(C)) {
    (fn x => fn b => !b, fn x => fn y => fn f => refl)
}""")
    invoke(compiler, "check", source, status=1, error="refl endpoints differ")

    ir = invoke(compiler, "emit-core", example, output=None).stdout
    assert b"call lit " in ir and b"call oddFlips " in ir
    assert all(name not in ir for name in (b"writerMonad", b"kleisli", b"panel", b"bind", b"Transformation"))
    print(f"Writer, {len(programs)} button sequences, {len(checks)} equations and 3 rejections passed")
