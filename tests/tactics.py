"""Exercise goal order, elaboration, failure diagnostics and finite proofs."""

from itertools import product
from pathlib import Path
import re


VALID = """
def oldNames(by: Bool) -> Bool { if by { false } else { by } }
def oldType(by: Type, x: by) -> by { x }
def oldArrow(by: Type) -> by -> by { fn x => x }
def read(by: Bool) -> Bool { match by { true => by, false => false } }
def exact(assumption: Bool) -> Bool { assumption }
def ordinary : Bool by { exact exact(true) }

theorem localProof(A: Type, x: A) -> Path(A, x, x) {
    let p: Path(A, x, x) = by { refl };
    by { assumption }
}
def keep(A: Type, x: A) -> A by { let y = x; exact y }
theorem partial(A: Type, x: A, f: A -> A -> A) -> A -> A by { apply f; exact x }
theorem choose : Sigma(x: Bool, Path(Bool, x, true)) by { constructor; exact true; refl }
theorem chooseAgain : Sigma(x: Bool, Path(Bool, x, true)) by { exists true; rfl }
theorem dependency(f: (x: Bool) -> Path(Bool, x, x) -> Bool) -> Bool by {
    apply f { exact true } { refl }
}
theorem identity : (A: Type) -> A -> A by { intro A x; assumption }
theorem mixed(x: Bool) -> Path(Bool, !(!x), x) {
    if x { by { refl } } else { by { rfl } }
}
theorem twice : Path(Bool -> Bool, fn x => !(!x), fn x => x) by {
    funext b
    cases b
    let witness: Path(Bool, !(!b), b) = by { refl }
    assumption
}
theorem twoArgs : Path(Bool -> Bool -> Bool, fn x => fn y => x, fn a => fn b => a)
    by { funext x y; refl }
theorem repeated : (x: Bool) -> (x: Bool) -> Path(Bool, !(!x), x) by { decide }
def pick(b: Bool) -> Type { if b { Path(Bool, true, true) } else { Path(Bool, false, false) } }
theorem choice : (b: Bool) -> pick(b) by { decide }
theorem closure(A: Type, x: A, y: A, p: Path(A, x, y))
    -> (b: Bool) -> Path(A, if b { x } else { y }, y) by { rw p; decide }
theorem universe(A: Type17, B: Type17, p: Path(Type17, A, B)) -> Path(Type17, A, B) by { rw p; refl }
theorem first(A: Type, B: Type, f: A -> B, x: A, y: A, p: Path(A, x, y))
    -> Path(B, f(x), f(y)) by { rw p; refl }
theorem dependent(A: Type, F: A -> Type, x: A, y: A, p: Path(A, x, y), u: F(x))
    -> F(y) by { rw <- p via z => F(z); assumption }
theorem rename(A: Type, x: A, y: A, p: Path(A, x, y), f: (a: A) -> Path(A, x, a))
    -> (x: A) -> Path(A, y, x) by { rw <- p; exact f }
theorem constantPath(A: Type, x: A, y: A, p: Path(A, x, y))
    -> Path(A -> A, fn y => x, fn x => y) by { rw p; refl }
opaque hidden[A: Type](x: A) -> A by { assumption }
theorem underOpaque(x: Bool, y: Bool, p: Path(Bool, x, y))
    -> Path(Bool, hidden(x), hidden(y)) by { rw p; refl }
type Bit = Off | On
def toggle(b: Bit) -> Bit { match b { Off => On, On => Off } }
theorem underBit(x: Bit, y: Bit, p: Path(Bit, x, y))
    -> Path(Bit, toggle(x), toggle(y)) by { rw p; refl }
type Color = Red | Green | Blue
def constant[A: Type](x: A, b: Bool) -> A { x }
theorem constRed : Bool -> Color by { apply constant; exact Red }
theorem partialComputes : Path(Color, constRed(false), Red) { refl }
def turn(c: Color) -> Color { match c { Red => Green, Green => Blue, Blue => Red } }
theorem underMatch(x: Color, y: Color, p: Path(Color, x, y))
    -> Path(Color, turn(x), turn(y)) by { rw p; refl }
theorem enum : (x: Color) -> Path(Color, turn(turn(turn(x))), x) by { intro x; cases x; refl }
theorem both : Sigma(f: (x: Color) -> Path(Color, turn(turn(turn(x))), x), Bool) by {
    split { intro x; cases x; refl } { exact false }
}
hit Empty {}
theorem absurd(A: Type, e: Empty) -> A by { cases e {} }
theorem forward : Bool by { apply later; exact true }
def later(b: Bool) -> Bool by { assumption }
"""

