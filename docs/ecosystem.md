# Test Jihoop against sibling projects

The optional `ecosystem` group builds Jihoop Project software, runs short
commands and checks selected behavior. Each test targets one checkout and
uses the compiler that started the test. Building Jihoop itself needs none
of these checkouts.

## Reproduce the pinned revisions

The three optional groups for Jihoop 0.30.0 run on x86-64 Linux.
From `jihoop/`, list the [17 exact source revisions](../testing/siblings.jhp)
and prepare a **new directory**. The first command just prints the list.
The second uses Git and the network to fetch the sources and locked
packages. It refuses existing directories. Use trusted revisions because
the tests run project code and build scripts and update output directories.

```sh
out/jihoop ci siblings --offline
out/jihoop ci siblings -- "$PWD/out/projects"
export JIHOOP_WORKSPACE="$PWD/out/projects"
out/jihoop test --offline -O3 --timeout-ms 300000 ecosystem ecosystem_checked
out/jihoop test --offline -O3 --timeout-ms 300000 ecosystem_graphics
```

Repeat with `-O0` to test without optimization. Reuse the prepared
checkouts for later runs. To exercise your own development checkouts,
follow the instructions below. Use `ecosystem` alone for the original
smoke tests. The checked and graphics groups require the newer tests
in the pinned projects.

## Prepare a workspace

Use trusted checkouts on x86-64 Linux. The tests execute project code, run
build scripts and update project output directories. The desktop binaries
load glibc. The shell test uses `cat`, and the independent translator test
uses a host C compiler. Jterm opens a pseudo-terminal via `/dev/ptmx` to
check how the parent reports failed commands. No display, virtual machine
or disk image is needed.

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
| `ecosystem/jterm` | Check the terminal version, grid and failed commands | `grid/unicode`, `grid/reflow`, `pty/failures` |
| `ecosystem/jem` | Run the editor's version command | `editor/unicode`, `buffers/state` |
| `ecosystem/jihoox` | Validate the x86-64 UEFI image and check the boot archive's JXFS magic | `boot/handoff` |

For the separate Linux seed comparisons, see [bootstrapping](bootstrap.md).

## Checked programs and developer tools

`ecosystem_checked` uses Git, a C compiler and Linux pseudoterminals.
Jihoox runs host checks without QEMU or a physical disk. Folio checks
the book builder and its links. To run the separate Node.js worker test,
set `JIHOOP_SOURCE` to the compiler source directory, run
`jihoop build playground --offline` and then
`jihoop test --offline checked/worker` in Folio.

| Case | Execution or check | Project tests |
| --- | --- | --- |
| `ecosystem_checked/boot` | Translate compiler sources and reject incomplete comparison sets | `unit/callbacks`, `unit/layout`, `unit/cleanup`, `unit/text`, `unit/fragments`, `errors/fragment_type`, `integration/source`, `integration/format`, `integration/incomplete_set` |
| `ecosystem_checked/compress` | Run `checked_checksum` and compare CRC-32 and Adler-32 | `checked/checksum`, `checked/window`, `checked/targets`, `checksum/adler_ranges` |
| `ecosystem_checked/image` | Run `checked_qoi` and compare 16 output bytes | `checked/qoi`, `checked/truncated`, `checked/payload`, `checked/targets` |
| `ecosystem_checked/canvas` | Build `changes`, check its usage diagnostic and channel arithmetic | `package/pixels`, `checked/changes`, `checked/invalid`, `checked/targets` |
| `ecosystem_checked/jem` | Check unsaved modules, UTF-8 boundaries and cursor movement | `editor/scan`, `syntax/checked`, `buffers/checked`, `checked/example`, `checked/actions`, `checked/bridge` |
| `ecosystem_checked/jihoox` | Compile a service policy, inspect debug locations and test image caches | `jx/checked`, `jx/policy`, `workspace/checked`, `completion/checked`, `editor/checked`, `media/cache`, `media/cache_recovery`, `jx/address`, `jx/debug`, `jx/checked_debug`, `diagnostic/checked_effect`, `diagnostic/notes`, `workspace/expression`, `media/checker_cache`, `media/checker_image`, `fs/words`, `fs/count`, `fs/greeting` |
| `ecosystem_checked/tui` | Run `checked_label` on Korean and control characters | `checked/labels`, `checked/boundaries`, `checked/targets` |
| `ecosystem_checked/jterm` | Run `checked_input` and check in-place RGB expansion | `checked/paste`, `checked/commit`, `checked/limits`, `checked/targets`, `pixels/channels`, `pixels/bounds`, `pixels/partial` |
| `ecosystem_checked/jsh` | Pass arguments through the shell and check overflow and completion | `checked/args`, `checked/records`, `checked/settings`, `expressions/checked`, `expressions/products`, `terminal/jihoop`, `terminal/entry_paths` |
| `ecosystem_checked/gui` | Run `checked_bgra` and compare a half-covered red pixel | `files/checked`, `fonts/layers`, `checked/channels`, `checked/partial`, `checked/targets` |
| `ecosystem_checked/jwc` | Run a trusted profile and check signed resize steps | `config/checked`, `layout/widths` |
| `ecosystem_checked/folio` | Render checked examples and follow module links | `starter/checked`, `markdown/checked_repeat`, `verify/examples`, `checked/modules` |
| `ecosystem_checked/libmath` | Prove cancellation for all 64-bit switch panels and reject a changed mask | `lamps/panel`, `lamps/changed`, `package/offline` |
| `ecosystem_checked/homepage` | Run `counter.jihoop` with and without an argument | `examples/counter` |

## Private displays and graphics

`ecosystem_graphics` needs a Vulkan loader and driver, libxkbcommon and
XKB data. A software driver such as Mesa Lavapipe works. Keep the jway
checkout available. The tests use offscreen rendering and their own
Wayland sessions. They never send input to a running desktop or drive
a physical monitor.

| Case | Execution or check | Project tests |
| --- | --- | --- |
| `ecosystem_graphics/canvas` | Read back pixels and compare changed regions | `render/regions`, `render/upload`, `render/alpha`, `render/pixels`, `snapshots/pixels`, `snapshots/tiles`, `snapshots/changes` |
| `ecosystem_graphics/gui` | Render transparent text, emoji and images | `smoke/pixels`, `smoke/transparent_text`, `headless/shm`, `headless/identity`, `snapshots/checked`, `emoji/art` |
| `ecosystem_graphics/jway` | Compare scenes and partial updates | `vulkan/scene`, `vulkan/desktop`, `vulkan/output`, `vulkan/damage`, `vulkan/clock`, `vulkan/replay` |
| `ecosystem_graphics/jwc` | Use `ci display` to start the locked parent and reload a shell | `clients/snapshot`, `desktop/divider`, `shell/panel`, `shell/reload` |
| `ecosystem_graphics/jterm` | Inspect cell rendering and partial redraw | `render/cells`, `render/damage`, `render/embedded` |
| `ecosystem_graphics/jem` | Apply an effect completion, check saved bytes and undo | `display/buffer_title`, `display/highlight`, `lsp_ui/checked` |
