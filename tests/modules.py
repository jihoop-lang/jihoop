"""Regression tests for module boundaries, re-exports and package resolution."""

import os
from pathlib import Path


def run(tmp, compiler, invoke):
    root = tmp / "scopes"
    root.mkdir()
    source = root / "entry.jhp"

    def check(code, message=None, *args):
        source.write_text(code)
        return invoke(compiler, "check", *args, source, status=int(message is not None), error=message)

    # Before modules these combinations failed with duplicate inverse,
    # identity and product respectively. Exercise the original clients.
    group = 'import "@libmath/algebra/group.jhp" as group\n'
    use = ("theorem left[A: Type](G: group.Group(A), x: A) -> "
           "Path(A, group.mul(G, group.inverse(G, x), x), group.unit(G)) { group.invMul(G, x) }\n")
    for client in ("callback", "constructor_hints", "cubical"):
        check(group + f'include "{Path("tests", client + ".jhp").resolve()}"\n' + use)
    check('import "@std/io.jhp" *\nfn os_status() {} fn main() {}', None, "--target", "wasm32")
    check('import "@libmath/foundations/cubical.jhp" as path\n'
          'theorem back(x: Bool, p: Path(Bool,x,x)) -> Path(Bool,x,x) { path.sym.{0}(p) }')
    (root / "names.jhp").write_text("pub type Bool = identical | refl\npub type Type = value")
    check('import "names.jhp" as n\n'
          'theorem t : Path(n.Bool, n.refl, n.refl) { refl }\ndef first : n.Type { n.value }')

    # Private fragments share a name table with their owner. A public
    # interface may use them but clients cannot import their names.
    part = root / "part.jhp"
    part.write_text("fn helper() -> i64 { n() }")
    first = root / "a.jhp"
    first.write_text('include "part.jhp"\ninclude "./part.jhp"\n'
                     'fn n() -> i64 { 20 }\npub fn get() -> i64 { helper() }\n'
                     'pub struct Item { x: i64 }\npub opaque seal : Bool { true }')
    (root / "b.jhp").write_text("pub fn get() -> i64 { 22 }\n"
                                "pub struct Item { x: i64 }\npub opaque seal : Bool { true }")
    (root / "both.jhp").write_text('import "a.jhp" { get }\nimport "b.jhp" as b\n'
                                   'pub fn sum() -> i64 { get() + b.get() }')
    source.write_text('import "both.jhp" *\nfn helper() {} fn main() -> i64 { sum() }')
    invoke(compiler, "run", source, status=42)

    # An alias changes resolution, not the emitted program. A module
    # containing only re-exports should add no wrapper functions.
    (root / "api.jhp").write_text('pub import "a.jhp" { get as read }')
    direct, indirect = root / "direct", root / "indirect"
    source.write_text('import "a.jhp" { get }\nfn main() -> i64 { get() }')
    invoke(compiler, "build", source, "-o", direct)
    source.write_text('import "api.jhp" as api\nfn main() -> i64 { api.read() }')
    invoke(compiler, "build", source, "-o", indirect)
    assert direct.read_bytes() == indirect.read_bytes()

    # Only the prefix of a qualified value can be shadowed by a local.
    calls = ('import "@std/bytes.jhp" as m\n'
             'fn apply(comptime f: fn(*u8) -> i64) -> i64 { f("ab") }\n'
             'fn main() -> i64 { ')
    for expr, message in [
        ('m.length("ab")', "expected a record"),
        ('apply(m.length)', "expected a concrete function, found m"),
        ('"ab" |> m.length', "expected a function after |> but found m"),
    ]:
        check(calls + 'let length = 0\n' + expr + ' }')
        check(calls + 'let m = 0\n' + expr + ' }', message)

    for code, message in [
        ('import "a.jhp" as a\nfn main() { a.helper() }', "private module name helper"),
        ('import "a.jhp" { helper }', "private module name helper"),
        ('import "a.jhp" { absent }', "module does not export absent"),
        ('import "a.jhp" *\nfn main() { helper() }', "unknown name helper"),
        ('import "both.jhp" as m\nfn main() { m.get() }', "private module name get"),
        ('import "both.jhp" *\nfn main() { get() }', "unknown name get"),
        ('pub import "both.jhp" { get }', "private module name get"),
        ('import "a.jhp" as lib\nimport "b.jhp" as lib', "duplicate declaration of lib"),
        ('import "a.jhp" { get }\nimport "b.jhp" *', "duplicate declaration of get"),
        ('import "a.jhp" as a\nfn a() {}', "duplicate declaration of a"),
        ('import "a.jhp" { get as size_of }', "cannot redefine builtin size_of"),
        ('import "a.jhp" { get as i64 }', "duplicate declaration of i64"),
        ('import "a.jhp"', "expected as NAME"),
        ('import "" as a', "nonempty source path"),
        ('import "a.jhp" as pub', "expected a name in import"),
        ('import "a.jhp" {}', "empty import list"),
        ('import "a.jhp" { get Item }', "expected , or }"),
        ('import "a.jhp" { get as }', "expected a name in import"),
        ('pub include "part.jhp"', "use pub import"),
        ('include "a.jhp"', "cannot include a module"),
        ('import "a.jhp" *\ninclude "part.jhp"', "belongs to a different module"),
        ('import "a.jhp" *\nimport "part.jhp" as p', "cannot import a source fragment"),
        ('import "./entry.jhp" as self', "cyclic source"),
        ('import "@std/io.jhp" { length }', "private module name length"),
        ('import "@std/math/algebra.jhp" *', "standard library file unavailable"),
        ('import "@std/libjihoop.jhp" *', "standard library file unavailable"),
        ('import "@std/option.jhp" as opt\nfn main() { let x = Some(5) }', "unknown name Some"),
    ]:
        check(code, message)

    # Distinct records and sealed terms with the same spelling must not
    # unify. Both paths should be visible when reporting the disagreement.
    base = 'import "a.jhp" as a\nimport "b.jhp" as b\n'
    for code, name in [
        ("fn main() { let v: a.Item = zeroed(b.Item) }", "Item"),
        ("theorem unsound : Path(Bool, a.seal, b.seal) { refl }", "seal"),
    ]:
        result = check(base + code, f"a.jhp::{name}")
        assert f"b.jhp::{name}".encode() in result.stderr
    core = invoke(compiler, "emit-core", "tests/modules.jhp", output=None).stdout
    for module in ("left", "right"):
        assert f"fn tests/modules/{module}.jhp::helper ".encode() in core

    # Code must be checked where it was defined, even if its client
    # supplies a missing name or never calls the faulty function.
    bad = root / "bad.jhp"
    bad.write_text("pub fn unused() { missing() }")
    check('import "bad.jhp" as bad\nfn missing() {} fn main() {}', "bad.jhp:1:19: error: unknown name missing")
    bad.write_text('import "entry.jhp" as e')
    check('import "bad.jhp" as bad', "cyclic source")
    bad.write_text("pub fn main() -> i64 { 42 } pub fn _start() -> i64 { main() }")
    check('import "bad.jhp" *', "missing main function")
    source.write_text('import "bad.jhp" { _start }\nfn main() -> i64 { _start() }')
    invoke(compiler, "run", source, status=42)
    invoke(compiler, "check", "--target", "wasm32", source)

    # A hard link is also the same declaration, including a wildcard
    # re-export. A different file with the same contents is not.
    os.link(first, root / "same.jhp")
    check('import "a.jhp" *\nimport "same.jhp" *\nfn main() { get() }')
    namespaces(root, compiler, invoke, check)
    parameterized(root, compiler, invoke, check)
    installed(root, compiler, invoke)
    print("Module scopes, private fragments, re-exports, identity and installed libraries passed")


