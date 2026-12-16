"""Exercise the terminal reader and its cache without network access."""

from pathlib import Path
import re
import shutil
import sys


def check_reader(command, invoke):
    # Linux can point at an explicit checkout. WASI reads docs/ under fd 3.
    env = {"PATH": "", "JIHOOP_DOCS": "docs"}

    def cli(*args, **kwargs):
        return invoke(*command, *args, env=env, **kwargs)

    toc = cli("doc", output=None).stdout.decode()
    index = Path("docs/README.md").read_text()
    entries = re.findall(r"^- \[(.+?)\]\(([^)]+)\.md\)", index, re.M)
    assert {name for _, name in entries} | {"README"} == {p.stem for p in Path("docs").glob("*.md")}
    rows = [line.split(maxsplit=1) for line in toc.splitlines() if line.startswith("  ")]
    assert rows == [[name, title] for title, name in entries]
    assert "jihoop doc NAME" in toc and "jihoop search" in toc
    cli("doc", "README", output=index)
    for title, name in entries:
        cli("doc", name, output=Path(f"docs/{name}.md").read_text())
    cli("doc", "Language guide", output=Path("docs/language.md").read_text())
    cli("doc", "TACTICS.md", output=Path("docs/tactics.md").read_text())
    cli("doc", "../README", status=1, error="unknown document")
    cli("doc", "missing", status=1, error="jihoop doc")
    cli("doc", "one", "two", status=2, error="usage:")
    cli("doc", "-o", status=2, error="usage:")
    cli("search", status=2, error="usage:")
    cli("search", "   ", status=2, error="usage:")
    cli("search", "absent-query-34567", status=1, error="no matching documents")
    hit = cli("search", "a", "FIRST", "program", output=None).stdout
    assert hit.startswith(b"jihoop doc language ") and b"| ## A first program" in hit
    assert cli("search", "  A First  program ", output=None).stdout == hit
    for query, first in (("Kleisli", "monad"), ("benchmarks against GCC", "benchmarks"),
                         ("optimized C", "benchmarks"), ("π₁(S¹)", "algebra")):
        result = cli("search", query, output=None).stdout.decode()
        assert result.startswith(f"jihoop doc {first} "), result
        assert result.count(f"jihoop doc {first} ") == 1
    assert b"jihoop doc optimization " in cli("search", "-O3", output=None).stdout


def downloads(tmp, compiler, invoke, runner=()):
    # Copy just the compiler outside the checkout layout. The fake curl only
    # serves our two-page fixture, including its original UTF-8 and wrapping.
    root = (tmp / "standalone compiler").resolve()
    (root / "bin").mkdir(parents=True)
    exe = root / "bin/jihoop"
    shutil.copy(compiler, exe)
    source = root / "local manual"
    source.mkdir()
    index = "# jihoop documentation\n\n- [Alpha](one.md)\n- [Beta](two.md)\n"
    one = "# First\n\nAn example in\nKorean 문서.\n"
    two = "# Second\n\n## Korean 문서\n\nKorean 문서\n"
    (source / "README.md").write_text(index)
    (source / "one.md").write_text(one)
    (source / "two.md").write_text(two)
    curl = root / "curl"
    curl.write_text(f"#!{sys.executable}\n" + r'''
from pathlib import Path
import sys

args = sys.argv[1:]
assert args[0] == "-q" and "--fail-early" in args
separator = args[args.index("--write-out") + 1].encode()
base = "https://raw.githubusercontent.com/jihoop-lang/jihoop/main/docs/"
for url in args[args.index("--write-out") + 2:]:
    assert url.startswith(base)
    name = url[len(base):]
    assert name in ("README.md", "one.md", "two.md")
    with open("requests", "a") as log:
        print(name, file=log)
    data = Path("local manual", name).read_bytes()
    if data == b"offline":
        sys.exit(22)
    sys.stdout.buffer.write(data + separator)
''')
    curl.chmod(0o700)
    home = {"HOME": str(root), "PATH": ""}
    offline = {**home, "XDG_CACHE_HOME": str(root / "nested/cache dir")}
    online = {**offline, "PATH": str(root)}
    cache = Path(offline["XDG_CACHE_HOME"]) / "jihoop/docs-v1"

    def cli(*args, env=offline, **kwargs):
        return invoke(*runner, exe, *args, env=env, cwd=root, **kwargs)

    for cmd in ("doc", "search"):
        cli(cmd, "--help", output=None)
    cli("doc", status=1, error="requires curl")
    assert not cache.exists()
    hit = cli("search", "Korean", "문서", env=online, output=None, error="downloading").stdout
    assert hit.decode().splitlines() == [
        "jihoop doc two    # Beta", "  3 | ## Korean 문서",
        "jihoop doc one    # Alpha", "  4 | Korean 문서.",
    ]
    assert (root / "requests").read_text().splitlines() == ["README.md", "one.md", "two.md"]
    assert cache.is_file() and cache.stat().st_mode & 0o177 == 0
    assert not (root / ".cache").exists()
    cli("doc", "one", output=one)
    cli("doc", "two", output=two)
    hit = cli("search", "example in Korean", output=None).stdout.decode()
    assert "3 | An example in Korean 문서." in hit
    old = cache.read_bytes()
    (source / "one.md").write_text("# Revised\n")
    for bad in [b"offline", b"", b"<html>", b"# bad\0", b"# bad\x1b", b"# bad\x1e"]:
        (source / "two.md").write_bytes(bad)
        cli("doc", "--update", env=online, status=1, error="cannot cache")
        assert cache.read_bytes() == old and list(cache.parent.iterdir()) == [cache]
        cli("doc", "one", output=one)
    (source / "two.md").write_text(two)
    for invalid in ["../one", "one/other", "one?more", "two", "-one"]:
        (source / "README.md").write_text(index.replace("one.md", invalid + ".md"))
        cli("doc", "--update", env=online, status=1, error="cannot cache")
        assert cache.read_bytes() == old
    (source / "README.md").write_text(index)
    cli("doc", "--update", env=online, output=None, error="downloading")
    cli("doc", "one", output="# Revised\n")
    cache.write_bytes(old[:-1])
    cli("doc", "one", env=online, output="# Revised\n", error="downloading")
    cli("doc", env={**home, "PATH": str(root)}, output=None, error="downloading")
    cli("doc", "two", env=home, output=two)
    (source / "one.md").write_text(one)
    cli("doc", "one", env={**offline, "JIHOOP_DOCS": str(source)}, output=one)
    (root / "docs").symlink_to(source, target_is_directory=True)
    cli("doc", "one", output=one)
    (source / "two.md").unlink()
    cli("doc", output=None)
    cli("doc", "one", output=one)
    cli("doc", "two", status=1, error="two.md")


def run(tmp, compiler, invoke):
    help_text = invoke(compiler, "--help", output=None).stdout
    assert b"jihoop doc " in help_text and b"jihoop search " in help_text
    invoke(compiler, "doc", "language", env={"PATH": ""}, cwd=tmp,
           output=Path("docs/language.md").read_text())
    check_reader([compiler], invoke)
    downloads(tmp, compiler, invoke)
    print("documentation, search, offline cache and atomic refresh passed")
