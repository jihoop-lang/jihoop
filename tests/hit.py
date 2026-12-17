"""Black-box tests of higher constructors, elimination and transport."""

from itertools import combinations, product
from pathlib import Path
import random


CIRCLE = "hit Ring { pt: Ring, spin: Path(Ring, pt, pt) }\n"
TRUNC = """hit Mere(A: Type) {
    wrap(x: A): Mere(A)
    squish(x: Mere(A), y: Mere(A)): Path(Mere(A), x, y)
}
"""
INVALID = [
    # Fixed composition specializes directly to a homogeneous box.
    # General composition over the same family can retain a transport.
    ("def fixed(A: Type, x: A) -> A { hcomp(A,x,i=>{}) } "
     "theorem bad(A: Type, x: Mere(A)) -> Path(Mere(A),fixed(Mere(A),x),comp(i=>Mere(A),x,{})) {refl}",
     "refl endpoints differ"),
    ("theorem bad(x:Ring) -> Path(Ring,hcomp(Ring,x,i=>{}),x) {refl}", "refl endpoints differ"),
    # After specializing the family, one of these eliminators computes
    # by hcomp on a box and the other by comp. Their neutral forms must
    # therefore stay distinct before the scrutinee is substituted.
    ("def rec(A:Type,x:A,t:Ring)->A { match t {pt=>x,spin(i)=>x} } "
     "def ind(P:Ring->Type,x:P(pt),l:PathP(path i=>P(spin(i)),x,x),t:Ring)->P(t) "
     "{ match t {pt=>x,spin(i)=>l(i)} } "
     "theorem bad(A:Type,x:A,t:Ring)->Path(A,rec(A,x,t),ind(fn _=>A,x,refl,t)) {refl}",
     "refl endpoints differ"),
    ("hit Wrong { c: Bool }", "constructor must end"),
    ("hit Wrong { c: Path(Bool, true, true) }", "constructor must end"),
    ("hit Wrong { c: Wrong -> Wrong }", "constructor must end"),
    ("hit Wrong { c: Wrong, d: Path(Wrong, true, c) }", "type mismatch"),
    ("hit Wrong { c: Wrong, d: Path(Wrong, c, c), e: Path(Wrong, d, c) }", "type mismatch"),
    ("hit Wrong { c: Wrong, d: Path(Wrong, c, later), later: Wrong }", "forward higher"),
    ("hit Wrong { c: Wrong, d: Path(Wrong, c, d(i0)) }", "forward higher"),
    ("hit Wrong { c: Wrong, c: Wrong }", "duplicate declaration"),
    ("hit Wrong { Type: Wrong }", "reserved cubical name"),
    ("hit Wrong(A: Type) { c(A: Bool): Wrong(A) }", "duplicate cubical parameter"),
    ("hit Wrong(A: Type) { c: Wrong(Bool) }", "constructor must end"),
    ("hit Wrong { c(X: Type): Wrong }", "fields must be small"),
    ("hit Wrong { c(f: Wrong -> Bool): Wrong }", "only direct recursive fields"),
    ("hit Wrong { c(f: Bool -> Wrong): Wrong }", "only direct recursive fields"),
    ("hit Wrong { c(v: Sigma(x: Bool, Wrong)): Wrong }", "only direct recursive fields"),
    # A path between earlier recursive fields is supported. Arbitrary
    # endpoints, dependencies on the path, and negative uses still fail.
    ("hit Wrong { b:Wrong, c(x:Wrong,p:Path(Wrong,x,b)):Wrong }", "recursive path endpoints"),
    ("hit Wrong { c(x:Wrong,y:Wrong,b:Bool,p:Path(Wrong,if b{x}else{y},x)):Wrong }",
     "recursive path endpoints"),
    ("hit Wrong { c(x:Wrong,p:Path(Wrong,x,x)->Bool):Wrong }", "only direct recursive fields"),
    ("hit Wrong : Bool -> Type { c(b:Bool,x:Wrong(b),p:Path(Wrong(b),x,x)):Wrong(b) }",
     "a recursive path field requires a single unindexed family"),
    ("mutual { hit Left { l(x:Right,p:Path(Right,x,x)):Left } hit Right { r:Right } }",
     "a recursive path field requires a single unindexed family"),
    ("hit Wrong(A:Type) { b:Wrong(A), c(p:Path(Wrong(Bool),b(Bool),b(Bool))):Wrong(A) }",
     "recursive path fields must use the declared parameters"),
    ("hit Wrong { c(x:Wrong,p:Path(Wrong,x,x),q:Path(Path(Wrong,x,x),p,p)):Wrong }",
     "only direct recursive fields"),
    ("hit Wrong(A:Type) { c(x:Wrong(A),p:Path(Wrong(Bool),x,x)):Wrong(A) }", "type mismatch"),
    ("hit Wrong { c(x:Wrong,p:Path(Wrong,x,x)):Wrong, d(x:Wrong,p:Path(Wrong,x,x),b:Bool):"
     "Path(Wrong,c(x,if b {p} else {refl}),x) }", "a cell boundary"),
    ("hit Store(A:Type) { put(x:A):Store(A), keep(t:Store(A),p:Path(Store(A),t,t)):Store(A) } "
     "hit Wrong { c(xs:Store(Wrong)):Wrong }", "a nested container cannot have recursive path"),
    ("hit T { t:T, pin(x:T,y:T,p:Path(T,x,y)):Path(T,x,y) } "
     "def bad(x:T)->T {match x {t=>t,pin(_,_,_,i) with(a,b,q)=>q(~i)}}", "boundary mismatch at i0"),
    ("hit T { t:T, pin(x:T,y:T,p:Path(T,x,y)):Path(T,x,y) } "
     "def bad(x:T)->T {match x {t=>t,pin(_,_,_,i) with(a,b)=>a}}", "missing induction hypothesis"),
    ("hit T { t:T, pin(x:T,y:T,p:Path(T,x,y)):Path(T,x,y) } "
     "def bad(x:T)->T {match x {t=>t,pin(_,_,_,i) with(a,b,q)=>q}}", "type mismatch"),
    ("hit T { t:T, sq(x:T,y:T,p:Path(T,x,y),q:Path(T,x,y)):Path(Path(T,x,y),p,q) } "
     "def bad(x:T)->T {match x {t=>t,sq(_,_,_,_,i,j) with(a,b,h,k)=>sq(a,b,k,h,i,j)}}",
     "boundary mismatch at i0"),
    ("hit Wrong(A: Type) { c(x: Wrong(Bool)): Wrong(A) }", "only direct recursive fields"),
    ("def Bad(A: Type) -> Type { A -> Bool }\nhit Wrong { c(f: Bad(Wrong)): Wrong }",
     "only direct recursive fields"),
    ("hit Wrong { c(x: Other): Wrong }\nhit Other { d(x: Wrong): Other }", "cyclic"),
    ("hit Wrong { c(x: Alias): Wrong }\ndef Alias: Type { Wrong }", "cyclic"),
    ("hit Wrong(A: Wrong) {}", "cyclic"),
    ("hit Wrong { c: Wrong, d(x: Wrong): Path(Wrong, match x { c => c }, c) }", "under construction"),
    ("hit Wrong { c: Wrong, d(b: Bool): Path(Wrong, if b { c } else { c }, c) }", "a cell boundary"),
    ("hit Wrong { c: Wrong, d: Path(Wrong, zeroed(Wrong), c) }", "runtime name"),
    ("def bad(x: Ring) -> Bool { match x { pt => true } }", "missing spin"),
    ("def bad(x: Ring) -> Bool { match x { spin(i) => true } }", "missing pt"),
    ("def bad(x: Ring) -> Bool { match x { pt => true, spin => true } }", "missing dimension"),
    ("def bad(x: Ring) -> Bool { match x { pt => true, spin(i,j) => true } }", "too many constructor"),
    ("def bad(x: Ring) -> Bool { match x { pt(i) => true, spin(_) => true } }", "too many constructor"),
    ("def bad(x: Ring) -> Bool { match x { pt => true, spin(i) => i } }", "dimension is not"),
    ("def bad(x: Ring) -> Bool { match x { pt => true, spin(i) => false } }", "boundary mismatch at i0"),
    ("def bad(x: Ring) -> Ring { match x { pt => pt, spin(i) => spin(i), pt => pt } }", "duplicate pattern"),
    ("def bad(x: Ring) -> Ring { match x { pt => pt, wrap(a) => a } }", "unexpected constructor"),
    ("def bad(x: Ring) -> Bool { match x { _ => true } }", "unexpected constructor"),
    ("def bad(x: Ring) -> Bool { if x { true } else { true } }", "if requires Bool"),
    ("def bad(x: Ring) -> Ring { match x { pt => pt, spin(i) => bad(spin(i)) } }", "recursive cubical"),
    ("def bad(x: Ring) -> Bool { match x { pt with (u) => true, spin(_) => true } }",
     "unexpected induction hypothesis"),
    ("def bad(x: Bool) -> Bool { match x { true(i) => true, false => false } }", "finite constructors"),
    ("theorem bad: Path(Path(Ring, pt, pt), spin, refl(pt)) { refl }", "refl endpoints differ"),
    ("theorem bad: Path(Path(Ring, pt, pt), spin, path i => spin(~i)) { refl }", "refl endpoints differ"),
    ("theorem bad: Path(Path(Ring, pt, pt), path i => spin(i & ~i), refl(pt)) { refl }",
     "refl endpoints differ"),
    ("theorem bad: Path(Path(Ring, pt, pt), path i => spin(i | ~i), refl(pt)) { refl }",
     "refl endpoints differ"),
    ("theorem bad: Path(Ring, pt, pt) { spin(true) }", "expected a dimension"),
    ("hit Seg { l: Seg, r: Seg, edge: Path(Seg,l,r) }\n"
     "def bad(x: Seg) -> Seg { match x { l => l, r => r, edge(i) => l } }", "boundary mismatch at i1"),
    ("hit Seg { l: Seg, r: Seg, edge: Path(Seg,l,r) }\n"
     "def bad(x: Seg) -> Bool { match x { l => false, r => true, edge(i) => false } }", "mismatch at i1"),
    ("def bad(t: Mere(Bool)) -> Bool { match t { wrap => true, squish(a,b,i) => true } }", "missing constructor field"),
    ("def bad(t: Mere(Bool)) -> Bool { match t { wrap(x) => x, squish(a,b,i) with (u,v) => u } }",
     "boundary mismatch at i1"),
    ("def bad(t: Mere(Bool)) -> Bool { match t { wrap(x) => x, squish(a,b,i) with (u) => u } }",
     "missing induction hypothesis"),
    ("def bad(t: Mere(Bool)) -> Bool { match t { wrap(x) => x, squish(a,b,i) with (u,v,w) => u } }",
     "unexpected induction hypothesis"),
    ("def bad(t: Mere(Bool)) -> Bool { match t { wrap(x) => x, squish(a,b,a) with (u,v) => u } }",
     "duplicate pattern variable"),
    ("def bad(t: Mere(Bool)) -> Bool { match t { wrap(x) => x, squish(a,b,i) with (a,v) => a } }",
     "duplicate pattern variable"),
    ("def bad(t: Mere(Bool)) -> Bool { match t { wrap(x) => x, squish(a,b,i) => true } }", "boundary mismatch"),
    ("def bad(t: Mere(Bool)) -> Mere(Ring) { t }", "type mismatch"),
    ("def bad: Mere(Bool) { wrap(Bool, pt) }", "type mismatch"),
    ("def bad(t: Ring, p: Path(Ring,t,pt)) -> Path(Ring,t,pt) { match t { pt => refl, spin(i) => p } }",
     "abstract dependent arguments"),
    ("hit Box { mk(x: Bool): Box }\n"
     "def bad(v: Box) -> Bool { let a = match v { mk(x) => refl(x) }; true }",
     "match result depends on a pattern variable"),
    ("hit Void {}\ndef bad(v: Void) -> Bool { let f = match v {}; true }", "empty elimination requires"),
    ("fn main() { pt }", "only available in cubical terms"),
    ("fn main() { let t: Ring = true }", "unknown type"),
    ("def bounce(x: Ring) -> Ring { x }\nfn main() { bounce(true) }", "runtime def requires"),
]


