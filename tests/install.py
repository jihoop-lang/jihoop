"""Install from the built Pages files in a disposable home, without a network."""

import hashlib
import json
import os
from pathlib import Path
import platform
import subprocess
import tarfile
import tempfile


SITE = Path("out/jihoop-site/dist").resolve()
VERSION = Path("bootstrap/VERSION").read_text().strip()
INSTALL = "curl -fsSL https://jihoop-lang.github.io/jihoop/install.sh | sh"


def check_archives():
    html = (SITE / "index.html").read_text()
    script = (SITE / "install.sh").read_text()
    library = sorted(p for p in Path("lib").rglob("*") if p.suffix in (".jhp", ".jhps"))
    assert json.loads((SITE / "lib.json").read_text()) == {str(p): p.read_text() for p in library}
    assert INSTALL in html.replace("<wbr>", "") and 'href="install.sh"' in html
    assert 'href="downloads/SHA256SUMS"' in html
    sums = []
    for host in ("aarch64-linux", "wasm32-wasi", "x86_64-linux"):
        name = f"jihoop-v{VERSION}-{host}"
        file = SITE / "downloads" / (name + ".tar.gz")
        assert f'href="downloads/{file.name}"' in html
        digest = hashlib.sha256(file.read_bytes()).hexdigest()
        sums.append(f"{digest}  {file.name}\n")
        with tarfile.open(file) as archive:
            for path in [Path("LICENSE"), *Path("docs").rglob("*.md"), *library]:
                assert archive.extractfile(f"{name}/{path}").read() == path.read_bytes(), path
            if host == "wasm32-wasi":
                assert archive.extractfile(f"{name}/bin/jihoop.wasm").read() == (SITE / "jihoop.wasm").read_bytes()
            else:
                assert digest in script
                assert archive.getmember(f"{name}/bin/jihoop").mode == 0o755
    assert (SITE / "downloads/SHA256SUMS").read_text() == "".join(sums)


