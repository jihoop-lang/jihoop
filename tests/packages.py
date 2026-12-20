"""Exercise the compiler CLI with local projects and disposable Git remotes."""

import os
from pathlib import Path
import shutil
import subprocess


def standalone(tmp, compiler, invoke):
    # Install just the executable, outside the checkout's out/ + lib/ layout.
    root = tmp / "standalone"
    (root / "bin").mkdir(parents=True)
    exe = root / "bin/jihoop"
    shutil.copy(compiler, exe)
    env = {"PATH": ""}
    (root / "answer.jhp").write_text("fn main() -> i64 { 6 * 7 }")
    invoke(exe, "run", "answer.jhp", cwd=root, env=env, status=42)
    invoke(exe, "init", "hello", cwd=root, env=env, output=None)
    app = root / "hello"
    invoke(exe, "check", cwd=app, env=env, status=1, error="JIHOOP_LIB to use @std/io.jhp")
    assert not (app / ".jihoop").exists()
    external = {**env, "JIHOOP_LIB": str(Path("lib").resolve())}
    invoke(exe, "run", "--offline", cwd=app, env=external, output="Hello, jihoop!\n")
    # The next invocation reads the file from disk again.
    (root / "lib/std").mkdir(parents=True)
    io = root / "lib/std/io.jhp"
    io.write_text("pub fn println(s: *u8) { }")
    invoke(exe, "run", "--offline", cwd=app, env=env)
    io.unlink()
    invoke(exe, "check", "--offline", cwd=app, env=env, status=1, error="@std/io.jhp")


def project(tmp, compiler, invoke):
    app = tmp / "hello"
    entry = app / "src/main.jhp"
    manifest = app / "jihoop.jihoop"

    def cli(*args, cwd=app, **kwargs):
        return invoke(compiler, *args, cwd=cwd, **kwargs)

    cli("init", app.name, cwd=tmp, output=f"Created {manifest}\n")
    first = manifest.read_bytes(), entry.read_bytes()
    assert b'package "hello"' in first[0] and b'import "@std/io.jhp" as io' in first[1]
    assert b'entry "src/main.jhp"' in first[0]
    assert (app / ".gitignore").read_text() == "/.jihoop/\n/out/\n"
    cli("init", status=1, error="already exists")
    assert first == (manifest.read_bytes(), entry.read_bytes())
    cli("run", "--offline", cwd=entry.parent, output="Hello, jihoop!\n")
    cli("check")
    assert b"fn main" in cli("emit-core", output=None).stdout
    cli("build", "-O3", cwd=entry.parent)
    invoke(app / "out/hello", output="Hello, jihoop!\n")
    cli("build", "--target", "wasm32")
    assert (app / "out/hello.wasm").read_bytes().startswith(b"\0asm")
    cli("build", "-o", manifest, status=1, error="replace an input")
    assert not (app / "jihoop.lock").exists() and not (app / ".jihoop").exists()

    # Omitting the entry uses the same path as a freshly initialized project.
    manifest.write_text('package "hello" {}\n')
    cli("run", output="Hello, jihoop!\n")

    # Existing files, comments, CRLF and quoted directory names survive edits.
    manifest.unlink()
    entry.write_text("fn main(argc: i64) -> i64 { argc }")
    (app / ".gitignore").write_text("keep me")
    cli("init", output=f"Created {manifest}\n")
    cli("run", "--", "a", "--offline", status=3)
    assert (app / ".gitignore").read_text() == "keep me"
    original = b'// hello\r\npackage "my-app" { entry "src/main.jhp" }\r\n'
    manifest.write_bytes(original)
    lib = app / 'some "quoted" path'
    lib.mkdir()
    (lib / "answer.jhp").write_text("pub fn answer() -> i64 { 42 }")
    cli("add", "my-lib", "--path", lib.name, cwd=entry.parent)
    assert manifest.read_bytes() == original + b'dep my-lib path "some \\"quoted\\" path"\r\n'
    cli("add", "my-lib", "path", lib.name, status=1, error="duplicate dependency")
    cli("add", "bad", "path", "missing", status=1, error="cannot open dependency")
    entry.write_text('import "@my-lib/answer.jhp" { answer }\nfn main() -> i64 { answer() }')
    cli("run", entry, cwd=tmp, status=42)
    (lib / "answer.jhp").write_text("pub fn answer() -> i64 { 21 }")
    cli("run", "--offline", status=21)
    (lib / "answer.wasm32.jhp").write_text("pub fn answer() -> i64 { false }")
    cli("check", "--target", "wasm32", status=1, error="answer.wasm32.jhp:1:")
    cli("fetch", "--offline", cwd=entry.parent)
    cli("remove", "my-lib")
    assert manifest.read_bytes() == original and (lib / "answer.jhp").is_file()
    cli("remove", "my-lib", status=1, error="undeclared dependency")
    cli("check", status=1, error="main.jhp:1:8: error: undeclared dependency my-lib")
    for args in [("add",), ("add", "std", "path", "dir"), ("add", "lib", "git", "x", "tag"),
                 ("remove",), ("fetch", "extra"), ("update", "--offline"), ("init", "a", "b")]:
        cli(*args, status=2, error="usage:")
    for cmd in ["add", "remove", "fetch", "update", "init"]:
        assert b"jihoop " + cmd.encode() in cli(cmd, "--help", output=None).stdout

    # Explicit files use the nearest manifest above the entry, even if cwd
    # contains a different project. Standalone sources can use @std too.
    nested = app / "nested"
    cli("init", "nested", output=f"Created {nested}/jihoop.jihoop\n")
    cli("run", "nested/src/main.jhp", output="Hello, jihoop!\n")
    cli("run", cwd=nested / "src", output="Hello, jihoop!\n")
    standalone = tmp / "standalone.jhp"
    standalone.write_text('import "@std/io.jhp" { println }\nfn main() { println("standalone") }')
    cli("run", standalone, output="standalone\n")
    cli("check", standalone, env={"PATH": "", "JIHOOP_LIB": "missing"},
        status=1, error="JIHOOP_LIB to use @std/io.jhp")
    standalone.write_text('include "@missing/foo.jhp"')
    cli("check", standalone, status=1, error="requires jihoop.jihoop")