INVALID = [
    ("theorem t : Bool by {}", ":1:22: error: unsolved goal\n  goal: Bool"),
    ("theorem t : Bool by { sorry }", "unknown tactic sorry"),
    ("theorem t : Bool by { exact true; assumption }", "no goals left"),
    ("theorem t : Bool by { exact true exact false }", "semicolon or newline between tactics"),
    ("theorem t : Bool by { exact }", "expected a cubical expression"),
    ("theorem t : Bool { let x = by { exact true }; x }", "by block needs an expected type"),
    ("theorem t : Bool by { intro x; exact x }", "intro needs a function or path"),
    ("theorem t : Bool by { exact Bool }", "cubical type mismatch"),
    ("theorem t : Type by { exact Type }", "Type1 != Type"),
    ("theorem t : Bool by { assumption }", "no matching assumption"),
    ("theorem t(A:Type,x:A) -> Bool -> A by { intro x; assumption }", "no matching assumption"),
    ("theorem t(A:Type,x:A) -> A by { exact other } theorem other(A:Type)->A by { assumption }",
     "no matching assumption"),
    ("theorem t : Bool by { let x:Bool = by { assumption }; exact x }", "no matching assumption"),
    ("theorem t : Bool by { apply t }", "recursive cubical declaration"),
    ("fn f() -> bool {true} theorem t : Bool by { exact f() }", "runtime name is unavailable"),
    ("theorem t : Bool by { exact syscall(true) }", "runtime name is unavailable"),
    ("theorem t : Bool by { apply Type }", "apply result mismatch"),
    ("theorem t(A:Type,f:A->Bool)->A by {apply f}", "apply result mismatch (Bool != A)"),
    ("theorem t(f: (x:Bool) -> Path(Bool,x,x)) -> Path(Bool,true,true) by {apply f; exact false}",
     "apply result mismatch"),
    ("def discard[A:Type](x:A)->Bool {true} theorem t:Bool by {apply discard; exact true}",
     "cannot infer from goal"),
    ("def ident[A:Type](x:A)->A{x} theorem t:Type by {apply ident; exact Type}",
     "cannot infer from goal"),
    ("theorem t:Bool by {split}", "expected a Sigma goal"),
    ("theorem t:Sigma(x:Bool,Path(Bool,x,true)) by {exists false}", "goal: Path(Bool, false, true)"),
    ("theorem t:Sigma(x:Bool,Path(Bool,x,true)) by {split; exact false; refl}", "false != true"),
    ("theorem t:Sigma(x:Bool,Bool) by {split {let x = true; exact x} {exact x}}", "unknown cubical name x"),
    ("theorem t:Sigma(x:Bool,Bool) by {split {exact false; exact true}}", "no goals left"),
    ("theorem t(x:Bool)->Path(Bool,x,true) by {cases x;refl}", "false != true"),
    ("theorem t(x:Bool)->Bool by {cases x {true => {exact true}}}", "non-exhaustive cubical match"),
    ("theorem t(x:Bool)->Bool by {cases x {true => {exact true},true => {exact false}}}", "duplicate pattern"),
    ("theorem t:Bool by {cases true {true => {exact true},false => {}}}", "unsolved goal"),
    ("theorem t(x:Bool,p:Path(Bool,x,x))->Path(Bool,!(!x),x) by {cases x;refl}", "abstract dependent"),
    ("hit N {zero:N} theorem t(n:N)->N by {cases n;assumption}", "explicit branches"),
    ("hit D {a:D, b:D, p:Path(D,a,b)} def t(x:D)->Bool by {cases x {"
     "a=>{exact true},b=>{exact false},p(i)=>{exact true}}}", "constructor boundary mismatch at i1"),
    ("theorem t : Bool by { decide }", "decide needs an equation"),
    ("opaque b:Bool {true} theorem t:Path(Bool,b,true) by {decide}", "goal: Path(Bool, b, true)"),
    ("theorem t:Path(Bool,true,false) by {intro i; exact true}", "path boundary mismatch at i1"),
    ("theorem t:Path(Bool,true,true) by {intro i; assumption}", "no matching assumption"),
    ("theorem t:Path(Bool,true,true) by {intro i; exact i}", "a dimension is not an ordinary value"),
    ("theorem t : Bool by {symm;exact true}", "expected a path goal"),
    ("theorem t:Path(Bool,true,false) by {symm;refl}", "false != true"),
    ("theorem t:Path(Bool,true,true) by {trans Bool; refl; refl}", "cubical type mismatch"),
    ("theorem t:Path(Bool,true,false) by {trans true;refl;refl}", "true != false"),
    ("theorem t:Path(Bool,true,true) by {funext x;refl}", "funext needs a path of functions"),
    ("theorem t:Path(Bool -> Bool,fn b=>b,fn b=>!b) by {funext x;decide}", "x : Bool = true"),
    ("theorem t(A:Type,B:Type,p:Path(Type,A,B),x:A,y:B)->PathP(p,x,y) by {trans x}", "constant path family"),
    ("theorem t:Bool by {rw true;exact true}", "rw needs a path"),
    ("theorem t(A:Type,x:A,y:A,p:Path(A,x,y))->(b:Bool)->Path(A,if b {x} else {y},y) by {rw p}",
     "goal: (b: Bool) -> Path(A, match b { ... }, y)"),
    ("theorem t(x:Bool,y:Bool,p:Path(Bool,x,y))->Path(Bool,true,false) by {rw p;refl}", "no occurrence"),
    ("theorem t(x:Bool,y:Bool,p:Path(Bool,x,y))->Path(Bool,true,false) by {"
     "rw p via z => Path(Bool,true,true);refl}", "rewrite family does not match"),
    ("theorem t(A:Type,F:A->Type,x:A,y:A,p:Path(A,x,y),v:F(x))->Path(F(x),v,v) by {rw p;refl}",
     "cubical type mismatch"),
    ("theorem t : Bool by {" + "{" * 130 + "exact true" + "}" * 131, "tactic block too deep"),
]


