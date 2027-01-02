# Testing Jihoop programs

Run the test that comes with a new [project](packages.md).

```sh
jihoop init hello
cd hello
jihoop test main/greeting
```

`tests/main.jhp` defines `pub fn test_greeting`. The group is `main` and
the part after `test_` gives the case its name. Run `jihoop test` to run
the default cases. From a subdirectory the command finds the nearest project.
Without a manifest, it looks for `tests/main.jhp` in the current directory.

## Add a group

Create `tests/math.jhp` with two tests and a private helper.

```text
import std.testing { expect_equal }

fn square(n) = n * n

// Squaring a negative number gives a positive result.
pub fn test_square() {
    expect_equal(square(-7), 49)
}

pub fn test_zero() = square(0) == 0
```

Add one line next to the imports in `tests/main.jhp`.

```text
pub import "math.jhp" as math
```

The alias gives the group its name. Register each group directly in
`tests/main.jhp` with a distinct alias and a relative `.jhp` path under
`tests/`. Only public top-level functions named `test_…` in the entry
and these modules become cases. Keep helpers private or import them
normally. A `//` or `///` line immediately above a test supplies its
description. Changing it leaves the case ID intact.

```sh
jihoop test --groups
jihoop test --list math
jihoop test --show math/square
jihoop test --json --filter negative
jihoop test math/square main/greeting
jihoop test --offline -O3 math
```

The first four commands read local declarations. They can show counts,
IDs, source code or a JSON array of `id`, `group`, `description`, `file`
and `line` even before you fetch dependencies. They skip type checking,
downloads and execution. The WASI compiler can browse this catalog too.
Running cases requires a native host.

Use exact group names or `GROUP/CASE` IDs. Jihoop checks every name before
resolving packages or starting a test. If you type `jihoop test square`
and only one group has that case, the diagnostic suggests `math/square`.
A typo can also show a suggestion. Neither runs any tests.

Overlapping selections run once in source order, starting with `main`.
Use `--filter TEXT` to narrow the selection by a substring of the ID or
description. ASCII case is ignored. Both selectors and filters accept a
hyphen in place of an underscore in IDs. For example, `--filter home-page`
matches `browser/home_page`. In descriptions, punctuation is literal.
Filters also match canonically equivalent Unicode spellings such as
`é` and `e` followed by a combining acute accent. Phrase filters treat
runs of Unicode whitespace as a single space. To select a case by its
full ID, copy the spelling from `--list`.

## Register optional groups

Register groups that need extra tools or a display in `tests/optional.jhp`
with a declaration such as `pub import "browser.jhp" as browser`. Group
names must be unique across both catalogs. `--list` and `--groups` include
these groups. Their JSON records include `"optional":true`. To run them,
name them explicitly or add `--all`. A filter alone keeps them out of
the default run.

```sh
jihoop test --check
jihoop test --check --all
jihoop test browser/home_page
```

`--check` type-checks the selection and its imports without running any
case. Omit runtime arguments and time limits when using this option.

## Split tests across CI jobs

Use `--shard INDEX/TOTAL` to divide the selected tests among workers.
Number the workers from 1 to `TOTAL` and give each one a separate checkout
and report path. For two jobs, preview the first and run one command per job.

```sh
jihoop test --list --shard 1/2
jihoop test --offline --shard 1/2 --report-json part-1.json
jihoop test --offline --shard 2/2 --report-json part-2.json
```

With the same sources, options and total, each selected case runs on exactly
one worker. Assignment uses the exact `GROUP/CASE` ID, so reordering tests,
adding a case, filtering or retrying failures keeps existing IDs on their
workers. Each worker keeps declaration order. Case counts and run times may
differ. Jihoop hashes the UTF-8 ID with 64-bit FNV-1a, clears the high bit
and takes the remainder modulo `TOTAL` plus one. Both numbers are positive
decimal integers up to 2147483647.

With `--shard`, all catalog commands preview the runnable selection. Name
optional groups or use `--all` to include them. If other workers have all
the matches, the empty worker succeeds without fetching or compiling.
It prints `0 passed, 0 failed` on a run and `[]` with `--json`. Unknown
selectors and filters matching no cases anywhere still exit with status 2.

### Combine shard reports

Collect one report per worker, including empty workers. The merge command
reads the files without loading a project or running tests. It writes a
single version 1 report to standard output. To inspect failures from all
workers in a checkout, use the combined report with `--failed-from`.

```sh
jihoop test --merge-reports part-1.json part-2.json > combined.json
jihoop test --list --failed-from combined.json
```

Supply the files in any order. The result lists attempted cases in shard
order, keeps their timings and adds the counts, including `not_run`. It
preserves a shared cleanup failure if any worker reported one. Use reports
from the same revision. The command checks shard numbers, optimization
levels, case IDs and counts. It also compares the list of selected IDs
before sharding by its digest. This catches mismatched filters even if
both workers happened to run zero tests. Changing a test body without
changing its ID is invisible to this check. Older reports without a
digest can be combined only with each other. The combined file must fit
the reader's 16 MiB and 131,072 JSON value limits.

