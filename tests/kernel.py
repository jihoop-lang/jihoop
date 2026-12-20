"""Checks that exercise conversion, resource accounting and proof replay."""

import re
from pathlib import Path


def levels(src, compiler, invoke):
    prelude = """def ident[A: Type](x: A) -> A { x }
def large[A: Type1](x: A) -> A { x }
opaque family(b: Bool) -> Type { Bool }
opaque bigFamily(b: Bool) -> Type1 { Type }
"""
    # Check both direct inference from the argument and inference from
    # the conclusion of a partially applied lemma.
    cases = [
        ("F: Bool -> Type, b: Bool", "F(b)", 0),
        ("F: Bool -> Type1, b: Bool", "F(b)", 1),
        ("b: Bool", "family(b)", 0),
        ("b: Bool", "bigFamily(b)", 1),
        ("d: Sigma(T: Type, T)", "fst(d)", 0),
        ("d: Sigma(T: Type1, T)", "fst(d)", 1),
        ("d: Sigma(b: Bool, Type)", "snd(d)", 0),
        ("d: Sigma(T: Type, T -> Type), v: fst(d)", "snd(d)(v)", 0),
        ("d: Sigma(T: Type, T -> Type1), v: fst(d)", "snd(d)(v)", 1),
        ("F: (T: Type) -> T -> Type, b: Bool", "F(Bool, b)", 0),
        ("b: Bool", "if b { Bool } else { family(b) }", 0),
        ("b: Bool", "if b { Type } else { bigFamily(b) }", 1),
        ("F: Bool -> Type", "(b: Bool) -> F(b)", 0),
        ("b: Bool", "Sigma(T: Type, T)", 1),
        ("A: Type, B: Type, p: Path(Type, A, B), a: A, b: B", "PathP(p, a, b)", 0),
        ("A: Type1, B: Type1, p: Path(Type1, A, B), a: A, b: B", "PathP(p, a, b)", 1),
    ]
    for ctx, ty, level in cases:
        good, bad = ("ident", "large") if level == 0 else ("large", "ident")
        header = f"({ctx}, x: {ty}) -> {ty}"
        src.write_text(prelude + f"def call{header} {{ {good}(x) }}\n"
                       + f"def goal{header} by {{ apply {good}; exact x }}")
        invoke(compiler, "check", src)
        src.write_text(prelude + f"def wrong{header} {{ {bad}(x) }}")
        invoke(compiler, "check", src, status=1, error="cannot infer type argument")
        src.write_text(prelude + f"def wrong{header} by {{ apply {bad}; exact x }}")
        invoke(compiler, "check", src, status=1, error="cannot infer from goal")

    # Both operands point into the same type graph. The checker must
    # infer the level without unfolding an exponential tree.
    for form in ("{t} -> {t}", "Sigma(x: {t}, {t})", "if b {{ {t} }} else {{ {t} }}"):
        lines = [prelude, "def T0(b: Bool) -> Type { Bool }"]
        for n in range(1, 24):
            body = form.format(t=f"T{n - 1}(b)")
            lines.append(f"def T{n}(b: Bool) -> Type {{ {body} }}")
        lines.append("def nested(b: Bool, x: T23(b)) -> T23(b) { ident(x) }")
        src.write_text("\n".join(lines))
        invoke(compiler, "check", "--cubical-budget", "1000", src)