def install(tmp):
    # Serve the exact command shown on the website, including the pipe to sh.
    home = tmp / "test home"
    home.mkdir()
    fake = tmp / "commands"
    fake.mkdir()
    curl = fake / "curl"
    curl.write_text("""#!/bin/sh
set -eu
if [ "$2" = https://jihoop-lang.github.io/jihoop/install.sh ]; then
    exec cat "$SITE/install.sh"
fi
while [ "$#" -gt 0 ]; do
    case "$1" in
        https://jihoop-lang.github.io/jihoop/downloads/*) name=${1##*/} ;;
        -o) shift; output=$1 ;;
    esac
    shift
done
case ${TRANSFER-ok} in
    fail) exit 22 ;;
    corrupt) echo broken > "$output" ;;
    ok) cp "$SITE/downloads/$name" "$output" ;;
esac
""")
    curl.chmod(0o755)
    uname = fake / "uname"
    uname.write_text('#!/bin/sh\nif [ "$1" = -m ]; then echo "$ARCH"; else echo Linux; fi\n')
    uname.chmod(0o755)
    arch = platform.machine()
    env = {"PATH": f"{fake}:{os.environ['PATH']}", "HOME": str(home), "ARCH": arch, "SITE": str(SITE)}

    def run(*args, fail=False, **settings):
        command = ["sh", SITE / "install.sh", *args] if args else ["sh", "-c", INSTALL]
        proc = subprocess.run(command, env={**env, **settings}, cwd=tmp, capture_output=True, timeout=15)
        assert (proc.returncode != 0) == fail, (command, proc.stdout, proc.stderr)
        return proc

    run(ARCH="unsupported", fail=True)
    run("--prefix", "relative", fail=True)
    assert not list(home.iterdir())
    assert b"PATH" in run().stdout
    link = home / ".local/bin/jihoop"
    assert link.is_symlink()
    binary = link.resolve(strict=True)
    assert binary.is_relative_to(home / ".local/share/jihoop")
    run(TRANSFER="fail")  # An identical installation needs no second archive.
    assert link.resolve() == binary
    other = "aarch64" if arch == "x86_64" else "x86_64"
    # A failed replacement must keep the working link and clean up staging.
    for failure in ("fail", "corrupt"):
        run(ARCH=other, TRANSFER=failure, fail=True)
        assert link.resolve() == binary
        assert list(binary.parents[2].iterdir()) == [binary.parents[1]]

    # Only the installed compiler is on PATH. No checkout, cache or overrides.
    def cli(*args, cwd=home, **settings):
        return subprocess.check_output(["jihoop", *args], cwd=cwd, env={"PATH": str(link.parent), **settings}, timeout=15)

    assert cli("--version") == f"jihoop {VERSION}\n".encode()
    assert cli("doc", "language") == Path("docs/language.md").read_bytes()
    assert cli("doc", "script") == Path("docs/script.md").read_bytes()
    assert cli("doc", "modules") == Path("docs/modules.md").read_bytes()
    assert cli("doc", "math") == Path("docs/math.md").read_bytes()
    assert cli("doc", "cardinal") == Path("docs/cardinal.md").read_bytes()
    assert cli("doc", "geometry") == Path("docs/geometry.md").read_bytes()
    assert cli("doc", "derived") == Path("docs/derived.md").read_bytes()
    assert cli("doc", "releases") == Path("docs/releases.md").read_bytes()
    assert cli("search", "Kleisli").startswith(b"jihoop doc monad ")
    korean = binary.parents[1] / "docs/ko"
    assert cli("doc", "첫 프로그램과 증명", JIHOOP_DOCS=korean) == Path("docs/ko/start.md").read_bytes()
    assert cli("search", "요네다 보조정리", JIHOOP_DOCS=korean).startswith(b"jihoop doc yoneda ")
    # Offline search should find the explanation before the example code.
    for name, query, explanation, translation in (
            ("cardinal", "cardSucc", "Hartogs construction", "하르톡스 구성"),
            ("monad", "unitSquare", "both paths", "두 합성이"),
            ("hit", "tile", "horizontal edges", "가로 두 변"),
            ("nested", "exampleTree", "two children", "자식이 둘")):
        assert cli("doc", name) == Path(f"docs/{name}.md").read_bytes()
        assert cli("doc", name, JIHOOP_DOCS=korean) == Path(f"docs/ko/{name}.md").read_bytes()
        assert explanation.encode() in cli("search", query).splitlines()[1]
        assert translation.encode() in cli("search", query, JIHOOP_DOCS=korean).splitlines()[1]
    # Resolve the newly installed library from outside the checkout.
    for name in ("math.jhp", "native.jhps", "pipeline.jhps", "sales.jhps"):
        (home / name).write_bytes((Path("examples/script") / name).read_bytes())
    assert cli("run", "--offline", "pipeline.jhps") == b"20\n"
    assert cli("run", "--offline", "native.jhps") == b"20\n"
    assert cli("sales.jhps") == "노트, A5  10,500원\n연필  2,400원\n합계  12,900원\n".encode()
    assert cli("-c", 'import "@std/csv.jhps" { csv_parse }; println(csv_parse("a,42")[0][1])') == b"42\n"
    cli("build", "--offline", "pipeline.jhps", "-o", "pipeline")
    assert subprocess.check_output([home / "pipeline"], cwd=home, env={"PATH": ""}) == b"20\n"
    for source in Path("examples/native").glob("*.jhp"):
        (home / source.name).write_bytes(source.read_bytes())
    assert cli("run", "--offline", "-O3", "start.jhp", "--", "answer") == b"answer = 42\n"
    cli("check", "--lib", "--offline", binary.parents[1] / "lib/std/prelude.jhp")
    (home / "result.jhp").write_bytes(Path("examples/result.jhp").read_bytes())
    assert cli("run", "-O3", "--offline", "result.jhp") == (
        b"the answer\ncannot divide by zero\nexpected a digit\n")
    cli("check", "--lib", "--offline", binary.parents[1] / "lib/std/result.jhp")
    (home / "yoneda.jhp").write_bytes(Path("examples/yoneda.jhp").read_bytes())
    assert cli("run", "--offline", "yoneda.jhp").startswith(b"identity    on   off\n")
    (home / "cardinal.jhp").write_bytes(Path("examples/cardinal.jhp").read_bytes())
    assert cli("run", "--offline", "cardinal.jhp", "--", "010", "100", "110").endswith(
        b"diagonal  000\nmissing   111\n")
    cli("check", "--offline", binary.parents[1] / "lib/libmath/cardinal.jhp")
    (home / "groups.jhp").write_bytes(Path("examples/modules/groups.jhp").read_bytes())
    assert cli("run", "--offline", "groups.jhp") == b"1 + 1 = 0\n1 + 1 + 1 = 1\n"
    (home / "root.jhp").write_text('import std\nfn main() { open std.io; println("ok") }')
    assert cli("run", "--offline", "root.jhp") == b"ok\n"
    (home / "scheme.jhp").write_bytes(Path("examples/scheme.jhp").read_bytes())
    assert cli("run", "--offline", "scheme.jhp").endswith(b"(1,1)   {L, R}  (1,1)\n")
    cli("check", "--offline", binary.parents[1] / "lib/libmath/geometry.jhp")
    (home / "derived.jhp").write_bytes(Path("examples/derived.jhp").read_bytes())
    assert cli("run", "--offline", "derived.jhp").endswith(b"2   e             0           0    1\n")
    (home / "shift.jhp").write_bytes(Path("examples/shift.jhp").read_bytes())
    assert b"(1,0)    0      1\n(0,1)    0      0\n" in cli("run", "--offline", "shift.jhp")
    for module in ("derived", "derived/core", "derived/spec"):
        cli("check", "--offline", binary.parents[1] / f"lib/libmath/{module}.jhp")
    cli("init", "hello")
    assert cli("run", "--offline", cwd=home / "hello") == b"Hello, jihoop!\n"
    cli("build", "--offline", "--target", "wasm32", cwd=home / "hello")
    assert (home / "hello/out/hello.wasm").read_bytes().startswith(b"\0asm")

    prefix = tmp / "other prefix"
    run("--prefix", prefix, ARCH=other)
    second = prefix / "bin/jihoop"
    assert f"-{other}-linux" in str(second.resolve(strict=True))
    assert second.read_bytes() != binary.read_bytes()
    run("--prefix", prefix)
    assert second.read_bytes() == binary.read_bytes()
    second.unlink()
    second.write_text("my own command")
    run("--prefix", prefix, fail=True)
    assert second.read_text() == "my own command"
    second.unlink()
    second.symlink_to("unrelated")
    run("--prefix", prefix, fail=True)
    assert os.readlink(second) == "unrelated"


if __name__ == "__main__":
    check_archives()
    with tempfile.TemporaryDirectory(dir="out") as folder:
        install(Path(folder).resolve())
    print("Website archives, Linux installer, failed upgrades and offline project passed")
