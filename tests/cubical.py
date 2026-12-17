"""Test the logical fragment with proof-only units and ordinary programs."""

from itertools import permutations, product
from pathlib import Path
import random


NEGATION = """
def neg(x: Bool) -> Bool { !x }
theorem involution(x: Bool) -> Path(Bool, neg(neg(x)), x) {
    if x { refl } else { refl }
}
def flip : Equiv(Bool, Bool) { equiv(neg, neg, involution, involution) }
"""

INVALID = [
    ("opaque claim : Path(Bool, false, true)", "expected {"),
    ("opaque unused : Path(Bool, false, true) { refl }", "refl endpoints differ"),
    ("hit D { build(f:Neg):D } opaque Neg:Type {D -> Bool}", "cyclic or forward"),
    ("opaque bad : Bool { bad }", "recursive cubical declaration"),
    ("opaque first : Bool { second } def second : Bool { first }", "recursive cubical declaration"),
    ("opaque bad : Type { Type }", "cubical type mismatch"),
    ("opaque hidden : Bool { true } theorem bad: Path(Bool,hidden,true) {refl}", "hidden != true"),
    ("opaque x : Bool { true } opaque y : Bool { true } theorem bad: Path(Bool,x,y) {refl}", "x != y"),
    ("opaque f(x:Bool)->Bool {x} theorem bad: Path(Bool,f(false),f(true)) {refl}", "refl endpoints differ"),
    ("opaque p:Path(Bool,true,true) {refl} theorem bad:Path(Path(Bool,true,true),p,refl){refl}",
     "refl endpoints differ"),
    ("opaque hidden:Type {Bool} def bad:hidden {true}", "type mismatch"),
    ("opaque val:Bool {true} fn main() { val() }", "opaque is only available"),
    ("opaque val:Bool {true} def test:Bool {val} fn main() { test() }", "does not reduce to finite data"),
    ("theorem bad : Path(Bool, false, true) { refl }", "refl endpoints differ"),
    ("theorem bad : Path(Bool, false, true) { path i => false }", "boundary mismatch at i1"),
    ("theorem bad : Path(Bool, false, true) { path i => true }", "boundary mismatch at i0"),
    ("theorem bad : Path(Bool, false, true) { path i => i }", "dimension is not"),
    ("theorem bad : Path(Bool, false, true) { path i => if i { true } else { false } }",
     "dimension is not"),
    ("theorem bad : Path(Bool, false, true) { unknown }", "unknown cubical name"),
    ("theorem bad : Path(Bool, false, true) { bad }", "recursive cubical declaration"),
    ("def first : Bool { second } def second : Bool { first }", "recursive cubical declaration"),
    ("def loop(x: Bool) -> Bool { loop(x) }", "recursive cubical declaration"),
    ("def bad : Type { Type }", "cubical type mismatch"),
    ("def bad : Type1 { Type1 }", "cubical type mismatch"),
    ("def bad : Type { (T: Type) -> T }", "cubical type mismatch"),
    ("def bad : Type { Path(Type, Bool, Bool) }", "cubical type mismatch"),
    ("def bad : true { true }", "expected a type in a universe"),
    ("def bad(A: Type) -> A { A }", "cubical type mismatch"),
    ("def bad(A: Type) -> A { zeroed(A) }", "runtime name"),
    ("def bad(A: Type) -> Bool { size_of(A) }", "runtime name"),
    ("def bad(A: Type) -> Bool { align_of(A) }", "runtime name"),
    ("def bad : Bool { syscall(false) }", "runtime name"),
    ("const FLAG = true\ndef bad : Bool { FLAG }", "runtime name"),
    ("fn spin() -> bool { spin() }\ndef bad : Bool { spin() }", "runtime name"),
    ("type Box = Mk(bool)\ndef bad(x: Box) -> Bool { true }", "runtime name"),
    ("def bad : Bool { fst(true) }", "projection requires a Sigma"),
    ("def bad : Sigma(x: Bool, Path(Bool, x, true)) { (false, refl) }", "refl endpoints differ"),
    ("def bad : Bool { match true { false => true } }", "non-exhaustive cubical match"),
    ("def bad : Bool { match true { false => true, false => false } }", "duplicate pattern"),
    ("def bad : Bool { if true { true } else { Type } }", "cubical type mismatch"),
    ("def bad : Bool { transport(true, false) }", "expected a path of types"),
    ("def bad : Bool { transport(refl(Bool), Type) }", "cubical type mismatch"),
    ("def bad : Bool { transport(refl(Bool), true, false) }", "wrong number of arguments"),
    ("def bad : Bool { refl(true)(false) }", "expected a dimension"),
    ("def bad : Bool { refl(true)(i) }", "expected a dimension"),
    ("def bad : PathP(refl(true), false, false) { refl }", "expected a path of types"),
    ("def bad : Bool { true() }", "missing cubical argument"),
    ("def bad[A: Type](x: A) -> A { x } def liar : Type { bad(Bool) }", "cannot infer"),
    ("def bad[A: Type](x: A) -> A { x } def liar : Type { bad[Type](Bool) }", "type mismatch"),
    ("def bad(x: Bool, x: Bool) -> Bool { x }", "duplicate cubical parameter"),
    ("def Type[A: Type](x: A) -> A { x }", "reserved cubical name"),
    ("def bad : Bool { ua(true) }", "cannot infer"),
    ("def bad : Path(Type, Bool, Bool) { path i => Glue(i, Bool, Bool, true) }", "type mismatch"),
    ("type One = Point\ndef inject(x: One) -> Bool { true }\ndef retract(x: Bool) -> One { Point }\n"
     "def bad : Equiv(One, Bool) { equiv(inject, retract, fn x => match x { Point => refl }, "
     "fn y => if y { refl } else { refl }) }", "refl endpoints differ (true != false)"),
    ("def bad : Equiv(Bool, Bool) { (neg, ((neg, involution), (neg, fn x => refl))) }",
     "refl endpoints differ"),
    ("def bad : Path(Type, Bool, Bool) { path i => Glue(i, Bool, Bool, (neg, neg)) }",
     "cubical type mismatch"),
    ("def bad : Equiv(Bool, Bool) { equiv(neg, neg, involution, fn b => refl(false)) }",
     "cubical type mismatch"),
    ("def bad : Path(Type, Bool, Type) { path i => Bool }", "type mismatch"),
    ("def bad : Path(Type, Bool, Bool) { path i => Glue(i, Bool, Type, true) }",
     "same universe"),
    ("def bad : Bool { transp(ua(flip), i1, true) }", "family must be constant"),
    ("def bad : Bool { glue(i0, Bool, Bool, flip, true, true) }", "glue boundary mismatch"),
    ("def bad : PathP(ua(flip), true, true) { path i => glue(i, Bool, Bool, flip, true, true) }",
     "glue boundary mismatch"),
    ("def bad : Bool { unglue(i0, Bool, Bool, flip, Bool) }", "cubical type mismatch"),
    ("def bad : Bool { transport(ua(flip), false)(i0) }", "expected a function or a path"),
    ("theorem bad : Path(Bool, transport(ua(flip), true), true) { refl }",
     "refl endpoints differ"),
    ("theorem bad : Path(Path(Type, Bool, Bool), ua(flip), refl(Bool)) { refl }",
     "refl endpoints differ"),
    ("theorem bad : PathP(ua(flip), true, true) { refl }", "constant path family"),
    ("theorem bad : PathP(ua(flip), true, true) { path i => true }", "type mismatch"),
    ("theorem bad : Path(Bool, transport(concatTypes(ua(flip), Bool, ua(flip)), true), false) { refl }",
     "refl endpoints differ (true != false)"),
    ("theorem bad : Path(Bool, false, true) { path i => hcomp(Bool, false, j => { i = i1 => true }) }",
     "side disagrees with base"),
    ("def bad : Bool { hcomp(Bool, true, j => { j = i0 => true }) }", "outer dimension"),
    ("theorem bad(A: Type, x: A, y: A, p: Path(A, x, y)) -> Path(A, x, y) {"
     "path i => hcomp(A, x, j => { i = i1 => x, i = i1 => p(j) }) }", "disagree on overlap"),
    ("theorem bad(A: Type, x: A, y: A, p: Path(A, x, y)) -> Path(Path(A, x, x),"
     "path i => p(i & ~i), refl(x)) { refl }", "refl endpoints differ"),
    ("theorem bad(A: Type, x: A, y: A, p: Path(A, x, y)) -> Path(Path(A, y, y),"
     "path i => p(i | ~i), refl(y)) { refl }", "refl endpoints differ"),
    ("theorem bad(A:Type,x:A,p:Path(Path(A,x,x),refl(x),refl(x))) "
     "-> Path(Path(Path(A,x,x),refl(x),refl(x)),path i=> path j=>p(j,i),p) {refl}", "refl endpoints differ"),
    ("theorem bad(A:Type,x:A,f:Path(A,x,x)->Bool) "
     "-> Path(Path(A,x,x)->Bool,fn p=>f(path i=>p(~i)),f) {refl}", "refl endpoints differ"),
    ("theorem bad(A:Type,x:A,p:Sigma(a:Path(A,x,x),Path(A,x,x))) "
     "-> Path(Sigma(a:Path(A,x,x),Path(A,x,x)),(path i=>fst(p)(~i),snd(p)),p){refl}", "refl endpoints differ"),
    ("theorem bad : Path(Bool, true, false) { refl }\nfn main() {}", "refl endpoints differ"),
    ("fn main() { involution(true) }", "theorem is only available"),
    ("fn main() { ua(flip) }", "runtime def requires"),
    ("fn main() { zeroed(Path) }", "unknown type"),
]


