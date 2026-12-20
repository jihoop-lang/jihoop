"""Keep published URLs working without adding old chapters to the manual or search index."""

from pathlib import Path
import sys

CHAPTERS = {
    "jihoop-script": ["script"],
    "libmath": "affine algebra bundles cardinal derham derived differential eight geometry gluing "
               "math monad projective quotients twists yoneda".split(),
}


def routes():
    for project, chapters in CHAPTERS.items():
        for chapter in chapters:
            yield project, chapter
    for row in Path("site/legacy-api.txt").read_text().splitlines():
        directory, *modules = row.split()
        project = "libmath" if directory.startswith("libmath") else "jihoop-script"
        for module in modules:
            yield project, f"api/{directory}/{module}"


def redirect(dest, project, path, lang):
    folder = "docs/" + ("ko/" if lang == "ko" else "") + path + "/"
    url = f"https://jihoop-lang.github.io/{project}/{folder}"
    target = dest / folder / "index.html"
    target.parent.mkdir(parents=True, exist_ok=True)
    label = "새 문서 열기" if lang == "ko" else "Open the new documentation"
    with target.open("x") as page:
        page.write(f'''<!doctype html>
<html lang="{lang}">
<meta charset="utf-8">
<title>{label} · {project}</title>
<meta name="robots" content="noindex">
<link rel="canonical" href="{url}">
<script>location.replace("{url}" + location.search + location.hash)</script>
<meta http-equiv="refresh" content="0;url={url}">
<a href="{url}">{label}</a>
</html>
''')


if __name__ == "__main__":
    for project, path in routes():
        for lang in ("en", "ko"):
            redirect(Path(sys.argv[1]), project, path, lang)
