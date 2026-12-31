# Test Jihoop against sibling projects

The optional `ecosystem` group builds Jihoop Project software, runs short
commands and checks selected behavior. Each test targets one checkout and
uses the compiler that started the test. Building Jihoop itself needs none
of these checkouts.

## Prepare a workspace

Use trusted checkouts on x86-64 Linux. The tests execute project code, run
build scripts and update project output directories. The desktop binaries
load glibc. The shell test uses `cat`, and the independent translator test
uses a host C compiler. No display, virtual machine or disk image is needed.

From the directory containing `jihoop/`, clone the workspace utility and
the projects you want to test. The utility's `clone` command fetches all
missing members and leaves existing Git checkouts alone.

```sh
./jihoop/bootstrap/stage1
export PATH="$PWD/jihoop/out:$PATH"
git clone https://github.com/jihoop-lang/.github.git
jihoop -C .github run --offline -- clone
jihoop -C .github run --offline -- status
```

Prepare pinned packages once for the projects with dependencies. A fresh
cache needs access to the package repositories. Each lock file selects
the exact dependencies, even if a sibling checkout has local changes.

```sh
for dir in image jsh gui jwc jterm jem jwc/core jway/examples/overview jway/examples/vulkan
do
    jihoop -C "$dir" fetch --locked || exit 1
done
```

## Run the checks

Run from the same directory. Set `JIHOOP_WORKSPACE` to an absolute path
to use a different directory of checkouts. Missing selected projects and
test IDs are errors. You can run just one case with only its project
and locked packages prepared.

```sh
jihoop -C jihoop test --list ecosystem
jihoop -C jihoop test --offline -O3 ecosystem/jihoox
jihoop -C jihoop test --offline -O3 ecosystem
```

Use `-O0` for a second run without optimization. A case normally runs
`jihoop build --offline` and `jihoop test --offline` with the selected
optimization level. The table lists the additional checks and the exact
test IDs in the sibling projects.

| Case | Build or execution check | Project tests |
| --- | --- | --- |
| `ecosystem/workspace` | Build and run the `.github` member list with `--project` | `checkout/list` |
| `ecosystem/homepage` | Render English and Korean pages in `jihoop-lang.github.io` | `site/projects` |
| `ecosystem/boot` | Build `jihoop-boot` with `jihoop cc` and translate the evaluation order fixture | `unit/order`, `errors/unknown` |
| `ecosystem/libmath` | Check the library and run `examples/switches.jhp` | `programs/switches`, `library/switch_once` |
| `ecosystem/folio` | Run the book builder's version command | `starter/links`, `book/language` |
| `ecosystem/fonts` | Build the generator with `--project` and compare a temporary TTF byte for byte with Gori Regular | `family/spacing` |
| `ecosystem/compress` | Decode a sample stream | `inflate/blocks`, `inflate/invalid` |
| `ecosystem/image` | Inspect the size of an RGBA PNG | `decoder/invalid`, `codecs/png` |
| `ecosystem/tui` | Run the gallery's version command | `unit/unicode`, `boundaries/offsets` |
| `ecosystem/jsh` | Run a pipeline with empty and space-containing arguments | `plan/effects`, `pipelines/pipefail` |
| `ecosystem/canvas` | Run the renderer's version command | `damage/history` |
| `ecosystem/gui` | Check the hello executable and run the gallery's version command | `unit/focus`, `layout/ids` |
| `ecosystem/jway` | Build and run version commands for the compositor and `examples/vulkan` and `examples/overview` | `protocol/isolation`, `protocol/pixels`, then `splits/preview`, `timeline/trace` in the overview example |
| `ecosystem/jwc` | Compare the desktop compositor with the standalone `core` build byte for byte | `layout/restore`, `layout/divider` |
| `ecosystem/jterm` | Run the terminal's version command | `grid/unicode`, `grid/reflow` |
| `ecosystem/jem` | Run the editor's version command | `editor/unicode`, `buffers/state` |
| `ecosystem/jihoox` | Validate the x86-64 UEFI image and check the boot archive's JXFS magic | `boot/handoff` |

For the separate Linux seed comparisons, see [bootstrapping](bootstrap.md).
