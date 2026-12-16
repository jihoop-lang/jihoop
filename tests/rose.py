"""Check nested induction on user-defined containers, with independent folds."""

from pathlib import Path
import random


DECLS = """hit L(A:Type) { empty:L(A), push(a:A,xs:L(A)):L(A) }
hit R { atom(b:Bool):R, branch(xs:L(R)):R }
"""
BAD = [
    ("hit X { cell(xs:L(X->Bool)):X }", "only direct recursive"),
    ("hit X { cell(xs:L(Bool->X)):X }", "only direct recursive"),
    ("hit X(A:Type) { cell(xs:L(X(Bool))):X(A) }", "at the declared parameters"),
    ("hit C(A:Type) { c(f:A->Bool):C(A) } hit X { cell(v:L(C(X))):X }", "as a whole field"),
    ("def Alias(A:Type)->Type { A->Bool } hit C(A:Type) { c(f:Alias(A)):C(A) } "
     "hit X { cell(v:C(X)):X }", "as a whole field"),
    ("hit C(A:Type) { c(x:A,y:Path(A,x,x)):C(A) } hit X { cell(v:C(X)):X }", "as a whole field"),
    ("hit C(A:Type,P:A->Type) {} hit X { cell(v:C(X,fn _=>Bool)):X }", "as a whole field"),
    ("hit C(A:Type) : A->Type {} hit X { cell(q:X,v:C(X,q)):X }", "as a whole field"),
    ("hit C(A:Type,x:Bool) {} hit X { cell(q:Bool,v:C(X,q)):X }", "constructor field"),
    ("hit C(A:Type,x:Bool) {} hit X { cell(f:Type->Bool,v:C(Bool,f(X))):X }", "must be small"),
    ("hit C(A:Type,x:Bool) {} hit X(f:Type->Bool) { cell(v:C(Bool,f(X(f)))):X(f) }",
     "a nested parameter must have type Type"),
    ("hit C(A:Type) { c(x:A):C(A), spin(x:A):Path(C(A),c(A,x),c(A,x)) } "
     "hit X { cell(v:C(X)):X }", "only point constructors"),
    ("mutual { hit C(A:Type) {} hit D(A:Type) {} } hit X { cell(v:C(X)):X }", "separate ordinary"),
    ("hit C(A:Type) { c(x:L(C(A))):C(A) } hit X { cell(v:C(X)):X }", "separate ordinary"),
    ("hit X { cell(xs:L(X),p:Path(L(X),xs,xs)):X }", "only direct recursive"),
    ("hit X { cell(xs:L(X)):X, bad(f:L(X)->L(X),xs:L(X)):Path(X,cell(f(xs)),cell(xs)) }",
     "only direct recursive"),
    ("hit X { cell(xs:L(X)):X, bad(b:Bool,xs:L(X)):Path(X,cell(if b {xs} else {empty(X)}),cell(xs)) }",
     "nested boundary"),
    ("def bad(t:R)->Bool {match t {atom(b)=>b,branch(_) with(xs)=>xs}}", "type mismatch"),
    ("def bad(t:R)->Bool {match t {atom(b)=>b,branch(_) with(x,y)=>true}}", "unexpected induction"),
    ("def bad(t:R)->Type {match t {atom(b)=>Bool,branch(_) with(xs)=>Bool}}", "match return clause"),
    ("theorem bad(t:R)->Path(R,t,t) {match t {atom(_)=>refl,branch(_) with(xs)=>refl}}",
     "match return clause"),
    ("def bad(t:R)->Bool {match t return {R(_)=>Bool,L(_)=>Bool} "
     "{atom(b)=>b,branch(_) with(xs)=>xs,empty=>true}}", "missing push"),
    ("def bad(t:R)->Bool {match t return {R(_)=>Bool,L(_)=>Bool} "
     "{atom(b)=>b,branch(_) with(xs)=>xs,empty=>true,push(_,_) with(x)=>x}}", "missing induction"),
    ("def bad(t:R)->Bool {match t return {R(_)=>Bool,L(_)=>Bool,L(_)=>Bool} {}}", "duplicate motive"),
    ("def bad(t:R)->Bool {match t return {R(_)=>Bool} {empty=>true}}", "unexpected constructor"),
    ("def bad(xs:L(Bool))->Bool {match xs return {R(_)=>Bool,L(_)=>Bool} {}}", "unexpected type"),
    ("hit X { intro(xs:L(L(X))):X } def bad(x:X)->Bool { match x return {X(_)=>Bool,L(_)=>Bool} {} }",
     "ambiguous nested motive"),
    ("hit T { point(xs:L(T)):T, curl(xs:L(T)):Path(T,point(xs),point(xs)) } "
     "def bad(t:T)->Bool {match t {point(_)=>true,curl(_,_)=>false}}", "boundary mismatch"),
    ("mutual { hit X { take(xs:L(X),ys:L(Y)):X } hit Y { from(x:X):Y } } "
     "def bad(x:X)->L(Bool) {match x return {X(_)=>L(Bool),Y(_)=>Bool} "
     "{take(_,_) with(xs,ys)=>xs,from(_)=>true}}", "type mismatch"),
    ("mutual { hit X { take(xs:L(X),ys:L(Y)):X, twist(xs:L(X),ys:L(Y)):"
     "Path(X,take(xs,ys),take(xs,ys)) } hit Y { from(x:X):Y } } "
     "def bad(x:X)->L(Bool) {match x return {X(_)=>L(Bool),Y(_)=>Bool} "
     "{take(_,_) with(xs,ys)=>ys,twist(_,_,_) with(xs,ys)=>empty(Bool),from(_)=>true}}",
     "boundary mismatch"),
]

