"""Exercise simultaneous induction, indexed fibers and their interaction."""

import random


PAIR = """mutual {
    hit L { l: L, left(x: R): L, lpath(x: R): Path(L, left(x), left(x)) }
    hit R { r: R, right(x: L): R, rpath(x: L): Path(R, right(x), right(x)) }
}
"""
ARMS = """{ l => true, left(_) => true, lpath(_, _) => true,
             r => true, right(_) => true, rpath(_, _) => true }"""
FIBER = """hit F : Bool -> Type {
    a: F(true)
    b: F(false)
    link(x: Bool, z: F(x)): F(!x)
    edge(x: Bool, z: F(x)): Path(F(!x), link(x, z), link(x, z))
}
"""
BAD = [
    ("mutual {}", "expected a hit declaration"),
    ("mutual { def test: Type { Bool } }", "expected a hit declaration"),
    ("mutual { hit T {} theorem f: Bool { true } }", "a mutual block contains hit"),
    ("mutual { hit T {} mutual { hit U {} } }", "a mutual block contains hit"),
    ("mutual { hit T {}", "unclosed mutual block"),
    ("mutual { hit T {} hit T {} }", "duplicate declaration"),
    ("mutual { hit T { p: T } hit U { p: U } }", "duplicate declaration"),
    ("mutual { hit T(X:Type) {} hit U {} }", "must share their parameters"),
    ("mutual { hit T(X:Type) {} hit U(b:Bool) {} }", "must share their parameters"),
    ("mutual { hit T(X:Type,y:X) {} hit U(Y:Type,y:Bool) {} }", "must share their parameters"),
    ("mutual { hit T(U:Type) {} hit U(X:Type) {} }", "a parameter shadows"),
    ("mutual { hit T(p:Type) {} hit U(X:Type) { p:U(X) } }", "a parameter shadows"),
    ("mutual { hit T { p: U } hit U {} }", "constructor must end"),
    ("mutual { hit U : T -> Type {} hit T {} }", "cyclic"),
    ("mutual { hit T(X:U) {} hit U(X:Bool) {} }", "cyclic"),
    ("mutual { hit T { p(w:U -> Bool): T } hit U { q(z:T): U } }", "only direct recursive"),
    ("mutual { hit T { p(w:Bool -> U): T } hit U { q(z:T): U } }", "only direct recursive"),
    ("mutual { hit T { p(w:Sigma(b:Bool,U)): T } hit U { q(z:T):U } }", "only direct recursive"),
    ("def Hide(X:Type) -> Type { X -> Bool }\n"
     "mutual { hit T { p(w:Hide(U)): T } hit U { q(z:T):U } }", "only direct recursive"),
    ("mutual { hit T { p(w:Alias): T } hit U { q(z:T):U } }\ndef Alias : Type { U }", "cyclic"),
    ("mutual { hit T(A:Type) { p(w:U(Bool)): T(A) } hit U(A:Type) {} }", "only direct recursive"),
    ("mutual { hit T { p(w:U): T } hit U { q(v:T): Path(U, q(v,i0), q(v,i0)) } }", "forward higher"),
    ("mutual { hit T { p(x:U): T, d(x:U): Path(T, match x {}, p(x)) } hit U {} }", "under construction"),
    ("mutual { hit X { px(y:Y):X, ax:Path(X,px(ay(i0)),px(ay(i1))) } "
     "hit Y { py(x:X):Y, ay:Path(Y,py(ax(i0)),py(ax(i1))) } }", "cyclic or forward"),
    ("mutual { hit X { px(y:Y):X, ax:Path(X,px(hidden),px(hidden)) } "
     "hit Y { py:Y } }\ndef hidden:Y { py }", "cyclic or forward"),
    ("mutual { hit X { px(y:Y):X, ax:Path(X,px(py),px(py)) } "
     "hit Y { py:Y } }\ndef bad(x:X) -> Bool { match x { px(_) with (b)=>b, py=>true, ax(_)=>false } }",
     "boundary mismatch"),
    ("hit Eq(A:Type) : A -> A -> Type { eq(z:A):Eq(A,z,z) }\n"
     "theorem bad(A:Type,x:A,p:Eq(A,x,x)) -> Path(Eq(A,x,x),p,eq(A,x)) { match p { eq(_) => refl } }",
     "refl endpoints differ"),
    ("def Big[b:Bool](z:F(b)) -> Type1 { match z { a=>Type, b=>Type, link(_,_)=>Type, edge(_,_,_)=>Type } }\n"
     "def useSmall[A:Type](x:A) -> A { x }\n"
     "def bad(b:Bool,z:F(b),x:Big(z)) -> Big(z) { useSmall(x) }", "cannot infer type argument"),
    ("hit T : Type1 {}", "must end in Type"),
    ("hit T : Bool -> Bool {}", "must end in Type"),
    ("hit T : Type -> Type {}", "indices must have small types"),
    ("hit T : (x:Bool) -> (x:Bool) -> Type {}", "duplicate higher inductive index"),
    ("hit T(x:Bool) : (x:Bool) -> Type {}", "duplicate higher inductive index"),
    ("hit T : T(true) -> Type {}", "cyclic"),
    ("hit T : Bool -> Type { p: T }", "expected a type"),
    ("hit T : Bool -> Type { p: T(Bool) }", "type mismatch"),
    ("hit T(A:Type) : Bool -> Type { p: T(Bool,true) }", "constructor must end"),
    ("hit T : Bool -> Type { p(v:T(false) -> Bool): T(true) }", "only direct recursive"),
    ("hit T : Bool -> Type { p: T(true), q: T(false), e: Path(T(true),p,q) }", "type mismatch"),
    ("hit T : Bool -> Type { p(x:T(true), v:Path(T(true),x,x)):T(false) }",
     "a recursive path field requires a single unindexed family"),
    ("hit T(f: Type -> Bool) : Bool -> Type { p: T(f, f(T(f,true))) }", "result index cannot mention"),
    ("hit T(f: Type -> Bool) : Bool -> Type { p(x: T(f,f(T(f,true)))):T(f,false) }", "only direct recursive"),
    ("def bad(z:F(true)) -> F(false) { z }", "type mismatch"),
    ("def bad: F(true) { link(false,a) }", "type mismatch"),
    ("def bad(x:Bool,z:F(x)) -> F(x) { link(x,z) }", "type mismatch"),
    ("def bad(x:Bool,z:F(x)) -> F(x) { match z { a=>a, b=>b, link(i,_) with (v)=>v, "
     "edge(i,_,j) with (v)=>v } }", "type mismatch"),
    ("def bad(z:F(true)) -> Bool { match z { a=>true } }", "missing b"),
    ("def bad(z:L) -> Bool { match z { l=>true, left(_)=>true, lpath(_,_)=>true } }", "missing r"),
    ("def bad(z:L) -> Bool { match z " + ARMS.replace("rpath(_, _) => true", "rpath(_, _) => false") + " }",
     "boundary mismatch at i0"),
    ("def bad(z:L) -> Bool { match z return { L(_) => Bool } " + ARMS + " }", "missing motive for R"),
    ("def bad(z:L) -> Bool { match z return { L(_) => Bool, L(_) => Bool, R(_) => Bool } " + ARMS + " }",
     "duplicate motive for L"),
    ("def bad(z:L) -> Bool { match z return { L(_) => Bool, r(_) => Bool } " + ARMS + " }",
     "unexpected type in match return"),
    ("def bad(z:L) -> Bool { match z return { L(_) => Bool, F(_,_) => Bool } " + ARMS + " }",
     "unexpected type in match return"),
    ("def bad(z:L) -> Bool { match z return { L => Bool, R(_) => Bool } " + ARMS + " }", "missing value"),
    ("def bad(z:L) -> Bool { match z return { L(_) with (h) => Bool, R(_) => Bool } " + ARMS + " }",
     "takes no induction hypotheses"),
    ("def bad(z:L) -> L { match z return { L(_) => Bool, R(_) => Bool } " + ARMS + " }", "type mismatch"),
    ("def bad(z:L) -> Bool { match z return { L(_) => Bool, R(_) => R } "
     "{ l=>true, left(_) with (v)=>v, lpath(_,_)=>true, r=>r, right(_)=>r, rpath(_,_)=>r } }", "type mismatch"),
    ("def bad(z:Bool) -> Bool { match z return { F(_,_) => Bool } { true=>true, false=>false } }",
     "return clause requires"),
    ("def bad(z:F(true)) -> Bool { match z return {} {} }", "empty match return"),
    ("def bad(z:F(true)) -> Bool { match z return { F => Bool } {} }", "missing index"),
    ("def bad(z:F(true)) -> Bool { match z return { F(_) => Bool } {} }", "missing value"),
    ("def bad(z:F(true)) -> Bool { match z return { F(_,_,_) => Bool } {} }", "too many binders"),
    ("def bad(z:F(true)) -> Bool { match z return { F(v,v) => Bool } {} }", "duplicate pattern"),
    ("def bad(z:F(true)) -> Bool { match z return { F(x,y) => x } {} }", "expected a type"),
    ("def bad(z:F(true)) -> Bool { match z return { F(x,y) => F(y) } {} }", "type mismatch"),
    ("def bad(z:F(true)) -> Bool { match z return { F(x,y) => Bool } "
     "{ a=>true, b=>x, link(_,_)=>true, edge(_,_,_)=>true } }", "unknown cubical name x"),
]