A successful merge exits with status 0 even when a test failed. Keep the
CI jobs' exit codes. Invalid input exits with status 2 and empty standard
output. The second command also exits with status 2 if no tests failed.

## Check values and commands

[std.testing](../lib/std/testing.jhp) provides `expect(condition)`,
`expect_equal(actual, expected)` and `fail(message)`. Pass comparable,
printable values to `expect_equal`. It compares C strings by content.
Two bare string literals infer C strings. To compare text containing
zero bytes, pass a `str` value or specify the type explicitly as in
`expect_equal(str, "a\0b", "a\0b")`.

Tests can take a [std.task](../lib/std/task.jhp) context. You can write
`pub fn test_greeting(ctx)` and let Jihoop infer its type or use the
explicit `*Context` annotation below. Replace the greeting test and its
imports with this code to check the exit status and both output streams.
Keep the `math` import.

```text
import std.task { Context, output }
import std.testing { expect_equal }

pub fn test_greeting(ctx: *Context) {
    let result = output(ctx, [ctx.compiler, "run", "--offline", ctx.opt])
    expect_equal(result.code, 0)
    expect_equal(result.stdout, "Hello, jihoop!\n")
    expect_equal(result.stderr, "")
}
```

`output` lets you check an expected nonzero exit code too. Use `capture`
when you only need stdout and a nonzero exit should fail the test.
Pass arguments after `--` to populate `ctx.args` in every selected case.
For example, `jihoop test math -- "two words" ""` passes two arguments.

For a single assertion use `std.testing`'s
`expect_command(ctx, words, code, stdout, stderr)` or pass standard input
with `expect_input(ctx, words, input, code, stdout, stderr)`. Match each
stream with `exact(text)` or `includes(text)`, or skip that stream with
`AnyOutput`. Use `exact("")` to require silence.

## Execution and failures

Jihoop compiles the suite once for the host, then starts a new process
for each selected case at the project root. The default is `-O0`.
`-O3` enables optimization. `--offline` disables package downloads.
`--timeout-ms 5000` gives each case five seconds to finish.

The working tree is shared. Use `ctx.tmp` for a fresh temporary directory
that Jihoop removes after the case. To do all your work there, import
`cd` from `std.task` and call `cd(ctx, ctx.tmp)`. The original project root
is still available as `ctx.root`. Read the test ID from `ctx.test_id`.
Child processes receive `JIHOOP_TEST_TMP` and `JIHOOP_TEST_ID` too.

Use `ctx.work` for tools built once per invocation. Build them on demand
so each case still works on its own. Jihoop removes this directory at the
end of the command. When a host such as WASI can only access paths below
the project root, call `project_dir(ctx)` from `std.testing`. It creates a
directory for that case and returns a project-relative path. The runner
cleans it up even if the case fails or times out.

Return normally from a test with no result, return `true` from a `bool`
test or return zero from an `i64` test to pass. A failed expectation stops
that case. Jihoop reports its ID and location and continues with the rest.
The command exits with 0 on success, 1 on a build or test failure and 2
for invalid options, an unknown selector or an empty selection before sharding.

To stop a run at the first failure, including a timeout, use
`jihoop test --fail-fast`. Jihoop still compiles the selection up front,
cleans up temporary files and reports how many tests remain. For example,
`1 passed, 1 failed, 2 not run` means that the last two cases never started.
On CI, this option stops only the current shard. Use it for execution
only, without `--check` or a catalog command.

## Save test results

The native runner can save JSON for retries, JUnit XML for CI, or both
in one run. Terminal output stays the same. Give each report a separate
new file in an existing directory. Relative paths start where you invoked
Jihoop, after any `-C` option. For the `math` group above, try

```sh
jihoop test --offline --report-junit tests.xml --report-json results.json math
```

The runner checks both paths before running tests and writes each report
after the last attempt, even on failure or timeout. It never replaces a
file. A write error gives exit status 1 and leaves any successful report
available. Selection and build errors leave no report. Both formats omit
test arguments, environment variables and output streams. Use report
options only for execution, without `--check` or a catalog command.
Use `--json` on its own for a catalog.

### JUnit XML for CI

Use `--report-junit FILE` to produce one UTF-8 `testsuite` per run.
Each `testcase` has the stable `GROUP/CASE` ID as its `name`, the group
as its `classname`, the project-relative `file` and the declaration `line`.
Times are in seconds with nine fractional digits. The suite time sums
case times. A missing measurement omits the affected case and suite
`time` attributes.