FOLDS = """
def xor(x:Bool,y:Bool)->Bool { if x { !y } else { y } }
def parity(t:R)->Bool {
    match t {
        atom(b) => b
        branch(_) with (bs) => match bs {
            empty => false
            push(x,_) with (y) => xor(x,y)
        }
    }
}
def simultaneous(t:R)->Bool {
    match t return { R(_)=>Bool, L(_)=>Bool } {
        atom(b)=>b
        branch(_) with (p)=>p
        empty=>false
        push(_,_) with(x,y)=>xor(x,y)
    }
}
"""


def random_tree(rng, depth):
    if depth == 0 or rng.random() < 0.43:
        b = rng.choice([False, True])
        return f"atom({str(b).lower()})", b
    xs = "empty(R)"
    parity = False
    for _ in range(rng.randrange(5)):
        tree, value = random_tree(rng, depth - 1)
        xs = f"push(R,{tree},{xs})"
        parity ^= value
    return f"branch({xs})", parity


def ackermann(src, compiler, invoke):
    # Reference recurrence uses Python's general recursion. In jihoop
    # the outer induction produces a function and the inner one a Nat.
    def ack(m, n):
        if m == 0:
            return n + 1
        return ack(m - 1, 1 if n == 0 else ack(m, n - 1))

    def nat(n):
        return "suc(" * n + "zero" + ")" * n

    prefix = f'include "{Path("lib/ackermann.jp").resolve()}"\n'
    code = [prefix]
    for m, stop in enumerate((10, 10, 10, 5, 1)):
        for n in range(stop):
            term = f"ack({nat(m)}, {nat(n)})"
            code.append(f"theorem a{m}b{n}: Path(Nat, {term}, {nat(ack(m, n))}) {{ refl }}")
    src.write_text("\n".join(code))
    invoke(compiler, "check", src)
    src.write_text(prefix + f"def large: Nat {{ ack({nat(3)}, {nat(5)}) }}")
    invoke(compiler, "check", src, status=1, error="cubical term too deep")
    return len(code) - 1


def run(tmp, compiler, invoke):
    src = tmp / "rose.jp"
    invoke(compiler, "check", "lib/rose.jp")
    for snippet, message in BAD:
        src.write_text(DECLS + snippet + "\n")
        try:
            invoke(compiler, "check", src, status=1, error=message)
        except AssertionError as exc:
            raise AssertionError(snippet) from exc

    rng = random.Random(88231)
    for batch in range(5):
        proofs = []
        for j in range(24):
            tree, value = random_tree(rng, 5)
            proofs.append(f"def tree{j}: R {{ {tree} }}")
            for op in ("parity", "simultaneous"):
                proofs.append(f"theorem {op}{j}: Path(Bool,{op}(tree{j}),{str(value).lower()}) {{refl}}")
        src.write_text(DECLS + FOLDS + "\n".join(proofs))
        invoke(compiler, "check", src)
    libraries = ("algebra", "hit", "families", "rose", "ackermann", "inductive",
                 "torusgroup", "image", "modtwo")
    src.write_text("".join(f'include "{Path("lib").resolve()}/{name}.jp"\n' for name in libraries))
    invoke(compiler, "check", src)
    equations = ackermann(src, compiler, invoke)
    print(f"Nested containers, 120 trees with two folds, {equations} Ackermann values and {len(BAD)} rejections passed")