def cube(dimensions, wrong_axis=None):
    # A separate constructor for each subset of axes. The two faces in
    # direction i are the same cell on the remaining axes. Each coordinate
    # projection must respect all open faces, including those of the top cell.
    axes = tuple(range(dimensions))
    subsets = [s for n in range(dimensions + 1) for s in combinations(axes, n)]

    def name(s):
        return "cell" + "".join(map(str, s))

    def args(s):
        return "(" + ", ".join(f"d{i}" for i in s) + ")" if s else ""

    def shape(prefix, rest):
        if not rest:
            return "Cube"
        edge = name(prefix + rest[1:]) + args(prefix)
        if len(rest) == 1:
            return f"Path(Cube, {edge}, {edge})"
        inner = shape(prefix + rest[:1], rest[1:])
        return f"PathP(path d{rest[0]} => {inner}, {edge}, {edge})"

    src = ["hit Cube {"]
    src.extend(f"  {name(s)}: {shape((), s)}" for s in subsets)
    src.append("}")
    for axis in axes:
        if wrong_axis is not None and axis != wrong_axis:
            continue
        src.append(f"def project{axis}(v: Cube) -> Ring {{ match v {{")
        for s in reversed(subsets):
            sign = "~" if axis == wrong_axis and s == axes else ""
            body = f"spin({sign}d{axis})" if axis in s else "pt"
            src.append(f"  {name(s)}{args(s)} => {body}")
        src.append("} }")
    return CIRCLE + "\n".join(src)


