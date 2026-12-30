# Jihoop development guide

## Compiler and libraries

[Bootstrap](docs/bootstrap.md) an ordinary stage 1 build with the bundled
seed. Use the compiler and library from this checkout. If a bare
`jihoop` resolves to another installation, put `$PWD/out` first on `PATH`.
Keep compiler source readable by the seed. Rebuild after compiler changes
before testing the new behavior. Keep generated files under `out/`.

| Work | Starting point |
| --- | --- |
| CLI and language semantics | [Entry](compiler/main.jhp), [driver](compiler/driver.jhp) and [Core](compiler/core.jhp) |
| Native code, C and WASI | [tinyasm](compiler/tinyasm/), [C front end](compiler/c/) and [Wasm backend](compiler/wasm/) |
| Shared operations and OS interfaces | [Standard library](lib/std/) and [libjihoop](lib/libjihoop/) |
| Dependencies and installed tools | [Package resolver](compiler/pkg/) and [tool commands](compiler/tools/) |
| Editor and manual | [Language server](compiler/lsp/), [manual](docs/README.md) and [website](site/README.md) |

Preserve argument boundaries through scripts, task runners and child
processes. Check the affected invocation modes. Keep runtime resources in
[project.jhp](project.jhp) so relocated tools find their own libraries
and docs. Verify dependency changes from a consumer's manifest directory.

## Proof checking

Keep [elaboration](compiler/cubical/) and [independent replay](proof/main.jhp)
in their respective components. Check the [kernel guide](docs/kernel.md)
for trust assumptions. Pair accepted programs with rejected claims or
malformed proof inputs. Inspect both a diagnostic and its source location
when changing error reporting.

For replay work, build the matching checker with
`out/jihoop build jproof --offline`. Compare certificates with independently
exported goals or expected Core. The
[worked example](README.md#replay-a-proof-independently) shows the two
inputs to `out/jproof`. Check an affected libmath client when a shared
proof feature changes.

## Focused checks

Use `out/jihoop test --list programs` or inspect one declaration with
`out/jihoop test --show programs/hello`. Select a case, then its group if
needed. Check relevant behavior under both `-O0` and `-O3` for optimizer
changes. Use [the target guide](docs/targets.md) for cross-build constraints.

| Change | Candidate cases |
| --- | --- |
| Modules and types | `programs/modules`, `rejected/modules`, `interfaces/reader`, `signature_errors/missing` |
| Safety checks and cubical terms | `static_bounds/guard`, `cubical/transport`, `proof_errors/refl` |
| Certificate replay | `vc/partition`, `vc_invalid/omission`, `vc_altered/branch` |
| Native formats and firmware | `images/linux`, `images/uefi`, `uefi/target`, `jihoox/target` |
| C and editor behavior | `cc/hello`, `cc_errors/signature`, `lsp/positions` |
| Projects, tests and packages | `tasks/starter`, `native_tests/catalog`, `packages/standalone` |
| Documentation | `manual/examples`, `library_docs/member` |

Fetch the locked helpers with `out/jihoop -C testing/terminal fetch --locked`
when a terminal fixture needs them. Jihoop release CI handles the stage 2/3
comparison, seed reproduction, packaging and archive checks. Run these
steps locally only on explicit request or when debugging a specific step.

## Shared tools

Look for problems in dependencies even when only this project shows them.
When you copy a helper, rely on a private API, pack typed values into an
integer or rebuild arguments as text, reduce the problem to a small example.
Check the public API, the revision in use and other callers. Prefer an
existing operation and improve its examples if it was hard to find.

Check one concrete caller before expanding a public API. Keep application
policy in that caller. For example, a missing way to pass distinct child
arguments belongs with the process or task API. Exercise the original
command with spaces and an empty argument after the fix.

Fix shared behavior in the component that owns it. Use the smallest useful
change here and test both the owner and the original workflow, including
boundaries and failures. Remove obsolete workarounds. If an upstream fix
is out of scope or its source is unavailable, report the reproducer, impact,
paths, proposed fix and when any remaining workaround can go.

Treat `.jihoop/deps` as a cache. Edit the source checkout. From the consumer
use `jihoop path NAME` to check resolution and `jihoop fetch --local NAME DIR`
to fetch a locked commit. Use `jihoop update NAME --local DIR` to select a
new local commit when intended. Verify the revision before testing.

## Tests and CI

Keep [build targets](build.jhp) and [CI jobs](ci.jhp) callable locally with
the same arguments. Write scripts and helpers in Jihoop. Launch children
through `std.task` with separate arguments. Register a file per topic via
`pub import` in [tests/main.jhp](tests/main.jhp) or, for extra tools,
[tests/optional.jhp](tests/optional.jhp). Use `std.testing` and shared
helpers in `testing/`. Do not add private runners. See [testing](docs/testing.md)
and [tasks](docs/tasks.md).

Give each `pub fn test_name` a stable ID, a short behavior description and
an observable expectation. Use `jihoop test --groups`, `jihoop test --list`
and `jihoop test --show GROUP/CASE` to choose cases. Run each new case by
ID and its group when relevant. Check affected script modes and arguments.
Write guides, default docs and examples in English. Put Korean translations
in `*.ko.md` or `docs/ko/`. Test behavior independently of each edition's
examples. Check changed links, examples and workflow commands.

In each checkout, read the README and local instructions, check Git status
and preserve local work. Reuse valid caches. Leave full suites,
installation sweeps and unrelated optional checks to CI unless requested
or needed to reproduce a failure. Push commits or tags only when authorized.
Report the commit or tag, local results and an Actions link. Leave CI,
deployments and releases running unless asked to monitor them.