def truth_tables(src, compiler, invoke):
    # All 16 binary operations on Bool. Check the counterexample as well
    # as the verdict for each proposed law.
    bits = (False, True)
    for table in product(bits, repeat=4):
        def op(x, y):
            return table[2 * x + y]

        a, b, c, d = (str(bit).lower() for bit in table)
        prefix = ("def op(x:Bool,y:Bool)->Bool { if x { if y { " + d + " } else { " + c +
                  " } } else { if y { " + b + " } else { " + a + " } } }\n")
        # Rewriting the normalized match must work in either direction,
        # including repeated occurrences and occurrences under a binder.
        src.write_text(prefix + """
theorem forward(x: Bool, y: Bool, p: Path(Bool, x, y))
    -> Path(Bool, op(x, x), op(y, y)) by { rw p; refl }
theorem backward(x: Bool, y: Bool, p: Path(Bool, x, y))
    -> Path(Bool, op(x, x), op(y, y)) by { rw <- p; refl }
theorem left(x: Bool, y: Bool, p: Path(Bool, x, y))
    -> (z: Bool) -> Path(Bool, op(x, z), op(y, z)) by { rw p; decide }
theorem right(x: Bool, y: Bool, p: Path(Bool, x, y))
    -> (z: Bool) -> Path(Bool, op(z, x), op(z, y)) by { rw p; decide }
""")
        invoke(compiler, "check", src)
        for names, sides, law in [
            ("xy", "op(x,y), op(y,x)", lambda x, y: op(x, y) == op(y, x)),
            ("xyz", "op(op(x,y),z), op(x,op(y,z))", lambda x, y, z: op(op(x, y), z) == op(x, op(y, z))),
        ]:
            binders = "".join(f"({name}:Bool) -> " for name in names)
            src.write_text(prefix + f"theorem law : {binders}Path(Bool, {sides}) by {{ decide }}")
            if all(law(*xs) for xs in product(bits, repeat=len(names))):
                invoke(compiler, "check", src)
            else:
                error = invoke(compiler, "check", src, status=1, error="decide could not close").stderr.decode()
                env = dict(re.findall(r"(\w+) : Bool = (true|false)", error))
                for xs in product(bits, repeat=len(names)):
                    if all(env.get(x, str(v).lower()) == str(v).lower() for x, v in zip(names, xs)):
                        assert not law(*xs), (table, names, xs, error)


def run(tmp, compiler, invoke):
    src = tmp / "tactics.jhp"
    src.write_text(VALID)
    invoke(compiler, "check", src)
    for code, message in INVALID:
        src.write_text(code)
        try:
            invoke(compiler, "check", src, status=1, error=message)
        except AssertionError as exc:
            raise AssertionError(code) from exc
    truth_tables(src, compiler, invoke)

    # The same executable follows from the explicit match and its script.
    outputs = []
    for body in ("{ if b {false} else {true} }",
                 "by { cases b {true => {exact false}, false => {exact true}} }"):
        src.write_text(f"def neg(b:Bool) -> Bool {body}\n"
                       "fn main(argc:i64) -> i64 { if neg(argc > 1) {42} else {2} }")
        dest = tmp / "same"
        invoke(compiler, "build", src, "-o", dest)
        outputs.append(dest.read_bytes())
    assert outputs[0] == outputs[1]
    ir = invoke(compiler, "emit-core", Path("tests/tactics.jhp"), output=None).stdout
    assert b"call toggle " in ir and b"call twice " in ir
    assert all(name not in ir for name in (b"move", b"flip", b"transport", b"cancel"))
    print(f"Proof tactics, 32 finite laws, 64 rewrites, runtime erasure and {len(INVALID)} rejections passed")
