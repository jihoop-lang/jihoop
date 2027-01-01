# Jihoop development guide

## Compiler and libraries

[Bootstrap](docs/bootstrap.md) an ordinary stage 1 build with the bundled
seed. Use the compiler and library from this checkout. If a bare
`jihoop` resolves to another installation, put `$PWD/out` first on `PATH`.
Keep compiler source readable by the seed. Rebuild after compiler changes
before testing the new behavior. Keep generated files under `out/`.

| Work | Starting point |
| --- | --- |
| CLI and language semantics | [Driver](compiler/driver.jhl), [entry selection](compiler/entry.jhl), [parser](compiler/parser.jhl) and [checking](compiler/surface_check.jhl) |
| Code generation | [Lowering](compiler/lower.jhl), [x86-64](compiler/x64.jhl), [ARM64](compiler/a64.jhl) and [C exports](compiler/entry_abi.jhl) |
| Shared operations and OS interfaces | [Standard library](lib/), [host requests](lib/process.jhl) and [bootable examples](examples/kernel/README.md) |
| Projects and tools | [Project files](compiler/driver_project.jhl), [package resolution](compiler/driver_inputs.jhl) and [locks](compiler/driver_lock.jhl) |
| Editor and manual | [Language server](compiler/driver_lsp.jhl) and [guides](docs/README.md) |

Preserve argument boundaries through scripts, request handlers and child
processes. Check each affected invocation. Keep `lib/` alongside `bin/`
or `out/` so a relocated compiler finds `@std/`. Verify dependency changes
from a consumer's [manifest](jihoop.project) directory.

## Proof checking

Keep [tactic elaboration](compiler/tactics.jhl) and
[cubical checking](compiler/cube.jhl) in their respective components.
Read the [compiler proof guide](proof/README.md) for trust assumptions.
Pair accepted programs with rejected claims or malformed proof inputs.
Inspect both a diagnostic and its source location when changing error
reporting. Check an affected [math library](lib/math/) client when a
shared proof feature changes.

Use `out/jihoop prove -- compiler/*.jhl lib/word.jhl proof/*.jhl` with
`LC_ALL=C` for the compiler proofs. Check the results against independently
specified terms, instruction bytes or expected behavior. The archived
0.31 certificate checker belongs to the earlier toolchain.

## Focused checks

Use `out/jihoop test --list module` or inspect one case in `tests/`.
Select a file, then its group if needed. For optimization changes check
the optimized example and a near miss. Use the
[target guide](docs/targets.md) for cross-build constraints.

| Change | Candidate cases |
| --- | --- |
| Modules and types | `module`, `typing`, `implicit`, `universe` |
| Cubical terms and induction | `cubical`, `conversion`, `transport`, `indexed`, `induction` |
| Proof scripts and diagnostics | `tactics`, `ring`, `proof` |
| Native formats and boards | `entry`, `object`, `kernel`, [link tests](tests/formats/README.md) |
| Resource bounds and lifetime | `verify`, `storage`, [runtime tests](tests/runtime/README.md) |
| Project, editor and host requests | `tool`, `do`, `entry`, [CLI and editor checks](.github/workflows/test.yml) |
| Libraries | `library`, `utf8` and consumer examples |

Release CI handles stage comparisons, seed reproduction, packaging and
archive checks. Run these steps locally only on explicit request or
when debugging a specific step.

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

Treat dependency caches as disposable. Edit the source checkout. From the
consumer use `jihoop path NAME` to check resolution and `jihoop check --locked`
to check the recorded graph. Verify the revision before testing.

## Tests and CI

Keep [builds](docs/bootstrap.md) and [CI jobs](.github/workflows/test.yml)
callable locally with the same arguments. Write scripts and helpers in
Jihoop. Keep child arguments separate in the [host protocol](docs/tool.md).
Use the [shared test runner](compiler/driver_test.jhl). Do not add private
runners.

Give each case a stable filename, a short behavior description and an
observable expectation. Register the directory with `tests` in
`jihoop.project`. Each `.jhl` is a complete entry file. Start a rejection
fixture with `// error: EXPECTED TEXT` in a `.reject` file. Use
`// action: build` or `// action: verify` on the following line, or on
the first line of a positive case, when checking more than types and proofs.
Use `jihoop test --groups` and `jihoop test --list` to choose cases. Run
each new case by path and its group when relevant. Check affected commands
and arguments.

Write guides, default docs and examples in English. Put Korean translations
in `*.ko.md` or `docs/ko/`. Test behavior independently of each edition's
examples. Check changed links, examples and workflow commands.

In each checkout, read the README and local instructions, check Git status
and preserve local work. Reuse valid caches. Leave full suites,
installation sweeps and unrelated optional checks to CI unless requested
or needed to reproduce a failure. Push commits or tags only when authorized.
Report the commit or tag, local results and an Actions link. Leave CI,
deployments and releases running unless asked to monitor them.