def polymorphism(src, compiler, invoke):
    # Compare substitution in a symbolic maximum with a numerical oracle.
    # This permutes, merges and shifts parameters before specializing them.
    lines = [
        "def level.{a,b,c} : Type.{max(a+2,b+1,c,4)+1} { Type.{max(4,c,b+1,a+2)} }",
        "def joined.{u,v} : Type.{max(v+3,u+2,4)+1} { level.{v+1,max(u,v)+1,u} }",
    ]
    for u in range(7):
        for v in range(7):
            result = max((v + 1) + 2, max(u, v) + 1 + 1, u, 4)
            lines.append(f"theorem t{u}{v} : Path(Type{result + 1}, joined.{{{u},{v}}}, Type{result}) {{refl}}")
    src.write_text("\n".join(lines))
    invoke(compiler, "check", src)

    prelude = """def keep.{u}[A:Type.{u}](x:A) -> A {x}
opaque mark.{u} : Bool {true}
def plain : Bool {false}
"""
    for code, message in [
        # Check all declarations at arbitrary levels, even if never used.
        ("def bad.{u} : Type.{u} {Bool}", "type mismatch"),
        ("def bad.{u,v}(A:Type.{u}) -> Type.{v} {A}", "type mismatch"),
        ("def bad.{u} : Type.{u} {Type.{u}}", "type mismatch"),
        ("def bad : Type {keep.{0}(Bool)}", "cannot infer type argument"),
        ("def bad : Type {keep.{0}[Type](Bool)}", "type mismatch"),
        ("def same.{u}(A:Type.{u},B:Type.{u}) -> Type.{u} {B} def bad : Type {same(Bool,Type)}",
         "type mismatch"),
        ("def same.{u}[A:Type.{u},B:Type.{u}](x:A) -> A {x} def bad : Bool {same[Bool,Type](true)}",
         "type mismatch"),
        ("def pair.{u,v}[A:Type.{u}](p:Sigma(B:A -> Type.{v}, A)) -> A {snd(p)} "
         "def bad(p:Sigma(B:Bool -> Type1, Type)) -> Bool {pair(p)}", "argument type mismatch"),
        ("def bar.{u,v}[A:Type.{u}](p:A -> Type.{max(u,v)}) -> A -> Type.{max(u,v)} {p} "
         "def bad(p:Bool -> Type1) -> Bool -> Type1 {bar(p)}", "argument type mismatch"),
        ("def bad.{u}(A:Type.{u},x:A) -> A {keep.{0}(x)}", "cannot infer type argument"),
        ("def bad.{u,v}(A:Type.{u},x:A) -> A {keep.{v}(x)}", "cannot infer type argument"),
        ("def bad.{u,v}(A:Type.{u},x:A) -> A by {apply keep.{v}; exact x}", "cannot infer from goal"),
        ("def bad.{u,v}(A:Type.{u},B:Type.{v},e:Equiv(A,B)) -> Type.{v} {Glue(i1,A,B,e)}",
         "Glue endpoints must be in the same universe"),
        ("theorem bad : Path(Bool,mark.{0},mark.{1}) {refl}", "refl endpoints differ"),
        ("theorem bad.{u,v} : Path(Bool,mark.{u},mark.{v}) {refl}", "refl endpoints differ"),
        ("theorem bad.{u} : Path(Bool,mark.{max(u,1)},mark.{u}) {refl}", "refl endpoints differ"),
        ("def bad : Bool {keep.{0,0}(true)}", "wrong number of universe arguments"),
        ("def two.{u,v} : Bool {true} def bad : Bool {two.{0}}", "wrong number of universe arguments"),
        ("def bad : Bool {plain.{0}}", "wrong number of universe arguments"),
        ("def bad : Type {Bool.{0}}", "unexpected universe arguments"),
        ("def bad : Type {Type.{0,1}}", "Type takes one universe level"),
        ("def bad.{u,u} : Bool {true}", "duplicate universe parameter"),
        ("def bad.{" + ",".join(f"u{i}" for i in range(129)) + "} : Bool {true}",
         "too many universe arguments"),
        ("def bad : Type.{" + "max(0," * 129 + "0" + ")" * 129 + "} {Bool}",
         "universe expression too deep"),
        ("def bad.{_} : Bool {true}", "expected a universe parameter name"),
        ("def bad(x:Bool) -> Bool {x.{0}}", "local name cannot take universe arguments"),
        ("def bad(x:Bool) -> Type.{x} {Bool}", "unknown universe parameter x"),
        ("def bad : Type.{u} {Bool}", "unknown universe parameter u"),
        ("def bad : Type.{max(0)} {Bool}", "max requires at least two"),
        ("def bad : Type.{-1} {Bool}", "expected a nonnegative universe level"),
        ("def bad : Type.{9223372036854775807} {Bool}", "universe level overflow"),
        ("def up.{u} : Type.{u+1} {Type.{u}} def bad : Type {up.{9223372036854775807}}",
         "universe level overflow"),
        ("def bad.{u} : Bool {bad.{u+1}}", "recursive cubical declaration"),
        ("hit Bad : Type.{1} {}", "family must end in Type"),
        ("hit X : Type.{0} {} def bad : Type {X.{0}}", "unexpected universe arguments"),
    ]:
        src.write_text(prelude + code)
        invoke(compiler, "check", src, status=1, error=message)


