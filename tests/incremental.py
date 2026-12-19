"""Verify cache reuse, invalidation and recovery against a live compiler."""

from contextlib import contextmanager
import os
from pathlib import Path
import select
import signal
import subprocess
import time


@contextmanager
def session(compiler, *args, watch=False, cwd=None):
    option = "--watch" if watch else "--incremental"
    command = compiler if isinstance(compiler, list) else [compiler]
    with subprocess.Popen([*command, "check", option, "--offline", "--cubical-stats", *args],
                          env={**os.environ, "PATH": ""}, stdin=subprocess.PIPE,
                          stderr=subprocess.PIPE, stdout=subprocess.DEVNULL, bufsize=0,
                          start_new_session=True, cwd=cwd) as proc:
        def result(message, *, first=False):
            if message is None:
                assert watch and not select.select([proc.stderr], [], [], 0.1)[0]
                return
            if not watch and not first:
                proc.stdin.write(b"\n")
            deadline = time.monotonic() + 10
            lines = []
            while True:
                left = deadline - time.monotonic()
                assert left > 0 and select.select([proc.stderr], [], [], left)[0], lines
                line = proc.stderr.readline()
                assert line, (proc.poll(), lines)
                lines.append(line.decode())
                if line.startswith(b"jihoop: check "):
                    break
            text = "".join(lines)
            assert message in text, text
            return text

        try:
            yield result
            if not watch:
                proc.stdin.close()
                assert proc.wait(timeout=5) == 0
        finally:
            if proc.poll() is None:
                os.killpg(proc.pid, signal.SIGTERM)
                proc.wait(timeout=5)


def graph(tmp, compiler):
    root = tmp / "changes"
    root.mkdir()
    part = root / "part.jhp"
    part.write_text("def bit : Bool { true }")
    (root / "left.jhp").write_text('include "part.jhp"\npub def left : Bool { bit }')
    right = root / "right.jhp"
    right.write_text('pub def right : Bool { false }')
    api = root / "api.jhp"
    api.write_text('pub import "left.jhp" *\npub import "right.jhp" *')
    entry = root / "entry.jhp"
    entry.write_text('import "api.jhp" as api\ntheorem test : Path(Bool, api.left, true) { refl }')
    with session(compiler, entry, "--target", "wasm32") as check:
        check("4 modules, 0 reused", first=True)
        assert "cubical total work=0 nodes=0 " in check("4 modules, 4 reused")
        entry.write_text(entry.read_text() + "\n")
        text = check("4 modules, 3 reused")
        assert "theorem test" in text and "cubical def " not in text
        # Same length, same modification time. Only this branch and its
        # consumers must be rechecked, even through a wildcard re-export.
        stamp = right.stat()
        right.write_text('pub def right : Bool { true  }')
        os.utime(right, ns=(stamp.st_atime_ns, stamp.st_mtime_ns))
        assert right.stat().st_size == stamp.st_size
        text = check("4 modules, 1 reused")
        assert "def right" in text and "def left" not in text
        part.write_text("def bit : Bool { false }")
        assert "refl endpoints differ" in check("check failed")
        part.write_text("def bit : Bool { true }")
        check("4 modules, 0 reused")
        override = root / "right.wasm32.jhp"
        override.write_text("pub def right : Bool { missing }")
        assert "unknown cubical name missing" in check("check failed")
        override.unlink()
        check("4 modules, 0 reused")
        api.write_text('pub import "entry.jhp" *')
        assert "cyclic source" in check("check failed")
        api.write_text('pub import "left.jhp" *')
        check("3 modules, 0 reused")


def packages(tmp, compiler):
    root = tmp / "redirect"
    root.mkdir()
    for name, bit in [("one", "true"), ("two", "false")]:
        (root / name).mkdir()
        (root / name / "mod.jhp").write_text(f'pub def bit : Bool {{ {bit} }}')
    entry = root / "entry.jhp"
    entry.write_text('import bits\ntheorem checked : Path(Bool, bits.bit, true) { refl }')
    manifest = root / "jihoop.jihoop"
    manifest.write_text('dep bits path "one"')
    with session(compiler, entry) as check:
        check("2 modules, 0 reused", first=True)
        check("2 modules, 2 reused")
        manifest.write_text('dep bits path "two"')
        assert "refl endpoints differ" in check("check failed")
        manifest.write_text('dep bits path "one"')
        check("2 modules, 0 reused")

    # With no explicit path, choose the current manifest's entry each time.
    project = 'package "demo" { entry "entry.jhp" }\ndep bits path "one"'
    manifest.write_text(project)
    (root / "other.jhp").write_text("theorem wrong : Path(Bool, true, false) { refl }")
    lock = root / "jihoop.lock"
    with session(compiler, watch=True, cwd=root) as check:
        check("2 modules, 0 reused")
        manifest.write_text(project.replace("entry.jhp", "other.jhp"))
        assert "other.jhp:" in check("check failed")
        manifest.write_text(project)
        check("2 modules, 0 reused")
        lock.write_text("lock 2")
        assert "expected lock version 1" in check("check failed")
        lock.unlink()
        check("2 modules, 0 reused")


