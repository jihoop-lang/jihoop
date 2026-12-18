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
        ('pub import "a.jhp" as a', "re-export names"),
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
    installed(root, compiler, invoke)
    print("Module scopes, private fragments, re-exports, identity and installed libraries passed")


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
    extra.write_text('pub import "@application/value.jhp" { VALUE as installed }')
    invoke(compiler, "check", "--offline", status=1, error="missing installed library application",
           env=env, cwd=root)