def graph(tmp, compiler, invoke):
    app = tmp / "graph"
    lib = app / "lib"
    sub = lib / "sub"
    sub.mkdir(parents=True)
    manifest = app / "jihoop.jihoop"
    source = app / "program.jhp"

    def cli(*args, **kwargs):
        return invoke(compiler, *args, cwd=app, **kwargs)

    # Each package has its own @nums. The same file reached through three
    # different paths must contribute exactly one declaration.
    manifest.write_text('package "demo" { entry "program.jhp" }\n'
                        'dep outer path "lib"\ndep nums path "lib/sub"\n')
    child = lib / "jihoop.jihoop"
    child.write_text('dep nums path "local"')
    (lib / "local").mkdir()
    (lib / "local/a.jhp").write_text("fn a() -> i64 { 20 }")
    (sub / "b.jhp").write_text("fn b() -> i64 { 22 }")
    (lib / "both.jhp").write_text('include "@nums/a.jhp"\ninclude "sub/b.jhp"')
    source.write_text('include "@outer/both.jhp"\ninclude "@nums/b.jhp"\n'
                      'include "./lib/sub/./b.jhp"\nfn main() -> i64 { a() + b() }')
    cli("run", status=42)
    cli("build", "-o", child, status=1, error="replace an input")
    child.write_text('dep back path ".."')
    cli("check", status=1, error="cyclic package dependency outer/back")
    child.write_text("")
    source.write_text('include "@outer/missing.jhp"')
    cli("check", status=1, error="program.jhp:1:9: error: cannot open package file @outer/missing.jhp")
    source.write_text('include "./lib/../program.jhp"')
    cli("check", status=1, error="cyclic source inclusion")
    for path in ("@", "@nums", "@nums/", "@nums/../lib/a.jhp", "@nums//a.jhp", "@nums/.git/HEAD"):
        source.write_text(f'include "{path}"')
        cli("check", status=1, error="expected @name/path")
    for text, diagnostic in [
        ('package "../x" {}', "invalid package name"),
        ('package "x" { entry "/outside" }', "entry path"),
        ('package "x" { entry "a" entry "b" }', "duplicate entry"),
        ('package "x" { bad "x" }', "expected version"),
        ('package "one" {} package "two" {}', "duplicate package"),
        ('dep std path "."', "std is reserved"),
        ('dep a path "lib" dep a path "elsewhere"', "duplicate dependency"),
        (r'dep a path "bad\0path"', "nonempty string"),
        ('dep a git "ext::bad"', "expected an https://"),
        ('dep a git "https://example.invalid/x" branch "--help"', "invalid Git"),
        ('dep a git "https://example.invalid/x" tag "a:b"', "invalid Git"),
        ('dep a git "https://example.invalid/x" rev "abc"', "full lowercase"),
        ('fn main() {}', "expected package or dep"),
    ]:
        manifest.write_text(text)
        rejected = cli("fetch", status=1, error=diagnostic)
        assert b"jihoop.jihoop:1:" in rejected.stderr
    assert not (app / ".jihoop").exists()


