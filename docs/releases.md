# Release notes

## 0.35.0

[Install Jihoop](https://jihoop-lang.github.io/jihoop/#install) to get the
compiler, standard library and manual together. The [GitHub release](https://github.com/jihoop-lang/jihoop/releases/tag/v0.35.0)
provides five standalone compilers and their checksums. Use the matching
0.35.0 libraries with these compilers.

### Try a pattern before changing a validation rule

```sh
jihoop regex example '#[0-9]{2}'
jihoop regex compare '#[0-9]{2,4}' '#[0-9]{3,5}'
```

The first command prints `"#00"`. The second finds the shortest ticket the
new rule would reject (`#00`) and the shortest one it would add (`#00000`).
It exits with status 1 because the rules differ. [Compare full matches](regex-analysis.md),
lint a replacement template or export a certificate with `jihoop regex prove`.
For supported patterns, `--cubical` generates a proof about the resulting
automata. The proof relies on the translation from patterns to automata.

### Use the new standard library modules

- **Search Unicode text.** [`std.regex`](regex.md) supports named captures,
  overlapping matches, replacement callbacks, pattern sets, tokenization and
  byte streams. Match Unicode 18 properties with `\p{Hangul}`, consume a grapheme
  with `\X` and [match NFC spellings](regex-nfc.md) with original byte offsets.
  [Lookaround](regex-lookaround.md) uses a separate whole-input API.
- **Read a record.** [`static_extract`](regex-static.md) checks literal patterns
  and capture names at build time. [Convert captures](regex-extract.md) to
  numbers, dates and optional fields at runtime. The [editor](compiler.md#edit-a-regular-expression)
  can complete names and navigate to the corresponding field.
- **Handle dates and large integers.** [`std.date`](api.md#dates-and-times)
  parses Gregorian dates and timestamps with UTC offsets.
  [`std.bigint`](api.md#arbitrary-precision-integers) supports signed and
  unsigned arithmetic. Use `json.as_bigint` to read a large JSON integer
  directly from its decimal digits.

On x86-64 or AArch64 Linux, try the [typed ticket example](../examples/script/regex_extract.jhp)
from a `v0.35.0` checkout.

```sh
./bootstrap/stage1
out/jihoop examples/script/regex_extract.jhp
out/jihoop doc regex
```

## 0.34.0

[Install Jihoop](https://jihoop-lang.github.io/jihoop/#install) to get the
compiler, libraries and manual together. The [GitHub release](https://github.com/jihoop-lang/jihoop/releases/tag/v0.34.0)
provides standalone compilers and checksums. Use the libraries from the
same version. On x86-64 or AArch64 Linux, you can also build from a
`v0.34.0` checkout and use it in the current shell.

```sh
./bootstrap/stage1
export PATH="$PWD/out:$PATH"
jihoop --version
```

- **Check a draft and review fixes.** Pipe the unsaved file into
  `jihoop check --stdin-file src/main.jhp` to keep the project's import
  paths and proof requirements. For a saved file, [preview a patch](compiler.md#preview-and-apply-fixes)
  with `jihoop fix src/main.jhp`. The [editor action](compiler.md#fix-all-in-the-current-file)
  checks the current document before offering the edits.
- **Edit Unicode text.** The [interactive prompt](compiler.md#interactive-prompt)
  moves and erases a whole grapheme at a time, including Hangul jamo
  and joined emoji. Use [`std.grapheme.clusters`](../examples/script/graphemes.jhp)
  to walk the same boundaries without copying the input.
- **Check more bounds across helpers.** The compiler tracks bounds through
  [nested loops and chains of calls](optimization.md#bounds-checks).
  Try `jihoop check --timings examples/verified_common_prefix.jhp` to see
  the cost of proving [where two slices first differ](verified-workflows.md#find-the-first-difference).
- **Run project checks.** Use `jihoop fmt --check --recursive src tests`
  on native hosts. Save [JUnit XML and JSON](testing.md#save-test-results)
  in the same test run with `--report-junit tests.xml --report-json results.json`.
- **Update the compiler.** `jihoop tool update jihoop` can rebuild the compiler
  when the installed library and the checkout have different versions of
  the allocator's dependencies.
- **Use the standard library.** Build an index for repeated
  [JSON lookups](api.md#decode-json) with `json.collect`. On [WASI](targets.md#webassembly),
  `std.time` uses the host's clock and timer services. The Node runner
  provides them. The browser playground has no timer support yet.

The [benchmarks](benchmarks.md) include raw measurements for editor
requests, compiler checks, dense integer `match`, text search and JSON,
including small inputs where a change took longer.

## 0.33.0 — recovery line

Jihoop resumes the established `.jhp` systems and proof language from
`v0.29.0` and its four compatible maintenance commits. The `.jhl` language
and the designs in versions [0.30](https://github.com/jihoop-lang/jihoop/releases/tag/v0.30.0),
[0.31](https://github.com/jihoop-lang/jihoop/releases/tag/v0.31.0), and
[0.32](https://github.com/jihoop-lang/jihoop/releases/tag/v0.32.0) remain
historical releases; their incompatible source syntax is not silently accepted.
Use the libraries shipped with this compiler. There is no new GC or required
effect annotation.

- Keep the self-hosted compiler, manual memory, native targets (including
  Jihoox JX64 and UEFI), and integrated cubical and integer verification.
- Retain pre-Aleph static-analysis improvements and narrow x86-64 byte and
  word memory instructions required by Jihoox.
- Add [recovery acceptance](../RECOVERY.md) and [verified first-maximum selection](../examples/verified_argmax.jhp)
  examples: execute the programs, replay supported proofs, and reject deliberately wrong
  contracts and theorems. Tests do not prove the whole compiler or arbitrary binaries.
- Reproduce the new Linux seeds and all five compiler downloads with the
  existing offline release procedure.

## 0.29.0

### Run a Jihoop program on Jihoox

`--target jihoox` now writes [JX64 executables](targets.md#jx64-executable-layout).
Use the compiler and library from the same checkout and rebuild the
[Jihoox boot files](https://github.com/jihoop-lang/jihoox#boot-from-the-workspace)
together. Earlier kernels can only load ELF. The new kernel can still run
compatible static ELF programs. The firmware target stays `--target uefi`.

Use `fn main(args: []str)` to receive the words after the program name.
For custom startup, import `Launch` from `libjihoop.jihoox` and use
`fn _start(launch: *Launch)`. A Jihoox executable can [request services](targets.md#request-services)
such as `--services console,files`. The default is `all`.

At the Jihoox prompt, inspect a program and rebuild the running kernel.
Enter one line at a time. Press **Tab** after `build.` to see the operations.

```jihoop
kernel.inspect("/hello").entry
let build = kernel.rebuild()
build.status()
build.wait().code
```

Use [`kernel.test(dir)` and `kernel.build(dir)`](targets.md#inspect-programs-and-run-workspace-jobs)
to test and build a project in the guest. `kernel.launch(path, args)`
preserves spaces and empty arguments.

### Complete a name at the prompt

At a fresh `jihoop repl` or Jihoox prompt, type `p` and press **Tab** to
get `print`. Define `path` and try again to see the choices. Long lists
wrap between names. Both prompts use `std.repl.complete_prompt`. Source
editors can keep using `std.repl.complete`.

## 0.28.0

The [source tag](https://github.com/jihoop-lang/jihoop/tree/v0.28.0)
has no published downloads. Version 0.29.0 includes the changes below
and updates the Jihoox executable format.

### Complete a line at the prompt

Start [`jihoop repl`](compiler.md#interactive-prompt) in a terminal and
enter `fn twice(n) = n + n`. Type `twi` and press **Tab** to complete
`twice`. Add `(` and press **Tab** again to see the parameters. Finish
the call with `21)` and press Enter to get `42`.

Tab also completes module names, public imports, fields with a visible
type, commands and file paths. Press **Ctrl+R** to search the last 32
lines, or **Right** at the end of a line to accept a suggestion. Set
`NO_COLOR` to turn off syntax colors. Piped input still works line by line.

Applications can use `std.repl` for completion, history and multiline
input. Use `jihoop repl --check` to classify a submission without running it.

### Build for Jihoox and UEFI

From a Jihoop checkout, build a user program and a firmware application.

```sh
out/jihoop build --offline --target jihoox examples/hello.jhp -o out/hello.jihoox
out/jihoop build --offline --target uefi examples/native/uefi.jhp -o out/hello.efi
```

- [Jihoox](targets.md#x86-64-jihoox) runs static x86-64 ELF programs.
  The guest compiler selects `x86_64-jihoox` by default. Use `std.thread`
  to start workers and `std.process` or `std.task` to run children.
  The library also supports RAM files, clocks and raw console input.
- [UEFI](targets.md#x86-64-uefi) applications start at `efi_main`.
  Use `libjihoop.uefi` for files, graphics, the firmware clock, the memory
  map and the handoff to a kernel. The compiler emits a relocatable
  PE32+ image and supports x86-64 device I/O in inline assembly.

### Other changes

- On Linux and Jihoox, `std.thread.cpu_count()` counts available CPUs
  and `std.thread.current_cpu()` reports where the caller is running.
  On x86-64, `std.atomic.exchange` swaps a word and returns its old value.
- Compiler self-updates work when the installed and incoming runtime
  libraries differ.

## 0.27.0

### Navigate a project from the editor

Open an `import` or `include` path through a document link. When an editor
opens or closes an override for a target-specific file, the [language
server](compiler.md#language-server) refreshes the definitions and
diagnostics that depend on it.

Select a few lines to format them in their surrounding block. The server
edits only the whitespace that needs to change, leaving other lines alone.
Editors that request partial call hierarchy results can receive up to
4,096 call sites at a time. Clients using a single response still work.

### Check a nested dependency locally

For an app that imports `gui`, which in turn uses `image`, try the
following commands after committing the revisions in both libraries.

```sh
jihoop fetch --local gui/image ../image --local gui ../gui
jihoop path gui/image
jihoop fetch --locked --offline
```

The [package manager](packages.md) resolves the child through the parent's
manifest. A revision can populate a new lockfile. A moving branch or tag
still needs a matching lock entry. The order of the two `--local`
arguments does not matter.

### Other changes

- The compiler accepts more valid matches on borrowed values and keeps
  range information for small packed fields across repeated loads.
  Writes through an alias invalidate the affected information.
- Functions with large arrays use less of the symbolic execution budget
  at branches. The existing storage and work limits still apply.
- Builds, `fmt --write` and task file replacement support long filenames
  without extending the destination name to make a temporary file.
- Searches for documentation, tools and tests split terms on Unicode
  whitespace. The standard library exposes `std.text.unicode_space`.
- The browser playground remembers edited examples when you switch
  languages or use Back and Forward. The address contains the lesson
  and language, keeping your code out of the link.

## 0.26.0

### Prove bounds and division before running

**Breaking change.** Jihoop now rejects a program when it cannot prove
an array index, slice range, required non-null pointer or closure call
safe. It also checks integer division and remainder for a zero divisor
and signed overflow. The default applies at both `-O0` and `-O3`, including
scripts, `eval`, project tasks, tests and Jihoop code linked with C.

For example, an argument count can be larger than a two-element array.
Choose a result for that case before reading the element.

```jihoop check
fn main(argc: i64) -> i64 {
    let values = [7, 42]
    if argc < 0 || argc >= values.len { return 0 }
    values[argc]
}
```

The branch you wrote stays in the program. The compiler adds no second
test before the load. Compare `out/jihoop emit-core examples/static_bounds.jhp`
with `out/jihoop emit-core --runtime-checks examples/static_bounds.jhp`.
The default Core contains no `bounds`, `index` or `endpoint` instructions.

On Linux x86-64, these are the combined counts of those three instructions
when Jihoop 0.26.0 compiles its own `compiler/main.jhp`. Each instruction
counts once regardless of how often it executes.

| Core | `--runtime-checks` | Default |
| --- | ---: | ---: |
| `-O0` | 1,184 | 0 |
| `-O3` | 967 | 0 |

To reproduce a count, run the following command with or without
`--runtime-checks`. Change `-O0` to `-O3` for optimized Core.

```sh
out/jihoop emit-core --offline -O0 --runtime-checks compiler/main.jhp |
  awk '/^  (bounds|index|endpoint) %/ { n++ } END { print n + 0 }'
```

### Moving an existing project

- Run `jihoop check` first. The [proof rules](safety.md#require-bounds-at-compile-time)
  follow branches, loops, argument ranges and results. If the compiler
  cannot prove a bound, handle the other case explicitly or give a
  function a precondition that every caller can prove.
- To run older code during migration, request `--runtime-checks` explicitly.
  Use `--runtime-errors` with `build` or `run` for [source diagnostics](compiler.md#understand-an-error-during-a-run).
- On Wasm, the default [stack layout](optimization.md#webassembly-code-generation)
  isolates frames without an extra limit branch. Pass `--static-safety`
  to also require a finite bound on linear-memory stack use. The compiler
  cannot guarantee native stack capacity, raw storage validity, C behavior
  or successful host calls.

## 0.25.0

### Smaller programs with the usual build command

Run `out/jihoop build examples/hello.jhp -o out/hello` on Linux x86-64.
The complete executable now takes 818 bytes, down from 5,595 in 0.24.0.
With `-O3` it takes 550 bytes, down from 4,520. Building the same 0.24.0
compiler sources produces files 62–75% smaller at the default level and
30–45% smaller at `-O3` across the five targets, rounded to whole percentages.
See the [file sizes and commands](optimization.md#code-size) to compare
your own program using the `--files` option in `bench/code_size.jhp`.

Default builds keep named variables in stable frame locations for
debugging. Anonymous values can use registers, Wasm locals or the operand
stack. Both levels can combine short-circuit tests, reuse a result
directly and initialize consecutive words together.

### What changed on each target

- Linux puts less padding between file segments while keeping separate
  memory pages for code, literals and writable data. Native executables
  can leave trailing zero-filled data to the loader.
- x86-64 uses shorter branches and memory operands. AArch64 can reuse
  argument registers, pair frame accesses and load constants in fewer
  instructions.
- Windows packs sections on 512-byte file boundaries. Windows and macOS
  skip argument conversion when `main` does not receive `argv`. On macOS
  a program without imports or writable globals can omit a 16 KiB page.
- Wasm can pass up to eight words directly to a known function and leave
  long runs of zeros out of the data segments.

## 0.24.0

### Check a callback and reuse the proof

You can now prove that `xs |> count(fn x => x > limit)` returns a
number between zero and the length of the slice. The compiler checks
the selected loop and predicate for every value of the captured limit.
Run `out/jihoop check --explain examples/verified_count.jhp` in the
source tree to see the inferred bounds.

On sorted input, the [walkthrough](verified-workflows.md) replaces
that scan with binary search. It proves that both implementations
give the same count, then uses the equality to keep a caller's
`Fin` index and its bounds proof.

### Write and verify higher-order functions

- [Runtime closures](language.md#return-a-closure) can copy captures
  with `fn[N]` or borrow local values for a call with `fn[&N]`.
  Use `pure` or `readonly` to restrict the effects of a function or
  a compile-time callback. The compiler checks the bound through calls.
- [Generic contracts](symbolic.md) are checked per specialization.
  Use signed predicates and compile-time callbacks in contracts and
  loop invariants. The [kernel](kernel.md) also supports finite records,
  `Option` and `Result` in proofs.
- Use `std.verified.functional` for `map`, `filter`, `find`, `count`
  and left folds over `i64` slices. A traversal certificate records
  the result at each prefix. See how [count and filter](../examples/count_filter.jhp)
  agree on unsorted inputs with repeated values.
- [Dependent pattern matching and induction](families.md) can
  generalize a changing accumulator. [Functor laws](functors.md)
  let you reuse proofs of identity and composition for nested data.

### Check the result independently

Use `jproof` to check a traversal against its Core and a cubical proof
against its expected goals. For supported integer and bit-vector
programs, [compare the original and optimized Core](optimization.md)
before relying on a rewrite. This comparison stops at Core and does
not verify the generated machine code.

## 0.23.0

### Check projects and generated code faster

The compiler indexes large scopes and does less work when control-flow
paths meet or a program copies a large record. In
[paired measurements against 0.22.1](benchmarks.md#check-time-in-the-development-compiler),
the median time for `check --offline` fell from 3.83 s to 1.85 s on
Jihoop's source and from 2.75 s to 0.99 s on Jem. The much larger
speedup for a record with 20,000 fields applies to generated code.

### Work with the editor and CI

- [Fold code and expand selections](compiler.md#fold-code) in editors
  that request LSP folding and selection ranges. Restart your language
  server after updating the compiler.
- Collect [JSON Lines diagnostics](compiler.md#read-check-diagnostics-in-ci)
  with `jihoop check --diagnostics-json main.jhp`. The usual explanation
  stays on standard error. Use the exit code to detect failure.
- [Split tests between workers](testing.md#split-tests-across-ci-jobs)
  with `--shard 1/2` and `--shard 2/2`. Give each worker its own report.
  Use `jihoop test --merge-reports one.json two.json > combined.json`
  before retrying failures with `--failed-from combined.json`.
  Use `--fail-fast` to stop a worker on its first failure.
- Inspect [locked dependencies](packages.md#inspect-the-dependency-graph-offline)
  offline with `jihoop deps --tree` or `jihoop deps --json`.

### Update programs and scripts

- [Compound assignments](language.md#compound-assignments) now include
  `/=`, `%=`, `&=`, `|=`, `^=`, `<<=` and `>>=`. The destination is evaluated
  once. A `u8` shift also accepts a computed `i64` count.
- The C compiler supports [C11 generic selection](c.md#select-an-expression-by-type)
  and hexadecimal floating constants. It distinguishes integer ranks even
  when two types have the same size on the target.
- Select a subtree with `std.json.pointer`, encode it with `std.json.encode`
  and write CSV fields with `std.csv.encode_row`. Try the
  [JSON and CSV examples](script.md#process-json-and-csv).

## 0.22.1

Use this patch for the 0.22 release. Two outdated test expectations blocked
the 0.22.0 release before packaging. The language and library APIs are
unchanged from 0.22.0.

The tree proofs now check the exact short-circuit code that returns false
for a null link. The text tests check that the compiler rejects
`zeroed(str)[0]` and that indexing an empty view selected at runtime traps.

## 0.22.0

### Upgrade code that manages memory

Run `jihoop check` on existing projects. Even ordinary functions must
establish the preconditions of calls. For example, guard against an empty
slice before calling a function that requires `xs.len > 0`.

The compiler can now reject leaks on early returns, uses after release
and accesses outside known allocations. You still manage memory manually.
Pointer arithmetic and foreign calls can hide aliases. See
[what the checks cover](safety.md#know-what-was-proved).

- For a local arena, replace separate cleanup calls on each return path
  with `defer release(mem)` just after `let mem = arena()`.
  [Deferred calls](language.md#release-storage-when-a-block-ends) run in
  reverse order on normal block exits. Traps and process exits skip them.
  Keep returned views in storage that outlives the call.
- Use `std.arena.alloc_slice` for a writable allocation with a length.
- `std.io.exit` and `std.io.fatal` now return `never`. Remove unreachable
  fallback statements after those calls.

### Choose where to require proofs

Use a `verified module`, `--verified` for an input file and its includes,
or `verified()` in [project.jhp](project.md) for selected files and
directories. Imported modules keep their own proof requirements.
A missing proof or unsupported operation in a required scope stops
compilation. Try `jihoop check --verified --explain examples/manual_memory.jhp`
in the checkout. `jproof` can [replay arena transfers](safety.md#replay-a-transfer).

Use [`Fin(n)` and `Vec(i64, n)`](safety.md#check-an-index-at-the-call-site)
to check an index and a slice length at a call. A [`Sigma` result](kernel.md#use-a-proof-in-a-program)
gives a cubical proof access to both the value and its evidence. The
executable returns just the value. At `-O3`, the compiler can omit a proven
subscript check in a private function with a refined input. Public entries
and proof-carrying Core keep it.

### Install an application with a helper

On Linux, `jihoop install jwc` installs JWC and its desktop shell together.
Declare a [companion program](tools.md#include-runtime-files) with
`companion("src/worker.jhp", "hello-worker")` in `resources()`.
`jihoop stage` and `jihoop install` build both programs for the same target.
Only the main command is public.

Upgrade the compiler and standard library together before using the new
manifest declarations. If you match every case of `std.package.Resource`,
add a `companion` case.

### Restore transitive dependencies offline

Use `jihoop deps --cache` to find a missing Git pin. If the pin belongs
to another package, `jihoop fetch --locked` now accepts its full key in
`--local`, such as `--local gui/image ../image`. See
[local Git sources](packages.md#testing-changes-across-repositories).

## 0.21.1

Rebuild your [AArch64 Linux](targets.md#native-code) programs to get
smaller executables. The starter from `jihoop init hello` shrinks from
66,768 to 1,488 bytes with the default settings and from 65,964 to
684 bytes with `-O3`. The new layout works on Linux systems with 4, 16
or 64 KiB pages.

The linker also preserves the alignment requested by input objects.
Function pointers and C callbacks use the final code address even when
the code starts partway through a page.

## 0.21.0

### Debug a program and follow its calls

Build with `jihoop build -g examples/tree.jhp -o out/tree` to step through
source lines on Linux. At the default optimization level, a debugger can
also inspect parameters and local variables. For a WASI module, use
`-g --target wasm32` to map instructions back to Jihoop and C source lines.
See the [compiler guide](compiler.md) for worked examples.

The language server now supports type definitions, call hierarchies,
inlay hints and semantic highlighting. Editors can request references
in batches and use UTF-8, UTF-16 or UTF-32 positions.

### Inspect a change and rerun failures

- Preview edits with `jihoop fmt --diff main.jhp`.
- Save [test results and timings](testing.md) with
  `jihoop test --report-json results.json`. After fixing a failure, run
  `jihoop test --failed-from results.json` to retry the failed cases.
- Use [`jihoop fetch --locked`](packages.md) to check and fetch the
  recorded dependencies without changing the lock file. Inspect local
  checkouts with `jihoop deps --cache`.

### Read data and write generic functions

Use `std.csv` to read quoted fields and `std.input.parse_f64` to read
decimal measurements. JSON errors include the byte offset, line and
column. Try the [decimal and CSV examples](api.md) in the playground.

The compiler uses more type information from later pipeline stages,
callbacks and the destination of an expression. Optimized builds also
improve copies and fills on x86-64, AArch64 and WebAssembly.

## 0.20.1

This release removes `jihoop migrate` and `jihoop init --migrate`.
The compiler now looks only for [`project.jhp`](project.md) when finding
a project or its dependencies. It ignores existing `jihoop.jihoop` files.
Use `jihoop init hello` to start a new project.

## 0.20.0

Write the application, its build and its tests in Jihoop. The native
compiler now handles the work of Jihoop Script, jbuild and jpm.
[Install the compiler and standard library](https://jihoop-lang.github.io/jihoop/#install),
then try a small project.

```sh
jihoop init hello
jihoop -C hello test --list
jihoop -C hello ci --offline
```

The CI job checks the program, runs the greeting test at `-O0` and `-O3`
and builds the executable. Edit `hello/ci.jhp` to change those steps.

### Upgrading from 0.19

- Run [scripts](script.md) with `jihoop file.jhp`. Port old `.jhps` code,
  including extension scripts, to the same language as the application.
- Declare dependencies in [project.jhp](project.md). Use `std.package.git`
  with a Git URL or `path` for local dependencies.
- Move jbuild targets into [build.jhp and ci.jhp](tasks.md). Register
  [test groups](testing.md) with `pub import`, then run
  `jihoop test --groups` and `jihoop ci`.
- Use [jihoop install and jihoop tool](tools.md) to install from source.
  The new store keeps its own receipts. Follow the migration steps there
  before retiring commands managed by jpm. Use `jihoop tool search` to
  browse the built-in catalog and `jihoop tool doctor` to check installed
  commands. The earlier jpm terminal browser and binary installer remain
  available in its archived repository.

## 0.19.0

Start with [six lessons](https://jihoop-lang.github.io/jihoop/#learn)
or run `jihoop learn`. Each answer is a real Jihoop program. The
[six challenges](https://jihoop-lang.github.io/jihoop/#challenges)
take you from a list of numbers to a proof that reversing three items
twice restores the original array.

- Run `jihoop eval '6 * 7'` or try `jihoop repl`. Define
  `fn square(n) = n * n` and enter `[for n in 1..4 => square(n)]`.
  [Programs](start.md) can mix declarations with statements in the
  entry file. The compiler supplies `main` when you leave it out.
  A [recursive function](../examples/learn/triangles.jhp) can infer its
  result from a base case before the first recursive call.
- Use [ranges and comprehensions](language.md) to transform arrays,
  filter with `if` or extract matching values with `if let`. Use `?` to
  pass a missing value or error back to the caller. A direct callback
  can read a local variable without allocating a closure.
  Use `std.slice.filter` and `transform` to [keep a new slice](../examples/learn/alerts.jhp)
  when you only know the input length at runtime.
- Read [program input](api.md), parse numbers and work with words,
  lines and counted text. Use `println(f"score={n}")` for output or
  [save a message](../examples/learn/message.jhp) with `format` in an
  arena you own.
- [Ask for a goal](tactics.md) with `by ?`. A failed finite decision
  can show the inputs that break the claim. Use `by contract` with
  verified calls and state claims over fixed integer arrays. The
  [cubical kernel and independent checker](kernel.md) still check
  the resulting proofs. The kernel can skip a cache lookup when it knows
  a variable is absent. Its trust rules and work limits stay the same.
- [Find a command](compiler.md) with `jihoop help run`. A source
  excerpt marks the error. Look up a code with `jihoop help JH1002`.
  Try the proposed fixes in the editor or playground. Interactive runs
  can show the actual index and length or the operands of a failed
  division. Use `--runtime-errors` to include those checks and excerpts
  in a saved executable.
- The compiler reuses temporary storage, simplifies fewer unchanged
  instructions and can omit checks on proven array indices. Ordinary
  optimized builds keep runtime excerpts out of the executable.
  [Jihoop's C driver](c.md) can build the
  [independent translator](https://github.com/jihoop-lang/jihoop-boot)
  with `open_memstream` and `fwrite`.

### Upgrading from 0.18

- A block function can infer its last value as the result. Use a final
  `;` or `-> ()` when a procedure should discard that value.
- A list of quoted strings can infer an array of `str`. Retain an explicit
  `[2]*u8` for a pair of C pointers. Use `text[n..]` for a suffix.
  Byte offsets on raw C pointers need an explicit pointer type.
- Rename identifiers that conflict with new syntax or `str`. A function
  returning a view of its own local array may now fail to compile. Return
  the array by value or borrow the caller's storage. These checks cover
  common mistakes, with raw pointer lifetimes still up to you.

## 0.18.1

The 0.18.0 release check stopped before publishing downloads. Its test
expected the old proof count for the [verified library](../examples/verified_library.jhp).
Stable insertion sort adds one proof that each swap moves a larger key
past a smaller one. Run `jbuild test obligations/mixed stability/linear`
to replay all 500 linear proofs and 25 heap paths and compare stable
and ordinary permutations. The verification rules are unchanged.

## 0.18.0

- [Recheck cubical theorems](kernel.md#independent-cubical-replay) with
  the standalone `jproof` checker. Export proofs with `--cubical-proof`
  and the statements you want to check with `--cubical-goals`. Use
  `--theorem` to select one theorem and `--trust-summary` to see which
  rules it uses. The [playground](https://jihoop-lang.github.io/jihoop/#playground)
  offers matching proofs and goals for the original examples.
- Write [Glue systems](cubical.md) over overlapping faces and use
  universe parameters on [higher inductive families](hit.md).
  [Nested induction](nested.md) now handles recursive values under
  function fields. The checker can infer more universe levels and
  hidden arguments under binders.
- Use [proof tactics](tactics.md) to build dependent paths, rewrite
  hypotheses and search with local lemmas. Try `ring` for polynomial
  identities, `omega` for integer cases and `bv_decide` for bit vectors.
  `grind` can combine these results with equality reasoning.
- [Verify integer programs](symbolic.md) with signed division,
  recursive calls, slice snapshots and loop invariants. The integer
  solver can reuse rounded bounds and report a concrete counterexample
  after checking it against every condition on the path. The search
  has [limits](symbolic.md#limits).
- Run the [stable sort example](../examples/verified_agreement.jhp)
  to compare a combined sort and search with separate calls. The
  proofs identify both range boundaries, the sorted values and the
  original positions of duplicates at valid indices.

## 0.17.0

- Run the native [language server](compiler.md#language-server) with
  `jihoop lsp`. Check unsaved documents and their imports, jump to
  definitions, find references and inspect types and proof goals.
- Request completion and signature help while typing. The server also
  offers symbol search, highlights, checked rename edits and formatting.
  It reports the first compiler error per check. Open the files you
  want to rename together.
- For a shared session across Jihoop and Script, start `jihoop-script lsp`
  from [Jihoop Script 0.3.0](https://github.com/jihoop-lang/jihoop-script).
  Use `JIHOOP_SCRIPT` to select that runtime when starting `jihoop lsp` instead.

## 0.16.1

- [Git dependencies](packages.md) now discard temporary reference files
  and incomplete checkouts if Git cannot start, including between
  `git init` and `git fetch`. The existing checkouts, manifest and lock
  stay intact. Restore Git on `PATH` and retry the command.

## 0.16.0

- Write a [module signature](modules.md#module-signatures) with required
  types and functions. Use `implements` to check a platform driver, or
  pass a module to `module Pairs(comptime R: Reader)`. Each instance
  calls its implementation directly.
- Mark individual [record and union fields](modules.md#publish-an-interface)
  `private`. Fields remain public by default. Existing code can keep
  using `private`, `signature` and `implements` as identifiers.
- Pass several [compile-time callbacks](language.md#types-and-functions-as-compile-time-arguments)
  after the ordinary arguments. The compiler can infer types from all
  the callbacks and distinguishes their order when sharing generated code.
- Use [processes, paths and clocks](targets.md#native-processes-and-paths)
  on Linux, macOS and Windows. Capture output, set a working directory,
  or limit the lifetime of a child process. Qualified targets such as
  `aarch64-macos` and `x86_64-windows` work alongside the short names.
- Use [threads and terminals](targets.md#native-threads-and-terminals)
  on all three systems. Migrate code that inspected native storage to
  `thread.joinable(&task)` and `terminal.RawMode.active`. The saved
  terminal settings and thread storage are private. Use
  `os_retryable_io` to recognize a temporary failure on a nonblocking pipe.

## 0.15.0

- Run `jihoop` and `jproof` on [Apple Silicon Macs and Windows x64](targets.md#macos-and-windows).
  The [complete downloads](https://jihoop-lang.github.io/jihoop/#install)
  include both tools, the libraries and the offline manuals.
- Cross-compile with `--target macos` for arm64 Mach-O or `--target windows`
  for x64 PE32+. The compiler writes the executable directly. Use
  `.macos.jhp` and `.windows.jhp` siblings for platform-specific imports.
- Create projects, resolve Git dependencies and run programs with UTF-8
  paths and arguments. Windows project builds write `out/NAME.exe`.
  `jihoop cc` defaults to `a.exe` on Windows and `a.out` on macOS.
- [C source builds](c.md) use 32-bit `long` on Windows and 64-bit `long`
  on macOS. `std.ffi` supports native libraries and callbacks on both.
  ELF object linking, raw Linux system calls and `--watch` remain Linux-only.

## 0.14.2

- `jihoop cc` can build [jihoop-boot](c.md#build-the-bootstrap-translator)
  from its original C sources. With both checkouts side by side,
  `jbuild test cc-boot/translator` builds the translator with `jihoop cc`
  and the system C compiler, then compares the C they generate for Jihoop
  byte for byte.
- C source builds support [variadic functions and streams](c.md#variadic-functions-and-streams).
  Use `<stdarg.h>` for promoted scalar arguments and `vfprintf` or
  `vsnprintf` to forward them. Linux programs can open, seek and read
  files and resolve paths with `realpath`.
- Standalone C programs reuse memory for allocations up to 1024 bytes.
  Integer conversions set `errno` to `ERANGE` on overflow.
- For an [independent check of both Linux seeds](bootstrap.md#independent-seed-comparison)
  on x86-64 Linux, run `../jihoop-boot/verify .` with a trusted system C
  compiler. This optional check never runs either seed.

## 0.14.1

- `jihoop update NAME --local DIR` can reuse a dependency resolved
  earlier in the same run. For example, adding a component that uses
  the same `gui` branch as the application now works offline. Other
  [matching pins](packages.md#testing-changes-across-repositories) stay fixed.
- The package resolver runs Git by its path in `PATH`. Wrapper scripts
  can use `$0` to find their own files even when output is redirected.
- [`std.utf8.encode`](api.md) writes a Unicode scalar into a four-byte
  buffer. On Linux, [`std.socket_stream`](targets.md#unix-sockets-and-shared-memory)
  keeps partial messages and received descriptors in order across reads.
  The Linux library also adds local listeners, nonblocking pipes and
  reads at a fixed offset that preserve the file position.
- Source installs through jbuild now include the compiler libraries,
  offline manuals and license.

## 0.14.0

Jihoop can now [import C headers](c.md#import-a-c-header) and compile
C and Jihoop in one command. Try `import "stdlib.h" as c` in the
[playground](https://jihoop-lang.github.io/jihoop/?example=c_import#playground)
or run the [JSON example](../examples/c/json/main.jhp) from a checkout.
It imports [jsmn 1.1.0](../examples/c/json/jsmn.h) unchanged. The program
uses the parser's own structs, enum constants and functions to print `42`.

```sh
jbuild build
out/jihoop run examples/c/json/main.jhp -- '{"answer":42}'
```

### Compile for Linux and WASI

- Use `jihoop cc` for C programs or pass `.c` files to `build`, `check`,
  `run` and `emit-core`. Add `--project` to use the Jihoop entry from
  [the manifest](../examples/c/project.jhp).
- Share a header across modules and call a matching public Jihoop
  function from C. Use `translate-c` to save an editable list of
  re-exports with type comments. Keep the header alongside the project.
- Inspect expanded tokens with `cc -E`. The preprocessor supports variadic
  macros, stringification and token pasting. The bundled library includes
  string operations, integer conversion, allocation and formatted output.
  Call `printf`, `snprintf` and `sprintf` directly from Jihoop with
  [compile-time format checks](../tests/c/print.jhp).

### Link on Linux

Build a [Jihoop function](../examples/c/quote.jhp) into a static library
and call it from [C](../examples/c/shop.c). This prints `Tea: 42.00`.

```sh
out/jihoop build -c -O3 examples/c/quote.jhp -o out/quote.o
out/jihoop ar rcs out/libquote.a out/quote.o
out/jihoop run examples/c/shop.c -Lout -lquote
```

The built-in linker accepts compatible x86-64 or AArch64 ELF objects
and regular archives. Use `cc -c` to export a C object. Both kinds of
object can also be linked with a system C driver. Pass records by pointer
at the native ABI boundary. C support is experimental and covers a
[subset of C and its library](c.md#language-and-library-limits).

## 0.13.0

What's the first place you can insert another `2` in `[1, 2, 2, 4]`
and keep it sorted? The new
[`lower_bound`](../lib/std/verified/bounds.jhp) returns index `1`, before
the first equal key. Its contract guarantees that every earlier element
is smaller and every element from that index onward is at least the key.
In the [playground](https://jihoop-lang.github.io/jihoop/?example=lower_bound#playground),
change `a[mid] < key` to `a[mid] <= key` to see which loop invariant fails.

### Reuse a proof

- Write [`forall` and `exists` over slice ranges](symbolic.md#quantify-over-a-slice)
  and fixed ranges. Share predicates with `pub ghost` and use `infer` to
  propose a bound and a termination measure for a simple counter loop.
- Use a verified scalar function's [signed integer contract](kernel.md#signed-integer-contracts-as-theorems)
  in a theorem. `certificate(f)` covers every `Int64` input satisfying
  the precondition. If the function has a precondition, pass its proof
  as the last argument.
- Inspect [goals and suggested lemmas](tactics.md#inspect-goals-and-search-for-lemmas)
  with `--goals`, `--goal-at` or the **Goals** button in the
  [playground](https://jihoop-lang.github.io/jihoop/?example=proof_search#playground).
  `apply?` and `exact?` can find checked certificates. Use
  [`calc`, `congr` and `simp`](tactics.md#equations) to prove equations.

Run `out/jihoop check --goals examples/signed_certificate.jhp` to see
how the proof of `successor` uses the contract of `next`.

### Check a proof independently

From a checkout, check the search routine and its two callers together.

```sh
jbuild build jproof
out/jihoop check --vc-core out/bounds.jvir examples/verified_lower_bound.jhp
out/jihoop check --vc-proof out/bounds.jvc examples/verified_lower_bound.jhp
out/jproof out/bounds.jvc out/bounds.jvir
```

`jproof` [reconstructs verification conditions](separation.md#reconstruct-verification-conditions-from-core)
from the unoptimized Core. It reports `matched expected Core` when the
proof checks and the program matches the supplied `.jvir`. When checking
someone else's proof, generate the `.jvir` from a trusted copy of the
intended program for the same target. Source translation and machine code
are outside this check.

### Upgrading from 0.12.0

Update the compiler, `jproof`, libraries and manual together with the
[installer](https://jihoop-lang.github.io/jihoop/#install). Older checkers
cannot read `.jvc` files or the new [rounding records](separation.md#certificate-formats-and-trust)
in some `--proof` files. You can continue to use `--proof` for arithmetic
and heap witnesses. Use `--vc-proof` separately, without `-O3` or an
incremental session.

## 0.12.0

Jihoop can now check that binary search terminates and returns a matching
index or reports absence for every sorted `i64` slice, including empty
slices and duplicate keys. Try [changing the loop in your browser](https://jihoop-lang.github.io/jihoop/?example=binary_search#playground).
Replacing `lo = mid + 1` with `lo = mid` leaves a one-element interval
unchanged. The checker reports that the loop measure may fail to decrease.

### What you can check

- A `verified fn` can implement a [finite specification](kernel.md) or
  state its own `requires` and `ensures` clauses. The [integer checker](symbolic.md)
  follows branches, proves signed bounds and checks loop invariants and
  termination. `check --explain` shows the proof or the failing path.
  A concrete counterexample appears when the checker can validate one.
- [Slices](language.md#slices) borrow storage with a length. Write
  `xs[lo..hi]` for a half-open range, `[]T` for a read-only view and
  `[var]T` for a writable view. [Binary search](memory.md#binary-search-on-a-slice)
  uses an arbitrary position to prove that every match stays in range.
  The [benchmark](benchmarks.md) compares the optimized code with and
  without its verification annotations.
- [Memory contracts](heap.md) cover buffer contents, cell permissions,
  allocation and release. [Structural checks](structural.md) cover list
  reversal, search tree updates and insertion sort. The kernel checks
  insertion laws for functional AVL and 2–3 trees at arbitrary heights.
  The comparison with whole mutable insertions covers inputs through eight nodes.
- Export arithmetic and heap witnesses with `--proof` and check them
  independently with `jproof`. The separate [`--pcc` backend](pcc.md)
  checks a restricted set of commands, including branches, helper calls,
  arrays and slices, and embeds evidence in Linux ELF or WASI files.
- [Standard library additions](api.md#slices-and-collections) include
  `std.slice`, `std.vec`, `std.string`, `std.sort` and `std.hashmap`.
  Use [`jihoop fmt`](compiler.md#format-source) to print formatted source,
  `--check` to check files or `--write` to update them on Linux.

### Upgrading from 0.11.0

Update the compiler, library and manual together. The [website downloads](https://jihoop-lang.github.io/jihoop/#install)
include `jproof`. GitHub release assets contain the standalone compilers
and checksums. Rename uses of `slice_from` that conflict with the new
built-in. Keep backing storage live and supply a valid allocation when
constructing a slice from a pointer. Ordinary callers must satisfy
preconditions such as sorted input. An arithmetic certificate covers
its recorded obligations, while the symbolic checker supplies the model.

From a source checkout, check the library and its caller together.

```sh
jbuild build jproof
out/jihoop check --explain --proof out/search.jpc examples/verified_search.jhp
out/jproof out/search.jpc
out/jihoop run -O3 examples/verified_search.jhp
```

## 0.11.0

- [Numbers](language.md#scalars-and-operators) now include `i8`, `i16`,
  `i32`, `u64`, `f32` and `f64`. Use `float_sqrt` for square roots and
  `std.number` for decimal output.
- [Fixed arrays and unions](language.md#fixed-arrays-and-unions) describe
  inline buffers and overlapping fields. Array indexing checks bounds.
- [Typed function pointers and explicit SIMD](language.md#function-pointers-and-simd)
  work on all three targets. Try `jihoop run examples/samples.jhp`.
- [Linux C calls](targets.md#calling-c-on-linux) accept mixed scalar
  arguments and floating-point results through `cfn`. Use `std.ffi.bind`
  for a typed slot and `c_callback` for a Jihoop callback. Pass records
  by pointer. The raw `c_call` interface remains available.
- [Library helpers](api.md#numbers-bytes-and-native-code) read bounded
  files, decode UTF-8, query environment entries, pass file descriptors
  and map shared files.

Update the compiler, libraries and manual together. Rename declarations
that collide with the new scalar and vector types, `float_sqrt` or
`c_callback`. Integer literals default to `i64` and decimal fractions to
`f64`. A Wasm runtime needs SIMD for programs using vector arithmetic.

## 0.10.0

[Call shared libraries on Linux](targets.md#calling-c-on-linux) with
`std.ffi` and `c_call`. Check C field layouts with `u16`, `u32` and `offset_of`.
Programs without loader calls still build statically. Rename declarations
that use these new built-in names or `c_loader` before upgrading.
Named record literals initialize every field exactly once.

Use `jihoop` for `.jhp` programs and kernel proofs. For `.jhps` files and the
REPL, install the `jihoop-script` command from [Jihoop Script](https://github.com/jihoop-lang/jihoop-script).
To keep existing `@libmath/` imports, add [libmath](https://jihoop-lang.github.io/libmath/docs/math/)
to the project once.

```sh
jihoop add libmath git https://github.com/jihoop-lang/libmath.git branch main
jihoop fetch
```

## 0.9.0

- [Parameterized modules](modules.md#parameterized-modules) share definitions
  and proofs across structures. The [group example](https://github.com/jihoop-lang/libmath/blob/main/examples/modules/groups.jhp)
  proves a law once for an arbitrary group and uses it for integers and bits.
  A parameterized module accepts `def`, `theorem` and `opaque` members.
  Ordinary modules can also contain runtime functions and nested modules.
- [Imports](modules.md) now support dotted paths, grouped imports and public
  namespace aliases. Use `import std` to call `std.io.println`, or bring
  just `println` into a block with `open std.io { println }`.
- [Check sessions](compiler.md#check-sessions) keep checked modules in memory.
  On Linux, `jihoop check --watch main.jhp` rechecks edits as you save and
  keeps watching after an error. With `--incremental`, send a newline on
  standard input to request another check. On WASI the first error ends
  the session.
- [Linux threads and terminals](targets.md#native-threads-and-terminals)
  provide typed workers with guarded stacks, acquire and release operations
  and raw terminal I/O. Import `std.thread`, `std.atomic` or `std.terminal`
  explicitly. The `std` entry point stays portable.

### Upgrading from 0.8

Existing file imports still work. For example, `import "@std/io.jhp" as io`
and `import std.io` bind the same module. To support `import mylib` in
clients, add a `mod.jhp` at the root of the `mylib` package and use
`pub import` to expose its interface. Update the compiler and
[installed libraries](packages.md#installed-libraries) together to get
the new entry points for `std`, `libmath` and `libjihoop`.

## 0.8.0

- [Modules](modules.md) give each file its own names. Declarations and
  imports are private by default. Use `pub` for the public interface and
  `pub import` for re-exports. Import a file under a local alias, pick
  names or open its public interface with `*`. A type or proof keeps its
  identity across every import path.
- [Installed libraries](packages.md#installed-libraries) now have separate
  roots. `JIHOOP_LIB` points at the parent of `std/`, `libmath/` and
  `libjihoop/`. A declared dependency can override the installed
  `libmath`. The [library reference](api.md) shows the public interface.
- [Transfinite cardinals](https://jihoop-lang.github.io/libmath/docs/cardinal/) covers countability, the Hartogs
  construction, alephs, beths and iterated limits. The two manuals include
  searchable diagrams and executable examples.

### Migrating from 0.7

| Old source | 0.8 source |
| --- | --- |
| `include "@std/io.jhp"` | `import "@std/io.jhp" { println }` |
| `include "@std/libjihoop.jhp"` | `import "@std/prelude.jhp" *` for portable code |
| `include "@std/math/algebra/group.jhp"` | `import "@libmath/algebra/group.jhp" { Group, mul, unit }` |
| `include "@std/libjihoop/linux.jhp"` | `import "@libjihoop/linux.jhp" as linux` |
| `include "@std/platform.jhp"` | `import "@libjihoop/platform.jhp" as os` |

Prefix calls with the chosen alias, such as `os.os_write`. Import any
other names you used through an indirect dependency. Mark your library's
public declarations with `pub`. Rename identifiers named `pub` or
`import`. Use `include` for private fragments sharing one module, such
as the [architecture-specific assembly example](../examples/native/start.jhp).
Only the root module supplies the program entry point.

## 0.7.0

- Linux programs get a default `_start` from [libjihoop](../lib/README.md).
  It calls `main` and passes the result to `exit`. To take control of
  process startup, define [your own `_start`](targets.md#linux-process-entry)
  and call `exit(status)`. Returning from `_start` traps. WebAssembly
  programs continue to use `main` and WASI.
- [Inline assembly](language.md#inline-assembly) supports explicit register
  inputs, a small instruction set and an optional output on x86-64 and
  AArch64. The [native example](../examples/native/start.jhp) reads the
  initial stack and runs an `asm` block on either architecture. The existing
  `syscall(number, ...)` syntax now uses libjihoop. Backticks delimit raw
  strings that can span lines.
- **Migration.** Rename identifiers called `asm` and any ordinary function
  named `_start`. Update the 72 former top-level math includes to their
  [subject paths](https://jihoop-lang.github.io/libmath/docs/math/). For instance, `@std/group.jhp` moved to
  `@std/math/algebra/group.jhp`.
- The cubical checker rechecks elaborated proofs. The library now covers
  [schemes and morphisms](https://jihoop-lang.github.io/libmath/docs/geometry/) and [derived affines](https://jihoop-lang.github.io/libmath/docs/derived/).
  The [English and Korean manuals](https://jihoop-lang.github.io/jihoop/docs/)
  include runnable examples.
- The [benchmarks](benchmarks.md) compare 17 workloads with GCC and
  report compiler times, process startup and Linux calls at both
  optimization levels. The [raw samples](../bench/results/0.7.0/) include
  checksums for the measured binaries.

## 0.6.0

- `-O3` follows branches after constant folding and removes unreachable
  instructions. Calls, strings and WASI imports used only on dead paths
  disappear from the executable. Reachable division and remainder still
  trap on zero and signed overflow.
- [AArch64](optimization.md#aarch64-code-generation) allocates registers
  for scalars, saves only the preserved registers a function uses and
  combines comparisons with branches. [WebAssembly](optimization.md#webassembly-code-generation)
  reuses i64 locals and skips stack updates in functions without a frame.
  See the [size comparison](optimization.md#code-size) for measurements.
- [Constructor inference](language.md#returning-a-value-or-an-error) uses
  a callback and result annotation to fill missing type arguments.
  For example, `None |> map(even)` can infer the input of `even`.
  Direct calls and pipelines still infer payload types first.
- Diagnostic carets account for wide characters such as Hangul and
  common combining marks. The header retains its one-based byte column.

## 0.5.0

- [Multiple type parameters](language.md#types-and-functions-as-compile-time-arguments)
  work in functions, records and sums. Existing single-parameter code
  continues to work. `emit-core` shows all inferred type arguments.
- [Option.map](../lib/std/option.jhp) accepts a callback that changes the
  element type. The new [Result library](language.md#returning-a-value-or-an-error)
  includes operations for chaining successes and transforming errors.
- [Compile-time execution](language.md#compile-time-execution) supports
  reading and updating record fields. Pointer dereferences, system calls
  and pointer-containing results remain unavailable.

## 0.4.1

- A pipeline and the corresponding direct call now use the same context
  for their input. Previously an annotated result such as `Option(u8)`
  could silently specialize the first argument `Some(42)` at `u8` even
  when a direct call inferred `i64`. Rebuild programs that use this
  combination. You can spell `Option(u8).Some(42)` to request a byte.
- [Library checks](compiler.md#driver) accept `jihoop check --lib` on a
  file of ordinary functions. Executable builds still require `main`.
- Diagnostics include a source excerpt and caret. Result type mismatches
  point to the expression and compile-time division failures to the operator.
- Constructor arguments and payload patterns accept newline separators
  and trailing commas, just like ordinary calls.