def identity(tmp, compiler):
    root = tmp / "identity"
    root.mkdir()
    left = root / "left.jhp"
    right = root / "right.jhp"
    left.write_text("pub module Box(x: Bool) { pub opaque item: Bool { x } }")
    os.link(left, right)
    entry = root / "entry.jhp"
    entry.write_text("""import "left.jhp" as left
import "right.jhp" as right
module A = left.Box(true)
module B = right.Box(true)
theorem same : Path(Bool, A.item, B.item) { refl }
""")
    with session(compiler, entry) as check:
        check("2 modules, 0 reused", first=True)
        check("2 modules, 2 reused")
        # Same bytes, different declaration identities. Re-resolve both
        # import edges even though the entry file has not been touched.
        right.unlink()
        right.write_bytes(left.read_bytes())
        assert "refl endpoints differ" in check("check failed")
        right.unlink()
        os.link(left, right)
        check("2 modules, 0 reused")
        left.write_text(left.read_text() + "\ntheorem bad : Path(Bool, false, true) { refl }")
        assert "refl endpoints differ" in check("check failed")
        left.write_text(left.read_text().splitlines()[0])
        check("2 modules, 0 reused")


def runtime(tmp, compiler):
    root = tmp / "runtime"
    root.mkdir()
    lib = root / "lib.jhp"
    lib.write_text("""pub module Flag(x: Bool) { pub def value : Bool { x } }
pub module On = Flag(true)
pub fn twice(n: i64) -> i64 { n * 2 }
pub struct Record { item: i64 }
""")
    entry = root / "entry.jhp"
    program = """import "lib.jhp" as lib
import std.option
theorem bit : Path(Bool, lib.On.value, true) { refl }
fn main() -> i64 {
    open option
    var v = zeroed(lib.Record)
    v.item = 21
    if !lib.On.value() { return 0 }
    Some(v.item) |> map(lib.twice) |> value_or(0)
}"""
    entry.write_text(program)
    with session(compiler, entry, "-O3") as check:
        check("3 modules, 0 reused", first=True)
        assert "cubical total work=0 nodes=0 " in check("3 modules, 3 reused")
        entry.write_text(program + "\n")
        assert "theorem bit" in check("3 modules, 2 reused")
        entry.write_text(program.replace("map(lib.twice)", "map(lib.On.value)"))
        assert "callback" in check("check failed")
        entry.write_text(program)
        check("3 modules, 0 reused")
        lib.write_text(lib.read_text().replace("Flag(true)", "Flag(false)"))
        assert "refl endpoints differ" in check("check failed")
        entry.write_text(program.replace("value, true", "value, false"))
        check("3 modules, 0 reused")


def notifications(tmp, compiler):
    root = tmp / "notify"
    root.mkdir()
    entry = root / "entry.jhp"
    entry.write_text('import "lib.jhp" as lib\ntheorem test : Path(Bool, lib.bit, true) { refl }')
    lib = root / "lib.jhp"
    lib.write_text("pub def bit : Bool { true }")
    with session(compiler, entry, watch=True) as check:
        check("2 modules, 0 reused")
        entry.write_text(entry.read_text() + "\n")
        check("2 modules, 1 reused")
        # Simulate an editor's atomic save, then recover in the same session.
        replacement = root / "temp"
        replacement.write_text("pub def bit : Bool { false }")
        replacement.replace(lib)
        assert "refl endpoints differ" in check("check failed")
        (root / "unrelated.jhp").write_text("fn unrelated() {}")
        check(None)
        lib.write_text("pub def bit : Bool { true }")
        check("2 modules, 0 reused")
        lib.unlink()
        assert "cannot open source" in check("check failed")
        # Filtering after an error also works for a nonstandard suffix.
        original = root / "source" / "original.inc"
        original.parent.mkdir()
        original.write_text("pub def bit : Bool { true }")
        lib.symlink_to(original.relative_to(root))
        check("2 modules, 0 reused")
        original.write_text("pub def bit : Bool { false }")
        assert "refl endpoints differ" in check("check failed")
        original.write_text("pub def bit : Bool { true }")
        check("2 modules, 0 reused")

    # A missing dependency can be restored by moving an entire tree in.
    (root / "jihoop.jihoop").write_text('dep bits path "local"')
    entry.write_text('import bits\ntheorem t : Path(Bool, bits.bit, true) { refl }')
    package = tmp / "ready"
    package.mkdir()
    (package / "mod.jhp").write_text("pub def bit : Bool { true }")
    with session(compiler, entry, watch=True) as check:
        assert "cannot open dependency directory" in check("check failed")
        package.rename(root / "local")
        check("2 modules, 0 reused")


def run(tmp, compiler, invoke):
    graph(tmp, compiler)
    packages(tmp, compiler)
    identity(tmp, compiler)
    runtime(tmp, compiler)
    notifications(tmp, compiler)
    for options in [("run", "--incremental"), ("check", "--watch", "--incremental")]:
        invoke(compiler, *options, "tests/modules.jhp", status=2, error="usage:")
    print("Incremental proof and signature reuse, invalidation, live edits and recovery passed")
