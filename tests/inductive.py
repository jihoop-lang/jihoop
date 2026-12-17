"""Check simultaneous interpretation of contexts, types and typed terms."""

from pathlib import Path
from itertools import product


PAIR = """mutual {
    hit C { z:C, ext(g:C,t:T(g)):C }
    hit T : C -> Type { unit(g:C):T(g), arr(g:C,t:T(g),s:T(ext(g,t))):T(g) }
}
"""
BAD = [
    ("mutual { hit U:A->Type {} hit A {} }", "cyclic or forward"),
    ("mutual { hit T:T->Type {} }", "cyclic or forward"),
    ("mutual { hit A:T->Type {} hit T:A->Type {} }", "cyclic or forward"),
    ("mutual { hit A {} hit B(x:A) {} }", "cyclic or forward"),
    ("mutual { hit A {} hit B:(A->Bool)->Type {} }", "inductive indices require"),
    ("mutual { hit A {} hit B:(Bool->A)->Type {} }", "inductive indices require"),
    ("mutual { hit A {} hit B:Sigma(b:Bool,A)->Type {} }", "inductive indices require"),
    ("mutual { hit A {} hit B:(x:A)->Path(A,x,x)->Type {} }", "inductive indices require"),
    ("mutual { hit A(X:Type) {} hit B(X:Type):A(Bool)->Type {} }", "inductive indices require"),
    ("def Contra(X:Type)->Type {X->Bool}\nmutual { hit A {} hit B:Contra(A)->Type {} }",
     "inductive indices require"),
    ("mutual { hit A {} hit B:Alias->Type {} } def Alias:Type {A}", "cyclic or forward"),
    ("mutual { hit A {a:A} hit B:A->Type {} hit D:B(a)->Type {} }", "cyclic or forward"),
    ("mutual { hit A { a:A } hit B:A->Type { b(x:A,f:A->Bool):B(x) } }", "only direct recursive"),
    ("mutual { hit A { a:A } hit B:A->Type { b(x:A,p:Path(A,x,x)):B(x) } }",
     "a recursive path field requires a single unindexed family"),
    ("mutual { hit A { a:A } hit B:A->Type { b(x:A,y:A,c:Bool):B(if c {x} else {y}) } }",
     "an inductive index"),
    ("mutual { hit A { a:A } hit B:A->Type { b(x:A,y:A,c:Bool,u:B(if c {x} else {y})):B(x) } }",
     "an inductive index"),
    ("mutual { hit A { a:A } hit B:A->Type { b(x:A):B(hcomp(A,x,i=>{})) } }", "an inductive index"),
    ("mutual { hit A { a:A } hit B:A->Type { b(x:A):B(match x {a=>a}) } }", "under construction"),
    ("mutual { hit A { a(x:A,t:B(a(x,t))):A } hit B:A->Type {} }", "cyclic or forward"),
    ("mutual { hit A { a(u:B(a(u))):A } hit B:A->Type {} }", "cyclic or forward"),
    ("mutual { hit A(f:Type->Bool) { a(b:Bool):A(f) } "
     "hit B(f:Type->Bool):A(f)->Type { b:B(f,a(f,f(A(f)))) } }", "nonrecursive index argument"),
]

PAIR_BAD = [
    ("def bad:T(z) { arr(z,unit(z),unit(z)) }", "type mismatch"),
    ("def bad(g:C,t:T(g))->T(z) { t }", "type mismatch"),
    ("def bad(g:C,t:T(g))->C { ext(z,t) }", "type mismatch"),
    ("def bad(g:C)->Bool { match g return {C(_)=>Bool,T(_,_) with (u,v)=>Bool} {} }",
     "unexpected inductive index"),
    ("def bad(g:C)->Bool { match g return {C(_)=>Bool,T(g,_) with (g)=>Bool} {} }", "duplicate pattern"),
    ("def bad(g:C)->Bool { match g return {C(_)=>Bool,T(_,_) with (u)=>u} {} }", "expected a type"),
    ("def bad(g:C)->Bool { match g return {C(_)=>Bool,T(_,_)=>Bool} "
     "{z=>true,ext(_,_) with(x)=>x,unit(_)=>true,arr(_,_,_)=>true} }", "missing induction"),
    ("def bad(g:C)->Bool { match g return {C(_)=>Bool,T(_,_) with (b)=>Path(Bool,b,b)} "
     "{z=>true,ext(_,_) with(x,h)=>h,unit(_)=>refl,arr(_,_,_)=>refl} }", "type mismatch"),
    ("def bad(g:C)->Bool { match g return {C(_)=>Bool,T(_,_) with (b)=>Path(Bool,b,b)} "
     "{z=>true,ext(_,_) with(x,h)=>!x,unit(_)=>refl,arr(_,_,_) with(x,h,p)=>p} }", "type mismatch"),
]

