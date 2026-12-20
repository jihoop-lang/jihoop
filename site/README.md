# jihoop website

The [public website](https://jihoop-lang.github.io/jihoop/) includes the
[English manual](https://jihoop-lang.github.io/jihoop/docs/), the
[Korean manual](https://jihoop-lang.github.io/jihoop/docs/ko/), the
playground and the downloadable compiler. [Folio](https://github.com/jihoop-lang/folio),
a static site generator written in jihoop, builds the homepage, both manuals,
the library reference and the search indexes.

## Build and preview

In the repository root on Linux x86-64 or AArch64, use Git, GNU tar,
gzip and a current Node.js. The first build fetches Folio and a
historical library for the package tutorial. The site uses bundled fonts,
scripts and KaTeX, so the build needs no npm install. The compiler runs
[assets.jhps](assets.jhps) to generate the installer and playground
inputs. The separate validation and local preview commands use Python 3.

```sh
./site/build
python3 -B tests/site.py
python3 -B tests/install.py
node tests/playground.mjs
python3 -m http.server --bind 127.0.0.1 --directory out/jihoop-site/dist 4177
```

Open [the preview](http://127.0.0.1:4177/). Rerun `./site/build` after edits.
Serve the entire `out/jihoop-site/dist/` directory over HTTP so the browser
can load the compiler and worker. The [Pages workflow](../.github/workflows/pages.yml)
tests and publishes this directory on changes to its inputs on `main`.
Keep asset and worker URLs relative for the `/jihoop/` prefix.

The [builder](builder/) pins a commit of Folio 0.1.0. The build compiles
Folio with jihoop 0.9.0 and uses Folio's bundled runtime. To test
a sibling checkout, run `FOLIO_DIR=../folio ./site/build`. After publishing
Folio, run the following commands and commit the updated
[lock file](builder/jihoop.lock) with the site changes.

```sh
(cd site/builder && ../../out/jihoop update folio)
./site/build
```

## Write a chapter

- Add matching files in [docs](../docs/) and [docs/ko](../docs/ko/).
  Start with one `# Title`. List the files under `## Group` headings in
  each `README.md` using `- [Title](name.md)` for the sidebar, reading
  order and `jihoop doc`. Keep sections in the same order for the language
  switch. Link to other chapters with `[text](name.md#section)`.
- Use `$…$` for inline LaTeX and `$$` on separate lines for display math.
  The build checks the expressions with KaTeX and emits HTML and MathML.
  Text, math, code and navigation remain available without JavaScript.
- Put a short explanation with the searchable name on one line before
  the example so `jihoop search` can show it in the offline reader.
- Mark self-contained examples with `jihoop run` for programs and
  `jihoop check` for proofs. Keep code and math identical in both languages.
  Use `jihoop run project=local` or `project=release` for the two package
  lessons. Their additional files come from `projects.json`.
- [script.js](script.js) enables editing, highlighting and execution of
  `jhps` blocks before Folio sets up the editors. The Script chapter and
  the browser worker share [expected outputs](../tests/script_examples.json)
  with the command-line tests. Update them when adding a Script example.
- Change [folio.toml](folio.toml), the [layouts](layouts/) or the
  [public assets](public/) for site-wide changes. Folio generates the API
  directory from [lib](../lib/) and appends it to each `api.md`. Search
  loads the current language's index on demand with `/` or Ctrl+K.

The [site test](../tests/site.py) checks internal links, translated
anchors, math, library source locations and search coverage. The
[worker test](../tests/playground.mjs) compares the rendered examples to
the Markdown, runs them through the WebAssembly compiler and checks their
output. The homepage and documentation share a browser worker with an
in-memory filesystem, a ten-second timeout and a 64 KiB output limit.
Ctrl+Enter or Cmd+Enter runs or checks the current example.

The homepage accepts arguments and standard input for `.jhps` examples.
Each example keeps its own draft in the page until reset or reload.
[worker.jhps](worker.jhps) adapts the staged Folio worker to forward those
values to the compiled program. It checks each replacement against the
pinned runtime. When changing the Folio revision, rerun the worker test
and the browser checks below.

## Optional browser test

With the preview running, exercise editing, search, language switching,
mobile navigation and reading without JavaScript in Chrome. In another
terminal, install Playwright Core under the ignored `out/` directory.

```sh
npm install --prefix out/browser --no-save playwright-core@1.66.0
NODE_PATH="$PWD/out/browser/node_modules" node tests/browser.mjs
```

Set `CHROME` to the executable path for another Chromium browser. Set
`BASE=https://jihoop-lang.github.io/jihoop/` to check the published site.

## Installation files

The build compiles all three hosts with `-O3` and packages each compiler
with `lib/`, both manuals and the license in `downloads/`. It checks the
compiler version against `bootstrap/VERSION`, normalizes archive metadata
and writes `downloads/SHA256SUMS`. The generated `install.sh` contains the
Linux digests. The [source template](install.sh) needs the build step.

The command shown on the page and the installer use the public HTTPS site.
The [installation test](../tests/install.py) substitutes a local `curl` that
reads the built files. It checks both architectures, the installed manuals,
an offline starter project, failed updates and unrelated files in `bin/`.

## Credits

Space Grotesk, JetBrains Mono and Inter are bundled under their respective
Open Font Licenses in [public/assets](public/assets/).
The [meadow illustration](public/assets/meadow.webp)
was generated with the built-in imagegen tool using the following prompt.

> Use case: illustration-story
> Asset type: wide 3:1 panoramic pixel art background illustration for a programming language homepage, full bleed to the edges. Landscape panorama ideally 3:1. Artwork ONLY, no typography.
> An extraordinarily charming and beautifully art directed handcrafted 16-bit indie game pixel art panorama of an alpine meadow on a warm clear spring day. On the RIGHT side at x=75%, a wonderfully cute BIG chubby snow white rabbit with tall upright ears, pink inner ears, tiny black eyes, blush, wearing a bright vermilion red scarf fluttering to the right, sitting in the grass in 3/4 left profile happily typing at a little beige vintage 1980s all-in-one desktop CRT computer and keyboard to its left. Computer screen is dark teal with a small mint pixel >_ terminal prompt facing the rabbit. Clean appealing readable sprites with bold dark navy pixel contours. Rabbit and retro computer together are THE focal point and occupy the right middle third. Bunny ears reach y=28% and paws at y=76%. Do not crop them.
> Behind them, layers of gorgeous turquoise, sage and forest teal mountains and pine forests, tall dark pine silhouettes framing the very RIGHT edge, a few fluffy ivory pixel clouds with peach shadows, some little white and yellow daisies, a few tiny red flowers in the grassy hill, exquisite sunlit detail. An airy friendly, joyful scene.
> COMPOSITION CRITICAL: Left HALF of the panorama must be very empty pale warm ivory #fff8e8 flat SKY almost all the way down for text to be overlaid later. All mountains, scenery, trees, clouds and subjects are clustered right. Silhouettes of mountains step down to the lower left as they recede, fading to pale seafoam. Very low grassy meadow edge sweeps across the full bottom edge, on the left it occupies ONLY the bottom 8 percent, gently slopes up to the right under the character. Continuous landscape. Sky is very pale warm cream, no gradients. No sun. Color palette rich greens, deep midnight blue-green, warm yellow-green highlights, pops of orange-red. Real chunky square pixels, pixel-perfect hard jagged pixel steps, crisp clusters of pixels, limited palette SNES. No blurry edges, no smooth vector, no 3D. No panels, NO words, lettering, logos, UI or watermark.