def remote(tmp, object_format="sha1"):
    """A real local Git repository. The annotated tag points to a tag object."""
    repo = tmp / "math remote"
    (repo / "src").mkdir(parents=True)
    (repo / "lib").mkdir()
    env = {"PATH": os.environ["PATH"], "GIT_CONFIG_NOSYSTEM": "1",
           "GIT_CONFIG_GLOBAL": os.devnull, "GIT_DEFAULT_HASH": object_format}

    def git(*args):
        cmd = ["git", "-c", "user.name=Test", "-c", "user.email=test@example.invalid", *args]
        return subprocess.run(cmd, cwd=repo, env=env, text=True, check=True,
                              capture_output=True, timeout=10).stdout.strip()

    def commit(value):
        (repo / "lib/value.jhp").write_text(f"fn value() -> i64 {{ {value} }}")
        git("add", ".")
        git("commit", "-qm", f"value {value}")
        return git("rev-parse", "HEAD")

    git("init", "--quiet", "--template=", "-b", "main")
    (repo / "src/answer.jhp").write_text('include "../lib/value.jhp"\nimport "@op/double.jhp" as op\n'
                                       'pub fn answer() -> i64 { op.double(value()) }')
    (repo / "lib/double.jhp").write_text("pub fn double(x: i64) -> i64 { x * 2 }")
    (repo / "jihoop.jihoop").write_text('dep op path "lib"')
    first = commit(21)
    git("tag", "-a", "v1", "-m", "release")
    return repo, env, git, commit, first