A nonzero exit produces a `failure`. Timeouts, signals and runner errors
produce an `error`. A shared cleanup failure adds a separate error case.
Cases left by `--fail-fast` appear as `skipped`. An empty shard produces
a suite with zero tests. Upload each shard's XML to CI. Keep the JSON
reports for `--merge-reports` and `--failed-from`.

### JSON for analysis and retries

With `--report-json FILE` the JSON object has `version` (1),
`optimization` (`"-O0"` or `"-O3"`), counts `passed` and `failed`, and an
array `cases` in execution order.
With `--shard 1/2` the `shard` object has `index` 1 and `total` 2.
Its `selected` count and `selection_sha256` describe the entire selection
before splitting it. The digest covers the UTF-8 bytes of the IDs in
declaration order, each followed by one LF. The combined counts of
passed, failed and unstarted tests must add up to `selected`.
When `--fail-fast` leaves cases unstarted, `not_run` gives their count.
Only attempted cases appear in `cases`, so `--failed-from` retries just
the recorded failures. Run the original selection again to cover the rest.
Each case includes the same fields as in the catalog, plus

- `status`, one of `passed`, `failed`, `timeout`, `signal`, `process_error`,
  `setup_error` or `cleanup_error`. A nonzero exit adds `exit_code`, a
  signal adds `signal` and a process error adds `error`.
- `duration_ns`, the elapsed time in nanoseconds from launching the case
  to waiting for its exit, when the monotonic clock was available. This
  excludes suite compilation and directory cleanup.

If cleanup fails, `cleanup_failed` is true on the affected case or on
the report for shared resources.

To find the slowest measured cases, pass the file to the
[timing example](../examples/script/slowest.jhp). The second argument
limits the number of results, for example

```sh
jihoop examples/script/slowest.jhp results.json 5
```

## Rerun failed tests

After fixing a failure, use `--failed-from FILE` to select just the cases
that did not pass. Preview the selection before rerunning it.

```sh
jihoop test --list --failed-from results.json
jihoop test --offline --failed-from results.json --report-json retry.json
```

Jihoop matches exact IDs and runs them in the current declaration order.
Timeouts and setup or cleanup errors count as failures. Group names,
case IDs and `--filter` narrow the selection further. To run optional
cases, name them or add `--all`. Pass any required arguments, optimization
level and time limit again. The report supplies no command-line options.

A missing failed ID, an invalid report or an empty selection before
sharding returns status 2 before building. A passing run never causes the whole
suite to run again. Use a version 1 report within the 16 MiB file limit
and the [JSON reader's limits](api.md#decode-json).

## Check a cross-compiled file

To test a Windows build on any native host, create `tests/images.jhp`.

```text
import std.task { Context, jihoop }
import std.testing { expect_image }

pub fn test_windows(ctx: *Context) {
    let path = format(ctx.mem, f"{ctx.tmp}/hello.exe")
    jihoop(ctx, ["build", "--offline", ctx.opt, "--target", "windows",
                 "src/main.jhp", "-o", path])
    expect_image(path, "x86_64-windows")
}
```

Add `pub import "images.jhp" as images` to `tests/main.jhp` and run
`jihoop test images/windows`. `expect_image` checks the file without
running it. Both short and qualified [target names](targets.md) work.
It checks Linux static ELF segments, Jihoox JX64 images, Windows and UEFI
PE sections and macOS Mach-O load commands, including the entry point. For
[`uefi`](targets.md#x86-64-uefi) it also checks the EFI application
subsystem, empty import directories and relocation directory.
For Wasm it checks the magic bytes and version only.

For an in-memory image, `check_image(ctx.mem, bytes, target)` accepts
a `[]u8` slice and returns `Result([]u8, str)`. Success gives you the
same bytes for further comparisons. Failure gives you a diagnostic.
On [Jihoox](targets.md#x86-64-jihoox) the check uses
[`libjihoop.jx.inspect`](../lib/libjihoop/jx.jhp). It verifies both
versions, the entry kind and code offset, service bits, segment bounds
and exact file length. Use `jihoop test jihoox/header` to exercise
these checks with a hand-built image.

For Linux executables linked against system libraries, use
`expect_dynamic_image(path, target)` or
`check_dynamic_image(ctx.mem, bytes, target)`. Both validate the segments,
entry point and loader page protected by RELRO. The static and dynamic
ELF checks also verify that load segments have the target alignment and
occupy separate virtual pages, even when they share a page in the file.

To compare code size across compiler versions, call
`image_code_size(ctx.mem, bytes, target)`. It returns `Result(i64, str)`.
The count covers the executable load segment on Linux, the code bytes
before the debug area on Jihoox, the unpadded
`.text` section on Windows or UEFI, the `__text` section on macOS or the whole Wasm
module. Linux measurements also accept older layouts. Use `check_image`
or `check_dynamic_image` to check the current layout and entry point.