def diagnostics(src, compiler, invoke):
    cases = [
        ("theorem t(x: Bool) -> Path(Bool, if x {true} else {false}, if x {false} else {true}) {refl}",
         "branch false (false != true)"),
        ("type Hue = Red | Blue | Green\ntheorem t(x: Hue) -> Path(Bool, "
         "match x { Red=>true, Blue=>true, Green=>false }, "
         "match x { Green=>true, Blue=>true, Red=>true }) {refl}",
         "branch Green (false != true)"),
        ("theorem t(A:Type, x:A, p:Path(A,x,x)) -> Path(Path(A,x,x), "
         "path i=>hcomp(A,x,j=>{i=i0=>x,i=i1=>p(j)}), "
         "path z=>hcomp(A,x,k=>{z=i0=>p(k),z=i1=>x})) {refl}",
         "body / sides / face i = i1 (p != path k => x)"),
        ("theorem t(f: Bool -> Bool -> Bool) -> Path(Bool -> Bool, "
         "fn a=>f(a,true), fn b=>f(b,b)) {refl}", "body / argument (true != a)"),
        ("theorem t(b: Bool) -> Path(Type, (x:Bool) -> Path(Bool,x,true), "
         "(y:Bool) -> Path(Bool,y,b)) {refl}", "codomain / endpoint i1 (true != b)"),
        ("hit Two { left:Two, right:Two } theorem t(x:Two) -> Path(Bool, "
         "match x { left=>true, right=>false }, match x { left=>true, right=>true }) {refl}",
         "branch right (false != true)"),
        ("theorem t : Path(Sigma(b: Bool, Bool), (true, false), (true, true)) {refl}",
         "second component (false != true)"),
    ]
    for code, expected in cases:
        src.write_text(code)
        error = invoke(compiler, "check", src, status=1, error="refl endpoints differ")
        assert f"first difference at {expected}".encode() in error.stderr, error.stderr
    src.write_text("theorem t : Path(Bool,true,false) {refl}")
    plain = invoke(compiler, "check", src, status=1, error="refl endpoints differ (true != false)")
    assert b"first difference" not in plain.stderr


def check_counts(report):
    rows = report.decode().splitlines()
    assert rows[-1].startswith("cubical total ")
    for key in ("work", "nodes", "equality_hits", "substitution_hits", "replayed"):
        values = [int(re.search(rf" {key}=(\d+)", row)[1]) for row in rows]
        # The kernel creates both interval endpoints before any declaration.
        assert sum(values[:-1]) + (2 if key == "nodes" else 0) == values[-1], (key, values)


def commands(tmp, compiler, invoke):
    src = Path("tests/kernel.jhp")
    stats = ("--cubical-stats", "--cubical-budget", "50000", "--cubical-total", "100000")
    result = invoke(compiler, "check", *stats, src, error="cubical total")
    check_counts(result.stderr)
    assert b"replayed=5" in result.stderr.splitlines()[-1]
    normal = invoke(compiler, "emit-core", src, output=None)
    printed = invoke(compiler, "emit-core", *stats, src, output=None, error="cubical total")
    assert normal.stdout == printed.stdout and printed.stderr == result.stderr
    one, two = tmp / "kernel-plain", tmp / "kernel-counted"
    invoke(compiler, "build", src, "-o", one)
    invoke(compiler, "build", *stats, src, "-o", two, error="cubical total")
    assert one.read_bytes() == two.read_bytes()
    invoke(compiler, "run", *stats, src, status=42, error="cubical total")
    invoke(compiler, "run", src, "--", "--cubical-stats")
    usage = invoke(compiler, "--help", output=None).stdout
    assert all(flag.encode() in usage for flag in stats if flag.startswith("--"))
    # Include a deep chain of dependencies and verify exclusive charges
    # for every counter, including references to already checked theorems.
    src = tmp / "deep.jhp"
    src.write_text("".join(f"def f{i}(x:Bool) -> Bool by {{ apply f{i+1}; exact x }}\n"
                           for i in range(30)) + "def f30(x:Bool) -> Bool { !x }")
    report = invoke(compiler, "check", "--cubical-stats", src, error="cubical total")
    check_counts(report.stderr)
    assert b"replayed=30" in report.stderr.splitlines()[-1]