def permutation_program():
    # Exercise both orientations on every permutation of a three-point type.
    values = ("One", "Two", "Three")
    code = ["""type Digit = One | Two | Three
def upper(p: Path(Type, Digit, Digit)) -> Path(Type, Digit, Digit) {
    path i => hcomp(Type, Digit, j => { i = i1 => p(j) })
}
def lower(p: Path(Type, Digit, Digit)) -> Path(Type, Digit, Digit) {
    path i => comp(j => Type, Digit, { i = i0 => p(j) })
}
def cross(l: Path(Type, Digit, Digit), b: Path(Type, Digit, Digit), r: Path(Type, Digit, Digit))
    -> Path(Type, Digit, Digit) {
    path i => hcomp(Type, b(i), j => { i = i0 => l(j), i = i1 => r(j) })
}"""]
    tables = list(permutations(values))
    for i, perm in enumerate(tables):
        inv = [values[perm.index(k)] for k in values]
        for name, table in [(f"f{i}", perm), (f"g{i}", inv)]:
            arms = ", ".join(f"{x} => {y}" for x, y in zip(values, table))
            code.append(f"def {name}(x: Digit) -> Digit {{ match x {{ {arms} }} }}")
        proof = "fn x => match x { Three => refl, Two => refl, One => refl }"
        code.append(f"def e{i} : Equiv(Digit, Digit) {{ equiv(f{i}, g{i}, {proof}, {proof}) }}")
        for x, y in zip(values, perm):
            code.extend([
                f"theorem fw{i}{x} : Path(Digit, transport(ua(e{i}), {x}), {y}) {{ refl }}",
                f"theorem bw{i}{x} : Path(Digit, backwards(ua(e{i}), {y}), {x}) {{ refl }}",
                f"theorem up{i}{x} : Path(Digit, transport(upper(ua(e{i})), {x}), {y}) {{ refl }}",
                f"theorem dn{i}{x} : Path(Digit, transport(lower(ua(e{i})), {y}), {x}) {{ refl }}",
            ])
    # All 216 choices for the two sides and base, including noncommuting
    # permutations. Starting at left(x) must end at right(base(x)).
    for left, base, right in product(range(len(tables)), repeat=3):
        name = f"box{left}{base}{right}"
        code.append(f"def {name}: Path(Type,Digit,Digit) {{ cross(ua(e{left}),ua(e{base}),ua(e{right})) }}")
        for x, mid in zip(tables[left], tables[base]):
            y = tables[right][values.index(mid)]
            code.extend([
                f"theorem {name}Up{x}: Path(Digit, transport({name}, {x}), {y}) {{ refl }}",
                f"theorem {name}Dn{x}: Path(Digit, backwards({name}, {y}), {x}) {{ refl }}",
            ])
    return "\n".join(code)