def words():
    # Independent signed counts. Vary the parentheses and also reverse
    # compound paths, to check both orders of composition.
    rng = random.Random(6729)

    def path(steps):
        if not steps:
            return "refl(base)"
        if len(steps) == 1:
            return "loop" if steps[0] == 1 else "sym(loop)"
        n = rng.randrange(1, len(steps))
        return f"concat({path(steps[:n])}, base, {path(steps[n:])})"

    def integer(n):
        result = "zero"
        for _ in range(n if n >= 0 else -n - 1):
            result = f"suc({result})"
        return ("Above" if n >= 0 else "Below") + f"({result})"

    for size in range(6):
        for seq in product((-1, 1), repeat=size):
            loop = path(seq)
            for term, n in [(loop, sum(seq)), (f"sym({loop})", -sum(seq))]:
                yield f"Path(Int, winding({term}), {integer(n)})"


def shared_tree():
    # Two references to every previous level. The expansion has more
    # than 33 million leaves. Inspect the root, then fold the shared
    # graph with two different pairs of methods.
    tree = ["hit Tree { leaf: Tree, node(l: Tree, r: Tree): Tree }", "def t0: Tree { leaf }"]
    for i in range(1, 26):
        tree.append(f"def t{i}: Tree {{ node(t{i-1}, t{i-1}) }}")
    return "\n".join(tree) + """
def isLeaf(t: Tree) -> Bool { match t { leaf => true, node(_, _) => false } }
def allLeaves(t: Tree) -> Bool {
    match t { leaf => true, node(_, _) with (l, r) => if l { r } else { false } }
}
def noLeaves(t: Tree) -> Bool {
    match t { leaf => false, node(_, _) with (l, r) => if l { true } else { r } }
}
theorem root: Path(Bool, isLeaf(t25), false) { refl }
theorem shared: Path(Bool, allLeaves(t25), true) { refl }
theorem distinct: Path(Bool, noLeaves(t25), false) { refl }
"""


