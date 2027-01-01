# jihoop website

The [public website](https://jihoop-lang.github.io/jihoop/) includes the
[English manual](https://jihoop-lang.github.io/jihoop/docs/), the
[Korean manual](https://jihoop-lang.github.io/jihoop/docs/ko/), the
playground and the downloadable compiler. [Folio](https://github.com/jihoop-lang/folio),
a static site generator written in jihoop, builds the homepage, both manuals,
the library reference and the search indexes.

## Build and preview

Start in the repository root on Linux x86-64 or AArch64 with Git and
Node.js. The first build fetches Folio and a historical library for the
package tutorial. The site includes the Gori fonts and its own scripts.

```sh
./bootstrap/stage1
out/jihoop ci playground
```

The [site job](publish.jhp) builds the bilingual manuals, WASI tools
and proof downloads under `out/jihoop-playground/dist`. It runs
[assets.jhp](assets.jhp) to prepare the examples and replay proofs.
[redirects.jhp](redirects.jhp) preserves bookmarks to chapters and
[API paths](legacy-api.txt) now covered by the [scripting guide](../docs/script.md) and libmath.

Use `out/jihoop build playground --offline` to rebuild from the cache.
Run a [preview case](builder/tests/main.jhp) directly with
`out/jihoop -C site/builder test main/hello --offline -- out/jihoop-playground/dist`.
The optional `out/jihoop test browser/examples` checks navigation and editing
with the Folio CLI, Playwright and Chrome.

The full site adds installers and [archives](archives.jhp). It stages the resources
from `project.jhp` and adds `jproof` for each target. It needs GNU tar, gzip and
Info-ZIP (`zip` and `unzip`). With the Folio CLI on PATH, use

```sh
out/jihoop ci site
FOLIO_PORT=4177 folio serve out/jihoop-site/dist
```

Open [the preview](http://127.0.0.1:4177/). Rerun `out/jihoop build site`
after edits. Serve the entire directory so the browser can load the compiler
and worker. The [Pages workflow](../.github/workflows/pages.yml) also runs
the native tests for bilingual links and installation before
publishing on `main`. Keep asset and worker URLs relative for the `/jihoop/`
prefix.

The [builder](builder/) pins Folio 0.5.0. The site job builds the CLI
and reads the runtime from the same checkout. To try a sibling
checkout, run `FOLIO_DIR=../folio out/jihoop ci playground`. After publishing
Folio, run the following commands and commit the updated
[lock file](builder/jihoop.lock) with the site changes.

```sh
out/jihoop -C site/builder update folio
out/jihoop ci playground
```

## Read program input

Try [one number](https://jihoop-lang.github.io/jihoop/?example=learn/input#playground)
or [a running total](https://jihoop-lang.github.io/jihoop/?example=learn/total#playground).
Press Run after editing the sample. An empty box gives immediate end of file.
Other runnable examples have the same collapsible **Program input** field.
The worker accepts at most 65,536 UTF-8 bytes, adds no newline and starts
from the first byte on each run. Switching examples or resetting clears
edits to the input. It never enters a shared link or a saved draft.

## Practice in the browser

Use `?lang=en` or `?lang=ko` before the anchor to share a page in a
specific language, for example [the Korean installer](https://jihoop-lang.github.io/jihoop/?lang=ko#install).
This sets the language for the visit, including redirects from old playground
links. With no supported language in the URL, the site uses the saved choice
and then the browser language. Pressing the language button saves a new
preference and updates any existing `lang` parameter.

Open `/#learn` for the first six exercises or `/#challenges` for the next
six. They come from [the same definitions](../compiler/learn/course.jhp)
as `jihoop learn` and `jihoop learn challenge`.
[lessons.jhp](lessons.jhp) writes their Korean and English text, starter
fragments, example answers and additional checks to `lessons.json` and
`challenges.json`. The
editor accepts a complete program and the worker compiles the extra checks
with it. Goals inspect the visible text only. A step passes only after a
successful run with the expected output, or a successful proof check.

Append a step number to open an exercise directly, as in `/#learn/2` or
`/?lang=ko#challenges/4`. Choosing a step updates the address. Back and
Forward revisit the steps you opened. A link without a number resumes
the set in this tab. Out-of-range numbers also resume the set. The link
contains no draft text, answers or completion marks.

Drafts up to 65,536 UTF-16 code units and completion marks use the current
tab's session storage when available. Each set has its own progress.
The browser never runs a restored
draft automatically. Reset clears the current step and its completion mark.

For the next examples choose **More examples → After the six lessons**.
Each program comes from [examples/learn](../examples/learn/). To try the
switch, open `/?example=learn/switch#playground`, jam the switch, and
read the counterexample. Fix it to restore the proof download. These
proofs use a `learn-` prefix so that existing links to the parameterized
module `switch` keep their meaning.

[advice.jhp](../compiler/learn/advice.jhp) provides the same hints to the
terminal and `hints.json`. The playground reads the optional `[JH…]` code
beside the compiler's caret. Rewording a message leaves the hint intact.
New errors can omit a code. A missing translation uses the English hint.
Program output never triggers a hint. Only visible lines get an editor link.

[corrections.js](public/corrections.js) recognizes the compiler's `+` line
by its code and byte coordinates. It checks an edited copy with the same
worker and exercise probes. Only an explicit click changes the draft.
Checking and undoing a suggestion never run the program, earn credit or
restore a proof download.

## Write a chapter

- Add matching files in [docs](../docs/) and [docs/ko](../docs/ko/).
  Start with one `# Title`. List the files under `## Group` headings in
  each `README.md` using `- [Title](name.md)` for the sidebar, reading
  order and `jihoop doc`. Link to other chapters with `[text](name.md#section)`.
- Use `$…$` for inline math and `$$` on separate lines for display math.
  Folio checks its [TeX subset](https://jihoop-lang.github.io/folio/writing/#formulas)
  and writes MathML with the original TeX annotation.
  Text, math, code and navigation remain available without JavaScript.
- Put a short explanation with the searchable name on one line before
  the example so `jihoop search` can show it in the offline reader.
- Mark self-contained examples with `jihoop run` for programs and
  `jihoop check` for proofs. Choose examples that suit each edition.
  Use `jihoop run stdin` to give readers a separate **Program input** field.
  Use `jihoop run project=local` or `project=release` for the two package
  lessons. Their additional files come from `projects.json`. On the
  playground menu, `data-project="checked-header"` supplies the original
  `header.jihoop` module to `checked_header.jhp`. The two editors keep
  separate drafts.
- Change [folio.toml](folio.toml), the [layouts](layouts/) or the
  [public assets](public/) for site-wide changes. Folio generates the API
  directory from [lib](../lib/) and appends it to each `api.md`. Search
  loads the current language's index on demand with `/` or Ctrl+K.

Folio verifies internal links, language links and search indexes. The
[site test](builder/tests/main.jhp) also checks repository links, playground
URLs and redirects for old bookmarks. The
[worker test](../tests/playground.mjs) runs playground programs, checks
proofs and resolves project imports with the WebAssembly compiler.
The homepage and documentation share a browser worker with an
in-memory filesystem, a ten-second timeout and a 64 KiB output limit.
Ctrl+Enter or Cmd+Enter runs or checks the current example.

In [Goals and lemma search](https://jihoop-lang.github.io/jihoop/?example=proof_search#playground),
place the cursor on a tactic and click **Goals** or press Ctrl+Shift+Enter.
Shift-click **Goals** for all steps. The worker checks the current draft
and returns the compiler's proof state and suggestions.

Use `data-mode="check"` on a menu option or button to check a source
without running it. A program with a `main` and theorems can run and
offer its proofs in the same view. The worker test reads this menu
and runs the remaining examples.

Choose a button or an item under **More examples** to update the address.
For instance, [the running total in Korean](https://jihoop-lang.github.io/jihoop/?lang=ko&example=learn/total#playground)
opens with the original source and sample input. Back and Forward restore
the example and language in each link. Each example keeps a draft in the
current page until reset or reload. Returning to an edit never runs it
automatically, and switching examples clears changes to program input.

The kernel,
[overflow](https://jihoop-lang.github.io/jihoop/?example=verified_increment#playground)
and [binary search](https://jihoop-lang.github.io/jihoop/?example=binary_search#playground)
lessons use `check`. Contract buttons select lines in the current edit.
The experiment button changes one line and runs a fresh check. Only the
unchanged examples offer a certificate. The build uses `--proof --target
wasm32` for the overflow and binary search lessons and replays their
arithmetic witnesses with `jproof`.

In [Prove lower bound](https://jihoop-lang.github.io/jihoop/?example=lower_bound#playground),
try `a[mid] <= key` and select the failed invariant. Restore the original
example to download the proof and expected Core, then run
`jproof lower_bound.jvc lower_bound.jvir`. The site checks the Wasm32
program and verifies its [reconstructed conditions](../docs/separation.md).
The files do not authenticate the source. Keep a separate trusted copy
of the expected Core when checking a proof from another party.

In [Move between fibers](https://jihoop-lang.github.io/jihoop/?example=indexed_slide#playground),
select a theorem name to jump to it. Reverse the slide to get a boundary error.
Restore it to download `indexed_slide.jcube` and `indexed_slide.jgoals`.
Run `jproof indexed_slide.jcube indexed_slide.jgoals` to check both the
proofs and the statements they cover. The site build replays the complete
lesson before offering downloads. `out/jihoop test playground/replay` recreates
the goals with the WASI compiler and checks each proof with the WASI checker.
See the [trust assumptions](../docs/kernel.md#independent-cubical-replay)
when using third-party goals.

For [Mutual termination](https://jihoop-lang.github.io/jihoop/?example=verified_halves#playground),
expand **Exported theorems and their rules**. The site uses
`jihoop check --trust-summary` to find entry theorems in every lesson
and lists the dependencies of each one. The outline can also jump to
local module declarations. Try giving both functions the same rank,
inspect the failing `decreases` clause, then restore it. A new lesson
with theorems needs a menu entry and a unique filename. The build
exports every entry theorem and the WASI test reproduces the rule lists
as well as the goals using the same standard library as the playground.

## Optional browser test

Use a current Folio CLI to exercise editing, search, language switching,
mobile navigation and reading without JavaScript in Chrome. In another
terminal, install Playwright Core under the ignored `out/` directory.

`out/jihoop test browser` starts a temporary Folio server and closes it when the check finishes.

```sh
npm install --prefix out/browser --no-save playwright-core@1.66.0
NODE_PATH="$PWD/out/browser/node_modules" out/jihoop test browser
```

Set `CHROME` to the executable path for another Chromium browser. Set
`BASE=https://jihoop-lang.github.io/jihoop/` to check the published site.

## Installation files

The build compiles all five hosts with `-O3` and packages each compiler
with `jproof`, `lib/`, both manuals and the license in `downloads/`. Windows
x64 gets a ZIP archive with `.exe` files. Linux, macOS and WASI use gzip-compressed
tar archives. The build checks the
compiler version against `bootstrap/VERSION`, normalizes archive metadata
and writes `downloads/SHA256SUMS`. The generated `install.sh` contains the
Linux digests. The [source template](install.sh) needs the build step.

The command shown on the page and the installer use the public HTTPS site.
The [installation test](../testing/install.jhp) substitutes a local `curl` that
reads the built files. It checks both architectures, the installed manuals,
an offline starter project, failed updates and unrelated files in `bin/`.

## Credits

Folio bundles [Jihoop Gori and Gori Mono](https://github.com/jihoop-lang/fonts)
for text and code. The published site includes their SIL Open Font License
at `folio/gori/OFL.txt`.
The [meadow illustration](public/assets/meadow.webp)
was generated with the built-in imagegen tool using the following prompt.

> Use case: illustration-story
> Asset type: wide 3:1 panoramic pixel art background illustration for a programming language homepage, full bleed to the edges. Landscape panorama ideally 3:1. Artwork ONLY, no typography.
> An extraordinarily charming and beautifully art directed handcrafted 16-bit indie game pixel art panorama of an alpine meadow on a warm clear spring day. On the RIGHT side at x=75%, a wonderfully cute BIG chubby snow white rabbit with tall upright ears, pink inner ears, tiny black eyes, blush, wearing a bright vermilion red scarf fluttering to the right, sitting in the grass in 3/4 left profile happily typing at a little beige vintage 1980s all-in-one desktop CRT computer and keyboard to its left. Computer screen is dark teal with a small mint pixel >_ terminal prompt facing the rabbit. Clean appealing readable sprites with bold dark navy pixel contours. Rabbit and retro computer together are THE focal point and occupy the right middle third. Bunny ears reach y=28% and paws at y=76%. Do not crop them.
> Behind them, layers of gorgeous turquoise, sage and forest teal mountains and pine forests, tall dark pine silhouettes framing the very RIGHT edge, a few fluffy ivory pixel clouds with peach shadows, some little white and yellow daisies, a few tiny red flowers in the grassy hill, exquisite sunlit detail. An airy friendly, joyful scene.
> COMPOSITION CRITICAL: Left HALF of the panorama must be very empty pale warm ivory #fff8e8 flat SKY almost all the way down for text to be overlaid later. All mountains, scenery, trees, clouds and subjects are clustered right. Silhouettes of mountains step down to the lower left as they recede, fading to pale seafoam. Very low grassy meadow edge sweeps across the full bottom edge, on the left it occupies ONLY the bottom 8 percent, gently slopes up to the right under the character. Continuous landscape. Sky is very pale warm cream, no gradients. No sun. Color palette rich greens, deep midnight blue-green, warm yellow-green highlights, pops of orange-red. Real chunky square pixels, pixel-perfect hard jagged pixel steps, crisp clusters of pixels, limited palette SNES. No blurry edges, no smooth vector, no 3D. No panels, NO words, lettering, logos, UI or watermark.