def dimensions(src, compiler, invoke):
    # Truth tables in the free distributive lattice on i,j,k,~i,~j,~k.
    # Each of the 64 bits represents an independent literal assignment.
    rng = random.Random(1689)
    table = {x: sum(((n >> i) & 1) << n for n in range(64)) for i, x in enumerate("ijkIJK")}

    def formula(depth):
        if depth == 0 or rng.random() < 0.2:
            x = rng.choice("ijk")
            return x, table[x], table[x.upper()]
        a, u, v = formula(depth - 1)
        if rng.random() < 0.25:
            return f"~({a})", v, u
        b, x, y = formula(depth - 1)
        if rng.random() < 0.5:
            return f"({a} & {b})", u & x, v | y
        return f"({a} | {b})", u | x, v & y

    by_value = {}
    for _ in range(5000):
        text, bits, _ = formula(5)
        by_value.setdefault(bits, []).append(text)
    header = """theorem dm(A: Type, x: A, y: A, p: Path(A, x, y))
    -> Path(Path(Path(A,x,x), refl(x), refl(x)), refl(refl(x)), refl(refl(x))) {
    path i => path j => path k => {
"""

    def compare(pairs, **expected):
        checks = [f"let _: Path(A, p({a}), p({b})) = refl" for a, b in pairs]
        src.write_text(header + "\n".join(checks) + "\nx\n}\n}\n")
        invoke(compiler, "check", src, **expected)

    equal = [rng.sample(group, 2) for group in by_value.values() if len(group) > 1]
    for i in range(0, len(equal), 30):
        compare(equal[i:i + 30])
    keys = list(by_value)
    for _ in range(48):
        a, b = rng.sample(keys, 2)
        compare([(by_value[a][0], by_value[b][0])], status=1, error="refl endpoints differ")