def namespaces(root, compiler, invoke, check):
    entry = root / "entry.jhp"
    (root / "units.jhp").write_text('pub import "a.jhp" as a\npub import "b.jhp" as b\n'
                                    'import "both.jhp" as hidden\n')
    (root / "facade.jhp").write_text('pub import "units.jhp" { a as first, b }\n'
                                     'pub import std { option, result as r }\n')
    (root / "outer.jhp").write_text('pub import "facade.jhp" *\n')
    base = 'import "outer.jhp" as x\nimport "units.jhp" as units\n'
    entry.write_text(base + """
import std
import "@std" { option as opt }
import libmath {
    data.nat { Nat, zero }
    foundations.cubical as p,
}
theorem one : Path(Nat, zero, zero) { p.sym.{0}(path i => zero) }
theorem same : Path(Bool, x.first.seal, units.a.seal) { refl }
fn read(x: x.first.Item) -> i64 { x.x }
fn inc(n: i64) -> i64 { n + 1 }
fn main() -> i64 {
    open x { first, b as second }
    var item = zeroed(units.a.Item)
    item.x = first.get()
    let v: std.option.Option(i64) = x.option.Some(read(item)) |> x.option.map(inc)
    let result: x.r.Result(i64, bool) = x.r.Ok(second.get())
    if x.r.is_err(result) { return 1 }
    match v { opt.None => 2, std.option.Some(n) => n + x.b.get() - 1 }
}
""")
    invoke(compiler, "run", entry, status=42)
    invoke(compiler, "check", "--target", "wasm32", entry)
    check("""import std
import libmath
import libjihoop
theorem same : Path(libmath.data.Nat, libmath.data.zero, libmath.data.zero) { refl }
fn main() { std.io.print_int(libjihoop.platform.HOST_TARGET) }
""")
    check("""theorem t : Path(N.Color, N.Red, N.Red) { refl }
def first : N.Nat { N.zero }
def second : N.Nat { open N; zero }
def third : N.Nat { open N { zero as z }; z }
hit Check {
    mk(p: Path(N.Color, N.Red, N.Red),
       q: Path(N.Nat, { open N; zero }, { open N { zero as z }; z })) : Check
}
module N {
    pub type Color = Red | Green
    pub hit Nat { zero: Nat }
}
def c: Check { mk(refl, refl) }
""")
    check("""fn open(x: i64) -> i64 { x }
fn module() -> i64 { let open = open(1); open }
fn main() { module() }
""")
    for text, message in [
        ('fn main() { x.first.helper() }', 'private module name helper'),
        ('fn main() { units.hidden.sum() }', 'private module name hidden'),
        ('fn main() { x.a.get() }', 'module does not export a'),
        ('fn main() { open x.first; open x.b; get() }', 'duplicate declaration of'),
        ('fn main() { open x.first { helper }; helper() }', 'private module name helper'),
        ('fn main() { open x.first {}; get() }', 'empty open list'),
        ('fn main() { open x.first.get; get() }', 'expected a module'),
        ('fn main() { open unknown; get() }', 'unknown module'),
        ('open x.first', 'open belongs inside'),
        ('module X { import std.io }', 'import and include belong at file scope'),
        ('fn main() { if true { open x.b; get() }; get() }', 'unknown name get'),
        ('fn main() { open x.b; other() } fn other() { get() }', 'unknown name get'),
        ('def t : Bool { open x.first; seal } def u : Bool { seal }', 'unknown cubical name seal'),
        ('import std {}', 'empty import group'),
        ('import std { io option }', 'expected comma or newline'),
        ('import std { io as out option }', 'expected comma or newline'),
        ('import std { io { println } option }', 'expected comma or newline'),
        ('import std { io', 'expected a module or }'),
        ('import std.io.', 'expected a name in import'),
    ]:
        check(base + text, message)
    # A local has precedence, an inner block can shadow an open, and an
    # open cannot retroactively change a proof parsed before the statement.
    entry.write_text(base + """
def seal : Bool { true }
theorem binding : Path(Bool, seal, true) {
    let t = seal
    open x.first
    let proof: Path(Bool, t, true) = refl
    proof
}
fn main() -> i64 {
    open x.first { get }
    let n = { open x.b; get() }
    if true { let get = 0; if get != 0 { return 1 } }
    get() + n
}
""")
    invoke(compiler, "run", entry, status=42)