def repositories(tmp, compiler, invoke):
    repo, online, git, commit, first = remote(tmp)
    app = tmp / "project with spaces"
    app.mkdir()
    manifest = app / "jihoop.jihoop"
    lock = app / "jihoop.lock"
    cache = app / ".jihoop/deps"
    tag = f'dep math git "{repo.as_uri()}" tag "v1"\n'
    manifest.write_text('package "demo" { entry "main.jhp" }\n' + tag)
    source = app / "main.jhp"
    source.write_text('import "@math/src/answer.jhp" { answer }\nfn main() -> i64 { answer() }')

    def cli(*args, **kwargs):
        return invoke(compiler, *args, cwd=app, **kwargs)

    cli("run", "--offline", env=online, status=1, error="unavailable offline")
    assert not lock.exists() and not cache.exists()
    cli("fetch", status=1, error="requires git on PATH")
    assert not lock.exists() and not list(cache.iterdir())
    cli("run", env=online, status=42, error="fetching math")
    assert (cache / first / ".git/HEAD").read_text().strip() == first
    assert f'pin "math" git "{repo.as_uri()}" tag "v1" commit "{first}"' in lock.read_text()
    original = lock.read_bytes()
    mtime = lock.stat().st_mtime_ns
    cli("check", "--offline")
    cli("fetch")
    cli("build", "--offline", "-o", "app")
    invoke(app / "app", status=42)
    cli("build", "-o", lock, status=1, error="replace an input")
    assert lock.stat().st_mtime_ns == mtime
    second = commit(6)
    git("tag", "-f", "v1")
    cli("run", env=online, status=42)
    # Simulate another checkout with just the old manifest and lock. A moved
    # tag must not change the build or silently replace the lock.
    old_cache = app / "saved"
    cache.rename(old_cache)
    cli("fetch", "--offline", env=online, status=1, error="unavailable offline")
    cli("run", env=online, status=42, error="fetching math")
    assert lock.read_bytes() == original
    cli("update", "math", env=online, error="fetching math")
    assert first not in lock.read_text() and second in lock.read_text()
    cli("run", "--offline", status=12)
    cli("update", env=online, error="fetching math")
    assert {p.name for p in cache.iterdir()} == {first, second}

    # Fresh requests only. Updating one branch leaves the tag and rev alone.
    cli("add", "tip", "git", "../math remote", "branch", "main", env=online, error="fetching tip")
    cli("add", "fixed", "--git", str(repo), "--rev", first)
    third = commit(9)
    cli("update", "tip", env=online, error="fetching tip")
    assert all(commit_id in lock.read_text() for commit_id in (first, second, third))
    # Three versions of a library, each with the same private helpers and
    # public answer function, coexist in a single offline build.
    source.write_text('import "@tip/src/answer.jhp" as tip\n'
                      'import "@math/src/answer.jhp" as tag\n'
                      'import "@fixed/src/answer.jhp" as fixed\n'
                      'fn main() -> i64 { tip.answer() + tag.answer() + fixed.answer() }')
    cli("run", "--offline", status=18 + 12 + 42)
    before = manifest.read_bytes(), lock.read_bytes()
    cli("add", "missing", "git", str(repo), "tag", "absent", env=online,
        status=1, error="cannot fetch Git dependency")
    cli("add", "missing", "git", str(repo), "rev", "a" * 40, env=online,
        status=1, error="cannot fetch Git dependency")
    assert before == (manifest.read_bytes(), lock.read_bytes())
    assert not list(cache.glob("fetch.tmp.*"))
    # Simulate editing the manifest between resolving a tag and saving it.
    tools = tmp / "tools"
    tools.mkdir()
    wrapper = tools / "git"
    wrapper.write_text('#!/bin/sh\nif [ "$3" = ls-remote ]; then echo "// edit" >> jihoop.jihoop; fi\n'
                       'exec "$REAL_GIT" "$@"\n')
    wrapper.chmod(0o700)
    editing = {**online, "PATH": f"{tools}:{online['PATH']}", "REAL_GIT": shutil.which("git")}
    cli("add", "other", "git", str(repo), env=editing, status=1, error="file changed")
    assert manifest.read_bytes() == before[0] + b"// edit\n" and lock.read_bytes() == before[1]
    before = manifest.read_bytes(), lock.read_bytes()
    repo.rename(tmp / "offline")
    cli("update", env=online, status=1, error="cannot fetch Git dependency")
    assert before == (manifest.read_bytes(), lock.read_bytes())
    cli("run", status=18 + 12 + 42)
    cli("remove", "tip")
    assert third not in lock.read_text() and second in lock.read_text() and first in lock.read_text()
    assert (cache / third / "src/answer.jhp").is_file()
    cli("remove", "fixed")
    corrupt = lock.read_text().replace(second, "oops")
    lock.write_text(corrupt)
    cli("fetch", env=online, status=1, error="invalid locked commit")
    assert lock.read_text() == corrupt
    lock.write_bytes(original)
    (cache / first / ".git/HEAD").write_text(second + "\n")
    cli("check", status=1, error="invalid cached checkout")