def budgets(src, compiler, invoke):
    # A dependency is checked while caller is active and reused afterwards.
    src.write_text("""def caller(x: Bool) -> Bool { twice(x) }
def twice(x: Bool) -> Bool { !(!x) }
hit End { point: End, line: Path(End, point, point) }
opaque proof(x: Bool) -> Path(Bool, caller(x), x) by { decide }
fn main() -> i64 { if caller(true) {42} else {0} }
""")

    def profile(*args):
        report = invoke(compiler, "check", "--cubical-stats", *args, src, error="cubical total")
        check_counts(report.stderr)
        rows = re.findall(r"^cubical (\w+) (\w+) work=(\d+) .+:\d+:\d+$", report.stderr.decode(), re.M)
        assert [(phase, name) for phase, name, _ in rows] == [
            ("def", "twice"), ("def", "caller"), ("hit", "End"), ("constructor", "point"),
            ("constructor", "line"), ("opaque", "proof"), ("lower", "caller"),
        ], rows
        costs = [int(cost) for _, _, cost in rows]
        assert min(costs) > 0
        assert f"cubical total work={sum(costs)} nodes=".encode() in report.stderr
        return costs

    costs = profile()
    assert sum(costs) > max(costs)
    assert profile("--cubical-budget", str(max(costs)), "--cubical-total", str(sum(costs))) == costs
    invoke(compiler, "check", "--cubical-budget", str(costs[0] - 1), src,
           status=1, error="cubical normalization budget exceeded in def twice (--cubical-budget ")
    invoke(compiler, "check", "--cubical-total", str(sum(costs) - 1), src,
           status=1, error="cubical normalization budget exceeded in lower caller (--cubical-total ")
    # A parent resumes its remaining budget when a nested check finishes.
    src.write_text("""def outer(x: Bool) -> Bool { !(!(!(!inner(x)))) }
def inner(x: Bool) -> Bool { x }
""")
    lines = invoke(compiler, "check", "--cubical-stats", src, error="cubical total").stderr
    cost = int(re.search(rb"def outer work=(\d+)", lines)[1])
    invoke(compiler, "check", "--cubical-budget", str(cost - 1), src,
           status=1, error="budget exceeded in def outer")
    invoke(compiler, "check", "--cubical-budget", str(cost), src)
    for option in ("--cubical-total", "--cubical-budget"):
        for arg in ("", "0", "-2", "+5", "5x", "9223372036854775808", "9" * 80):
            invoke(compiler, "check", option, arg, src, status=1, error="positive decimal integer")
        invoke(compiler, "check", option, "9223372036854775807", src)
        invoke(compiler, "check", option, "20", option, "30", src, status=2, error="usage:")
        invoke(compiler, "check", src, option, status=2, error="usage:")
    invoke(compiler, "check", "--cubical-stats", "--cubical-stats", src, status=2, error="usage:")
    src.write_text("fn main() {}")
    invoke(compiler, "check", "--cubical-stats", src, error="cubical total work=0 nodes=0")


def universe_boxes(src, compiler, invoke):
    base = (f'include "{Path("tests/kernel.jhp").resolve()}"\n'
            f'import "{Path("tests/modules/paths.jhp").resolve()}" {{ idEquiv }}\n')
    for code, message in [
        ("theorem t : Path(Dial, up(First), Third) {refl}", "Second != Third"),
        ("theorem t : Path(Dial, down(First), Second) {refl}", "Third != Second"),
        ("theorem t : Path(Path(Type,Dial,Dial), rising(rotate), refl(Dial)) {refl}",
         "refl endpoints differ"),
        ("def t : Type {hcomp(Type, Type, i => {})}", "Type1 != Type"),
        ("def t : Type1 {comp(i => Type1, Bool, {})}", "Type != Type1"),
        ("def t : Path(Type,Dial,Dial) {path i=>hcomp(Type,Dial,j=>{i=i1=>Bool})}",
         "composition side disagrees with base"),
        ("def t : Path(Path(Type,Dial,Dial),rising(rotate),rising(rotate)) {"
         "path t=>path i=>hcomp(Type,Dial,j=>{i=i1=>rotate(j),t=i1=>Dial})}",
         "composition sides disagree on overlap"),
        ("theorem t(A:Type, B:Type, p:Path(Type,A,B), x:A) -> "
         "Path(B,transport(rising(p),x),transport(p,x)) {refl}", "refl endpoints differ"),
        ("theorem t : Path(Equiv(Dial,Dial),turn,idEquiv(Dial)) {refl}", "refl endpoints differ"),
    ]:
        src.write_text(base + code)
        invoke(compiler, "check", src, status=1, error=message)


def compiler_source(root):
    entry = (root / "main.jhp").read_text()
    driver = entry.replace('include "driver.jhp"', (root / "driver.jhp").read_text())
    return re.sub(r'^(include|import) "', rf'\1 "{root}/', driver, flags=re.M)