def scopes(src, compiler, invoke):
    # Force simultaneous free variables in three distinct 64-bit blocks.
    # The lambda shadows x0, but the let binding still refers to the outer x0.
    count = 128
    parameters = ", ".join(f"x{i}: Bool" for i in range(count))
    used = (0, 1, 62, 63, 64, 65, 126, 127)
    body = "false"
    for i in reversed(used):
        body = f"if x{i} {{ true }} else {{ {body} }}"
    program = [f"def anyOf({parameters}) -> Bool -> Bool {{",
               f"    let selected = {body}",
               "    fn x0 => if x0 { selected } else { false }", "}"]
    for index in (*used, 2, 66, -1):
        values = ", ".join("true" if i == index else "false" for i in range(count))
        expected = "true" if index in used else "false"
        for arg, result in [("true", expected), ("false", "false")]:
            program.append(f"theorem t{index + 1}{arg}: Path(Bool, anyOf({values})({arg}), {result}) {{ refl }}")
    src.write_text("\n".join(program))
    invoke(compiler, "check", src)
    program.append(f"theorem wrong: Path(Bool, anyOf({values})(true), true) {{ refl }}")
    src.write_text("\n".join(program))
    invoke(compiler, "check", src, status=1, error="refl endpoints differ")


def shared_terms(src, compiler, invoke):
    # Both graphs unfold to the same depth-22 tree. Different widths
    # force a shared node to be compared with several distinct partners.
    lines = ["hit Tree { leaf(b: Bool): Tree, fork(l: Tree, r: Tree): Tree }"]
    for prefix, width in (("a", 2), ("b", 3)):
        for i in range(width):
            lines.append(f"def {prefix}0_{i}: Tree {{ leaf(true) }}")
        for depth in range(1, 23):
            prev = f"{prefix}{depth - 1}_"
            for i in range(width):
                left = prev + str(2 * i % width)
                right = prev + str((2 * i + 1) % width)
                lines.append(f"def {prefix}{depth}_{i}: Tree {{ fork({left}, {right}) }}")
    program = "\n".join(lines) + """
theorem sameTrees: Path(Tree, a22_0, b22_0) { refl }
theorem renamed: Path(Bool -> Bool -> Bool, fn x => fn y => x, fn a => fn b => a) { refl }
theorem axes(A: Type, x: A, p: Path(A, x, x)) -> Path(PathP(path r => Path(A, x, p(r)), refl(x), p),
    path i => path j => p(i & j), path s => path t => p(t & s)) { refl }
"""
    src.write_text(program)
    invoke(compiler, "check", src)
    for equation in ("Tree, a22_0, fork(leaf(false), b21_1)",
                     "Bool -> Bool -> Bool, fn x => fn y => x, fn a => fn a => a"):
        src.write_text(program + f"theorem wrong: Path({equation}) {{ refl }}\n")
        invoke(compiler, "check", src, status=1, error="refl endpoints differ")