LIB_BAD = [
    ("def bad: Tm(emptyCtx,bitTy(emptyCtx)) {newest(emptyCtx,bitTy(emptyCtx))}", "type mismatch"),
    ("def bad: Tm(emptyCtx,bitTy(emptyCtx)) {idTm(bitTy(emptyCtx))}", "type mismatch"),
    ("def bad(g:Ctx,a:Ty(g),u:Tm(g,a))->El(a,startEnv) {evalTm(u,startEnv)}", "type mismatch"),
    ("def bad(u:EnvUnit)->Bool {match u {startEnv=>true, star=>false}}", "duplicate pattern"),
    ("def bad(u:One)->Bool {match u return {EnvUnit(_)=>Bool,One(_)=>Bool} {star=>true}}",
     "duplicate motive"),
    ("opaque hidden : One {star} def bad(u:One)->Bool {match u {hidden=>true}}", "unexpected constructor"),
    ("hit Bit {on:Bit,off:Bit} def lit : Bit {on} def bad(b:Bit)->Bool {match b {lit=>true}}",
     "non-exhaustive"),
    ("def bad(g:Ctx,a:Ty(g),b:Ty(g),u:Tm(g,a),env:Env(g))->El(b,env) {evalTm(u,env)}", "type mismatch"),
    ("def bad(g:Ctx)->Type {match g return {Ctx(_)=>Type, Ty(_,_) with(E)=>E->Type,"
     " Tm(_,_,_) with(E)=>E} {}}", "missing inductive index"),
    ("def bad(g:Ctx)->Type {match g return {Ctx(_)=>Type, Ty(_,_) with(E)=>E->Type,"
     " Tm(_,_,_) with(E,A)=>A} {}}", "expected a type"),
    ("theorem bad : Path(Bool,readState(ride(black)),true) {refl}", "refl endpoints differ"),
    ("def bad(w:World)->Type { match w return {World(_)=>Type, State(_,_) with(F)=>F} "
     "{hub=>Bool,spin(i)=>ua(colorSwap,i),shift(_,_) with(E,x)=>Path(E,x,x),black=>false,"
     "white=>false,switch(i)=>uaLine(colorSwap,true,i),switchBack(i)=>uaLine(colorSwap,false,i),"
     "next(_,_) with(E,x)=>refl(x)} }", "boundary mismatch"),
]


def environments(n):
    # With n bit bindings, evaluate every variable in all 2**n environments.
    code = ["def c0: Ctx {emptyCtx}"]
    for d in range(1, n + 1):
        g = f"c{d - 1}"
        code.append(f"def c{d}: Ctx {{extend({g},bitTy({g}))}}")
        for i in range(d):
            if i == d - 1:
                ty = f"bitTy({g})"
                tm = f"newest({g},bitTy({g}))"
            else:
                ty = f"a{i}d{d-1}"
                tm = f"weaken({g},bitTy({g}),{ty},v{i}d{d-1})"
            code.append(f"def a{i}d{d}: Ty(c{d}) {{liftTy({g},bitTy({g}),{ty})}}")
            code.append(f"def v{i}d{d}: Tm(c{d},a{i}d{d}) {{{tm}}}")
    for j, bits in enumerate(product(("true", "false"), repeat=n)):
        env = "startEnv"
        for b in bits:
            env = f"({env},{b})"
        code.append(f"def e{j}: Env(c{n}) {{{env}}}")
        for i, b in enumerate(bits):
            code.append(f"theorem read{i}e{j}: Path(Bool,evalTm(v{i}d{n},e{j}),{b}) {{refl}}")
    return "\n".join(code)


def tower(n):
    # Each type takes all earlier indices, and each motive uses the
    # interpretation of the preceding one. Reverse the return clauses.
    members = ["hit D0 { k0(b:Bool):D0 }"]
    terms = ["def x0: D0 {k0(true)}"]
    motives = ["D0(_)=>Bool"]
    methods = ["k0(b)=>b"]
    args = []
    names = ""
    for d in range(1, n + 1):
        args.append(f"x{d-1}:D{d-1}" + ("(" + names + ")" if d > 1 else ""))
        names = ",".join(f"x{i}" for i in range(d))
        params = ",".join(args)
        indices = "".join(f"({a})->" for a in args)
        members.append(f"hit D{d}:{indices}Type {{ k{d}({params}):D{d}({names}) }}")
        terms.append(f"def x{d}:D{d}({names}) {{k{d}({names})}}")
        ih = ",".join(f"h{i}" for i in range(d))
        x = "h0" if d == 1 else f"h{d-1}(i0)"
        motives.append(f"D{d}({names},_) with({ih})=>Path(Bool,{x},{x})")
        methods.append(f"k{d}({names}) with({ih})=>refl({x})")
    code = ["mutual {", *members, "}", *terms, f"def test:Bool {{ let result = match x{n} return {{",
            *reversed(motives), "} {", *methods, "}", "result(i1) }",
            "theorem top:Path(Bool,test,true){refl}"]
    return "\n".join(code)


def run(tmp, compiler, invoke):
    src = tmp / "inductive.jhp"
    prefix = f'include "{Path("lib/math/inductive.jhp").resolve()}"\n'
    for code, failures in (("", BAD), (PAIR, PAIR_BAD), (prefix, LIB_BAD)):
        for snippet, message in failures:
            src.write_text(code + snippet + "\n")
            try:
                invoke(compiler, "check", src, status=1, error=message)
            except AssertionError as exc:
                raise AssertionError(snippet) from exc
    count = 0
    for n in range(1, 6):
        src.write_text(prefix + environments(n))
        invoke(compiler, "check", src)
        count += n * 2**n
    for n in (1, 2, 4, 8, 12):
        src.write_text(tower(n))
        invoke(compiler, "check", src)
    ir = invoke(compiler, "emit-core", "examples/context.jhp", output=None).stdout
    assert b"call asFunction " in ir
    for name in (b"evalTm", b"Env", b"Tm", b"El", b"Ty"):
        assert name not in ir
    errors = len(BAD) + len(PAIR_BAD) + len(LIB_BAD)
    print(f"Inductive-inductive towers, {count} variable lookups and {errors} rejections passed")
