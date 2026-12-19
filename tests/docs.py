"""Exercise the local manual and search on Linux and WASI."""

from pathlib import Path
import re
import shutil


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
    cli("doc", "--update", status=2, error="usage: jihoop doc [NAME]")
    cli("search", status=2, error="usage:")
    cli("search", "   ", status=2, error="usage:")
    cli("search", "absent-query-34567", status=1, error="no matching documents")
    hit = cli("search", "a", "FIRST", "program", output=None).stdout
    assert hit.startswith(b"jihoop doc language ") and b"| ## A first program" in hit
    assert cli("search", "  A First  program ", output=None).stdout == hit
    for query, first in (("Hartogs", "cardinal"), ("Kleisli", "monad"), ("Zariski", "geometry"),
                         ("benchmarks against GCC", "benchmarks"), ("Moore normalization", "derived"),
                         ("quotientJacobian", "differential"), ("hodgeFirstPage", "derham"),
                         ("principalSectionEquiv", "affine"), ("glueUniversal", "gluing"),
                         ("lineSecondPage", "projective"), ("twistOverlapValue", "twists"),
                         ("framedSheafIso", "bundles"),
                         ("optimized C", "benchmarks"), ("π₁(S¹)", "algebra")):
        result = cli("search", query, output=None).stdout.decode()
        assert result.startswith(f"jihoop doc {first} "), result
        assert result.count(f"jihoop doc {first} ") == 1
    assert b"jihoop doc optimization " in cli("search", "-O3", output=None).stdout


def local_manual(tmp, compiler, invoke, runner=()):
    root = (tmp / "standalone compiler").resolve()
    (root / "bin").mkdir(parents=True)
    exe = root / "bin/jihoop"
    shutil.copy(compiler, exe)
    # The project may have its own docs/. Never treat these as the manual.
    project = root / "project"
    source = project / "docs"
    source.mkdir(parents=True)
    index = "# jihoop documentation\n\n- [Alpha](one.md)\n- [Beta](two.md)\n"
    one = "# First\n\nAn example in\nKorean 문서.\n"
    two = "# Second\n\n## Korean 문서\n\nKorean 문서\n"
    (source / "README.md").write_text(index)
    (source / "one.md").write_text(one)
    (source / "two.md").write_text(two)
    curl = root / "curl"
    curl.write_text("#!/bin/sh\n: > called-curl\nexit 1\n")
    curl.chmod(0o700)
    env = {"PATH": str(root), "HOME": str(root), "XDG_CACHE_HOME": str(root / "cache")}
    override = {**env, "JIHOOP_DOCS": str(source)}

    def cli(*args, env=env, **kwargs):
        return invoke(*runner, exe, *args, env=env, cwd=project, **kwargs)

    for cmd in ("doc", "search"):
        help_text = cli(cmd, "--help", output=None).stdout
        assert b"--update" not in help_text and b"curl" not in help_text
    cli("doc", status=1, error="JIHOOP_DOCS")
    cli("search", "Korean", status=1, error="JIHOOP_DOCS")
    cli("doc", "--update", status=2, error="usage:")
    assert not (root / "cache").exists() and not (root / ".cache").exists()
    # An old, valid cache must not silently supply a different version.
    cache = root / "cache/jihoop/docs-v1"
    cache.parent.mkdir(parents=True)
    old = index + "\x1e" + one + "\x1e" + two + "\x1e"
    cache.write_text(old)
    cli("doc", "one", status=1, error="docs/README.md")
    cli("search", "Korean", status=1, error="docs/README.md")
    cli("doc", "one", env=override, output=one)
    shutil.copytree(source, root / "docs")
    (root / "docs/one.md").write_text("# Installed\n")
    cli("doc", "one", output="# Installed\n")
    cli("doc", "one", env=override, output=one)
    cli("doc", env={**env, "JIHOOP_DOCS": "missing"}, status=1, error="missing/README.md")
    hit = cli("search", "Korean", "문서", env=override, output=None).stdout
    assert hit.decode().splitlines() == [
        "jihoop doc two    # Beta", "  3 | ## Korean 문서",
        "jihoop doc one    # Alpha", "  4 | Korean 문서.",
    ]
    hit = cli("search", "example in Korean", env=override, output=None).stdout.decode()
    assert "3 | An example in Korean 문서." in hit
    for bad in [b"", b"<html>", b"# bad\0", b"# bad\x1b", b"# bad\x1e"]:
        (source / "two.md").write_bytes(bad)
        cli("doc", "two", env=override, status=1, error="two.md")
    for invalid in ["../one", "one/other", "one?more", "two", "-one"]:
        (source / "README.md").write_text(index.replace("one.md", invalid + ".md"))
        cli("doc", env=override, status=1, error="documentation index")
    (root / "docs/two.md").unlink()
    cli("doc", output=None)
    cli("doc", "one", output="# Installed\n")
    cli("doc", "two", status=1, error="two.md")
    cli("search", "Korean", status=1, error="two.md")
    assert cache.read_text() == old and not (project / "called-curl").exists()


def run(tmp, compiler, invoke):
    help_text = invoke(compiler, "--help", output=None).stdout
    assert b"jihoop doc " in help_text and b"jihoop search " in help_text
    invoke(compiler, "doc", "language", env={"PATH": ""}, cwd=tmp,
           output=Path("docs/language.md").read_text())
    check_reader([compiler], invoke)
    env = {"PATH": "", "JIHOOP_DOCS": "docs/ko"}
    toc = invoke(compiler, "doc", env=env, output=None).stdout.decode()
    assert toc.startswith("jihoop 문서\n") and "jihoop search 검색어" in toc
    index = Path("docs/ko/README.md").read_text()
    entries = re.findall(r"^- \[(.+?)\]\(([^)]+)\.md\)", index, re.M)
    assert {name for _, name in entries} | {"README"} == {p.stem for p in Path("docs").glob("*.md")}
    for title, name in entries:
        invoke(compiler, "doc", title, env=env, output=Path(f"docs/ko/{name}.md").read_text())
    hit = invoke(compiler, "search", "요네다 보조정리", env=env, output=None).stdout
    assert hit.startswith(b"jihoop doc yoneda ")
    local_manual(tmp, compiler, invoke)
    print("offline documentation, search and local overrides passed")
