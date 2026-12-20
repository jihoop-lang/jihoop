"""Validate the complete static site under its GitHub Pages project path."""
from html import unescape
from html.parser import HTMLParser
import json
from pathlib import Path
import re
from urllib.parse import parse_qs, unquote, urljoin, urlsplit

SITE = Path("out/jihoop-site/dist")
BASE = "https://jihoop-lang.github.io/jihoop/"
REPO = "https://github.com/jihoop-lang/jihoop/"
EXAMPLES = json.loads((SITE / "examples.json").read_text())


def example_path(name):
    return f"examples/{name}.jhp"


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.url = urljoin(BASE, path.relative_to(SITE).as_posix()[:-len("index.html")])
        self.ids = set()
        self.links = []
        self.headings = []
        self.lines = []
        self.alternate = None
        self.source = None
        self.lang = None
        html = path.read_text()
        self.feed(html)
        self.close()
        if self.source and self.source.startswith("lib/"):
            module_path = "@" + self.source.removeprefix("lib/")
            assert f"<title>{module_path} · jihoop</title>" in html, self.url
            assert f'import "{module_path}" *\n' in unescape(html), self.url
            # Re-exports can expose a namespace, a whole interface or a
            # selection spanning several lines. Preserve that distinction.
            source = Path(self.source).read_text()
            exports = re.findall(r'^pub import "[^"]+" (as \w+|\*|\{[^}]+\})', source, re.M)
            for names in exports:
                selection = " ".join(names.split())
                assert f"<code>{selection}</code>" in html, (self.url, selection)
        assert "{{" not in re.sub(r"<(code|pre)>.*?</\1>", "", html, flags=re.S), path
        assert "katex.min.js" not in html and "katex-error" not in html, path
        self.formulas = [unescape(s) for s in re.findall(
            r'<annotation encoding="application/x-tex">([^<]*)</annotation>', html)]
        assert len(self.formulas) == html.count('class="folio-math"'), path
        assert 'class="folio-diagram"' not in html and 'data-lang="diagram"' not in html, path

    def handle_starttag(self, tag, pairs):
        a = dict(pairs)
        if "id" in a:
            assert a["id"] not in self.ids, (self.url, a["id"])
            self.ids.add(a["id"])
        if tag == "html":
            self.lang = a["lang"]
        if tag == "body":
            self.source = a.get("data-page")
        if self.source and re.fullmatch("h[1-6]", tag):
            self.headings.append(a["id"])
        if a.get("class") == "folio-locale":
            self.alternate = (a["hreflang"], urljoin(self.url, a["href"]), a["data-sections"].split())
        if a.get("class") == "folio-source":
            self.lines.append(a["href"])
        for attr in ("src", "href", "data-ko-href"):
            if attr in a:
                self.links.append(urljoin(self.url, a[attr]))
        if tag == "button" and "data-file" in a or tag == "option" and a.get("value"):
            assert example_path(a.get("data-file") or a["value"]) in EXAMPLES, a


def verify_link(origin, url, pages):
    parsed = urlsplit(url)
    if url.startswith((REPO + "tree/main/", REPO + "blob/main/")):
        src = Path(unquote(parsed.path.split("/main/", 1)[1]))
        assert src.is_dir() if "/tree/main/" in url else src.is_file(), (origin, url)
        return
    if parsed.netloc != urlsplit(BASE).netloc:
        assert parsed.scheme == "https", (origin, url)
        return
    if url == "https://jihoop-lang.github.io/" or url.startswith(
            ("https://jihoop-lang.github.io/jihoop-script/", "https://jihoop-lang.github.io/libmath/")):
        return
    assert url.startswith(BASE), (origin, url)
    target = url.split("#", 1)[0].split("?", 1)[0]
    if target not in pages:
        assert (SITE / unquote(target[len(BASE):])).is_file(), (origin, url)
        return
    if parsed.fragment:
        assert unquote(parsed.fragment) in pages[target].ids, (origin, url)
    for name in parse_qs(parsed.query).get("example", []):
        assert example_path(name) in EXAMPLES, (origin, url)