def cycle(count, broken=False):
    # One constructor in each family calls the next. Walk twice around
    # the cycle, checking the result and index against an independent fold.
    rng = random.Random(913 + count)
    defs, arms, claims = [], [], []
    negate = [rng.randrange(2) for _ in range(count)]
    for i in range(count):
        flag = "!" if negate[i] else ""
        head = f"K{i}"
        peer = f"K{(i + 1) % count}"
        defs.append(f"""hit {head} : Bool -> Type {{
            p{i}(a:Bool): {head}(a)
            s{i}(a:Bool,v:{peer}(a)): {head}(!a)
            e{i}(a:Bool,v:{peer}(a)): Path({head}(!a),s{i}(a,v),s{i}(a,v))
        }}""")
        edge = ("!" if broken and i == count - 1 else "") + flag
        arms.extend([f"p{i}(a)=>a", f"s{i}(_,_) with (v)=>{flag}v", f"e{i}(_,_,_) with (v)=>{edge}v"])
    rng.shuffle(defs)
    rng.shuffle(arms)
    for depth in range(2 * count + 1):
        value = rng.randrange(2)
        index = value
        term = f"p{depth % count}({str(bool(index)).lower()})"
        for step in reversed(range(depth)):
            i = step % count
            term = f"s{i}({str(bool(index)).lower()}, {term})"
            index ^= 1
            value ^= negate[i]
        claims.append(f"theorem t{depth}: Path(Bool,walk({term}),{str(bool(value)).lower()}) {{ refl }}")
    return ("mutual {\n" + "\n".join(defs) + "\n}\n"
            + "def walk[b:Bool](v:K0(b)) -> Bool { match v {\n" + "\n".join(arms) + "\n} }\n"
            + "\n".join(claims))


def run(tmp, compiler, invoke):
    src = tmp / "families.jhp"
    src.write_text("type mutual = First | Last\nfn value() -> mutual { Last }\n"
                   "fn main() -> i64 { match value() { First => 0, Last => 42 } }")
    invoke(compiler, "run", src, status=42)
    for snippet, message in BAD:
        src.write_text(PAIR + FIBER + snippet + "\n")
        try:
            invoke(compiler, "check", src, status=1, error=message)
        except AssertionError as exc:
            raise AssertionError(snippet) from exc
    rejected = len(BAD)
    for count in (2, 3, 5, 8, 16):
        src.write_text(cycle(count))
        invoke(compiler, "check", src)
        src.write_text(cycle(count, broken=True))
        invoke(compiler, "check", src, status=1, error="constructor boundary mismatch")
        rejected += 1
    print(f"Mutual cycles up to 16 types and {rejected} rejections passed")