def conversions(tmp, compiler, invoke):
    # A one-entry table forces every different key to evict the previous
    # one. Run the same oracle with the production sizes as a control.
    root = Path("compiler").resolve()
    probe = Path("tests/kernel_terms.jhp").resolve()
    driver = compiler_source(root).replace("fn main(argc:", "fn checker_main(argc:")
    main = tmp / "conversions.jhp"
    checker = tmp / "conversions"
    for tiny in (False, True):
        if tiny:
            for file, constants in [
                ("term", {"EQUALITY_BITS": 0, "SUBSTITUTION_BITS": 0, "SPINE_BITS": 0}),
                ("apply", {"LEVEL_SLOTS": 1}),
            ]:
                original = root / f"cubical/{file}.jhp"
                source = original.read_text()
                for key, value in constants.items():
                    source, count = re.subn(rf"const {key} = [0-9]+", f"const {key} = {value}", source)
                    assert count == 1, key
                replacement = tmp / f"{file}.jhp"
                replacement.write_text(source)
                driver = driver.replace(str(original), str(replacement.resolve()))
        main.write_text(driver + f'\ninclude "{probe}"\n')
        invoke(compiler, "build", main, "-o", checker)
        invoke(checker, output="32400 pairs\n36864 pairs\n36864 pairs\n")
        invoke(checker, "check", "tests/kernel.jhp")
        invoke(checker, "check", "tests/levels.jhp")
        invoke(checker, "check", "tests/levels_bad.jhp", status=1, error="universe argument 2")
        invoke(checker, "check", "tests/kernel_bad.jhp", status=1, error="branch Second (true != false)")


def replay(tmp, src, compiler, invoke):
    # Substitute a faulty elaborator in a throwaway compiler. Corrupt its
    # output *after* a successful draft, without adding a production switch.
    root = Path("compiler").resolve()
    tactic = (root / "cubical/tactic.jhp").read_text()
    altered = tmp / "tactic.jhp"
    altered.write_text(tactic.replace("fn elaborate_script(", "fn draft_script(") + """
fn elaborate_script(q: *Logic, block: *Syntax, wanted: *Term) -> *Syntax {
    let proof = draft_script(q, block, wanted)
    let name = q.k.work.owner
    if spelled(name, "unsolved") { return block }
    if spelled(name, "missing") { return proof_hole(q, block) }
    if spelled(name, "wrong") { return syntax(q.compiler, S_NAME, proof_token(q, name, "Type")) }
    if spelled(name, "changed") { return syntax(q.compiler, S_NAME, proof_token(q, name, "true")) }
    if spelled(name, "badArg") { proof.b = syntax(q.compiler, S_NAME, proof_token(q, name, "Bool")) }
    if spelled(name, "badCase") { proof.b.next = block }
    return proof
}
""")
    main = tmp / "driver.jhp"
    driver = compiler_source(root)
    main.write_text(driver.replace(f'{root}/cubical/tactic.jhp', str(altered.resolve())))
    checker = tmp / "replay"
    invoke(compiler, "build", main, "-o", checker)
    # A different well-typed proof must also supply the returned value.
    src.write_text("def changed : Bool by {exact false}\n"
                   "theorem rebound : Path(Bool, changed, true) {refl}")
    invoke(checker, "check", src, "--cubical-stats", error="replayed=1")
    for code, message in [
        ("def unsolved : Bool by {exact true}", "unresolved tactic"),
        ("def missing : Bool by {exact true}", "unresolved tactic"),
        ("def wrong : Bool by {exact true}", "Type1 != Bool"),
        ("def badArg(f: Bool -> Bool) -> Bool by {apply f; exact true}", "Type != Bool"),
        ("def badCase(b: Bool) -> Bool by {cases b; exact b}", "unresolved tactic"),
    ]:
        src.write_text(code)
        invoke(compiler, "check", src)
        invoke(checker, "check", src, status=1, error=message)


def run(tmp, compiler, invoke):
    src = tmp / "kernel.jhp"
    budgets(src, compiler, invoke)
    commands(tmp, compiler, invoke)
    levels(src, compiler, invoke)
    polymorphism(src, compiler, invoke)
    diagnostics(src, compiler, invoke)
    universe_boxes(src, compiler, invoke)
    conversions(tmp, compiler, invoke)
    replay(tmp, src, compiler, invoke)
    print("Cubical budgets, implicit types, universe parameters, conversion diagnostics, universe boxes and proof replay passed")