def parameterized(root, compiler, invoke, check):
    stats = invoke(compiler, "check", "--cubical-stats", "examples/modules/groups.jhp",
                   error="cubical total").stderr.decode()
    assert stats.count("cubical theorem GroupTheory::squareUnit ") == 1
    for instance in ("Bits", "Integers"):
        for member in ("square", "squareUnit"):
            assert stats.count(f"cubical specialize {instance}::{member} ") == 1

    # Specialization leaves the same machine program as a direct definition.
    source = root / "entry.jhp"
    direct = "def flip(b: Bool) -> Bool { if b { false } else { true } }"
    instance = """module Select[A: Type](x: A, y: A) {
    pub def flip(b: Bool) -> A { if b { x } else { y } }
    pub theorem law : Path(A, flip(true), x) { refl }
}
module Negate = Select(false, true)"""
    for target in ("x86_64", "aarch64", "wasm32"):
        for opt in ("-O0", "-O3"):
            binaries = []
            for code, prefix in ((direct, ""), (instance, "Negate.")):
                source.write_text(code + "\nfn main() -> i64 { if " + prefix + "flip(false) { 42 } else { 0 } }")
                binary = root / "flip"
                invoke(compiler, "build", opt, "--target", target, source, "-o", binary)
                binaries.append(binary.read_bytes())
            assert binaries[0] == binaries[1], (target, opt)

    template = Path("tests/modules/families.jhp").resolve()
    (root / "exports.jhp").write_text(f'pub import "{template}" as inner\n'
                                      f'pub import "{template}" {{ Choice as Pick }}\n'
                                      'pub module Yes = inner.Choice(true)\n')
    base = 'import "exports.jhp" as e\nimport "exports.jhp" { Pick, Yes }\n'
    check(base + """
module Again = e.Pick(true)
theorem same : Path(Bool, e.Yes.held, Again.held) { refl }
theorem law : Path(Bool, Yes.ident(true), true) by { open e.Yes; apply eq2 }
module Private { pub def ok : Bool { true } }
def test : Bool { Private.ok }
""")
    check(base + """
module Early = Later(Bool, true)
module Later(A: Type, x: A) {
    pub def apply(f: A -> A) -> A { f(x) }
    pub def copy : A { x }
}
theorem ok : Path(Bool, Early.apply(fn b => b), Early.copy) { refl }
module Identity[A: Type] { pub def id(a: A) -> A { a } }
module Boolean = Identity[Bool]()
theorem identity : Path(Bool, Boolean.id(true), true) { refl }
module U.{u}(A: Type.{u}) { pub def keep(x: A) -> A { x } }
module T = U(Type)
theorem large : Path(Type, T.keep(Bool), Bool) { refl }
""")
    patterns = """hit Count { z : Count, s(x: Count): Count }
module Pattern(v: Bool) {
    pub def zero: Count { z }
    pub def succ: Count -> Count { s }
}
module P = Pattern(true)
def isZero(n: Count) -> Bool { match n { P.zero => true, P.succ(k) => false } }
theorem yes: Path(Bool, isZero(z), true) { refl }
"""
    check(patterns)
    check(patterns.replace("Pattern(v:", "Pattern(z:").replace("zero: Count", "zero: Bool"),
          "unexpected constructor zero")
    check("""module U.{u,v}[A: Type.{u}, B: Type.{v}](f: A -> B) {
    pub def app(x: A) -> B { f(x) }
    pub opaque held: Bool { true }
}
def fixed(a: Bool) -> Type { Bool }
module F = U(fixed)
module G = U[Bool, Type](fixed)
theorem a: Path(Type, F.app(false), Bool) { refl }
theorem b: Path(Bool, F.held, G.held) { refl }
""")
    check("""module X.{u}(x: Bool) { pub opaque k: Bool { x } }
module Small = X.{0}(true)
module Large = X.{1}(true)
theorem wrong: Path(Bool, Small.k, Large.k) { refl }
""", "refl endpoints differ")
    for code, message in [
        ('def leak : Bool { Yes.secret }', "module does not export secret"),
        ('def leak : Bool { e.inner.Nested.amount }', "private module name amount"),
        ('def bad : Bool { Pick.elem }', "instantiate parameterized module"),
        ('def bad : Bool { open e.Pick; elem }', "instantiate parameterized module"),
        ('module X = e.Yes(false)', 'expected a parameterized module'),
        ('module X = Pick', 'expected module arguments in parentheses'),
        ('module X = Pick[](true)', 'empty module type argument list'),
        ('module X[] {}', 'empty implicit module parameter list'),
        ('module X[A: Type] {} module Y = X()', 'supply module type arguments'),
        ('module X[A: Type](x: Bool) {} module Y = X(true)', 'cannot infer module argument'),
        ('module X = Pick()', 'missing module argument'),
        ('module X = Pick(true, false)', 'too many module arguments'),
        ('module X = Pick[Bool, Bool](true)', 'too many module arguments'),
        ('module X = Pick[Bool](Bool)', 'cubical type mismatch'),
        ('module X = Pick(undeclared)', 'unknown cubical name'),
        ('module X = Pick(X.elem)', 'recursive module instance'),
        ('module A = Pick(B.elem) module B = Pick(A.elem)', 'recursive module instance'),
        ('module X = Pick.{0,0}(true)', 'wrong number of universe arguments'),
        ('module X(a: Bool, a: Bool) {}', 'duplicate module parameter'),
        ('module X(x: Bool) { pub def leak : Bool { y } }', 'unknown cubical name y'),
        ('module X(x: Bool) { pub def test(x: Bool) -> Bool { x } }', 'duplicate cubical parameter'),
        ('module X(x: Bool) { pub fn f() {} }', 'parameterized module contains'),
        ('module X(x: Bool) { theorem lie : Path(Bool, x, false) { refl } }', 'refl endpoints differ'),
        ('module X(x: Bool) { pub def a : Bool { b } def b : Bool { a } }', 'recursive cubical'),
        ('module X(x: Bool) { pub def x0 : Bool { x }', 'unclosed module body'),
        ('module X(x: Bool) {} def bad : Bool { x }', 'unknown cubical name x'),
        ('theorem bad : Path(Bool, Yes.held, true) { refl }', 'refl endpoints differ'),
        ('theorem bad : Path(Bool, Yes.held, e.inner.Off.held) { refl }', 'refl endpoints differ'),
        ('module X { pub fn main() {} }', 'missing main'),
    ]:
        # Use a standalone file for the entry point test.
        check(code if message == "missing main" else base + code, message)