def run(tmp, compiler, invoke):
    for lib in ("circle", "integer", "winding", "suspension", "truncation", "pushout", "torus", "sphere",
                "settrunc", "quotient", "hit"):
        invoke(compiler, "check", "lib/" + lib + ".jhp")
    source = tmp / "hit.jhp"
    source.write_text("const hit = 42\nfn main() -> i64 { hit }")
    invoke(compiler, "run", source, status=42)
    source.write_text(shared_tree())
    invoke(compiler, "check", source)
    for snippet, message in INVALID:
        source.write_text(CIRCLE + TRUNC + snippet + "\n")
        try:
            invoke(compiler, "check", source, status=1, error=message)
        except AssertionError as exc:
            raise AssertionError(snippet) from exc
    rejected = len(INVALID)
    for n in range(2, 6):
        source.write_text(cube(n))
        invoke(compiler, "check", source)
        for i in range(n):
            source.write_text(cube(n, i))
            invoke(compiler, "check", source, status=1, error="constructor boundary mismatch")
            rejected += 1
    include = 'include "' + str(Path("lib/winding.jhp").resolve()) + '"\n'
    checks = [f"theorem w{i}: {eq} {{ refl }}" for i, eq in enumerate(words())]
    for i in range(0, len(checks), 12):
        source.write_text(include + "\n".join(checks[i:i + 12]))
        invoke(compiler, "check", source)
    source.write_text(include + "theorem wrong: Path(Int, winding(sym(loop)), Above(zero)) { refl }")
    invoke(compiler, "check", source, status=1, error="Below(zero) != Above(zero)")
    rejected += 1
    ir = invoke(compiler, "emit-core", "examples/winding.jhp", output=None).stdout
    assert b"call count " in ir and b"fn count " in ir
    for name in (b"loopSpace", b"Cover", b"transport", b"winding", b"Circle"):
        assert name not in ir
    print(f"HITs through dimension 5, {len(checks)} windings and {rejected} rejections passed")
