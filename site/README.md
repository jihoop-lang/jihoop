# jihoop website

The [public website](https://jihoop-lang.github.io/jihoop/) runs on GitHub
Pages. The [Pages workflow](../.github/workflows/pages.yml) builds the site
when its inputs change on `main`, tests an installation, runs the playground
examples with the WebAssembly compiler and publishes `out/jihoop-site/dist/`.
Keep asset and worker URLs relative so the site works under `/jihoop/`.

Build and preview from the repository root on Linux with Python 3, GNU tar
and gzip installed. The playground test also uses Node.js.

```sh
./site/build
python3 -B tests/install.py
node tests/playground.mjs
python3 -m http.server --bind 127.0.0.1 --directory out/jihoop-site/dist 4177
```

Open [the local site](http://127.0.0.1:4177/). The entire contents of
`out/jihoop-site/dist/` can also be hosted on a static server. Serve the
files over HTTP so the browser can load the worker and compiler.

## Installation files

The build compiles all three hosts with `-O3` and packages each compiler
with `lib/`, `docs/` and the license in `downloads/`. It checks the
compiler version against `bootstrap/VERSION`, normalizes archive metadata
and writes `downloads/SHA256SUMS`. The generated `install.sh` contains the
Linux digests. The [source template](install.sh) needs the build step.

The command shown on the page and the installer use the public HTTPS site.
The [installation test](../tests/install.py) substitutes a local `curl` that
reads the built files. It checks both architectures, the installed manual,
an offline starter project, failed updates and unrelated files in `bin/`.

## Playground

The playground loads `lib.json` and `examples.json` separately from
`jihoop.wasm` and uses a shorter hello program for the editor. The library
keeps the same paths as the archives, including all of `lib/math/`.
Rerun the build after changes. The [Node test](../tests/playground.mjs)
runs the built worker against these files. The playground runs in a browser
worker with a temporary in-memory filesystem, a ten-second timeout and a
64 KiB output limit. Ctrl+Enter or Cmd+Enter runs the current source.

Space Grotesk and JetBrains Mono are bundled under their respective
Open Font Licenses in `assets/`. The [meadow illustration](assets/meadow.webp)
was generated with the built-in imagegen tool using the following prompt.

> Use case: illustration-story
> Asset type: wide 3:1 panoramic pixel art background illustration for a programming language homepage, full bleed to the edges. Landscape panorama ideally 3:1. Artwork ONLY, no typography.
> An extraordinarily charming and beautifully art directed handcrafted 16-bit indie game pixel art panorama of an alpine meadow on a warm clear spring day. On the RIGHT side at x=75%, a wonderfully cute BIG chubby snow white rabbit with tall upright ears, pink inner ears, tiny black eyes, blush, wearing a bright vermilion red scarf fluttering to the right, sitting in the grass in 3/4 left profile happily typing at a little beige vintage 1980s all-in-one desktop CRT computer and keyboard to its left. Computer screen is dark teal with a small mint pixel >_ terminal prompt facing the rabbit. Clean appealing readable sprites with bold dark navy pixel contours. Rabbit and retro computer together are THE focal point and occupy the right middle third. Bunny ears reach y=28% and paws at y=76%. Do not crop them.
> Behind them, layers of gorgeous turquoise, sage and forest teal mountains and pine forests, tall dark pine silhouettes framing the very RIGHT edge, a few fluffy ivory pixel clouds with peach shadows, some little white and yellow daisies, a few tiny red flowers in the grassy hill, exquisite sunlit detail. An airy friendly, joyful scene.
> COMPOSITION CRITICAL: Left HALF of the panorama must be very empty pale warm ivory #fff8e8 flat SKY almost all the way down for text to be overlaid later. All mountains, scenery, trees, clouds and subjects are clustered right. Silhouettes of mountains step down to the lower left as they recede, fading to pale seafoam. Very low grassy meadow edge sweeps across the full bottom edge, on the left it occupies ONLY the bottom 8 percent, gently slopes up to the right under the character. Continuous landscape. Sky is very pale warm cream, no gradients. No sun. Color palette rich greens, deep midnight blue-green, warm yellow-green highlights, pops of orange-red. Real chunky square pixels, pixel-perfect hard jagged pixel steps, crisp clusters of pixels, limited palette SNES. No blurry edges, no smooth vector, no 3D. No panels, NO words, lettering, logos, UI or watermark.