def installed(root, compiler, invoke):
    # The actual math library works on its own, with no std or runtime
    # sources. Reach the same Nat via a separate dependency alias.
    libs = root / "libs"
    libs.mkdir()
    math = Path("lib/libmath").resolve()
    (libs / "math-only").symlink_to(math, target_is_directory=True)
    env = {"PATH": "", "JIHOOP_LIB": str(libs.resolve())}
    entry = root / "entry.jhp"
    entry.write_text('import "@math-only/data/nat.jhp" as a\n'
                     'theorem zeroId : Path(a.Nat, a.plusNat(a.zero, a.zero), a.zero) { refl }')
    invoke(compiler, "check", "--offline", entry, env=env)
    manifest = root / "jihoop.jihoop"
    manifest.write_text(f'dep libmath path "{math}"')
    entry.write_text(entry.read_text() + '\nimport "@libmath/data.jhp" as b\n'
                     'theorem same : Path(b.Nat, a.zero, b.zero) { refl }')
    invoke(compiler, "check", "--offline", entry, env=env)

    # Installation layout is generic. A declared dependency wins in its
    # own package. Installed code cannot pick up the app's private aliases.
    (libs / "libmath").mkdir()
    (libs / "extra").mkdir()
    (libs / "libmath/value.jhp").write_text("pub const VALUE = 20")
    extra = libs / "extra/api.jhp"
    extra.write_text('pub import "@libmath/value.jhp" { VALUE as installed }')
    (root / "local").mkdir()
    (root / "local/value.jhp").write_text("pub const VALUE = 22")
    manifest.write_text('package "app" { entry "entry.jhp" }\ndep libmath path "local"\n'
                        'dep application path "local"')
    entry.write_text('import "@extra/api.jhp" { installed }\n'
                     'import "@libmath/value.jhp" as m\n'
                     'fn main() -> i64 { installed + m.VALUE }')
    invoke(compiler, "run", "--offline", status=42, env=env, cwd=root)
    # A group resolves only the named files. No root module is needed.
    (root / "local/child").mkdir()
    (root / "local/child/value.jhp").write_text("pub const VALUE = 20")
    entry.write_text('import libmath { value as a, child.value { VALUE as b } }\n'
                     'fn main() -> i64 { a.VALUE + b }')
    invoke(compiler, "run", "--offline", status=42, env=env, cwd=root)
    entry.write_text('import libmath\nimport extra.api\n'
                     'fn main() -> i64 { libmath.value.VALUE + api.installed }')
    invoke(compiler, "check", "--offline", status=1, error="cannot open package file @libmath/mod.jhp",
           env=env, cwd=root)
    (root / "local/mod.jhp").write_text('pub import "value.jhp" as value')
    invoke(compiler, "run", "--offline", status=42, env=env, cwd=root)
    extra.write_text('pub import "@application/value.jhp" { VALUE as installed }')
    invoke(compiler, "check", "--offline", status=1, error="missing installed library application",
           env=env, cwd=root)