def shared(tmp, compiler, invoke):
    tmp.mkdir()
    # Exercise 64-digit pins on Git versions that support SHA-256.
    repo, online, _, _, first = remote(tmp, "sha256")
    common = tmp / "common"
    common.mkdir()
    (common / "jihoop.jihoop").write_text(f'dep math git "{repo.as_uri()}"')
    (common / "api.jhp").write_text('pub import "@math/src/answer.jhp" *')
    app = tmp / "app"
    app.mkdir()
    (app / "jihoop.jihoop").write_text(
        f'dep a path "../common"\ndep b path "../common"\ndep c git "{repo.as_uri()}"\n')
    (app / "main.jhp").write_text('import "@b/api.jhp" *\nimport "@c/src/answer.jhp" *\n'
                                 'fn main() -> i64 { answer() }')
    result = invoke(compiler, "fetch", cwd=app, env=online, error="fetching math")
    assert result.stderr.count(b"fetching") == 1
    lock = app / "jihoop.lock"
    assert lock.read_text().count(first) == 3
    invoke(compiler, "remove", "a", cwd=app)
    assert '"b/math"' in lock.read_text() and '"a/math"' not in lock.read_text()
    invoke(compiler, "run", "--offline", "main.jhp", cwd=app, status=42)
    # Local paths and includes in a downloaded package stay inside the checkout.
    checkout = app / ".jihoop/deps" / first
    script = checkout / "src/answer.jhps"
    script.write_text('import "answer.jhp" { answer }\npub fn read() { answer() }')
    command = 'import "@c/src/answer.jhps" { read }; exit(read())'
    invoke(compiler, "run", "--offline", "-c", command, cwd=app, status=42)
    for suffix in ("jhps", "jhp"):
        script.write_text('import "../../outside.' + suffix + '" { outside }\npub fn read() { outside() }')
        invoke(compiler, "check", "--offline", "-c", command, cwd=app,
               status=1, error="inside its Git checkout")
    for code in ('include "../../outside.jhp"', 'import "../../outside.jhp" as outside'):
        (checkout / "src/answer.jhp").write_text(code)
        invoke(compiler, "check", "main.jhp", cwd=app, status=1, error="inside its Git checkout")
    (checkout / "jihoop.jihoop").write_text('dep local path ".."')
    invoke(compiler, "check", "main.jhp", cwd=app, status=1, error="inside its Git checkout")


def run(tmp, compiler, invoke):
    folder = (tmp / "packages").resolve()
    folder.mkdir()
    standalone(folder, compiler, invoke)
    project(folder, compiler, invoke)
    graph(folder, compiler, invoke)
    if shutil.which("git"):
        repositories(folder, compiler, invoke)
        shared(folder / "shared", compiler, invoke)
        print("project commands, package scopes, pinned Git checkouts and offline builds passed")
    else:
        print("project commands and package scopes passed (Git unavailable, skipped Git fixtures)")


def cross(tmp, command, invoke, host, runner, native):
    program = tmp / "program"
    invoke(*command, "build", "examples/packages/src/main.jhp", "-o", program,
           env={"PATH": "", "JIHOOP_LIB": "lib"})
    invoke(*runner, program, output="42\n")
    if host == "wasm32":
        invoke(*command, "init", status=1, error="requires Linux")
    if not shutil.which("git"):
        return
    repo, env, _, _, first = remote(tmp.resolve())
    (tmp / "jihoop.jihoop").write_text(f'dep math git "{repo.as_uri()}" tag "v1"\n')
    entry = tmp / "program.jhp"
    entry.write_text('import "@math/src/answer.jhp" as m\nfn main() -> i64 { m.answer() }')
    if host == "wasm32":
        invoke(*command, "check", entry, status=1, error="unavailable offline")
        invoke(native, "fetch", cwd=tmp, env=env, error="fetching math")
    else:
        invoke(*command, "check", entry, env=env, error="fetching math")
    assert first in (tmp / "jihoop.lock").read_text()
    invoke(*command, "build", "--offline", entry, "-o", program)
    invoke(*runner, program, status=42)