def run(tmp, compiler, invoke):
    for path in ("lib/math/foundations/cubical.jhp", "lib/math/foundations/univalence.jhp"):
        invoke(compiler, "check", path)
        invoke(compiler, "build", path, "-o", tmp / "unused", status=1, error="missing main")
    src = tmp / "logic.jhp"
    src.write_text("const def = 42\nconst theorem = def\nconst opaque = theorem\nfn main() -> i64 { opaque }")
    invoke(compiler, "run", src, status=42)
    prefix = 'include "' + str(Path("lib/math/foundations/cubical.jhp").resolve()) + '"\n'
    src.write_text(prefix + permutation_program())
    invoke(compiler, "check", src)
    for snippet, message in INVALID:
        src.write_text(prefix + NEGATION + snippet + "\n")
        try:
            invoke(compiler, "check", src, status=1, error=message)
        except AssertionError as exc:
            raise AssertionError(snippet) from exc
    dimensions(src, compiler, invoke)
    scopes(src, compiler, invoke)
    shared_terms(src, compiler, invoke)
    # Pure code normalizes before lowering. An unused proof leaves no trace
    # in either the instruction stream or the executable.
    ir = invoke(compiler, "emit-core", "examples/univalence.jhp", output=None).stdout
    assert b"call toSwitch " in ir and b"call toBool " in ir
    for name in (b"ua", b"encode", b"decode", b"transport", b"equiv"):
        assert name not in ir
    program = "fn main() -> i64 { 42 }"
    paths = [tmp / "plain", tmp / "with-proof"]
    sealed = "opaque p(x:Bool)->Path(Bool,neg(neg(x)),x) { involution(x) }\n"
    for text, binary in zip((program, prefix + NEGATION + sealed + program), paths):
        src.write_text(text)
        invoke(compiler, "build", src, "-o", binary)
    assert paths[0].read_bytes() == paths[1].read_bytes()
    print(f"Cubical univalence, 6 permutations, 216 universe boxes, runtime erasure and {len(INVALID)} rejections passed")