def verify_language(pages, language, folder, sources, modules):
    base = BASE + folder
    all_headings = set()
    for src in [*sources, *modules]:
        if src in modules:
            slug = "api/" + src.relative_to("lib").with_suffix("").as_posix() + "/"
            name = src.as_posix()
        else:
            slug = "" if src.name == "README.md" else src.stem + "/"
            name = src.name
        page = pages[base + slug]
        assert page.lang == language and page.source == name, page.url
        assert REPO + "blob/main/" + src.as_posix() in page.links, (page.url, src)
        if src in modules:
            # Source links include the line of each declaration, including
            # indented HITs inside mutual blocks. Lambdas are not declarations.
            assert page.lines == modules[src], (page.url, page.lines, modules[src])
        lang, url, sections = page.alternate
        other = pages[url]
        assert other.lang == lang != language and other.source == name, page.url
        assert sections == other.headings and len(sections) == len(page.headings), page.url
        assert page.formulas == other.formulas, page.url
        all_headings.update(page.url + "#" + h for h in page.headings)
    index = json.loads((SITE / folder / "search.json").read_text())
    found = {urljoin(base, e["url"]) for e in index}
    assert found == all_headings and len(index) == len(found), found ^ all_headings
    assert any(e["heading"] == "@std/option.jhp" for e in index)
    assert not any(e["heading"].startswith(("@libmath/", "@std/script")) for e in index)
    assert not any(e["heading"] == "write_decimal" for e in index)
    for chapter, name in (("start", "tick"), ("kernel", "refl"), ("modules", "open")):
        assert any(e["url"].startswith(chapter + "/#") and f"`{name}`" in e["text"] for e in index), (base, chapter)
    print(language, len(index), "search targets and", len(sources), "chapters passed")


def main():
    modules = {}
    for path in sorted(Path("lib").rglob("*.jhp")):
        modules[path] = []
        mutual = False
        for row, line in enumerate(path.read_text().splitlines(), 1):
            if line.startswith("pub mutual "):
                mutual = True
            if line.startswith("}"):
                mutual = False
            if re.match(r"^pub (?:def|fn|const|type|struct|opaque|theorem|hit) ", line) or (
                    mutual and line.lstrip().startswith("hit ")):
                modules[path].append(f"{REPO}blob/main/{path}#L{row}")
    pages = {}
    redirects = set()
    for path in SITE.rglob("index.html"):
        page = Page(path)
        if page.links and 'name="robots" content="noindex"' in path.read_text():
            assert len(set(page.links)) == 1
            url = page.links[0]
            assert url.startswith(("https://jihoop-lang.github.io/jihoop-script/",
                                   "https://jihoop-lang.github.io/libmath/"))
            assert url.endswith(path.parent.relative_to(SITE).as_posix() + "/")
            redirects.add(page.url)
        else:
            pages[page.url] = page
    for folder in ("docs/", "docs/ko/"):
        for slug in ("script", "math", "api/libmath/category/yoneda", "api/std/script"):
            assert BASE + folder + slug + "/" in redirects
    print(len(redirects), "moved documentation URLs passed")
    links = 0
    counts = []
    for page in pages.values():
        for url in page.links:
            verify_link(page.url, url, pages)
            links += 1
    for css in SITE.rglob("*.css"):
        for asset in re.findall(r"""url\(["']?([^"')]+)""", css.read_text()):
            if not asset.startswith("data:"):
                assert (css.parent / asset).is_file(), (css, asset)
    for lang, path in (("en", "docs/"), ("ko", "docs/ko/")):
        sources = sorted(Path(path).glob("*.md"))
        counts.append({p.name for p in sources})
        verify_language(pages, lang, path, sources, modules)
    assert counts[0] == counts[1] and len(pages) == 2 * (len(counts[0]) + len(modules)) + 1
    math = sum(len(p.formulas) for p in pages.values())
    assert math > 0
    print(len(pages), "pages,", links, "links,", math, "formulas,", len(modules),
          "modules and", sum(map(len, modules.values())), "declarations passed")


if __name__ == "__main__":
    main()
